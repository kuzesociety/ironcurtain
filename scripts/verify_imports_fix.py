import sys
import os

# Ensure we are running from project root
current_dir = os.getcwd()
print(f"Current Directory: {current_dir}")

# Simulate PYTHONPATH set to current dir (iron_curtain root)
if current_dir not in sys.path:
    sys.path.append(current_dir)

print("\n--- Verifying Imports ---")

try:
    print("Importing src.api.main...")
    from src.api.main import app
    print("SUCCESS: src.api.main imported.")
except ImportError as e:
    print(f"FAILURE: src.api.main failed to import. Error: {e}")
    sys.exit(1)

try:
    print("Importing src.core.analyzer...")
    from src.core.analyzer import GameAnalyzer
    print("SUCCESS: src.core.analyzer imported.")
except ImportError as e:
    print(f"FAILURE: src.core.analyzer failed to import. Error: {e}")
    sys.exit(1)

try:
    print("Importing src.data.live...")
    from src.data.live import LiveDataManager
    print("SUCCESS: src.data.live imported.")
except ImportError as e:
    print(f"FAILURE: src.data.live failed to import. Error: {e}")
    sys.exit(1)

print("\nAll critical imports verified successfully.")
