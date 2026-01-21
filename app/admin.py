from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Feedback, DocumentFile, Chat, ChatMessage


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Админ-панель для пользователей"""
    list_display = ('username', 'email', 'role', 'is_staff', 'is_superuser', 'created_at')
    list_filter = ('role', 'is_staff', 'is_superuser', 'created_at')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('role',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('role',)}),
    )


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Админ-панель для обратной связи"""
    list_display = ('name', 'email', 'subject', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)
    list_editable = ('is_read',)


@admin.register(DocumentFile)
class DocumentFileAdmin(admin.ModelAdmin):
    """Админ-панель для файлов"""
    list_display = ('name', 'file_id', 'uploaded_by', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'file_id', 'description')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_active',)


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    """Админ-панель для чатов"""
    list_display = ('title', 'user', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title', 'user__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """Админ-панель для сообщений чатов"""
    list_display = ('chat', 'role', 'content_preview', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'chat__title', 'chat__user__username')
    readonly_fields = ('created_at',)
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Содержимое'
