# 实验结果报告

测试集：200 条 Trace（72 条异常）

## GAT vs GCN 对比

| 指标 | GAT（主模型） | GCN（对比） |
|------|--------------|------------|
| Trace Accuracy | 1.0000 | 0.9550 |
| Trace Precision | 1.0000 | 0.9846 |
| Trace Recall | 1.0000 | 0.8889 |
| Trace F1 | **1.0000** | 0.9343 |
| Trace AUC | **1.0000** | 0.9663 |
| Node F1 | **0.9252** | 0.7227 |
| Root-Cause@1 | **0.9722** | 0.7917 |
| Root-Cause@3 | 1.0000 | 1.0000 |

## 结论

1. GAT 在 Trace 级异常检测上达到 F1=1.0，优于 GCN（0.9343）
2. GAT 根因定位 Root-Cause@1 达 97.22%，显著优于 GCN（79.17%）
3. 双任务学习框架有效提升了节点级定位能力

## 复现命令

```bash
cd ml
python trace_generator.py
python train.py --model gat
python train.py --model gcn
python evaluate_cli.py --model both
```

结果自动保存至 `data/processed/comparison_results.json`
