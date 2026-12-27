"""独立评估脚本，支持 GAT vs GCN 对比。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from dataset import build_datasets
from evaluate import create_model, evaluate_model, print_metrics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="gat", choices=["gat", "gcn", "both"])
    parser.add_argument("--data-dir", type=str, default=None)
    args = parser.parse_args()

    base_dir = Path(__file__).parent.parent
    data_dir = args.data_dir or str(base_dir / "data" / "raw")
    _, _, test_ds, service_vocab, _ = build_datasets(data_dir)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    num_services = max(service_vocab.values()) + 1
    processed_dir = base_dir / "data" / "processed"

    models_to_eval = ["gat", "gcn"] if args.model == "both" else [args.model]
    all_results = {}

    for model_name in models_to_eval:
        model_path = processed_dir / f"{model_name}_model.pt"
        if not model_path.exists():
            print(f"Model not found: {model_path}, run train.py first.")
            continue

        model = create_model(model_name, num_services)
        model.load_state_dict(torch.load(model_path, map_location=device, weights_only=True))
        model.to(device)

        metrics = evaluate_model(model, test_ds, device)
        print_metrics(metrics, f"{model_name.upper()} Test")
        all_results[model_name] = metrics

    if len(all_results) > 1:
        print("\n=== GAT vs GCN Comparison ===")
        print(f"{'Metric':<20} {'GAT':>10} {'GCN':>10}")
        for key in all_results["gat"]:
            gat_v = all_results["gat"].get(key, 0)
            gcn_v = all_results["gcn"].get(key, 0)
            if isinstance(gat_v, float):
                print(f"{key:<20} {gat_v:>10.4f} {gcn_v:>10.4f}")

    comparison_path = processed_dir / "comparison_results.json"
    with open(comparison_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nSaved comparison to {comparison_path}")


if __name__ == "__main__":
    main()
