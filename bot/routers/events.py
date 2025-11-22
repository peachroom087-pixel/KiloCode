"""
Роутер для управления ивентами (Сценарий 2)
Просмотр участником своих ивентов и отмена регистрации
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.reply_keyboards import (
    get_events_management_keyboard,
    get_cancellation_confirmation_keyboard,
    get_remove_keyboard
)
from bot.keyboards.inline_keyboards import (
    get_event_details_keyboard,
    get_event_actions_keyboard,
    parse_callback_data
)
from bot.states import CancelRegistrationFSM

router = Router()


@router.message(F.text == "Мои ивенты")
async def start_viewing_events(message: Message, state: FSMContext):
    """
    Начало просмотра ивентов пользователя
    """
    await display_user_events(message, state)


async def display_user_events(message: Message, state: FSMContext):
    """
    Отображение ивентов пользователя
    """
    user_id = message.from_user.id
    
    # Получаем ивенты пользователя
    user_events = await get_user_events(user_id)
    
    if not user_events:
        await message.answer(
            "📅 У вас пока нет зарегистрированных ивентов.\n\nИспользуйте 'Зарегистрироваться' чтобы найти интересные события.",
            reply_markup=get_events_management_keyboard()
        )
        return
    
    # Группируем ивенты по статусу
    active_events = [e for e in user_events if e.get('status') == 'active']
    completed_events = [e for e in user_events if e.get('status') == 'completed']
    
    text = "◼️ Ваши ивенты\n\n"
    
    if active_events:
        text += f"🟢 Активные ({len(active_events)}):\n"
        for event in active_events:
            text += f"• {event.get('title', 'Без названия')} - {event.get('date', 'Не указана')}\n"
        text += "\n"
    
    if completed_events:
        text += f"⚪ Завершенные ({len(completed_events)}):\n"
        for event in completed_events[:3]:  # Показываем только первые 3
            text += f"• {event.get('title', 'Без названия')} - {event.get('date', 'Не указана')}\n"
        if len(completed_events) > 3:
            text += f"... и еще {len(completed_events) - 3} завершенных\n"
    
    await message.answer(
        text=text,
        reply_markup=get_events_management_keyboard()
    )


@router.message(F.text == "Отменить")
async def start_cancellation_process(message: Message, state: FSMContext):
    """
    Начало процесса отмены регистрации
    """
    
    # Получаем активные ивенты для отмены
    user_events = await get_user_events(message.from_user.id)
    active_events = [e for e in user_events if e.get('status') == 'active']
    
    if not active_events:
        await message.answer(
            "❌ У вас нет активных ивентов для отмены.",
            reply_markup=get_events_management_keyboard()
        )
        return
    
    text = """
◼️ Отмена регистрации

Выберите ивент, с которого хотите снять регистрацию:
    """
    
    from bot.keyboards.inline_keyboards import get_events_list_keyboard
    await message.answer(
        text=text,
        reply_markup=get_events_list_keyboard(active_events)
    )
    
    await state.set_state(CancelRegistrationFSM.waiting_for_event_selection)


@router.message(F.text == "Назад")
async def handle_back_in_events(message: Message, state: FSMContext):
    """
    Обработка кнопки "Назад" в разделе ивентов
    """
    current_state = await state.get_state()
    
    if current_state == CancelRegistrationFSM.waiting_for_event_selection:
        # Возврат к просмотру ивентов
        await display_user_events(message, state)
    else:
        # Возврат в главное меню
        await state.clear()
        from bot.routers.main_menu import show_main_menu
        await show_main_menu(message, state)


@router.callback_query(F.data.startswith("cancel_reg"))
async def process_cancellation_request(callback: CallbackQuery, state: FSMContext):
    """
    Обработка запроса на отмену регистрации
    """
    await callback.answer()
    
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    if not event_id:
        await callback.message.edit_text("❌ Ошибка: ивент не найден")
        return
    
    # Получаем информацию об ивенте
    event_info = await get_event_info(event_id)
    if not event_info:
        await callback.message.edit_text("❌ Ивент не найден")
        return
    
    # Сохраняем ивент в состоянии для отмены
    await state.update_data(cancellation_event_id=event_id)
    
    # Показываем подтверждение отмены
    text = f"""
⚠️ Подтверждение отмены регистрации

Вы действительно хотите отменить регистрацию на ивент:
"{event_info.get('title', 'Без названия')}"

