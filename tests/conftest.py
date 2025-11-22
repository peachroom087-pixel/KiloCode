"""
Конфигурация для тестирования Telegram-бота
Моки, фикстуры и утилиты для тестирования
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List

# Моки для Pyrogram
class MockMessage:
    """Мок класса Message для тестирования"""
    
    def __init__(self, text: str = None, from_user=None, message_id: int = 1):
        self.text = text
        self.from_user = from_user or MockUser()
        self.message_id = message_id
        self.chat = MockChat()
        self.date = 1234567890
        self.photo = None
        self.reply_markup = None
        
    async def answer(self, text: str, reply_markup=None):
        """Мок метода answer"""
        print(f"Answer: {text}")
        return self
        
    async def edit_text(self, text: str, reply_markup=None):
        """Мок метода edit_text"""
        print(f"Edit: {text}")
        return self
        
    async def reply(self, text: str, reply_markup=None):
        """Мок метода reply"""
        print(f"Reply: {text}")
        return self


class MockCallbackQuery:
    """Мок класса CallbackQuery для тестирования"""
    
    def __init__(self, data: str = "", from_user=None, message: MockMessage = None):
        self.data = data
        self.from_user = from_user or MockUser()
        self.message = message or MockMessage()
        self.id = "callback_123"
        
    async def answer(self, text: str = None, show_alert: bool = False):
        """Мок метода answer"""
        print(f"Callback answer: {text}")
        return self


class MockUser:
    """Мок класса User для тестирования"""
    
    def __init__(self, user_id: int = 123456, username: str = "test_user"):
        self.id = user_id
        self.username = username
        self.first_name = "Test"
        self.last_name = "User"
        self.is_bot = False


class MockChat:
    """Мок класса Chat для тестирования"""
    
    def __init__(self, chat_id: int = 123456):
        self.id = chat_id
        self.type = "private"


class MockFSMContext:
    """Мок класса FSMContext для тестирования"""
    
    def __init__(self):
        self._data = {}
        self._state = None
        
    async def get_data(self):
        """Получить данные состояния"""
        return self._data.copy()
        
    async def update_data(self, **kwargs):
        """Обновить данные состояния"""
        self._data.update(kwargs)
        
    async def set_state(self, state):
        """Установить состояние"""
        self._state = state
        
    async def get_state(self):
        """Получить текущее состояние"""
        return self._state
        
    async def clear(self):
        """Очистить состояние"""
        self._data.clear()
        self._state = None


class MockBot:
    """Мок класса Bot для тестирования"""
    
    def __init__(self):
        self.token = "test_token"
        
    async def send_message(self, chat_id: int, text: str, reply_markup=None):
        """Мок метода send_message"""
        print(f"Send message to {chat_id}: {text}")
        return MockMessage(text, message_id=999)
        
    async def edit_message_text(self, chat_id: int, message_id: int, text: str, reply_markup=None):
        """Мок метода edit_message_text"""
        print(f"Edit message {message_id}: {text}")
        return True
        
    async def send_photo(self, chat_id: int, photo, caption: str = None, reply_markup=None):
        """Мок метода send_photo"""
        print(f"Send photo to {chat_id} with caption: {caption}")
        return MockMessage(caption, message_id=998)


class MockKeyboard:
    """Мок для клавиатур"""
    
    def __init__(self, inline_keyboard=None, reply_keyboard=None):
        self.inline_keyboard = inline_keyboard or []
        self.reply_keyboard = reply_keyboard or []
        
    def as_markup(self, resize_keyboard=True):
        return self


# Фикстуры для тестирования
@pytest.fixture
def mock_bot():
    """Создать мок бота"""
    return MockBot()


@pytest.fixture
def mock_user():
    """Создать мок пользователя"""
    return MockUser()


@pytest.fixture
def mock_message():
    """Создать мок сообщения"""
    return MockMessage()


@pytest.fixture
def mock_callback_query():
    """Создать мок callback запроса"""
    return MockCallbackQuery()


@pytest.fixture
def mock_fsm_context():
    """Создать мок FSM контекста"""
    return MockFSMContext()


@pytest.fixture
def mock_event_data():
    """Мок данные ивента"""
    return {
        'id': '123',
        'title': 'Test Event',
        'date': '2025-12-01 18:00',
        'organizer_name': 'Test Organizer',
        'current_participants': 5,
        'max_participants': 20,
        'has_image': False
    }


@pytest.fixture
def mock_user_events():
    """Мок список ивентов пользователя"""
    return [
        {
            'id': '1',
            'title': 'Event 1',
            'date': '2025-12-01 18:00',
            'status': 'active'
        },
        {
            'id': '2',
            'title': 'Event 2',
            'date': '2025-12-15 10:00',
            'status': 'active'
        },
        {
            'id': '3',
            'title': 'Event 3',
            'date': '2025-11-20 15:00',
            'status': 'completed'
        }
    ]


@pytest.fixture
def available_events():
    """Мок список доступных ивентов для регистрации"""
    return [
        {
            'id': '101',
            'title': 'Python Meetup',
            'date': '2025-12-01 18:00'
        },
        {
            'id': '102',
            'title': 'AI Conference',
            'date': '2025-12-15 10:00'
        },
        {
            'id': '103',
            'title': 'Django Webinar',
            'date': '2025-12-20 15:00'
        }
    ]


@pytest.fixture
def organizer_events():
    """Мок список ивентов организатора"""
    return [
        {
            'id': '201',
            'title': 'Organizer Event 1',
            'date': '2025-12-01 18:00'
        },
        {
            'id': '202',
            'title': 'Organizer Event 2',
            'date': '2025-12-15 10:00'
        }
    ]


# Вспомогательные функции для тестирования
def create_test_message(text: str, user_id: int = 123456, username: str = "test_user") -> MockMessage:
    """Создать тестовое сообщение"""
    return MockMessage(text, MockUser(user_id, username))


def create_test_callback(data: str, user_id: int = 123456, username: str = "test_user") -> MockCallbackQuery:
    """Создать тестовый callback запрос"""
    user = MockUser(user_id, username)
    message = MockMessage("Original message", user)
    return MockCallbackQuery(data, user, message)


def assert_keyboard_contains(keyboard, expected_buttons: List[str]):
    """Проверить, что клавиатура содержит ожидаемые кнопки"""
    # TODO: Реализовать проверку клавиатур
    pass


def assert_message_contains_response(message_text: str, expected_phrases: List[str]):
    """Проверить, что сообщение содержит ожидаемые фразы"""
    for phrase in expected_phrases:
        assert phrase in message_text, f"Message should contain '{phrase}' but got: {message_text}"


# Тестовые данные для различных сценариев
TEST_SCENARIOS = {
    'registration': {
        'valid_title': 'Test Event Registration',
        'valid_date': '2025-12-01 18:00',
        'invalid_title': 'AB',  # слишком короткое название
        'invalid_date': '2020-01-01 12:00',  # дата в прошлом
        'participant_limit': 25
    },
    'cancellation': {
        'event_id': '123',
        'user_id': 123456
    },
    'confirmation': {
        'event_id': '456',
        'response_yes': 'Да',
        'response_no': 'Нет',
        'response_maybe': 'Возможно'
    },
    'event_creation': {
        'valid_title': 'New Test Event',
        'valid_date': '2025-12-10 19:00',
        'valid_limit': 30,
        'skip_limit': 'Пропустить'
    },
    'event_editing': {
        'event_id': '789',
        'new_title': 'Updated Test Event',
        'new_date': '2025-12-15 20:00',
        'new_limit': 50
    }
}


# Мок функции для работы с базой данных
class MockDatabase:
    """Мок для работы с базой данных"""
    
    def __init__(self):
        self.events = {}
        self.users = {}
        self.registrations = {}
        
    async def create_event(self, event_data: Dict[str, Any]) -> str:
        """Создать ивент"""
        event_id = f"event_{len(self.events) + 1}"
        self.events[event_id] = event_data
        return event_id
        
    async def get_event(self, event_id: str) -> Dict[str, Any]:
        """Получить ивент"""
        return self.events.get(event_id)
        
    async def register_user(self, user_id: int, event_id: str) -> bool:
        """Зарегистрировать пользователя"""
        key = f"{user_id}_{event_id}"
        if key in self.registrations:
            return False
        self.registrations[key] = {'status': 'registered', 'confirmation': 'pending'}
        return True
        
    async def unregister_user(self, user_id: int, event_id: str) -> bool:
        """Отменить регистрацию пользователя"""
        key = f"{user_id}_{event_id}"
        if key in self.registrations:
            del self.registrations[key]
            return True
        return False
        
    async def is_user_registered(self, user_id: int, event_id: str) -> bool:
        """Проверить регистрацию пользователя"""
        return f"{user_id}_{event_id}" in self.registrations


@pytest.fixture
def mock_db():
    """Создать мок базу данных"""
    return MockDatabase()