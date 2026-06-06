from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


TEST_PASSWORD = "test-password"


class ProjectApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="demo", password=TEST_PASSWORD)
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

    def test_create_and_list_project(self):
        create_response = self.client.post(
            "/api/projects/",
            {"name": "前后端协同", "description": "接口联调 demo"},
            format="json",
        )

        assert create_response.status_code == 201
        assert create_response.data["owner_name"] == "demo"

        list_response = self.client.get("/api/projects/")

        assert list_response.status_code == 200
        assert list_response.data["count"] == 1
        assert list_response.data["results"][0]["name"] == "前后端协同"