Дата: {event_info.get('date', 'Не указана')}

Это действие нельзя отменить!
    """
    
    await callback.message.edit_text(
        text=text,
        reply_markup=get_cancellation_confirmation_keyboard()
    )


@router.message(F.text == "Да", CancelRegistrationFSM.awaiting_cancellation_confirmation)
async def confirm_cancellation(message: Message, state: FSMContext):
    """
    Подтверждение отмены регистрации (первый этап)
    """
    data = await state.get_data()
    event_id = data.get('cancellation_event_id')
    
    if not event_id:
        await message.answer("❌ Ошибка: ивент не выбран для отмены")
        return
    
    # Получаем информацию об ивенте
    event_info = await get_event_info(event_id)
    
    text = f"""
⚠️ Последнее подтверждение

Вы точно хотите отменить регистрацию на:
"{event_info.get('title', 'Без названия')}"

Дата: {event_info.get('date', 'Не указана')}

Восстановить регистрацию будет невозможно!
    """
    
    await message.answer(
        text=text,
        reply_markup=get_cancellation_confirmation_keyboard()
    )
    
    await state.set_state(CancelRegistrationFSM.awaiting_final_cancellation_confirmation)


@router.message(F.text == "Нет", CancelRegistrationFSM.awaiting_cancellation_confirmation)
async def deny_cancellation(message: Message, state: FSMContext):
    """
    Отказ от отмены регистрации
    """
    await display_user_events(message, state)


@router.message(F.text == "Да", CancelRegistrationFSM.awaiting_final_cancellation_confirmation)
async def final_confirm_cancellation(message: Message, state: FSMContext):
    """
    Финальное подтверждение отмены регистрации
    """
    data = await state.get_data()
    event_id = data.get('cancellation_event_id')
    
    if not event_id:
        await message.answer("❌ Ошибка: ивент не найден для отмены")
        return
    
    # Отменяем регистрацию
    success = await cancel_user_registration(message.from_user.id, event_id)
    
    if success:
        text = """
✅ Регистрация успешно отменена!

Вы больше не участвуете в данном ивенте.
        """
    else:
        text = """
❌ Ошибка отмены регистрации.

Попробуйте позже или обратитесь к организатору.
        """
    
    await message.answer(text=text, reply_markup=get_remove_keyboard())
    await state.clear()
    
    # Возвращаемся к просмотру ивентов
    await display_user_events(message, state)


@router.message(F.text == "Нет", CancelRegistrationFSM.awaiting_final_cancellation_confirmation)
async def final_deny_cancellation(message: Message, state: FSMContext):
    """
    Отказ от финального подтверждения отмены
    """
    await state.set_state(CancelRegistrationFSM.awaiting_cancellation_confirmation)
    
    await message.answer(
        "✅ Отмена отменена. Регистрация сохранена.",
        reply_markup=get_remove_keyboard()
    )
    
    await display_user_events(message, state)


@router.message(F.text == "Меню", CancelRegistrationFSM.waiting_for_event_selection)
@router.message(F.text == "Меню", CancelRegistrationFSM.awaiting_cancellation_confirmation)
@router.message(F.text == "Меню", CancelRegistrationFSM.awaiting_final_cancellation_confirmation)
async def cancel_to_menu(message: Message, state: FSMContext):
    """
    Отмена процесса и возврат в меню
    """
    await state.clear()
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


# Заглушки для работы с данными
async def get_user_events(user_id: int) -> list:
    """Получить ивенты пользователя"""
    # TODO: Реализовать через базу данных
    return [
        {
            'id': '1',
            'title': 'Митап Python разработчиков',
            'date': '2025-12-01 18:00',
            'status': 'active'
        },
        {
            'id': '2',
            'title': 'Конференция по AI',
            'date': '2025-12-15 10:00',
            'status': 'active'
        },
        {
            'id': '3',
            'title': 'Вебинар по Django',
            'date': '2025-11-20 15:00',
            'status': 'completed'
        }
    ]


async def get_event_info(event_id: str) -> dict:
    """Получить информацию об ивенте"""
    # TODO: Реализовать через базу данных
    return {
        'id': event_id,
        'title': 'Тестовый ивент',
        'date': '2025-12-01 18:00',
        'organizer_name': 'Организатор'
    }


async def cancel_user_registration(user_id: int, event_id: str) -> bool:
    """Отменить регистрацию пользователя"""
    # TODO: Реализовать через базу данных
    return True