"""GNN 模型训练入口。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from torch_geometric.loader import DataLoader

from dataset import build_datasets
from evaluate import create_model, evaluate_model, print_metrics
from models.gat_detector import GATDetector
from models.gcn_detector import GCNDetector


def train_epoch(model, loader, optimizer, device, alpha=0.5):
    model.train()
    total_loss = 0.0
    count = 0

    for batch in loader:
        batch = batch.to(device)
        optimizer.zero_grad()
        trace_logits, node_logits = model(batch.x, batch.edge_index, batch.batch)

        loss_fn = GATDetector.compute_loss if hasattr(model, "gat1") else GCNDetector.compute_loss
        loss = loss_fn(
            trace_logits,
            node_logits,
            batch.y,
            batch.node_y,
            alpha=alpha,
        )
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        count += 1

    return total_loss / max(count, 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="gat", choices=["gat", "gcn"])
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--alpha", type=float, default=0.5)
    parser.add_argument("--data-dir", type=str, default=None)
    parser.add_argument("--prefix", type=str, default="", help="数据集前缀，如 aiops_")
    parser.add_argument("--tag", type=str, default="", help="模型保存后缀，如 aiops")
    args = parser.parse_args()

    base_dir = Path(__file__).parent.parent
    data_dir = args.data_dir or str(base_dir / "data" / "raw")
    prefix = args.prefix
    tag = args.tag or ("aiops" if prefix.startswith("aiops") else args.model)

    train_file = Path(data_dir) / f"{prefix}train.json"
    if not train_file.exists() and not prefix:
        print("Generating synthetic data...")
        from trace_generator import generate_dataset
        generate_dataset(output_dir=data_dir)
    elif not train_file.exists():
        raise FileNotFoundError(f"数据集不存在: {train_file}")

    train_ds, val_ds, test_ds, service_vocab, _ = build_datasets(
        data_dir, prefix=prefix, rebuild_vocab=bool(prefix)
    )
    print(f"Datasets - train: {len(train_ds)}, val: {len(val_ds)}, test: {len(test_ds)}")
    print(f"Vocab size: {len(service_vocab)}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    num_services = max(service_vocab.values()) + 1
    model = create_model(args.model, num_services).to(device)

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)

    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    best_val_f1 = 0.0
    best_state = None
    processed_dir = base_dir / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"{args.model}_{tag}" if tag != args.model else args.model
    model_path = processed_dir / f"{suffix}_model.pt"

    for epoch in range(1, args.epochs + 1):
        loss = train_epoch(model, train_loader, optimizer, device, alpha=args.alpha)
        val_metrics = evaluate_model(model, val_ds, device)

        if epoch % 10 == 0 or epoch == 1:
            print(f"Epoch {epoch:3d} | loss={loss:.4f} | val_f1={val_metrics['trace_f1']:.4f} | val_auc={val_metrics['trace_auc']:.4f}")

        if val_metrics["trace_f1"] > best_val_f1:
            best_val_f1 = val_metrics["trace_f1"]
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_state:
        model.load_state_dict(best_state)
    torch.save(model.state_dict(), model_path)
    print(f"\nSaved model to {model_path}")
    print(f"Best val F1: {best_val_f1:.4f}")

    test_metrics = evaluate_model(model, test_ds, device)
    print_metrics(test_metrics, "Test Results")

    # 保存指标
    metrics_path = processed_dir / f"{suffix}_metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump({"val_f1": best_val_f1, "test": test_metrics, "vocab_size": len(service_vocab)}, f, indent=2)


if __name__ == "__main__":
    main()
