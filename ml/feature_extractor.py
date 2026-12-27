"""节点特征提取。"""

from __future__ import annotations

import math

import torch

from graph_builder import ServiceGraph

NUMERIC_FEATURE_DIM = 5  # duration, status, in_degree, out_degree, depth


def log_normalize_duration(duration: float) -> float:
    return math.log1p(max(0.0, duration)) / 10.0


def extract_node_features(
    graph: ServiceGraph,
    service_vocab: dict[str, int],
) -> torch.Tensor:
    """
    返回节点特征张量 [num_nodes, 6]。
    列: service_id, duration_norm, status, in_degree, out_degree, depth
    """
    features = []
    for node in graph.nodes:
        svc_id = service_vocab.get(node.service, 0)
        row = [
            float(svc_id),
            log_normalize_duration(node.duration),
            1.0 if node.status == "ERROR" else 0.0,
            float(node.in_degree),
            float(node.out_degree),
            float(node.depth),
        ]
        features.append(row)
    return torch.tensor(features, dtype=torch.float)


def build_edge_index(graph: ServiceGraph) -> torch.Tensor:
    if not graph.edges:
        n = graph.num_nodes
        if n <= 1:
            return torch.zeros((2, 0), dtype=torch.long)
        # 单节点链 fallback
        return torch.tensor([[0], [0]], dtype=torch.long)

    src = []
    dst = []
    for s, d in graph.edges:
        if s in graph.service_to_idx and d in graph.service_to_idx:
            src.append(graph.service_to_idx[s])
            dst.append(graph.service_to_idx[d])

    if not src:
        return torch.zeros((2, 0), dtype=torch.long)

    return torch.tensor([src, dst], dtype=torch.long)


def graph_to_pyg_data(graph: ServiceGraph, service_vocab: dict[str, int]):
    from torch_geometric.data import Data

    x = extract_node_features(graph, service_vocab)
    edge_index = build_edge_index(graph)

    data = Data(
        x=x,
        edge_index=edge_index,
        y=torch.tensor([graph.trace_label], dtype=torch.float),
        node_y=torch.tensor(graph.node_labels, dtype=torch.float),
    )
    return data, graph
