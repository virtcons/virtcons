from django import template

register = template.Library()


@register.filter
def to_mb(value):
    """
    Конвертирует байты в мегабайты.
    Пример: 500 -> 0.0005 МБ, 303 -> 0.0003 МБ
    """
    if value is None:
        return "0 МБ"

    try:
        # Конвертируем в мегабайты
        mb = float(value) / (1024 * 1024)

        # Если меньше 0.001 МБ, показываем с 4 знаками после запятой
        if mb < 0.001:
            formatted = f"{mb:.4f}"
        # Если меньше 0.01 МБ, показываем с 3 знаками
        elif mb < 0.01:
            formatted = f"{mb:.3f}"
        # Если меньше 1 МБ, показываем с 2 знаками
        elif mb < 1:
            formatted = f"{mb:.2f}"
        # Если больше 1 МБ, показываем с 2 знаками
        else:
            formatted = f"{mb:.2f}"

        # Убираем лишние нули в конце, но оставляем минимум один знак после запятой
        if "." in formatted:
            formatted = formatted.rstrip("0").rstrip(".")
            # Если после удаления нулей осталась только точка, добавляем один ноль
            if formatted.endswith("."):
                formatted += "0"
        else:
            formatted += ".0"

        return f"{formatted} МБ"
    except (ValueError, TypeError):
        return "0 МБ"
