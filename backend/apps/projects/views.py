from django.db.models import Count, Q
from rest_framework import viewsets

from apps.dashboard.services import clear_dashboard_stats

from .models import Project
from .serializers import ProjectSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        queryset = (
            Project.objects.filter(owner=self.request.user)
            .annotate(task_count=Count("tasks"))
            .order_by("-created_at")
        )

        keyword = self.request.query_params.get("keyword")
        if keyword:
            queryset = queryset.filter(Q(name__icontains=keyword) | Q(description__icontains=keyword))

        is_active = self.request.query_params.get("is_active")
        if is_active in ["true", "false"]:
            queryset = queryset.filter(is_active=is_active == "true")

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
        clear_dashboard_stats(self.request.user.id)

    def perform_update(self, serializer):
        serializer.save()
        clear_dashboard_stats(self.request.user.id)

    def perform_destroy(self, instance):
        instance.delete()
        clear_dashboard_stats(self.request.user.id)
