"""
Конфигурационный файл для Telegram-бота
"""

import os
from dataclasses import dataclass
from typing import Optional

# Загрузка переменных окружения из .env файла
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Using system environment variables only.")


@dataclass
class BotConfig:
    """Конфигурация бота"""
    token: str
    admin_ids: list[int]
    db_url: str
    redis_url: Optional[str] = None
    api_id: Optional[int] = None
    api_hash: Optional[str] = None
    
    @classmethod
    def from_env(cls):
        """Создание конфигурации из переменных окружения"""
        # Парсинг ADMIN_IDS
        admin_ids_str = os.getenv("ADMIN_IDS", "")
        admin_ids = []
        if admin_ids_str:
            try:
                admin_ids = [int(uid.strip()) for uid in admin_ids_str.split(",") if uid.strip()]
            except ValueError:
                print(f"Warning: Invalid ADMIN_IDS format: {admin_ids_str}")
        
        # Парсинг API_ID
        api_id = None
        api_id_str = os.getenv("API_ID")
        if api_id_str:
            try:
                api_id = int(api_id_str)
            except ValueError:
                print(f"Warning: Invalid API_ID format: {api_id_str}")
        
        return cls(
            token=os.getenv("BOT_TOKEN", ""),
            admin_ids=admin_ids,
            db_url=os.getenv("DATABASE_URL", "sqlite:///bot.db"),
            redis_url=os.getenv("REDIS_URL"),
            api_id=api_id,
            api_hash=os.getenv("API_HASH")
        )


@dataclass
class FSMConfig:
    """Конфигурация FSM"""
    state_timeout: int = 600  # 10 минут в секундах
    max_callback_data_size: int = 64  # байт
    debounce_timeout: int = 2  # секунды для защиты от спама


@dataclass
class AppConfig:
    """Общая конфигурация приложения"""
    bot: BotConfig
    fsm: FSMConfig
    
    @classmethod
    def load(cls):
        """Загрузка конфигурации"""
        return cls(
            bot=BotConfig.from_env(),
            fsm=FSMConfig()
        )


# Экземпляр конфигурации
config = AppConfig.load()

# Токен бота для импорта
BOT_TOKEN = config.bot.token

# Настройки для обработки ошибок
ERROR_HANDLING_CONFIG = {
    'max_retries': 3,
    'retry_delay': 1.0,
    'callback_timeout': 15.0,  # секунд для обработки callback
    'message_response_timeout': 3.0  # секунд для ответа на сообщения
}