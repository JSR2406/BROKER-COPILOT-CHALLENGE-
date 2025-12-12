@echo off
REM Broker Copilot - Complete Test and Run Script

echo ============================================================
echo BROKER COPILOT - COMPLETE TESTING AND EXECUTION
echo ============================================================
echo.

REM Step 1: Check Python
echo [1/7] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)
echo ✓ Python found
echo.

REM Step 2: Install/Update Dependencies
echo [2/7] Installing/Updating dependencies...
cd backend
pip install --upgrade -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

REM Step 3: Check Environment
echo [3/7] Checking environment configuration...
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit backend\.env and add your GOOGLE_API_KEY
    echo Press any key after you've added your API key...
    pause
)
echo ✓ Environment configured
echo.

REM Step 4: Test Imports
echo [4/7] Testing Python imports...
python -c "import fastapi; import pandas; print('✓ Core imports successful')"
if %errorlevel% neq 0 (
    echo ERROR: Import test failed!
    pause
    exit /b 1
)
echo.

REM Step 5: Check Data Files
echo [5/7] Checking data files...
if not exist "data\policies.csv" (
    echo ERROR: data\policies.csv not found!
    pause
    exit /b 1
)
echo ✓ Data files found
echo.

REM Step 6: Test Database Connection (Optional)
echo [6/7] Testing database connection (optional)...
python -c "from app.database import DatabaseConnector; print('PostgreSQL:', 'Enabled' if DatabaseConnector.is_postgres_enabled() else 'Disabled (using CSV)')"
echo.

REM Step 7: Start Server
echo [7/7] Starting Broker Copilot API Server...
echo.
echo ============================================================
echo SERVER STARTING ON http://localhost:8000
echo ============================================================
echo.
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
echo Press CTRL+C to stop the server
echo ============================================================
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
