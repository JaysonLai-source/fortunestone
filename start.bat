@echo off
chcp 65001 >nul
title Fortune Stone - Management Server
cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════╗
echo ║   Fortune Stone - Local Management Server   ║
echo ╚══════════════════════════════════════════════╝
echo.
echo   Website:  http://localhost:8765
echo   Admin:    http://localhost:8765/admin.html
echo.
echo   Starting server...
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please install Python 3 first.
    echo          Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Auto-open browser after a short delay
start "" "http://localhost:8765"
start "" "http://localhost:8765/admin.html"

echo   Press Ctrl+C to stop the server.
echo   Closing this window will also stop the server.
echo.

python server.py

echo.
echo Server stopped.
pause
