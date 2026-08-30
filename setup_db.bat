@echo off
echo ========================================
echo  FINSE AI - Database Setup
echo ========================================

cd /d "%~dp0backend"

if exist "venv\\Scripts\\activate.bat" (
    call venv\\Scripts\\activate.bat
)

echo.
echo [1/3] Running Alembic migrations...
python -m alembic upgrade head

echo.
echo [2/3] Seeding database with Olist data + demo users...
python -c "import asyncio; from sys import path; path.insert(0,'..'); from data.seeds.master_seeder import run_master_seed; asyncio.run(run_master_seed())"

echo.
echo [3/3] Done! Database is ready.
echo.
echo Demo accounts:
echo   ceo@demo.com      (Executive)
echo   analyst@demo.com   (Analyst)
echo   west@demo.com      (West Regional Manager)
echo   east@demo.com      (East Regional Manager)
echo   admin@demo.com     (Admin)
echo   Password: demo123
echo.
pause
