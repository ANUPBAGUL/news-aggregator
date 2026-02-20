@echo off
REM News Aggregator System - Windows Startup Script
REM This script starts all services with one click

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo News Aggregator System - Startup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ and add it to PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found
    echo Please run: python -m venv venv
    echo Then run: venv\Scripts\activate
    echo Then run: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found
    echo Please copy .env.example to .env and configure it
    pause
    exit /b 1
)

REM Run initialization if needed
echo Checking system...
python init_system.py
if errorlevel 1 (
    echo ERROR: System initialization failed
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Starting News Aggregator System
echo ============================================================
echo.

REM Start the system
python start_system.py

pause
