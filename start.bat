@echo off
title Fortune Stone - Server
echo Starting Fortune Stone server...
echo.
echo   Website:  http://localhost:8765
echo   Admin:    http://localhost:8765/admin.html
echo.
echo Press Ctrl+C to stop.
echo.
cd /d "%~dp0"
python server.py
pause
