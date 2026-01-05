@echo off
echo ===================================================
echo Setting up Intelligent Book Summarization Platform
echo ===================================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python.
    pause
    exit /b
)

REM Create Virtual Environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists.
)

REM Activate Virtual Environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Install Dependencies
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ===================================================
echo Setup Complete!
echo Starting application...
echo ===================================================
echo.

streamlit run app.py
pause
