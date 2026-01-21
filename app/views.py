from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from gigachat import GigaChat
from .models import User, Feedback, DocumentFile, Chat, ChatMessage
from .forms import (
    FeedbackForm,
    UserRegistrationForm,
    DocumentFileForm,
    ChangePasswordForm,
    ChangeEmailForm,
    ChangeNameForm,
)
import json
import os
import requests
import uuid


def home(request):
    return render(request, "home.html")


def instructions(request):
    return render(request, "instructions.html")


def feedback(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback_obj = form.save()
        messages.success(
            request, "Спасибо за ваше обращение! Мы свяжемся с вами в ближайшее время."
        )
        return redirect("feedback")
    else:
        form = FeedbackForm()

    return render(request, "feedback.html", {"form": form})


# Страница с LLM чат-консультантом
@login_required
def chatbot(request, chat_id=None):
    """Страница чат-консультанта с поддержкой чатов"""
    user = request.user
    chats = Chat.objects.filter(user=user).order_by("-updated_at")

    current_chat = None
    chat_messages = []

    if chat_id:
        try:
            current_chat = Chat.objects.get(id=chat_id, user=user)
            chat_messages = ChatMessage.objects.filter(chat=current_chat).order_by(
                "created_at"
            )
        except Chat.DoesNotExist:
            messages.error(request, "Чат не найден.")
            return redirect("chatbot")
    elif chats.exists():
        # Если есть чаты, но не выбран конкретный, берем последний
        current_chat = chats.first()
        chat_messages = ChatMessage.objects.filter(chat=current_chat).order_by(
            "created_at"
        )

    return render(
        request,
        "chatbot.html",
        {"chats": chats, "current_chat": current_chat, "chat_messages": chat_messages},
    )


# API endpoint для чат-консультанта
@csrf_exempt
@login_required
@require_http_methods(["POST"])
def chatbot_api(request):
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "")
        chat_id = data.get("chat_id", None)

        if not user_message:
            return JsonResponse({"error": "Сообщение не может быть пустым"}, status=400)

        # Получаем или создаем чат
        if chat_id:
            try:
                chat = Chat.objects.get(id=chat_id, user=request.user)
            except Chat.DoesNotExist:
                return JsonResponse({"error": "Чат не найден"}, status=404)
        else:
            # Создаем новый чат
            chat = Chat.objects.create(
                user=request.user,
                title=user_message[:50] if len(user_message) > 50 else user_message,
            )
            chat_id = chat.id

        # Сохраняем сообщение пользователя
        user_msg = ChatMessage.objects.create(
            chat=chat, role="user", content=user_message
        )

        response_text = get_llm_response(user_message)

        if response_text and response_text.startswith("Извините, произошла ошибка"):
            return JsonResponse(
                {"error": response_text, "chat_id": chat_id}, status=500
            )

        bot_msg = ChatMessage.objects.create(
            chat=chat, role="bot", content=response_text
        )

        chat.save()

        return JsonResponse({"response": response_text, "chat_id": chat_id})

    except json.JSONDecodeError:
        return JsonResponse({"error": "Неверный формат данных"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def chatbot_feedback(request):
    """API endpoint для сохранения feedback от пользователей"""
    try:
        data = json.loads(request.body)
        correct_answer = data.get("correct_answer", "").strip()

        # Записываем только правильные ответы (если они не пустые)
        if correct_answer:
            # Сохраняем в logs.txt (в корне проекта)
            project_root = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            )
            logs_file_path = os.path.join(project_root, "logs.txt")

            os.makedirs(os.path.dirname(logs_file_path), exist_ok=True)

            with open(logs_file_path, "a", encoding="utf-8") as f:
                f.write(correct_answer + "\n")

        return JsonResponse({"status": "success"})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def get_llm_response(message):
    """
    Функция для получения ответа от LLM Gigachat.
    Использует RAG систему с файлами из базы данных.
    """
    KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="

    try:
        # Инициализация Gigachat
        giga = GigaChat(credentials=KEY, verify_ssl_certs=False)

        # Получение токена
        giga.get_token()
        access_token = giga.token

        if not access_token:
            return "Извините, не удалось получить токен доступа к API."

        # Получаем список всех файлов из Gigachat API
        file_ids = []
        try:
            url = "https://gigachat.devices.sberbank.ru/api/v1/files"
            headers = {
                "Accept": "application/json",
                "Authorization": f"Bearer {access_token}",
            }
            response = requests.get(url, headers=headers, verify=False)

            if response.status_code == 200:
                gigachat_files_data = response.json()
                # Обрабатываем различные форматы ответа API
                if isinstance(gigachat_files_data, dict):
                    if "data" in gigachat_files_data:
                        files_list = gigachat_files_data["data"]
                    elif "files" in gigachat_files_data:
                        files_list = gigachat_files_data["files"]
                    else:
                        files_list = []
                elif isinstance(gigachat_files_data, list):
                    files_list = gigachat_files_data
                else:
                    files_list = []

                # Извлекаем ID всех файлов
                logs_file_id = None
                other_file_ids = []

                for file in files_list:
                    if isinstance(file, dict) and "id" in file:
                        file_id = file["id"]
                        if file_id:
                            # Проверяем, является ли файл logs.txt
                            if file.get("filename") == "logs.txt":
                                logs_file_id = file_id
                            else:
                                other_file_ids.append(file_id)

                # logs.txt должен быть первым в списке
                if logs_file_id:
                    file_ids = [logs_file_id] + other_file_ids
                else:
                    file_ids = other_file_ids
        except Exception:
            pass

        # Отправка сообщения в LLM
        message_data = {
            "role": "user",
            "content": message,
        }

        # Добавляем attachments только если есть файлы
        if file_ids:
            message_data["attachments"] = file_ids

        result = giga.chat(
            {
                "function_call": "auto",
                "messages": [message_data],
                "temperature": 0.1,
            }
        )

        # Возвращаем ответ от LLM
        if hasattr(result, "choices") and len(result.choices) > 0:
            if hasattr(result.choices[0], "message") and hasattr(
                result.choices[0].message, "content"
            ):
                return result.choices[0].message.content
            else:
                return f"Ошибка: неожиданный формат ответа от LLM."
        else:
            return f"Ошибка: пустой ответ от LLM."

    except Exception as e:
        return f"Извините, произошла ошибка при обработке запроса: {str(e)}"


# ============ АВТОРИЗАЦИЯ ============


def login_view(request):
    """Вход в систему"""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            next_url = request.GET.get("next", "home")
            return redirect(next_url)
        else:
            messages.error(request, "Неверное имя пользователя или пароль.")

    return render(request, "auth/login.html")


def register_view(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно!")
            return redirect("home")
    else:
        form = UserRegistrationForm()

    return render(request, "auth/register.html", {"form": form})


@login_required
def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, "Вы успешно вышли из системы.")
    return redirect("home")


# ============ НАСТРОЙКИ ============


@login_required
def settings_view(request):
    """Страница настроек пользователя"""
    name_form = None
    password_form = None
    email_form = None

    name_form = ChangeNameForm(request.user)
    password_form = ChangePasswordForm(request.user)
    email_form = ChangeEmailForm(request.user)

    return render(
        request,
        "settings.html",
        {
            "user": request.user,
            "name_form": name_form,
            "password_form": password_form,
            "email_form": email_form,
        },
    )


@login_required
def settings_change_name(request):
    """Изменение имени и фамилии"""
    if request.method == "POST":
        name_form = ChangeNameForm(request.user, request.POST)
        if name_form.is_valid():
            name_form.save()
            messages.success(request, "Имя и фамилия успешно обновлены.")
            return redirect("settings")
    else:
        name_form = ChangeNameForm(request.user)

    password_form = ChangePasswordForm(request.user)
    email_form = ChangeEmailForm(request.user)

    return render(
        request,
        "settings.html",
        {
            "user": request.user,
            "name_form": name_form,
            "password_form": password_form,
            "email_form": email_form,
            "active_tab": "account",
        },
    )


@login_required
def settings_change_password(request):
    """Смена пароля"""
    if request.method == "POST":
        password_form = ChangePasswordForm(request.user, request.POST)
        if password_form.is_valid():
            password_form.save()
            messages.success(request, "Пароль успешно изменен.")
            return redirect("settings")
    else:
        password_form = ChangePasswordForm(request.user)

    name_form = ChangeNameForm(request.user)
    email_form = ChangeEmailForm(request.user)

    return render(
        request,
        "settings.html",
        {
            "user": request.user,
            "name_form": name_form,
            "password_form": password_form,
            "email_form": email_form,
            "active_tab": "password",
        },
    )


@login_required
def settings_change_email(request):
    """Смена email"""
    if request.method == "POST":
        email_form = ChangeEmailForm(request.user, request.POST)
        if email_form.is_valid():
            email_form.save()
            messages.success(request, "Email успешно изменен.")
            return redirect("settings")
    else:
        email_form = ChangeEmailForm(request.user)

    name_form = ChangeNameForm(request.user)
    password_form = ChangePasswordForm(request.user)

    return render(
        request,
        "settings.html",
        {
            "user": request.user,
            "name_form": name_form,
            "password_form": password_form,
            "email_form": email_form,
            "active_tab": "email",
        },
    )


# ============ АДМИН-ПАНЕЛЬ ============


def admin_required(view_func):
    """Декоратор для проверки прав администратора"""

    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Необходима авторизация.")
            return redirect("login")
        if not request.user.is_administrator:
            messages.error(request, "У вас нет прав доступа к этой странице.")
            return redirect("home")
        return view_func(request, *args, **kwargs)

    return wrapper


@admin_required
def admin_dashboard(request):
    """Главная страница админ-панели"""
    # Получаем количество файлов из Gigachat API
    total_files = 0
    active_files = 0
    try:
        KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
        giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
        giga.get_token()
        access_token = giga.token

        # Получаем файлы из API
        url = "https://gigachat.devices.sberbank.ru/api/v1/files"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}",
        }
        response = requests.get(url, headers=headers, verify=False)

        if response.status_code == 200:
            try:
                gigachat_files_data = response.json()
                # Обрабатываем различные форматы ответа API
                if isinstance(gigachat_files_data, dict):
                    if "data" in gigachat_files_data:
                        files_list = gigachat_files_data["data"]
                    elif "files" in gigachat_files_data:
                        files_list = gigachat_files_data["files"]
                    else:
                        files_list = []
                elif isinstance(gigachat_files_data, list):
                    files_list = gigachat_files_data
                else:
                    files_list = []

                total_files = len(files_list)
                active_files = total_files
            except json.JSONDecodeError:
                pass
    except Exception:
        pass

    stats = {
        "total_users": User.objects.count(),
        "total_feedback": Feedback.objects.count(),
        "unread_feedback": Feedback.objects.filter(is_read=False).count(),
        "total_files": total_files,
        "active_files": active_files,
    }
    return render(request, "admin/dashboard.html", {"stats": stats})


