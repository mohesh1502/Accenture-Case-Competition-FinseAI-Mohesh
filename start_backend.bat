@echo off
echo ========================================
echo  FINSE AI - Backend
echo ========================================

cd /d "%~dp0backend"

REM Check for .env
if not exist "..\\.env" (
    echo [WARN] .env file not found. Copy .env.example to .env and fill in your values.
    echo        cp .env.example .env
    pause
    exit /b 1
)

REM Activate venv if it exists
if exist "venv\\Scripts\\activate.bat" (
    call venv\\Scripts\\activate.bat
)

echo.
echo Starting FastAPI backend on http://localhost:8000 ...
echo.
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
