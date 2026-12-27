"""公开数据集适配器：将 TrainTicket / AIOps 格式映射到内部 Trace 结构。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from trace_parser import parse_trace


def adapt_trainticket_span(span: dict[str, Any]) -> dict[str, Any] | None:
    """TrainTicket 风格 Span 字段映射。"""
    service = span.get("serviceName") or span.get("service") or span.get("operationName")
    if not service:
        return None

    # operationName 可能含服务名
    if "/" in str(service):
        service = str(service).split("/")[0]

    status_code = span.get("statusCode") or span.get("status")
    if isinstance(status_code, int):
        status = "ERROR" if status_code != 0 else "OK"
    else:
        status = str(status_code or "OK").upper()
        if status not in ("OK", "ERROR"):
            status = "ERROR" if status in ("1", "FAIL") else "OK"

    return {
        "spanId": str(span.get("spanId") or span.get("span_id") or span.get("id")),
        "parentSpanId": span.get("parentSpanId") or span.get("parent_span_id") or span.get("parentId"),
        "service": str(service),
        "duration": float(span.get("duration") or span.get("elapsedTime") or 0),
        "status": status,
        "startTime": float(span.get("startTime") or span.get("start_time") or 0),
    }


def adapt_aiops_span(span: dict[str, Any]) -> dict[str, Any] | None:
    """AIOps Challenge 风格 Span 字段映射。"""
    service = span.get("cmdb_id") or span.get("service") or span.get("serviceName")
    if not service:
        return None

    return {
        "spanId": str(span.get("span_id") or span.get("spanId")),
        "parentSpanId": span.get("parent_id") or span.get("parentSpanId"),
        "service": str(service),
        "duration": float(span.get("duration") or 0),
        "status": "ERROR" if span.get("error", 0) == 1 else "OK",
        "startTime": float(span.get("timestamp") or 0),
    }


def adapt_trace(raw: dict[str, Any], source: str = "auto") -> dict[str, Any] | None:
    trace_id = raw.get("traceId") or raw.get("trace_id") or raw.get("id")
    spans_raw = raw.get("spans") or raw.get("segment") or []

    if not trace_id or not spans_raw:
        return None

    adapter = adapt_trainticket_span
    if source == "aiops":
        adapter = adapt_aiops_span
    elif source == "auto":
        first = spans_raw[0] if spans_raw else {}
        if "cmdb_id" in first:
            adapter = adapt_aiops_span

    spans = []
    for s in spans_raw:
        adapted = adapter(s)
        if adapted and adapted.get("spanId"):
            spans.append(adapted)

    if len(spans) < 2:
        return None

    return {"traceId": str(trace_id), "spans": spans}


def convert_dataset(
    input_path: str | Path,
    output_path: str | Path,
    source: str = "auto",
    max_traces: int | None = None,
) -> int:
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        data = [data]

    converted = []
    for item in data:
        adapted = adapt_trace(item, source)
        if adapted and parse_trace(adapted):
            converted.append(adapted)
        if max_traces and len(converted) >= max_traces:
            break

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(converted, f, ensure_ascii=False, indent=2)

    print(f"Converted {len(converted)} traces: {input_path} -> {output_path}")
    return len(converted)


def generate_sample_real_data(output_dir: str | Path | None = None, num: int = 200) -> Path:
    """生成模拟真实数据集格式的样本，用于论文实验演示。"""
    from trace_generator import generate_trace

    output_dir = Path(output_dir or Path(__file__).parent.parent / "data" / "raw")
    traces = []
    for _ in range(num):
        t = generate_trace()
        trace_dict = t.to_dict()
        # 转换为 TrainTicket 风格
        tt_trace = {
            "trace_id": trace_dict["traceId"],
            "spans": [
                {
                    "span_id": s["spanId"],
                    "parent_span_id": s["parentSpanId"],
                    "serviceName": s["service"],
                    "duration": s["duration"],
                    "statusCode": 1 if s["status"] == "ERROR" else 0,
                    "start_time": s["startTime"],
                }
                for s in trace_dict["spans"]
            ],
        }
        traces.append(tt_trace)

    raw_path = output_dir / "trainticket_sample.json"
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(traces, f, ensure_ascii=False, indent=2)

    out_path = output_dir / "real_converted.json"
    convert_dataset(raw_path, out_path, source="trainticket")
    return out_path


if __name__ == "__main__":
    generate_sample_real_data()
