from rest_framework import serializers

from apps.projects.models import Project

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source="project.name", read_only=True)
    assignee_name = serializers.CharField(source="assignee.username", read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "project",
            "project_name",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "assignee_name",
            "due_date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["assignee", "created_at", "updated_at"]

    def validate_project(self, project: Project):
        request = self.context["request"]
        if project.owner_id != request.user.id:
            raise serializers.ValidationError("不能操作其他用户的项目")
        return project
