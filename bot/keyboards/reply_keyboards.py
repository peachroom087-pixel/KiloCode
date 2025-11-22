"""
Reply клавиатуры для навигации и главного меню
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_menu_keyboard(is_organizer: bool = False) -> ReplyKeyboardMarkup:
    """
    Главное меню бота
    
    Args:
        is_organizer: True если пользователь организатор
        
    Returns:
        Клавиатура главного меню
    """
    kb = ReplyKeyboardBuilder()
    
    # Основные кнопки для всех пользователей
    kb.add(KeyboardButton(text="Зарегистрироваться"))
    kb.add(KeyboardButton(text="Мои ивенты"))
    kb.add(KeyboardButton(text="Подтвердить участие"))
    
    # Дополнительные кнопки для организаторов
    if is_organizer:
        kb.add(KeyboardButton(text="Создать ивент"))
        kb.add(KeyboardButton(text="Изменить ивент"))
    
    # Настройка расположения
    kb.add(KeyboardButton(text="Меню"))  # Всегда доступна
    
    # Расположение: 2 кнопки в ряд
    kb.adjust(2, 2, 1) if is_organizer else kb.adjust(2, 2, 1)
    
    return kb.as_markup(resize_keyboard=True)


def get_navigation_keyboard(back: bool = True, menu: bool = True) -> ReplyKeyboardMarkup:
    """
    Клавиатура навигации для многошаговых процессов
    
    Args:
        back: Показывать кнопку "Назад"
        menu: Показывать кнопку "Меню"
        
    Returns:
        Клавиатура навигации
    """
    kb = ReplyKeyboardBuilder()
    
    if back:
        kb.add(KeyboardButton(text="Назад"))
    
    if menu:
        kb.add(KeyboardButton(text="Меню"))
    
    # Расположение в ряд
    kb.adjust(2 if back and menu else 1)
    
    return kb.as_markup(resize_keyboard=True)


def get_events_management_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура для раздела "Мои ивенты"
    
    Returns:
        Клавиатура управления ивентами
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Назад"))
    kb.add(KeyboardButton(text="Отменить"))
    kb.add(KeyboardButton(text="Меню"))
    
    kb.adjust(2, 1)
    
    return kb.as_markup(resize_keyboard=True)


def get_cancellation_confirmation_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура подтверждения отмены регистрации
    
    Returns:
        Клавиатура подтверждения
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Да"))
    kb.add(KeyboardButton(text="Нет"))
    kb.add(KeyboardButton(text="Назад"))
    
    kb.adjust(2, 1)
    
    return kb.as_markup(resize_keyboard=True)


def get_organizer_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура для режима организатора
    
    Returns:
        Клавиатура организатора
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Назад"))
    kb.add(KeyboardButton(text="Изменить"))
    kb.add(KeyboardButton(text="Участники"))
    kb.add(KeyboardButton(text="Меню"))
    
    kb.adjust(2, 2)
    
    return kb.as_markup(resize_keyboard=True)


def get_confirmation_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура для подтверждения участия
    
    Returns:
        Клавиатура подтверждения
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Да"))
    kb.add(KeyboardButton(text="Нет"))
    kb.add(KeyboardButton(text="Возможно"))
    
    kb.adjust(3)
    
    return kb.as_markup(resize_keyboard=True)


def get_remove_keyboard() -> ReplyKeyboardRemove:
    """
    Убрать клавиатуру
    
    Returns:
        Объект для удаления клавиатуры
    """
    return ReplyKeyboardRemove()


def get_yes_no_keyboard() -> ReplyKeyboardMarkup:
    """
    Простая клавиатура Да/Нет
    
    Returns:
        Клавиатура Да/Нет
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Да"))
    kb.add(KeyboardButton(text="Нет"))
    
    kb.adjust(2)
    
    return kb.as_markup(resize_keyboard=True)


def get_skip_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура с кнопкой "Пропустить"
    
    Returns:
        Клавиатура с возможностью пропуска
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Пропустить"))
    kb.add(KeyboardButton(text="Назад"))
    kb.add(KeyboardButton(text="Меню"))
    
    kb.adjust(2, 1)
    
    return kb.as_markup(resize_keyboard=True)


def get_leave_keyboard() -> ReplyKeyboardMarkup:
    """
    Клавиатура с кнопкой "Оставить"
    
    Returns:
        Клавиатура с возможностью оставить значение
    """
    kb = ReplyKeyboardBuilder()
    
    kb.add(KeyboardButton(text="Оставить"))
    kb.add(KeyboardButton(text="Пропустить"))
    kb.add(KeyboardButton(text="Назад"))
    kb.add(KeyboardButton(text="Меню"))
    
    kb.adjust(2, 2)
    
    return kb.as_markup(resize_keyboard=True)