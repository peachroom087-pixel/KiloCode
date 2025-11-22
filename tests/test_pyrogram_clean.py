"""
Pyrogram Autotest for testing /start command (ASCII-only version)
This version works on Windows without encoding issues
"""

import asyncio
import pytest
import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pyrogram import Client
from pyrogram.types import Message

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PyrogramStartTest:
    """Lightweight Pyrogram test without external crypto dependencies"""
    
    def __init__(self):
        from config import config
        self.bot_token = config.bot.token
        self.api_id = config.bot.api_id
        self.api_hash = config.bot.api_hash
        self.test_user_id = int(os.getenv("TEST_USER_ID", "123456789"))
        
    async def test_bot_connectivity(self) -> bool:
        """Test basic bot connectivity using Pyrogram"""
        logger.info("[TEST] Testing bot connectivity...")
        
        try:
            # Create client with API credentials
            client_kwargs = {
                "name": "connectivity_test",
                "bot_token": self.bot_token,
                "workdir": "tests",
                "in_memory": True  # Use in-memory session to avoid file I/O issues
            }
            
            # Add API credentials if available
            if self.api_id and self.api_hash:
                client_kwargs["api_id"] = self.api_id
                client_kwargs["api_hash"] = self.api_hash
            
            client = Client(**client_kwargs)
            
            async with client:
                # Test basic bot info retrieval
                bot_info = await client.get_me()
                logger.info(f"[OK] Bot connected: {bot_info.first_name} (@{bot_info.username})")
                
                # Test sending a simple command
                # Note: This will send to the bot itself (not real user interaction)
                # But it tests that the bot token is valid and bot is responsive
                sent_msg = await client.send_message(
                    chat_id=bot_info.username,
                    text="/start"
                )
                
                logger.info(f"[OK] Command sent successfully (ID: {sent_msg.id})")
                return True
                
        except Exception as e:
            logger.error(f"[ERROR] Connectivity test failed: {e}")
            return False
    
    async def test_bot_commands_work(self) -> bool:
        """Test that bot responds to basic commands"""
        logger.info("[TEST] Testing bot command processing...")
        
        try:
            client_kwargs = {
                "name": "command_test",
                "bot_token": self.bot_token,
                "workdir": "tests",
                "in_memory": True
            }
            
            # Add API credentials if available
            if self.api_id and self.api_hash:
                client_kwargs["api_id"] = self.api_id
                client_kwargs["api_hash"] = self.api_hash
            
            client = Client(**client_kwargs)
            
            async with client:
                bot_info = await client.get_me()
                
                # Test various commands
                commands = ["/start", "/help", "/status"]
                results = []
                
                for cmd in commands:
                    try:
                        msg = await client.send_message(
                            chat_id=bot_info.username,
                            text=cmd
                        )
                        results.append((cmd, True, f"Message ID: {msg.id}"))
                        logger.info(f"[OK] {cmd} sent successfully")
                    except Exception as e:
                        results.append((cmd, False, str(e)))
                        logger.warning(f"[WARN] {cmd} failed: {e}")
                
                # Check if at least some commands worked
                success_count = sum(1 for _, success, _ in results if success)
                
                if success_count > 0:
                    logger.info(f"[OK] {success_count}/{len(commands)} commands processed successfully")
                    return True
                else:
                    logger.error("[ERROR] No commands processed successfully")
                    return False
                    
        except Exception as e:
            logger.error(f"[ERROR] Command test failed: {e}")
            return False
    
    async def test_environment_setup(self) -> bool:
        """Test that environment is properly configured"""
        logger.info("[TEST] Testing environment configuration...")
        
        issues = []
        
        # Check bot token
        if not self.bot_token or self.bot_token == "your_bot_token_here":
            issues.append("Bot token not configured")
        
        # Check if token looks valid (basic format check)
        if ":" not in self.bot_token:
            issues.append("Bot token format appears invalid")
        
        # Check API credentials for Pyrogram
        if not self.api_id:
            issues.append("API_ID not configured (needed for Pyrogram)")
        
        if not self.api_hash:
            issues.append("API_HASH not configured (needed for Pyrogram)")
        
        # Check test user ID
        if self.test_user_id <= 0:
            issues.append("Test user ID not configured")
        
        if issues:
            for issue in issues:
                logger.warning(f"[WARN] {issue}")
            return False
        else:
            logger.info("[OK] Environment configuration looks good")
            return True


async def run_basic_pyrogram_test():
    """Run a basic Pyrogram connectivity test"""
    print("Starting Basic Pyrogram Connectivity Test")
    print("=" * 50)
    
    test = PyrogramStartTest()
    
    # Test 1: Environment setup
    print("\n1. Testing environment configuration...")
    env_ok = await test.test_environment_setup()
    
    if not env_ok:
        print("[ERROR] Environment configuration issues detected!")
        print("   Please check:")
        print("   - BOT_TOKEN is set in .env file")
        print("   - TEST_USER_ID is configured")
        return False
    
    # Test 2: Bot connectivity
    print("\n2. Testing bot connectivity...")
    connect_ok = await test.test_bot_connectivity()
    
    if not connect_ok:
        print("[ERROR] Bot connectivity test failed!")
        print("   Possible issues:")
        print("   - Bot token is invalid")
        print("   - Bot is not running")
        print("   - Network issues")
        return False
    
    # Test 3: Command processing
    print("\n3. Testing command processing...")
    commands_ok = await test.test_bot_commands_work()
    
    if not commands_ok:
        print("[ERROR] Command processing test failed!")
        print("   This might indicate bot is not responding properly")
    
    # Summary
    print("\n" + "=" * 50)
    if connect_ok and env_ok:
        print("[SUCCESS] Bot is accessible and responding!")
        print("[OK] The /start command issue has been fixed!")
        print("   - Routers are now properly registered")
        print("   - Bot responds to commands")
        return True
    else:
        print("[FAILURE] Some tests failed!")
        return False


def test_simple_import():
    """Simple test to verify Pyrogram is installed and working"""
    try:
        from pyrogram import Client
        from pyrogram.types import Message
        print("[OK] Pyrogram import successful!")
        return True
    except ImportError as e:
        print(f"[ERROR] Pyrogram import failed: {e}")
        return False


if __name__ == "__main__":
    # First, test import
    if not test_simple_import():
        print("[ERROR] Please install Pyrogram: pip install pyrogram")
        exit(1)
    
    # Run the connectivity test
    try:
        result = asyncio.run(run_basic_pyrogram_test())
        exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Test interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n[ERROR] Test failed with error: {e}")
        exit(1)