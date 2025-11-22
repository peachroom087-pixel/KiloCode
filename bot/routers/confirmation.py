"""
Роутер для подтверждения участия (Сценарий 4 и 5)
ConfirmationManagementFSM - Управление подтверждениями участия
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.states import ConfirmationManagementFSM
from bot.keyboards.reply_keyboards import get_confirmation_keyboard, get_navigation_keyboard
from bot.keyboards.inline_keyboards import (
    get_events_list_keyboard,
    get_participation_confirmation_keyboard,
    parse_callback_data,
    create_callback_data
)

router = Router()


@router.message(F.text == "Подтвердить участие")
async def start_confirmation_process(message: Message, state: FSMContext):
    """
    Начало процесса подтверждения участия
    """
    await state.set_state(ConfirmationManagementFSM.waiting_for_event_selection)
    await show_events_for_confirmation(message, state)


async def show_events_for_confirmation(message: Message, state: FSMContext):
    """
    Показать ивенты, требующие подтверждения
    """
    user_id = message.from_user.id
    
    # Получаем ивенты, требующие подтверждения
    pending_events = await get_events_requiring_confirmation(user_id)
    
    if not pending_events:
        await message.answer(
            "✅ У вас нет ивентов, требующих подтверждения участия.\n\nПодтверждения запрашиваются за 2 дня до события.",
            reply_markup=get_navigation_keyboard(back=False)
        )
        return
    
    text = """
◼️ Подтверждение участия

Выберите ивент, подтверждение на который хотите обновить:
    """
    
    await message.answer(
        text=text,
        reply_markup=get_events_list_keyboard(pending_events)
    )


@router.callback_query(ConfirmationManagementFSM.waiting_for_event_selection)
async def process_event_for_confirmation(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора ивента для подтверждения
    """
    await callback.answer()
    
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    if not event_id:
        await callback.message.edit_text("❌ Ошибка: ивент не найден")
        return
    
    # Получаем текущий статус подтверждения
    current_status = await get_confirmation_status(callback.from_user.id, event_id)
    
    # Сохраняем выбранный ивент
    await state.update_data(confirmation_event_id=event_id)
    
    # Показываем текущий статус и возможность изменения
    event_info = await get_event_info(event_id)
    
    status_text = {
        'pending': '⏳ Ожидает подтверждения',
        'confirmed': '✅ Подтверждено',
        'declined': '❌ Отклонено',
        'maybe': '🤔 Возможно'
    }
    
    text = f"""
◼️ Подтверждение участия

Ивент: {event_info.get('title', 'Без названия')}
Дата: {event_info.get('date', 'Не указана')}
Текущий статус: {status_text.get(current_status, 'Неизвестно')}

Подтверждаете участие в данном ивенте?
    """
    
    await callback.message.edit_text(
        text=text,
        reply_markup=get_participation_confirmation_keyboard(event_id)
    )
    
    await state.set_state(ConfirmationManagementFSM.awaiting_participation_confirmation)


@router.message(ConfirmationManagementFSM.awaiting_participation_confirmation, F.text == "Назад")
async def back_to_event_selection_confirmation(message: Message, state: FSMContext):
    """
    Возврат к выбору ивента для подтверждения
    """
    await state.set_state(ConfirmationManagementFSM.waiting_for_event_selection)
    await show_events_for_confirmation(message, state)


@router.message(ConfirmationManagementFSM.awaiting_participation_confirmation, F.text == "Меню")
async def cancel_confirmation_to_menu(message: Message, state: FSMContext):
    """
    Отмена подтверждения и возврат в меню
    """
    await state.clear()
    from bot.routers.main_menu import show_main_menu
    await show_main_menu(message, state)


