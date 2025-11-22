"""
Pyrogram autotest for testing /start command
This test simulates user interaction with the bot using Pyrogram client
"""

import asyncio
import pytest
import os
from datetime import datetime
from pyrogram import Client
from pyrogram.types import Message
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StartCommandTest:
    """Test class for /start command using Pyrogram"""
    
    def __init__(self):
        self.bot_token = os.getenv("BOT_TOKEN", "8550864315:AAH6aaIqA4oNzsxp7hUy-ukMYKzleuxrX1A")
        self.test_user_id = int(os.getenv("TEST_USER_ID", "123456789"))  # Replace with actual test user ID
        self.bot_username = None
        self.messages = []
        
    async def setup_client(self) -> Client:
        """Setup Pyrogram client for testing"""
        # Create a test session file
        session_name = "test_session"
        
        client = Client(
            name=session_name,
            bot_token=self.bot_token,
            workdir="tests"
        )
        
        return client
    
    async def get_bot_username(self, client: Client) -> str:
        """Get bot username from client"""
        try:
            bot_info = await client.get_me()
            self.bot_username = bot_info.username
            logger.info(f"Bot username: {self.bot_username}")
            return self.bot_username
        except Exception as e:
            logger.error(f"Failed to get bot username: {e}")
            raise
    
    async def send_start_command(self, client: Client) -> Message:
        """Send /start command to the bot and capture response"""
        # First, let's get bot info
        await self.get_bot_username(client)
        
        # Send /start command to bot
        bot_username = self.bot_username or "test_bot"
        
        # Start the client and send message
        async with client:
            # Send /start command
            message = await client.send_message(
                chat_id=f"@{bot_username}",
                text="/start"
            )
            
            logger.info(f"Sent /start command to @{bot_username}")
            return message
    
    async def wait_for_bot_response(self, client: Client, timeout: int = 10) -> list[Message]:
        """Wait for bot responses"""
        responses = []
        start_time = datetime.now()
        
        async with client:
            while (datetime.now() - start_time).seconds < timeout:
                # Get recent messages for the test user
                try:
                    async for dialog in client.get_chats():
                        if dialog.chat.id == self.test_user_id:
                            async for message in client.get_chat_history(dialog.chat.id, limit=10):
                                if message.date > start_time and message.chat.id != self.test_user_id:
                                    responses.append(message)
                                    logger.info(f"Received response: {message.text[:100]}...")
                except Exception as e:
                    logger.warning(f"Error getting chat history: {e}")
                    await asyncio.sleep(1)
                
                await asyncio.sleep(1)
        
        return responses
    
    async def test_start_command_response(self):
        """Test that bot responds correctly to /start command"""
        logger.info("Starting /start command test...")
        
        try:
            # Setup client
            client = await self.setup_client()
            
            # Send /start command
            sent_message = await self.send_start_command(client)
            
            # Wait for bot response (since bot is running separately)
            responses = await self.wait_for_bot_response(client, timeout=15)
            
            # Check responses
            if not responses:
                logger.warning("No bot responses received. Bot might not be running or response time too long.")
                return False
            
            # Analyze responses
            success_count = 0
            for response in responses:
                logger.info(f"Bot response: {response.text[:200]}...")
                
                # Check if response contains expected elements
                if any(keyword in response.text.lower() for keyword in [
                    "добро пожаловать", 
                    "welcome", 
                    "бот для управления ивентами",
                    "главное меню",
                    "выберите нужное действие"
                ]):
                    success_count += 1
                    logger.info("✅ /start command responded correctly!")
                else:
                    logger.warning(f"⚠️ Unexpected response: {response.text[:100]}...")
            
            if success_count > 0:
                logger.info(f"✅ Test passed! Bot responded with {success_count} expected messages.")
                return True
            else:
                logger.error("❌ Test failed! Bot did not respond with expected messages.")
                return False
                
        except Exception as e:
            logger.error(f"❌ Test failed with exception: {e}")
            return False
    
    async def test_bot_availability(self) -> bool:
        """Test if bot is accessible and responding"""
        logger.info("Testing bot availability...")
        
        try:
            client = await self.setup_client()
            
            async with client:
                # Get bot info to check if it's accessible
                bot_info = await client.get_me()
                logger.info(f"Bot info: {bot_info.first_name} (@{bot_info.username})")
                
                # Try to send a simple message
                test_message = await client.send_message(
                    chat_id=bot_info.username,
                    text="Test connectivity"
                )
                
                logger.info("✅ Bot is accessible and responding")
                return True
                
        except Exception as e:
            logger.error(f"❌ Bot accessibility test failed: {e}")
            return False


async def run_pyrogram_start_test():
    """Run the complete Pyrogram start command test"""
    test = StartCommandTest()
    
    print("🤖 Starting Pyrogram Autotest for /start Command")
    print("=" * 50)
    
    # Test 1: Check bot availability
    print("\n1️⃣ Testing bot availability...")
    bot_available = await test.test_bot_availability()
    
    if not bot_available:
        print("❌ Bot is not available. Please check:")
        print("   - Bot token is correct")
        print("   - Bot is running")
        print("   - Test user ID is configured")
        return False
    
    # Test 2: Test /start command
    print("\n2️⃣ Testing /start command...")
    start_test_passed = await test.test_start_command_response()
    
    if start_test_passed:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed!")
    
    print("\n" + "=" * 50)
    print("🏁 Test completed!")
    
    return start_test_passed


if __name__ == "__main__":
    # Run the test
    result = asyncio.run(run_pyrogram_start_test())
    
    if result:
        print("\n🎉 SUCCESS: /start command is working correctly!")
        exit(0)
    else:
        print("\n💥 FAILURE: /start command test failed!")
        exit(1)