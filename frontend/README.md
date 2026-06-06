# Frontend

前端是一个 Vue 3 工作台，用来联调 Django REST API。

## 关键文件

- `src/api/http.ts`：Axios 实例、Token 请求头、统一错误处理。
- `src/api/tasks.ts`：任务接口类型和请求函数。
- `src/stores/auth.ts`：登录状态、token 持久化、退出登录。
- `src/router/index.ts`：登录拦截。
- `src/views/LoginView.vue`：登录页。
- `src/views/WorkspaceView.vue`：项目、任务、筛选、统计、状态更新。

## 本地命令

```bash
npm install
npm run dev
```

Vite 会把 `/api` 代理到本机后端开发服务，所以前端代码里只需要请求 `/api/tasks/`。

## 联调链路

登录：

```text
LoginView -> auth store -> POST /api/auth/login/ -> 保存 token -> 跳转工作台
```

任务列表：

```text
WorkspaceView -> fetchTasks(filters) -> GET /api/tasks/ -> 渲染 results/count
```

改状态：

```text
点击完成按钮 -> PATCH /api/tasks/:id/ -> 后端更新 MySQL -> 前端重新拉列表和统计
```
