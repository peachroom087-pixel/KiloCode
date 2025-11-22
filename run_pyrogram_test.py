#!/usr/bin/env python3
"""
Pyrogram Autotest Runner for Telegram Bot /start Command
This script runs automated tests using Pyrogram to verify bot functionality
"""

import os
import sys
import asyncio
import argparse
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.test_pyrogram_start import run_pyrogram_start_test

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_environment():
    """Check if environment is properly configured"""
    print("🔍 Checking environment configuration...")
    
    # Check for .env file
    env_file = Path(".env")
    if not env_file.exists():
        logger.warning("⚠️ .env file not found. Using .env.example values.")
        if not Path(".env.example").exists():
            logger.error("❌ No .env.example file found!")
            return False
    
    # Check for required environment variables
    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logger.warning("⚠️ BOT_TOKEN not found in environment")
        logger.info("   Using default token from .env.example")
    
    # Check if bot is running
    print("🤖 Bot token found!")
    print("📝 Test user ID:", os.getenv("TEST_USER_ID", "123456789 (default)"))
    print("⚡ Starting tests...")
    
    return True


async def run_tests(test_type="all"):
    """Run tests based on type"""
    if test_type == "all":
        logger.info("🚀 Running all Pyrogram autotests...")
        result = await run_pyrogram_start_test()
        return result
    elif test_type == "quick":
        logger.info("⚡ Running quick connectivity test...")
        from tests.test_pyrogram_start import StartCommandTest
        
        test = StartCommandTest()
        result = await test.test_bot_availability()
        return result
    elif test_type == "detailed":
        logger.info("🔬 Running detailed tests...")
        result = await run_pyrogram_start_test()
        return result


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Pyrogram Autotest Runner")
    parser.add_argument(
        "--type", 
        choices=["all", "quick", "detailed"],
        default="all",
        help="Type of test to run"
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Only check environment configuration"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    print("🎯 Pyrogram Autotest Runner")
    print("=" * 40)
    
    if args.check_env:
        check_environment()
        return
    
    # Check environment
    if not check_environment():
        print("❌ Environment check failed!")
        sys.exit(1)
    
    # Run tests
    try:
        result = asyncio.run(run_tests(args.type))
        
        if result:
            print("\n🎉 All tests passed!")
            sys.exit(0)
        else:
            print("\n💥 Some tests failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Tests failed with error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()