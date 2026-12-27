"""统一推理逻辑。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch

from feature_extractor import graph_to_pyg_data
from graph_builder import build_service_graph
from models.gat_detector import GATDetector
from models.gcn_detector import GCNDetector
from trace_parser import parse_trace


def _sigmoid(x: float) -> float:
    return 1 / (1 + torch.exp(torch.tensor(-x)).item())


class TraceDetector:
    def __init__(
        self,
        model_path: str | Path | None = None,
        vocab_path: str | Path | None = None,
        model_name: str = "gat",
        device: str | None = None,
    ):
        base_dir = Path(__file__).parent.parent.parent
        self.model_path = Path(model_path or base_dir / "data" / "processed" / "gat_model.pt")
        self.vocab_path = Path(vocab_path or base_dir / "data" / "vocab" / "services.json")
        self.model_name = model_name
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))

        with open(self.vocab_path, encoding="utf-8") as f:
            self.service_vocab: dict[str, int] = json.load(f)

        self.num_services = max(self.service_vocab.values()) + 1
        self.model = self._load_model()
        self.model.eval()

    def _load_model(self) -> torch.nn.Module:
        if self.model_name == "gcn":
            model = GCNDetector(num_services=self.num_services)
        else:
            model = GATDetector(num_services=self.num_services)

        if self.model_path.exists():
            state = torch.load(self.model_path, map_location=self.device, weights_only=True)
            model.load_state_dict(state)
            self.weights_loaded = True
        else:
            self.weights_loaded = False
            raise FileNotFoundError(f"Model weights not found: {self.model_path}")
        model.to(self.device)
        return model

    def _compute_propagation_path(
        self,
        services: list[str],
        edges: list[tuple[str, str]],
        root_cause: str,
    ) -> list[str]:
        if root_cause not in services:
            return [root_cause]

        # 反向邻接: child -> parents
        parents: dict[str, list[str]] = {s: [] for s in services}
        for src, dst in edges:
            parents.setdefault(dst, []).append(src)

        path = [root_cause]
        current = root_cause
        visited = {root_cause}

        while True:
            preds = [p for p in parents.get(current, []) if p not in visited]
            if not preds:
                break
            # 选入度最小的上游（更接近根）
            next_node = preds[0]
            path.append(next_node)
            visited.add(next_node)
            current = next_node

        return path

    @torch.no_grad()
    def detect(self, trace_data: dict[str, Any]) -> dict[str, Any]:
        parsed = parse_trace(trace_data)
        if parsed is None:
            return {"error": "Invalid trace data"}

        graph = build_service_graph(parsed, service_vocab=self.service_vocab)
        if graph is None:
            return {"error": "Failed to build service graph"}

        data = graph_to_pyg_data(graph, self.service_vocab)
        if isinstance(data, tuple):
            data, _ = data
        x = data.x.to(self.device)
        edge_index = data.edge_index.to(self.device)

        trace_logits, node_logits = self.model(x, edge_index)
        trace_score = _sigmoid(trace_logits.item())
        node_probs = torch.sigmoid(node_logits).cpu().numpy()

        services = graph.services
        node_scores = {svc: float(node_probs[i]) for i, svc in enumerate(services)}

        root_idx = int(node_probs.argmax())
        root_cause = services[root_idx]
        root_cause_score = float(node_probs[root_idx])

        is_anomaly = trace_score >= 0.5
        propagation_path = (
            self._compute_propagation_path(services, graph.edges, root_cause)
            if is_anomaly
            else []
        )

        graph_response = {
            "nodes": [
                {
                    "id": svc,
                    "label": svc,
                    "anomaly": node_scores[svc] >= 0.5,
                    "score": node_scores[svc],
                    "duration": graph.nodes[i].duration,
                    "status": graph.nodes[i].status,
                }
                for i, svc in enumerate(services)
            ],
            "edges": [{"source": s, "target": d} for s, d in graph.edges],
        }

        return {
            "traceId": parsed.trace_id,
            "result": "anomaly" if is_anomaly else "normal",
            "traceScore": round(trace_score, 4),
            "rootCause": root_cause if is_anomaly else None,
            "rootCauseScore": round(root_cause_score, 4) if is_anomaly else 0.0,
            "nodeScores": {k: round(v, 4) for k, v in node_scores.items()},
            "propagationPath": propagation_path,
            "graph": graph_response,
        }
