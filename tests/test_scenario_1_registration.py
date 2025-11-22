"""
Тест для Сценария 1: Регистрация участника на ивент
RegistrationFSM - Тестирование полного процесса регистрации
"""

import pytest
from unittest.mock import patch, AsyncMock
from aiogram.fsm.state import State

# Импортируем моки из conftest
from tests.conftest import (
    create_test_message, 
    create_test_callback, 
    MockUser, 
    MockMessage, 
    MockCallbackQuery,
    MockFSMContext
)

# Импортируем компоненты для тестирования
from bot.states import RegistrationFSM
from bot.keyboards.inline_keyboards import create_callback_data, parse_callback_data


class TestRegistrationScenario:
    """Тесты для сценария регистрации на ивент"""
    
    @pytest.mark.asyncio
    async def test_start_registration_process(self, mock_user, available_events):
        """Тест запуска процесса регистрации"""
        # Создаем тестовое сообщение
        message = create_test_message("Зарегистрироваться", mock_user.id)
        
        # Мокируем функции бота
        with patch('bot.routers.main_menu.get_main_menu_keyboard') as mock_keyboard, \
             patch('bot.routers.registration.show_available_events') as mock_show:
            
            # Мокируем возвращаемые значения
            mock_keyboard.return_value = MockMessage("Keyboard").reply_markup
            
            # Вызываем функцию запуска регистрации
            from bot.routers.main_menu import start_registration_process
            await start_registration_process(message, MockFSMContext())
            
            # Проверяем вызовы
            mock_show.assert_called_once_with(message, pytest.any)
    
    @pytest.mark.asyncio
    async def test_show_available_events(self, mock_user, available_events):
        """Тест отображения доступных ивентов"""
        # Создаем контекст FSM
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.waiting_for_event_selection)
        
        # Создаем тестовое сообщение
        message = create_test_message("Доступные ивенты", mock_user.id)
        
        # Мокируем функции
        with patch('bot.routers.registration.get_available_events_for_user') as mock_get_events, \
             patch('bot.keyboards.inline_keyboards.get_events_list_keyboard') as mock_keyboard, \
             patch('bot.keyboards.reply_keyboards.get_navigation_keyboard') as mock_nav_keyboard:
            
            # Настройка моков
            mock_get_events.return_value = available_events
            mock_keyboard.return_value = MockMessage("Keyboard").reply_markup
            mock_nav_keyboard.return_value = MockMessage("Nav Keyboard").reply_markup
            
            # Вызываем функцию
            from bot.routers.registration import show_available_events
            await show_available_events(message, state)
            
            # Проверяем вызовы
            mock_get_events.assert_called_once_with(mock_user.id)
            mock_keyboard.assert_called_once_with(available_events)
            
            # Проверяем ответ на сообщение
            message.answer.assert_called_once()
            args, kwargs = message.answer.call_args
            assert "Доступные ивенты для регистрации" in args[0]
    
    @pytest.mark.asyncio
    async def test_no_available_events(self, mock_user):
        """Тест отображения когда нет доступных ивентов"""
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.waiting_for_event_selection)
        
        message = create_test_message("Нет ивентов", mock_user.id)
        
        with patch('bot.routers.registration.get_available_events_for_user') as mock_get_events:
            mock_get_events.return_value = []
            
            from bot.routers.registration import show_available_events
            await show_available_events(message, state)
            
            # Проверяем сообщение об отсутствии ивентов
            message.answer.assert_called_once()
            args, kwargs = message.answer.call_args
            assert "Нет доступных ивентов" in args[0]
    
    @pytest.mark.asyncio
    async def test_event_selection_callback(self, mock_user, mock_event_data):
        """Тест обработки выбора ивента через callback"""
        event_id = "123"
        callback_data = create_callback_data("event_select", eid=event_id)
        
        # Создаем callback запрос
        callback = create_test_callback(callback_data, mock_user.id)
        
        # Мокируем функции
        with patch('bot.routers.registration.get_event_info') as mock_get_info, \
             patch('bot.routers.registration.is_user_registered') as mock_is_registered, \
             patch('bot.routers.registration.is_event_full') as mock_is_full, \
             patch('bot.routers.registration.show_registration_confirmation') as mock_show_conf:
            
            # Настройка моков
            mock_get_info.return_value = mock_event_data
            mock_is_registered.return_value = False
            mock_is_full.return_value = False
            mock_show_conf.return_value = AsyncMock()
            
            # Создаем контекст
            state = MockFSMContext()
            
            # Вызываем обработчик
            from bot.routers.registration import process_event_selection
            await process_event_selection(callback, state)
            
            # Проверяем вызовы
            callback.answer.assert_called_once()
            mock_get_info.assert_called_once_with(event_id)
            mock_is_registered.assert_called_once_with(mock_user.id, event_id)
            mock_is_full.assert_called_once_with(event_id)
            
            # Проверяем сохранение данных в состоянии
            state_data = await state.get_data()
            assert state_data['selected_event_id'] == event_id
    
    @pytest.mark.asyncio
    async def test_event_already_registered(self, mock_user, mock_event_data):
        """Тест попытки регистрации на уже зарегистрированный ивент"""
        event_id = "123"
        callback_data = create_callback_data("event_select", eid=event_id)
        
        callback = create_test_callback(callback_data, mock_user.id)
        
        with patch('bot.routers.registration.get_event_info') as mock_get_info, \
             patch('bot.routers.registration.is_user_registered') as mock_is_registered:
            
            mock_get_info.return_value = mock_event_data
            mock_is_registered.return_value = True
            
            from bot.routers.registration import process_event_selection
            await process_event_selection(callback, MockFSMContext())
            
            # Проверяем сообщение об ошибке
            callback.message.edit_text.assert_called_once()
            args, kwargs = callback.message.edit_text.call_args
            assert "уже зарегистрированы" in args[0]
    
    @pytest.mark.asyncio
    async def test_event_full(self, mock_user, mock_event_data):
        """Тест попытки регистрации на полный ивент"""
        event_id = "123"
        callback_data = create_callback_data("event_select", eid=event_id)
        
        callback = create_test_callback(callback_data, mock_user.id)
        
        with patch('bot.routers.registration.get_event_info') as mock_get_info, \
             patch('bot.routers.registration.is_user_registered') as mock_is_registered, \
             patch('bot.routers.registration.is_event_full') as mock_is_full:
            
            mock_get_info.return_value = mock_event_data
            mock_is_registered.return_value = False
            mock_is_full.return_value = True
            
            from bot.routers.registration import process_event_selection
            await process_event_selection(callback, MockFSMContext())
            
            # Проверяем сообщение о полном ивенте
            callback.message.edit_text.assert_called_once()
            args, kwargs = callback.message.edit_text.call_args
            assert "достигнут лимит участников" in args[0]
    
    @pytest.mark.asyncio
    async def test_back_to_event_selection(self, mock_user):
        """Тест возврата к выбору ивента"""
        message = create_test_message("Назад", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_registration_confirmation)
        
        with patch('bot.routers.registration.show_available_events') as mock_show:
            
            from bot.routers.registration import back_to_event_selection
            await back_to_event_selection(message, state)
            
            # Проверяем изменение состояния
            current_state = await state.get_state()
            assert current_state == RegistrationFSM.waiting_for_event_selection
            
            # Проверяем вызов отображения ивентов
            mock_show.assert_called_once_with(message, state)
    
    @pytest.mark.asyncio
    async def test_cancel_registration_to_menu(self, mock_user):
        """Тест отмены регистрации и возврата в меню"""
        message = create_test_message("Меню", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_registration_confirmation)
        
        with patch('bot.routers.main_menu.show_main_menu') as mock_show_menu:
            
            from bot.routers.registration import cancel_registration_to_menu
            await cancel_registration_to_menu(message, state)
            
            # Проверяем очистку состояния
            assert await state.get_state() is None
            
            # Проверяем вызов главного меню
            mock_show_menu.assert_called_once_with(message, state)
    
    @pytest.mark.asyncio
    async def test_confirm_registration(self, mock_user):
        """Тест подтверждения регистрации"""
        message = create_test_message("Да", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_registration_confirmation)
        
        # Сохраняем выбранный ивент
        await state.update_data(selected_event_id="123")
        
        with patch('bot.routers.registration.register_user_for_event') as mock_register, \
             patch('bot.routers.registration.show_post_registration_actions') as mock_show_actions:
            
            mock_register.return_value = True
            
            from bot.routers.registration import confirm_registration
            await confirm_registration(message, state)
            
            # Проверяем вызов регистрации
            mock_register.assert_called_once_with(mock_user.id, "123")
            
            # Проверяем изменение состояния
            assert await state.get_state() == RegistrationFSM.awaiting_post_registration_action
    
    @pytest.mark.asyncio
    async def test_registration_failed(self, mock_user):
        """Тест неудачной регистрации"""
        message = create_test_message("Да", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_registration_confirmation)
        
        await state.update_data(selected_event_id="123")
        
        with patch('bot.routers.registration.register_user_for_event') as mock_register:
            
            mock_register.return_value = False
            
            from bot.routers.registration import confirm_registration
            await confirm_registration(message, state)
            
            # Проверяем сообщение об ошибке
            message.answer.assert_called_once()
            args, kwargs = message.answer.call_args
            assert "Ошибка регистрации" in args[0]
    
    @pytest.mark.asyncio
    async def test_deny_registration(self, mock_user):
        """Тест отказа от регистрации"""
        message = create_test_message("Нет", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_registration_confirmation)
        
        with patch('bot.routers.main_menu.show_main_menu') as mock_show_menu:
            
            from bot.routers.registration import cancel_registration
            await cancel_registration(message, state)
            
            # Проверяем очистку состояния
            assert await state.get_state() is None
            
            # Проверяем возврат в меню
            mock_show_menu.assert_called_once_with(message, state)
    
    @pytest.mark.asyncio
    async def test_add_to_calendar(self, mock_user):
        """Тест добавления в календарь"""
        event_id = "123"
        callback_data = create_callback_data("add_calendar", eid=event_id)
        
        callback = create_test_callback(callback_data, mock_user.id)
        
        from bot.routers.registration import add_to_calendar
        await add_to_calendar(callback)
        
        # Проверяем ответ на callback
        callback.answer.assert_called_once_with("📅 Событие добавлено в календарь!")
        
        # Проверяем отправку сообщения
        callback.message.answer.assert_called_once_with("✅ Событие добавлено в ваш календарь")
    
    @pytest.mark.asyncio
    async def test_set_reminder(self, mock_user):
        """Тест установки напоминания"""
        event_id = "123"
        callback_data = create_callback_data("set_reminder", eid=event_id)
        
        callback = create_test_callback(callback_data, mock_user.id)
        
        from bot.routers.registration import set_reminder
        await set_reminder(callback)
        
        # Проверяем ответ на callback
        callback.answer.assert_called_once_with("⏰ Напоминание установлено!")
        
        # Проверяем отправку сообщения
        callback.message.answer.assert_called_once_with("✅ Напоминание установлено на 2 дня до события")
    
    @pytest.mark.asyncio
    async def test_finish_registration_to_menu(self, mock_user):
        """Тест завершения регистрации и возврата в меню"""
        message = create_test_message("Меню", mock_user.id)
        state = MockFSMContext()
        await state.set_state(RegistrationFSM.awaiting_post_registration_action)
        
        with patch('bot.routers.main_menu.show_main_menu') as mock_show_menu:
            
            from bot.routers.registration import finish_registration_to_menu
            await finish_registration_to_menu(message, state)
            
            # Проверяем очистку состояния
            assert await state.get_state() is None
            
            # Проверяем возврат в меню
            mock_show_menu.assert_called_once_with(message, state)
    
    @pytest.mark.asyncio
    async def test_registration_callback_data_optimization(self):
        """Тест оптимизации callback_data"""
        # Тестируем создание и парсинг callback_data
        event_id = "123"
        title = "Test Event"
        
        callback_data = create_callback_data("event_select", eid=event_id, t=title)
        
        # Проверяем, что callback_data создается
        assert callback_data is not None
        assert len(callback_data.encode('utf-8')) <= 64  # Максимальный размер
        
        # Проверяем парсинг
        parsed_data = parse_callback_data(callback_data)
        assert parsed_data['a'] == 'event_select'
        assert parsed_data['eid'] == event_id
        assert parsed_data['t'] == title