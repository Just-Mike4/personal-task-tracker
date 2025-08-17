from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('api/create-project/', views.create_project, name='create_project'),
    path('api/create-task/', views.create_task, name='create_task'),
    path('api/update-task-status/', views.update_task_status, name='update_task_status'),
]