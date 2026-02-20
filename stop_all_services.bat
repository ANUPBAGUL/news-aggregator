@echo off
REM Stop all News Aggregator services

echo.
echo ============================================================
echo  STOPPING NEWS AGGREGATOR SERVICES
echo ============================================================
echo.

REM Kill Redis
echo [1/4] Stopping Redis...
taskkill /IM redis-server.exe /F >nul 2>&1
if errorlevel 1 (
    echo  (not running)
) else (
    echo  [OK] Redis stopped
)

REM Kill Python processes (API, Celery Worker, Celery Beat)
echo [2/4] Stopping API Server...
taskkill /FI "WINDOWTITLE eq API Server" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Celery Worker" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Celery Beat" /F >nul 2>&1

REM Kill by port
echo [3/4] Killing process on port 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /PID %%a /F >nul 2>&1
)

echo [4/4] Killing Celery processes...
taskkill /IM python.exe /F >nul 2>&1

echo.
echo ============================================================
echo  ALL SERVICES STOPPED
echo ============================================================
echo.
pause
