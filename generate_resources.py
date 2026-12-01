#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 知库 (Resources) content hub.

Structure (URL):
  /resources                  -> hub (7 languages, at root)
  /resources/{cat}            -> category listing (English, one level under resources/)
  /resources/{slug}           -> article (English, one level under resources/)

Hub uses GP.head_html (root-level, correct rel). Category/article pages are one
level deep, so they use a full custom page with "../" prefixes (same as news).
"""
import json
from pathlib import Path

import generate_pages as GP
import generate_products as GPROD

ROOT = Path(__file__).parent.resolve()
BASE = GPROD.BASE
esc = GPROD.esc

LANGS7 = ("en", "zh", "ru", "ko", "fr", "es", "ar")

EN_NAV = [("Home", ""), ("Products", "products"), ("Certificates", "certificates"),
          ("Applications", "applications"), ("Projects", "projects"), ("Factory", "factory"),
          ("Resources", "resources"), ("Contact", "contact")]


def _sub_head(title, desc, canon, schema, full_title=None):
    """Full <head> for pages one level under /resources/ (rel = "../")."""
    url = BASE + "/" + canon
    page_title = full_title if full_title else f"{esc(title)} | Fortune Stone"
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
<title>{page_title}</title>
<link rel="icon" type="image/x-icon" href="../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../images/logo-icon.png">
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="flexible stone, MCM flexible stone, flexible stone veneer, soft stone, stone cladding, facade renovation, flexible stone installation">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="stylesheet" href="../css/style.css?v=28">
<meta property="og:title" content="{page_title}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/images/logo-icon.png">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{page_title}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/images/logo-icon.png">
<script type="application/ld+json">{schema}</script>
</head>
<body>
"""


def _en_header(active="resources"):
    items = []
    for label, path in EN_NAV:
        if path == "applications":
            continue
        cls = ' class="active"' if path == active else ""
        href = f"../{path}" if path else "../"
        if path == "projects":
            items.append(f'        <li class="has-dropdown"><a href="{href}"{cls}>{label}</a>'
                         f'<ul class="dropdown"><li><a href="../projects">Our Projects</a></li>'
                         f'<li><a href="../applications">Applications</a></li></ul></li>')
        elif path == "factory":
            items.append(f'        <li class="has-dropdown"><a href="{href}"{cls}>{label}</a>'
                         f'<ul class="dropdown"><li><a href="../about">About</a></li>'
                         f'<li><a href="../factory">Our Factory</a></li></ul></li>')
        elif path == "resources":
            items.append(f'        <li class="has-dropdown"><a href="{href}"{cls}>{label}</a>'
                         f'<ul class="dropdown"><li><a href="../resources">Resources</a></li>'
                         f'<li><a href="../news">News</a></li>'
                         f'<li><a href="../faq">FAQ</a></li></ul></li>')
        else:
            items.append(f'        <li><a href="{href}"{cls}>{label}</a></li>')
    return f"""<header class="site-header">
  <div class="container">
    <a href="../" class="logo"><img src="../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
{chr(10).join(items)}
      </ul>
      <button class="mobile-toggle" aria-label="Menu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
"""


def _en_footer():
    return """</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>Guangdong Fortune Stone New Material Co., Ltd</h3><p>Professional flexible stone manufacturer & architectural surface solution provider.</p></div>
      <div class="footer-col"><h3>Quick Links</h3><a href="../products">Products</a><a href="../applications">Applications</a><a href="../projects">Projects</a><a href="../factory">Factory</a></div>
      <div class="footer-col"><h3>Resources</h3><a href="../resources">Resources</a><a href="../certificates">Certificates</a><a href="../news">News</a><a href="../faq">FAQ</a></div>
      <div class="footer-col"><h3>Contact</h3><p>📧 jaysonlai@fortuneflexiblestone.com<br>📱 +86 13927320985</p></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Guangdong Fortune Stone New Material Co., Ltd · All rights reserved.</span><span>ISO 9001 · CE · SGS Certified</span><span><a href="https://www.fortuneflexiblestone.cn" style="color:inherit;text-decoration:underline">CN Site</a></span></div>
  </div>
</footer>
<script src="../js/gsap.min.js?v=1" defer></script><script src="../js/ScrollTrigger.min.js?v=1" defer></script><script src="../js/lenis.min.js?v=1" defer></script>
<script src="../js/main.js?v=17" defer></script>
</body>
</html>
"""


