"""
Generate static HTML pages for news articles from news-list.json + docx files.
Output: news/{id}.html for every news item, plus a regenerated sitemap.xml.
The article body (converted from .docx via mammoth) is embedded directly in the
HTML so search engines and AI crawlers can read it.
"""
import json
import re
from pathlib import Path

import mammoth

import generate_products

ROOT = Path(__file__).parent.resolve()
BASE = generate_products.BASE
esc = generate_products.esc
NEWS_DIR = ROOT / "news"

# The source .docx files were written under the company's Chinese name
# (鑫润石 / Xinrun Stone). The website entity is Fortune Stone, so normalise the
# English name in the rendered body — three different names for one company
# confuses both buyers and search/AI engines.
BRAND_FIXES = [
    ("Guangdong Xinrun Stone New Materials Co., Ltd.", "Guangdong Fortune Stone New Material Co., Ltd."),
    ("Guangdong Xinrun Stone New Materials Co., Ltd", "Guangdong Fortune Stone New Material Co., Ltd"),
    ("Xinrun Stone New Materials Co., Ltd.", "Fortune Stone New Material Co., Ltd."),
    ("Xinrun Stone", "Fortune Stone"),
    ("XINRUN", "FORTUNE STONE"),
    ("Xinrun", "Fortune Stone"),
]


def _clean_article(html):
    """Normalise brand naming and demote in-body <h1> to <h2> (the page owns the H1)."""
    for old, new in BRAND_FIXES:
        html = html.replace(old, new)
    html = re.sub(r"<h1(\s[^>]*)?>", lambda m: f"<h2{m.group(1) or ''}>", html)
    html = html.replace("</h1>", "</h2>")
    return html


def news_content_html(docx_rel):
    """Convert a docx (path relative to ROOT) to HTML via mammoth.

    Returns the HTML fragment, or '' if the file is missing/unreadable.
    """
    if not docx_rel:
        return ""
    docx_path = ROOT / docx_rel
    if not docx_path.is_file():
        return ""
    try:
        with open(docx_path, "rb") as f:
            result = mammoth.convert_to_html(f)
        return _clean_article(result.value)
    except Exception as e:
        print(f"[news] mammoth failed for {docx_rel}: {e!r}")
        return ""


def _article_schema(item, url):
    date = item.get("date", "")
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": item.get("title", ""),
        "description": item.get("summary", ""),
        "datePublished": date,
        "articleSection": item.get("tag", "News"),
        "mainEntityOfPage": url,
        "author": {"@id": BASE + "/#organization"},
        "publisher": {"@id": BASE + "/#organization"},
        "copyrightHolder": {
            "@type": "Organization",
            "name": "Guangdong Fortune Stone New Material Co., Ltd",
        },
        "isAccessibleForFree": True,
    }
    if date:
        schema["copyrightYear"] = date[:4]
    return schema


def _breadcrumb_schema(item, url):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "News", "item": BASE + "/news.html"},
            {"@type": "ListItem", "position": 3, "name": item.get("title", ""), "item": url},
        ],
    }


