import sys
import os

# Add parent directory
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)

print(f"Added to path: {parent_dir}")
print("Current sys.path:")
for p in sys.path:
    print(p)

try:
    import utils
    print(f"Imported utils: {utils}")
    from utils.config import get_config
    print(f"Imported get_config: {get_config}")
except ImportError as e:
    print(f"Import failed: {e}")
