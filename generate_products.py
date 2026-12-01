#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate static product pages from data/products.json.

Run:  py generate_products.py
Output: product/{slug}.html for every product, plus a regenerated sitemap.xml.
"""
import json
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent.resolve()
BASE = "https://www.fortuneflexiblestone.com"
ORG_ID = BASE + "/#organization"


@lru_cache(maxsize=None)
def _image_dims(rel_path):
    """Return (width, height) for a local image, or None if unreadable."""
    try:
        with Image.open(ROOT / rel_path) as im:
            return im.size
    except Exception:
        return None


def _image_object(p):
    """ImageObject with real dimensions so AI/vision models understand the image."""
    url = BASE + "/" + p["image"]
    dims = _image_dims(p["image"])
    if dims:
        return {"@type": "ImageObject", "url": url, "width": dims[0], "height": dims[1]}
    return {"@type": "ImageObject", "url": url}

SPEC_LABELS = {
    "size": "Size",
    "thickness": "Thickness",
    "weight": "Weight",
    "fireRating": "Fire Rating",
    "color": "Color",
    "finish": "Finish",
}

SPEC_LABELS_ZH = {
    "size": "尺寸",
    "thickness": "厚度",
    "weight": "重量",
    "fireRating": "防火等级",
    "color": "颜色",
    "finish": "表面",
}

SPEC_LABELS_KO = {
    "size": "크기",
    "thickness": "두께",
    "weight": "무게",
    "fireRating": "내화 등급",
    "color": "색상",
    "finish": "마감",
}

SPEC_LABELS_RU = {
    "size": "Размер",
    "thickness": "Толщина",
    "weight": "Вес",
    "fireRating": "Огнестойкость",
    "color": "Цвет",
    "finish": "Отделка",
}

SPEC_LABELS_FR = {
    "size": "Taille",
    "thickness": "Épaisseur",
    "weight": "Poids",
    "fireRating": "Résistance au feu",
    "color": "Couleur",
    "finish": "Finition",
}

SPEC_LABELS_ES = {
    "size": "Tamaño",
    "thickness": "Espesor",
    "weight": "Peso",
    "fireRating": "Resistencia al fuego",
    "color": "Color",
    "finish": "Acabado",
}

SPEC_LABELS_AR = {
    "size": "المقاس",
    "thickness": "السماكة",
    "weight": "الوزن",
    "fireRating": "مقاومة الحريق",
    "color": "اللون",
    "finish": "التشطيب",
}


def slugify(name):
    out = []
    for ch in (name or "").strip().lower():
        out.append(ch if (ch.isalnum() or ch == "-") else "-")
    return "".join(out)


def esc(s):
    return (
        (s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def link_keyword(html, keyword, url):
    """Wrap the FIRST standalone occurrence of `keyword` (case-insensitive) in
    <a href="url">, skipping matches that sit inside an HTML tag. Returns html
    unchanged if the keyword does not appear as a standalone phrase."""
    if not html or not keyword:
        return html
    kw = re.escape(keyword)
    word_re = re.compile(r'(?i)(?<![a-z0-9-])(' + kw + r')(?![a-z0-9-])')
    state = {"done": False}

    def _repl(m):
        tag, txt = m.group(1), m.group(2)
        if tag is not None:
            return tag
        if state["done"]:
            return txt

        def _sub(mm):
            state["done"] = True
            return f'<a href="{url}">{mm.group(1)}</a>'

        return word_re.sub(_sub, txt, count=1)

    return re.sub(r'(<[^>]+>)|([^<]+)', _repl, html)


def product_prices(p):
    """Return [(size, price), ...] with only valid numeric prices (USD/m²)."""
    out = []
    for item in (p.get("prices") or []):
        try:
            price = float(item.get("price"))
        except (TypeError, ValueError):
            continue
        size = (item.get("size") or "").strip()
        if not size:
            continue
        out.append((size, price))
    return out


def fmt_price(v):
    return f"{v:.2f}"


def sku_of(p):
    m = re.search(r"GR[-\s]*(\d+)", p.get("name", ""), re.I)
    return f"GR{int(m.group(1)):02d}" if m else None


def cover_price_tag(p, unit="m²"):
    # Price is intentionally hidden from customers (kept only in JSON-LD + llms.txt for AI/crawlers).
    return ""


def price_block_html(p, unit="m²", from_label="From"):
    # Price is intentionally hidden from customers (kept only in JSON-LD + llms.txt for AI/crawlers).
    return ""


def product_schema(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [
        {
            "@type": "Offer",
            "name": size,
            "price": fmt_price(price),
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": url,
            "priceValidUntil": "2027-12-31",
        }
        for size, price in prices
    ]
    low = min(x[1] for x in prices)
    high = max(x[1] for x in prices)
    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p["name"],
        "image": _image_object(p),
        "description": p.get("description", ""),
        "brand": {"@type": "Brand", "name": "Fortune Stone"},
        "offers": {
            "@type": "AggregateOffer",
            "url": url,
            "priceCurrency": "USD",
            "lowPrice": fmt_price(low),
            "highPrice": fmt_price(high),
            "offerCount": len(prices),
            "availability": "https://schema.org/InStock",
            "offers": offers,
        },
    }
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def product_schema_zh(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [
        {
            "@type": "Offer",
            "name": size,
            "price": fmt_price(price),
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": url,
            "priceValidUntil": "2027-12-31",
        }
        for size, price in prices
    ]
    low = min(x[1] for x in prices)
    high = max(x[1] for x in prices)
    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p.get("nameZh") or p["name"],
        "image": _image_object(p),
        "description": p.get("descriptionZh") or p.get("description", ""),
        "brand": {"@type": "Brand", "name": "Fortune Stone"},
        "offers": {
            "@type": "AggregateOffer",
            "url": url,
            "priceCurrency": "USD",
            "lowPrice": fmt_price(low),
            "highPrice": fmt_price(high),
            "offerCount": len(prices),
            "availability": "https://schema.org/InStock",
            "offers": offers,
        },
    }
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def product_schema_ko(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [
        {
            "@type": "Offer",
            "name": size,
            "price": fmt_price(price),
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": url,
            "priceValidUntil": "2027-12-31",
        }
        for size, price in prices
    ]
    low = min(x[1] for x in prices)
    high = max(x[1] for x in prices)
    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p.get("nameKo") or p["name"],
        "image": _image_object(p),
        "description": p.get("descriptionKo") or p.get("description", ""),
        "brand": {"@type": "Brand", "name": "Fortune Stone"},
        "offers": {
            "@type": "AggregateOffer",
            "url": url,
            "priceCurrency": "USD",
            "lowPrice": fmt_price(low),
            "highPrice": fmt_price(high),
            "offerCount": len(prices),
            "availability": "https://schema.org/InStock",
            "offers": offers,
        },
    }
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def product_schema_ru(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [
        {
            "@type": "Offer",
            "name": size,
            "price": fmt_price(price),
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": url,
            "priceValidUntil": "2027-12-31",
        }
        for size, price in prices
    ]
    low = min(x[1] for x in prices)
    high = max(x[1] for x in prices)
    schema = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p.get("nameRu") or p["name"],
        "image": _image_object(p),
        "description": p.get("descriptionRu") or p.get("description", ""),
        "brand": {"@type": "Brand", "name": "Fortune Stone"},
        "offers": {
            "@type": "AggregateOffer",
            "url": url,
            "priceCurrency": "USD",
            "lowPrice": fmt_price(low),
            "highPrice": fmt_price(high),
            "offerCount": len(prices),
            "availability": "https://schema.org/InStock",
            "offers": offers,
        },
    }
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def spec_data(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS.get(key, key)
        rows.append(
            f'<div class="spec-row"><span class="spec-key">{esc(label)}</span>'
            f'<span class="spec-val">{esc(val)}</span></div>'
        )
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def spec_data_zh(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_ZH.get(key, key)
        rows.append(
            f'<div class="spec-row"><span class="spec-key">{esc(label)}</span>'
            f'<span class="spec-val">{esc(val)}</span></div>'
        )
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def spec_data_ko(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_KO.get(key, key)
        rows.append(
            f'<div class="spec-row"><span class="spec-key">{esc(label)}</span>'
            f'<span class="spec-val">{esc(val)}</span></div>'
        )
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def spec_data_ru(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_RU.get(key, key)
        rows.append(
            f'<div class="spec-row"><span class="spec-key">{esc(label)}</span>'
            f'<span class="spec-val">{esc(val)}</span></div>'
        )
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def breadcrumb_schema(p, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Products", "item": BASE + "/products.html"},
            {"@type": "ListItem", "position": 3, "name": p["name"], "item": url},
        ],
    }


def breadcrumb_schema_zh(p, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE + "/zh/index.html"},
            {"@type": "ListItem", "position": 2, "name": "产品", "item": BASE + "/zh/products.html"},
            {"@type": "ListItem", "position": 3, "name": p.get("nameZh") or p["name"], "item": url},
        ],
    }


def breadcrumb_schema_ko(p, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": BASE + "/ko/index.html"},
            {"@type": "ListItem", "position": 2, "name": "제품", "item": BASE + "/ko/products.html"},
            {"@type": "ListItem", "position": 3, "name": p.get("nameKo") or p["name"], "item": url},
        ],
    }


def breadcrumb_schema_ru(p, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": BASE + "/ru/index.html"},
            {"@type": "ListItem", "position": 2, "name": "Продукция", "item": BASE + "/ru/products.html"},
            {"@type": "ListItem", "position": 3, "name": p.get("nameRu") or p["name"], "item": url},
        ],
    }


def related_cards(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"])
        cards.append(
            f'<a href="{rs}.html" class="product-card">'
            f'<div class="product-img"><img src="../{esc(r["image"])}" alt="{esc(r["name"])}" '
            f'loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r)}</div>'
            f'<div class="product-info"><h3>{esc(r["name"])}</h3><p>{esc(r.get("description", ""))}</p>'
            f'<div class="product-actions"><span class="btn btn-outline-dark btn-sm">View Details &rarr;</span></div></div></a>'
        )
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">See the full catalog for more options.</div>'
    return "".join(cards)


def related_cards_zh(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"])
        rname = r.get("nameZh") or r["name"]
        rdesc = r.get("descriptionZh") or r.get("description", "")
        cards.append(
            f'<a href="{rs}.html" class="product-card">'
            f'<div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" '
            f'loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "㎡")}</div>'
            f'<div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p>'
            f'<div class="product-actions"><span class="btn btn-outline-dark btn-sm">查看详情 &rarr;</span></div></div></a>'
        )
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">查看完整产品目录了解更多。</div>'
    return "".join(cards)


def related_cards_ko(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"])
        rname = r.get("nameKo") or r["name"]
        rdesc = r.get("descriptionKo") or r.get("description", "")
        cards.append(
            f'<a href="{rs}.html" class="product-card">'
            f'<div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" '
            f'loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "㎡")}</div>'
            f'<div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p>'
            f'<div class="product-actions"><span class="btn btn-outline-dark btn-sm">자세히 보기 &rarr;</span></div></div></a>'
        )
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">전체 제품 카탈로그를 확인해 보세요.</div>'
    return "".join(cards)


def related_cards_ru(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"])
        rname = r.get("nameRu") or r["name"]
        rdesc = r.get("descriptionRu") or r.get("description", "")
        cards.append(
            f'<a href="{rs}.html" class="product-card">'
            f'<div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" '
            f'loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "м²")}</div>'
            f'<div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p>'
            f'<div class="product-actions"><span class="btn btn-outline-dark btn-sm">Подробнее &rarr;</span></div></div></a>'
        )
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">Смотрите полный каталог продукции.</div>'
    return "".join(cards)




def spec_data_fr(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_FR.get(key, key)
        rows.append(f'<div class="spec-row"><span class="spec-key">{esc(label)}</span><span class="spec-val">{esc(val)}</span></div>')
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def spec_data_es(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_ES.get(key, key)
        rows.append(f'<div class="spec-row"><span class="spec-key">{esc(label)}</span><span class="spec-val">{esc(val)}</span></div>')
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def spec_data_ar(specs):
    rows, props = [], []
    for key, val in (specs or {}).items():
        label = SPEC_LABELS_AR.get(key, key)
        rows.append(f'<div class="spec-row"><span class="spec-key">{esc(label)}</span><span class="spec-val">{esc(val)}</span></div>')
        props.append({"@type": "PropertyValue", "name": label, "value": val})
    return "".join(rows), props


def breadcrumb_schema_fr(p, url):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/fr/index.html"},
        {"@type": "ListItem", "position": 2, "name": "Produits", "item": BASE + "/fr/products.html"},
        {"@type": "ListItem", "position": 3, "name": p.get("nameFr") or p["name"], "item": url}]}


def breadcrumb_schema_es(p, url):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": BASE + "/es/index.html"},
        {"@type": "ListItem", "position": 2, "name": "Productos", "item": BASE + "/es/products.html"},
        {"@type": "ListItem", "position": 3, "name": p.get("nameEs") or p["name"], "item": url}]}


def breadcrumb_schema_ar(p, url):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE + "/ar/index.html"},
        {"@type": "ListItem", "position": 2, "name": "المنتجات", "item": BASE + "/ar/products.html"},
        {"@type": "ListItem", "position": 3, "name": p.get("nameAr") or p["name"], "item": url}]}


def product_schema_fr(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [{"@type": "Offer", "name": size, "price": fmt_price(price), "priceCurrency": "USD",
               "availability": "https://schema.org/InStock", "url": url, "priceValidUntil": "2027-12-31"}
              for size, price in prices]
    low = min(x[1] for x in prices); high = max(x[1] for x in prices)
    schema = {"@context": "https://schema.org", "@type": "Product",
              "name": p.get("nameFr") or p["name"], "image": _image_object(p),
              "description": p.get("descriptionFr") or p.get("description", ""),
              "brand": {"@type": "Brand", "name": "Fortune Stone"},
              "offers": {"@type": "AggregateOffer", "url": url, "priceCurrency": "USD",
                         "lowPrice": fmt_price(low), "highPrice": fmt_price(high),
                         "offerCount": len(prices), "availability": "https://schema.org/InStock", "offers": offers}}
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def product_schema_es(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [{"@type": "Offer", "name": size, "price": fmt_price(price), "priceCurrency": "USD",
               "availability": "https://schema.org/InStock", "url": url, "priceValidUntil": "2027-12-31"}
              for size, price in prices]
    low = min(x[1] for x in prices); high = max(x[1] for x in prices)
    schema = {"@context": "https://schema.org", "@type": "Product",
              "name": p.get("nameEs") or p["name"], "image": _image_object(p),
              "description": p.get("descriptionEs") or p.get("description", ""),
              "brand": {"@type": "Brand", "name": "Fortune Stone"},
              "offers": {"@type": "AggregateOffer", "url": url, "priceCurrency": "USD",
                         "lowPrice": fmt_price(low), "highPrice": fmt_price(high),
                         "offerCount": len(prices), "availability": "https://schema.org/InStock", "offers": offers}}
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def product_schema_ar(p, url):
    prices = product_prices(p)
    if not prices:
        return None
    offers = [{"@type": "Offer", "name": size, "price": fmt_price(price), "priceCurrency": "USD",
               "availability": "https://schema.org/InStock", "url": url, "priceValidUntil": "2027-12-31"}
              for size, price in prices]
    low = min(x[1] for x in prices); high = max(x[1] for x in prices)
    schema = {"@context": "https://schema.org", "@type": "Product",
              "name": p.get("nameAr") or p["name"], "image": _image_object(p),
              "description": p.get("descriptionAr") or p.get("description", ""),
              "brand": {"@type": "Brand", "name": "Fortune Stone"},
              "offers": {"@type": "AggregateOffer", "url": url, "priceCurrency": "USD",
                         "lowPrice": fmt_price(low), "highPrice": fmt_price(high),
                         "offerCount": len(prices), "availability": "https://schema.org/InStock", "offers": offers}}
    sku = sku_of(p)
    if sku:
        schema["sku"] = sku
    return schema


def related_cards_fr(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"]); rname = r.get("nameFr") or r["name"]; rdesc = r.get("descriptionFr") or r.get("description", "")
        cards.append(f'<a href="{rs}.html" class="product-card"><div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "m²")}</div><div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p><div class="product-actions"><span class="btn btn-outline-dark btn-sm">Voir détails &rarr;</span></div></div></a>')
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">Consultez le catalogue complet.</div>'
    return "".join(cards)


def related_cards_es(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"]); rname = r.get("nameEs") or r["name"]; rdesc = r.get("descriptionEs") or r.get("description", "")
        cards.append(f'<a href="{rs}.html" class="product-card"><div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "m²")}</div><div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p><div class="product-actions"><span class="btn btn-outline-dark btn-sm">Ver detalles &rarr;</span></div></div></a>')
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">Consulta el catálogo completo.</div>'
    return "".join(cards)


def related_cards_ar(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"]); rname = r.get("nameAr") or r["name"]; rdesc = r.get("descriptionAr") or r.get("description", "")
        cards.append(f'<a href="{rs}.html" class="product-card"><div class="product-img"><img src="../../{esc(r["image"])}" alt="{esc(rname)}" loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover">{cover_price_tag(r, "م²")}</div><div class="product-info"><h3>{esc(rname)}</h3><p>{esc(rdesc)}</p><div class="product-actions"><span class="btn btn-outline-dark btn-sm">عرض التفاصيل &rarr;</span></div></div></a>')
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">اطلع على الكتالوج الكامل.</div>'
    return "".join(cards)



GENERIC_KW = {
    "en": "flexible stone veneer, MCM flexible stone, soft stone wall panel, flexible stone cladding, lightweight stone panel",
    "zh": "软瓷, 柔性石材, MCM软瓷, 软瓷墙板, 轻质石材, 柔性饰面砖",
    "ru": "гибкий камень, гибкий камень MCM, гибкая каменная панель, облицовка гибким камнем, лёгкий камень",
    "ko": "플렉시블 스톤, MCM 플렉시블 스톤, 플렉시블 스톤 벽재, 경량 석재",
    "fr": "pierre flexible, pierre flexible MCM, placage pierre flexible, revêtement pierre flexible, pierre légère",
    "es": "piedra flexible, piedra flexible MCM, revestimiento de piedra flexible, panel de piedra flexible",
    "ar": "حجر مرن, حجر مرن MCM, كسوة حجر مرن, لوح حجر مرن",
}

SERIES_KW = {
    "limestone": "limestone flexible stone, flexible limestone veneer, limestone wall panel",
    "litchi": "litchi flexible stone, flexible litchi veneer, litchi wall panel",
    "slate": "slate flexible stone, flexible slate veneer, slate wall cladding",
    "travertine": "travertine flexible stone, flexible travertine veneer, travertine wall panel",
    "wood": "wood texture flexible stone, wood grain wall panel, wood look stone panel",
    "brick": "brick flexible stone, brick veneer wall panel, brick look stone panel",
    "texture": "textured flexible stone, 3D flexible wall panel, decorative stone veneer",
}


def seo_keywords(p, lang):
    series = SERIES_KW.get(p.get("category", "texture"), "")
    generic = GENERIC_KW.get(lang, GENERIC_KW["en"])
    return series + ", " + generic




META_FIELD = {"en": "description", "zh": "descriptionZh", "ru": "descriptionRu",
              "ko": "descriptionKo", "fr": "descriptionFr", "es": "descriptionEs",
              "ar": "descriptionAr"}

META_TAIL = {
    "en": "Factory direct. ISO/CE/SGS certified. Global shipping.",
    "zh": "软瓷工厂直供，ISO/CE/SGS 认证，支持定制纹理与尺寸、OEM/贴牌，全球发货。",
    "ru": "Прямые поставки с завода. Сертификация ISO/CE/SGS. Доставка по всему миру.",
    "ko": "공장 직거래, ISO/CE/SGS 인증, 전 세계 배송.",
    "fr": "Vente directe d'usine. Certifié ISO/CE/SGS. Livraison mondiale.",
    "es": "Venta directa de fábrica. Certificado ISO/CE/SGS. Envío mundial.",
    "ar": "بيع مباشر من المصنع، معتمد ISO/CE/SGS، شحن عالمي.",
}


def meta_desc(p, lang):
    desc = (p.get(META_FIELD[lang]) or p.get("description") or "").strip()
    if len(desc) > 155:
        cut = desc[:152]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        return cut.rstrip(",;.，。 ") + "..."
    if len(desc) < 100:
        return desc + " " + META_TAIL[lang]
    return desc



def page_html_fr(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    fr_url = f"{BASE}/fr/product/{slug}.html"
    specs_html, _ = spec_data_fr(p.get("specs"))
    name = p.get("nameFr") or p["name"]
    desc = p.get("descriptionFr") or p.get("description", "")
    cat = p.get("categoryLabelFr") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="m²", from_label="À partir de")
    prod_schema = product_schema_fr(p, fr_url)
    prod_ld = f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>' if prod_schema else ""
    hot = '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">PRODUIT PHARE</span>' if p.get("featured") else ""
    bc_json = json.dumps(breadcrumb_schema_fr(p, fr_url), ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | Panneau mural en pierre flexible – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'fr'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'fr'))}">
<link rel="canonical" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="zh" href="{BASE}/zh/product/{slug}.html">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{BASE}/ko/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">
<meta property="og:title" content="{esc(name)} | Panneau mural en pierre flexible – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{fr_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | Panneau mural en pierre flexible – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">
<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>
<main class="page-main">
<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">Accueil</a></li>
<li><a href="../products" class="active">Produits</a></li>
<li><a href="../certificates">Certificats</a></li>
<li class="has-dropdown"><a href="../projects">Projets</a><ul class="dropdown"><li><a href="../projects">Nos projets</a></li><li><a href="../applications">Applications</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">Usine</a><ul class="dropdown"><li><a href="../about">À propos</a></li><li><a href="../factory">Notre usine</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">Ressources</a><ul class="dropdown"><li><a href="../resources">Ressources</a></li><li><a href="../news">Actualités</a></li><li><a href="../faq">FAQ</a></li></ul></li>
<li><a href="../contact">Contact</a></li>
</ul>
      <button class="mobile-toggle" aria-label="Menu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">Accueil</a> / <a href="../products.html">Produits</a> / <span>{esc(name)}</span></div>
    <div class="detail-grid">
      <div class="detail-gallery"><div class="detail-main-img"><img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover"></div></div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">Spécifications</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">Obtenir un devis</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">Applications →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; Retour aux produits</a>
        </div>
      </div>
    </div>
  </div>
</div>
<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">Produits associés</h2>
    <div class="product-grid">{related_cards_fr(p, products)}</div>
  </div>
</section>
<section class="cta-bar">
  <div class="container">
    <h2>Intéressé par ce produit ?</h2>
    <p>Obtenez le prix usine, demandez des échantillons ou consultez les spécifications techniques.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">Demander maintenant &rarr;</a>
  </div>
</section>
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>Fabricant professionnel de pierre flexible et fournisseur de solutions de surfaces architecturales.</p></div>
      <div class="footer-col"><h3>Liens rapides</h3><a href="../products.html">Produits</a><a href="../applications.html">Applications</a><a href="../projects.html">Projets</a><a href="../factory.html">Usine</a></div>
      <div class="footer-col"><h3>Ressources</h3><a href="../certificates.html">Certificats</a><a href="../news.html">Actualités</a><a href="../faq.html">FAQ</a><a href="../contact.html">Contact</a></div>
      <div class="footer-col"><h3>Contact</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. Tous droits réservés.</span><span>ISO 9001 &middot; CE &middot; SGS certifié</span></div>
  </div>
</footer>
<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>Discutez avec nous sur WhatsApp</h3>
  <p>Réponses rapides sur les produits, prix et échantillons.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Démarrer la discussion &rarr;</a>
</div>
<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def page_html_es(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    es_url = f"{BASE}/es/product/{slug}.html"
    specs_html, _ = spec_data_es(p.get("specs"))
    name = p.get("nameEs") or p["name"]
    desc = p.get("descriptionEs") or p.get("description", "")
    cat = p.get("categoryLabelEs") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="m²", from_label="Desde")
    prod_schema = product_schema_es(p, es_url)
    prod_ld = f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>' if prod_schema else ""
    hot = '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">PRODUCTO DESTACADO</span>' if p.get("featured") else ""
    bc_json = json.dumps(breadcrumb_schema_es(p, es_url), ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | Panel de pared de piedra flexible – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'es'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'es'))}">
<link rel="canonical" href="{es_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="es" href="{es_url}">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="zh" href="{BASE}/zh/product/{slug}.html">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{BASE}/ko/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">
<meta property="og:title" content="{esc(name)} | Panel de pared de piedra flexible – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{es_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="es_ES">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | Panel de pared de piedra flexible – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">
<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>
<main class="page-main">
<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">Inicio</a></li>
<li><a href="../products" class="active">Productos</a></li>
<li><a href="../certificates">Certificados</a></li>
<li class="has-dropdown"><a href="../projects">Proyectos</a><ul class="dropdown"><li><a href="../projects">Nuestros proyectos</a></li><li><a href="../applications">Aplicaciones</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">Fábrica</a><ul class="dropdown"><li><a href="../about">Sobre nosotros</a></li><li><a href="../factory">Nuestra fábrica</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">Recursos</a><ul class="dropdown"><li><a href="../resources">Recursos</a></li><li><a href="../news">Noticias</a></li><li><a href="../faq">FAQ</a></li></ul></li>
<li><a href="../contact">Contacto</a></li>
</ul>
      <button class="mobile-toggle" aria-label="Menú"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">Inicio</a> / <a href="../products.html">Productos</a> / <span>{esc(name)}</span></div>
    <div class="detail-grid">
      <div class="detail-gallery"><div class="detail-main-img"><img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover"></div></div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">Especificaciones</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">Solicitar cotización</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">Aplicaciones →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; Volver a productos</a>
        </div>
      </div>
    </div>
  </div>
</div>
<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">Productos relacionados</h2>
    <div class="product-grid">{related_cards_es(p, products)}</div>
  </div>
</section>
<section class="cta-bar">
  <div class="container">
    <h2>¿Interesado en este producto?</h2>
    <p>Obtén el precio de fábrica, solicita muestras o consulta las especificaciones técnicas.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">Consultar ahora &rarr;</a>
  </div>
</section>
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>Fabricante profesional de piedra flexible y proveedor de soluciones de superficies arquitectónicas.</p></div>
      <div class="footer-col"><h3>Enlaces rápidos</h3><a href="../products.html">Productos</a><a href="../applications.html">Aplicaciones</a><a href="../projects.html">Proyectos</a><a href="../factory.html">Fábrica</a></div>
      <div class="footer-col"><h3>Recursos</h3><a href="../certificates.html">Certificados</a><a href="../news.html">Noticias</a><a href="../faq.html">FAQ</a><a href="../contact.html">Contacto</a></div>
      <div class="footer-col"><h3>Contacto</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. Todos los derechos reservados.</span><span>ISO 9001 &middot; CE &middot; SGS certificado</span></div>
  </div>
</footer>
<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>Chatea con nosotros en WhatsApp</h3>
  <p>Respuestas rápidas sobre productos, precios y muestras.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Iniciar chat &rarr;</a>
</div>
<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def page_html_ar(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    ar_url = f"{BASE}/ar/product/{slug}.html"
    specs_html, _ = spec_data_ar(p.get("specs"))
    name = p.get("nameAr") or p["name"]
    desc = p.get("descriptionAr") or p.get("description", "")
    cat = p.get("categoryLabelAr") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="م²", from_label="يبدأ من")
    prod_schema = product_schema_ar(p, ar_url)
    prod_ld = f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>' if prod_schema else ""
    hot = '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">منتج مميز</span>' if p.get("featured") else ""
    bc_json = json.dumps(breadcrumb_schema_ar(p, ar_url), ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | لوح جدران من الحجر المرن – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'ar'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'ar'))}">
<link rel="canonical" href="{ar_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="ar" href="{ar_url}">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="zh" href="{BASE}/zh/product/{slug}.html">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{BASE}/ko/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">
<meta property="og:title" content="{esc(name)} | لوح جدران من الحجر المرن – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{ar_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | لوح جدران من الحجر المرن – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">
<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>
<main class="page-main">
<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">الرئيسية</a></li>
<li><a href="../products" class="active">المنتجات</a></li>
<li><a href="../certificates">الشهادات</a></li>
<li class="has-dropdown"><a href="../projects">المشاريع</a><ul class="dropdown"><li><a href="../projects">مشاريعنا</a></li><li><a href="../applications">التطبيقات</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">المصنع</a><ul class="dropdown"><li><a href="../about">من نحن</a></li><li><a href="../factory">مصنعنا</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">الموارد</a><ul class="dropdown"><li><a href="../resources">الموارد</a></li><li><a href="../news">الأخبار</a></li><li><a href="../faq">الأسئلة الشائعة</a></li></ul></li>
<li><a href="../contact">اتصل بنا</a></li>
</ul>
      <button class="mobile-toggle" aria-label="القائمة"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">الرئيسية</a> / <a href="../products.html">المنتجات</a> / <span>{esc(name)}</span></div>
    <div class="detail-grid">
      <div class="detail-gallery"><div class="detail-main-img"><img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover"></div></div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">المواصفات</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">اطلب عرض سعر</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">التطبيقات →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; العودة إلى المنتجات</a>
        </div>
      </div>
    </div>
  </div>
</div>
<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">منتجات ذات صلة</h2>
    <div class="product-grid">{related_cards_ar(p, products)}</div>
  </div>
</section>
<section class="cta-bar">
  <div class="container">
    <h2>مهتم بهذا المنتج؟</h2>
    <p>احصل على سعر المصنع واطلب عينات أو استشر المواصفات الفنية.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">استفسر الآن &rarr;</a>
  </div>
</section>
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>مصنّع محترف للحجر المرن ومورّد لحلول تكسية الواجهات المعمارية.</p></div>
      <div class="footer-col"><h3>روابط سريعة</h3><a href="../products.html">المنتجات</a><a href="../applications.html">التطبيقات</a><a href="../projects.html">المشاريع</a><a href="../factory.html">المصنع</a></div>
      <div class="footer-col"><h3>الموارد</h3><a href="../certificates.html">الشهادات</a><a href="../news.html">الأخبار</a><a href="../faq.html">الأسئلة الشائعة</a><a href="../contact.html">اتصل بنا</a></div>
      <div class="footer-col"><h3>اتصل بنا</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. جميع الحقوق محفوظة.</span><span>ISO 9001 &middot; CE &middot; SGS معتمد</span></div>
  </div>
</footer>
<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>تحدث معنا على واتساب</h3>
  <p>إجابات سريعة حول المنتجات والأسعار والعينات.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">ابدأ المحادثة &rarr;</a>
</div>
<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""



LIGHTBOX = """<div class="lightbox" id="lightbox" style="display:none">
  <span class="lightbox-close">&times;</span>
  <img class="lightbox-img" id="lightbox-img" src="" alt="">
  <div class="lightbox-caption" id="lightbox-caption"></div>