def _roman(n):
    return {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII"}[n]


def _series_nav(item, news_list):
    """In-series navigation for the 'Reshaping Facades' multi-part series."""
    series = [n for n in news_list if n.get("tag") == "Insights"]
    if len(series) < 2 or item.get("tag") != "Insights":
        return ""
    idx = next((i for i, n in enumerate(series) if n["id"] == item["id"]), None)
    if idx is None:
        return ""
    parts = []
    for i, n in enumerate(series):
        label = f"Part {_roman(i + 1)}"
        if i == idx:
            parts.append(
                '<span style="display:inline-block;padding:6px 12px;border-radius:6px;'
                'background:#1e3a5f;color:#fff;font-size:0.85rem">' + label + "</span>"
            )
        else:
            parts.append(
                f'<a href="{n["id"]}.html" style="display:inline-block;padding:6px 12px;'
                f'border:1px solid #cbd5e1;border-radius:6px;font-size:0.85rem;color:#1e3a5f">{label}</a>'
            )
    prev_html = next_html = ""
    if idx > 0:
        prev_html = f'<a href="{series[idx - 1]["id"]}.html" style="color:#1e3a5f;font-weight:500">← Part {_roman(idx)}</a>'
    if idx < len(series) - 1:
        next_html = f'<a href="{series[idx + 1]["id"]}.html" style="color:#1e3a5f;font-weight:500">Part {_roman(idx + 2)} →</a>'
    return (
        '<div style="margin-top:28px;padding:16px;background:#f8fafc;border:1px solid #e5e7eb;border-radius:8px">'
        '<div style="font-weight:600;color:#1e3a5f;margin-bottom:10px">Reshaping Facades — a seven-part series by Fortune Stone</div>'
        '<div style="display:flex;flex-wrap:wrap;gap:8px">' + "".join(parts) + "</div>"
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-top:12px;font-size:0.9rem">'
        + prev_html + "<span></span>" + next_html + "</div></div>"
    )


def page_html(item, content_html, series_html=""):
    nid = item["id"]
    title = item.get("title", "")
    date = item.get("date", "")
    summary = item.get("summary", "")
    tag = item.get("tag", "News")
    image = item.get("image", "")
    url = f"{BASE}/news/{nid}.html"
    year = date[:4] if date else ""

    og_image = f"{BASE}/{image}" if image else f"{BASE}/images/logo-icon.png"
    img_tag = ""
    if image:
        img_tag = (
            f'<img src="../{esc(image)}" alt="{esc(title)}" '
            f'onerror="this.style.display=\'none\'" style="width:100%;max-height:420px;object-fit:cover;border-radius:10px;margin-bottom:20px">'
        )

    body = content_html if content_html else (
        '<p style="color:#9CA3AF;text-align:center;padding:40px">The full article is being prepared. '
        'Please check back soon, or contact us for the document.</p>'
    )
    body = generate_products.link_keyword(
        body, "flexible stone", "https://www.fortuneflexiblestone.com/products")

    schema = json.dumps(
        [_breadcrumb_schema(item, url), _article_schema(item, url)],
        ensure_ascii=False,
        indent=2,
    )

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
<title>{esc(title)} | Fortune Stone News</title>
<link rel="icon" type="image/x-icon" href="../images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="../images/logo-icon.png">
<meta name="description" content="{esc(summary)}">
<meta name="keywords" content="flexible stone, MCM flexible stone, flexible stone veneer, soft stone, stone cladding, flexible stone certification, flexible stone news, facade renovation">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="stylesheet" href="../css/style.css?v=29">

<meta property="og:title" content="{esc(title)} | Fortune Stone News">
<meta property="og:description" content="{esc(summary)}">
<meta property="og:image" content="{og_image}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)} | Fortune Stone News">
<meta name="twitter:description" content="{esc(summary)}">
<meta name="twitter:image" content="{og_image}">

<script type="application/ld+json">{schema}</script>
</head>
<body>

<main class="page-main">

<header class="site-header">
  <div class="container">
    <a href="../index.html" class="logo"><img src="../images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
        <li><a href="../index.html">Home</a></li>
        <li><a href="../products.html">Products</a></li>
        <li><a href="../certificates.html">Certificates</a></li>
        <li class="has-dropdown"><a href="../projects.html">Projects</a><ul class="dropdown"><li><a href="../projects.html">Our Projects</a></li><li><a href="../applications.html">Applications</a></li></ul></li>
        <li class="has-dropdown"><a href="../factory.html">Factory</a><ul class="dropdown"><li><a href="../about.html">About</a></li><li><a href="../factory.html">Our Factory</a></li></ul></li>
        <li class="has-dropdown"><a href="../resources.html">Resources</a><ul class="dropdown"><li><a href="../resources.html">Resources</a></li><li><a href="../news.html">News</a></li><li><a href="../faq.html">FAQ</a></li></ul></li>
        <li><a href="../contact.html">Contact</a></li>
      </ul>
      <button class="mobile-toggle" aria-label="Menu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>

<div class="section" style="padding-top:32px;padding-bottom:32px">
  <div class="container" style="max-width:860px">
    <div class="breadcrumb"><a href="../index.html">Home</a> / <a href="../news.html">News</a> / <span>{esc(title)}</span></div>

    <article>
      <h1 style="font-size:1.9rem;line-height:1.35;margin:16px 0 12px">{esc(title)}</h1>
      <div class="blog-date" style="margin-bottom:20px">{date} &middot; <span class="blog-tag">{esc(tag)}</span></div>
      {img_tag}
      <div class="news-article">{body}</div>
    </article>

    <div class="article-original-notice" style="margin-top:28px;padding:14px 16px;background:#f8fafc;border-left:3px solid #1e3a5f;border-radius:8px;color:#4a5568;font-size:0.9rem;line-height:1.7">
      <strong>Original Content Notice</strong><br>
      This article is original content written in-house by the Fortune Stone editorial team (Guangdong Fortune Stone New Material Co., Ltd). Copyright &copy; {year} &mdash; all rights reserved. Unauthorized reproduction is prohibited.
    </div>

    <div style="display:flex;gap:12px;margin-top:32px;flex-wrap:wrap">
      <a href="../news.html" class="btn btn-outline-dark btn-lg">&larr; Back to News</a>
      <a href="../contact.html" class="btn btn-primary btn-lg">Contact Us</a>
    </div>

    {series_html}
  </div>
</div>

<section class="cta-bar">
  <div class="container">
    <h2>Stay Updated on Flexible Stone</h2>
    <p>New articles about product innovations, installation techniques, and project case studies.</p>
    <a href="../contact.html" class="btn btn-primary btn-lg">Contact Us &rarr;</a>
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
    <div class="footer-bottom"><span>&copy; 2026 Guangdong Fortune Stone New Material Co., Ltd. All rights reserved.</span><span>ISO 9001 &middot; CE &middot; SGS Certified</span><span><a href="https://www.fortuneflexiblestone.cn" style="color:inherit;text-decoration:underline">CN Site</a></span></div>
  </div>
</footer>

<div class="float-wa">&#x1F4AC;</div>
<div class="float-wa-popup">
  <h3>Chat with us on WhatsApp</h3>
  <p>Get quick answers about products, pricing, and samples.</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">Start Chat &rarr;</a>
</div>

<script src="../js/gsap.min.js?v=1" defer></script><script src="../js/ScrollTrigger.min.js?v=1" defer></script><script src="../js/lenis.min.js?v=1" defer></script><script src="../js/main.js?v=18" defer></script>
</body>
</html>
"""


# ── News listing (news.html) static rendering ──────────────────

NEWS_LANGS = {
    "en": {"img_prefix": "", "link_prefix": "news/", "read_more": "Read More"},
    "zh": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "阅读更多"},
    "ru": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "Читать далее"},
    "ko": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "더 읽기"},
    "fr": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "Lire la suite"},
    "es": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "Leer más"},
    "ar": {"img_prefix": "../", "link_prefix": "../news/", "read_more": "اقرأ المزيد"},
}


def news_card_html(n, img_prefix, link_prefix, read_more):
    image = n.get("image") or ""
    title = n.get("title") or ""
    summary = n.get("summary") or ""
    date = n.get("date") or ""
    tag = n.get("tag") or "News"
    nid = n.get("id") or ""
    if image:
        img_tag = (
            f'<img src="{img_prefix}{esc(image)}" alt="{esc(title)}" '
            f'onerror="this.style.display=\'none\'" style="width:100%;height:100%;object-fit:cover">'
        )
    else:
        img_tag = '<span style="font-size:2rem">📄</span>'
    return (
        f'<article class="blog-card">'
        f'<div class="blog-img">{img_tag}</div>'
        f'<div class="blog-body">'
        f'<div class="blog-date">{esc(date)} · <span class="blog-tag">{esc(tag)}</span></div>'
        f'<h3>{esc(title)}</h3>'
        f'<p>{esc(summary)}</p>'
        f'<a href="{link_prefix}{esc(nid)}.html" style="color:#00A0E9;font-weight:500;font-size:0.9rem">{esc(read_more)} →</a>'
        f'</div>'
        f'</article>'
    )


def render_news_listing(news_list):
    # show newest first in the listing (keep the fixed news-XX ids/slugs unchanged)
    sorted_list = sorted(news_list, key=lambda n: n.get("date", ""), reverse=True)
    for lang, cfg in NEWS_LANGS.items():
        rel_dir = "" if lang == "en" else lang
        path = ROOT / rel_dir / "news.html"
        text = path.read_text(encoding="utf-8")
        cards = "".join(news_card_html(n, **cfg) for n in sorted_list)
        text = generate_products._fill_marker(text, "NEWS", cards)
        path.write_text(text, encoding="utf-8")


def main():
    news_list = json.loads((NEWS_DIR / "news-list.json").read_text(encoding="utf-8"))
    NEWS_DIR.mkdir(exist_ok=True)
    for item in news_list:
        content_html = news_content_html(item.get("docx", ""))
        series_html = _series_nav(item, news_list)
        (NEWS_DIR / f"{item['id']}.html").write_text(page_html(item, content_html, series_html), encoding="utf-8")

    render_news_listing(news_list)

    # Rebuild sitemap so news detail pages are included (generate_products.sitemap_xml reads news-list.json too).
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    (ROOT / "sitemap.xml").write_text(generate_products.sitemap_xml(products), encoding="utf-8")

    print(f"Generated {len(news_list)} news pages in news/ + regenerated sitemap.xml")
    print(f"Static-rendered news cards into news.html (en/zh/ru/ko)")


if __name__ == "__main__":
    main()
