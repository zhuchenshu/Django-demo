# Django Demo: Task Ops

一个用于学习“前后端协同开发 + Django 接口开发 + MySQL 运维 + Docker 部署”的完整示例项目。

项目包含一个任务协作工作台：用户登录后可以查看项目、创建任务、筛选任务、更新任务状态，并查看仪表盘统计。它不是纯玩具代码，而是刻意覆盖了日常业务开发里常见的分层、接口约定、权限校验、数据库初始化、备份恢复和线上部署流程。

## 技术栈

| 层级 | 技术 |
| --- | --- |
| 后端 | Django 4.2、Django REST Framework、Token Authentication、Gunicorn |
| 前端 | Vue 3、Vite、TypeScript、Pinia、Axios |
| 数据库 | MySQL 8.0、utf8mb4、慢查询日志、权限账号、备份恢复脚本 |
| 部署 | Docker、Docker Compose、Nginx 反向代理 |
| 测试 | pytest、pytest-django、DRF APITestCase |

## 功能模块

- 用户认证：登录、退出、获取当前用户。
- 项目管理：项目列表、创建、更新、删除。
- 任务管理：任务列表、分页、状态筛选、关键词搜索、优先级、截止时间。
- 仪表盘：统计项目数、任务数、不同状态任务数量。
- 数据初始化：一条命令生成 demo 用户、项目和任务数据。
- 数据库运维：MySQL 初始化、权限隔离、备份、恢复、慢查询查看、EXPLAIN 练习 SQL。

默认 demo 账号由后端初始化命令生成。用户名默认是 `demo`，密码从 `.env` 里的 `DEMO_USER_PASSWORD` 读取。

这个账号只用于学习演示，不要复用到真实生产项目。仓库不会保存任何真实登录密码。

## 目录结构

```text
.
├── backend/                  # Django REST API
│   ├── apps/
│   │   ├── users/            # 登录、退出、当前用户
│   │   ├── projects/         # 项目模型、序列化、接口
│   │   ├── tasks/            # 任务模型、筛选、权限校验
│   │   └── dashboard/        # 统计接口与缓存
│   ├── config/               # Django settings、urls、wsgi
│   ├── Dockerfile
│   └── entrypoint.sh         # migrate、seed_demo、启动 gunicorn
├── frontend/                 # Vue 3 工作台
│   ├── src/api/              # Axios 请求封装和接口模块
│   ├── src/stores/           # Pinia 登录态
│   ├── src/views/            # 登录页、工作台页
│   ├── Dockerfile
│   └── nginx.conf            # 前端静态文件 + /api 反向代理
├── db/
│   ├── init/                 # MySQL 首次初始化脚本
│   ├── scripts/              # 备份、恢复、慢查询脚本
│   └── sql/                  # EXPLAIN 练习 SQL
├── docs/                     # 学习路线和 MySQL 运维手册
├── docker-compose.yml        # 本地 MySQL 开发环境
├── docker-compose.prod.yml   # 生产 Docker 部署
└── .env.example              # 环境变量模板，不包含真实密码
```

## 架构说明

```mermaid
flowchart LR
    Browser["Browser / Vue"] --> Nginx["Nginx container"]
    Nginx --> Static["Vue static files"]
    Nginx -->|/api, /admin| Django["Django + DRF container"]
    Django --> MySQL["MySQL 8 container"]
```

前端和后端的协同点：

- 前端通过 `frontend/src/api/http.ts` 统一配置 Axios。
- 登录后 token 存在 Pinia store，并自动放入 `Authorization: Token <token>`。
- 后端通过 DRF ViewSet 暴露 REST API，统一返回 JSON。
- Nginx 在生产环境中托管前端静态文件，并把 `/api/` 和 `/admin/` 转发到 Django。

## 关键代码阅读顺序

建议按这个顺序读代码：

1. `backend/config/settings.py`：Django、DRF、CORS、MySQL 配置。
2. `backend/config/urls.py`：API 路由和 ViewSet 注册。
3. `backend/apps/projects/models.py`：项目表结构、索引和用户关系。
4. `backend/apps/tasks/models.py`：任务状态、优先级、联合索引。
5. `backend/apps/tasks/serializers.py`：前后端字段约定和项目权限校验。
6. `backend/apps/tasks/views.py`：分页、筛选、搜索、`select_related`。
7. `frontend/src/api/http.ts`：请求拦截、token、错误处理。
8. `frontend/src/stores/auth.ts`：登录态管理。
9. `frontend/src/views/WorkspaceView.vue`：页面如何调用接口完成业务动作。
10. `db/scripts/backup.sh`、`db/scripts/restore.sh`：数据库备份恢复。

## 本地开发

### 1. 准备环境变量

```bash
cp .env.example .env
```

编辑 `.env`，把所有 `replace-*` 改成本机自己的值。`.env` 已加入 `.gitignore`，不要提交。

### 2. 启动 MySQL

```bash
docker compose up -d mysql
docker compose ps
```

