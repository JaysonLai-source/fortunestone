#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate language-specific llms.txt (zh/ru/ko) from products.json + translations.

The root /llms.txt (English) is hand-maintained; this script generates the
matching localized copies in zh/, ru/ and ko/ so AI/LLM crawlers find a
language-appropriate index for the whole multilingual site.

Run:  py generate_llms.py
"""
import json
from pathlib import Path

import generate_products

ROOT = Path(__file__).parent.resolve()
BASE = generate_products.BASE
slugify = generate_products.slugify

CATEGORY_ORDER = ["limestone", "litchi", "slate", "travertine", "wood", "brick", "texture"]

# Static text per language. Product names + category labels come from products.json.
T = {
    "zh": {
        "title": "鑫润石 — 软瓷制造商",
        "desc": "MCM 软瓷墙板 B2B 制造商。工厂直供价公开可查（按尺寸分档，US$3.85–12.31/㎡），ISO/CE/SGS 认证，全球发货 50+ 国家。",
        "quick_facts": [
            ("公司", "广东鑫润石新材料有限公司（英文：Guangdong Fortune Stone New Materials Co., Ltd）"),
            ("地址", "中国广东省惠州市博罗县"),
            ("成立", "2019"),
            ("产品", "90 款软瓷纹理，7 大系列"),
            ("认证", "ISO 9001、ISO 14001、ISO 45001、CE、中国绿色产品、SGS 检测"),
            ("出口", "50+ 国家，500+ 完成项目"),
            ("联系", "jaysonlai@fortuneflexiblestone.com | +86 13927320985 (WhatsApp)"),
        ],
        "site_structure": [
            ("首页", "公司概览、优势、热卖产品、全球案例"),
            ("产品", "90 款软瓷墙板，7 大纹理系列"),
            ("证书", "ISO 9001、CE、SGS 认证与检测结果"),
            ("应用", "住宅、商业、外墙应用场景"),
            ("项目", "应用参考（概念效果与真实案例）"),
            ("工厂", "虚拟工厂参观、生产线、质检实验室"),
            ("新闻", "行业洞察、安装指南、认证动态"),
            ("常见问题", "材质规格、安装、定价、下单"),
            ("联系我们", "询价表单、WhatsApp、邮箱"),
            ("关于我们", "公司简介、产能、认证与工厂地址"),
            ("隐私政策", "询盘数据的处理与保存说明"),
        ],
        "langs_title": "语言",
        "adv_title": "核心优势",
        "adv": [
            "工厂直供——无中间商",
            "自有研发实验室，支持定制纹理开发",
            "ISO 9001 / CE / SGS 认证品质",
            "经极端气候验证（-30°C 至 +50°C）",
            "20000㎡ 厂房，日产 10000㎡ 以上",
        ],
        "products_title": "产品（90 款）",
        "products_intro": "标准尺寸 1200×600mm，厚度 2.5–11mm，重量 4.2–8.6 kg/m²，防火等级 A2。支持定制颜色/尺寸、OEM/贴牌。价格按尺寸分档公开：US$3.85/㎡ 起（600×1200mm），大板 1200×2400mm 与 1200×3000mm 分档报价，批量订单另议。",
        "structured_title": "结构化数据与机器可读资源",
        "structured": [
            ("产品目录 (JSON)", "90 款 SKU 及完整规格（尺寸、厚度、重量、防火等级、颜色、表面）"),
            ("工厂内容 (JSON)", ""),
            ("工厂参观视频 (MP4)", ""),
            ("证书 (JSON)", ""),
            ("新闻 (JSON)", ""),
            ("Sitemap", ""),
            ("每页含 Schema.org JSON-LD", "Organization、WebSite、ItemList、BreadcrumbList、FAQPage、ContactPage、AboutPage、VideoObject"),
        ],
        "optional_title": "可选",
        "optional": [("完整站点内容 (markdown)", "")],
    },
    "ru": {
        "title": "Fortune Stone — Производитель гибкого камня",
        "desc": "B2B-производитель гибких каменных панелей MCM. Заводские цены опубликованы (от $3.85 до $12.31/м² в зависимости от размера), сертификация ISO/CE/SGS, поставки в 50+ стран.",
        "quick_facts": [
            ("Компания", "Guangdong Fortune Stone New Materials Co., Ltd"),
            ("Расположение", "Хуэйчжоу, провинция Гуандун, Китай"),
            ("Основана", "2019"),
            ("Продукция", "90 текстур гибкого камня, 7 серий"),
            ("Сертификаты", "ISO 9001, ISO 14001, ISO 45001, CE, China Green Product, SGS"),
            ("Экспорт", "50+ стран, 500+ реализованных проектов"),
            ("Контакт", "jaysonlai@fortuneflexiblestone.com | +86 13927320985 (WhatsApp)"),
        ],
        "site_structure": [
            ("Главная", "обзор компании, преимущества, популярные товары, мировые проекты"),
            ("Продукция", "90 панелей гибкого камня, 7 серий текстур"),
            ("Сертификаты", "ISO 9001, CE, SGS и результаты испытаний"),
            ("Применение", "жилые, коммерческие, наружные объекты"),
            ("Проекты", "референсы применения (концепт-визуализации и реальные объекты)"),
            ("Фабрика", "виртуальный тур, производственные линии, лаборатория ОТК"),
            ("Новости", "отраслевые обзоры, инструкции по монтажу, сертификация"),
            ("FAQ", "характеристики, монтаж, цены, заказ"),
            ("Контакты", "форма запроса, WhatsApp, email"),
            ("О компании", "профиль, мощности, сертификаты и адрес завода"),
            ("Политика конфиденциальности", "как обрабатываются данные запросов"),
        ],
        "langs_title": "Языки",
        "adv_title": "Ключевые преимущества",
        "adv": [
            "Прямые поставки с завода — без посредников",
            "Собственная R&D-лаборатория для разработки индивидуальных текстур",
            "Качество, подтверждённое ISO 9001 / CE / SGS",
            "Проверено в экстремальном климате (от -30°C до +50°C)",
            "Производство 20 000 м²; мощность более 10 000 м² в день",
        ],
        "products_title": "Продукция (90 SKU)",
        "products_intro": "Стандартный размер 1200×600 мм, толщина 2,5–11 мм, вес 4,2–8,6 кг/м², класс A2. Возможны индивидуальные цвета и размеры, OEM/private label. Цены опубликованы и зависят от размера: от $3.85/м² (600×1200 мм), листы 1200×2400 и 1200×3000 мм — по отдельным тарифам; объёмные заказы обсуждаются отдельно.",
        "structured_title": "Структурированные данные и машиночитаемые источники",
        "structured": [
            ("Каталог продукции (JSON)", "90 SKU с полными характеристиками (размер, толщина, вес, огнестойкость, цвет, отделка)"),
            ("Контент фабрики (JSON)", ""),
            ("Видео-тур по фабрике (MP4)", ""),
            ("Сертификаты (JSON)", ""),
            ("Новости (JSON)", ""),
            ("Sitemap", ""),
            ("Каждая страница содержит Schema.org JSON-LD", "Organization, WebSite, ItemList, BreadcrumbList, FAQPage, ContactPage, AboutPage, VideoObject"),
        ],
        "optional_title": "Дополнительно",
        "optional": [("Полное содержимое сайта (markdown)", "")],
    },
    "ko": {
        "title": "Fortune Stone — 플렉시블 스톤 제조사",
        "desc": "MCM 플렉시블 스톤 벽재 B2B 제조사. 공장 직거래 가격을 사이즈별로 공개(㎡당 $3.85~$12.31), ISO/CE/SGS 인증, 50개국 이상 배송.",
        "quick_facts": [
            ("회사", "Guangdong Fortune Stone New Materials Co., Ltd"),
            ("위치", "중국 광둥성 후이저우시 보뤄현"),
            ("설립", "2019"),
            ("제품", "플렉시블 스톤 90종 텍스처, 7개 시리즈"),
            ("인증", "ISO 9001, ISO 14001, ISO 45001, CE, 중국 그린 제품, SGS"),
            ("수출", "50개국 이상, 완공 프로젝트 500건 이상"),
            ("연락처", "jaysonlai@fortuneflexiblestone.com | +86 13927320985 (WhatsApp)"),
        ],
        "site_structure": [
            ("홈", "회사 소개, 장점, 인기 제품, 글로벌 프로젝트"),
            ("제품", "플렉시블 스톤 벽재 90종, 7개 텍스처 시리즈"),
            ("인증서", "ISO 9001, CE, SGS 인증 및 시험 결과"),
            ("적용 분야", "주거·상업·외벽 적용 사례"),
            ("프로젝트", "적용 레퍼런스(콘셉트 이미지 및 실제 사례)"),
            ("공장", "가상 공장 투어, 생산 라인, QC 실험실"),
            ("뉴스", "업계 인사이트, 시공 가이드, 인증 소식"),
            ("FAQ", "자재 사양, 시공, 가격, 주문"),
            ("문의하기", "견적 문의 폼, WhatsApp, 이메일"),
            ("회사 소개", "회사 개요, 생산 능력, 인증, 공장 주소"),
            ("개인정보 처리방침", "문의 데이터 처리 및 보관 안내"),
        ],
        "langs_title": "언어",
        "adv_title": "핵심 장점",
        "adv": [
            "공장 직거래 — 중간 유통 없음",
            "맞춤 텍스처 개발을 위한 자체 R&D 연구소",
            "ISO 9001 / CE / SGS 인증 품질",
            "극한 기후 검증(-30°C ~ +50°C)",
            "20,000㎡ 시설, 일일 생산 10,000㎡ 이상",
        ],
        "products_title": "제품 (90종)",
        "products_intro": "표준 규격 1200×600mm, 두께 2.5–11mm, 무게 4.2–8.6 kg/㎡, 내화 등급 A2. 색상·사이즈 맞춤과 OEM·자체 브랜드 생산이 가능합니다. 가격은 사이즈별로 공개되어 있으며 ㎡당 $3.85부터(600×1200mm), 1200×2400mm·1200×3000mm는 별도 단가, 대량 주문은 협의합니다.",
        "structured_title": "구조화 데이터 및 기계 판독 가능 소스",
        "structured": [
            ("제품 카탈로그 (JSON)", "90개 SKU의 전체 사양(크기, 두께, 무게, 내화 등급, 색상, 마감)"),
            ("공장 콘텐츠 (JSON)", ""),
            ("공장 투어 영상 (MP4)", ""),
            ("인증서 (JSON)", ""),
            ("뉴스 (JSON)", ""),
            ("Sitemap", ""),
            ("모든 페이지에 Schema.org JSON-LD 포함", "Organization, WebSite, ItemList, BreadcrumbList, FAQPage, ContactPage, AboutPage, VideoObject"),
        ],
        "optional_title": "선택 사항",
        "optional": [("전체 사이트 콘텐츠 (markdown)", "")],
    },
}

LANG_DIRS = {"zh": "zh", "ru": "ru", "ko": "ko"}

SITE_FILENAMES = [
    "index.html", "products.html", "certificates.html", "applications.html",
    "projects.html", "factory.html", "news.html", "faq.html", "contact.html",
    "about.html", "privacy.html",
]

STRUCTURED_URLS = [
    "data/products.json",
    "data/factory-content.json",
    "videos/factory-tour.mp4",
    "data/certs.json",
    "news/news-list.json",
    "sitemap.xml",
    "",  # Schema.org statement — not a URL
]


def md_link(label, url):
    return f"[{label}]({url})"


def build_lang_llms(lang, tr, products):
    d = LANG_DIRS[lang]
    L = []
    L.append(f"# {tr['title']}")
    L.append(f"> {tr['desc']}")
    L.append("")
    L.append("## " + ("Quick Facts" if lang == "en" else {"zh": "速览", "ru": "Краткая справка", "ko": "주요 정보"}[lang]))
    for label, val in tr["quick_facts"]:
        L.append(f"- **{label}:** {val}")
    L.append("")
    L.append("## " + {"zh": "网站结构", "ru": "Структура сайта", "ko": "사이트 구조"}[lang])
    for (label, desc), fn in zip(tr["site_structure"], SITE_FILENAMES):
        url = f"{BASE}/{d}/{fn}"
        L.append(f"- {md_link(label, url)} — {desc}")
    L.append("")
    L.append("## " + tr["langs_title"])
    L.append("- English: https://www.fortuneflexiblestone.com/")
    L.append("- 中文 (Chinese): https://www.fortuneflexiblestone.com/zh/")
    L.append("- Русский (Russian): https://www.fortuneflexiblestone.com/ru/")
    L.append("- 한국어 (Korean): https://www.fortuneflexiblestone.com/ko/")
    L.append("")
    L.append("## " + tr["adv_title"])
    for i, a in enumerate(tr["adv"], 1):
        L.append(f"{i}. {a}")
    L.append("")
    L.append("## " + tr["products_title"])
    L.append("")
    L.append(tr["products_intro"])
    L.append("")
    name_field = {"zh": "nameZh", "ru": "nameRu", "ko": "nameKo"}[lang]
    cat_field = {"zh": "categoryLabelZh", "ru": "categoryLabelRu", "ko": "categoryLabelKo"}[lang]
    by_cat = {}
    for p in products:
        by_cat.setdefault(p["category"], []).append(p)
    for cat in CATEGORY_ORDER:
        if cat not in by_cat:
            continue
        cat_label = by_cat[cat][0].get(cat_field) or cat
        L.append(f"### {cat_label} ({len(by_cat[cat])})")
        for p in by_cat[cat]:
            slug = slugify(p["name"])
            url = f"{BASE}/{d}/product/{slug}.html"
            display = p.get(name_field) or p["name"]
            L.append(f"- {md_link(display, url)}")
        L.append("")
    L.append("## " + tr["structured_title"])
    for (label, desc), url_path in zip(tr["structured"], STRUCTURED_URLS):
        if url_path:
            url = f"{BASE}/{url_path}"
            L.append(f"- {md_link(label, url)}" + (f" — {desc}" if desc else ""))
        else:
            L.append(f"- {label}: {desc}")
    L.append("")
    L.append("## " + tr["optional_title"])
    for label, _ in tr["optional"]:
        L.append(f"- {md_link(label, f'{BASE}/{d}/llms-full.txt' if d else f'{BASE}/llms-full.txt')}")
    return "\n".join(L) + "\n"


def main():
    products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    for lang, d in LANG_DIRS.items():
        out_dir = ROOT / d
        out_dir.mkdir(exist_ok=True)
        text = build_lang_llms(lang, T[lang], products)
        (out_dir / "llms.txt").write_text(text, encoding="utf-8")
        print(f"Generated {d}/llms.txt ({len(text)} chars)")


if __name__ == "__main__":
    main()