@admin_required
def admin_users(request):
    """Управление пользователями"""
    users = User.objects.all().order_by("-created_at")
    return render(request, "admin/users.html", {"users": users})


@admin_required
def admin_user_toggle_role(request, user_id):
    """Изменение роли пользователя"""
    user = get_object_or_404(User, id=user_id)

    if user.id == request.user.id:
        messages.error(request, "Вы не можете изменить свою собственную роль.")
        return redirect("admin_users")

    if user.role == "admin":
        user.role = "user"
        messages.success(
            request, f"Пользователь {user.username} теперь обычный пользователь."
        )
    else:
        user.role = "admin"
        messages.success(request, f"Пользователь {user.username} теперь администратор.")

    user.save()
    return redirect("admin_users")


@admin_required
def admin_feedback(request):
    """Просмотр обратной связи"""
    feedback_list = Feedback.objects.all().order_by("-created_at")
    return render(request, "admin/feedback.html", {"feedback_list": feedback_list})


@admin_required
def admin_feedback_detail(request, feedback_id):
    """Детали обратной связи"""
    feedback_obj = get_object_or_404(Feedback, id=feedback_id)
    feedback_obj.is_read = True
    feedback_obj.save()
    return render(request, "admin/feedback_detail.html", {"feedback": feedback_obj})


