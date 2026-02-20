@echo off
REM Start Redis server
echo Starting Redis server...
cd /d "E:\Redis-x64-3.0.504"
redis-server.exe --port 6379
pause
