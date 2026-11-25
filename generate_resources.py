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
<link rel="stylesheet" href="../css/style.css?v=15">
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


def build_category(cat, articles):
    """English category listing page at resources/{cat}.html."""
    canon = f"resources/{cat['id']}"
    cards = []
    for a in articles:
        cards.append(
            f'<div class="project-card"><div class="project-info">'
            f'<h3><a href="../resources/{a["id"]}">{esc(a["title"])}</a></h3>'
            f'<p style="color:#718096;font-size:13px;margin:6px 0">{a.get("date","")}</p>'
            f'<p>{esc(a.get("summary",""))}</p></div></div>')
    cards_html = "\n".join(cards) or "<p>Content coming soon.</p>"
    head = _sub_head(cat["name"]["en"], cat.get("desc", {}).get("en", ""), canon, "{}", cat.get("seo_title_en"))
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(cat.get("h1_en") or cat['name']['en'])}</h1>
  <p style="max-width:760px;color:#4A5568">{esc(cat.get('desc', {}).get('en', ''))}</p>
  {_breadcrumb(cat)}
</div></section>
<div class="section"><div class="container">
  <div class="project-grid">
{cards_html}
  </div>
</div></div>
"""
    return head + "<main class=\"page-main\">" + _en_header() + body + _en_footer()


def build_hub(lang, cats):
    """Localized hub page (7 languages) at resources.html (root)."""
    cfg = GP.LANGS[lang]
    canon = "resources" if lang == "en" else f"{lang}/resources"
    title = cfg["nav"][7][0]
    cards = []
    for c in cats:
        name = c["name"].get(lang, c["name"]["en"])
        desc = c.get("desc", {}).get(lang, c.get("desc", {}).get("en", ""))
        href = f"resources/{c['id']}" if lang == "en" else f"../resources/{c['id']}"
        cards.append(
            f'<div class="project-card"><div class="project-info">'
            f'<h3><a href="{href}">{esc(name)}</a></h3>'
            f'<p>{esc(desc)}</p></div></div>')
    cards_html = "\n".join(cards)
    head = GP.head_html(lang, f"{title} | Fortune Stone",
                        "Knowledge base for flexible stone: facade retrofit, installation, technology, project case studies and global market solutions.",
                        canon, "{}")
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(title)}</h1>
  <p style="max-width:760px;color:#4A5568">{esc(cfg.get('resources_sub', 'Flexible stone knowledge base: facade retrofit, installation guides, technology, project case studies and global market solutions.'))}</p>
</div></section>
<div class="section"><div class="container">
  <div class="project-grid">
{cards_html}
  </div>
</div></div>
"""
    # head already includes <main> + header_html; footer_html closes </main>
    return head + body + GP.footer_html(lang)


def main():
    data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
    cats = data["categories"]
    articles = data["articles"]
    by_cat = {}
    for c in cats:
        by_cat[c["id"]] = [a for a in articles if a.get("category") == c["id"]]

    for lang in LANGS7:
        rel_dir = "" if lang == "en" else lang
        out = ROOT / rel_dir / "resources.html"
        out.write_text(build_hub(lang, cats), encoding="utf-8")

    for c in cats:
        out_c = ROOT / "resources" / f"{c['id']}.html"
        out_c.parent.mkdir(parents=True, exist_ok=True)
        out_c.write_text(build_category(c, by_cat[c["id"]]), encoding="utf-8")

    for a in articles:
        cat = next(c for c in cats if c["id"] == a["category"])
        out = ROOT / "resources" / f"{a['id']}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_article(a, cat), encoding="utf-8")

    print(f"Generated resources hub (7 langs) + {len(cats)} categories + {len(articles)} articles")


if __name__ == "__main__":
    main()