@admin_required
def admin_files(request):
    """Управление файлами"""
    # Получаем файлы из Gigachat API
    gigachat_files = []
    total_size = 0
    limit_mb = 80
    limit_bytes = limit_mb * 1024 * 1024  # 80 MB в байтах

    try:
        KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
        giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
        giga.get_token()
        access_token = giga.token

        url = "https://gigachat.devices.sberbank.ru/api/v1/files"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}",
        }
        response = requests.get(url, headers=headers, verify=False)

        if response.status_code == 200:
            try:
                gigachat_files_data = response.json()
                # Обрабатываем различные форматы ответа API
                if isinstance(gigachat_files_data, dict):
                    # Если ответ - объект с ключом data
                    if "data" in gigachat_files_data:
                        gigachat_files = gigachat_files_data["data"]
                    # Если ответ - объект с ключом files
                    elif "files" in gigachat_files_data:
                        gigachat_files = gigachat_files_data["files"]
                    # Если сам объект содержит массив
                    elif isinstance(gigachat_files_data, list):
                        gigachat_files = gigachat_files_data
                elif isinstance(gigachat_files_data, list):
                    gigachat_files = gigachat_files_data

                from datetime import datetime

                for file in gigachat_files:
                    if "created_at" in file and isinstance(
                        file["created_at"], (int, float)
                    ):
                        file["created_at_datetime"] = datetime.fromtimestamp(
                            file["created_at"]
                        )
                    # Подсчитываем общий размер
                    if "bytes" in file and isinstance(file["bytes"], (int, float)):
                        total_size += file["bytes"]
            except json.JSONDecodeError:
                pass
        else:
            messages.warning(
                request,
                f"Ошибка при получении файлов из Gigachat API: {response.status_code}",
            )
    except Exception as e:
        messages.warning(
            request, f"Не удалось загрузить файлы из Gigachat API: {str(e)}"
        )

    # Вычисляем процент использования
    usage_percent = (total_size / limit_bytes * 100) if limit_bytes > 0 else 0
    remaining_bytes = max(0, limit_bytes - total_size)

    return render(
        request,
        "admin/files.html",
        {
            "gigachat_files": gigachat_files,
            "total_size": total_size,
            "limit_bytes": limit_bytes,
            "limit_mb": limit_mb,
            "usage_percent": usage_percent,
            "remaining_bytes": remaining_bytes,
        },
    )


