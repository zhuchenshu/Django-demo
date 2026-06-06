from django.db.models import Q
from rest_framework import viewsets

from apps.dashboard.services import clear_dashboard_stats

from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer

    def get_queryset(self):
        queryset = (
            Task.objects.select_related("project", "assignee")
            .filter(project__owner=self.request.user)
            .order_by("-created_at")
        )

        project_id = self.request.query_params.get("project")
        if project_id:
            queryset = queryset.filter(project_id=project_id)

        status_value = self.request.query_params.get("status")
        if status_value:
            queryset = queryset.filter(status=status_value)

        priority = self.request.query_params.get("priority")
        if priority:
            queryset = queryset.filter(priority=priority)

        keyword = self.request.query_params.get("keyword")
        if keyword:
            queryset = queryset.filter(Q(title__icontains=keyword) | Q(description__icontains=keyword))

        return queryset

    def perform_create(self, serializer):
        serializer.save(assignee=self.request.user)
        clear_dashboard_stats(self.request.user.id)

    def perform_update(self, serializer):
        serializer.save()
        clear_dashboard_stats(self.request.user.id)

    def perform_destroy(self, instance):
        clear_dashboard_stats(self.request.user.id)
        instance.delete()
