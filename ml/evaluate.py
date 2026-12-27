"""模型评估指标。"""

from __future__ import annotations

from typing import Any

import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from torch_geometric.loader import DataLoader

from models.gat_detector import GATDetector
from models.gcn_detector import GCNDetector


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(x, -50, 50)))


@torch.no_grad()
def evaluate_model(
    model: torch.nn.Module,
    dataset,
    device: torch.device,
) -> dict[str, Any]:
    model.eval()
    loader = DataLoader(dataset, batch_size=32, shuffle=False)

    trace_preds, trace_labels = [], []
    node_preds, node_labels_all = [], []
    root_cause_correct = 0
    root_cause_top3 = 0
    anomaly_trace_count = 0

    for batch in loader:
        batch = batch.to(device)
        trace_logits, node_logits = model(batch.x, batch.edge_index, batch.batch)

        trace_prob = _sigmoid(trace_logits.cpu().numpy())
        trace_pred = (trace_prob >= 0.5).astype(int)
        trace_preds.extend(trace_pred.tolist())
        trace_labels.extend(batch.y.cpu().numpy().astype(int).tolist())

        node_prob = _sigmoid(node_logits.cpu().numpy())
        node_preds.extend(node_prob.tolist())
        node_labels_all.extend(batch.node_y.cpu().numpy().tolist())

        # Root cause @1/@3 per graph using node_y labels
        ptr = batch.ptr.cpu().numpy()

        for g in range(batch.num_graphs):
            start, end = int(ptr[g]), int(ptr[g + 1])
            y_graph = int(batch.y[g].item())
            if y_graph != 1:
                continue
            anomaly_trace_count += 1

            graph_node_probs = node_prob[start:end]
            graph_node_ys = batch.node_y[start:end].cpu().numpy()
            sorted_idx = np.argsort(graph_node_probs)[::-1]

            if graph_node_ys.sum() == 0:
                continue
            true_idx = int(np.argmax(graph_node_ys))

            if sorted_idx[0] == true_idx:
                root_cause_correct += 1
            if true_idx in sorted_idx[:3]:
                root_cause_top3 += 1

    trace_preds_arr = np.array(trace_preds)
    trace_labels_arr = np.array(trace_labels)
    node_preds_arr = np.array(node_preds)
    node_labels_arr = np.array(node_labels_all)

    metrics: dict[str, Any] = {
        "trace_accuracy": float(accuracy_score(trace_labels_arr, trace_preds_arr)),
        "trace_precision": float(precision_score(trace_labels_arr, trace_preds_arr, zero_division=0)),
        "trace_recall": float(recall_score(trace_labels_arr, trace_preds_arr, zero_division=0)),
        "trace_f1": float(f1_score(trace_labels_arr, trace_preds_arr, zero_division=0)),
    }

    try:
        metrics["trace_auc"] = float(roc_auc_score(trace_labels_arr, trace_preds_arr))
    except ValueError:
        metrics["trace_auc"] = 0.0

    # Recompute trace AUC with probabilities
    trace_probs_list = []
    model.eval()
    loader2 = DataLoader(dataset, batch_size=32, shuffle=False)
    with torch.no_grad():
        for batch in loader2:
            batch = batch.to(device)
            trace_logits, _ = model(batch.x, batch.edge_index, batch.batch)
            trace_probs_list.extend(_sigmoid(trace_logits.cpu().numpy()).tolist())
    try:
        metrics["trace_auc"] = float(roc_auc_score(trace_labels_arr, trace_probs_list))
    except ValueError:
        metrics["trace_auc"] = 0.0

    node_pred_binary = (node_preds_arr >= 0.5).astype(int)
    metrics["node_f1"] = float(f1_score(node_labels_arr, node_pred_binary, zero_division=0))
    metrics["root_cause_at_1"] = float(root_cause_correct / max(anomaly_trace_count, 1))
    metrics["root_cause_at_3"] = float(root_cause_top3 / max(anomaly_trace_count, 1))
    metrics["anomaly_trace_count"] = anomaly_trace_count

    return metrics


def print_metrics(metrics: dict[str, Any], title: str = "Evaluation") -> None:
    print(f"\n=== {title} ===")
    for k, v in metrics.items():
        if isinstance(v, float):
            print(f"  {k}: {v:.4f}")
        else:
            print(f"  {k}: {v}")


def create_model(model_name: str, num_services: int) -> torch.nn.Module:
    if model_name == "gat":
        return GATDetector(num_services=num_services)
    if model_name == "gcn":
        return GCNDetector(num_services=num_services)
    raise ValueError(f"Unknown model: {model_name}")
