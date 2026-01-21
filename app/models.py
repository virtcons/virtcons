from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """Расширенная модель пользователя с ролями"""
    ROLE_CHOICES = [
        ('user', 'Обычный пользователь'),
        ('admin', 'Администратор'),
    ]
    
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user',
        verbose_name='Роль'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.username
    
    @property
    def is_administrator(self):
        """Проверка, является ли пользователь администратором"""
        return self.role == 'admin' or self.is_superuser


class Feedback(models.Model):
    """Модель для обратной связи"""
    name = models.CharField(
        max_length=100,
        verbose_name='Имя'
    )
    email = models.EmailField(
        verbose_name='Email'
    )
    subject = models.CharField(
        max_length=200,
        verbose_name='Тема'
    )
    message = models.TextField(
        verbose_name='Сообщение'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name='Прочитано'
    )
    
    class Meta:
        verbose_name = 'Обратная связь'
        verbose_name_plural = 'Обратная связь'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.subject} - {self.name}'


class DocumentFile(models.Model):
    """Модель для файлов в базе данных RAG"""
    file_id = models.CharField(
        max_length=255,
        unique=True,
        verbose_name='ID файла в RAG системе'
    )
    name = models.CharField(
        max_length=255,
        verbose_name='Название файла'
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name='Описание'
    )
    file_content = models.TextField(
        blank=True,
        null=True,
        verbose_name='Содержимое файла'
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_files',
        verbose_name='Загрузил'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )
    
    class Meta:
        verbose_name = 'Файл документа'
        verbose_name_plural = 'Файлы документов'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.name} ({self.file_id})'


class Chat(models.Model):
    """Модель для чатов пользователей"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chats',
        verbose_name='Пользователь'
    )
    title = models.CharField(
        max_length=255,
        default='Новый чат',
        verbose_name='Название чата'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )
    
    class Meta:
        verbose_name = 'Чат'
        verbose_name_plural = 'Чаты'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f'{self.title} - {self.user.username}'


class ChatMessage(models.Model):
    """Модель для сообщений в чатах"""
    ROLE_CHOICES = [
        ('user', 'Пользователь'),
        ('bot', 'Консультант'),
    ]
    
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Чат'
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        verbose_name='Роль'
    )
    content = models.TextField(
        verbose_name='Содержимое'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    
    class Meta:
        verbose_name = 'Сообщение чата'
        verbose_name_plural = 'Сообщения чатов'
        ordering = ['created_at']
    
    def __str__(self):
        return f'{self.role}: {self.content[:50]}...'
