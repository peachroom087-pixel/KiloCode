"""
Роутер для функций организатора (Сценарии 6 и 7)
EventCreationFSM - Создание ивента
EventEditFSM - Изменение ивента
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.states import EventCreationFSM, EventEditFSM
from bot.keyboards.reply_keyboards import (
    get_navigation_keyboard,
    get_skip_keyboard,
    get_leave_keyboard,
    get_organizer_keyboard
)
from bot.keyboards.inline_keyboards import (
    get_organizer_events_keyboard,
    get_edit_field_keyboard,
    get_edit_confirmation_keyboard,
    parse_callback_data
)

router = Router()


# ========== СОЗДАНИЕ ИВЕНТА (Сценарий 6) ==========

@router.message(EventCreationFSM.waiting_for_event_title)
async def process_event_title(message: Message, state: FSMContext):
    """
    Обработка ввода названия ивента
    """
    title = message.text.strip()
    
    if len(title) < 3:
        await message.answer("❌ Название ивента должно содержать минимум 3 символа")
        return
    
    if len(title) > 100:
        await message.answer("❌ Название ивента не должно превышать 100 символов")
        return
    
    # Сохраняем название и переходим к вводу даты
    await state.update_data(event_title=title)
    await message.answer(
        f"✅ Название: {title}\n\nВведите дату и время ивента в формате: 2025-12-01 18:00",
        reply_markup=get_navigation_keyboard()
    )
    
    await state.set_state(EventCreationFSM.waiting_for_event_date)


@router.message(EventCreationFSM.waiting_for_event_date)
async def process_event_date(message: Message, state: FSMContext):
    """
    Обработка ввода даты ивента
    """
    date_str = message.text.strip()
    
    # TODO: Добавить валидацию даты
    if not await validate_date_format(date_str):
        await message.answer("❌ Неверный формат даты. Используйте: 2025-12-01 18:00")
        return
    
    # Сохраняем дату и переходим к количеству участников
    await state.update_data(event_date=date_str)
    
    current_data = await state.get_data()
    title = current_data.get('event_title', 'Не указано')
    
    await message.answer(
        f"✅ Название: {title}\n✅ Дата: {date_str}\n\nУкажите максимальное количество участников (или нажмите 'Пропустить' для безлимитного ивента):",
        reply_markup=get_skip_keyboard()
    )
    
    await state.set_state(EventCreationFSM.waiting_for_participant_limit)


@router.message(EventCreationFSM.waiting_for_participant_limit, F.text == "Пропустить")
async def skip_participant_limit(message: Message, state: FSMContext):
    """
    Пропуск указания лимита участников
    """
    await state.update_data(max_participants=None)
    
    current_data = await state.get_data()
    title = current_data.get('event_title', 'Не указано')
    date = current_data.get('event_date', 'Не указано')
    
    await message.answer(
        f"✅ Название: {title}\n✅ Дата: {date}\n✅ Лимит участников: Безлимитный\n\nДобавить изображение к ивенту?",
        reply_markup=get_skip_keyboard()
    )
    
    await state.set_state(EventCreationFSM.waiting_for_event_image)


@router.message(EventCreationFSM.waiting_for_participant_limit)
async def process_participant_limit(message: Message, state: FSMContext):
    """
    Обработка ввода лимита участников
    """
    try:
        limit = int(message.text.strip())
        if limit < 1:
            raise ValueError("Лимит должен быть положительным числом")
        if limit > 1000:
            await message.answer("❌ Лимит участников не может превышать 1000 человек")
            return
    except ValueError:
        await message.answer("❌ Введите корректное число или нажмите 'Пропустить'")
        return
    
    # Сохраняем лимит и переходим к изображению
    await state.update_data(max_participants=limit)
    
    current_data = await state.get_data()
    title = current_data.get('event_title', 'Не указано')
    date = current_data.get('event_date', 'Не указано')
    
    await message.answer(
        f"✅ Название: {title}\n✅ Дата: {date}\n✅ Лимит участников: {limit}\n\nДобавить изображение к ивенту?",
        reply_markup=get_skip_keyboard()
    )
    
    await state.set_state(EventCreationFSM.waiting_for_event_image)


@router.message(EventCreationFSM.waiting_for_event_image, F.text == "Пропустить")
async def skip_event_image(message: Message, state: FSMContext):
    """
    Пропуск добавления изображения
    """
    current_data = await state.get_data()
    
    # Создаем превью ивента
    title = current_data.get('event_title', 'Не указано')
    date = current_data.get('event_date', 'Не указано')
    limit = current_data.get('max_participants')
    
    limit_text = "Безлимитный" if limit is None else str(limit)
    
    preview_text = f"""
