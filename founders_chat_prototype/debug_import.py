import sys
import os

print("Python Executable:", sys.executable)
print("Sys Path:")
for p in sys.path:
    print(p)

try:
    import fastapi
    print("FastAPI imported successfully:", fastapi.__file__)
except ImportError as e:
    print("FastAPI import failed:", e)

try:
    import uvicorn
    print("Uvicorn imported successfully:", uvicorn.__file__)
except ImportError as e:
    print("Uvicorn import failed:", e)
