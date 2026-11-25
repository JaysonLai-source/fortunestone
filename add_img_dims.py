# -*- coding: utf-8 -*-
"""Post-process: add width/height to every <img> that lacks them (prevents CLS).
Run AFTER all generators + normalize_urls.py (part of deploy pipeline)."""
import re
import sys
from pathlib import Path
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent

_dim_cache = {}

def dims_for(src, page_dir):
    s = src.split("?")[0].replace("\\", "/")
    if s.startswith(("http", "//", "data:", "${")):
        return None
    p = (page_dir / s).resolve()
    if not p.exists():
        p = (ROOT / s.lstrip("/")).resolve()
    if not p.exists():
        return None
    if p in _dim_cache:
        return _dim_cache[p]
    try:
        with Image.open(p) as im:
            _dim_cache[p] = im.size
    except Exception:
        _dim_cache[p] = None
    return _dim_cache[p]

def fix_file(p):
    t = p.read_text(encoding="utf-8", errors="replace")
    page_dir = p.parent
    changed = [0]

    def repl(m):
        tag = m.group(0)
        if 'width="' in tag and 'height="' in tag:
            return tag
        sm = re.search(r'src="([^"]+)"', tag)
        if not sm:
            return tag
        src = sm.group(1)
        if "${" in src or "{" in src:
            return tag
        d = dims_for(src, page_dir)
        if not d:
            return tag
        new_tag = tag[:-1].rstrip() + f' width="{d[0]}" height="{d[1]}">'
        changed[0] += 1
        return new_tag

    t2 = re.sub(r"<img[^>]*>", repl, t)
    if changed[0]:
        p.write_text(t2, encoding="utf-8")
    return changed[0]

total = 0
files = 0
for p in sorted(ROOT.rglob("*.html")):
    s = str(p)
    if "\\_deploy\\" in s or "\\.git\\" in s or p.name == "admin.html":
        continue
    n = fix_file(p)
    if n:
        files += 1
        total += n

print(f"[add_img_dims] {total} <img> tags got width/height across {files} files")
