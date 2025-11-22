"""
Работа с базой данных для Telegram-бота
SQLite схема и функции для всех операций
"""

import sqlite3
import aiosqlite
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

# Настройка логирования
logger = logging.getLogger(__name__)


class Database:
    """Класс для работы с базой данных"""
    
    def __init__(self, db_url: str):
        """
        Инициализация подключения к БД
        
        Args:
            db_url: URL подключения к базе данных
        """
        self.db_url = db_url
        self.init_db()
    
    def get_db_path(self):
        """Получить корректный путь к базе данных для sqlite3"""
        if self.db_url.startswith('sqlite:///'):
            return self.db_url.replace('sqlite:///', '')
        return self.db_url
    
    def init_db(self):
        """Инициализация структуры базы данных"""
        logger.info("Инициализация базы данных...")
        self.create_tables()
    
    def create_tables(self):
        """Создание всех необходимых таблиц"""
        with sqlite3.connect(self.get_db_path()) as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT NOT NULL,
                    last_name TEXT,
                    is_organizer BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Таблица ивентов
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    event_date TIMESTAMP NOT NULL,
                    max_participants INTEGER,
                    current_participants INTEGER DEFAULT 0,
                    organizer_id INTEGER NOT NULL,
                    image_file_id TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (organizer_id) REFERENCES users (telegram_id)
                )
            """)
            
            # Таблица регистраций
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    event_id INTEGER NOT NULL,
                    status TEXT DEFAULT 'registered',
                    confirmation_status TEXT DEFAULT 'pending',
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (telegram_id),
                    FOREIGN KEY (event_id) REFERENCES events (id),
                    UNIQUE(user_id, event_id)
                )
            """)
            
            # Таблица подтверждений участия
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS confirmations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    event_id INTEGER NOT NULL,
                    response TEXT NOT NULL,
                    confirmed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (telegram_id),
                    FOREIGN KEY (event_id) REFERENCES events (id),
                    UNIQUE(user_id, event_id)
                )
            """)
            
            # Индексы для улучшения производительности
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_organizer ON events(organizer_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_registrations_user ON registrations(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_registrations_event ON registrations(event_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_confirmations_user_event ON confirmations(user_id, event_id)")
            
            conn.commit()
            logger.info("Таблицы базы данных созданы успешно")


# ==================== ФУНКЦИИ РАБОТЫ С ПОЛЬЗОВАТЕЛЯМИ ====================

async def get_or_create_user(db: Database, telegram_id: int, username: str = None, 
                           first_name: str = "", last_name: str = None) -> Dict[str, Any]:
    """
    Получить или создать пользователя
    
    Args:
        db: Экземпляр базы данных
        telegram_id: ID пользователя в Telegram
        username: Username в Telegram
        first_name: Имя
        last_name: Фамилия
        
    Returns:
        Словарь с данными пользователя
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        user = await cursor.fetchone()
        
        if user:
            return dict(user)
        
        # Создаем нового пользователя
        await conn.execute(
            """INSERT INTO users (telegram_id, username, first_name, last_name)
               VALUES (?, ?, ?, ?)""",
            (telegram_id, username, first_name, last_name)
        )
        await conn.commit()
        
        # Возвращаем созданного пользователя
        cursor = await conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        user = await cursor.fetchone()
        return dict(user)


async def is_user_organizer(db: Database, telegram_id: int) -> bool:
    """
    Проверить, является ли пользователь организатором
    
    Args:
        db: Экземпляр базы данных
        telegram_id: ID пользователя
        
    Returns:
        True если пользователь организатор
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            "SELECT is_organizer FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
        result = await cursor.fetchone()
        return result[0] if result else False


async def make_user_organizer(db: Database, telegram_id: int) -> bool:
    """
    Сделать пользователя организатором
    
    Args:
        db: Экземпляр базы данных
        telegram_id: ID пользователя
        
    Returns:
        True если успешно
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            "UPDATE users SET is_organizer = TRUE WHERE telegram_id = ?",
            (telegram_id,)
        )
        await conn.commit()
        return cursor.rowcount > 0


# ==================== ФУНКЦИИ РАБОТЫ С ИВЕНТАМИ ====================

