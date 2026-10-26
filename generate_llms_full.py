#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenerate the full product catalog inside llms-full.txt.

The catalog (all 90 products with name, description and full specs) is generated
from data/products.json and injected between <!--CATALOG-START--> and
<!--CATALOG-END--> markers, so it stays in sync when products change. URLs use
.html and are stripped to extensionless form by normalize_urls.py during deploy.

Run:  py generate_llms_full.py
"""
import json
import re
from pathlib import Path

import generate_products

ROOT = Path(__file__).parent.resolve()
BASE = generate_products.BASE
slugify = generate_products.slugify
SPEC_LABELS = generate_products.SPEC_LABELS

CATEGORY_ORDER = ["limestone", "litchi", "slate", "travertine", "wood", "brick", "texture"]


def product_block(p):
    slug = slugify(p["name"])
    url = f"{BASE}/product/{slug}.html"
    desc = (p.get("description") or "").strip() or "Flexible stone wall panel."
    lines = [f"- **[{p['name']}]({url})** — {desc}"]
    specs = p.get("specs") or {}
    parts = [f"{label}: {specs[key]}" for key, label in SPEC_LABELS.items() if specs.get(key)]
    if parts:
        lines.append("  - " + " · ".join(parts))
    return "\n".join(lines)


def catalog_markdown(products):
    by_cat = {}
    for p in products:
        by_cat.setdefault(p["category"], []).append(p)
    blocks = []
    for cat in CATEGORY_ORDER:
        if cat not in by_cat:
            continue
        items = by_cat[cat]
        label = items[0].get("categoryLabel") or cat
        blocks.append(f"### {label} ({len(items)})")
        blocks.append("")
        for p in items:
            blocks.append(product_block(p))
            blocks.append("")
    return "\n".join(blocks).rstrip() + "\n"


def main():
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    catalog = catalog_markdown(products)
    path = ROOT / "llms-full.txt"
    text = path.read_text(encoding="utf-8")
    start, end = "<!--CATALOG-START-->", "<!--CATALOG-END-->"
    if start not in text or end not in text:
        raise SystemExit("Markers <!--CATALOG-START/END--> missing in llms-full.txt")
    new = re.sub(rf"{re.escape(start)}.*?{re.escape(end)}", start + "\n" + catalog + end, text, flags=re.S)
    path.write_text(new, encoding="utf-8")
    print(f"Regenerated llms-full.txt catalog ({len(products)} products)")


if __name__ == "__main__":
    main()
