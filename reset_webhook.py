"""
Скрипт для сброса webhook
"""

import asyncio
import logging
from aiogram import Bot
from config import config


async def main():
    """Сброс webhook"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    bot = Bot(token=config.bot.token)
    try:
        # Удаляем webhook и сбрасываем pending updates
        result = await bot.delete_webhook(drop_pending_updates=True)
        logging.info(f"Webhook удален: {result}")
        
        # Получаем информацию о боте
        me = await bot.get_me()
        logging.info(f"Бот готов: @{me.username} (ID: {me.id})")
        
    except Exception as e:
        logging.error(f"Ошибка: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
