# 基于调用链的微服务系统异常检测

毕设项目：AIOps Trace → Service 调用图 → GAT/GCN → 异常检测与根因定位

## 项目结构

```
trace-anomaly-detection/
├── ml/           # Python 数据处理、GNN 训练、FastAPI 推理
├── backend/      # Spring Boot 平台
├── frontend/     # Vue3 可视化
├── data/         # AIOps 原始与处理后数据（模型权重、指标）
└── docs/         # 论文素材、答辩清单
```

## 快速开始

### 1. 准备 AIOps 数据与模型（已转换可跳过）

```bash
cd ml
pip install -r requirements.txt
# 从挑战赛原始数据转换
python aiops_challenge_adapter.py --dates all
# 训练 GAT / GCN
python train.py --model gat --prefix aiops_ --tag aiops
python train.py --model gcn --prefix aiops_ --tag aiops
```

产物：`data/raw/aiops_*.json`、`data/processed/gat_aiops_model.pt`、`data/vocab/aiops_services.json`

### 2. 启动推理服务（端口 8000）

```bash
cd ml
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

启动日志应看到：`Loaded AIOps model`。

### 3. 启动 Spring Boot（端口 8080）

**MySQL（答辩推荐）：**

1. 在 Navicat 中创建空数据库 `trace_anomaly`（utf8mb4）
2. 修改 `backend/src/main/resources/application-mysql.yml` 中的用户名/密码
3. 启动：

```bash
cd backend
mvn spring-boot:run
```

详细步骤见 [docs/mysql-navicat-setup.md](docs/mysql-navicat-setup.md)

**H2 内存库（无需建库）：** 将 `application.yml` 中 `spring.profiles.active` 改为 `h2`。

### 4. 启动 Vue 前端（端口 5173）

```bash
cd frontend
npm install
npm run dev
```

默认登录：`admin` / `admin123`

## 答辩前检查

见 [docs/demo-checklist.md](docs/demo-checklist.md)

## 故障排查

见 [docs/troubleshooting.md](docs/troubleshooting.md)

## 技术栈

- Python: PyTorch Geometric, FastAPI
- Java: Spring Boot 3, MySQL
- Frontend: Vue3, Element Plus, AntV G6, ECharts
- 数据：AIOps Challenge 2020 Trace

## 主要功能

- AIOps Trace 导入 / 随机采样 / JSON 校验
- 实时动态监测（分批灌入并滚动展示）
- GAT 双入口：Trace 异常分类 + 节点级根因定位
- 调用图可视化、传播路径、节点分数
- 批量检测、对比分析、操作日志
- 统计分析、深色模式、导出报告
