@echo off
REM Start all News Aggregator services in separate terminals

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo  STARTING NEWS AGGREGATOR SERVICES
echo ============================================================
echo.

cd /d "d:\Projects\News agreegator"

REM Terminal 1: Redis
echo [1/4] Starting Redis...
start "Redis" "E:\Redis-x64-3.0.504\redis-server.exe" --port 6379
timeout /t 3 /nobreak

REM Terminal 2: API Server
echo [2/4] Starting API Server...
start "API Server" cmd /k "cd /d d:\Projects\News agreegator && python main.py"
timeout /t 2 /nobreak

REM Terminal 3: Celery Worker
echo [3/4] Starting Celery Worker...
start "Celery Worker" cmd /k "cd /d d:\Projects\News agreegator && python -m celery -A tasks worker --loglevel=info"
timeout /t 2 /nobreak

REM Terminal 4: Celery Beat
echo [4/4] Starting Celery Beat...
start "Celery Beat" cmd /k "cd /d d:\Projects\News agreegator && python -m celery -A tasks beat --loglevel=info"
timeout /t 2 /nobreak

echo.
echo ============================================================
echo  ALL SERVICES STARTED
echo ============================================================
echo.
echo Services running:
echo   - Redis: http://localhost:6379
echo   - API: http://localhost:8000
echo   - Docs: http://localhost:8000/docs
echo   - Health: http://localhost:8000/health
echo.
echo Test endpoints:
echo   curl http://localhost:8000/health
echo   curl http://localhost:8000/sources
echo   curl http://localhost:8000/sectors
echo.
echo ============================================================
echo.
pause
