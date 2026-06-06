# MySQL 运维学习手册

这个文档配合 demo 使用，覆盖安装、配置、权限、备份恢复、慢查询和 SQL 优化。

## 1. 安装与启动

使用 Docker Compose 启动 MySQL 8.0：

```bash
docker compose up -d mysql
docker compose ps
```

进入数据库：

```bash
docker exec -it task-demo-mysql mysql -uroot -p
```

查看基础配置：

```sql
SHOW VARIABLES LIKE 'character_set_server';
SHOW VARIABLES LIKE 'collation_server';
SHOW VARIABLES LIKE 'slow_query_log';
SHOW VARIABLES LIKE 'long_query_time';
SHOW VARIABLES LIKE 'max_connections';
```

## 2. 权限管理

业务账号：

```sql
SHOW GRANTS FOR 'task_app'@'%';
```

只读账号：

```sql
SHOW GRANTS FOR 'task_readonly'@'%';
```

验证只读账号不能写：

```bash
mysql -hlocalhost -P3306 -utask_readonly -p task_demo
```

```sql
SELECT COUNT(*) FROM tasks_task;
INSERT INTO projects_project(name, description, owner_id, is_active, created_at, updated_at)
VALUES ('should fail', '', 1, 1, NOW(), NOW());
```

## 3. 备份与恢复

备份：

```bash
./db/scripts/backup.sh
```

恢复：

```bash
./db/scripts/restore.sh db/backup/task_demo_YYYYmmdd_HHMMSS.sql
```

备份参数说明：

- `--single-transaction`：适合 InnoDB，备份时尽量减少锁表影响。
- `--routines`：包含存储过程和函数。
- `--triggers`：包含触发器。

## 4. 慢查询

本 demo 在 `docker-compose.yml` 中开启了慢查询：

```text
--slow-query-log=ON
--long-query-time=0.2
```

查看日志：

```bash
./db/scripts/show-slow-log.sh
```

也可以在 MySQL 中确认：

```sql
SHOW VARIABLES LIKE 'slow_query_log%';
SHOW VARIABLES LIKE 'long_query_time';
```

## 5. EXPLAIN 优化

执行示例：

```bash
mysql -hlocalhost -P3306 -utask_app -p task_demo < db/sql/explain-examples.sql
```

重点看这些字段：

- `type`：访问类型，`ALL` 往往意味着全表扫描。
- `key`：实际使用的索引。
- `rows`：预计扫描行数。
- `Extra`：是否出现 `Using filesort`、`Using temporary`。

任务列表接口对应查询：

```sql
EXPLAIN
SELECT t.id, t.title, t.status, p.name AS project_name
FROM tasks_task t
JOIN projects_project p ON p.id = t.project_id
WHERE t.status = 'doing'
ORDER BY t.due_date ASC
LIMIT 20;
```

## 6. 常见故障排查

连接不上：

```bash
docker compose ps
docker logs task-demo-mysql
```

权限不足：

```sql
SHOW GRANTS FOR 'task_app'@'%';
```

字符乱码：

```sql
SHOW VARIABLES LIKE 'character_set%';
SHOW VARIABLES LIKE 'collation%';
```

查询卡顿：

```sql
SHOW PROCESSLIST;
EXPLAIN SELECT ...;
```

锁等待：

```sql
SHOW ENGINE INNODB STATUS\G
```
