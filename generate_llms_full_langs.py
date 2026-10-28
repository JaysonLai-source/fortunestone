#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate per-language llms-full.txt for zh/ru/ko/fr/es/ar.

The root /llms-full.txt (English) already exists and is hand-maintained; the
language-specific llms.txt files link to {lang}/llms-full.txt, which used to 404.
This script builds a complete, localized machine-readable catalog for each
language so AI/LLM crawlers can ingest full content in every language.

Run: py generate_llms_full_langs.py
"""
import json
from pathlib import Path

import generate_products as GP

ROOT = Path(__file__).parent.resolve()
BASE = GP.BASE

LANGS = {
    "zh": {"name": "nameZh", "desc": "descriptionZh", "cat": "categoryLabelZh",
           "spec": GP.SPEC_LABELS_ZH,
           "title": "鑫润石 — 软瓷制造商（完整内容）",
           "facts": "速览", "products": "产品目录（90 款）", "sources": "结构化数据与机器可读来源",
           "contact": "联系"},
    "ru": {"name": "nameRu", "desc": "descriptionRu", "cat": "categoryLabelRu",
           "spec": GP.SPEC_LABELS_RU,
           "title": "Fortune Stone — Производитель гибкого камня (полный каталог)",
           "facts": "Краткая справка", "products": "Каталог продукции (90 SKU)", "sources": "Структурированные данные",
           "contact": "Контакты"},
    "ko": {"name": "nameKo", "desc": "descriptionKo", "cat": "categoryLabelKo",
           "spec": GP.SPEC_LABELS_KO,
           "title": "Fortune Stone — 플렉시블 스톤 제조사 (전체 콘텐츠)",
           "facts": "주요 정보", "products": "제품 카탈로그 (90종)", "sources": "구조화 데이터",
           "contact": "연락처"},
    "fr": {"name": "nameFr", "desc": "descriptionFr", "cat": "categoryLabelFr",
           "spec": GP.SPEC_LABELS_FR,
           "title": "Fortune Stone — Fabricant de pierre flexible (contenu complet)",
           "facts": "Aperçu", "products": "Catalogue produits (90 SKU)", "sources": "Données structurées",
           "contact": "Contact"},
    "es": {"name": "nameEs", "desc": "descriptionEs", "cat": "categoryLabelEs",
           "spec": GP.SPEC_LABELS_ES,
           "title": "Fortune Stone — Fabricante de piedra flexible (contenido completo)",
           "facts": "Resumen", "products": "Catálogo de productos (90 SKU)", "sources": "Datos estructurados",
           "contact": "Contacto"},
    "ar": {"name": "nameAr", "desc": "descriptionAr", "cat": "categoryLabelAr",
           "spec": GP.SPEC_LABELS_AR,
           "title": "Fortune Stone — مصنّع الحجر المرن (المحتوى الكامل)",
           "facts": "نظرة سريعة", "products": "كتالوج المنتجات (90 SKU)", "sources": "البيانات المنظمة",
           "contact": "التواصل"},
}

FACTS = {
    "zh": [("公司", "广东鑫润石新材料有限公司（Guangdong Fortune Stone New Materials Co., Ltd）"),
           ("地址", "中国广东省惠州市博罗县"),
           ("成立", "2019"), ("产品", "90 款软瓷纹理，7 大系列"),
           ("认证", "ISO 9001 / ISO 14001 / ISO 45001 / CE / 中国绿色产品 / SGS"),
           ("出口", "50+ 国家，500+ 项目"), ("联系", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
    "ru": [("Компания", "Guangdong Fortune Stone New Materials Co., Ltd"),
           ("Адрес", "Хуэйчжоу, Гуандун, Китай"), ("Основана", "2019"),
           ("Продукция", "90 текстур, 7 серий"),
           ("Сертификаты", "ISO 9001 / ISO 14001 / ISO 45001 / CE / China Green Product / SGS"),
           ("Экспорт", "50+ стран, 500+ проектов"), ("Контакт", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
    "ko": [("회사", "Guangdong Fortune Stone New Materials Co., Ltd"),
           ("위치", "중국 광둥성 후이저우시"), ("설립", "2019"),
           ("제품", "90종 텍스처, 7개 시리즈"),
           ("인증", "ISO 9001 / ISO 14001 / ISO 45001 / CE / China Green Product / SGS"),
           ("수출", "50개국 이상, 500개 이상 프로젝트"), ("연락처", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
    "fr": [("Entreprise", "Guangdong Fortune Stone New Materials Co., Ltd"),
           ("Lieu", "Huizhou, Guangdong, Chine"), ("Création", "2019"),
           ("Produits", "90 textures, 7 séries"),
           ("Certifications", "ISO 9001 / ISO 14001 / ISO 45001 / CE / China Green Product / SGS"),
           ("Export", "Plus de 50 pays, plus de 500 projets"), ("Contact", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
    "es": [("Empresa", "Guangdong Fortune Stone New Materials Co., Ltd"),
           ("Ubicación", "Huizhou, Cantón, China"), ("Fundación", "2019"),
           ("Productos", "90 texturas, 7 series"),
           ("Certificaciones", "ISO 9001 / ISO 14001 / ISO 45001 / CE / China Green Product / SGS"),
           ("Exportación", "Más de 50 países, más de 500 proyectos"), ("Contacto", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
    "ar": [("الشركة", "Guangdong Fortune Stone New Materials Co., Ltd"),
           ("الموقع", "هويتشو، قوانغدونغ، الصين"), ("التأسيس", "2019"),
           ("المنتجات", "90 خامة، 7 سلاسل"),
           ("الشهادات", "ISO 9001 / ISO 14001 / ISO 45001 / CE / China Green Product / SGS"),
           ("التصدير", "أكثر من 50 دولة، أكثر من 500 مشروع"), ("التواصل", "jaysonlai@fortuneflexiblestone.com | +86 13927320985")],
}

CATEGORY_ORDER = ["limestone", "litchi", "slate", "travertine", "wood", "brick", "texture"]


def build(lang):
    cfg = LANGS[lang]
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    L = [f"# {cfg['title']}", ""]
    L.append(f"## {cfg['facts']}")
    for label, val in FACTS[lang]:
        L.append(f"- **{label}:** {val}")
    L.append("")
    L.append(f"## {cfg['products']}")
    L.append("")
    by_cat = {}
    for p in products:
        by_cat.setdefault(p["category"], []).append(p)
    for cat in CATEGORY_ORDER:
        if cat not in by_cat:
            continue
        items = by_cat[cat]
        label = items[0].get(cfg["cat"]) or cat
        L.append(f"### {label} ({len(items)})")
        L.append("")
        for p in items:
            slug = GP.slugify(p["name"])
            url = f"{BASE}/{lang}/product/{slug}.html"
            name = p.get(cfg["name"]) or p["name"]
            desc = p.get(cfg["desc"]) or p.get("description", "")
            L.append(f"- **[{name}]({url})** — {desc}")
            specs = p.get("specs") or {}
            parts = [f"{cfg['spec'].get(k, k)}: {specs[k]}" for k in specs if specs.get(k)]
            if parts:
                L.append("  - " + " · ".join(parts))
            L.append("")
    L.append(f"## {cfg['sources']}")
    L.append("- " + f"[products.json]({BASE}/data/products.json)")
    L.append("- " + f"[certificates.json]({BASE}/data/certs.json)")
    L.append("- " + f"[news.json]({BASE}/news/news-list.json)")
    L.append("- " + f"[sitemap.xml]({BASE}/sitemap.xml)")
    L.append("- " + f"[llms.txt]({BASE}/{lang}/llms.txt)")
    L.append("")
    L.append(f"## {cfg['contact']}")
    L.append("- Email: jaysonlai@fortuneflexiblestone.com")
    L.append("- Phone/WhatsApp: +86 13927320985")
    L.append("- Alibaba: https://gdfortunestone.en.alibaba.com")
    L.append("")
    return "\n".join(L)


def main():
    for lang in LANGS:
        out = ROOT / lang / "llms-full.txt"
        out.write_text(build(lang), encoding="utf-8")
        print(f"Generated {lang}/llms-full.txt")


if __name__ == "__main__":
    main()