@admin_required
def admin_file_create(request):
    """Создание нового файла"""
    if request.method == "POST":
        form = DocumentFileForm(request.POST)
        if form.is_valid():
            file_obj = form.save(commit=False)
            file_obj.uploaded_by = request.user
            if not file_obj.file_id:
                file_obj.file_id = str(uuid.uuid4())
            file_obj.save()
            messages.success(request, "Файл успешно создан.")
            return redirect("admin_files")
    else:
        form = DocumentFileForm()

    return render(
        request, "admin/file_form.html", {"form": form, "title": "Создать файл"}
    )


@admin_required
def admin_file_edit(request, file_id):
    """Редактирование файла"""
    file_obj = get_object_or_404(DocumentFile, id=file_id)

    if request.method == "POST":
        form = DocumentFileForm(request.POST, instance=file_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Файл успешно обновлен.")
            return redirect("admin_files")
    else:
        form = DocumentFileForm(instance=file_obj)

    return render(
        request,
        "admin/file_form.html",
        {"form": form, "file": file_obj, "title": "Редактировать файл"},
    )


@admin_required
def admin_file_delete(request, file_id):
    """Удаление файла из Gigachat API"""
    if request.method == "POST":
        try:
            KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
            giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
            giga.get_token()
            access_token = giga.token

            url = f"https://gigachat.devices.sberbank.ru/api/v1/files/{file_id}/delete"
            headers = {
                "Accept": "application/json",
                "Authorization": f"Bearer {access_token}",
            }
            response = requests.post(url, headers=headers, verify=False)

            if response.status_code == 200:
                messages.success(
                    request, f"Файл {file_id} успешно удален из Gigachat API."
                )
            else:
                messages.error(
                    request, f"Ошибка при удалении файла: {response.status_code}"
                )
        except Exception as e:
            messages.error(request, f"Ошибка при удалении файла: {str(e)}")

        return redirect("admin_files")

    return render(request, "admin/file_delete.html", {"file_id": file_id})


@admin_required
def admin_file_add(request):
    """Добавление файла в Gigachat API"""
    if request.method == "POST":
        if "file" not in request.FILES:
            messages.error(request, "Файл не был загружен.")
            return redirect("admin_files")

        uploaded_file = request.FILES["file"]

        try:
            KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
            giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
            giga.get_token()

            import tempfile
            import os

            with tempfile.NamedTemporaryFile(
                delete=False, suffix=os.path.splitext(uploaded_file.name)[1]
            ) as tmp_file:
                for chunk in uploaded_file.chunks():
                    tmp_file.write(chunk)
                tmp_file_path = tmp_file.name

            try:
                # Загружаем файл через API
                with open(tmp_file_path, "rb") as f:
                    result = giga.upload_file(f)

                messages.success(
                    request,
                    f'Файл "{uploaded_file.name}" успешно загружен в Gigachat API.',
                )
                if hasattr(result, "id"):
                    messages.info(request, f"ID файла: {result.id}")
            finally:
                # Удаляем временный файл
                if os.path.exists(tmp_file_path):
                    os.remove(tmp_file_path)

        except Exception as e:
            messages.error(request, f"Ошибка при загрузке файла: {str(e)}")

        return redirect("admin_files")

    return render(request, "admin/file_add.html")


@admin_required
def admin_logs_view(request):
    """Просмотр logs.txt"""
    project_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    )
    logs_file_path = os.path.join(project_root, "logs.txt")

    logs_content = ""
    file_exists = os.path.exists(logs_file_path)

    if file_exists:
        try:
            with open(logs_file_path, "r", encoding="utf-8") as f:
                logs_content = f.read()
        except Exception as e:
            messages.error(request, f"Ошибка при чтении файла: {str(e)}")

    # Получаем дату последнего обновления из Gigachat API
    last_updated = None
    try:
        KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
        giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
        giga.get_token()
        access_token = giga.token

        if access_token:
            url = "https://gigachat.devices.sberbank.ru/api/v1/files"
            headers = {
                "Accept": "application/json",
                "Authorization": f"Bearer {access_token}",
            }
            response = requests.get(url, headers=headers, verify=False)

            if response.status_code == 200:
                gigachat_files_data = response.json()
                files_list = []
                if isinstance(gigachat_files_data, dict):
                    if "data" in gigachat_files_data:
                        files_list = gigachat_files_data["data"]
                    elif "files" in gigachat_files_data:
                        files_list = gigachat_files_data["files"]
                elif isinstance(gigachat_files_data, list):
                    files_list = gigachat_files_data

                for file in files_list:
                    if isinstance(file, dict) and file.get("filename") == "logs.txt":
                        created_at = file.get("created_at")
                        if created_at:
                            from datetime import datetime

                            last_updated = datetime.fromtimestamp(created_at)
                        break
    except Exception:
        pass

    return render(
        request,
        "admin/logs.html",
        {
            "logs_content": logs_content,
            "file_exists": file_exists,
            "logs_file_path": logs_file_path,
            "last_updated": last_updated,
        },
    )


