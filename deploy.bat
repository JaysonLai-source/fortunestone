@echo off
chcp 65001 >nul
title Fortune Stone - Deploy to Cloudflare
cd /d "%~dp0"
set PATH=G:\nodejs;%PATH%

echo.
echo ╔══════════════════════════════════════════════╗
echo ║   Fortune Stone - Deploy to Cloudflare       ║
echo ╚══════════════════════════════════════════════╝
echo.

echo [1/3] Checking git status...
git status --short

echo.
echo [2/3] Committing changes...
set /p MSG="Enter commit message (or press Enter for default): "
if "%MSG%"=="" set MSG=Update content
git add -A
git commit -m "%MSG%"

echo.
echo [3/3] Deploying to Cloudflare Pages...
call "G:\nodejs\node.exe" "C:\Users\JAYSON\AppData\Roaming\npm\node_modules\wrangler\bin\wrangler.js" pages deploy --project-name dulizhan

echo.
echo Deploy complete!
echo Website: https://www.fortuneflexiblestone.com
echo.
echo Done. Window will stay open - close it with the X button when finished.
:keepalive
ping 127.0.0.1 -n 60 >nul
goto keepalive
