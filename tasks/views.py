# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import json
from .models import Project, Task

def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'tasks/signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'tasks/signup.html')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'Account created successfully')
        return redirect('login')
    
    return render(request, 'tasks/signup.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'tasks/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    view_type = request.GET.get('view', 'week')
    projects = Project.objects.filter(user=request.user)
    from django.utils import timezone
    today = timezone.localdate()
    days_since_sunday = today.weekday()  # Monday=0, Sunday=6
    sunday = today - timedelta(days=(days_since_sunday if days_since_sunday < 6 else 0))
    from datetime import time
    end_of_week = sunday + timedelta(days=7)  # Next Sunday
    week_start = timezone.make_aware(datetime.combine(sunday, time(0, 0, 0)), timezone.get_current_timezone())
    week_end = timezone.make_aware(datetime.combine(end_of_week, time(23, 59, 59)), timezone.get_current_timezone())
    for project in projects:
        project.week_tasks = project.tasks.filter(
            best_finished_before__gte=week_start,
            best_finished_before__lte=week_end
        ).exclude(status='done')
    
        project.all_tasks = project.tasks.all()
    context = {
        'projects': projects,
        'view_type': view_type,
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
@csrf_exempt
def create_project(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        project_name = data.get('project')
        
        project = Project.objects.create(user=request.user, project=project_name)
        return JsonResponse({
            'success': True,
            'project_id': project.id,
            'project_name': project.project
        })
    
    return JsonResponse({'success': False})

@login_required
@csrf_exempt
def create_task(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        project_id = data.get('project_id')
        task_name = data.get('task')
        deadline = data.get('deadline')
        
        project = get_object_or_404(Project, id=project_id, user=request.user)
        from django.utils import timezone
        from datetime import datetime
        # Parse deadline string from JS (format: 'YYYY-MM-DDTHH:mm')
        try:
            # Try parsing with seconds
            dt = datetime.strptime(deadline, "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            # Fallback to no seconds
            dt = datetime.strptime(deadline, "%Y-%m-%dT%H:%M")
        aware_deadline = timezone.make_aware(dt, timezone.get_current_timezone())
        task = Task.objects.create(
            project=project,
            task=task_name,
            best_finished_before=aware_deadline
        )
        return JsonResponse({
            'success': True,
            'task_id': task.id,
            'task_name': task.task,
            'status': task.status
        })
    
    return JsonResponse({'success': False})

@login_required
@csrf_exempt
def update_task_status(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        task_id = data.get('task_id')
        new_status = data.get('status')
        
        task = get_object_or_404(Task, id=task_id, project__user=request.user)
        task.status = new_status
        task.save()
        
        return JsonResponse({
            'success': True,
            'finished_at': task.finished_at.isoformat() if task.finished_at else None
        })
    
    return JsonResponse({'success': False})