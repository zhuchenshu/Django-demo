-- Run these after creating sample data.
-- They show how indexes, filters, and joins affect query plans.

EXPLAIN
SELECT t.id, t.title, t.status, p.name AS project_name
FROM tasks_task t
JOIN projects_project p ON p.id = t.project_id
WHERE t.status = 'doing'
ORDER BY t.due_date ASC
LIMIT 20;

EXPLAIN
SELECT t.id, t.title, t.status
FROM tasks_task t
WHERE t.project_id = 1 AND t.status = 'todo'
ORDER BY t.created_at DESC
LIMIT 20;

EXPLAIN
SELECT t.id, t.title
FROM tasks_task t
WHERE t.title LIKE '%接口%'
ORDER BY t.updated_at DESC
LIMIT 20;

-- Full-text indexes are a better choice for large text search scenarios.
-- This demo keeps LIKE search simple so you can compare behavior first.
