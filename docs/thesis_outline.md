# 论文素材 — 基于调用链的微服务系统异常检测方法研究

## 摘要

本文针对微服务系统中异常检测与故障定位问题，提出一种基于调用链图神经网络的异常检测方法。该方法将 Trace 调用链转换为 Service 级有向调用图，融合服务标识、响应耗时、状态码及拓扑结构等多维节点特征，采用图注意力网络（GAT）实现 Trace 级异常判别与节点级根因定位的双任务学习。在此基础上，设计并实现了包含数据处理、模型推理、结果存储与可视化分析的完整系统。实验在 AIOps 挑战赛真实调用链数据上开展，结果表明所提方法 Trace 分类 F1 约达 0.90、AUC 约达 0.98，并与 GCN 基线完成系统对比。

**关键词**：微服务；调用链；异常检测；图神经网络；根因定位

---

## 第4章 基于调用图的 Trace 表示方法

### 4.1 Trace 数据模型

微服务系统中，一次用户请求对应一条 Trace，由多个 Span 组成。每个 Span 记录：

- `spanId` / `parentSpanId`：调用父子关系
- `serviceName`：所属微服务
- `duration`：调用耗时
- `status`：调用状态（OK/ERROR）

### 4.2 Service 级调用图构建

给定 Trace $T$，构建有向图 $G=(V,E)$：

- **节点** $V$：Trace 内去重后的服务集合
- **边** $E$：若服务 $A$ 调用了服务 $B$，则存在有向边 $(A,B)$

同一服务多个 Span 聚合规则：
- duration 取最大值
- status 存在 ERROR 则标记为 ERROR

### 4.3 节点特征向量

每个节点 $v_i$ 的特征向量 $\mathbf{x}_i \in \mathbb{R}^6$：

| 特征 | 含义 |
|------|------|
| service_id | 服务整数编码（模型内 Embedding） |
| duration_norm | $\log(1+duration)/10$ |
| status | ERROR=1, OK=0 |
| in_degree | 入度 |
| out_degree | 出度 |
| depth | 调用树深度 |

---

## 第5章 基于 GAT 的异常检测与根因定位

### 5.1 模型结构

```
Input (x, edge_index)
  → Service Embedding (32-dim)
  → Concat 数值特征
  → GATConv × 2 (4 heads)
  → 节点分类头 → node_logits
  → Global Mean Pool → 图分类头 → trace_logits
```

### 5.2 双任务损失函数

$$\mathcal{L} = \alpha \cdot \mathcal{L}_{trace} + (1-\alpha) \cdot \mathcal{L}_{node}$$

其中 $\mathcal{L}_{trace}$ 为 Trace 级 BCE 损失，$\mathcal{L}_{node}$ 为节点级 BCE 损失，$\alpha=0.5$。

### 5.3 异常传播路径推断

1. 取节点异常概率最高者为根因服务
2. 沿调用图反向 BFS 至入口服务
3. 输出传播路径供运维分析

---

## 第7章 实验设计

### 7.1 数据集

- AIOps 挑战赛真实 Trace（适配后约 1320 条，异常/正常按策略采样，70/15/15 划分）
- 服务词表约 16 类（docker_/db_/os_ 等）

### 7.2 评价指标

| 层级 | 指标 |
|------|------|
| Trace | Accuracy, Precision, Recall, F1, AUC |
| Node | Node-F1, Root-Cause@1, Root-Cause@3 |

### 7.3 对比实验

| 实验 | 内容 |
|------|------|
| 主实验 | GAT vs GCN |
| 消融1 | 去掉 status 特征 |
| 消融2 | 仅 Trace 分类（无节点任务） |
| 消融3 | GAT 1层 vs 2层 |

### 7.4 实验结果

| 指标 | GAT | GCN |
|------|-----|-----|
| Trace Accuracy | 0.9293 | 0.9293 |
| Trace F1 | 0.9028 | 0.9014 |
| Trace AUC | 0.9860 | 0.9802 |
| Node F1 | 0.6286 | 0.7484 |
| Root-Cause@1 | 0.4583 | 0.7917 |
| Root-Cause@3 | 0.9444 | 0.9722 |

结论：Trace 级检测两者均较强；根因定位上 GCN Root@1 更优，GAT Root@3 仍可达较高水平。详见 `docs/aiops_experiment.md`。

---

## 创新点

1. 提出 Service 级微服务调用图表示，将 Trace 序列转化为可学习的图结构
2. 设计 GAT 双任务学习框架，同时完成 Trace 异常判别与节点级根因定位
3. 融合服务标识、耗时、状态、拓扑等多维节点特征
4. 构建可视化调用链分析平台，支持异常传播路径展示

---

## 答辩 PPT 要点

1. 研究背景：微服务运维难题
2. 问题定义：Trace 异常检测 + 根因定位
3. 方法：调用图构建 → GAT 双任务
4. 系统演示：上传 → 检测 → 可视化
5. 实验对比：GAT vs GCN
6. 总结与展望