◼️ Превью ивента для создания

Название: {title}
Дата: {date}
Максимум участников: {limit_text}
Изображение: Не добавлено

Подтверждаете создание ивента?
    """
    
    await message.answer(preview_text, reply_markup=get_navigation_keyboard())
    await state.set_state(EventCreationFSM.awaiting_creation_confirmation)


@router.message(EventCreationFSM.waiting_for_event_image)
async def process_event_image(message: Message, state: FSMContext):
    """
    Обработка загрузки изображения (пока просто сохраняем заглушку)
    """
    if not message.photo:
        await message.answer("❌ Пожалуйста, отправьте изображение или нажмите 'Пропустить'")
        return
    
    # TODO: Обработать загруженное изображение
    await state.update_data(has_image=True, image_file_id=message.photo[-1].file_id)
    
    current_data = await state.get_data()
    title = current_data.get('event_title', 'Не указано')
    date = current_data.get('event_date', 'Не указано')
    limit = current_data.get('max_participants')
    
    limit_text = "Безлимитный" if limit is None else str(limit)
    
    preview_text = f"""
◼️ Превью ивента для создания

Название: {title}
Дата: {date}
Максимум участников: {limit_text}
Изображение: ✅ Добавлено

Подтверждаете создание ивента?
    """
    
    await message.answer(preview_text, reply_markup=get_navigation_keyboard())
    await state.set_state(EventCreationFSM.awaiting_creation_confirmation)


@router.message(EventCreationFSM.awaiting_creation_confirmation, F.text == "Да")
async def confirm_event_creation(message: Message, state: FSMContext):
    """
    Подтверждение создания ивента
    """
    current_data = await state.get_data()
    
    # Создаем ивент в базе данных
    event_id = await create_event_in_db(current_data)
    
    if event_id:
        await message.answer(
            f"✅ Ивент успешно создан!\n\nID ивента: {event_id}\nСобытие добавлено в календарь.",
            reply_markup=get_navigation_keyboard(menu=True)
        )
    else:
        await message.answer(
            "❌ Ошибка создания ивента. Попробуйте позже.",
            reply_markup=get_navigation_keyboard(menu=True)
        )
    
    await state.clear()


@router.message(EventCreationFSM.awaiting_creation_confirmation, F.text == "Нет")
async def deny_event_creation(message: Message, state: FSMContext):
    """
    Отказ от создания ивента
    """
    await message.answer("❌ Создание ивента отменено.", reply_markup=get_navigation_keyboard(menu=True))
    await state.clear()


# ========== ИЗМЕНЕНИЕ ИВЕНТА (Сценарий 7) ==========

@router.message(F.text == "Изменить ивент")
async def start_event_editing(message: Message, state: FSMContext):
    """
    Начало процесса изменения ивента
    """
    await show_organizer_events(message, state)


async def show_organizer_events(message: Message, state: FSMContext):
    """
    Показать ивенты организатора для изменения
    """
    user_id = message.from_user.id
    
    # Получаем ивенты, созданные пользователем
    organizer_events = await get_organizer_events(user_id)
    
    if not organizer_events:
        await message.answer(
            "❌ У вас нет созданных ивентов для изменения.",
            reply_markup=get_organizer_keyboard()
        )
        return
    
    text = """
◼️ Изменение ивента

Выберите ивент, который хотите изменить:
    """
    
    await message.answer(
        text=text,
        reply_markup=get_organizer_events_keyboard(organizer_events)
    )


@router.callback_query(EventEditFSM.waiting_for_event_selection)
async def process_edit_event_selection(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора ивента для изменения
    """
    await callback.answer()
    
    data = parse_callback_data(callback.data)
    event_id = data.get('eid')
    
    if not event_id:
        await callback.message.edit_text("❌ Ошибка: ивент не найден")
        return
    
    # Сохраняем выбранный ивент
    await state.update_data(edit_event_id=event_id)
    
    # Получаем текущую информацию об ивенте
    event_info = await get_event_info(event_id)
    
    text = f"""
◼️ Изменение ивента: {event_info.get('title', 'Без названия')}

Текущие параметры:
• Название: {event_info.get('title', 'Не указано')}
• Дата: {event_info.get('date', 'Не указана')}
• Лимит участников: {event_info.get('max_participants', 'Безлимитный')}
• Изображение: {'Есть' if event_info.get('has_image') else 'Нет'}

Выберите, что изменить:
    """
    
    await callback.message.edit_text(text, reply_markup=get_organizer_keyboard())
    await state.set_state(EventEditFSM.editing_event_title)


