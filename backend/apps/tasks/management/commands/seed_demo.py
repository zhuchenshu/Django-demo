import os
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from apps.projects.models import Project
from apps.tasks.models import Task


class Command(BaseCommand):
    help = "Create demo user, projects, and tasks for local learning."

    def handle(self, *args, **options):
        username = os.getenv("DEMO_USERNAME", "demo")
        demo_password = os.getenv("DEMO_USER_PASSWORD")

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": "demo@example.com",
                "first_name": "Demo",
            },
        )
        if created and demo_password:
            user.set_password(demo_password)
            user.save(update_fields=["password"])

        project_specs = [
            ("前后端协同工作台", "学习 Django REST API 与 Vue 联调。"),
            ("数据库运维演练", "练习 MySQL 权限、备份恢复、慢查询与索引优化。"),
        ]

        projects = []
        for name, description in project_specs:
            project, _ = Project.objects.get_or_create(
                owner=user,
                name=name,
                defaults={"description": description},
            )
            projects.append(project)

        task_specs = [
            (projects[0], "完成登录接口联调", Task.Status.DONE, Task.Priority.HIGH, 1),
            (projects[0], "实现任务列表分页筛选", Task.Status.DOING, Task.Priority.HIGH, 3),
            (projects[0], "补充前端错误提示", Task.Status.TODO, Task.Priority.MEDIUM, 5),
            (projects[1], "开启 MySQL 慢查询日志", Task.Status.DONE, Task.Priority.MEDIUM, 1),
            (projects[1], "编写备份恢复脚本", Task.Status.DOING, Task.Priority.HIGH, 2),
            (projects[1], "分析任务筛选 SQL 执行计划", Task.Status.TODO, Task.Priority.HIGH, 6),
        ]

        for project, title, status, priority, days in task_specs:
            Task.objects.get_or_create(
                project=project,
                title=title,
                defaults={
                    "description": f"{title} 的学习任务，重点看接口字段、数据库索引和错误处理。",
                    "status": status,
                    "priority": priority,
                    "assignee": user,
                    "due_date": date.today() + timedelta(days=days),
                },
            )

        self.stdout.write(self.style.SUCCESS(f"Demo data ready. Login username: {username}"))
