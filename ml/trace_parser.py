"""Trace 解析与清洗。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ParsedSpan:
    span_id: str
    parent_span_id: str | None
    service: str
    duration: float
    status: str
    start_time: float = 0.0


@dataclass
class ParsedTrace:
    trace_id: str
    spans: list[ParsedSpan]
    is_anomaly: bool | None = None
    root_cause: str | None = None


def _get_field(span: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in span:
            return span[key]
    return default


def parse_span(span: dict[str, Any]) -> ParsedSpan | None:
    span_id = _get_field(span, "spanId", "span_id")
    if not span_id:
        return None

    service = _get_field(span, "service", "serviceName", "service_name")
    if not service:
        return None

    status = str(_get_field(span, "status", default="OK")).upper()
    if status not in ("OK", "ERROR"):
        status = "ERROR" if status in ("1", "FAIL", "FAILED") else "OK"

    duration = float(_get_field(span, "duration", default=0))
    parent = _get_field(span, "parentSpanId", "parent_span_id")
    start_time = float(_get_field(span, "startTime", "start_time", default=0))

    return ParsedSpan(
        span_id=str(span_id),
        parent_span_id=str(parent) if parent else None,
        service=str(service),
        duration=max(0.0, duration),
        status=status,
        start_time=start_time,
    )


def _detect_cycle(span_map: dict[str, ParsedSpan]) -> bool:
    visited: set[str] = set()
    stack: set[str] = set()

    def dfs(sid: str) -> bool:
        if sid in stack:
            return True
        if sid in visited:
            return False
        visited.add(sid)
        stack.add(sid)
        span = span_map.get(sid)
        if span and span.parent_span_id and span.parent_span_id in span_map:
            if dfs(span.parent_span_id):
                return True
        stack.remove(sid)
        return False

    for sid in span_map:
        if dfs(sid):
            return True
    return False


def aggregate_service_spans(spans: list[ParsedSpan]) -> list[ParsedSpan]:
    """同一 Trace 内合并同 service 的多个 Span。"""
    agg: dict[str, ParsedSpan] = {}
    for span in spans:
        if span.service not in agg:
            agg[span.service] = ParsedSpan(
                span_id=span.span_id,
                parent_span_id=span.parent_span_id,
                service=span.service,
                duration=span.duration,
                status=span.status,
                start_time=span.start_time,
            )
        else:
            existing = agg[span.service]
            existing.duration = max(existing.duration, span.duration)
            if span.status == "ERROR":
                existing.status = "ERROR"
            if span.start_time < existing.start_time:
                existing.start_time = span.start_time
    return list(agg.values())


def parse_trace(trace_data: dict[str, Any], aggregate: bool = False) -> ParsedTrace | None:
    trace_id = _get_field(trace_data, "traceId", "trace_id", default="unknown")
    raw_spans = _get_field(trace_data, "spans", default=[])

    if not raw_spans:
        return None

    spans: list[ParsedSpan] = []
    seen_ids: set[str] = set()

    for raw in raw_spans:
        span = parse_span(raw)
        if span is None:
            continue
        if span.span_id in seen_ids:
            continue
        seen_ids.add(span.span_id)
        spans.append(span)

    if len(spans) < 2:
        return None

    span_map = {s.span_id: s for s in spans}
    if _detect_cycle(span_map):
        return None

    if aggregate:
        spans = aggregate_service_spans(spans)

    is_anomaly = _get_field(trace_data, "isAnomaly", "is_anomaly")
    root_cause = _get_field(trace_data, "rootCause", "root_cause")

    return ParsedTrace(
        trace_id=str(trace_id),
        spans=spans,
        is_anomaly=bool(is_anomaly) if is_anomaly is not None else None,
        root_cause=str(root_cause) if root_cause else None,
    )


def load_traces_from_file(path: str) -> list[ParsedTrace]:
    import json
    from pathlib import Path

    with open(Path(path), encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        data = [data]

    traces = []
    for item in data:
        parsed = parse_trace(item)
        if parsed:
            traces.append(parsed)
    return traces