@admin_required
def admin_logs_upload(request):
    """Загрузка или обновление logs.txt в Gigachat API"""
    if request.method != "POST":
        messages.error(request, "Неверный метод запроса.")
        return redirect("admin_logs_view")

    # Определяем путь к файлу logs.txt
    project_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    )
    logs_file_path = os.path.join(project_root, "logs.txt")

    # Проверяем путь к файлу
    if not os.path.exists(logs_file_path):
        alt_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs.txt"
        )
        if os.path.exists(alt_path):
            logs_file_path = alt_path
        else:
            messages.error(
                request,
                f"Файл logs.txt не найден. Проверенные пути: {logs_file_path}, {alt_path}",
            )
            return redirect("admin_logs_view")

    try:
        # Проверяем, что файл не пустой
        file_size = os.path.getsize(logs_file_path)
        if file_size == 0:
            messages.warning(request, "Файл logs.txt пуст. Загрузка не выполнена.")
            return redirect("admin_logs_view")

        KEY = "MDE5YjhiNDAtNjAwMS03NTg1LTg0MmQtNmEwMDdiZDVmZmJlOmZhOTFmM2Q4LTU2OTctNDE2Zi1iNmQ5LTI4MDhhMzI2YzYwNA=="
        giga = GigaChat(credentials=KEY, verify_ssl_certs=False)
        giga.get_token()
        access_token = giga.token

        if not access_token:
            messages.error(request, "Не удалось получить токен доступа к API.")
            return redirect("admin_logs_view")

        # Проверяем, существует ли logs.txt в Gigachat API
        url = "https://gigachat.devices.sberbank.ru/api/v1/files"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}",
        }
        response = requests.get(url, headers=headers, verify=False)

        logs_file_id = None
        if response.status_code == 200:
            gigachat_files_data = response.json()
            files_list = []
            if isinstance(gigachat_files_data, dict):
                if "data" in gigachat_files_data:
                    files_list = gigachat_files_data["data"]
                elif "files" in gigachat_files_data:
                    files_list = gigachat_files_data["files"]
            elif isinstance(gigachat_files_data, list):
                files_list = gigachat_files_data

            for file in files_list:
                if isinstance(file, dict) and file.get("filename") == "logs.txt":
                    logs_file_id = file.get("id")
                    break

        # Если файл существует, удаляем его перед загрузкой нового
        if logs_file_id:
            delete_url = f"https://gigachat.devices.sberbank.ru/api/v1/files/{logs_file_id}/delete"
            delete_response = requests.post(delete_url, headers=headers, verify=False)
            if delete_response.status_code == 200:
                messages.info(request, "Старый файл logs.txt удален из Gigachat API.")
            else:
                messages.warning(
                    request,
                    f"Не удалось удалить старый файл. Статус: {delete_response.status_code}",
                )

        # Загружаем новый файл
        with open(logs_file_path, "rb") as f:
            result = giga.upload_file(f)

        if result:
            file_id = None
            if hasattr(result, "id_"):
                file_id = result.id_
            elif hasattr(result, "id"):
                file_id = result.id
            elif hasattr(result, "file_id"):
                file_id = result.file_id

            messages.success(
                request,
                f"Файл logs.txt успешно загружен/обновлен в Gigachat API. Размер: {file_size} байт",
            )
            if file_id:
                messages.info(request, f"ID файла: {file_id}")
        else:
            messages.error(request, "Не удалось загрузить файл. Результат пустой.")

    except Exception as e:
        messages.error(request, f"Ошибка при загрузке файла: {str(e)}")

    return redirect("admin_logs_view")


