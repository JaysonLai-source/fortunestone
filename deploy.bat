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

echo [1/9] Regenerating product pages...
py generate_products.py
if %errorlevel% neq 0 (
    echo [ERROR] Product page generation failed. Check that Python is installed.
    pause
    exit /b 1
)

echo [2/9] Regenerating news pages...
py generate_news.py
if %errorlevel% neq 0 (
    echo [ERROR] News page generation failed.
    pause
    exit /b 1
)

echo [3/9] Generating video sitemap...
py generate_video_sitemap.py
if %errorlevel% neq 0 (
    echo [ERROR] Video sitemap generation failed.
    pause
    exit /b 1
)

echo [4/9] Generating language llms.txt...
py generate_llms.py
if %errorlevel% neq 0 (
    echo [ERROR] llms.txt generation failed.
    pause
    exit /b 1
)

echo [5/9] Normalizing URLs to extensionless form...
py normalize_urls.py

echo.
echo [6/9] Checking git status...
git status --short

echo.
echo [7/9] Committing changes...
set /p MSG="Enter commit message (or press Enter for default): "
if "%MSG%"=="" set MSG=Update content
git add -A
git commit -m "%MSG%"

echo.
echo [8/9] Deploying to Cloudflare Pages...
call "G:\nodejs\node.exe" "C:\Users\JAYSON\AppData\Roaming\npm\node_modules\wrangler\bin\wrangler.js" pages deploy --project-name dulizhan
if %errorlevel% neq 0 (
    echo [ERROR] Cloudflare Pages deploy failed.
    pause
    exit /b 1
)

echo [9/9] Notifying Bing / Yandex via IndexNow...
py indexnow_ping.py

echo.
echo Deploy complete!
echo Website: https://www.fortuneflexiblestone.com
echo.
echo Done. Window will stay open - close it with the X button when finished.
:keepalive
ping 127.0.0.1 -n 60 >nul
goto keepalive