</div>
<script>
(() => {
  const lightbox = document.getElementById('lightbox');
  const wrap = document.querySelector('.detail-main-img');
  if (!lightbox || !wrap) return;
  const img = wrap.querySelector('img');
  const lbImg = document.getElementById('lightbox-img');
  const lbCaption = document.getElementById('lightbox-caption');
  wrap.addEventListener('click', () => {
    lbImg.src = img.src;
    lbCaption.textContent = img.alt || '';
    lightbox.style.display = 'flex';
  });
  lightbox.addEventListener('click', (e) => {
    if (e.target === lightbox || e.target.classList.contains('lightbox-close')) {
      lightbox.style.display = 'none';
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && lightbox.style.display === 'flex') {
      lightbox.style.display = 'none';
    }
  });
})();
</script>"""


def page_html(p, products):
    slug = slugify(p["name"])
    url = f"{BASE}/product/{slug}.html"
    specs_html, _ = spec_data(p.get("specs"))
    price_html = price_block_html(p)
    prod_schema = product_schema(p, url)
    prod_ld = (
        f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>'
        if prod_schema else ""
    )
    hot = (
        '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">HOT PRODUCT</span>'
        if p.get("featured")
        else ""
    )
    bc_json = json.dumps(breadcrumb_schema(p, url), ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(p['name'])} | Flexible Stone Wall Panel – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'en'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'en'))}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="zh" href="{BASE}/zh/product/{slug}.html">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{BASE}/ko/product/{slug}.html">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="stylesheet" href="../css/style.css?v=31">

<meta property="og:title" content="{esc(p['name'])} | Flexible Stone Wall Panel – Fortune Stone">
<meta property="og:description" content="{esc(p.get('description', ''))}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(p['name'])} | Flexible Stone Wall Panel – Fortune Stone">
<meta name="twitter:description" content="{esc(p.get('description', ''))}">
<meta name="twitter:image" content="{BASE}/{p['image']}">

<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>

<main class="page-main">

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">Home</a></li>
<li><a href="../products" class="active">Products</a></li>
<li><a href="../certificates">Certificates</a></li>
<li class="has-dropdown"><a href="../projects">Projects</a><ul class="dropdown"><li><a href="../projects">Our Projects</a></li><li><a href="../applications">Applications</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">Factory</a><ul class="dropdown"><li><a href="../about">About</a></li><li><a href="../factory">Our Factory</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">Resources</a><ul class="dropdown"><li><a href="../resources">Resources</a></li><li><a href="../news">News</a></li><li><a href="../faq">FAQ</a></li></ul></li>
<li><a href="../contact">Contact</a></li>
</ul>
      <button class="mobile-toggle" aria-label="Menu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>

<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">Home</a> / <a href="../products.html">Products</a> / <span>{esc(p['name'])}</span></div>

    <div class="detail-grid">
      <div class="detail-gallery">
        <div class="detail-main-img">
          <img src="../{esc(p['image'])}" alt="{esc(p['name'])}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover">
        </div>
      </div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(p['name'])}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(p.get('categoryLabel', ''))}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(p.get('description', ''))}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">Specifications</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">Get Quote</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">Applications →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; Back to Products</a>
        </div>
      </div>
    </div>
  </div>
</div>

<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">Related Products</h2>
    <div class="product-grid">{related_cards(p, products)}</div>
  </div>
</section>

<section class="cta-bar">
  <div class="container">
    <h2>Interested in This Product?</h2>
    <p>Get factory-direct pricing, request samples, or ask for technical specifications.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">Inquire Now &rarr;</a>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>Professional flexible stone manufacturer & architectural surface solution provider.</p></div>
      <div class="footer-col"><h3>Quick Links</h3><a href="../products.html">Products</a><a href="../applications.html">Applications</a><a href="../projects.html">Projects</a><a href="../factory.html">Factory Tour</a></div>
      <div class="footer-col"><h3>Resources</h3><a href="../certificates.html">Certificates</a><a href="../news.html">News</a><a href="../faq.html">FAQ</a><a href="../contact.html">Contact</a></div>
      <div class="footer-col"><h3>Contact</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. All rights reserved.</span><span>ISO 9001 &middot; CE &middot; SGS Certified</span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>Chat with us on WhatsApp</h3>
  <p>Get quick answers about products, pricing, and samples.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Start Chat &rarr;</a>
</div>

<script src="../js/gsap.min.js?v=1" defer></script><script src="../js/ScrollTrigger.min.js?v=1" defer></script><script src="../js/lenis.min.js?v=1" defer></script><script src="../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def page_html_zh(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    zh_url = f"{BASE}/zh/product/{slug}.html"
    specs_html, _ = spec_data_zh(p.get("specs"))
    name = p.get("nameZh") or p["name"]
    desc = p.get("descriptionZh") or p.get("description", "")
    cat = p.get("categoryLabelZh") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="㎡", from_label="起价")
    prod_schema = product_schema_zh(p, zh_url)
    prod_ld = (
        f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>'
        if prod_schema else ""
    )
    hot = (
        '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">热销产品</span>'
        if p.get("featured")
        else ""
    )
    bc_json = json.dumps(breadcrumb_schema_zh(p, zh_url), ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | 软瓷墙板 – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'zh'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'zh'))}">
<link rel="canonical" href="{zh_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="zh" href="{zh_url}">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{BASE}/ko/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">

<meta property="og:title" content="{esc(name)} | 软瓷墙板 – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{zh_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="zh_CN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | 软瓷墙板 – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">

<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>

<main class="page-main">

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">首页</a></li>
<li><a href="../products" class="active">产品</a></li>
<li><a href="../certificates">证书</a></li>
<li class="has-dropdown"><a href="../projects">项目案例</a><ul class="dropdown"><li><a href="../projects">我们的项目</a></li><li><a href="../applications">应用场景</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">工厂</a><ul class="dropdown"><li><a href="../about">关于我们</a></li><li><a href="../factory">我们的工厂</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">知库</a><ul class="dropdown"><li><a href="../resources">知库</a></li><li><a href="../news">新闻</a></li><li><a href="../faq">常见问题</a></li></ul></li>
<li><a href="../contact">联系我们</a></li>
</ul>
      <button class="mobile-toggle" aria-label="菜单"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>

<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">首页</a> / <a href="../products.html">产品</a> / <span>{esc(name)}</span></div>

    <div class="detail-grid">
      <div class="detail-gallery">
        <div class="detail-main-img">
          <img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover">
        </div>
      </div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">产品规格</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">获取报价</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">应用场景 →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; 返回产品</a>
        </div>
      </div>
    </div>
  </div>
</div>

<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">相关产品</h2>
    <div class="product-grid">{related_cards_zh(p, products)}</div>
  </div>
</section>

<section class="cta-bar">
  <div class="container">
    <h2>对这款产品感兴趣？</h2>
    <p>获取工厂直供价格、申请样品或咨询技术规格。</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">立即咨询 &rarr;</a>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>广东鑫润石新材料有限公司</h3><p>专业软瓷制造商和建筑饰面解决方案供应商。</p></div>
      <div class="footer-col"><h3>快速链接</h3><a href="../products.html">产品</a><a href="../applications.html">应用场景</a><a href="../projects.html">项目案例</a><a href="../factory.html">工厂参观</a></div>
      <div class="footer-col"><h3>资源</h3><a href="../certificates.html">证书</a><a href="../news.html">新闻</a><a href="../faq.html">常见问题</a><a href="../contact.html">联系我们</a></div>
      <div class="footer-col"><h3>联系方式</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; 广东省惠州市博罗县罗阳街道黎村村委会小登龙、大巷、新屋及杨沟</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 广东鑫润石新材料有限公司 版权所有</span><span>ISO 9001 &middot; CE &middot; SGS 认证</span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>在 WhatsApp 上联系我们</h3>
  <p>快速了解产品、价格和样品。</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">开始聊天 &rarr;</a>
</div>

<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def page_html_ko(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    zh_url = f"{BASE}/zh/product/{slug}.html"
    ko_url = f"{BASE}/ko/product/{slug}.html"
    specs_html, _ = spec_data_ko(p.get("specs"))
    name = p.get("nameKo") or p["name"]
    desc = p.get("descriptionKo") or p.get("description", "")
    cat = p.get("categoryLabelKo") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="㎡", from_label="최저가")
    prod_schema = product_schema_ko(p, ko_url)
    prod_ld = (
        f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>'
        if prod_schema else ""
    )
    hot = (
        '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">인기 상품</span>'
        if p.get("featured")
        else ""
    )
    bc_json = json.dumps(breadcrumb_schema_ko(p, ko_url), ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | 플렉시블 스톤 벽재 – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'ko'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'ko'))}">
<link rel="canonical" href="{ko_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="zh" href="{zh_url}">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{ko_url}">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">

<meta property="og:title" content="{esc(name)} | 플렉시블 스톤 벽재 – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{ko_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | 플렉시블 스톤 벽재 – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">

<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>

<main class="page-main">

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">홈</a></li>
<li><a href="../products" class="active">제품</a></li>
<li><a href="../certificates">인증서</a></li>
<li class="has-dropdown"><a href="../projects">프로젝트</a><ul class="dropdown"><li><a href="../projects">우리의 프로젝트</a></li><li><a href="../applications">응용 분야</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">공장</a><ul class="dropdown"><li><a href="../about">회사 소개</a></li><li><a href="../factory">우리 공장</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">자료실</a><ul class="dropdown"><li><a href="../resources">자료실</a></li><li><a href="../news">뉴스</a></li><li><a href="../faq">자주 묻는 질문</a></li></ul></li>
<li><a href="../contact">연락처</a></li>
</ul>
      <button class="mobile-toggle" aria-label="메뉴"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>

<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">홈</a> / <a href="../products.html">제품</a> / <span>{esc(name)}</span></div>

    <div class="detail-grid">
      <div class="detail-gallery">
        <div class="detail-main-img">
          <img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover">
        </div>
      </div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">제품 사양</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">견적 문의</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">적용 사례 →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; 제품 목록으로</a>
        </div>
      </div>
    </div>
  </div>
</div>

<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">관련 제품</h2>
    <div class="product-grid">{related_cards_ko(p, products)}</div>
  </div>
</section>

<section class="cta-bar">
  <div class="container">
    <h2>이 제품에 관심이 있으신가요?</h2>
    <p>공장 직거래 가격을 받아보시고, 샘플을 요청하거나 기술 사양을 문의하세요.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">지금 문의하기 &rarr;</a>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>광둥성 포춘 스톤 신소재 유한회사</h3><p>전문 플렉시블 스톤 제조사이자 건축 마감 솔루션 공급업체입니다.</p></div>
      <div class="footer-col"><h3>바로 가기</h3><a href="../products.html">제품</a><a href="../applications.html">적용 사례</a><a href="../projects.html">프로젝트</a><a href="../factory.html">공장 둘러보기</a></div>
      <div class="footer-col"><h3>자료</h3><a href="../certificates.html">인증서</a><a href="../news.html">뉴스</a><a href="../faq.html">자주 묻는 질문</a><a href="../contact.html">문의하기</a></div>
      <div class="footer-col"><h3>문의처</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; 중국 광둥성 후이저우시 보뤄현 뤄양 가도 리춘촌 샤오덩룽·다샹·신우·양거우, 516100</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 광둥성 포춘 스톤 신소재 유한회사 All Rights Reserved.</span><span>ISO 9001 &middot; CE &middot; SGS 인증</span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>WhatsApp으로 문의하세요</h3>
  <p>제품·가격·샘플에 대해 빠르게 안내해 드립니다.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">채팅 시작 &rarr;</a>
</div>

<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def page_html_ru(p, products):
    slug = slugify(p["name"])
    en_url = f"{BASE}/product/{slug}.html"
    zh_url = f"{BASE}/zh/product/{slug}.html"
    ru_url = f"{BASE}/ru/product/{slug}.html"
    ko_url = f"{BASE}/ko/product/{slug}.html"
    specs_html, _ = spec_data_ru(p.get("specs"))
    name = p.get("nameRu") or p["name"]
    desc = p.get("descriptionRu") or p.get("description", "")
    cat = p.get("categoryLabelRu") or p.get("categoryLabel", "")
    price_html = price_block_html(p, unit="м²", from_label="от")
    prod_schema = product_schema_ru(p, ru_url)
    prod_ld = (
        f'\n<script type="application/ld+json">{json.dumps(prod_schema, ensure_ascii=False, indent=2)}</script>'
        if prod_schema else ""
    )
    hot = (
        '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">Хит продаж</span>'
        if p.get("featured")
        else ""
    )
    bc_json = json.dumps(breadcrumb_schema_ru(p, ru_url), ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
        c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "zczxg9nx82");
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-QSE77ZYD3T"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-QSE77ZYD3T');
</script>
<meta name="google-site-verification" content="8xoUMX1DT2p_Zn8LnDzeKmT-OPLNSdjDuNAaibFqzPE" />
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(name)} | Гибкая каменная стеновая панель – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../../images/logo-icon.png">
<meta name="description" content="{esc(meta_desc(p, 'ru'))}">
<meta name="keywords" content="{esc(seo_keywords(p, 'ru'))}">
<link rel="canonical" href="{ru_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="zh" href="{zh_url}">
<link rel="alternate" hreflang="ru" href="{ru_url}">
<link rel="alternate" hreflang="fr" href="{BASE}/fr/product/{slug}.html">
<link rel="alternate" hreflang="es" href="{BASE}/es/product/{slug}.html">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/product/{slug}.html">
<link rel="alternate" hreflang="ko" href="{ko_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="stylesheet" href="../../css/style.css?v=31">

<meta property="og:title" content="{esc(name)} | Гибкая каменная стеновая панель – Fortune Stone">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/{p['image']}">
<meta property="og:url" content="{ru_url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="ru_RU">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(name)} | Гибкая каменная стеновая панель – Fortune Stone">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/{p['image']}">

<script type="application/ld+json">{bc_json}</script>{prod_ld}
</head>
<body>

<main class="page-main">

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
<li><a href="../">Главная</a></li>
<li><a href="../products" class="active">Продукция</a></li>
<li><a href="../certificates">Сертификаты</a></li>
<li class="has-dropdown"><a href="../projects">Проекты</a><ul class="dropdown"><li><a href="../projects">Наши проекты</a></li><li><a href="../applications">Применение</a></li></ul></li>
<li class="has-dropdown"><a href="../factory">Производство</a><ul class="dropdown"><li><a href="../about">О нас</a></li><li><a href="../factory">Наше производство</a></li></ul></li>
<li class="has-dropdown"><a href="../resources">База знаний</a><ul class="dropdown"><li><a href="../resources">База знаний</a></li><li><a href="../news">Новости</a></li><li><a href="../faq">Вопросы</a></li></ul></li>
<li><a href="../contact">Контакты</a></li>
</ul>
      <button class="mobile-toggle" aria-label="Меню"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>

<div class="section" style="padding-top:40px">
  <div class="container">
    <div class="breadcrumb"><a href="../index.html">Главная</a> / <a href="../products.html">Продукция</a> / <span>{esc(name)}</span></div>

    <div class="detail-grid">
      <div class="detail-gallery">
        <div class="detail-main-img">
          <img src="../../{esc(p['image'])}" alt="{esc(name)}" onerror="this.style.display='none'" style="width:100%;height:100%;object-fit:cover">
        </div>
      </div>
      <div class="detail-info">
        {hot}
        <h1 style="font-size:2rem;margin-bottom:8px">{esc(name)}</h1>
        <p style="color:var(--c-primary);font-weight:600;margin-bottom:16px">{esc(cat)}</p>
        <p style="color:#4A5568;font-size:1.05rem;line-height:1.8;margin-bottom:24px">{esc(desc)}</p>
        {price_html}
        <h3 style="margin-bottom:12px;font-size:1rem">Характеристики</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">Получить расчёт</a>
          <a href="../applications.html" class="btn btn-outline-dark btn-lg">Применение →</a>
          <a href="../products.html" class="btn btn-outline-dark btn-lg">&larr; Назад к продукции</a>
        </div>
      </div>
    </div>
  </div>
</div>

<section class="section section-bg">
  <div class="container">
    <h2 class="section-title text-center" style="margin-bottom:24px">Похожие продукты</h2>
    <div class="product-grid">{related_cards_ru(p, products)}</div>
  </div>
</section>

<section class="cta-bar">
  <div class="container">
    <h2>Заинтересовал этот продукт?</h2>
    <p>Получите заводские цены, запросите образцы или уточните технические характеристики.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">Связаться сейчас &rarr;</a>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>Профессиональный производитель гибкого камня и поставщик решений для архитектурных поверхностей.</p></div>
      <div class="footer-col"><h3>Быстрые ссылки</h3><a href="../products.html">Продукция</a><a href="../applications.html">Применение</a><a href="../projects.html">Проекты</a><a href="../factory.html">Экскурсия по фабрике</a></div>
      <div class="footer-col"><h3>Ресурсы</h3><a href="../certificates.html">Сертификаты</a><a href="../news.html">Новости</a><a href="../faq.html">Вопросы</a><a href="../contact.html">Контакты</a></div>
      <div class="footer-col"><h3>Контакты</h3><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. Все права защищены.</span><span>ISO 9001 &middot; CE &middot; SGS</span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>Напишите нам в WhatsApp</h3>
  <p>Быстрые ответы о продукции, ценах и образцах.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Начать чат &rarr;</a>
</div>

<script src="../../js/gsap.min.js?v=1" defer></script><script src="../../js/ScrollTrigger.min.js?v=1" defer></script><script src="../../js/lenis.min.js?v=1" defer></script><script src="../../js/main.js?v=18" defer></script>
{LIGHTBOX}
</body>
</html>
"""


