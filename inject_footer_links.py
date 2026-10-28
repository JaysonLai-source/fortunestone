#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add About + Privacy links to the footer "Resources" column of every page.

Run after the page generators (deploy.bat step) so regenerated product/news pages
get the links too. Idempotent: pages that already link to About are skipped.

    py inject_footer_links.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()

HEADS = {
    "en": (("Resources",), "About", "Privacy"),
    "zh": (("资源",), "关于我们", "隐私政策"),
    "ru": (("Материалы", "Ресурсы"), "О компании", "Политика конфиденциальности"),
    "ko": (("자료실", "자료"), "회사 소개", "개인정보 처리방침"),
    "fr": (("Ressources",), "À propos", "Confidentialité"),
    "es": (("Recursos",), "Sobre nosotros", "Privacidad"),
    "ar": (("الموارد",), "من نحن", "الخصوصية"),
}
SKIP = {"admin.html", "404.html", "thanks.html", "product-detail.html"}

COL_RE = re.compile(
    r"(<h4>(?:" + "|".join(h for heads, _a, _p in HEADS.values() for h in heads) + r")</h4>)(.*?)(</div>)",
    re.DOTALL,
)


def lang_of(path, text):
    if "<html lang=\"zh" in text or "广东鑫润石" in text:
        return "zh"
    if "<html lang=\"ru" in text:
        return "ru"
    if "<html lang=\"ko" in text:
        return "ko"
    if "<html lang=\"fr" in text:
        return "fr"
    if "<html lang=\"es" in text:
        return "es"
    if "<html lang=\"ar" in text:
        return "ar"
    return "en"


def prefix_of(path, column):
    m = re.search(r'href="([^"]*?)certificates', column)
    if m:
        return m.group(1)
    return "" if path.parent.name == ROOT.name else "../"


def process(path, check=False):
    text = path.read_text(encoding="utf-8")
    if 'href="about"' in text or "about\">" in text:
        return "skip"
    lang = lang_of(path, text)
    _heads, about_label, privacy_label = HEADS[lang]
    m = COL_RE.search(text)
    if not m:
        return "nofooter"
    column = m.group(0)
    prefix = prefix_of(path, column)
    extra = f'<a href="{prefix}about">{about_label}</a><a href="{prefix}privacy">{privacy_label}</a>'
    new_column = column[:-len("</div>")] + extra + "</div>"
    if not check:
        path.write_text(text.replace(column, new_column, 1), encoding="utf-8")
    return "ok"


def main():
    check = "--check" in sys.argv
    stats = {"ok": 0, "skip": 0, "nofooter": 0}
    for path in sorted(ROOT.rglob("*.html")):
        if any(part.startswith((".", "_")) for part in path.relative_to(ROOT).parts):
            continue
        if path.name in SKIP:
            continue
        stats[process(path, check)] += 1
    print(f"footer links: {stats['ok']} updated, {stats['skip']} already had them, "
          f"{stats['nofooter']} without a footer column")


if __name__ == "__main__":
    main()