@router.message(ConfirmationManagementFSM.awaiting_participation_confirmation, F.text.in_(["Да", "Нет", "Возможно"]))
async def process_participation_confirmation(message: Message, state: FSMContext):
    """
    Обработка подтверждения участия
    """
    data = await state.get_data()
    event_id = data.get('confirmation_event_id')
    user_id = message.from_user.id
    
    if not event_id:
        await message.answer("❌ Ошибка: ивент не выбран")
        return
    
    # Определяем новый статус
    status_map = {
        'Да': 'confirmed',
        'Нет': 'declined', 
        'Возможно': 'maybe'
    }
    
    new_status = status_map.get(message.text)
    
    if new_status:
        # Обновляем статус подтверждения
        success = await update_confirmation_status(user_id, event_id, new_status)
        
        if success:
            status_text = {
                'confirmed': '✅ Подтверждено',
                'declined': '❌ Отклонено',
                'maybe': '🤔 Возможно'
            }
            
            await message.answer(
                f"✅ Статус обновлен: {status_text.get(new_status, 'Неизвестно')}\n\nИзменения сохранены.",
                reply_markup=get_navigation_keyboard(back=False, menu=True)
            )
        else:
            await message.answer(
                "❌ Ошибка обновления статуса. Попробуйте позже.",
                reply_markup=get_navigation_keyboard(back=False, menu=True)
            )
    else:
        await message.answer("❌ Неверный выбор. Выберите Да, Нет или Возможно.")


# Обработчики для предварительного подтверждения участия (Сценарий 4)
@router.callback_query(F.data.startswith("confirm_yes"))
async def handle_preliminary_yes(callback: CallbackQuery):
    """
    Обработка предварительного подтверждения "Да"
    """
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    await update_confirmation_status(callback.from_user.id, event_id, 'confirmed')
    
    await callback.answer("✅ Подтверждение принято!")
    await callback.message.edit_text("✅ Спасибо! Ваше участие подтверждено.")


@router.callback_query(F.data.startswith("confirm_no"))
async def handle_preliminary_no(callback: CallbackQuery):
    """
    Обработка предварительного подтверждения "Нет"
    """
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    await update_confirmation_status(callback.from_user.id, event_id, 'declined')
    
    await callback.answer("❌ Отказ принят")
    await callback.message.edit_text("❌ Понятно. Ваше участие отклонено.")


@router.callback_query(F.data.startswith("confirm_maybe"))
async def handle_preliminary_maybe(callback: CallbackQuery):
    """
    Обработка предварительного подтверждения "Возможно"
    """
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    await update_confirmation_status(callback.from_user.id, event_id, 'maybe')
    
    await callback.answer("🤔 Записано как 'Возможно'")
    await callback.message.edit_text("🤔 Записано. Мы напомним вам позже.")


# Заглушки для работы с данными
async def get_events_requiring_confirmation(user_id: int) -> list:
    """
    Получить ивенты, требующие подтверждения участия
    Ивенты, на которые пользователь зарегистрирован и до которых 2 дня
    """
    # TODO: Реализовать через базу данных
    return [
        {
            'id': '1',
            'title': 'Митап Python разработчиков',
            'date': '2025-12-01 18:00'
        },
        {
            'id': '2',
            'title': 'Конференция по AI',
            'date': '2025-12-15 10:00'
        }
    ]


async def get_confirmation_status(user_id: int, event_id: str) -> str:
    """
    Получить текущий статус подтверждения участия
    Возвращает: pending, confirmed, declined, maybe
    """
    # TODO: Реализовать через базу данных
    return 'pending'


async def get_event_info(event_id: str) -> dict:
    """
    Получить информацию об ивенте
    """
    # TODO: Реализовать через базу данных
    return {
        'id': event_id,
        'title': 'Тестовый ивент',
        'date': '2025-12-01 18:00',
        'organizer_name': 'Организатор'
    }


async def update_confirmation_status(user_id: int, event_id: str, status: str) -> bool:
    """
    Обновить статус подтверждения участия
    
    Args:
        user_id: ID пользователя
        event_id: ID ивента
        status: Новый статус (confirmed, declined, maybe)
        
    Returns:
        True если обновление прошло успешно
    """
    # TODO: Реализовать через базу данных
    return True


async def send_preliminary_confirmation_requests():
    """
    Отправить предварительные запросы на подтверждение участия
    Вызывается за 2 дня до ивента
    """
    # TODO: Реализовать фоновую задачу
    pass