# 答辩前 5 分钟检查清单

按顺序执行，全部通过即可上台演示。

## 1. 环境准备

- [ ] MySQL 已启动，数据库 `trace_anomaly` 已创建
- [ ] Python 3.10+ 已安装依赖（含 PyTorch / PyG）
- [ ] Node.js 18+、JDK 17+、Maven 已就绪
- [ ] 确认存在 AIOps 模型：
  - `data/processed/gat_aiops_model.pt`
  - `data/vocab/aiops_services.json`
  - `data/raw/aiops_test.json`

## 2. 启动三端服务

```bash
# 终端 1 - AI 推理（AIOps 模型）
cd ml
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000

# 终端 2 - Spring Boot
cd backend
mvn spring-boot:run

# 终端 3 - 前端
cd frontend
npm run dev
```

启动日志应看到：`Loaded AIOps model`（不要再出现 synthetic）。

## 3. 健康检查

| 检查项 | 地址 | 期望结果 |
|--------|------|----------|
| AI 健康 | http://localhost:8000/health | `model_loaded: true`, `active: aiops` |
| AI 模型 | http://localhost:8000/model | `version: GAT-AIOps-v1`，含 metrics |
| 后端健康 | http://localhost:8080/api/health | `ready: true` |
| 前端 | http://localhost:5173 | 登录页正常 |

## 4. 功能演示路径（约 4 分钟）

1. 登录 `admin` / `admin123`
2. 顶栏显示 **系统就绪**
3. 仪表盘确认模型信息：Trace F1 / Root@1 / GAT vs GCN 对比有数值
4. **一键检测** → 详情页调用图 + 传播路径可见
5. **实时监测** → 自动或手动推进几批 → 调用图与趋势图更新
6. **历史记录** → 勾选多条批量删除 / 勾选 2 条对比
7. **统计分析** → 图表有数据；切换深色模式正常

## 5. 常见问题速查

见 [troubleshooting.md](troubleshooting.md)