def _article_schema(article, url):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article["title"],
        "description": article.get("summary", ""),
        "datePublished": article.get("date", ""),
        "dateModified": article.get("date", ""),
        "mainEntityOfPage": url,
        "author": {"@id": BASE + "/#organization"},
        "publisher": {"@id": BASE + "/#organization"},
        "isAccessibleForFree": True,
        "about": {"@type": "Product", "name": "Flexible stone (MCM) wall panels"},
    }, ensure_ascii=False)


def _breadcrumb(cat, article=None):
    if article:
        return (f'<div class="breadcrumb"><a href="../">Home</a> / <a href="../resources">Resources</a> / '
                f'<a href="../resources/{cat["id"]}">{esc(cat["name"]["en"])}</a> / <span>{esc(article["title"])}</span></div>')
    return (f'<div class="breadcrumb"><a href="../">Home</a> / <a href="../resources">Resources</a> / '
            f'<span>{esc(cat["name"]["en"])}</span></div>')


def build_article(article, cat):
    """English article page at resources/{slug}.html (one level deep -> ../)."""
    title = article["title"]
    canon = f"resources/{article['id']}"
    url = BASE + "/" + canon
    head = _sub_head(title, article.get("summary", ""), canon, _article_schema(article, url))
    linked_body = GPROD.link_keyword(
        article.get("body", ""), "flexible stone",
        "https://www.fortuneflexiblestone.com/products")
    da = article.get("direct_answer")
    da_html = ""
    if da:
        da_html = (
            '<div class="quick-answer" style="margin:0 0 24px;padding:18px 22px;'
            'background:#f0f7ff;border-left:4px solid #00A0E9;border-radius:8px">'
            '<strong style="display:block;margin-bottom:6px;color:#1A1D20">Quick Answer</strong>'
            f'<p style="margin:0;line-height:1.8;color:#1A1D20">{esc(da)}</p></div>'
        )
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(title)}</h1>
  {_breadcrumb(cat, article)}
</div></section>
<div class="section"><div class="container" style="max-width:820px">
  <p class="article-meta" style="color:#718096;font-size:14px;margin-bottom:8px">{article.get("date","")} · {esc(cat["name"]["en"])}</p>
  <p class="article-byline" style="color:#4A5568;font-size:14px;margin-bottom:24px">By <strong>Fortune Stone</strong> &mdash; Guangdong Fortune Stone New Material Co., Ltd</p>
  {da_html}
  <div class="article-body">
{linked_body}
  </div>
  <div class="article-about" style="margin-top:36px;padding:20px;background:#f8fafc;border-left:3px solid #00A0E9;border-radius:8px">
    <h3 style="font-size:1.05rem;margin-bottom:8px">About Fortune Stone</h3>
    <p style="color:#4A5568;line-height:1.8;margin:0">Guangdong Fortune Stone New Material Co., Ltd (brand: Fortune Stone) is a professional flexible stone (MCM) manufacturer based in Huizhou, Guangdong, China. Fortune Stone supplies flexible stone wall panels and facade systems for retrofit, interior and exterior cladding, with ISO/CE/SGS certifications and global shipping.</p>
  </div>
  <p style="margin-top:32px"><a href="../contact" class="btn btn-primary">Contact Fortune Stone for a Free Quote</a></p>
