"""
Скрипт для сброса webhook и запуска бота
"""

import asyncio
import logging
from aiogram import Bot
from config import config


async def reset_webhook():
    """Сброс webhook перед запуском polling"""
    bot = Bot(token=config.bot.token)
    try:
        # Удаляем webhook
        await bot.delete_webhook(drop_pending_updates=True)
        logging.info("Webhook успешно удален")
        
        # Получаем информацию о боте
        me = await bot.get_me()
        logging.info(f"Бот: @{me.username} (ID: {me.id})")
        
    except Exception as e:
        logging.error(f"Ошибка при сбросе webhook: {e}")
    finally:
        await bot.session.close()


async def main():
    """Главная функция"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Сбрасываем webhook
    await reset_webhook()
    
    # Запускаем основной бот
    from main import main as bot_main
    await bot_main()


if __name__ == "__main__":
    asyncio.run(main())
