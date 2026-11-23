#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 知库 (Resources) content hub.

Structure (URL):
  /resources                  -> hub (7 languages, at root)
  /resources/{cat}            -> category listing (English, one level under resources/)
  /resources/{slug}           -> article (English, one level under resources/)

Articles are English-only (same pattern as news). Hub pages are localized.
"""
import json
from pathlib import Path

import generate_pages as GP
import generate_products as GPROD

ROOT = Path(__file__).parent.resolve()
BASE = GPROD.BASE
esc = GPROD.esc

LANGS7 = ("en", "zh", "ru", "ko", "fr", "es", "ar")

# --- English-only header/footer for pages one level under resources/ (rel = "../") ---

EN_NAV = [("Home", ""), ("Products", "products"), ("Certificates", "certificates"),
          ("Applications", "applications"), ("Projects", "projects"), ("Factory", "factory"),
          ("News", "news"), ("Resources", "resources"), ("FAQ", "faq"), ("Contact", "contact")]


def _en_header(active=""):
    items = []
    for label, path in EN_NAV:
        cls = ' class="active"' if path == active else ""
        href = f"../{path}" if path else "../"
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
      <div class="footer-col"><h4>Guangdong Fortune Stone New Materials Co., Ltd</h4><p>Professional flexible stone manufacturer & architectural surface solution provider.</p></div>
      <div class="footer-col"><h4>Quick Links</h4><a href="../products">Products</a><a href="../applications">Applications</a><a href="../projects">Projects</a><a href="../factory">Factory</a></div>
      <div class="footer-col"><h4>Resources</h4><a href="../certificates">Certificates</a><a href="../news">News</a><a href="../resources">Resources</a><a href="../faq">FAQ</a><a href="../about">About</a></div>
      <div class="footer-col"><h4>Contact</h4><p>📧 jaysonlai@fortuneflexiblestone.com<br>📱 +86 13927320985</p></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Guangdong Fortune Stone New Materials Co., Ltd · All rights reserved.</span><span>ISO 9001 · CE · SGS Certified</span></div>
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
        "mainEntityOfPage": url,
        "author": {"@type": "Organization", "name": "Guangdong Fortune Stone New Materials Co., Ltd"},
        "publisher": {"@type": "Organization", "name": "Guangdong Fortune Stone New Materials Co., Ltd", "url": BASE + "/"},
    }, ensure_ascii=False)


def _breadcrumb(cat, article=None):
    if article:
        return (f'<div class="breadcrumb"><a href="../">Home</a> / <a href="../resources">Resources</a> / '
                f'<a href="../resources/{cat["id"]}">{esc(cat["name"]["en"])}</a> / <span>{esc(article["title"])}</span></div>')
    return (f'<div class="breadcrumb"><a href="../">Home</a> / <a href="../resources">Resources</a> / '
            f'<span>{esc(cat["name"]["en"])}</span></div>')


def build_article(article, cat):
    """English article page at resources/{slug}.html"""
    title = article["title"]
    canon = f"resources/{article['id']}"
    url = BASE + "/" + canon
    head = GP.head_html("en", f"{title} | Fortune Stone", article.get("summary", ""),
                        canon, _article_schema(article, url))
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(title)}</h1>
  {_breadcrumb(cat, article)}
</div></section>
<div class="section"><div class="container" style="max-width:820px">
  <p class="article-meta" style="color:#718096;font-size:14px;margin-bottom:24px">{article.get("date","")} · {esc(cat["name"]["en"])}</p>
  <div class="article-body">
{article.get("body","")}
  </div>
  <p style="margin-top:32px"><a href="../contact" class="btn btn-primary">Get a Free Quote</a></p>
</div></div>
"""
    return head + "<main class=\"page-main\">" + _en_header() + body + _en_footer()


def build_category(cat, articles):
    """English category listing page at resources/{cat}.html"""
    canon = f"resources/{cat['id']}"
    cards = []
    for a in articles:
        cards.append(
            f'<div class="project-card"><div class="project-info">'
            f'<h3><a href="../resources/{a["id"]}">{esc(a["title"])}</a></h3>'
            f'<p style="color:#718096;font-size:13px;margin:6px 0">{a.get("date","")}</p>'
            f'<p>{esc(a.get("summary",""))}</p></div></div>')
    cards_html = "\n".join(cards) or "<p>Content coming soon.</p>"
    head = GP.head_html("en", f"{cat['name']['en']} | Fortune Stone", cat.get("desc", {}).get("en", ""),
                        canon, "{}")
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(cat['name']['en'])}</h1>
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
    """Localized hub page (7 languages) at resources.html (root) or {lang}/resources.html"""
    cfg = GP.LANGS[lang]
    canon = "resources" if lang == "en" else f"{lang}/resources"
    title = cfg["nav"][7][0]
    cards = []
    for c in cats:
        name = c["name"].get(lang, c["name"]["en"])
        desc = c.get("desc", {}).get(lang, c.get("desc", {}).get("en", ""))
        # category pages are English-only at /resources/{id}; localized hub links back to them
        href = f"resources/{c['id']}" if lang == "en" else f"../resources/{c['id']}"
        cards.append(
            f'<div class="project-card"><div class="project-info">'
            f'<h3><a href="{href}">{esc(name)}</a></h3>'
            f'<p>{esc(desc)}</p></div></div>')
    cards_html = "\n".join(cards)
    head = GP.head_html(lang, f"{title} | Fortune Stone", "Knowledge base for flexible stone: facade retrofit, installation, technology and project case studies.",
                        canon, "{}")
    body = f"""
<section class="page-header"><div class="container">
  <h1>{esc(title)}</h1>
  <p style="max-width:760px;color:#4A5568">{esc(cfg.get('resources_sub', 'Flexible stone knowledge base: facade retrofit, installation guides, technology and project case studies.'))}</p>
</div></section>
<div class="section"><div class="container">
  <div class="project-grid">
{cards_html}
  </div>
</div></div>
"""
    return head + "<main class=\"page-main\">" + GP.header_html(lang, "resources") + body + GP.footer_html(lang)


def main():
    data = json.loads((ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
    cats = data["categories"]
    articles = data["articles"]
    by_cat = {}
    for c in cats:
        by_cat[c["id"]] = [a for a in articles if a.get("category") == c["id"]]

    # hub (7 languages)
    for lang in LANGS7:
        rel_dir = "" if lang == "en" else lang
        out = ROOT / rel_dir / "resources.html"
        out.write_text(build_hub(lang, cats), encoding="utf-8")

    # category pages (English only, at resources/{id}.html)
    for c in cats:
        out_c = ROOT / "resources" / f"{c['id']}.html"
        out_c.parent.mkdir(parents=True, exist_ok=True)
        out_c.write_text(build_category(c, by_cat[c["id"]]), encoding="utf-8")

    # articles (English only)
    for a in articles:
        cat = next(c for c in cats if c["id"] == a["category"])
        out = ROOT / "resources" / f"{a['id']}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_article(a, cat), encoding="utf-8")

    print(f"Generated resources hub (7 langs) + {len(cats)} categories + {len(articles)} articles")


if __name__ == "__main__":
    main()
