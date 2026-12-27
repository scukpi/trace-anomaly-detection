"""无图 MLP 基线：在同一划分上用聚合统计特征做 Trace 级分类，量化图结构贡献。"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from dataset import build_datasets

def graph_features(data):
    x = data.x.numpy()  # [svc_id, dur, status, indeg, outdeg, depth]
    dur = x[:,1]; status = x[:,2]
    return np.array([
        dur.max(), dur.mean(), dur.sum(), float(status.mean()), float(status.sum()),
        x[:,3].mean(), x[:,4].mean(), x[:,5].max(), float(len(x)), float(data.edge_index.shape[1]),
    ], dtype=np.float32)

class MLP(torch.nn.Module):
    def __init__(self, in_dim=10):
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Linear(in_dim, 64), torch.nn.ReLU(), torch.nn.Dropout(0.2),
            torch.nn.Linear(64, 32), torch.nn.ReLU(), torch.nn.Dropout(0.2),
            torch.nn.Linear(32, 1))
    def forward(self, x): return self.net(x).squeeze(-1)

def main():
    base = Path(__file__).parent.parent
    train_ds, val_ds, test_ds, vocab, _ = build_datasets(base/"data"/"raw", prefix="aiops_", rebuild_vocab=False)
    def xy(ds):
        X = np.stack([graph_features(g) for g in ds.graphs])
        y = np.array([float(g.y.item()) for g in ds.graphs], dtype=np.float32)
        return X, y
    Xtr,ytr = xy(train_ds); Xva,yva = xy(val_ds); Xte,yte = xy(test_ds)
    mu, sd = Xtr.mean(0), Xtr.std(0)+1e-6
    Xtr,Xva,Xte = (Xtr-mu)/sd,(Xva-mu)/sd,(Xte-mu)/sd
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(42); np.random.seed(42)
    model = MLP().to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    Xtr_t = torch.tensor(Xtr).to(device); ytr_t = torch.tensor(ytr).to(device)
    Xva_t = torch.tensor(Xva).to(device)
    best_f1, best_state = 0.0, None
    for epoch in range(80):
        model.train(); perm = torch.randperm(len(Xtr_t), device=device)
        for i in range(0, len(Xtr_t), 32):
            idx = perm[i:i+32]; opt.zero_grad()
            loss = torch.nn.functional.binary_cross_entropy_with_logits(model(Xtr_t[idx]), ytr_t[idx])
            loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            pv = torch.sigmoid(model(Xva_t)).cpu().numpy()
        f1 = f1_score(yva, (pv>=0.5).astype(int), zero_division=0)
        if f1 > best_f1:
            best_f1 = f1; best_state = {k:v.cpu().clone() for k,v in model.state_dict().items()}
    if best_state: model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        pte = torch.sigmoid(model(torch.tensor(Xte).to(device))).cpu().numpy()
    pred = (pte>=0.5).astype(int)
    metrics = {
        "model": "MLP (no graph, aggregate features)",
        "trace_accuracy": float(accuracy_score(yte, pred)),
        "trace_precision": float(precision_score(yte, pred, zero_division=0)),
        "trace_recall": float(recall_score(yte, pred, zero_division=0)),
        "trace_f1": float(f1_score(yte, pred, zero_division=0)),
        "trace_auc": float(roc_auc_score(yte, pte)),
        "note": "仅 Trace 级分类；无节点级根因输出，故无 Root@1/@3 与 Node F1"
    }
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    out = base/"data"/"processed"/"mlp_aiops_metrics.json"
    out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("saved", out)

if __name__ == "__main__":
    main()
