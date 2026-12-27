# AIOps 挑战赛真实数据实验报告（全量已解压日期）

## 1. 数据来源

| 项目 | 说明 |
|------|------|
| 故障标注 | `故障整理（预赛）.csv`（81 条） |
| 调用链 | `AIOps挑战赛数据/` 已解压全部日期目录 |
| 适配脚本 | `ml/aiops_challenge_adapter.py --dates all` |

## 2. 覆盖日期

### 有故障标注且已解压（异常+正常采样）

| 日期 | 故障条数 | 转换结果 |
|------|----------|----------|
| 2020_04_11 | 11 | anomaly=220, normal=120 |
| 2020_04_23 | 14 | anomaly=60, normal=120 |
| 2020_05_22 | 10 | anomaly=200, normal=120 |

### 无故障标注、仅补正常样本

`2020_04_20/21/22`，`2020_05_23`～`05_31`（各约 40 条正常）

### 故障 CSV 有记录但目录未解压（本次未纳入）

`2020_04_14`、`2020_04_17`、`2020_04_26`、`2020_05_08`、`2020_05_12`、`2020_05_15`

若之后解压这些 zip，再执行一次 `--dates all` 即可扩大异常样本。

## 3. 数据集规模

| 集合 | 条数 |
|------|------|
| 全部 | **1320**（异常 480 / 正常 840） |
| 训练 | 924 |
| 验证 | 198 |
| 测试 | 198 |
| 服务词表 | 16（`data/vocab/aiops_services.json`） |

## 4. 测试集结果

| 指标 | GAT | GCN |
|------|-----|-----|
| Trace Accuracy | **0.9293** | **0.9293** |
| Trace Precision | 0.9028 | **0.9143** |
| Trace Recall | **0.9028** | 0.8889 |
| Trace F1 | **0.9028** | 0.9014 |
| Trace AUC | **0.9860** | 0.9802 |
| Node F1 | 0.6286 | **0.7484** |
| Root-Cause@1 | 0.4583 | **0.7917** |
| Root-Cause@3 | 0.9444 | **0.9722** |

模型：

- `data/processed/gat_aiops_model.pt`
- `data/processed/gcn_aiops_model.pt`
- `data/processed/aiops_comparison_results.json`

## 5. 结论

1. 在 **15 个已解压日期** 上完成转换与重训，数据量从约 900 条提升到 **1320 条**。
2. **Trace 异常检测** 仍然很强：F1 ≈ 0.90，AUC ≈ 0.98。
3. **根因定位**：GCN Root@1 ≈ 0.79，Root@3 ≈ 0.97；GAT Root@3 ≈ 0.94。
4. 故障 CSV 中还有 6 个日期对应数据未解压；解压后可继续扩充异常样本。

## 6. 复现命令

```bash
cd ml
python aiops_challenge_adapter.py --dates all --anomaly-per-fault 20 --normal-per-day 120 --normal-per-day-nofault 40
python train.py --model gat --prefix aiops_ --tag aiops --epochs 60 --batch-size 16 --alpha 0.4
python train.py --model gcn --prefix aiops_ --tag aiops --epochs 60 --batch-size 16 --alpha 0.4
```
