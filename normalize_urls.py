#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Normalize .html URLs to extensionless (clean) form to match Cloudflare Pages serving.

Cloudflare Pages 308-redirects "/foo.html" -> "/foo", "/index.html" -> "/",
and "/zh/index.html" -> "/zh/". This script rewrites canonical/hreflang/sitemap/
llms.txt/internal links to the extensionless form so AI/Google crawlers fetch the
exact canonical URL with no redirect hop.

Run after all generators, before deploy:  py normalize_urls.py
Idempotent (safe to re-run).
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
BASE = "https://www.fortuneflexiblestone.com"
B = re.escape(BASE)


def _rel_index(m):
    prefix = m.group(1)
    return 'href="' + (prefix if prefix else "./") + '"'


def normalize_text(text):
    # 1. Absolute: root index.html -> /
    text = text.replace(f"{BASE}/index.html", f"{BASE}/")
    # 2. Absolute: /zh|ru|ko|fr|es|ar/index.html -> /lang/
    text = re.sub(rf"{B}/(zh|ru|ko|fr|es|ar)/index\.html", rf"{BASE}/\1/", text)
    # 3. Absolute: general .html -> strip extension
    text = re.sub(rf"{B}/([^\"'\s<>]+)\.html", rf"{BASE}/\1", text)
    # 4. Relative: (../)*index.html -> ./ or ../
    text = re.sub(r'href="((?:\.\./)*)index\.html"', _rel_index, text)
    # 5. Relative: href="X.html" -> href="X" (catch-all)
    text = re.sub(r'href="([^"#?]+)\.html"', r'href="\1"', text)
    return text


def normalize_redirects(text):
    out = []
    for line in text.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            out.append(line)
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1].endswith(".html"):
            parts[1] = parts[1][:-5]
        out.append(" ".join(parts))
    return "\n".join(out) + "\n"


def main():
    files = sorted(ROOT.rglob("*.html")) + sorted(ROOT.rglob("*.xml"))
    files += [ROOT / "llms.txt", ROOT / "llms-full.txt"]
    for lang in ("zh", "ru", "ko", "fr", "es", "ar"):
        files += [ROOT / lang / "llms.txt", ROOT / lang / "llms-full.txt"]
    changed = 0
    for f in files:
        if ".git" in f.parts or f.name == "admin.html":
            continue
        text = f.read_text(encoding="utf-8")
        new = normalize_text(text)
        if new != text:
            f.write_text(new, encoding="utf-8")
            changed += 1

    rp = ROOT / "_redirects"
    rtext = rp.read_text(encoding="utf-8")
    rnew = normalize_redirects(rtext)
    if rnew != rtext:
        rp.write_text(rnew, encoding="utf-8")
        changed += 1

    print(f"Normalized {changed} files to extensionless URLs")


if __name__ == "__main__":
    main()
