"""模拟微服务 Trace 数据生成器。"""

from __future__ import annotations

import json
import random
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SERVICES = [
    "gateway",
    "order",
    "payment",
    "inventory",
    "user",
    "notification",
    "shipping",
]

# 各服务正常耗时基准 (ms)
DURATION_BASE = {
    "gateway": 15,
    "order": 30,
    "payment": 50,
    "inventory": 25,
    "user": 20,
    "notification": 10,
    "shipping": 35,
}

# 调用拓扑模板: (service, children)
TOPOLOGY_TEMPLATES = [
    [("gateway", ["order", "user"]), ("order", ["payment", "inventory"]), ("payment", []), ("inventory", []), ("user", [])],
    [("gateway", ["order"]), ("order", ["payment"]), ("payment", ["notification"]), ("notification", [])],
    [("gateway", ["order", "shipping"]), ("order", ["inventory"]), ("inventory", ["payment"]), ("payment", []), ("shipping", [])],
    [("gateway", ["user"]), ("user", ["order"]), ("order", ["payment", "notification"]), ("payment", []), ("notification", [])],
]


@dataclass
class Span:
    span_id: str
    parent_span_id: str | None
    service: str
    duration: int
    status: str
    start_time: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "spanId": self.span_id,
            "parentSpanId": self.parent_span_id,
            "service": self.service,
            "duration": self.duration,
            "status": self.status,
            "startTime": self.start_time,
        }


@dataclass
class Trace:
    trace_id: str
    spans: list[Span] = field(default_factory=list)
    is_anomaly: bool = False
    root_cause: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "traceId": self.trace_id,
            "isAnomaly": self.is_anomaly,
            "rootCause": self.root_cause,
            "spans": [s.to_dict() for s in self.spans],
        }


def _normal_duration(service: str) -> int:
    base = DURATION_BASE.get(service, 30)
    return max(1, int(random.gauss(base, base * 0.15)))


def _build_spans_from_topology(topology: list[tuple[str, list[str]]], anomaly: bool, root_cause: str | None) -> list[Span]:
    spans: list[Span] = []
    span_counter = 0
    service_to_span: dict[str, str] = {}
    current_time = 0

    def create_span(service: str, parent_id: str | None, depth: int) -> str:
        nonlocal span_counter, current_time
        span_counter += 1
        sid = f"s{span_counter}"
        duration = _normal_duration(service)
        status = "OK"

        if anomaly and root_cause and service == root_cause:
            if random.random() < 0.6:
                status = "ERROR"
            duration = int(duration * random.uniform(3.0, 8.0))
        elif anomaly and random.random() < 0.1:
            duration = int(duration * random.uniform(2.0, 4.0))

        span = Span(
            span_id=sid,
            parent_span_id=parent_id,
            service=service,
            duration=duration,
            status=status,
            start_time=current_time,
        )
        current_time += duration // 2
        spans.append(span)
        service_to_span[service] = sid
        return sid

    # BFS 构建
    root_service = topology[0][0]
    root_id = create_span(root_service, None, 0)
    queue = [(root_service, root_id, 0)]
    topo_map = {s: children for s, children in topology}

    visited = {root_service}
    while queue:
        svc, pid, depth = queue.pop(0)
        for child in topo_map.get(svc, []):
            if child in visited:
                continue
            visited.add(child)
            cid = create_span(child, pid, depth + 1)
            queue.append((child, cid, depth + 1))

    return spans


def generate_trace(is_anomaly: bool | None = None) -> Trace:
    if is_anomaly is None:
        is_anomaly = random.random() < 0.35

    topology = random.choice(TOPOLOGY_TEMPLATES)
    all_services = [s for s, _ in topology]
    root_cause = random.choice(all_services[1:]) if is_anomaly else None

    spans = _build_spans_from_topology(topology, is_anomaly, root_cause)

    # 重新判定是否异常
    actual_anomaly = any(s.status == "ERROR" for s in spans) or (
        is_anomaly and root_cause and any(s.service == root_cause and s.duration > DURATION_BASE.get(root_cause, 30) * 2.5 for s in spans)
    )

    return Trace(
        trace_id=f"T-{uuid.uuid4().hex[:8]}",
        spans=spans,
        is_anomaly=actual_anomaly,
        root_cause=root_cause if actual_anomaly else None,
    )


def generate_dataset(
    num_traces: int = 2000,
    output_dir: str | Path | None = None,
    seed: int = 42,
) -> tuple[list[dict], list[dict], list[dict]]:
    random.seed(seed)
    output_dir = Path(output_dir or Path(__file__).parent.parent / "data" / "raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    traces = [generate_trace() for _ in range(num_traces)]
    random.shuffle(traces)

    n = len(traces)
    train_end = int(n * 0.7)
    val_end = int(n * 0.9)

    splits = {
        "train": traces[:train_end],
        "val": traces[train_end:val_end],
        "test": traces[val_end:],
    }

    result = {}
    for split_name, split_traces in splits.items():
        data = [t.to_dict() for t in split_traces]
        result[split_name] = data
        out_file = output_dir / f"{split_name}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Generated {len(data)} traces -> {out_file}")

    # 保存服务词表
    vocab_dir = output_dir.parent / "vocab"
    vocab_dir.mkdir(parents=True, exist_ok=True)
    service_vocab = {s: i for i, s in enumerate(SERVICES)}
    with open(vocab_dir / "services.json", "w", encoding="utf-8") as f:
        json.dump(service_vocab, f, ensure_ascii=False, indent=2)

    return result["train"], result["val"], result["test"]


if __name__ == "__main__":
    generate_dataset()
