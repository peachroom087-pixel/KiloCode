"""
Simple import test to find which module causes CancelRegistrationFSM error
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

modules_to_test = [
    "bot.states",
    "bot.bot", 
    "bot.database",
    "bot.routers.main_menu",
    "bot.routers.registration", 
    "bot.routers.events",
    "bot.routers.confirmation",
    "bot.routers.organizer",
    "bot.routers.cancellation",
    "bot.routers.error_handler"
]

print("Testing module imports...")
print("=" * 40)

for module_name in modules_to_test:
    try:
        print(f"Importing {module_name}...", end=" ")
        __import__(module_name)
        print("[OK]")
    except Exception as e:
        print(f"[ERROR] {e}")

print("\nDone!")