"""
Обработчики ошибок для Telegram-бота
"""

from aiogram import Router, F
from aiogram.types import Update, Message
from aiogram.fsm.context import FSMContext
import logging

router = Router()


@router.errors()
async def errors_handler(event, exception):
    """
    Глобальный обработчик ошибок
    """
    if hasattr(event, 'update_id'):
        logging.error(f"Update {event.update_id} caused error {exception}")
    else:
        logging.error(f"Error occurred: {exception}")
    
    # Здесь можно добавить отправку уведомлений администраторам
    # или другую логику обработки ошибок


@router.message(F.text == "Меню")
async def universal_menu_handler(message: Message, state: FSMContext):
    """
    Универсальный обработчик кнопки "Меню" - всегда работает
    """
    await state.clear()
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


@router.message(F.text == "Назад")
async def universal_back_handler(message: Message, state: FSMContext):
    """
    Универсальный обработчик кнопки "Назад"
    """
    current_state = await state.get_state()
    
    if current_state:
        # Получаем предыдущее состояние из контекста
        prev_state = await state.get_prev_state()
        if prev_state:
            await state.set_state(prev_state)
        else:
            # Если предыдущего состояния нет, возвращаемся в меню
            await state.clear()
            from bot.routers.main_menu import show_main_menu
            await show_main_menu(message, state)
    else:
        # Если нет активного состояния, возвращаемся в меню
        from bot.routers.main_menu import show_main_menu
        await show_main_menu(message, state)


async def handle_fsm_timeout(update: Update, state: FSMContext):
    """
    Обработка таймаута FSM
    """
    await state.clear()
    
    if update.message:
        await update.message.answer(
            "⏰ Время ожидания истекло. Возвращаемся в главное меню.",
            reply_markup=None
        )
    
    from bot.routers.main_menu import show_main_menu
    if update.message:
        await show_main_menu(update.message, state)


async def handle_callback_timeout(callback_query):
    """
    Обработка таймаута callback-запроса
    """
    try:
        await callback_query.answer("⏰ Время ожидания истекло", show_alert=True)
    except:
        pass  # Игнорируем ошибки ответа на устаревший callback