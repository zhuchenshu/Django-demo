from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.dashboard.views import DashboardStatsView
from apps.projects.views import ProjectViewSet
from apps.tasks.views import TaskViewSet
from apps.users.views import LoginView, LogoutView, MeView


router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/logout/", LogoutView.as_view(), name="logout"),
    path("api/auth/me/", MeView.as_view(), name="me"),
    path("api/dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path("api/", include(router.urls)),
]