@admin_required
def admin_logs_download(request):
    """Скачивание файла logs.txt"""
    # Определяем путь к файлу logs.txt
    project_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    )
    logs_file_path = os.path.join(project_root, "logs.txt")

    # Проверяем путь к файлу
    if not os.path.exists(logs_file_path):
        # Пробуем альтернативный путь (в директории app)
        alt_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs.txt"
        )
        if os.path.exists(alt_path):
            logs_file_path = alt_path
        else:
            messages.error(request, "Файл logs.txt не найден.")
            return redirect("admin_logs_view")

    try:
        with open(logs_file_path, "rb") as f:
            response = HttpResponse(f.read(), content_type="text/plain; charset=utf-8")
            response["Content-Disposition"] = 'attachment; filename="logs.txt"'
            return response
    except Exception as e:
        messages.error(request, f"Ошибка при скачивании файла: {str(e)}")
        return redirect("admin_logs_view")


@login_required
@csrf_exempt
@require_http_methods(["POST"])
def chatbot_create_chat(request):
    """Создание нового чата"""
    try:
        data = json.loads(request.body)
        title = data.get("title", "Новый чат")

        chat = Chat.objects.create(user=request.user, title=title)

        return JsonResponse(
            {"status": "success", "chat_id": chat.id, "title": chat.title}
        )
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@login_required
@csrf_exempt
@require_http_methods(["POST"])
def chatbot_delete_chat(request, chat_id):
    """Удаление чата"""
    try:
        chat = Chat.objects.get(id=chat_id, user=request.user)
        chat.delete()
        return JsonResponse({"status": "success"})
    except Chat.DoesNotExist:
        return JsonResponse({"error": "Чат не найден"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
