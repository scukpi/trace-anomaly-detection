"""GAT 双任务异常检测模型。"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATConv, global_mean_pool


class GATDetector(nn.Module):
    def __init__(
        self,
        num_services: int,
        hidden_dim: int = 64,
        embed_dim: int = 32,
        heads: int = 4,
        dropout: float = 0.2,
        numeric_dim: int = 5,
    ):
        super().__init__()
        self.service_embed = nn.Embedding(num_services, embed_dim)
        input_dim = embed_dim + numeric_dim

        self.gat1 = GATConv(input_dim, hidden_dim, heads=heads, dropout=dropout)
        self.gat2 = GATConv(hidden_dim * heads, hidden_dim, heads=1, concat=False, dropout=dropout)

        self.node_classifier = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, 1),
        )

        self.graph_classifier = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, 1),
        )

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor, batch: torch.Tensor | None = None):
        service_ids = x[:, 0].long().clamp(min=0)
        numeric = x[:, 1:]

        h = torch.cat([self.service_embed(service_ids), numeric], dim=-1)

        h = F.elu(self.gat1(h, edge_index))
        h = F.dropout(h, p=0.2, training=self.training)
        h = self.gat2(h, edge_index)

        node_logits = self.node_classifier(h).squeeze(-1)

        if batch is None:
            batch = torch.zeros(h.size(0), dtype=torch.long, device=h.device)
        graph_emb = global_mean_pool(h, batch)
        trace_logits = self.graph_classifier(graph_emb).squeeze(-1)

        return trace_logits, node_logits

    @staticmethod
    def compute_loss(
        trace_logits: torch.Tensor,
        node_logits: torch.Tensor,
        trace_labels: torch.Tensor,
        node_labels: torch.Tensor,
        alpha: float = 0.5,
    ) -> torch.Tensor:
        trace_loss = F.binary_cross_entropy_with_logits(trace_logits, trace_labels)
        if node_labels.numel() > 0:
            node_loss = F.binary_cross_entropy_with_logits(node_logits, node_labels)
            return alpha * trace_loss + (1 - alpha) * node_loss
        return trace_loss
