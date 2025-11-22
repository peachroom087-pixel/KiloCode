"""
Роутер для отмены регистрации (Сценарий 3)
CancelRegistrationFSM - Отмена регистрации на ивент
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

# Основная логика отмены регистрации уже реализована в events.py
# Этот роутер может использоваться для дополнительной логики

router = Router()


# Здесь можно добавить дополнительные обработчики для отмены регистрации
# если они не покрыты в events.py

# Заглушки для совместимости
async def start_cancellation_process(message: Message, state: FSMContext):
    """Заглушка для запуска процесса отмены - перенаправляем в events.py"""
    from bot.routers.events import start_cancellation_process as start_cancel
    await start_cancel(message, state)