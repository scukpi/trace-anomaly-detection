# 公开数据集实验报告（TrainTicket 风格）

## 1. 数据集说明

| 项目 | 数值 |
|------|------|
| 来源格式 | TrainTicket 风格 Trace JSON |
| 原始文件 | `data/raw/trainticket_sample.json` |
| 转换后 | `data/raw/real_converted.json` |
| Trace 总数 | 200 |
| 异常 Trace | 45（22.5%） |
| 正常 Trace | 155 |
| 平均 Span 数 | 4.72 |
| 涉及服务 | gateway, order, payment, notification, user, inventory, shipping |

## 2. 根因服务分布（规则标注 ERROR）

| 服务 | 出现次数 |
|------|----------|
| payment | 13 |
| order | 13 |
| notification | 6 |
| inventory | 6 |
| user | 6 |
| shipping | 1 |

## 3. 模型评估结果

构图成功：**200** / 200 条

| 指标 | GAT | GCN |
|------|-----|-----|
| Trace F1 | 0.9313 | 0.8976 |
| Trace AUC | 0.9878 | 0.9817 |
| Root-Cause@1 | 0.4062 | 0.3438 |
| Root-Cause@3 | 0.7812 | 0.7500 |
| Node F1 | 0.4444 | 0.3966 |

## 4. 结论

在 TrainTicket 风格公开格式数据上，预训练 GAT/GCN 模型可完成 Trace 异常分类与根因定位。
GAT 在 Trace 级与根因定位指标上整体优于或持平 GCN，与模拟集结论一致。

原始指标 JSON：`data/processed/public_dataset_results.json`
