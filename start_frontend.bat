@echo off
echo ========================================
echo  FINSE AI - Frontend
echo ========================================

cd /d "%~dp0frontend"

REM Install deps if node_modules missing
if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

echo.
echo Starting Vite dev server on http://localhost:5173 ...
echo.
npm run dev
