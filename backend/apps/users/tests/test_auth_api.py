from django.contrib.auth.models import User
from rest_framework.test import APITestCase


TEST_PASSWORD = "test-password"


class AuthApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="demo", password=TEST_PASSWORD)

    def test_login_returns_token_and_user(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "demo", "password": TEST_PASSWORD},
            format="json",
        )

        assert response.status_code == 200
        assert response.data["token"]
        assert response.data["user"]["username"] == "demo"

    def test_login_rejects_wrong_password(self):
        response = self.client.post(
            "/api/auth/login/",
            {"username": "demo", "password": "bad-password"},
            format="json",
        )

        assert response.status_code == 400
