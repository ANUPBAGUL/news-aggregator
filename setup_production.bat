@echo off
REM Production Setup Script for News Aggregator
REM Automates PostgreSQL database creation and system initialization

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo NEWS AGGREGATOR - PRODUCTION SETUP
echo ============================================================
echo.

REM Find PostgreSQL installation
set POSTGRES_PATH=
for /d %%D in (C:\Program Files\PostgreSQL\* E:\postgres\* D:\postgres\*) do (
    if exist "%%D\bin\psql.exe" (
        set POSTGRES_PATH=%%D
        goto found_postgres
    )
)

:found_postgres
if "!POSTGRES_PATH!"=="" (
    echo [ERROR] PostgreSQL not found. Please install PostgreSQL first.
    echo Download from: https://www.postgresql.org/download/windows/
    pause
    exit /b 1
)

echo [OK] Found PostgreSQL at: !POSTGRES_PATH!
echo.

REM Check PostgreSQL is running
echo === Checking PostgreSQL ===
"!POSTGRES_PATH!\bin\psql.exe" -U postgres -c "SELECT 1" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] PostgreSQL is not running
    echo Please start PostgreSQL service and try again
    pause
    exit /b 1
)
echo [OK] PostgreSQL is running
echo.

REM Check Redis is running
echo === Checking Redis ===
redis-cli ping >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Redis is not running
    echo Please start Redis service and try again
    pause
    exit /b 1
)
echo [OK] Redis is running
echo.

REM Create database user
echo === Creating Database User ===
"!POSTGRES_PATH!\bin\psql.exe" -U postgres -c "CREATE USER news_user WITH PASSWORD 'news_password';" >nul 2>&1
if errorlevel 1 (
    echo [WARN] User may already exist
) else (
    echo [OK] User 'news_user' created
)
echo.

REM Create database
echo === Creating Database ===
"!POSTGRES_PATH!\bin\psql.exe" -U postgres -c "CREATE DATABASE news_aggregator OWNER news_user;" >nul 2>&1
if errorlevel 1 (
    echo [WARN] Database may already exist
) else (
    echo [OK] Database 'news_aggregator' created
)
echo.

REM Grant privileges
echo === Granting Privileges ===
"!POSTGRES_PATH!\bin\psql.exe" -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;" >nul 2>&1
echo [OK] Privileges granted
echo.

REM Verify database connection
echo === Verifying Database Connection ===
"!POSTGRES_PATH!\bin\psql.exe" -U news_user -d news_aggregator -c "SELECT 1" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Database connection failed
    pause
    exit /b 1
)
echo [OK] Database connection verified
echo.

REM Install dependencies
echo === Installing Python Dependencies ===
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed
echo.

REM Download spaCy model
echo === Downloading spaCy Model ===
python -m spacy download en_core_web_sm
echo [OK] spaCy model downloaded
echo.

REM Initialize database
echo === Initializing Database Schema ===
python startup.py
if errorlevel 1 (
    echo [ERROR] Failed to initialize database
    pause
    exit /b 1
)
echo [OK] Database initialized
echo.

REM Success
echo ============================================================
echo [SUCCESS] SETUP COMPLETE!
echo ============================================================
echo.
echo Next steps:
echo.
echo 1. Open Terminal 1:
echo    python main.py
echo.
echo 2. Open Terminal 2:
echo    celery -A tasks worker --loglevel=info
echo.
echo 3. Open Terminal 3:
echo    celery -A tasks beat --loglevel=info
echo.
echo Test the system:
echo   curl http://localhost:8000/health
echo   curl http://localhost:8000/sources
echo.
echo API Documentation:
echo   http://localhost:8000/docs
echo.
echo ============================================================
echo.
pause
