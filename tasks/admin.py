from django.contrib import admin
from .models import Project, Task

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['project', 'user', 'created_at']
    list_filter = ['created_at', 'user']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['task', 'project', 'status', 'best_finished_before', 'finished_at']
    list_filter = ['status', 'created_at', 'project']
    search_fields = ['task', 'project__project']