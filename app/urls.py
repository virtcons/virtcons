"""
URL configuration for app project.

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
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Основные страницы
    path('', views.chatbot, name='home'),
    path('instructions/', views.instructions, name='instructions'),
    path('feedback/', views.feedback, name='feedback'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('chatbot/<int:chat_id>/', views.chatbot, name='chatbot_chat'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    path('api/chatbot/create/', views.chatbot_create_chat, name='chatbot_create_chat'),
    path('api/chatbot/<int:chat_id>/delete/', views.chatbot_delete_chat, name='chatbot_delete_chat'),
    path('api/chatbot/feedback/', views.chatbot_feedback, name='chatbot_feedback'),
    
    # Авторизация
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Настройки
    path('settings/', views.settings_view, name='settings'),
    path('settings/name/', views.settings_change_name, name='settings_change_name'),
    path('settings/password/', views.settings_change_password, name='settings_change_password'),
    path('settings/email/', views.settings_change_email, name='settings_change_email'),
    
    # Админ-панель
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),
    path('admin-panel/users/<int:user_id>/toggle-role/', views.admin_user_toggle_role, name='admin_user_toggle_role'),
    path('admin-panel/feedback/', views.admin_feedback, name='admin_feedback'),
    path('admin-panel/feedback/<int:feedback_id>/', views.admin_feedback_detail, name='admin_feedback_detail'),
    path('admin-panel/files/', views.admin_files, name='admin_files'),
    path('admin-panel/files/add/', views.admin_file_add, name='admin_file_add'),
    path('admin-panel/files/<str:file_id>/delete/', views.admin_file_delete, name='admin_file_delete'),
    path('admin-panel/logs/', views.admin_logs_view, name='admin_logs_view'),
    path('admin-panel/logs/upload/', views.admin_logs_upload, name='admin_logs_upload'),
    path('admin-panel/logs/download/', views.admin_logs_download, name='admin_logs_download'),
]