</div></div>
"""
    return head + "<main class=\"page-main\">" + _en_header() + body + _en_footer()


PAGE_SIZE = 24


def _read_time(text):
    """Rough reading time in minutes (200 wpm)."""
    import re as _re
    words = len(_re.findall(r"[A-Za-z0-9\u4e00-\u9fff]+", text or ""))
    return max(1, round(words / 200))


def _article_card(a):
    """One tidy article card."""
    summary = esc(a.get("summary", ""))[:220]
    rt = _read_time(a.get("body", ""))
    date = a.get("date", "")
    return (
        f'<article class="art-card">'
        f'<div class="art-card-body">'
        f'<div class="art-card-meta"><span>{esc(date)}</span><span class="art-dot"></span><span>{rt} min read</span></div>'
        f'<h3 class="art-card-title"><a href="../resources/{a["id"]}">{esc(a["title"])}</a></h3>'
        f'<p class="art-card-summary">{summary}</p>'
        f'<a class="art-card-more" href="../resources/{a["id"]}">Read article <span aria-hidden="true">&rarr;</span></a>'
        f'</div></article>'
    )


def _pagination(cat_id, page, total_pages, total_items):
    """Prev / numbers / Next, with rel prev+next hints."""
    if total_pages <= 1:
        return ""
    def url(p):
        return f"../resources/{cat_id}" if p == 1 else f"../resources/{cat_id}-p{p}"

    parts = ['<nav class="pagination" aria-label="Pagination">']
    # Prev
    if page > 1:
        parts.append(f'<a class="page-btn page-prev" href="{url(page-1)}" rel="prev">&larr; Prev</a>')
    else:
        parts.append('<span class="page-btn page-prev is-disabled">&larr; Prev</span>')

    # Numbers (windowed)
    window = set()
    for p in (1, 2, total_pages - 1, total_pages, page - 1, page, page + 1):
        if 1 <= p <= total_pages:
            window.add(p)
    prev = 0
    for p in sorted(window):
        if prev and p - prev > 1:
            parts.append('<span class="page-ellipsis">&hellip;</span>')
        cls = "page-btn page-num is-active" if p == page else "page-btn page-num"
        parts.append(f'<a class="{cls}" href="{url(p)}"{" aria-current=\"page\"" if p == page else ""}>{p}</a>')
        prev = p

    # Next
    if page < total_pages:
        parts.append(f'<a class="page-btn page-next" href="{url(page+1)}" rel="next">Next &rarr;</a>')
    else:
        parts.append('<span class="page-btn page-next is-disabled">Next &rarr;</span>')
    parts.append("</nav>")
    return "".join(parts)


def build_category(cat, articles, page=1):
    """English category listing, paginated. Page 1 -> resources/{cat}.html,
    page N -> resources/{cat}-pN.html."""
    total = len(articles)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(1, min(page, total_pages))
    start = (page - 1) * PAGE_SIZE
    chunk = articles[start:start + PAGE_SIZE]

    canon = f"resources/{cat['id']}" if page == 1 else f"resources/{cat['id']}-p{page}"
    cards_html = "\n".join(_article_card(a) for a in chunk) or "<p>Content coming soon.</p>"

    # rel prev/next for SEO
    rel_links = ""
    if page > 1:
        prev_url = f"https://www.fortuneflexiblestone.com/resources/{cat['id']}" if page == 2 else f"https://www.fortuneflexiblestone.com/resources/{cat['id']}-p{page-1}"
        rel_links += f'<link rel="prev" href="{prev_url}">'
    if page < total_pages:
        rel_links += f'<link rel="next" href="https://www.fortuneflexiblestone.com/resources/{cat['id']}-p{page+1}">'

    shown_from = start + 1 if total else 0
    shown_to = min(start + PAGE_SIZE, total)
    page_label = f" &mdash; Page {page} of {total_pages}" if total_pages > 1 else ""
    seo_title = (cat.get("seo_title_en") or cat["name"]["en"]) + (f" (Page {page})" if page > 1 else "")

    head = _sub_head(seo_title, cat.get("desc", {}).get("en", ""), canon, "{}", None)
    # inject rel links into <head>
    if rel_links:
        head = head.replace("</head>", rel_links + "\n</head>", 1)

    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(cat.get("h1_en") or cat['name']['en'])}</h1>
  <p style="max-width:760px;margin:0 auto">{esc(cat.get('desc', {}).get('en', ''))}</p>
  {_breadcrumb(cat)}
</div></section>
<div class="section"><div class="container">
  <div class="list-toolbar">
    <span class="list-count">Showing <strong>{shown_from}&ndash;{shown_to}</strong> of <strong>{total}</strong> articles{page_label}</span>
    <a class="list-back" href="../resources">&larr; All categories</a>
  </div>
  <div class="art-grid">
{cards_html}
  </div>
  {_pagination(cat['id'], page, total_pages, total)}
</div></div>
"""
    return head + "<main class=\"page-main\">" + _en_header() + body + _en_footer()


