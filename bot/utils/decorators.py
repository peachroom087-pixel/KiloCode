"""
Декораторы для Telegram-бота
Защита от спама, проверка прав доступа, идемпотентность
"""

import asyncio
import time
from typing import Callable, Any, Dict, Optional
from functools import wraps
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, User


# Хранилище для дебаунса
_debounce_storage: Dict[str, float] = {}


def debounce(timeout: float = 2.0):
    """
    Декоратор для защиты от спама кнопок
    
    Args:
        timeout: Время в секундах между нажатиями
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Определяем ключ для дебаунса
            key = f"{func.__name__}"
            
            # Проверяем время последнего вызова
            now = time.time()
            if key in _debounce_storage:
                last_call = _debounce_storage[key]
                if now - last_call < timeout:
                    # Слишком быстро - игнорируем
                    return
            
            # Обновляем время последнего вызова
            _debounce_storage[key] = now
            
            # Выполняем функцию
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_organizer(func: Callable):
    """
    Декоратор для проверки прав организатора
    
    Args:
        func: Функция-обработчик
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Извлекаем пользователя
        user = None
        for arg in args:
            if isinstance(arg, (Message, CallbackQuery)):
                user = arg.from_user
                break
        
        if not user:
            return
        
        # Проверяем права организатора
        if not await is_organizer(user.id):
            error_msg = "❌ У вас нет прав для выполнения этого действия."
            
            # Отправляем сообщение об ошибке
            for arg in args:
                if isinstance(arg, Message):
                    await arg.answer(error_msg)
                    break
                elif isinstance(arg, CallbackQuery):
                    await arg.answer(error_msg, show_alert=True)
                    break
            
            return
        
        return await func(*args, **kwargs)
    return wrapper


def require_active_state(*allowed_states):
    """
    Декоратор для проверки активного состояния FSM
    
    Args:
        *allowed_states: Допустимые состояния
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Извлекаем состояние
            state = None
            for arg in args:
                if isinstance(arg, FSMContext):
                    state = arg
                    break
            
            if not state:
                return
            
            current_state = await state.get_state()
            
            # Проверяем, является ли текущее состояние допустимым
            if current_state not in allowed_states:
                # Возвращаем пользователя в главное меню
                await state.clear()
                await show_main_menu_warning(state)
                return
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def idempotent(action_key: str, timeout: float = 300.0):
    """
    Декоратор для обеспечения идемпотентности операций
    
    Args:
        action_key: Ключ операции для отслеживания
        timeout: Таймаут для очистки отслеживания (в секундах)
    """
    def decorator(func: Callable):
        # Хранилище для отслеживания операций
        operation_storage: Dict[str, float] = {}
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Создаем уникальный ключ операции
            user_id = None
            for arg in args:
                if isinstance(arg, (Message, CallbackQuery)):
                    user_id = arg.from_user.id
                    break
            
            if not user_id:
                return
            
            unique_key = f"{user_id}:{action_key}"
            now = time.time()
            
            # Проверяем, не выполнялась ли уже эта операция
            if unique_key in operation_storage:
                last_execution = operation_storage[unique_key]
                if now - last_execution < timeout:
                    # Операция уже выполнялась недавно - игнорируем
                    return
            
            # Выполняем операцию
            result = await func(*args, **kwargs)
            
            # Отмечаем операцию как выполненную
            operation_storage[unique_key] = now
            
            # Очищаем старые записи
            old_keys = [k for k, v in operation_storage.items() 
                       if now - v > timeout]
            for k in old_keys:
                del operation_storage[k]
            
            return result
        return wrapper
    return decorator


def rate_limit(calls: int = 5, period: float = 60.0):
    """
    Декоратор для ограничения частоты вызовов
    
    Args:
        calls: Максимальное количество вызовов
        period: Период в секундах
    """
    def decorator(func: Callable):
        # Хранилище для отслеживания вызовов
        call_storage: Dict[int, list] = {}
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Получаем пользователя
            user_id = None
            for arg in args:
                if isinstance(arg, (Message, CallbackQuery)):
                    user_id = arg.from_user.id
                    break
            
            if not user_id:
                return
            
            now = time.time()
            
            # Получаем список вызовов для пользователя
            user_calls = call_storage.get(user_id, [])
            
            # Удаляем старые вызовы
            user_calls = [call_time for call_time in user_calls 
                         if now - call_time < period]
            
            # Проверяем лимит
            if len(user_calls) >= calls:
                # Превышен лимит - отправляем предупреждение
                for arg in args:
                    if isinstance(arg, Message):
                        await arg.answer(
                            f"⏰ Слишком много запросов. Подождите {int(period/60)} минут."
                        )
                        break
                return
            
            # Добавляем текущий вызов
            user_calls.append(now)
            call_storage[user_id] = user_calls
            
            # Очищаем старые записи для других пользователей
            all_old_keys = []
            for uid, calls_list in call_storage.items():
                if uid != user_id:
                    filtered_calls = [ct for ct in calls_list 
                                    if now - ct < period]
                    if filtered_calls:
                        call_storage[uid] = filtered_calls
                    else:
                        all_old_keys.append(uid)
            
            for uid in all_old_keys:
                del call_storage[uid]
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


async def is_organizer(user_id: int) -> bool:
    """
    Проверка, является ли пользователь организатором
    
    Args:
        user_id: ID пользователя
        
    Returns:
        True если пользователь организатор
    """
    # TODO: Реализовать проверку через базу данных
    # Сейчас возвращаем False для всех
    return False


async def show_main_menu_warning(state: FSMContext):
    """
    Показать предупреждение о возврате в главное меню
    
    Args:
        state: Состояние FSM
    """
    # Этот метод будет вызываться из обработчиков
    pass


def validate_input_length(max_length: int = 1000):
    """
    Декоратор для валидации длины входных данных
    
    Args:
        max_length: Максимальная длина текста
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Ищем текстовое сообщение
            message_text = None
            for arg in args:
                if isinstance(arg, Message) and arg.text:
                    message_text = arg.text
                    break
            
            if message_text and len(message_text) > max_length:
                error_msg = f"❌ Слишком длинный текст. Максимум {max_length} символов."
                
                for arg in args:
                    if isinstance(arg, Message):
                        await arg.answer(error_msg)
                        break
                return
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator