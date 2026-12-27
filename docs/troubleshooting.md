# 故障排查指南

## AI 服务：模型未加载

**现象**：顶栏显示「AI 离线」或「模型未加载」，检测按钮灰色。

**原因**：缺少 AIOps 模型或词表，或 FastAPI 未正确启动。

**解决**：
```bash
# 确认这些文件存在
# data/processed/gat_aiops_model.pt
# data/vocab/aiops_services.json

cd ml
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/health 确认 `model_loaded: true` 且 `active: aiops`。

若模型丢失需重训：
```bash
cd ml
python train.py --model gat --prefix aiops_ --tag aiops
```

---

## 后端连接 MySQL 失败

**现象**：Spring Boot 启动报 `Access denied` 或 `Unknown database`。

**解决**：
1. Navicat 创建空库 `trace_anomaly`（utf8mb4）
2. 检查 `application-mysql.yml` 用户名/密码与 MySQL 一致
3. Docker 用户：`docker-compose.yml` 密码需与 yml 一致（默认 `root`）

---

## 前端白屏

**现象**：浏览器空白，控制台有 import 错误。

**解决**：
```bash
cd frontend
rm -rf node_modules
npm install
npm run dev
```

---

## 端口被占用

**Windows**：
```powershell
netstat -ano | findstr :8080
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

---

## 检测返回 503

**原因**：Python 服务未启动或模型未训练。

**解决**：先启动 uvicorn，确认 `/health` 正常后再检测。

---

## 登录失败

**默认账号**：`admin` / `admin123`

密码由 `DataInitializer` 以 BCrypt 写入。若手动执行过 `schema.sql` 的旧版明文 INSERT，请删除 users 表后重启后端。

---

## 对比分析无数据

需先完成至少 2 条 Trace 的检测，且两条记录属于当前用户（管理员可看全部）。

---

## 深色模式图表不更新

切换主题后刷新页面，或点击仪表盘「刷新」按钮。图表会在主题切换时自动 resize。
