# Navicat 连接 MySQL 指南

## 一、你需要做什么

**只需在 Navicat 里创建一个空数据库**，表不用手动建，Spring Boot 启动时会自动创建。

| 步骤 | 操作 |
|------|------|
| 1 | 打开 Navicat，连接本地 MySQL |
| 2 | 右键 → 新建数据库 |
| 3 | 数据库名：`trace_anomaly` |
| 4 | 字符集：`utf8mb4`，排序规则：`utf8mb4_general_ci` |
| 5 | 修改后端密码配置（见下文） |
| 6 | 启动 Spring Boot |

---

## 二、Navicat 连接参数

| 字段 | 值 |
|------|-----|
| 连接名 | 随意，如 `本地MySQL` |
| 主机 | `localhost` 或 `127.0.0.1` |
| 端口 | `3306` |
| 用户名 | `root`（或你的 MySQL 账号） |
| 密码 | 你的 MySQL 密码 |

连接成功后，**新建数据库** `trace_anomaly` 即可。

---

## 三、修改后端数据库密码

编辑 [`backend/src/main/resources/application-mysql.yml`](../backend/src/main/resources/application-mysql.yml)：

```yaml
spring:
  datasource:
    username: root          # 改成你的 MySQL 用户名
    password: 你的密码     # 改成 Navicat 里用的密码
```

---

## 四、启动后端

```bash
cd backend
mvn spring-boot:run
```

首次启动会自动创建 3 张表：

- `users` — 用户表
- `trace_record` — Trace 上传记录
- `detection_result` — 检测结果

默认管理员账号（程序自动创建）：

- 用户名：`admin`
- 密码：`admin123`

---

## 五、可选：用 Docker 启动 MySQL

若本地未安装 MySQL，可用 Docker（会自动建库，密码已配好）：

```bash
docker-compose up -d
```

此时 Navicat 连接参数：

| 字段 | 值 |
|------|-----|
| 主机 | `localhost` |
| 端口 | `3306` |
| 用户名 | `root` |
| 密码 | `root123` |
| 数据库 | `trace_anomaly`（Docker 已自动创建） |

`application-mysql.yml` 中默认密码 `root123` 与 Docker 一致，无需修改。

---

## 六、不想用 MySQL 时

编辑 [`application.yml`](../backend/src/main/resources/application.yml)：

```yaml
spring:
  profiles:
    active: h2   # 改为 h2，无需 Navicat
```

---

## 七、手动建表（可选）

若不想依赖 JPA 自动建表，可在 Navicat 中对 `trace_anomaly` 执行：

[`backend/src/main/resources/schema.sql`](../backend/src/main/resources/schema.sql)

一般**不需要**手动执行，启动后端即可。
