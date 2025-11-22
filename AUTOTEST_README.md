# Pyrogram Autotests for Telegram Bot

This directory contains automated tests for the Telegram bot using **Pyrogram** library to simulate user interactions and verify bot functionality.

## 🎯 Problem Fixed

The original `/start` command wasn't working because **routers weren't registered** in the dispatcher. This has been fixed in `main.py`.

## 🛠️ Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Make sure you have the new Pyrogram dependencies:
- `pyrogram==2.0.106`
- `tgcrypto==1.2.5`

### 2. Configure Environment

Copy `.env.example` to `.env` and configure:

```bash
# Required: Your bot token from @BotFather
BOT_TOKEN=your_bot_token_here

# Required: Your Telegram User ID (get from @userinfobot)
TEST_USER_ID=your_user_id_here

# Optional: Admin IDs for organizer features
ADMIN_IDS=your_user_id_here,other_admin_id
```

### 3. Bot Must Be Running

The tests require the bot to be running. Start it with:

```bash
python main.py
```

## 🧪 Test Types

### 1. Basic Autotest (`test_pyrogram_start.py`)

Simple Python script that:
- Connects to Telegram via Pyrogram
- Sends `/start` command to bot
- Captures and analyzes responses
- Reports success/failure

**Run:**
```bash
python tests/test_pyrogram_start.py
```

### 2. Pytest Integration (`test_pyrogram_pytest.py`)

Pytest-compatible tests with fixtures:
- Test bot availability
- Test command sending
- Test response verification

**Run:**
```bash
pytest tests/test_pyrogram_pytest.py -v
# or
pytest tests/test_pyrogram_pytest.py::TestPyrogramStartCommand::test_bot_availability -v
```

### 3. Test Runner Script (`run_pyrogram_test.py`)

Advanced runner with multiple options:

```bash
# Run all tests
python run_pyrogram_test.py

# Quick connectivity test only
python run_pyrogram_test.py --type quick

# Detailed tests
python run_pyrogram_test.py --type detailed

# Check environment only
python run_pyrogram_test.py --check-env

# Verbose logging
python run_pyrogram_test.py --verbose
```

## 📋 Test Coverage

### ✅ What's Tested

1. **Bot Availability**: Can we connect to the bot?
2. **Command Sending**: Can we send `/start` command?
3. **Response Content**: Does bot respond with expected text?
4. **Error Handling**: How does the bot handle issues?

### 🔍 Expected Responses

The `/start` command should respond with text containing:
- "Добро пожаловать" (Welcome)
- "бот для управления ивентами" (Event management bot)
- "главное меню" (Main menu)
- Menu buttons

## 🚀 Quick Start

1. **Fix the /start issue** (already done):
   ```python
   # Added to main.py
   from bot.bot import register_routers
   register_routers(dp)
   ```

2. **Install Pyrogram**:
   ```bash
   pip install pyrogram==2.0.106 tgcrypto==1.2.5
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your values
   ```

4. **Start bot**:
   ```bash
   python main.py
   ```

5. **Run test**:
   ```bash
   python run_pyrogram_test.py --type quick
   ```

## 🐛 Troubleshooting

### Common Issues

**❌ "Bot is not available"**
- Check if bot is running (`python main.py`)
- Verify bot token in `.env`
- Check internet connection

**❌ "No responses received"**
- Bot might not be responding fast enough
- Check if `/start` handler is working manually
- Increase timeout in test configuration

**❌ "Invalid token"**
- Bot token might be incorrect
- Bot might be banned or deleted
- Check token format (should be `123456789:token`)

**❌ "Module not found"**
- Install dependencies: `pip install -r requirements.txt`
- Check Python path

### Debug Mode

Run with verbose logging:
```bash
python run_pyrogram_test.py --verbose
```

## 📁 File Structure

```
tests/
├── test_pyrogram_start.py       # Basic Pyrogram test
├── test_pyrogram_pytest.py      # Pytest integration
├── conftest.py                  # Pytest fixtures
└── test_scenario_1_registration.py # Existing tests

run_pyrogram_test.py             # Test runner script
```

## 🔧 Advanced Usage

### Custom Test User

If you want to test with a specific user:
```bash
TEST_USER_ID=your_user_id python run_pyrogram_test.py
```

### Custom Timeout

Modify timeout in test files:
```python
timeout = 30  # seconds instead of 15
```

### Additional Test Cases

Add new test methods to `TestPyrogramStartCommand` class:

```python
async def test_menu_buttons(self, pyrogram_client, test_config):
    """Test menu buttons functionality"""
    # Test menu button interactions
    pass
```

## 📊 Test Results

The tests will output:
- ✅ **Green**: Test passed
- ❌ **Red**: Test failed  
- ⚠️ **Yellow**: Warning
- 🔵 **Blue**: Info

Example output:
```
🤖 Starting Pyrogram Autotest for /start Command
==================================================

1️⃣ Testing bot availability...
✅ Bot is accessible and responding

2️⃣ Testing /start command...
✅ /start command responded correctly!
✅ Test passed! Bot responded with 1 expected messages.

🎉 SUCCESS: /start command is working correctly!
```

## 🎯 What Was Fixed

1. **Missing Router Registration**: Added `register_routers(dp)` to `main.py`
2. **No Testing Framework**: Created Pyrogram-based autotests
3. **No Test Automation**: Built automated test runner

The bot should now properly respond to `/start` commands, and you can verify this with the autotests!