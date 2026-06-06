from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from apps.projects.models import Project
from apps.tasks.models import Task


TEST_PASSWORD = "test-password"


class TaskApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="demo", password=TEST_PASSWORD)
        self.other_user = User.objects.create_user(username="other", password=TEST_PASSWORD)
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.project = Project.objects.create(owner=self.user, name="协同项目")
        self.other_project = Project.objects.create(owner=self.other_user, name="其他项目")

    def test_create_task_in_own_project(self):
        response = self.client.post(
            "/api/tasks/",
            {
                "project": self.project.id,
                "title": "实现任务接口",
                "status": Task.Status.TODO,
                "priority": Task.Priority.HIGH,
            },
            format="json",
        )

        assert response.status_code == 201
        assert response.data["assignee_name"] == "demo"

    def test_reject_task_in_other_users_project(self):
        response = self.client.post(
            "/api/tasks/",
            {
                "project": self.other_project.id,
                "title": "越权任务",
                "status": Task.Status.TODO,
            },
            format="json",
        )

        assert response.status_code == 400

    def test_filter_tasks_by_status_and_keyword(self):
        Task.objects.create(project=self.project, title="接口联调", status=Task.Status.DOING, assignee=self.user)
        Task.objects.create(project=self.project, title="数据库备份", status=Task.Status.TODO, assignee=self.user)

        response = self.client.get("/api/tasks/?status=doing&keyword=接口")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "接口联调"
