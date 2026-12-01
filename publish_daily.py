# -*- coding: utf-8 -*-
"""Daily publish: regenerate the site, revealing any articles whose date has arrived.

Run by Windows Task Scheduler every day. Idempotent: only reveals articles
whose publish date is today or earlier, then rebuilds and deploys.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(r"F:\desktop\claude\dulizhan")
PY = sys.executable
NODE = r"G:\nodejs\node.exe"
WRANGLER = r"C:\Users\JAYSON\AppData\Roaming\npm\node_modules\wrangler\bin\wrangler.js"

sys.stdout.reconfigure(encoding="utf-8")
today = date.today().isoformat()

data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
live = [a for a in data["articles"] if a.get("date", "9999") <= today]
scheduled = [a for a in data["articles"] if a.get("date", "9999") > today]

print(f"[{today}] live: {len(live)} | scheduled: {len(scheduled)}")
if not scheduled:
    print("nothing left to publish")
else:
    nxt = min(a["date"] for a in scheduled)
    nxt_count = sum(1 for a in scheduled if a["date"] == nxt)
    print(f"next batch: {nxt} ({nxt_count} articles)")

# 1. regenerate
for script in ["generate_resources.py", "generate_pages.py", "generate_products.py",
               "generate_news.py", "generate_static_pages.py", "generate_faq.py"]:
    f = ROOT / script
    if f.exists():
        subprocess.run([PY, script], cwd=str(ROOT), check=False)
subprocess.run([PY, "normalize_urls.py"], cwd=str(ROOT), check=False)

# 2. deploy
deploy = ROOT / "_deploy"
import shutil, time
for _attempt in range(5):
    if deploy.exists():
        shutil.rmtree(deploy, ignore_errors=True)
    if not deploy.exists():
        break
    time.sleep(1.5)
try:
    deploy.mkdir(exist_ok=True)
except OSError as e:
    print("WARNING: could not reset _deploy:", e)
    deploy.mkdir(parents=True, exist_ok=True)
subprocess.run([
    "robocopy", str(ROOT), str(deploy), "/E", "/NFL", "/NDL", "/NJH", "/NJS", "/NP",
    "/XD", str(ROOT / ".git"), str(ROOT / ".claude"), str(ROOT / "__pycache__"),
    str(deploy), str(ROOT / ".agents"), str(ROOT / "news" / "docx"), str(ROOT / ".wrangler"),
    "/XF", "admin.html", "*.py", "*.bat", "*.jsonc", ".gitignore", "*.md",
], check=False, capture_output=True)

subprocess.run([NODE, WRANGLER, "pages", "deploy", "_deploy",
                "--project-name", "dulizhan", "--commit-dirty=true"],
               cwd=str(ROOT), check=False)

print(f"[{today}] publish run complete")
