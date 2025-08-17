# models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Project(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    project = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.project

    class Meta:
        ordering = ['created_at']

class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    task = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    best_finished_before = models.DateTimeField()
    finished_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return self.task

    def save(self, *args, **kwargs):
        if self.status == 'done' and not self.finished_at:
            self.finished_at = timezone.now()
        elif self.status != 'done':
            self.finished_at = None
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['best_finished_before']