### 3. 启动后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8000
```

后端地址：

```text
http://localhost:8000
```

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端地址：

```text
http://localhost:5173
```

## 常用接口

| 方法 | 地址 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/login/` | 登录，返回 token |
| POST | `/api/auth/logout/` | 退出登录 |
| GET | `/api/auth/me/` | 当前用户 |
| GET | `/api/projects/` | 项目列表 |
| POST | `/api/projects/` | 创建项目 |
| GET | `/api/tasks/?status=doing&keyword=接口` | 任务筛选 |
| POST | `/api/tasks/` | 创建任务 |
| PATCH | `/api/tasks/:id/` | 更新任务 |
| DELETE | `/api/tasks/:id/` | 删除任务 |
| GET | `/api/dashboard/stats/` | 仪表盘统计 |

登录测试：

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"${DEMO_USERNAME}\",\"password\":\"${DEMO_USER_PASSWORD}\"}"
```

## Docker 生产部署

生产部署使用 `docker-compose.prod.yml`，包含三个容器：

- `mysql`：MySQL 8.0，保存业务数据。
- `backend`：Django + Gunicorn，启动时自动执行迁移和 demo 数据初始化。
- `frontend`：Nginx + Vue 静态资源，同时反向代理 `/api/` 和 `/admin/`。

### 1. 上传代码

把代码放到服务器目录，例如：

```bash
/home/work/task-ops-demo
```

### 2. 创建生产 `.env`

服务器上创建 `.env`，不要提交到 GitHub。

```bash
cd /home/work/task-ops-demo
cp .env.example .env
```

然后把这些变量改成真实值：

```dotenv
DJANGO_SECRET_KEY=
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=<SERVER_HOST>,localhost
CORS_ALLOWED_ORIGINS=http://<SERVER_HOST>
CSRF_TRUSTED_ORIGINS=http://<SERVER_HOST>

MYSQL_DATABASE=task_demo
MYSQL_USER=task_app
MYSQL_PASSWORD=
MYSQL_ROOT_PASSWORD=
MYSQL_READONLY_USER=task_readonly
MYSQL_READONLY_PASSWORD=
MYSQL_HOST=mysql
MYSQL_PORT=3306

DEMO_USERNAME=demo
DEMO_USER_PASSWORD=
```

### 3. 启动服务

```bash
cd /home/work/task-ops-demo
sudo docker compose -f docker-compose.prod.yml up -d --build
```

### 4. 检查状态

```bash
sudo docker compose -f docker-compose.prod.yml ps
sudo docker compose -f docker-compose.prod.yml logs -n 100 backend
sudo docker compose -f docker-compose.prod.yml logs -n 100 mysql
sudo docker compose -f docker-compose.prod.yml logs -n 100 frontend
```

正常状态：

- `task-demo-mysql` 为 `healthy`。
- `task-demo-backend` 为 `Up`。
- `task-demo-frontend` 为 `Up`，并映射到服务器 HTTP 端口。

### 5. 验证访问

服务器本机验证：

```bash
curl -i http://localhost/
curl -i -X POST http://localhost/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"${DEMO_USERNAME}\",\"password\":\"${DEMO_USER_PASSWORD}\"}"
```

公网验证：

```bash
curl -i http://<SERVER_HOST>/
curl -i -X POST http://<SERVER_HOST>/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"${DEMO_USERNAME}\",\"password\":\"${DEMO_USER_PASSWORD}\"}"
```

如果服务器本机 `localhost:80` 正常，但公网访问超时，优先检查云服务器安全组是否放行 TCP 80。

## Docker 运维命令

```bash
cd /home/work/task-ops-demo

# 查看容器
sudo docker compose -f docker-compose.prod.yml ps

# 查看日志
sudo docker compose -f docker-compose.prod.yml logs -f backend
sudo docker compose -f docker-compose.prod.yml logs -f mysql
sudo docker compose -f docker-compose.prod.yml logs -f frontend

# 重启
sudo docker compose -f docker-compose.prod.yml restart

# 重新构建并启动
sudo docker compose -f docker-compose.prod.yml up -d --build

# 停止服务，不删除数据卷
sudo docker compose -f docker-compose.prod.yml down
```

## MySQL 运维

备份：

```bash
./db/scripts/backup.sh
```

恢复：

```bash
./db/scripts/restore.sh db/backup/task_demo_YYYYmmdd_HHMMSS.sql
```

查看慢查询：

```bash
./db/scripts/show-slow-log.sh
```

更多 MySQL 练习见：

- `docs/mysql-runbook.md`
- `db/sql/explain-examples.sql`

## 测试

```bash
cd backend
source .venv/bin/activate
pytest
```

测试覆盖点：

- 登录接口成功和失败场景。
- 项目创建和列表。
- 任务创建、跨用户项目权限校验。
- 任务状态和关键词筛选。

## 提交安全检查

提交到 GitHub 前确认：

- `.env` 没有被提交。
- `backend/.venv/` 没有被提交。
- `frontend/node_modules/` 没有被提交。
- `frontend/dist/` 没有被提交。
- `db/backup/` 没有被提交。
- 文档里使用 `<SERVER_HOST>` 这类占位符。
- 不提交服务器密码、数据库真实密码、GitHub token、SSH 私钥。

可以用下面的命令做一次快速扫描：

```bash
git status --short
git grep -n "replace-with-real-value" || true
```

如果发现真实服务器地址、真实口令、访问令牌或私钥，先改掉再提交。
