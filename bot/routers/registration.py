"""
Роутер для регистрации на ивенты (Сценарий 1)
RegistrationFSM - Участник регистрируется на ивент
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.states import RegistrationFSM
from bot.keyboards.reply_keyboards import get_navigation_keyboard
from bot.keyboards.inline_keyboards import (
    get_events_list_keyboard,
    get_registration_confirmation_keyboard,
    parse_callback_data,
    create_callback_data
)

router = Router()


@router.callback_query(RegistrationFSM.waiting_for_event_selection)
async def process_event_selection(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора ивента для регистрации
    """
    await callback.answer()
    
    # Парсим callback_data
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    if not event_id:
        await callback.message.edit_text("❌ Ошибка: ивент не найден")
        return
    
    # Сохраняем выбранный ивент в состоянии
    await state.update_data(selected_event_id=event_id)
    
    # Получаем информацию об ивенте
    event_info = await get_event_info(event_id)
    if not event_info:
        await callback.message.edit_text("❌ Ивент не найден")
        return
    
    # Проверяем, не зарегистрирован ли уже пользователь
    if await is_user_registered(callback.from_user.id, event_id):
        await callback.message.edit_text("❌ Вы уже зарегистрированы на этот ивент")
        return
    
    # Проверяем лимит участников
    if await is_event_full(event_id):
        await callback.message.edit_text("❌ На ивент достигнут лимит участников")
        return
    
    # Показываем подтверждение регистрации
    await show_registration_confirmation(callback.message, event_info)
    
    # Переходим к состоянию подтверждения
    await state.set_state(RegistrationFSM.awaiting_registration_confirmation)


@router.message(RegistrationFSM.awaiting_registration_confirmation, F.text == "Назад")
async def back_to_event_selection(message: Message, state: FSMContext):
    """
    Возврат к выбору ивента
    """
    await state.set_state(RegistrationFSM.waiting_for_event_selection)
    await show_available_events(message, state)


@router.message(RegistrationFSM.awaiting_registration_confirmation, F.text == "Меню")
async def cancel_registration_to_menu(message: Message, state: FSMContext):
    """
    Отмена регистрации и возврат в меню
    """
    await state.clear()
    
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


@router.message(RegistrationFSM.awaiting_registration_confirmation, F.text == "Да")
async def confirm_registration(message: Message, state: FSMContext):
    """
    Подтверждение регистрации
    """
    data = await state.get_data()
    event_id = data.get('selected_event_id')
    
    if not event_id:
        await message.answer("❌ Ошибка: ивент не выбран")
        return
    
    # Регистрируем пользователя
    success = await register_user_for_event(message.from_user.id, event_id)
    
    if success:
        await state.set_state(RegistrationFSM.awaiting_post_registration_action)
        await show_post_registration_actions(message, event_id)
    else:
        await message.answer("❌ Ошибка регистрации. Попробуйте позже.")


@router.message(RegistrationFSM.awaiting_registration_confirmation, F.text == "Нет")
async def cancel_registration(message: Message, state: FSMContext):
    """
    Отмена регистрации
    """
    await state.clear()
    
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


@router.message(RegistrationFSM.awaiting_post_registration_action, F.text == "Меню")
async def finish_registration_to_menu(message: Message, state: FSMContext):
    """
    Завершение регистрации и возврат в меню
    """
    await state.clear()
    
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


@router.callback_query(F.data.startswith("add_calendar"))
async def add_to_calendar(callback: CallbackQuery):
    """
    Добавление ивента в календарь
    """
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    # TODO: Реализовать интеграцию с календарем
    await callback.answer("📅 Событие добавлено в календарь!")
    await callback.message.answer("✅ Событие добавлено в ваш календарь")


@router.callback_query(F.data.startswith("set_reminder"))
async def set_reminder(callback: CallbackQuery):
    """
    Установка напоминания
    """
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    # TODO: Реализовать систему напоминаний
    await callback.answer("⏰ Напоминание установлено!")
    await callback.message.answer("✅ Напоминание установлено на 2 дня до события")


async def show_available_events(message: Message, state: FSMContext):
    """
    Показать доступные ивенты для регистрации
    """
    events = await get_available_events_for_user(message.from_user.id)
    
    if not events:
        await message.answer(
            "📅 Нет доступных ивентов для регистрации.\n\nИвенты будут появляться здесь по мере их создания.",
            reply_markup=get_navigation_keyboard(back=False)
        )
        return
    
    events_text = """
◼️ Доступные ивенты для регистрации

Выберите ивент, на который хотите зарегистрироваться:
    """
    
    await message.answer(
        text=events_text,
        reply_markup=get_events_list_keyboard(events)
    )


async def show_registration_confirmation(message: Message, event_info: dict):
    """
    Показать подтверждение регистрации
    """
    text = f"""
◼️ Подтверждение регистрации

Ивент: {event_info.get('title', 'Без названия')}
Дата: {event_info.get('date', 'Не указана')}
Организатор: {event_info.get('organizer_name', 'Не указан')}

Участников: {event_info.get('current_participants', 0)}/{event_info.get('max_participants', '∞')}

Подтверждаете регистрацию на данный ивент?
    """
    
    await message.edit_text(
        text=text,
        reply_markup=get_registration_confirmation_keyboard(event_info.get('id'))
    )


async def show_post_registration_actions(message: Message, event_id: str):
    """
    Показать дополнительные действия после регистрации
    """
    text = """
✅ Регистрация успешно подтверждена!

Вы можете:
• Добавить событие в календарь
• Установить напоминание
• Перейти в главное меню

Выберите нужное действие:
    """
    
    await message.answer(
        text=text,
        reply_markup=get_registration_confirmation_keyboard(event_id)
    )


# Заглушки для работы с данными
async def get_event_info(event_id: str) -> dict:
    """Получить информацию об ивенте"""
    # TODO: Реализовать через базу данных
    return {
        'id': event_id,
        'title': 'Тестовый ивент',
        'date': '2025-12-01 18:00',
        'organizer_name': 'Организатор',
        'current_participants': 5,
        'max_participants': 20
    }


async def get_available_events_for_user(user_id: int) -> list:
    """Получить доступные ивенты для пользователя"""
    # TODO: Реализовать через базу данных
    return [
        {
            'id': '1',
            'title': 'Митап Python разработчиков',
            'date': '2025-12-01'
        },
        {
            'id': '2', 
            'title': 'Конференция по AI',
            'date': '2025-12-15'
        }
    ]


async def is_user_registered(user_id: int, event_id: str) -> bool:
    """Проверить, зарегистрирован ли пользователь"""
    # TODO: Реализовать через базу данных
    return False


async def is_event_full(event_id: str) -> bool:
    """Проверить, достигнут ли лимит участников"""
    # TODO: Реализовать через базу данных
    return False


async def register_user_for_event(user_id: int, event_id: str) -> bool:
    """Зарегистрировать пользователя на ивент"""
    # TODO: Реализовать через базу данных
    return True