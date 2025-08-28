@echo off
echo ========================================
echo    ChatRoomAI - Complete Setup Script
echo ========================================
echo.

echo Checking prerequisites...
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from https://nodejs.org
    pause
    exit /b 1
)

echo ✓ Python found
echo ✓ Node.js found
echo.

echo ========================================
echo Setting up Backend...
echo ========================================
echo.

cd backend

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Setting up environment...
python setup_env.py

echo.
echo Testing imports...
python test_imports.py

echo.
echo ========================================
echo Setting up Frontend...
echo ========================================
echo.

cd ..\frontend

echo Installing Node.js dependencies...
npm install

echo.
echo ========================================
echo Environment Setup Complete!
echo ========================================
echo.

echo NEXT STEPS:
echo 1. Get your Groq API key from: https://console.groq.com/
echo 2. Copy env_example.txt to .env in the backend folder
echo 3. Add your GROQ_API_KEY to the .env file
echo 4. Place a default PDF document at: backend/default_document.pdf
echo.
echo STARTING THE APPLICATION:
echo - Backend: Run start_backend.bat
echo - Frontend: Run start_frontend.bat
echo.
echo The application will be available at:
echo - Backend: http://localhost:8000
echo - Frontend: http://localhost:3000
echo.

pause