@router.message(F.text == "Изменить", EventEditFSM.editing_event_title)
async def start_editing_title(message: Message, state: FSMContext):
    """
    Начало изменения названия
    """
    current_data = await state.get_data()
    event_id = current_data.get('edit_event_id')
    event_info = await get_event_info(event_id)
    
    await message.answer(
        f"Текущее название: {event_info.get('title', 'Не указано')}\n\nВведите новое название:",
        reply_markup=get_leave_keyboard()
    )
    
    await state.set_state(EventEditFSM.editing_event_title)


@router.message(EventEditFSM.editing_event_title, F.text == "Оставить")
async def leave_title_unchanged(message: Message, state: FSMContext):
    """
    Оставить название без изменений
    """
    await continue_editing_event(message, state)


@router.message(EventEditFSM.editing_event_title, F.text == "Назад")
async def back_from_title_editing(message: Message, state: FSMContext):
    """
    Возврат от изменения названия
    """
    await show_edit_options(message, state)


@router.message(EventEditFSM.editing_event_title)
async def process_title_input(message: Message, state: FSMContext):
    """
    Обработка ввода нового названия
    """
    new_title = message.text.strip()
    
    if len(new_title) < 3:
        await message.answer("❌ Название должно содержать минимум 3 символа")
        return
    
    await state.update_data(new_title=new_title)
    await message.answer(f"✅ Новое название: {new_title}")
    
    await continue_editing_event(message, state)


async def continue_editing_event(message: Message, state: FSMContext):
    """
    Продолжение редактирования ивента - показ изменений
    """
    data = await state.get_data()
    event_id = data.get('edit_event_id')
    
    # Получаем текущую информацию и изменения
    current_info = await get_event_info(event_id)
    changes = await get_event_changes(data)
    
    # Показываем текущий статус изменений
    await show_edit_status(message, current_info, changes)


async def show_edit_status(message: Message, current_info: dict, changes: dict):
    """
    Показать статус изменений ивента
    """
    text = "◼️ Статус изменений:\n\n"
    
    # Показываем каждое изменение
    for field, change in changes.items():
        if change.get('changed'):
            old_val = change.get('old_value', 'Не указано')
            new_val = change.get('new_value', 'Не указано')
            text += f"• {field}: {old_val} → {new_val}\n"
        else:
            text += f"• {field}: {change.get('old_value', 'Не указано')} (без изменений)\n"
    
    text += f"\nИзменений: {len([c for c in changes.values() if c.get('changed')])}"
    
    await message.answer(text, reply_markup=get_edit_confirmation_keyboard(event_id, len([c for c in changes.values() if c.get('changed')])))


# Заглушки для работы с данными
async def validate_date_format(date_str: str) -> bool:
    """Валидация формата даты"""
    # TODO: Реализовать валидацию даты
    return True


async def create_event_in_db(event_data: dict) -> str:
    """Создать ивент в базе данных"""
    # TODO: Реализовать создание в БД
    return "event_123"


async def get_organizer_events(user_id: int) -> list:
    """Получить ивенты организатора"""
    # TODO: Реализовать через БД
    return [
        {
            'id': '1',
            'title': 'Митап Python разработчиков',
            'date': '2025-12-01'
        }
    ]


async def get_event_info(event_id: str) -> dict:
    """Получить информацию об ивенте"""
    # TODO: Реализовать через БД
    return {
        'id': event_id,
        'title': 'Тестовый ивент',
        'date': '2025-12-01 18:00',
        'max_participants': 20,
        'has_image': False
    }


async def get_event_changes(state_data: dict) -> dict:
    """Получить изменения ивента"""
    # TODO: Реализовать логику сравнения изменений
    return {}