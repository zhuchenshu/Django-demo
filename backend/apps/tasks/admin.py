from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "project", "status", "priority", "assignee", "due_date"]
    list_filter = ["status", "priority", "due_date"]
    search_fields = ["title", "description", "project__name"]