async def create_event(db: Database, title: str, event_date: str, 
                     max_participants: Optional[int], organizer_id: int,
                     description: str = "", image_file_id: str = None) -> int:
    """
    Создать новый ивент
    
    Args:
        db: Экземпляр базы данных
        title: Название ивента
        event_date: Дата ивента в формате YYYY-MM-DD HH:MM
        max_participants: Максимальное количество участников
        organizer_id: ID организатора
        description: Описание ивента
        image_file_id: ID изображения в Telegram
        
    Returns:
        ID созданного ивента
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            """INSERT INTO events (title, description, event_date, max_participants, 
               organizer_id, image_file_id) VALUES (?, ?, ?, ?, ?, ?)""",
            (title, description, event_date, max_participants, organizer_id, image_file_id)
        )
        await conn.commit()
        return cursor.lastrowid


async def get_event(db: Database, event_id: int) -> Optional[Dict[str, Any]]:
    """
    Получить информацию об ивенте
    
    Args:
        db: Экземпляр базы данных
        event_id: ID ивента
        
    Returns:
        Словарь с данными ивента или None
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT e.*, u.first_name as organizer_name 
               FROM events e 
               JOIN users u ON e.organizer_id = u.telegram_id 
               WHERE e.id = ? AND e.is_active = TRUE""",
            (event_id,)
        )
        event = await cursor.fetchone()
        return dict(event) if event else None


async def get_organizer_events(db: Database, organizer_id: int) -> List[Dict[str, Any]]:
    """
    Получить ивенты организатора
    
    Args:
        db: Экземпляр базы данных
        organizer_id: ID организатора
        
    Returns:
        Список ивентов
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            "SELECT * FROM events WHERE organizer_id = ? AND is_active = TRUE ORDER BY event_date DESC",
            (organizer_id,)
        )
        events = await cursor.fetchall()
        return [dict(event) for event in events]


async def get_available_events(db: Database) -> List[Dict[str, Any]]:
    """
    Получить доступные ивенты для регистрации
    
    Args:
        db: Экземпляр базы данных
        
    Returns:
        Список доступных ивентов
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT e.*, u.first_name as organizer_name 
               FROM events e 
               JOIN users u ON e.organizer_id = u.telegram_id 
               WHERE e.is_active = TRUE AND e.event_date > ? 
               ORDER BY e.event_date ASC""",
            (datetime.now().isoformat(),)
        )
        events = await cursor.fetchall()
        return [dict(event) for event in events]


async def update_event(db: Database, event_id: int, **kwargs) -> bool:
    """
    Обновить информацию об ивенте
    
    Args:
        db: Экземпляр базы данных
        event_id: ID ивента
        **kwargs: Поля для обновления
        
    Returns:
        True если успешно
    """
    if not kwargs:
        return False
    
    # Строим SQL запрос динамически
    set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
    values = list(kwargs.values()) + [event_id]
    
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            f"UPDATE events SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            values
        )
        await conn.commit()
        return cursor.rowcount > 0


# ==================== ФУНКЦИИ РАБОТЫ С РЕГИСТРАЦИЯМИ ====================

async def register_user_for_event(db: Database, user_id: int, event_id: int) -> bool:
    """
    Зарегистрировать пользователя на ивент
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        event_id: ID ивента
        
    Returns:
        True если успешно
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        try:
            # Проверяем лимит участников
            cursor = await conn.execute(
                "SELECT current_participants, max_participants FROM events WHERE id = ?",
                (event_id,)
            )
            result = await cursor.fetchone()
            
            if result:
                current, max_limit = result
                if max_limit and current >= max_limit:
                    return False  # Достигнут лимит
            
            # Добавляем регистрацию
            await conn.execute(
                "INSERT OR IGNORE INTO registrations (user_id, event_id) VALUES (?, ?)",
                (user_id, event_id)
            )
            
            # Обновляем счетчик участников
            await conn.execute(
                "UPDATE events SET current_participants = current_participants + 1 WHERE id = ?",
                (event_id,)
            )
            
            await conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Ошибка регистрации пользователя {user_id} на ивент {event_id}: {e}")
            return False


async def unregister_user_from_event(db: Database, user_id: int, event_id: int) -> bool:
    """
    Отменить регистрацию пользователя
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        event_id: ID ивента
        
    Returns:
        True если успешно
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        try:
            # Удаляем регистрацию
            await conn.execute(
                "DELETE FROM registrations WHERE user_id = ? AND event_id = ?",
                (user_id, event_id)
            )
            
            # Уменьшаем счетчик участников
            await conn.execute(
                "UPDATE events SET current_participants = MAX(current_participants - 1, 0) WHERE id = ?",
                (event_id,)
            )
            
            await conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отмены регистрации пользователя {user_id} с ивента {event_id}: {e}")
            return False


