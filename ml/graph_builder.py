"""Service 级调用图构建。"""

from __future__ import annotations

from dataclasses import dataclass, field

from trace_parser import ParsedSpan, ParsedTrace


@dataclass
class ServiceNode:
    service: str
    duration: float
    status: str
    depth: int = 0
    in_degree: int = 0
    out_degree: int = 0


@dataclass
class ServiceGraph:
    trace_id: str
    nodes: list[ServiceNode] = field(default_factory=list)
    edges: list[tuple[str, str]] = field(default_factory=list)
    service_to_idx: dict[str, int] = field(default_factory=dict)
    trace_label: int = 0
    node_labels: list[int] = field(default_factory=list)
    root_cause: str | None = None

    @property
    def num_nodes(self) -> int:
        return len(self.nodes)

    @property
    def services(self) -> list[str]:
        return [n.service for n in self.nodes]


def _compute_depths(spans: list[ParsedSpan]) -> dict[str, int]:
    span_map = {s.span_id: s for s in spans}
    depths: dict[str, int] = {}

    def get_depth(span: ParsedSpan) -> int:
        if span.span_id in depths:
            return depths[span.span_id]
        if not span.parent_span_id or span.parent_span_id not in span_map:
            depths[span.span_id] = 0
        else:
            parent = span_map[span.parent_span_id]
            depths[span.span_id] = get_depth(parent) + 1
        return depths[span.span_id]

    for span in spans:
        get_depth(span)

    service_depth: dict[str, int] = {}
    for span in spans:
        d = depths[span.span_id]
        service_depth[span.service] = min(service_depth.get(span.service, d), d) if span.service in service_depth else d
    return service_depth


def _build_service_edges(spans: list[ParsedSpan]) -> list[tuple[str, str]]:
    span_map = {s.span_id: s for s in spans}
    edges: set[tuple[str, str]] = set()

    for span in spans:
        if span.parent_span_id and span.parent_span_id in span_map:
            parent_svc = span_map[span.parent_span_id].service
            child_svc = span.service
            if parent_svc != child_svc:
                edges.add((parent_svc, child_svc))

    return sorted(edges)


def _aggregate_nodes(spans: list[ParsedSpan], depths: dict[str, int]) -> dict[str, ServiceNode]:
    nodes: dict[str, ServiceNode] = {}
    for span in spans:
        if span.service not in nodes:
            nodes[span.service] = ServiceNode(
                service=span.service,
                duration=span.duration,
                status=span.status,
                depth=depths.get(span.service, 0),
            )
        else:
            n = nodes[span.service]
            n.duration = max(n.duration, span.duration)
            if span.status == "ERROR":
                n.status = "ERROR"
            n.depth = min(n.depth, depths.get(span.service, n.depth))
    return nodes


def _compute_degrees(nodes: dict[str, ServiceNode], edges: list[tuple[str, str]]) -> None:
    in_deg: dict[str, int] = {s: 0 for s in nodes}
    out_deg: dict[str, int] = {s: 0 for s in nodes}
    for src, dst in edges:
        if src in out_deg:
            out_deg[src] += 1
        if dst in in_deg:
            in_deg[dst] += 1
    for svc, node in nodes.items():
        node.in_degree = in_deg.get(svc, 0)
        node.out_degree = out_deg.get(svc, 0)


def _infer_trace_label(nodes: dict[str, ServiceNode], duration_thresholds: dict[str, float] | None = None) -> tuple[int, list[int], str | None]:
    node_labels: list[int] = []
    root_cause: str | None = None
    max_score = -1.0

    for svc, node in nodes.items():
        is_error = node.status == "ERROR"
        is_slow = False
        if duration_thresholds and svc in duration_thresholds:
            is_slow = node.duration > duration_thresholds[svc]
        label = 1 if (is_error or is_slow) else 0
        node_labels.append((svc, label, node.duration if is_error else (node.duration if is_slow else 0)))

    # 排序获取根因
    anomaly_nodes = [(svc, score) for svc, label, score in node_labels if label == 1]
    if anomaly_nodes:
        anomaly_nodes.sort(key=lambda x: x[1], reverse=True)
        root_cause = anomaly_nodes[0][0]

    labels_only = [label for _, label, _ in node_labels]
    trace_label = 1 if any(labels_only) else 0
    return trace_label, labels_only, root_cause


def build_service_graph(
    trace: ParsedTrace,
    duration_thresholds: dict[str, float] | None = None,
    service_vocab: dict[str, int] | None = None,
) -> ServiceGraph | None:
    if not trace.spans:
        return None

    depths = _compute_depths(trace.spans)
    nodes_dict = _aggregate_nodes(trace.spans, depths)
    edges = _build_service_edges(trace.spans)

    if not nodes_dict:
        return None

    _compute_degrees(nodes_dict, edges)

    # 保持服务顺序稳定
    if service_vocab:
        sorted_services = sorted(nodes_dict.keys(), key=lambda s: service_vocab.get(s, 999))
    else:
        sorted_services = sorted(nodes_dict.keys())

    nodes = [nodes_dict[s] for s in sorted_services]
    service_to_idx = {s: i for i, s in enumerate(sorted_services)}

    if trace.is_anomaly is not None:
        trace_label = 1 if trace.is_anomaly else 0
        node_labels = []
        for svc in sorted_services:
            node = nodes_dict[svc]
            if trace_label == 0:
                node_labels.append(0)
            elif trace.root_cause:
                node_labels.append(1 if svc == trace.root_cause else (1 if node.status == "ERROR" else 0))
            else:
                node_labels.append(1 if node.status == "ERROR" else 0)
        root_cause = trace.root_cause
    else:
        trace_label, node_labels, root_cause = _infer_trace_label(nodes_dict, duration_thresholds)

    return ServiceGraph(
        trace_id=trace.trace_id,
        nodes=nodes,
        edges=edges,
        service_to_idx=service_to_idx,
        trace_label=trace_label,
        node_labels=node_labels,
        root_cause=root_cause,
    )


def compute_duration_thresholds(traces: list[ParsedTrace], percentile: float = 0.95) -> dict[str, float]:
    """根据训练集计算各服务 duration P95 阈值。"""
    import numpy as np

    service_durations: dict[str, list[float]] = {}
    for trace in traces:
        for span in trace.spans:
            service_durations.setdefault(span.service, []).append(span.duration)

    thresholds = {}
    for svc, durations in service_durations.items():
        thresholds[svc] = float(np.percentile(durations, percentile * 100))
    return thresholds
