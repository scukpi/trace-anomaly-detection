"""PyG Dataset 加载。"""

from __future__ import annotations

import json
from pathlib import Path

import torch
from torch_geometric.data import Data, Dataset

from feature_extractor import graph_to_pyg_data
from graph_builder import build_service_graph, compute_duration_thresholds
from trace_parser import load_traces_from_file, parse_trace


class TraceGraphDataset(Dataset):
    def __init__(
        self,
        data_path: str | Path,
        service_vocab: dict[str, int] | None = None,
        duration_thresholds: dict[str, float] | None = None,
        transform=None,
    ):
        super().__init__(transform)
        self.data_path = Path(data_path)
        self.service_vocab = service_vocab or self._load_vocab()
        self.duration_thresholds = duration_thresholds
        self.graphs: list = []
        self.metadata: list[dict] = []
        self._load()

    def _load_vocab(self) -> dict[str, int]:
        vocab_path = self.data_path.parent.parent / "vocab" / "services.json"
        if vocab_path.exists():
            with open(vocab_path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _load(self) -> None:
        traces = load_traces_from_file(self.data_path)
        for trace in traces:
            graph = build_service_graph(trace, self.duration_thresholds, self.service_vocab)
            if graph and graph.num_nodes >= 2:
                data, _ = graph_to_pyg_data(graph, self.service_vocab)
                self.graphs.append(data)
                self.metadata.append({
                    "trace_id": graph.trace_id,
                    "services": graph.services,
                    "root_cause": graph.root_cause,
                })

    def len(self) -> int:
        return len(self.graphs)

    def get(self, idx: int) -> Data:
        return self.graphs[idx]


def build_service_vocab(traces) -> dict[str, int]:
    services = sorted({span.service for t in traces for span in t.spans})
    return {svc: i for i, svc in enumerate(services)}


def build_datasets(
    data_dir: str | Path | None = None,
    prefix: str = "",
    rebuild_vocab: bool = False,
) -> tuple[TraceGraphDataset, TraceGraphDataset, TraceGraphDataset, dict[str, int], dict[str, float]]:
    """
    prefix=""      -> train.json / val.json / test.json
    prefix="aiops_" -> aiops_train.json / aiops_val.json / aiops_test.json
    """
    data_dir = Path(data_dir or Path(__file__).parent.parent / "data" / "raw")
    train_path = data_dir / f"{prefix}train.json"
    val_path = data_dir / f"{prefix}val.json"
    test_path = data_dir / f"{prefix}test.json"
    vocab_path = data_dir.parent / "vocab" / ("aiops_services.json" if prefix.startswith("aiops") else "services.json")

    train_traces = load_traces_from_file(train_path)

    if rebuild_vocab or not vocab_path.exists() or prefix.startswith("aiops"):
        all_traces = list(train_traces)
        if val_path.exists():
            all_traces.extend(load_traces_from_file(val_path))
        if test_path.exists():
            all_traces.extend(load_traces_from_file(test_path))
        service_vocab = build_service_vocab(all_traces)
        vocab_path.parent.mkdir(parents=True, exist_ok=True)
        with open(vocab_path, "w", encoding="utf-8") as f:
            json.dump(service_vocab, f, ensure_ascii=False, indent=2)
    else:
        with open(vocab_path, encoding="utf-8") as f:
            service_vocab = json.load(f)

    duration_thresholds = compute_duration_thresholds(train_traces)

    train_ds = TraceGraphDataset(train_path, service_vocab, duration_thresholds)
    val_ds = TraceGraphDataset(val_path, service_vocab, duration_thresholds)
    test_ds = TraceGraphDataset(test_path, service_vocab, duration_thresholds)

    return train_ds, val_ds, test_ds, service_vocab, duration_thresholds


def save_processed_dataset(dataset: TraceGraphDataset, output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(dataset.graphs, output_path)


if __name__ == "__main__":
    train, val, test, vocab, thresholds = build_datasets()
    print(f"Train: {len(train)}, Val: {len(val)}, Test: {len(test)}")
    print(f"Vocab: {vocab}")
    processed_dir = Path(__file__).parent.parent / "data" / "processed"
    save_processed_dataset(train, processed_dir / "train.pt")
    save_processed_dataset(val, processed_dir / "val.pt")
    save_processed_dataset(test, processed_dir / "test.pt")
    print("Saved processed datasets.")
