@echo off
echo Starting Founders' Compass...

:: Start Backend
start "Backend" cmd /k "cd backend && python main.py"

:: Start Frontend
start "Frontend" cmd /k "cd frontend && streamlit run app.py"

echo Services started!
