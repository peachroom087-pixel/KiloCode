"""
Валидация данных для Telegram-бота
"""

import re
from typing import Optional, Any
from datetime import datetime, timedelta


def validate_event_title(title: str) -> tuple[bool, str]:
    """
    Валидация названия ивента
    
    Args:
        title: Название ивента
        
    Returns:
        Tuple[is_valid, error_message]
    """
    if not title or not title.strip():
        return False, "Название не может быть пустым"
    
    title = title.strip()
    
    if len(title) < 3:
        return False, "Название должно содержать минимум 3 символа"
    
    if len(title) > 100:
        return False, "Название не должно превышать 100 символов"
    
    return True, ""


def validate_event_date(date_str: str) -> tuple[bool, str]:
    """
    Валидация даты ивента
    
    Args:
        date_str: Строка с датой в формате YYYY-MM-DD HH:MM
        
    Returns:
        Tuple[is_valid, error_message]
    """
    if not date_str or not date_str.strip():
        return False, "Дата не может быть пустой"
    
    date_str = date_str.strip()
    
    # Проверяем формат
    try:
        event_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    except ValueError:
        try:
            event_date = datetime.strptime(date_str, "%d.%m.%Y %H:%M")
        except ValueError:
            return False, "Неверный формат даты. Используйте: 2025-12-01 18:00"
    
    # Проверяем, что дата в будущем
    now = datetime.now()
    if event_date <= now:
        return False, "Дата ивента должна быть в будущем"
    
    # Проверяем, что дата не слишком далеко в будущем (максимум 2 года)
    max_future = now + timedelta(days=730)
    if event_date > max_future:
        return False, "Дата ивента не может быть позже чем через 2 года"
    
    return True, ""


def validate_participant_limit(limit_str: str) -> tuple[bool, Optional[int], str]:
    """
    Валидация лимита участников
    
    Args:
        limit_str: Строка с лимитом
        
    Returns:
        Tuple[is_valid, parsed_limit, error_message]
    """
    if not limit_str or not limit_str.strip():
        return True, None, ""
    
    limit_str = limit_str.strip()
    
    try:
        limit = int(limit_str)
    except ValueError:
        return False, None, "Лимит должен быть числом"
    
    if limit < 1:
        return False, None, "Лимит должен быть положительным числом"
    
    if limit > 1000:
        return False, None, "Лимит не может превышать 1000 участников"
    
    return True, limit, ""


def validate_user_name(name: str) -> tuple[bool, str]:
    """
    Валидация имени пользователя
    
    Args:
        name: Имя пользователя
        
    Returns:
        Tuple[is_valid, error_message]
    """
    if not name or not name.strip():
        return False, "Имя не может быть пустым"
    
    name = name.strip()
    
    if len(name) < 2:
        return False, "Имя должно содержать минимум 2 символа"
    
    if len(name) > 50:
        return False, "Имя не должно превышать 50 символов"
    
    # Проверяем на недопустимые символы
    if not re.match(r'^[а-яёa-zA-Z0-9\s\-_]+$', name):
        return False, "Имя содержит недопустимые символы"
    
    return True, ""


def sanitize_callback_data(data: str, max_length: int = 64) -> str:
    """
    Санитизация callback_data для соблюдения лимита размера
    
    Args:
        data: Исходные данные
        max_length: Максимальная длина (по умолчанию 64 байта)
        
    Returns:
        Санитизированная строка
    """
    if len(data.encode('utf-8')) <= max_length:
        return data
    
    # Если данные слишком длинные, обрезаем
    truncated = data
    while len(truncated.encode('utf-8')) > max_length - 3:  # Оставляем место для "..."
        truncated = truncated[:-1]
    
    return truncated + "..."


def validate_user_id(user_id: Any) -> tuple[bool, str]:
    """
    Валидация ID пользователя
    
    Args:
        user_id: ID пользователя
        
    Returns:
        Tuple[is_valid, error_message]
    """
    try:
        uid = int(user_id)
        if uid <= 0:
            return False, "ID пользователя должен быть положительным числом"
        return True, ""
    except (ValueError, TypeError):
        return False, "Некорректный ID пользователя"


def validate_event_id(event_id: Any) -> tuple[bool, str]:
    """
    Валидация ID ивента
    
    Args:
        event_id: ID ивента
        
    Returns:
        Tuple[is_valid, error_message]
    """
    if not event_id:
        return False, "ID ивента не может быть пустым"
    
    # ID может быть строкой или числом
    event_id_str = str(event_id).strip()
    
    if not event_id_str:
        return False, "ID ивента не может быть пустым"
    
    # Проверяем длину
    if len(event_id_str) > 50:
        return False, "ID ивента слишком длинный"
    
    return True, ""


def validate_confirmation_status(status: str) -> tuple[bool, str]:
    """
    Валидация статуса подтверждения
    
    Args:
        status: Статус подтверждения
        
    Returns:
        Tuple[is_valid, error_message]
    """
    valid_statuses = {'confirmed', 'declined', 'maybe', 'pending'}
    
    if not status or not status.strip():
        return False, "Статус не может быть пустым"
    
    status = status.strip().lower()
    
    if status not in valid_statuses:
        return False, f"Недопустимый статус. Допустимые: {', '.join(valid_statuses)}"
    
    return True, ""