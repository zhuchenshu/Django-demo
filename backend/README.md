# Backend

后端负责提供 REST API，并直接连接 MySQL。

## 关键文件

- `config/settings.py`：数据库、DRF、CORS、认证配置。
- `config/urls.py`：接口路由入口。
- `apps/users/views.py`：登录、退出、当前用户。
- `apps/projects/models.py`：项目模型和索引。
- `apps/projects/views.py`：项目 CRUD、关键词筛选。
- `apps/tasks/models.py`：任务模型、状态枚举、联合索引。
- `apps/tasks/views.py`：任务分页、筛选、搜索和 `select_related`。
- `apps/dashboard/views.py`：统计接口和缓存示例。
- `apps/tasks/management/commands/seed_demo.py`：一键生成学习数据。

## 本地命令

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8000
```

`mysqlclient` 需要本机有 MySQL client 编译依赖。macOS 常见处理方式：

```bash
brew install mysql-client pkg-config
```

测试：

```bash
pytest
```

## 重点理解

Django REST Framework 的数据流：

```text
HTTP 请求 -> URL Router -> ViewSet -> QuerySet -> Serializer -> JSON 响应
```

创建任务时：

```text
前端表单 -> POST /api/tasks/ -> TaskSerializer 校验项目归属 -> TaskViewSet 保存 assignee -> MySQL
```

查询任务时：

```text
GET /api/tasks/?status=doing&keyword=接口
-> 根据 query params 拼 QuerySet
-> select_related 一次查出 project/assignee
-> PageNumberPagination 返回 count/results
```
