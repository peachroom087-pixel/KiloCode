"""
Inline клавиатуры для выбора действий и навигации
"""

import base64
import json
from typing import List, Optional, Dict, Any
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def create_callback_data(action: str, **kwargs) -> str:
    """
    Создание оптимизированной callback_data (максимум 64 байта)
    
    Args:
        action: Основное действие
        **kwargs: Дополнительные параметры
        
    Returns:
        Строка callback_data
    """
    data = {"a": action}
    for key, value in kwargs.items():
        data[key[0]] = str(value)  # Сокращаем ключи до одного символа
        
    # Кодируем в base64 для экономии места
    json_str = json.dumps(data, separators=(',', ':'))
    encoded = base64.b64encode(json_str.encode()).decode()
    return f"{action}:{encoded}"


def parse_callback_data(callback_data: str) -> Dict[str, str]:
    """
    Парсинг callback_data
    
    Args:
        callback_data: Строка callback_data
        
    Returns:
        Словарь с параметрами
    """
    parts = callback_data.split(":", 1)
    if len(parts) == 2:
        try:
            decoded = base64.b64decode(parts[1]).decode()
            return json.loads(decoded)
        except:
            return {"a": parts[0]}
    return {"a": callback_data}


def get_events_list_keyboard(events: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """
    Клавиатура со списком ивентов для выбора
    
    Args:
        events: Список ивентов с полями id, title, date
        
    Returns:
        Клавиатура выбора ивента
    """
    kb = InlineKeyboardBuilder()
    
    for event in events:
        # Сокращаем название для экономии места
        title = event.get('title', 'Без названия')[:20]
        date = event.get('date', '')
        callback_data = create_callback_data(
            "event_select", 
            eid=event.get('id'), 
            t=title
        )
        
        kb.add(InlineKeyboardButton(
            text=f"{title} - {date}",
            callback_data=callback_data
        ))
    
    # Кнопки навигации
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(1, 2)
    
    return kb.as_markup()


def get_event_actions_keyboard(event_id: str, can_cancel: bool = False) -> InlineKeyboardMarkup:
    """
    Клавиатура действий с ивентом
    
    Args:
        event_id: ID ивента
        can_cancel: Можно ли отменить регистрацию
        
    Returns:
        Клавиатура действий
    """
    kb = InlineKeyboardBuilder()
    
    if can_cancel:
        callback_data = create_callback_data("cancel_reg", eid=event_id)
        kb.add(InlineKeyboardButton(
            text="Отменить регистрацию",
            callback_data=callback_data
        ))
    
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(1, 2)
    
    return kb.as_markup()


def get_registration_confirmation_keyboard(event_id: str) -> InlineKeyboardMarkup:
    """
    Клавиатура подтверждения регистрации
    
    Args:
        event_id: ID ивента
        
    Returns:
        Клавиатура подтверждения
    """
    kb = InlineKeyboardBuilder()
    
    confirm_data = create_callback_data("confirm_reg", eid=event_id)
    calendar_data = create_callback_data("add_calendar", eid=event_id)
    reminder_data = create_callback_data("set_reminder", eid=event_id)
    
    kb.add(InlineKeyboardButton(text="Подтвердить", callback_data=confirm_data))
    kb.add(InlineKeyboardButton(text="Добавить в календарь", callback_data=calendar_data))
    kb.add(InlineKeyboardButton(text="Напомнить", callback_data=reminder_data))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(2, 1, 1)
    
    return kb.as_markup()


def get_cancellation_confirmation_keyboard(event_id: str) -> InlineKeyboardMarkup:
    """
    Клавиатура подтверждения отмены регистрации
    
    Args:
        event_id: ID ивента
        
    Returns:
        Клавиатура подтверждения отмены
    """
    kb = InlineKeyboardBuilder()
    
    confirm_data = create_callback_data("confirm_cancel", eid=event_id)
    deny_data = create_callback_data("deny_cancel", eid=event_id)
    
    kb.add(InlineKeyboardButton(text="Да", callback_data=confirm_data))
    kb.add(InlineKeyboardButton(text="Нет", callback_data=deny_data))
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    
    kb.adjust(2, 1)
    
    return kb.as_markup()


def get_organizer_events_keyboard(events: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """
    Клавиатура для организатора - выбор ивента для изменения
    
    Args:
        events: Список ивентов
        
    Returns:
        Клавиатура выбора ивента для организатора
    """
    kb = InlineKeyboardBuilder()
    
    for event in events:
        title = event.get('title', 'Без названия')[:20]
        callback_data = create_callback_data("edit_event", eid=event.get('id'))
        
        kb.add(InlineKeyboardButton(
            text=f"Изменить: {title}",
            callback_data=callback_data
        ))
    
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(1, 2)
    
    return kb.as_markup()


def get_edit_field_keyboard(field_name: str, event_id: str) -> InlineKeyboardMarkup:
    """
    Клавиатура выбора поля для изменения
    
    Args:
        field_name: Название поля (title, date, limit, image)
        event_id: ID ивента
        
    Returns:
        Клавиатура выбора поля
    """
    kb = InlineKeyboardBuilder()
    
    # Кнопки действий с полем
    leave_data = create_callback_data("leave_field", eid=event_id, f=field_name)
    skip_data = create_callback_data("skip_field", eid=event_id, f=field_name)
    
    kb.add(InlineKeyboardButton(text="Изменить", callback_data=f"edit_{field_name}"))
    kb.add(InlineKeyboardButton(text="Оставить", callback_data=leave_data))
    
    # Для некоторых полей можно пропустить
    if field_name in ['image']:
        kb.add(InlineKeyboardButton(text="Пропустить", callback_data=skip_data))
    
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(2, 1, 2)
    
    return kb.as_markup()


def get_edit_confirmation_keyboard(event_id: str, changes_count: int) -> InlineKeyboardMarkup:
    """
    Клавиатура подтверждения изменений ивента
    
    Args:
        event_id: ID ивента
        changes_count: Количество изменений
        
    Returns:
        Клавиатура подтверждения
    """
    kb = InlineKeyboardBuilder()
    
    confirm_data = create_callback_data("confirm_edit", eid=event_id)
    
    kb.add(InlineKeyboardButton(text=f"Подтвердить ({changes_count} изменений)", callback_data=confirm_data))
    kb.add(InlineKeyboardButton(text="Посмотреть изменения", callback_data="view_changes"))
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(1, 1, 2)
    
    return kb.as_markup()


def get_participation_confirmation_keyboard(event_id: str) -> InlineKeyboardMarkup:
    """
    Клавиатура подтверждения участия в ивенте
    
    Args:
        event_id: ID ивента
        
    Returns:
        Клавиатура подтверждения участия
    """
    kb = InlineKeyboardBuilder()
    
    yes_data = create_callback_data("confirm_yes", eid=event_id)
    no_data = create_callback_data("confirm_no", eid=event_id)
    maybe_data = create_callback_data("confirm_maybe", eid=event_id)
    
    kb.add(InlineKeyboardButton(text="Да", callback_data=yes_data))
    kb.add(InlineKeyboardButton(text="Нет", callback_data=no_data))
    kb.add(InlineKeyboardButton(text="Возможно", callback_data=maybe_data))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(3, 1)
    
    return kb.as_markup()


def get_event_details_keyboard(event_id: str, can_edit: bool = False) -> InlineKeyboardMarkup:
    """
    Клавиатура деталей ивента
    
    Args:
        event_id: ID ивента
        can_edit: Можно ли редактировать ивент
        
    Returns:
        Клавиатура деталей ивента
    """
    kb = InlineKeyboardBuilder()
    
    if can_edit:
        participants_data = create_callback_data("view_participants", eid=event_id)
        edit_data = create_callback_data("start_edit", eid=event_id)
        
        kb.add(InlineKeyboardButton(text="Участники", callback_data=participants_data))
        kb.add(InlineKeyboardButton(text="Изменить", callback_data=edit_data))
    
    kb.add(InlineKeyboardButton(text="Назад", callback_data="back"))
    kb.add(InlineKeyboardButton(text="Меню", callback_data="main_menu"))
    
    kb.adjust(2, 2)
    
    return kb.as_markup()