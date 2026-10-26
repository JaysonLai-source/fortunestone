#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notify Bing / Yandex / Seznam / Naver of updated URLs via the IndexNow protocol.

Reads every URL from sitemap.xml (plus the sitemap itself) and POSTs them to the
shared IndexNow endpoint. The key is hosted at the site root as <KEY>.txt, which
is how engines verify ownership — no account or DNS change required.

Run:  py indexnow_ping.py [--limit N]
"""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
HOST = "www.fortuneflexiblestone.com"
KEY = "ad0138cd79c6e656f1b3607b74f2f9f2"
BASE = "https://" + HOST
KEY_LOCATION = f"{BASE}/{KEY}.txt"

# api.indexnow.org is the shared endpoint that fans out to all participating
# engines; the direct endpoints are kept as a belt-and-suspenders fallback.
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/IndexNow",
    "https://yandex.com/indexnow",
]


def read_sitemap_urls():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    # Submit the sitemap itself too so engines re-fetch the whole list.
    urls.insert(0, f"{BASE}/sitemap.xml")
    return urls


def submit(urls):
    payload = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }).encode("utf-8")
    ok = True
    for ep in ENDPOINTS:
        req = urllib.request.Request(
            ep,
            data=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                print(f"  {ep} -> {resp.status}")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")
            print(f"  {ep} -> HTTP {e.code} {body[:120]}")
            # 200=accepted, 202=key verifying, 403+SiteVerificationNotCompleted=
            # key file just went live but not yet verified (first deploy only).
            if e.code == 403 and "SiteVerificationNotCompleted" in body:
                print("    (key not yet verified — resolves on next deploy, or register the key in Bing Webmaster)")
                continue
            ok = ok and e.code in (200, 202)
        except Exception as e:
            print(f"  {ep} -> ERROR {e!r}")
            ok = False
    return ok


def main():
    urls = read_sitemap_urls()
    if "--limit" in sys.argv:
        i = sys.argv.index("--limit")
        if i + 1 < len(sys.argv) and sys.argv[i + 1].isdigit():
            urls = urls[: int(sys.argv[i + 1])]
    print(f"Submitting {len(urls)} URLs to IndexNow (host={HOST})")
    if submit(urls):
        print("IndexNow ping complete.")
        return 0
    print("IndexNow ping finished with errors (see above).")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
