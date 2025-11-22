"""
Telegram-бот для управления ивентами
Главный файл запуска приложения
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher

from bot.bot import setup_bot, setup_dispatcher
from bot.database import init_database
from config import config


async def main():
    """Главная функция запуска бота"""
    # Настройка логирования
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Инициализация базы данных
    logging.info("Инициализация базы данных...")
    db = init_database(config.bot.db_url)
    
    # Инициализация бота и диспетчера
    bot = setup_bot(config.bot.token)
    dp = setup_dispatcher()
    
    # Регистрация роутеров
    from bot.bot import register_routers
    register_routers(dp)
    
    # Запуск бота
    try:
        logging.info("Бот запускается...")
        await dp.start_polling(bot, drop_pending_updates=True)
    except Exception as e:
        logging.error(f"Ошибка запуска бота: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())