"""
URL configuration for project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from app.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('run_code/', run_code, name='run_code'),
    path('check_syntax/', check_syntax, name='check_syntax'),
    
    # Admin authentication
    path('admin-login/', admin_login_view, name='admin_login'),
    path('admin-logout/', admin_logout_view, name='admin_logout'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    
    # Question management
    path('add-question/', add_question, name='add_question'),
    path('edit-question/<int:question_id>/', edit_question, name='edit_question'),
    path('delete-question/<int:question_id>/', delete_question, name='delete_question'),
    
    # API endpoints
    path('api/questions/', get_questions, name='get_questions'),
    path('api/test-solution/', test_solution, name='test_solution'),
]