def _lastmod(path):
    try:
        return datetime.fromtimestamp((ROOT / path).stat().st_mtime).strftime("%Y-%m-%d")
    except OSError:
        return ""


def sitemap_xml(products):
    slugs = [slugify(p["name"]) for p in products]
    static = [
        ("index.html", "", "weekly", "1.0"),
        ("products.html", "products.html", "weekly", "0.9"),
        ("certificates.html", "certificates.html", "monthly", "0.8"),
        ("applications.html", "applications.html", "monthly", "0.8"),
        ("projects.html", "projects.html", "monthly", "0.8"),
        ("factory.html", "factory.html", "monthly", "0.8"),
        ("news.html", "news.html", "weekly", "0.7"),
        ("faq.html", "faq.html", "monthly", "0.7"),
        ("contact.html", "contact.html", "monthly", "0.6"),
        ("about.html", "about.html", "monthly", "0.6"),
        ("privacy.html", "privacy.html", "monthly", "0.3"),
        ("ru/index.html", "ru/index.html", "weekly", "0.9"),
        ("ru/products.html", "ru/products.html", "weekly", "0.8"),
        ("ru/certificates.html", "ru/certificates.html", "monthly", "0.7"),
        ("ru/applications.html", "ru/applications.html", "monthly", "0.7"),
        ("ru/projects.html", "ru/projects.html", "monthly", "0.7"),
        ("ru/factory.html", "ru/factory.html", "monthly", "0.7"),
        ("ru/news.html", "ru/news.html", "weekly", "0.6"),
        ("ru/faq.html", "ru/faq.html", "monthly", "0.6"),
        ("ru/contact.html", "ru/contact.html", "monthly", "0.6"),
        ("ru/about.html", "ru/about.html", "monthly", "0.5"),
        ("ru/privacy.html", "ru/privacy.html", "monthly", "0.3"),
        ("zh/index.html", "zh/index.html", "weekly", "0.9"),
        ("zh/products.html", "zh/products.html", "weekly", "0.8"),
        ("zh/certificates.html", "zh/certificates.html", "monthly", "0.7"),
        ("zh/applications.html", "zh/applications.html", "monthly", "0.7"),
        ("zh/projects.html", "zh/projects.html", "monthly", "0.7"),
        ("zh/factory.html", "zh/factory.html", "monthly", "0.7"),
        ("zh/news.html", "zh/news.html", "weekly", "0.6"),
        ("zh/faq.html", "zh/faq.html", "monthly", "0.6"),
        ("zh/contact.html", "zh/contact.html", "monthly", "0.6"),
        ("zh/about.html", "zh/about.html", "monthly", "0.5"),
        ("zh/privacy.html", "zh/privacy.html", "monthly", "0.3"),
        ("ko/index.html", "ko/index.html", "weekly", "0.9"),
        ("ko/products.html", "ko/products.html", "weekly", "0.8"),
        ("ko/certificates.html", "ko/certificates.html", "monthly", "0.7"),
        ("ko/applications.html", "ko/applications.html", "monthly", "0.7"),
        ("ko/projects.html", "ko/projects.html", "monthly", "0.7"),
        ("ko/factory.html", "ko/factory.html", "monthly", "0.7"),
        ("ko/news.html", "ko/news.html", "weekly", "0.6"),
        ("ko/faq.html", "ko/faq.html", "monthly", "0.6"),
        ("ko/contact.html", "ko/contact.html", "monthly", "0.6"),
        ("ko/about.html", "ko/about.html", "monthly", "0.5"),
        ("ko/privacy.html", "ko/privacy.html", "monthly", "0.3"),
        ("fr/index.html", "fr/index.html", "weekly", "0.9"),
        ("fr/products.html", "fr/products.html", "weekly", "0.8"),
        ("fr/certificates.html", "fr/certificates.html", "monthly", "0.7"),
        ("fr/applications.html", "fr/applications.html", "monthly", "0.7"),
        ("fr/projects.html", "fr/projects.html", "monthly", "0.7"),
        ("fr/factory.html", "fr/factory.html", "monthly", "0.7"),
        ("fr/news.html", "fr/news.html", "weekly", "0.6"),
        ("fr/faq.html", "fr/faq.html", "monthly", "0.6"),
        ("fr/contact.html", "fr/contact.html", "monthly", "0.6"),
        ("fr/about.html", "fr/about.html", "monthly", "0.5"),
        ("fr/privacy.html", "fr/privacy.html", "monthly", "0.3"),
        ("es/index.html", "es/index.html", "weekly", "0.9"),
        ("es/products.html", "es/products.html", "weekly", "0.8"),
        ("es/certificates.html", "es/certificates.html", "monthly", "0.7"),
        ("es/applications.html", "es/applications.html", "monthly", "0.7"),
        ("es/projects.html", "es/projects.html", "monthly", "0.7"),
        ("es/factory.html", "es/factory.html", "monthly", "0.7"),
        ("es/news.html", "es/news.html", "weekly", "0.6"),
        ("es/faq.html", "es/faq.html", "monthly", "0.6"),
        ("es/contact.html", "es/contact.html", "monthly", "0.6"),
        ("es/about.html", "es/about.html", "monthly", "0.5"),
        ("es/privacy.html", "es/privacy.html", "monthly", "0.3"),
        ("ar/index.html", "ar/index.html", "weekly", "0.9"),
        ("ar/products.html", "ar/products.html", "weekly", "0.8"),
        ("ar/certificates.html", "ar/certificates.html", "monthly", "0.7"),
        ("ar/applications.html", "ar/applications.html", "monthly", "0.7"),
        ("ar/projects.html", "ar/projects.html", "monthly", "0.7"),
        ("ar/factory.html", "ar/factory.html", "monthly", "0.7"),
        ("ar/news.html", "ar/news.html", "weekly", "0.6"),
        ("ar/faq.html", "ar/faq.html", "monthly", "0.6"),
        ("ar/contact.html", "ar/contact.html", "monthly", "0.6"),
        ("ar/about.html", "ar/about.html", "monthly", "0.5"),
        ("ar/privacy.html", "ar/privacy.html", "monthly", "0.3"),
    ]
    urls = []
    for file, path, freq, prio in static:
        loc = BASE + "/" + path if path else BASE + "/"
        lm = _lastmod(file)
        lm_tag = f"<lastmod>{lm}</lastmod>" if lm else ""
        urls.append(f"  <url><loc>{loc}</loc>{lm_tag}<changefreq>{freq}</changefreq><priority>{prio}</priority></url>")
    prod_lm = _lastmod("data/products.json")
    prod_tag = f"<lastmod>{prod_lm}</lastmod>" if prod_lm else ""
    for slug in slugs:
        loc = f"{BASE}/product/{slug}.html"
        urls.append(f"  <url><loc>{loc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.6</priority></url>")
        zloc = f"{BASE}/zh/product/{slug}.html"
        urls.append(f"  <url><loc>{zloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
        rloc = f"{BASE}/ru/product/{slug}.html"
        urls.append(f"  <url><loc>{rloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
        kloc = f"{BASE}/ko/product/{slug}.html"
        urls.append(f"  <url><loc>{kloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
        frloc = f"{BASE}/fr/product/{slug}.html"
        urls.append(f"  <url><loc>{frloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
        esloc = f"{BASE}/es/product/{slug}.html"
        urls.append(f"  <url><loc>{esloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
        arloc = f"{BASE}/ar/product/{slug}.html"
        urls.append(f"  <url><loc>{arloc}</loc>{prod_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>")
    news_lm = _lastmod("news/news-list.json")
    news_tag = f"<lastmod>{news_lm}</lastmod>" if news_lm else ""
    try:
        news_list = json.loads((ROOT / "news" / "news-list.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        news_list = []
    for n in news_list:
        loc = f"{BASE}/news/{n.get('id', '')}.html"
        urls.append(f'  <url><loc>{loc}</loc>{news_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>')
    # resources (知库) hub + categories + articles
    try:
        res_data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        res_data = {"categories": [], "articles": []}
    res_lm = _lastmod("data/resources.json")
    res_tag = f"<lastmod>{res_lm}</lastmod>" if res_lm else ""
    for lang_dir in ("", "zh/", "ru/", "ko/", "fr/", "es/", "ar/"):
        urls.append(f'  <url><loc>{BASE}/{lang_dir}resources.html</loc>{res_tag}<changefreq>weekly</changefreq><priority>0.6</priority></url>')
    for c in res_data.get("categories", []):
        urls.append(f'  <url><loc>{BASE}/resources/{c["id"]}.html</loc>{res_tag}<changefreq>weekly</changefreq><priority>0.6</priority></url>')
    from datetime import date as _dt
    _today = _dt.today().isoformat()
    _pub = [a for a in res_data.get("articles", []) if a.get("date", "9999") <= _today]
    for a in _pub:
        urls.append(f'  <url><loc>{BASE}/resources/{a["id"]}.html</loc>{res_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>')
    # subcategory pages
    _subs = {}
    for a in _pub:
        k = (a.get("category"), a.get("subcategory"))
        if k[0] and k[1]:
            _subs[k] = _subs.get(k, 0) + 1
    for (cat, sub) in _subs:
        urls.append(f'  <url><loc>{BASE}/resources/{cat}/{sub}.html</loc>{res_tag}<changefreq>weekly</changefreq><priority>0.5</priority></url>')
    # tag pages
    _tags = set()
    for a in _pub:
        for tg in a.get("tags", []):
            _tags.add(tg)
    for tg in sorted(_tags):
        urls.append(f'  <url><loc>{BASE}/resources/tag/{tg}.html</loc>{res_tag}<changefreq>weekly</changefreq><priority>0.4</priority></url>')
    # author page
    urls.append(f'  <url><loc>{BASE}/author/jayson-lai.html</loc>{res_tag}<changefreq>monthly</changefreq><priority>0.5</priority></url>')
    for f in ("llms.txt", "llms-full.txt"):
        lm = _lastmod(f)
        lm_tag = f"<lastmod>{lm}</lastmod>" if lm else ""
        urls.append(f'  <url><loc>{BASE}/{f}</loc>{lm_tag}<changefreq>weekly</changefreq><priority>0.3</priority></url>')
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"


# ─────────────────────────────────────────────────────────────
# Listing pages (index.html / products.html) static rendering
# Replaces the client-side fetch() rendering so crawlers/AI see
# real <a href> URLs instead of `${slugify(p.name)}` template literals.
# ─────────────────────────────────────────────────────────────

LISTING_LANGS = {
    "en": {"img_prefix": "", "suffix": "", "unit": "m²", "view": "View Details",
           "read_more": "Read More", "tab_all": "All Series", "tab_star": "Bestseller",
           "tab_travertine": "Travertine", "tab_texture": "Texture Collection",
           "schema_name": "Flexible Stone Products", "heading_all": "All {n} Products",
           "products_url": BASE + "/products.html", "product_url_prefix": "/product/"},
    "zh": {"img_prefix": "../", "suffix": "Zh", "unit": "㎡", "view": "查看详情",
           "read_more": "阅读更多", "tab_all": "全部系列", "tab_star": "热销",
           "tab_travertine": "洞石", "tab_texture": "纹理合集",
           "schema_name": "软瓷产品", "heading_all": "全部 {n} 款产品",
           "products_url": BASE + "/zh/products.html", "product_url_prefix": "/zh/product/"},
    "ru": {"img_prefix": "../", "suffix": "Ru", "unit": "м²", "view": "Подробнее",
           "read_more": "Читать далее", "tab_all": "Все серии", "tab_star": "Хиты продаж",
           "tab_travertine": "Травертин", "tab_texture": "Коллекция текстур",
           "schema_name": "Продукция гибкого камня", "heading_all": "Все {n} продуктов",
           "products_url": BASE + "/ru/products.html", "product_url_prefix": "/ru/product/"},
    "ko": {"img_prefix": "../", "suffix": "Ko", "unit": "㎡", "view": "자세히 보기",
           "read_more": "더 읽기", "tab_all": "전체 시리즈", "tab_star": "인기",
           "tab_travertine": "트래버틴", "tab_texture": "텍스처 컬렉션",
           "schema_name": "플렉시블 스톤 제품", "heading_all": "전체 {n}개 제품",
           "products_url": BASE + "/ko/products.html", "product_url_prefix": "/ko/product/"},
    "fr": {"img_prefix": "../", "suffix": "Fr", "unit": "m²", "view": "Voir détails",
           "read_more": "Lire la suite", "tab_all": "Toutes les séries", "tab_star": "Meilleures ventes",
           "tab_travertine": "Travertin", "tab_texture": "Collection Textures",
           "schema_name": "Produits pierre flexible", "heading_all": "Les {n} produits",
           "products_url": BASE + "/fr/products.html", "product_url_prefix": "/fr/product/"},
    "es": {"img_prefix": "../", "suffix": "Es", "unit": "m²", "view": "Ver detalles",
           "read_more": "Leer más", "tab_all": "Todas las series", "tab_star": "Más vendidos",
           "tab_travertine": "Travertino", "tab_texture": "Colección Texturas",
           "schema_name": "Productos de piedra flexible", "heading_all": "Los {n} productos",
           "products_url": BASE + "/es/products.html", "product_url_prefix": "/es/product/"},
    "ar": {"img_prefix": "../", "suffix": "Ar", "unit": "م²", "view": "عرض التفاصيل",
           "read_more": "اقرأ المزيد", "tab_all": "كل السلاسل", "tab_star": "الأكثر مبيعًا",
           "tab_travertine": "ترافرتين", "tab_texture": "مجموعة الخامات",
           "schema_name": "منتجات الحجر المرن", "heading_all": "كل المنتجات ({n})",
           "products_url": BASE + "/ar/products.html", "product_url_prefix": "/ar/product/"},
}


def _loc(p, field, lang):
    """Localized field with fallback to the English base field."""
    suffix = LISTING_LANGS[lang]["suffix"]
    if suffix:
        return p.get(field + suffix) or p.get(field, "") or ""
    return p.get(field, "") or ""


def _min_price(p):
    vals = [price for (_size, price) in product_prices(p)]
    return min(vals) if vals else None


def _price_tag(p, unit):
    # Price is intentionally hidden from customers (kept only in JSON-LD + llms.txt for AI/crawlers).
    return ""


def _product_card(p, lang, with_hot):
    cfg = LISTING_LANGS[lang]
    slug = slugify(p.get("name", ""))
    name = _loc(p, "name", lang)
    desc = _loc(p, "description", lang)
    image = p.get("image") or ""
    img_base = image.split("/")[-1] if image else ""
    featured = "true" if p.get("featured") else "false"
    hot = '<span class="hot-tag">HOT</span>' if (with_hot and p.get("featured")) else ""
    price = _price_tag(p, cfg["unit"])
    return (
        f'<a href="product/{slug}.html" class="product-card" data-category="{esc(p.get("category", ""))}" data-featured="{featured}">'
        f'<div class="product-img">'
        f'<img src="{cfg["img_prefix"]}{esc(image)}" alt="{esc(name)}" loading="lazy" decoding="async" '
        f'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\'" '
        f'style="width:100%;height:100%;object-fit:cover">'
        f'<span class="product-img-name" style="display:none">{esc(img_base)}</span>'
        f'{hot}{price}'
        f'</div>'
        f'<div class="product-info">'
        f'<h3>{esc(name)}</h3>'
        f'<p>{esc(desc)}</p>'
        f'<div class="product-actions">'
        f'<span class="btn btn-outline-dark btn-sm">{esc(cfg["view"])} →</span>'
        f'</div>'
        f'</div>'
        f'</a>'
    )


def _fill_marker(text, marker, content):
    """Replace the content between <!--{marker}-START--> and <!--{marker}-END-->."""
    start = f"<!--{marker}-START-->"
    end = f"<!--{marker}-END-->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise SystemExit(f"Marker '{marker}' not found (expected {start} ... {end})")
    return pattern.sub(lambda _m: start + content + end, text, count=1)


def _itemlist_schema(products, lang):
    cfg = LISTING_LANGS[lang]
    items = []
    for i, p in enumerate(products):
        slug = slugify(p.get("name", ""))
        item = {
            "@type": "Product",
            "@id": BASE + cfg["product_url_prefix"] + slug + ".html",
            "name": _loc(p, "name", lang),
            "description": _loc(p, "description", lang),
            "image": BASE + "/" + (p.get("image") or ""),
            "category": _loc(p, "categoryLabel", lang),
        }
        prices = product_prices(p)
        if prices:
            nums = [x[1] for x in prices]
            item["offers"] = {
                "@type": "AggregateOffer",
                "priceCurrency": "USD",
                "lowPrice": f"{min(nums):.2f}",
                "highPrice": f"{max(nums):.2f}",
                "offerCount": len(prices),
                "availability": "https://schema.org/InStock",
            }
        items.append({
            "@type": "ListItem",
            "position": i + 1,
            "url": BASE + cfg["product_url_prefix"] + slug + ".html",
            "item": item,
        })
    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": cfg["schema_name"],
        "url": cfg["products_url"],
        "numberOfItems": len(products),
        "itemListElement": items,
    }
    return json.dumps(schema, ensure_ascii=False, indent=2)


def _replace_schema_block(text, json_str):
    pattern = re.compile(
        r'<script type="application/ld\+json" id="productlist-schema">.*?</script>',
        re.DOTALL,
    )
    repl = f'<script type="application/ld+json" id="productlist-schema">\n{json_str}\n</script>'
    return pattern.sub(repl, text, count=1)


CAT_TABS = {
    "en": {"limestone": "Limestone", "litchi": "Litchi", "slate": "Slate",
           "wood": "Wood", "brick": "Brick"},
    "zh": {"limestone": "莱姆石", "litchi": "荔枝面", "slate": "板岩",
           "wood": "木纹", "brick": "砖纹"},
    "ru": {"limestone": "Известняк", "litchi": "Личи", "slate": "Сланец",
           "wood": "Дерево", "brick": "Кирпич"},
    "ko": {"limestone": "라임스톤", "litchi": "리치", "slate": "슬레이트",
           "wood": "우드", "brick": "브릭"},
    "fr": {"limestone": "Calcaire", "litchi": "Litchi", "slate": "Ardoise",
           "wood": "Bois", "brick": "Brique"},
    "es": {"limestone": "Caliza", "litchi": "Lichi", "slate": "Pizarra",
           "wood": "Madera", "brick": "Ladrillo"},
    "ar": {"limestone": "حجر جيري", "litchi": "ليتشي", "slate": "أردواز",
           "wood": "خشب", "brick": "طوب"},
}


def _filter_tabs(products, lang):
    cfg = LISTING_LANGS[lang]
    labels = CAT_TABS[lang]
    n_star = sum(1 for p in products if p.get("featured"))
    counts = {}
    for p in products:
        counts[p.get("category")] = counts.get(p.get("category"), 0) + 1
    tabs = [
        ('<button class="filter-tab active" data-filter="all">{}</button>'.format(cfg["tab_all"])),
        ('<button class="filter-tab" data-filter="star">{} ({})</button>'.format(cfg["tab_star"], n_star)),
        ('<button class="filter-tab" data-filter="travertine">{} ({})</button>'.format(cfg["tab_travertine"], counts.get("travertine", 0))),
        ('<button class="filter-tab" data-filter="texture">{} ({})</button>'.format(cfg["tab_texture"], counts.get("texture", 0))),
    ]
    for cat in ("limestone", "litchi", "slate", "wood", "brick"):
        if counts.get(cat):
            tabs.append('<button class="filter-tab" data-filter="{c}">{l} ({n})</button>'.format(
                c=cat, l=labels[cat], n=counts[cat]))
    return "\n".join(tabs)


def render_listing_pages(products):
    """Static-render product cards + ItemList schema into index/products listing pages."""
    featured = [p for p in products if p.get("featured")]
    for lang in LISTING_LANGS:
        rel_dir = "" if lang == "en" else lang
        index_path = ROOT / rel_dir / "index.html"
        products_path = ROOT / rel_dir / "products.html"

        idx_text = index_path.read_text(encoding="utf-8")
        idx_text = _fill_marker(idx_text, "HOT", "".join(_product_card(p, lang, with_hot=False) for p in featured[:8]))
        index_path.write_text(idx_text, encoding="utf-8")

        pr_text = products_path.read_text(encoding="utf-8")
        pr_text = _fill_marker(pr_text, "HOT", "".join(_product_card(p, lang, with_hot=True) for p in featured))
        pr_text = _fill_marker(pr_text, "ALL", "".join(_product_card(p, lang, with_hot=True) for p in products))
        pr_text = _replace_schema_block(pr_text, _itemlist_schema(products, lang))
        pr_text = _fill_marker(pr_text, "TABS", _filter_tabs(products, lang))
        pr_text = _fill_marker(pr_text, "HEADING", LISTING_LANGS[lang]["heading_all"].format(n=len(products)))
        products_path.write_text(pr_text, encoding="utf-8")


def main():
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "product"
    out_dir.mkdir(exist_ok=True)
    zh_dir = ROOT / "zh" / "product"
    zh_dir.mkdir(parents=True, exist_ok=True)
    ru_dir = ROOT / "ru" / "product"
    ru_dir.mkdir(parents=True, exist_ok=True)
    ko_dir = ROOT / "ko" / "product"
    ko_dir.mkdir(parents=True, exist_ok=True)
    fr_dir = ROOT / "fr" / "product"
    fr_dir.mkdir(parents=True, exist_ok=True)
    es_dir = ROOT / "es" / "product"
    es_dir.mkdir(parents=True, exist_ok=True)
    ar_dir = ROOT / "ar" / "product"
    ar_dir.mkdir(parents=True, exist_ok=True)

    seen = {}
    for p in products:
        slug = slugify(p["name"])
        if slug in seen:
            raise SystemExit(f"Duplicate slug '{slug}' for {seen[slug]} and {p['name']}")
        seen[slug] = p["name"]
        (out_dir / f"{slug}.html").write_text(page_html(p, products), encoding="utf-8")
        (zh_dir / f"{slug}.html").write_text(page_html_zh(p, products), encoding="utf-8")
        (ru_dir / f"{slug}.html").write_text(page_html_ru(p, products), encoding="utf-8")
        (ko_dir / f"{slug}.html").write_text(page_html_ko(p, products), encoding="utf-8")
        (fr_dir / f"{slug}.html").write_text(page_html_fr(p, products), encoding="utf-8")
        (es_dir / f"{slug}.html").write_text(page_html_es(p, products), encoding="utf-8")
        (ar_dir / f"{slug}.html").write_text(page_html_ar(p, products), encoding="utf-8")

    (ROOT / "sitemap.xml").write_text(sitemap_xml(products), encoding="utf-8")
    render_listing_pages(products)

    print(f"Generated {len(products)} product pages in product/, zh/product/, ru/product/, ko/product/, fr/product/, es/product/ and ar/product/")
    print(f"Regenerated sitemap.xml ({len(products)} product URLs + zh + ru + ko)")
    print(f"Static-rendered product cards into index.html + products.html (en/zh/ru/ko)")


if __name__ == "__main__":
    main()