async def get_user_events(db: Database, user_id: int) -> List[Dict[str, Any]]:
    """
    Получить ивенты пользователя
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        
    Returns:
        Список ивентов пользователя
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        
        # Получаем активные ивенты
        cursor = await conn.execute(
            """SELECT e.*, r.registered_at 
               FROM events e 
               JOIN registrations r ON e.id = r.event_id 
               WHERE r.user_id = ? AND e.event_date >= ? AND e.is_active = TRUE 
               ORDER BY e.event_date ASC""",
            (user_id, datetime.now().date().isoformat())
        )
        active_events = await cursor.fetchall()
        
        # Получаем завершенные ивенты
        cursor = await conn.execute(
            """SELECT e.*, r.registered_at 
               FROM events e 
               JOIN registrations r ON e.id = r.event_id 
               WHERE r.user_id = ? AND e.event_date < ? AND e.is_active = TRUE 
               ORDER BY e.event_date DESC""",
            (user_id, datetime.now().date().isoformat())
        )
        completed_events = await cursor.fetchall()
        
        # Добавляем статус к ивентам
        active = [dict(event) | {'status': 'active'} for event in active_events]
        completed = [dict(event) | {'status': 'completed'} for event in completed_events]
        
        return active + completed


async def is_user_registered(db: Database, user_id: int, event_id: int) -> bool:
    """
    Проверить, зарегистрирован ли пользователь на ивент
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        event_id: ID ивента
        
    Returns:
        True если зарегистрирован
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            "SELECT COUNT(*) FROM registrations WHERE user_id = ? AND event_id = ?",
            (user_id, event_id)
        )
        result = await cursor.fetchone()
        return result[0] > 0


# ==================== ФУНКЦИИ РАБОТЫ С ПОДТВЕРЖДЕНИЯМИ ====================

async def update_confirmation_status(db: Database, user_id: int, event_id: int, 
                                   status: str) -> bool:
    """
    Обновить статус подтверждения участия
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        event_id: ID ивента
        status: Статус (confirmed, declined, maybe)
        
    Returns:
        True если успешно
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        try:
            # Обновляем или создаем запись подтверждения
            await conn.execute(
                """INSERT OR REPLACE INTO confirmations (user_id, event_id, response) 
                   VALUES (?, ?, ?)""",
                (user_id, event_id, status)
            )
            
            # Обновляем статус в регистрации
            await conn.execute(
                "UPDATE registrations SET confirmation_status = ? WHERE user_id = ? AND event_id = ?",
                (status, user_id, event_id)
            )
            
            await conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Ошибка обновления подтверждения для пользователя {user_id}, ивент {event_id}: {e}")
            return False


async def get_events_requiring_confirmation(db: Database, user_id: int) -> List[Dict[str, Any]]:
    """
    Получить ивенты, требующие подтверждения участия
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        
    Returns:
        Список ивентов, требующих подтверждения
    """
    from datetime import datetime, timedelta
    
    # Ивенты, на которые пользователь зарегистрирован и до которых 2 дня
    confirmation_date = datetime.now() + timedelta(days=2)
    
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT DISTINCT e.* 
               FROM events e 
               JOIN registrations r ON e.id = r.event_id 
               WHERE r.user_id = ? 
               AND e.event_date BETWEEN ? AND ? 
               AND e.is_active = TRUE
               ORDER BY e.event_date ASC""",
            (user_id, datetime.now().isoformat(), confirmation_date.isoformat())
        )
        events = await cursor.fetchall()
        return [dict(event) for event in events]


async def get_confirmation_status(db: Database, user_id: int, event_id: int) -> str:
    """
    Получить статус подтверждения участия
    
    Args:
        db: Экземпляр базы данных
        user_id: ID пользователя
        event_id: ID ивента
        
    Returns:
        Статус подтверждения (pending, confirmed, declined, maybe)
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            "SELECT confirmation_status FROM registrations WHERE user_id = ? AND event_id = ?",
            (user_id, event_id)
        )
        result = await cursor.fetchone()
        return result[0] if result else 'pending'


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

async def is_event_full(db: Database, event_id: int) -> bool:
    """
    Проверить, достигнут ли лимит участников ивента
    
    Args:
        db: Экземпляр базы данных
        event_id: ID ивента
        
    Returns:
        True если ивент полный
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        cursor = await conn.execute(
            "SELECT current_participants, max_participants FROM events WHERE id = ?",
            (event_id,)
        )
        result = await cursor.fetchone()
        
        if result:
            current, max_limit = result
            return max_limit is not None and current >= max_limit
        
        return False


async def get_event_participants(db: Database, event_id: int) -> List[Dict[str, Any]]:
    """
    Получить список участников ивента
    
    Args:
        db: Экземпляр базы данных
        event_id: ID ивента
        
    Returns:
        Список участников
    """
    async with aiosqlite.connect(db.db_url.replace('sqlite:///', '')) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """SELECT u.telegram_id, u.username, u.first_name, u.last_name, 
               r.registered_at, c.response as confirmation_status
               FROM users u
               JOIN registrations r ON u.telegram_id = r.user_id
               LEFT JOIN confirmations c ON u.telegram_id = c.user_id AND c.event_id = r.event_id
               WHERE r.event_id = ?
               ORDER BY r.registered_at ASC""",
            (event_id,)
        )
        participants = await cursor.fetchall()
        return [dict(participant) for participant in participants]


# Глобальный экземпляр базы данных
database = None

def init_database(db_url: str):
    """Инициализация глобального экземпляра базы данных"""
    global database
    database = Database(db_url)
    return database