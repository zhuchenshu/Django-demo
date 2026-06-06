from django.core.cache import cache
from django.db.models import Count
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.projects.models import Project
from apps.tasks.models import Task


class DashboardStatsView(APIView):
    def get(self, request):
        cache_key = f"dashboard_stats:{request.user.id}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        task_scope = Task.objects.filter(project__owner=request.user)
        status_rows = task_scope.values("status").annotate(total=Count("id"))
        status_counts = {row["status"]: row["total"] for row in status_rows}

        payload = {
            "project_count": Project.objects.filter(owner=request.user, is_active=True).count(),
            "task_count": task_scope.count(),
            "todo_count": status_counts.get(Task.Status.TODO, 0),
            "doing_count": status_counts.get(Task.Status.DOING, 0),
            "done_count": status_counts.get(Task.Status.DONE, 0),
        }
        cache.set(cache_key, payload, timeout=30)
        return Response(payload)
