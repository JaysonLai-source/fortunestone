#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate video-sitemap.xml from the VideoObject schema already embedded in pages.

Google/Bing index videos via a video sitemap (or VideoObject schema). This script
extracts every VideoObject (including those inside @graph arrays) from the home /
products / factory pages across en/zh/ru/ko and emits a video sitemap.

Run:  py generate_video_sitemap.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
BASE = "https://www.fortuneflexiblestone.com"

PAGES = [
    "index.html", "zh/index.html", "ru/index.html", "ko/index.html",
    "products.html", "zh/products.html", "ru/products.html", "ko/products.html",
    "factory.html", "zh/factory.html", "ru/factory.html", "ko/factory.html",
]


def iso8601_to_seconds(s):
    if not s:
        return ""
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s)
    if not m:
        return ""
    h, mi, sec = (int(x or 0) for x in m.groups())
    return str(h * 3600 + mi * 60 + sec)


def extract_videos(html):
    out = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and "@graph" in data:
            items = data["@graph"]
        else:
            items = [data]
        if isinstance(items, dict):
            items = [items]
        for it in items:
            if isinstance(it, dict) and it.get("@type") == "VideoObject":
                out.append(it)
    return out


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def video_xml(v):
    dur = iso8601_to_seconds(v.get("duration", ""))
    lines = [
        "    <video:video>",
        f'      <video:thumbnail_loc>{esc(v.get("thumbnailUrl"))}</video:thumbnail_loc>',
        f'      <video:title>{esc(v.get("name"))}</video:title>',
        f'      <video:description>{esc(v.get("description"))}</video:description>',
        f'      <video:content_loc>{esc(v.get("contentUrl"))}</video:content_loc>',
    ]
    if dur:
        lines.append(f"      <video:duration>{dur}</video:duration>")
    if v.get("uploadDate"):
        lines.append(f'      <video:upload_date>{esc(v.get("uploadDate"))}</video:upload_date>')
    lines.append("    </video:video>")
    return "\n".join(lines)


def main():
    urls = []
    video_count = 0
    for rel in PAGES:
        path = ROOT / rel
        if not path.is_file():
            continue
        videos = extract_videos(path.read_text(encoding="utf-8"))
        if not videos:
            continue
        loc = f"{BASE}/" if rel == "index.html" else f"{BASE}/{rel}"
        blocks = ["  <url>", f"    <loc>{loc}</loc>"] + [video_xml(v) for v in videos] + ["  </url>"]
        urls.append("\n".join(blocks))
        video_count += len(videos)
    header = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
    )
    (ROOT / "video-sitemap.xml").write_text(header + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    print(f"Generated video-sitemap.xml: {len(urls)} pages, {video_count} video entries")


if __name__ == "__main__":
    main()
