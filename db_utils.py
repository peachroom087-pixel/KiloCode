"""
Database utilities for Telegram Event Bot
Functions for database maintenance, backup, and status checking
"""

import asyncio
import logging
import sqlite3
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from bot.database import database, init_database
from config import config


async def get_database_stats():
    """Get database statistics"""
    if not database:
        print("❌ База данных не инициализирована!")
        return
    
    try:
        from bot.database import get_available_events, get_or_create_user
        
        # Get basic stats
        events = await get_available_events(database)
        
        print("📊 Статистика базы данных:")
        print(f"   📅 Доступных ивентов: {len(events)}")
        
        # Get total users count
        async with sqlite3.connect(database.db_url) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            users_count = cursor.fetchone()[0]
            print(f"   👥 Всего пользователей: {users_count}")
            
            cursor.execute("SELECT COUNT(*) FROM events WHERE is_active = TRUE")
            active_events_count = cursor.fetchone()[0]
            print(f"   🎯 Активных ивентов: {active_events_count}")
            
            cursor.execute("SELECT COUNT(*) FROM registrations")
            registrations_count = cursor.fetchone()[0]
            print(f"   📝 Всего регистраций: {registrations_count}")
            
            cursor.execute("SELECT COUNT(*) FROM users WHERE is_organizer = TRUE")
            organizers_count = cursor.fetchone()[0]
            print(f"   👑 Организаторов: {organizers_count}")
        
    except Exception as e:
        print(f"❌ Ошибка при получении статистики: {e}")


async def backup_database():
    """Create a backup of the database"""
    if not database:
        print("❌ База данных не инициализирована!")
        return False
    
    try:
        db_path = database.db_url.replace("sqlite:///", "")
        if not Path(db_path).exists():
            print("❌ Файл базы данных не найден!")
            return False
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{db_path}.backup_{timestamp}"
        
        shutil.copy2(db_path, backup_path)
        print(f"✅ Резервная копия создана: {backup_path}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании резервной копии: {e}")
        return False


async def reset_database():
    """Reset the database (delete all data but keep tables)"""
    if not database:
        print("❌ База данных не инициализирована!")
        return False
    
    try:
        async with sqlite3.connect(database.db_url) as conn:
            cursor = conn.cursor()
            
            # Delete all data but keep table structure
            tables = ['confirmations', 'registrations', 'events', 'users']
            for table in tables:
                cursor.execute(f"DELETE FROM {table}")
            
            conn.commit()
            
        print("✅ База данных очищена (таблицы сохранены)")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при очистке базы данных: {e}")
        return False


async def show_recent_events(limit: int = 5):
    """Show recent events from database"""
    if not database:
        print("❌ База данных не инициализирована!")
        return
    
    try:
        async with sqlite3.connect(database.db_url) as conn:
            conn.row_factory = sqlite3.Row
            cursor = await conn.execute("""
                SELECT e.*, u.first_name as organizer_name 
                FROM events e 
                JOIN users u ON e.organizer_id = u.telegram_id 
                WHERE e.is_active = TRUE 
                ORDER BY e.created_at DESC 
                LIMIT ?
            """, (limit,))
            
            events = await cursor.fetchall()
            
            print(f"📅 Последние {len(events)} ивентов:")
            for i, event in enumerate(events, 1):
                print(f"   {i}. {event['title']} (Организатор: {event['organizer_name']})")
                print(f"      Дата: {event['event_date']}")
                print(f"      Участников: {event['current_participants']}/{event['max_participants'] or '∞'}")
                print()
                
    except Exception as e:
        print(f"❌ Ошибка при получении ивентов: {e}")


async def main():
    """Main function for database utilities"""
    import sys
    
    if len(sys.argv) < 2:
        print("Database Utilities for Telegram Event Bot")
        print("Usage: python db_utils.py <command>")
        print()
        print("Commands:")
        print("  stats     - Show database statistics")
        print("  backup    - Create database backup")
        print("  reset     - Reset database (delete all data)")
        print("  events    - Show recent events")
        print("  setup     - Initialize database")
        return
    
    command = sys.argv[1].lower()
    
    # Initialize database first
    if command != "setup":
        init_database(config.bot.db_url)
    
    if command == "stats":
        await get_database_stats()
    elif command == "backup":
        await backup_database()
    elif command == "reset":
        response = input("⚠️  Вы уверены, что хотите очистить базу данных? (yes/no): ")
        if response.lower() in ['yes', 'y', 'да']:
            await reset_database()
        else:
            print("Операция отменена.")
    elif command == "events":
        await show_recent_events()
    elif command == "setup":
        print("Setting up database...")
        db = init_database(config.bot.db_url)
        print("✅ Database initialized successfully!")
    else:
        print(f"❌ Неизвестная команда: {command}")


if __name__ == "__main__":
    asyncio.run(main())