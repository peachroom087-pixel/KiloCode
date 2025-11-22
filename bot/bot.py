"""
Инициализация бота и диспетчера
"""

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.state import State, StatesGroup
from config import config


def setup_bot(token: str) -> Bot:
    """
    Настройка и создание экземпляра бота
    
    Args:
        token: Токен бота
        
    Returns:
        Настроенный экземпляр бота
    """
    return Bot(token=token)


def setup_dispatcher() -> Dispatcher:
    """
    Настройка и создание диспетчера
    
    Returns:
        Настроенный экземпляр диспетчера
    """
    # Выбор хранилища состояний
    if config.bot.redis_url:
        storage = RedisStorage.from_url(config.bot.redis_url)
    else:
        storage = MemoryStorage()
    
    dp = Dispatcher(storage=storage)
    
    # Настройка таймаута состояний FSM
    dp.message.state_timeout = config.fsm.state_timeout
    dp.callback_query.state_timeout = config.fsm.state_timeout
    
    return dp


def register_routers(dp: Dispatcher):
    """
    Регистрация роутеров в диспетчере
    
    Args:
        dp: Диспетчер для регистрации роутеров
    """
    from bot.routers import (
        main_menu,
        registration,
        events,
        confirmation,
        organizer,
        cancellation
    )
    
    # Регистрация роутеров в определенном порядке
    dp.include_router(main_menu.router)
    dp.include_router(registration.router)
    dp.include_router(events.router)
    dp.include_router(confirmation.router)
    dp.include_router(organizer.router)
    dp.include_router(cancellation.router)
    
    # Регистрация обработчика ошибок
    from bot.routers import error_handler
    dp.include_router(error_handler.router)


def setup_error_handlers(dp: Dispatcher):
    """Настройка обработчиков ошибок"""
    # Error handlers are registered through the router system
    pass