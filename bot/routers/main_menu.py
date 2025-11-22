"""
Главное меню и обработка команды /start
Роутер для основной навигации и приветственного экрана
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.keyboards.reply_keyboards import get_main_menu_keyboard
from bot.keyboards.inline_keyboards import parse_callback_data

router = Router()


@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    """
    Обработка команды /start
    Приветствие и показ главного меню
    """
    await state.clear()
    
    welcome_text = """
◼️ Добро пожаловать в бот для управления ивентами!

Здесь вы можете:
• Зарегистрироваться на ивенты
• Просматривать свои ивенты  
• Подтверждать участие
• (Для организаторов) Создавать и изменять ивенты

Выберите нужное действие в меню ниже.
    """
    
    await message.answer(
        text=welcome_text,
        reply_markup=get_main_menu_keyboard(is_organizer=False)
    )


@router.message(F.text == "Меню")
async def show_main_menu(message: Message, state: FSMContext):
    """
    Показать главное меню
    """
    await state.clear()
    
    # Проверяем, является ли пользователь организатором
    is_organizer = await check_user_role(message.from_user.id)
    
    menu_text = """
◼️ Главное меню

Выберите нужное действие:
    """
    
    await message.answer(
        text=menu_text,
        reply_markup=get_main_menu_keyboard(is_organizer=is_organizer)
    )


@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery, state: FSMContext):
    """
    Обработка нажатия кнопки "Меню" в inline клавиатуре
    """
    await state.clear()
    await callback.message.edit_text("Возвращаемся в главное меню...")
    
    # Проверяем роль пользователя
    is_organizer = await check_user_role(callback.from_user.id)
    
    menu_text = """
◼️ Главное меню

Выберите нужное действие:
    """
    
    await callback.message.answer(
        text=menu_text,
        reply_markup=get_main_menu_keyboard(is_organizer=is_organizer)
    )
    
    await callback.answer()


@router.message(F.text.in_(["Зарегистрироваться", "Мои ивенты", "Подтвердить участие", "Создать ивент", "Изменить ивент"]))
async def handle_main_menu_selection(message: Message, state: FSMContext):
    """
    Обработка выбора в главном меню
    """
    user_id = message.from_user.id
    text = message.text
    
    # Удаляем клавиатуру для этого сообщения
    await message.answer("⏳ Обрабатываю ваш запрос...", reply_markup=None)
    
    if text == "Зарегистрироваться":
        await start_registration_process(message, state)
    elif text == "Мои ивенты":
        await show_user_events(message, state)
    elif text == "Подтвердить участие":
        await start_confirmation_process(message, state)
    elif text == "Создать ивент":
        await start_event_creation(message, state)
    elif text == "Изменить ивент":
        await start_event_editing(message, state)


async def check_user_role(user_id: int) -> bool:
    """
    Проверка, является ли пользователь организатором
    
    Args:
        user_id: ID пользователя
        
    Returns:
        True если пользователь организатор
    """
    # TODO: Реализовать проверку роли через базу данных
    # Пока возвращаем False для всех пользователей
    return False


async def start_registration_process(message: Message, state: FSMContext):
    """
    Начало процесса регистрации на ивент
    """
    from bot.states import RegistrationFSM
    from bot.routers.registration import show_available_events
    
    await state.set_state(RegistrationFSM.waiting_for_event_selection)
    await show_available_events(message, state)


async def show_user_events(message: Message, state: FSMContext):
    """
    Показать ивенты пользователя
    """
    from bot.routers.events import display_user_events
    
    await display_user_events(message, state)


async def start_confirmation_process(message: Message, state: FSMContext):
    """
    Начало процесса подтверждения участия
    """
    from bot.states import ConfirmationManagementFSM
    from bot.routers.confirmation import show_events_for_confirmation
    
    await state.set_state(ConfirmationManagementFSM.waiting_for_event_selection)
    await show_events_for_confirmation(message, state)


async def start_event_creation(message: Message, state: FSMContext):
    """
    Начало создания ивента (только для организаторов)
    """
    from bot.states import EventCreationFSM
    from bot.routers.organizer import start_creating_event
    
    # Проверяем права организатора
    if not await check_user_role(message.from_user.id):
        await message.answer(
            "❌ У вас нет прав для создания ивентов.",
            reply_markup=get_main_menu_keyboard(is_organizer=False)
        )
        return
    
    await state.set_state(EventCreationFSM.waiting_for_event_title)
    await start_creating_event(message, state)


async def start_event_editing(message: Message, state: FSMContext):
    """
    Начало изменения ивента (только для организаторов)
    """
    from bot.states import EventEditFSM
    from bot.routers.organizer import show_organizer_events
    
    # Проверяем права организатора
    if not await check_user_role(message.from_user.id):
        await message.answer(
            "❌ У вас нет прав для изменения ивентов.",
            reply_markup=get_main_menu_keyboard(is_organizer=False)
        )
        return
    
    await state.set_state(EventEditFSM.waiting_for_event_selection)
    await show_organizer_events(message, state)