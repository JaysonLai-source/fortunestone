#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate static product pages from data/products.json.

Run:  py generate_products.py
Output: product/{slug}.html for every product, plus a regenerated sitemap.xml.
"""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
BASE = "https://www.fortuneflexiblestone.com"
ORG_ID = BASE + "/#organization"

SPEC_LABELS = {
    "size": "Size",
    "thickness": "Thickness",
    "weight": "Weight",
    "fireRating": "Fire Rating",
    "color": "Color",
    "finish": "Finish",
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


def product_schema(p, url):
    _, props = spec_data(p.get("specs"))
    return {
        "@context": "https://schema.org",
        "@type": "Product",
        "@id": url,
        "name": p["name"],
        "description": p.get("description", ""),
        "url": url,
        "mainEntityOfPage": url,
        "sku": p["name"],
        "image": [BASE + "/" + p["image"]],
        "category": p.get("categoryLabel", ""),
        "brand": {"@type": "Brand", "name": "Fortune Stone"},
        "material": "Flexible stone (MCM)",
        "manufacturer": {"@id": ORG_ID},
        "countryOfOrigin": "CN",
        "itemCondition": "https://schema.org/NewCondition",
        "additionalProperty": props,
    }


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


def related_cards(p, products):
    same = [x for x in products if x.get("category") == p.get("category") and x["id"] != p["id"]]
    cards = []
    for r in same[:4]:
        rs = slugify(r["name"])
        cards.append(
            f'<a href="{rs}.html" class="product-card">'
            f'<div class="product-img"><img src="../{esc(r["image"])}" alt="{esc(r["name"])}" '
            f'loading="lazy" decoding="async" style="width:100%;height:100%;object-fit:cover"></div>'
            f'<div class="product-info"><h3>{esc(r["name"])}</h3><p>{esc(r.get("description", ""))}</p>'
            f'<div class="product-actions"><span class="btn btn-outline-dark btn-sm">View Details &rarr;</span></div></div></a>'
        )
    if not cards:
        return '<div style="padding:20px;color:#9CA3AF;text-align:center;grid-column:1/-1">See the full catalog for more options.</div>'
    return "".join(cards)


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
    hot = (
        '<span class="hot-tag" style="display:inline-block;margin-bottom:8px">HOT PRODUCT</span>'
        if p.get("featured")
        else ""
    )
    ps_json = json.dumps(product_schema(p, url), ensure_ascii=False, indent=2)
    bc_json = json.dumps(breadcrumb_schema(p, url), ensure_ascii=False, indent=2)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{esc(p['name'])} | Flexible Stone Wall Panel – Fortune Stone</title>
<link rel="icon" type="image/x-icon" href="../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../images/logo-icon.png">
<meta name="description" content="{esc(p.get('description', ''))}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="stylesheet" href="../css/style.css?v=5">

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

<script type="application/ld+json">{ps_json}</script>
<script type="application/ld+json">{bc_json}</script>
</head>
<body>

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../images/logo-icon.png" alt="" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
        <li><a href="../index.html">Home</a></li>
        <li><a href="../products.html" class="active">Products</a></li>
        <li><a href="../certificates.html">Certificates</a></li>
        <li><a href="../applications.html">Applications</a></li>
        <li><a href="../projects.html">Projects</a></li>
        <li><a href="../factory.html">Factory</a></li>
        <li><a href="../news.html">News</a></li>
        <li><a href="../faq.html">FAQ</a></li>
        <li><a href="../contact.html">Contact</a></li>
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
        <h3 style="margin-bottom:12px;font-size:1rem">Specifications</h3>
        <div class="detail-specs">{specs_html}</div>
        <div style="display:flex;gap:12px;margin-top:24px;flex-wrap:wrap">
          <a href="../contact.html" class="btn btn-primary btn-lg">Get Quote</a>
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

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h4>Guangdong Fortune Stone New Materials Co., Ltd</h4><p>Professional flexible stone manufacturer & architectural surface solution provider.</p></div>
      <div class="footer-col"><h4>Quick Links</h4><a href="../products.html">Products</a><a href="../applications.html">Applications</a><a href="../projects.html">Projects</a><a href="../factory.html">Factory Tour</a></div>
      <div class="footer-col"><h4>Resources</h4><a href="../certificates.html">Certificates</a><a href="../news.html">News</a><a href="../faq.html">FAQ</a><a href="../contact.html">Contact</a></div>
      <div class="footer-col"><h4>Contact</h4><p>&#x1F4E7; jaysonlai@fortuneflexiblestone.com<br>&#x1F4F1; +86 13927320985<br>&#x1F3ED; Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China</p><p style="margin-top:4px"><a href="https://gdfortunestone.en.alibaba.com/?spm=a2700.shop_cp.88.10.67014dd997QH3b" target="_blank" rel="noopener" style="color:inherit">Alibaba International Store &rarr;</a></p></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Materials Co., Ltd. All rights reserved.</span><span>ISO 9001 &middot; CE &middot; SGS Certified</span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h4>Chat with us on WhatsApp</h4>
  <p>Get quick answers about products, pricing, and samples.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Start Chat &rarr;</a>
</div>

<script src="../js/main.js?v=3" defer></script>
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
        ("ru/index.html", "ru/index.html", "weekly", "0.9"),
        ("ru/products.html", "ru/products.html", "weekly", "0.8"),
        ("ru/factory.html", "ru/factory.html", "monthly", "0.7"),
        ("ru/contact.html", "ru/contact.html", "monthly", "0.6"),
        ("zh/index.html", "zh/index.html", "weekly", "0.9"),
        ("zh/products.html", "zh/products.html", "weekly", "0.8"),
        ("zh/factory.html", "zh/factory.html", "monthly", "0.7"),
        ("zh/contact.html", "zh/contact.html", "monthly", "0.6"),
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
    for f in ("llms.txt", "llms-full.txt"):
        lm = _lastmod(f)
        lm_tag = f"<lastmod>{lm}</lastmod>" if lm else ""
        urls.append(f'  <url><loc>{BASE}/{f}</loc>{lm_tag}<changefreq>weekly</changefreq><priority>0.3</priority></url>')
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"


def main():
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "product"
    out_dir.mkdir(exist_ok=True)

    seen = {}
    for p in products:
        slug = slugify(p["name"])
        if slug in seen:
            raise SystemExit(f"Duplicate slug '{slug}' for {seen[slug]} and {p['name']}")
        seen[slug] = p["name"]
        (out_dir / f"{slug}.html").write_text(page_html(p, products), encoding="utf-8")

    (ROOT / "sitemap.xml").write_text(sitemap_xml(products), encoding="utf-8")

    print(f"Generated {len(products)} product pages in product/")
    print(f"Regenerated sitemap.xml ({len(products)} product URLs)")


if __name__ == "__main__":
    main()
