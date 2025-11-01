@echo off
REM Grape Analyzer GUI Startup Script for Windows

echo 🍇 Starting Grape Analyzer GUI...
echo ================================
echo.

echo 📦 Checking dependencies...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed!
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo ✓ Python found
echo.

echo 🚀 Launching Grape Analyzer GUI...
echo ================================
echo.
echo The app will open at: http://localhost:7860
echo.
echo Press Ctrl+C to stop the server
echo.

REM Launch the application
python app.py
