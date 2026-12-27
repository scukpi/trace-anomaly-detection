# 系统架构说明

## 课题

基于调用链的微服务系统异常检测方法研究（AIOps 真实数据）

## 整体架构

```
AIOps Trace → 图构建/特征 → GAT/GCN 模型
                              ↓
                    FastAPI 推理服务 (:8000)
                              ↓
                    Spring Boot 平台 (:8080)
                              ↓
                    Vue3 可视化 (:5173)
```

## 端口

| 服务 | 端口 |
|------|------|
| FastAPI | 8000 |
| Spring Boot | 8080 |
| Vue Dev Server | 5173 |
| MySQL | 3306 |

## 默认账号

- 用户名: admin
- 密码: admin123

## 模型与数据

| 文件 | 说明 |
|------|------|
| `data/processed/gat_aiops_model.pt` | 主推理模型 |
| `data/processed/gcn_aiops_model.pt` | 对比基线 |
| `data/vocab/aiops_services.json` | 服务词表 |
| `data/raw/aiops_*.json` | 适配后的 Trace 数据集 |

## 主要 API

### Python FastAPI
- `GET /health` — 健康检查
- `GET /model` — 模型信息与指标
- `POST /detect` — 异常检测
- `POST /validate` — Trace 校验

### Spring Boot
- `POST /api/auth/login` — 登录
- `POST /api/trace/upload` — 上传 Trace
- `POST /api/trace/generate` — 从 AIOps 随机采样 1 条入库
- `GET /api/trace/sample-aiops` — 预览 1 条（不入库）
- `POST /api/trace/batch-detect` — 随机导入并检测一批
- `POST /api/trace/import-aiops` — 分批导入（支持 offset）
- `POST /api/trace/batch-delete` — 批量删除
- `POST /api/trace/{id}/detect` — 触发检测
- `GET /api/results` — 检测结果列表
- `GET /api/dashboard/summary` — 仪表盘摘要
