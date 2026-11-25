@echo off
chcp 65001 >nul
title Fortune Stone - Deploy to Cloudflare
cd /d "%~dp0"
set PATH=G:\nodejs;%PATH%
set WRANGLER=C:\Users\JAYSON\AppData\Roaming\npm\node_modules\wrangler\bin\wrangler.js

echo.
echo ╔══════════════════════════════════════════════╗
echo ║   Fortune Stone - Deploy to Cloudflare       ║
echo ╚══════════════════════════════════════════════╝
echo.

echo [1/12] Generating fr/es/ar static pages...
py generate_static_pages.py
if %errorlevel% neq 0 (
    echo [ERROR] Static page generation failed.
    pause
    exit /b 1
)

echo [2/12] Regenerating product pages...
py generate_products.py
if %errorlevel% neq 0 (
    echo [ERROR] Product page generation failed. Check that Python is installed.
    pause
    exit /b 1
)

echo [3/12] Regenerating news pages...
py generate_news.py
if %errorlevel% neq 0 (
    echo [ERROR] News page generation failed.
    pause
    exit /b 1
)

echo [3.5/12] Generating resources (知库) pages...
py generate_resources.py
if %errorlevel% neq 0 (
    echo [ERROR] Resources page generation failed.
    pause
    exit /b 1
)

echo [4/12] Regenerating certificates / about / privacy / faq pages...
py generate_pages.py
if %errorlevel% neq 0 (
    echo [ERROR] Static page generation failed.
    pause
    exit /b 1
)
py generate_faq.py
if %errorlevel% neq 0 (
    echo [ERROR] FAQ page generation failed.
    pause
    exit /b 1
)

echo [5/12] Generating video sitemap...
py generate_video_sitemap.py
if %errorlevel% neq 0 (
    echo [ERROR] Video sitemap generation failed.
    pause
    exit /b 1
)

echo [6/12] Generating language llms.txt...
py generate_llms.py
if %errorlevel% neq 0 (
    echo [ERROR] llms.txt generation failed.
    pause
    exit /b 1
)

echo [7/12] Generating llms-full.txt catalog...
py generate_llms_full.py
py generate_llms_full_langs.py

echo [8/12] Adding About / Privacy footer links...
py inject_footer_links.py

echo [9/12] Normalizing URLs to extensionless form...
py normalize_urls.py

echo [9.5/12] Adding image width/height (CLS)...
py add_img_dims.py

echo.
echo [10/12] Checking git status...
git status --short

echo.
echo [11/12] Building clean publish folder + deploying to Cloudflare Pages...
if exist "_deploy" rmdir /s /q "_deploy"
mkdir "_deploy"
robocopy . "_deploy" /E /NFL /NDL /NJH /NJS /NP ^
  /XD .git .claude __pycache__ "_deploy" ".agents" "news\docx" ^
  /XF admin.html *.py *.bat *.jsonc .gitignore *.md products.backup-*.json >nul
if %errorlevel% geq 8 (
    echo [ERROR] robocopy failed to build the publish folder.
    pause
    exit /b 1
)
call "G:\nodejs\node.exe" "%WRANGLER%" pages deploy "_deploy" --project-name dulizhan --commit-dirty=true
if %errorlevel% neq 0 (
    echo [ERROR] Cloudflare Pages deploy failed.
    pause
    exit /b 1
)

echo [12/12] Notifying Bing / Yandex via IndexNow...
py indexnow_ping.py

echo.
echo Deploy complete!
echo Website: https://www.fortuneflexiblestone.com
echo.
echo Done. Window will stay open - close it with the X button when finished.
:keepalive
ping 127.0.0.1 -n 60 >nul
goto keepalive