def build_hub(lang, cats):
    """Localized hub page (7 languages) at resources.html (root)."""
    cfg = GP.LANGS[lang]
    canon = "resources" if lang == "en" else f"{lang}/resources"
    title = cfg["nav"][7][0]

    # article counts per category
    try:
        _data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
        counts = {}
        for a in _data["articles"]:
            counts[a.get("category")] = counts.get(a.get("category"), 0) + 1
        total_articles = len(_data["articles"])
    except Exception:
        counts, total_articles = {}, 0

    cards = []
    for c in cats:
        name = c["name"].get(lang, c["name"]["en"])
        desc = c.get("desc", {}).get(lang, c.get("desc", {}).get("en", ""))
        href = f"resources/{c['id']}" if lang == "en" else f"../resources/{c['id']}"
        n = counts.get(c["id"], 0)
        cards.append(
            f'<a class="hub-card" href="{href}">'
            f'<div class="hub-card-top"><span class="hub-count">{n} articles</span></div>'
            f'<h3>{esc(name)}</h3>'
            f'<p>{esc(desc)}</p>'
            f'<span class="hub-card-more">Browse <span aria-hidden="true">&rarr;</span></span>'
            f'</a>')
    cards_html = "\n".join(cards)
    head = GP.head_html(lang, f"{title} | Fortune Stone",
                        "Knowledge base for flexible stone: facade retrofit, installation, technology, project case studies and global market solutions.",
                        canon, "{}")
    sub = cfg.get('resources_sub', 'Flexible stone knowledge base: facade retrofit, installation guides, technology, project case studies and global market solutions.')
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(title)}</h1>
  <p style="max-width:760px;margin:0 auto">{esc(sub)}</p>
  <p class="hub-total">{total_articles} articles across {len(cats)} categories</p>
</div></section>
<div class="section"><div class="container">
  <div class="hub-grid">
{cards_html}
  </div>
</div></div>
"""
    return head + body + GP.footer_html(lang)


def main():
    data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
    cats = data["categories"]
    articles = data["articles"]
    by_cat = {}
    for c in cats:
        # Newest first; stable within the same date (preserves curated order)
        by_cat[c["id"]] = sorted(
            [a for a in articles if a.get("category") == c["id"]],
            key=lambda a: a.get("date", ""),
            reverse=True,
        )

    for lang in LANGS7:
        rel_dir = "" if lang == "en" else lang
        out = ROOT / rel_dir / "resources.html"
        out.write_text(build_hub(lang, cats), encoding="utf-8")

    # paginated category pages
    total_pages = 0
    for c in cats:
        items = by_cat[c["id"]]
        pages = max(1, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE)
        for p in range(1, pages + 1):
            suffix = "" if p == 1 else f"-p{p}"
            out_c = ROOT / "resources" / f"{c['id']}{suffix}.html"
            out_c.parent.mkdir(parents=True, exist_ok=True)
            out_c.write_text(build_category(c, items, p), encoding="utf-8")
            total_pages += 1

    for a in articles:
        cat = next(c for c in cats if c["id"] == a["category"])
        out = ROOT / "resources" / f"{a['id']}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_article(a, cat), encoding="utf-8")

    print(f"Generated resources hub (7 langs) + {total_pages} category pages + {len(articles)} articles")


if __name__ == "__main__":
    main()
