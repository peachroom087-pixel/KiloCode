"""
Database setup script for Telegram Event Bot
This script initializes the database and creates all necessary tables.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to Python path
sys.path.append(str(Path(__file__).parent))

from bot.database import init_database
from config import config


async def setup_database():
    """Setup and initialize the database"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Начинается настройка базы данных...")
        logger.info(f"URL базы данных: {config.bot.db_url}")
        
        # Initialize database
        db = init_database(config.bot.db_url)
        
        logger.info("База данных успешно настроена!")
        logger.info("Таблицы созданы и готовы к использованию.")
        
        # Test database connection
        logger.info("Тестирование подключения к базе данных...")
        
        from bot.database import get_or_create_user
        test_user = await get_or_create_user(
            db, 
            telegram_id=123456789,  # Test user
            username="test_user",
            first_name="Test",
            last_name="User"
        )
        
        logger.info(f"Тестовое подключение успешно! User ID: {test_user['id']}")
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при настройке базы данных: {e}")
        return False


if __name__ == "__main__":
    print("Telegram Event Bot - Database Setup")
    print("=" * 40)
    
    success = asyncio.run(setup_database())
    
    if success:
        print("\n✅ База данных успешно настроена!")
        print("Теперь вы можете запустить бота командой: python main.py")
    else:
        print("\n❌ Ошибка при настройке базы данных!")
        print("Проверьте конфигурацию в файле .env")
    
    sys.exit(0 if success else 1)