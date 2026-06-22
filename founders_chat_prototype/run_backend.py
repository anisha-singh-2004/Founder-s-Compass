import os
import sys
import uvicorn

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # Run the app
    # We import here to ensure sys.path is set
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
