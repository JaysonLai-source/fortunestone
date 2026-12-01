#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate static HTML pages that used to be client-rendered or missing.

  certificates  -> 5 certificate cards + key SGS test results, fully in HTML
                   (previously filled by fetch('data/certs.json'), invisible to crawlers)
  about         -> company profile page (new, 4 languages)
  privacy       -> privacy policy page (new, 4 languages)

Run: py generate_pages.py
All output is derived; edit this script, not the generated HTML.
"""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
BASE = "https://www.fortuneflexiblestone.com"
ORG = "Guangdong Fortune Stone New Material Co., Ltd"
ORG_ZH = "广东鑫润石新材料有限公司"
ADDRESS_EN = ("Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, "
              "Luoyang Subdistrict, Boluo County, Huizhou City, Guangdong Province, 516100, China")

LANGS = {
    "en": {
        "dir": "", "html": "en", "rel": "", "locale": "en_US",
        "nav": [("Home", ""), ("Products", "products"), ("Certificates", "certificates"),
                ("Applications", "applications"), ("Projects", "projects"), ("Factory", "factory"),
                ("News", "news"), ("Resources", "resources"), ("FAQ", "faq"), ("Contact", "contact")],
        "dropdowns": {"projects": [("Our Projects", "projects"), ("Applications", "applications")], "factory": [("About", "about"), ("Our Factory", "factory")], "resources": [("Resources", "resources"), ("News", "news"), ("FAQ", "faq")]},
        "quote": "Get Free Quote",
        "footer_about": "Professional flexible stone manufacturer & architectural surface solution provider.",
        "footer_quick": "Quick Links", "footer_res": "Resources", "footer_contact": "Contact",
        "footer_copy": "All rights reserved.", "footer_certs": "ISO 9001 · CE · SGS Certified",
        "about_label": "About", "privacy_label": "Privacy",
        "wa_title": "Chat with us on WhatsApp",
        "wa_text": "Get quick answers about products, pricing, and samples.",
        "wa_btn": "Start Chat →",
    },
    "zh": {
        "dir": "zh", "html": "zh-CN", "rel": "../", "locale": "zh_CN",
        "nav": [("首页", ""), ("产品", "products"), ("证书", "certificates"),
                ("应用场景", "applications"), ("项目案例", "projects"), ("工厂", "factory"),
                ("新闻", "news"), ("知库", "resources"), ("常见问题", "faq"), ("联系我们", "contact")],
        "dropdowns": {"projects": [("我们的项目", "projects"), ("应用场景", "applications")], "factory": [("关于我们", "about"), ("我们的工厂", "factory")], "resources": [("知库", "resources"), ("新闻", "news"), ("常见问题", "faq")]},
        "quote": "免费获取报价",
        "footer_about": "专业软瓷制造商和建筑饰面解决方案供应商。",
        "footer_quick": "快捷链接", "footer_res": "资源", "footer_contact": "联系方式",
        "footer_copy": "版权所有。", "footer_certs": "ISO 9001 · CE · SGS 认证",
        "about_label": "关于我们", "privacy_label": "隐私政策",
        "wa_title": "WhatsApp 在线咨询",
        "wa_text": "产品、价格、样品问题，随时问我们。",
        "wa_btn": "开始对话 →",
    },
    "ru": {
        "dir": "ru", "html": "ru", "rel": "../", "locale": "ru_RU",
        "nav": [("Главная", ""), ("Продукция", "products"), ("Сертификаты", "certificates"),
                ("Применение", "applications"), ("Проекты", "projects"), ("Производство", "factory"),
                ("Новости", "news"), ("База знаний", "resources"), ("Вопросы", "faq"), ("Контакты", "contact")],
        "dropdowns": {"projects": [("Наши проекты", "projects"), ("Применение", "applications")], "factory": [("О нас", "about"), ("Наше производство", "factory")], "resources": [("База знаний", "resources"), ("Новости", "news"), ("Вопросы", "faq")]},
        "quote": "Получить расчёт",
        "footer_about": "Производитель гибкого камня и поставщик архитектурных решений.",
        "footer_quick": "Быстрые ссылки", "footer_res": "Материалы", "footer_contact": "Контакты",
        "footer_copy": "Все права защищены.", "footer_certs": "ISO 9001 · CE · SGS",
        "about_label": "О компании", "privacy_label": "Политика конфиденциальности",
        "wa_title": "Напишите нам в WhatsApp",
        "wa_text": "Ответим на вопросы о продукте, цене и образцах.",
        "wa_btn": "Начать чат →",
    },
    "ko": {
        "dir": "ko", "html": "ko", "rel": "../", "locale": "ko_KR",
        "nav": [("홈", ""), ("제품", "products"), ("인증서", "certificates"),
                ("적용 사례", "applications"), ("프로젝트", "projects"), ("공장", "factory"),
                ("뉴스", "news"), ("자료실", "resources"), ("자주 묻는 질문", "faq"), ("문의하기", "contact")],
        "dropdowns": {"projects": [("우리의 프로젝트", "projects"), ("응용 분야", "applications")], "factory": [("회사 소개", "about"), ("우리 공장", "factory")], "resources": [("자료실", "resources"), ("뉴스", "news"), ("자주 묻는 질문", "faq")]},
        "quote": "무료 견적 받기",
        "footer_about": "플렉시블 스톤 제조사이자 건축 마감재 솔루션 공급 기업입니다.",
        "footer_quick": "바로가기", "footer_res": "자료실", "footer_contact": "연락처",
        "footer_copy": "모든 권리 보유.", "footer_certs": "ISO 9001 · CE · SGS 인증",
        "about_label": "회사 소개", "privacy_label": "개인정보 처리방침",
        "wa_title": "WhatsApp 상담",
        "wa_text": "제품·가격·샘플 관련 문의에 빠르게 답변해 드립니다.",
        "wa_btn": "상담 시작하기 →",
    },
    "fr": {
        "dir": "fr", "html": "fr", "rel": "../", "locale": "fr_FR",
        "nav": [("Accueil", ""), ("Produits", "products"), ("Certificats", "certificates"),
                ("Applications", "applications"), ("Projets", "projects"), ("Usine", "factory"),
                ("Actualités", "news"), ("Ressources", "resources"), ("FAQ", "faq"), ("Contact", "contact")],
        "dropdowns": {"projects": [("Nos projets", "projects"), ("Applications", "applications")], "factory": [("À propos", "about"), ("Notre usine", "factory")], "resources": [("Ressources", "resources"), ("Actualités", "news"), ("FAQ", "faq")]},
        "quote": "Obtenir un devis",
        "footer_about": "Fabricant professionnel de pierre flexible et fournisseur de solutions de surfaces architecturales.",
        "footer_quick": "Liens rapides", "footer_res": "Ressources", "footer_contact": "Contact",
        "footer_copy": "Tous droits réservés.", "footer_certs": "ISO 9001 · CE · SGS",
        "about_label": "À propos", "privacy_label": "Confidentialité",
        "wa_title": "Discutez avec nous sur WhatsApp",
        "wa_text": "Réponses rapides sur les produits, prix et échantillons.",
        "wa_btn": "Démarrer la discussion →",
    },
    "es": {
        "dir": "es", "html": "es", "rel": "../", "locale": "es_ES",
        "nav": [("Inicio", ""), ("Productos", "products"), ("Certificados", "certificates"),
                ("Aplicaciones", "applications"), ("Proyectos", "projects"), ("Fábrica", "factory"),
                ("Noticias", "news"), ("Recursos", "resources"), ("FAQ", "faq"), ("Contacto", "contact")],
        "dropdowns": {"projects": [("Nuestros proyectos", "projects"), ("Aplicaciones", "applications")], "factory": [("Sobre nosotros", "about"), ("Nuestra fábrica", "factory")], "resources": [("Recursos", "resources"), ("Noticias", "news"), ("FAQ", "faq")]},
        "quote": "Solicitar cotización",
        "footer_about": "Fabricante profesional de piedra flexible y proveedor de soluciones de superficies arquitectónicas.",
        "footer_quick": "Enlaces rápidos", "footer_res": "Recursos", "footer_contact": "Contacto",
        "footer_copy": "Todos los derechos reservados.", "footer_certs": "ISO 9001 · CE · SGS",
        "about_label": "Sobre nosotros", "privacy_label": "Privacidad",
        "wa_title": "Chatea con nosotros en WhatsApp",
        "wa_text": "Respuestas rápidas sobre productos, precios y muestras.",
        "wa_btn": "Iniciar chat →",
    },
    "ar": {
        "dir": "ar", "html": "ar", "rel": "../", "locale": "ar_AR",
        "nav": [("الرئيسية", ""), ("المنتجات", "products"), ("الشهادات", "certificates"),
                ("التطبيقات", "applications"), ("المشاريع", "projects"), ("المصنع", "factory"),
                ("الأخبار", "news"), ("الموارد", "resources"), ("الأسئلة الشائعة", "faq"), ("اتصل بنا", "contact")],
        "dropdowns": {"projects": [("مشاريعنا", "projects"), ("التطبيقات", "applications")], "factory": [("من نحن", "about"), ("مصنعنا", "factory")], "resources": [("الموارد", "resources"), ("الأخبار", "news"), ("الأسئلة الشائعة", "faq")]},
        "quote": "اطلب عرض سعر",
        "footer_about": "مصنّع محترف للحجر المرن ومورّد لحلول تكسية الواجهات المعمارية.",
        "footer_quick": "روابط سريعة", "footer_res": "الموارد", "footer_contact": "اتصل بنا",
        "footer_copy": "جميع الحقوق محفوظة.", "footer_certs": "ISO 9001 · CE · SGS",
        "about_label": "من نحن", "privacy_label": "الخصوصية",
        "wa_title": "تحدث معنا على واتساب",
        "wa_text": "إجابات سريعة حول المنتجات والأسعار والعينات.",
        "wa_btn": "ابدأ المحادثة →",
    },
}

# ── certificate cards (from data/certs.json, names localised here) ───────────
CERT_NAMES = {
    "cert-01": ("ISO 9001:2015",) * 7,
    "cert-02": ("CE Marking", "CE 认证", "Маркировка CE", "CE 인증", "Marquage CE", "Marcado CE", "علامة CE"),
    "cert-04": ("China Green Product", "中国绿色产品认证", "China Green Product", "중국 그린 제품 인증",
                 "China Green Product", "China Green Product", "منتج الصين الأخضر"),
    "cert-05": ("ISO 14001:2015",) * 7,
    "cert-06": ("ISO 45001:2018",) * 7,
}
CERT_DESCS = {
    "en": {
        "cert-01": "Quality management system certification",
        "cert-02": "European conformity for construction products (EN 15102:2007+A1:2011)",
        "cert-04": "Green building material certification — ultra-thin stone composite slab",
        "cert-05": "Environmental management system certification",
        "cert-06": "Occupational health and safety management system certification",
    },
    "zh": {
        "cert-01": "质量管理体系认证",
        "cert-02": "欧盟建筑产品合规认证（EN 15102:2007+A1:2011）",
        "cert-04": "绿色建材产品认证 — 超薄石材复合板",
        "cert-05": "环境管理体系认证",
        "cert-06": "职业健康安全管理体系认证",
    },
    "ru": {
        "cert-01": "Сертификация системы менеджмента качества",
        "cert-02": "Соответствие европейским требованиям к строительной продукции (EN 15102)",
        "cert-04": "Сертификат «зелёных» стройматериалов — сверхтонкая каменная панель",
        "cert-05": "Сертификация системы экологического менеджмента",
        "cert-06": "Сертификация системы охраны труда и безопасности",
    },
    "ko": {
        "cert-01": "품질경영시스템 인증",
        "cert-02": "유럽 건축자재 적합성 인증(EN 15102:2007+A1:2011)",
        "cert-04": "친환경 건축자재 인증 — 초박형 스톤 복합판",
        "cert-05": "환경경영시스템 인증",
        "cert-06": "안전보건경영시스템 인증",
    },
    "fr": {
        "cert-01": "Certification du système de management de la qualité",
        "cert-02": "Conformité européenne pour les produits de construction (EN 15102:2007+A1:2011)",
        "cert-04": "Certification de matériau de construction écologique — dalle composite en pierre ultra-fine",
        "cert-05": "Certification du système de management environnemental",
        "cert-06": "Certification du système de management de la santé et de la sécurité au travail",
    },
    "es": {
        "cert-01": "Certificación del sistema de gestión de calidad",
        "cert-02": "Conformidad europea para productos de construcción (EN 15102:2007+A1:2011)",
        "cert-04": "Certificación de material de construcción ecológico — losa compuesta de piedra ultrafina",
        "cert-05": "Certificación del sistema de gestión ambiental",
        "cert-06": "Certificación del sistema de gestión de salud y seguridad laboral",
    },
    "ar": {
        "cert-01": "شهادة نظام إدارة الجودة",
        "cert-02": "المطابقة الأوروبية لمنتجات البناء (EN 15102:2007+A1:2011)",
        "cert-04": "شهادة مواد البناء الخضراء — لوح حجري مركب فائق الرقة",
        "cert-05": "شهادة نظام الإدارة البيئية",
        "cert-06": "شهادة نظام إدارة الصحة والسلامة المهنية",
    },
}

# ── key SGS test results: (item, standard, result) ──────────────────────────
TESTS = {
    "en": [
        ("Reaction to fire", "GB 8624-2012", "Class A (A2-s1, d0)"),
        ("EU RoHS — 10 substances", "EU 2015/863", "Pass (all ND)"),
        ("Antibacterial rate", "HG/T 3950-2007", "> 99.9 %"),
        ("Artificial weathering", "JG/T 24-2018", "Pass, 1500 h"),
        ("Flexibility", "JG/T 311-2011", "Pass, 200 mm mandrel"),
        ("Surface density", "GB/T 29059-2012", "3.96 kg/m²"),
        ("Water absorption", "GB/T 9966.3-2020", "11.3 %"),
        ("Thermal conductivity", "GB/T 10294-2008", "0.171 W/(m·K)"),
    ],
    "zh": [
        ("燃烧性能", "GB 8624-2012", "A 级（A2-s1, d0）"),
        ("欧盟 RoHS — 10 项", "EU 2015/863", "通过（全部未检出）"),
        ("抗菌率", "HG/T 3950-2007", "> 99.9%"),
        ("人工老化", "JG/T 24-2018", "通过，1500 小时"),
        ("柔韧性", "JG/T 311-2011", "通过，200mm 弯折"),
        ("表面密度", "GB/T 29059-2012", "3.96 kg/㎡"),
        ("吸水率", "GB/T 9966.3-2020", "11.3%"),
        ("导热系数", "GB/T 10294-2008", "0.171 W/(m·K)"),
    ],
    "ru": [
        ("Класс пожарной опасности", "GB 8624-2012", "Класс A (A2-s1, d0)"),
        ("EU RoHS — 10 веществ", "EU 2015/863", "Пройдено (не обнаружено)"),
        ("Антибактериальный эффект", "HG/T 3950-2007", "> 99,9 %"),
        ("Искусственное старение", "JG/T 24-2018", "Пройдено, 1500 ч"),
        ("Гибкость", "JG/T 311-2011", "Пройдено, оправка 200 мм"),
        ("Поверхностная плотность", "GB/T 29059-2012", "3,96 кг/м²"),
        ("Водопоглощение", "GB/T 9966.3-2020", "11,3 %"),
        ("Теплопроводность", "GB/T 10294-2008", "0,171 Вт/(м·К)"),
    ],
    "ko": [
        ("난연 성능", "GB 8624-2012", "A등급(A2-s1, d0)"),
        ("EU RoHS — 10개 물질", "EU 2015/863", "통과(전 항목 불검출)"),
        ("항균률", "HG/T 3950-2007", "99.9% 이상"),
        ("인공 내후성", "JG/T 24-2018", "통과, 1500시간"),
        ("유연성", "JG/T 311-2011", "통과, 200mm 만드릴"),
        ("표면 밀도", "GB/T 29059-2012", "3.96 kg/㎡"),
        ("흡수율", "GB/T 9966.3-2020", "11.3%"),
        ("열전도율", "GB/T 10294-2008", "0.171 W/(m·K)"),
    ],
    "fr": [
        ("Réaction au feu", "GB 8624-2012", "Classe A (A2-s1, d0)"),
        ("EU RoHS — 10 substances", "EU 2015/863", "Conforme (toutes ND)"),
        ("Taux antibactérien", "HG/T 3950-2007", "> 99,9 %"),
        ("Vieillissement artificiel", "JG/T 24-2018", "Conforme, 1500 h"),
        ("Flexibilité", "JG/T 311-2011", "Conforme, mandrin 200 mm"),
        ("Masse surfacique", "GB/T 29059-2012", "3,96 kg/m²"),
        ("Absorption d'eau", "GB/T 9966.3-2020", "11,3 %"),
        ("Conductivité thermique", "GB/T 10294-2008", "0,171 W/(m·K)"),
    ],
    "es": [
        ("Reacción al fuego", "GB 8624-2012", "Clase A (A2-s1, d0)"),
        ("EU RoHS — 10 sustancias", "EU 2015/863", "Apto (todas ND)"),
        ("Tasa antibacteriana", "HG/T 3950-2007", "> 99,9 %"),
        ("Envejecimiento artificial", "JG/T 24-2018", "Apto, 1500 h"),
        ("Flexibilidad", "JG/T 311-2011", "Apto, mandril 200 mm"),
        ("Densidad superficial", "GB/T 29059-2012", "3,96 kg/m²"),
        ("Absorción de agua", "GB/T 9966.3-2020", "11,3 %"),
        ("Conductividad térmica", "GB/T 10294-2008", "0,171 W/(m·K)"),
    ],
    "ar": [
        ("مقاومة الحريق", "GB 8624-2012", "الفئة A (A2-s1, d0)"),
        ("EU RoHS — 10 مواد", "EU 2015/863", "ناجح (الكل ND)"),
        ("معدل مضاد للبكتيريا", "HG/T 3950-2007", "> 99.9%"),
        ("التقادم الاصطناعي", "JG/T 24-2018", "ناجح، 1500 ساعة"),
        ("المرونة", "JG/T 311-2011", "ناجح، شياق 200 مم"),
        ("الكثافة السطحية", "GB/T 29059-2012", "3.96 كجم/م²"),
        ("امتصاص الماء", "GB/T 9966.3-2020", "11.3%"),
        ("الموصلية الحرارية", "GB/T 10294-2008", "0.171 واط/(م·كلفن)"),
    ],
}

HEAD = {
    "en": {"cert_title": "Certificates | ISO 9001, CE, SGS Test Reports – Fortune Stone",
           "cert_h1": "Certificates & Test Reports",
           "cert_sub": "Quality certifications and independently verified SGS test results for our MCM flexible stone panels.",
           "cert_note": "All certificates and SGS reports listed here are issued to Guangdong Fortune Stone New Material Co., Ltd. Scanned copies of each certificate image can be opened below; full PDF reports are available on request.",
           "tbl_item": "Test item", "tbl_std": "Standard", "tbl_res": "Result",
           "tbl_title": "Key SGS test results",
           "cert_cta_h": "Need the full test report?",
           "cert_cta_p": "We send the complete SGS PDF reports and certificates for your compliance file on request.",
           "cert_cta_b": "Request documentation →",
           "about_title": "About Guangdong Fortune Stone New Material Co., Ltd | Flexible Stone Manufacturer",
           "about_h1": "About Guangdong Fortune Stone New Material Co., Ltd",
           "about_sub": "A factory, not a trading company — MCM flexible stone made in Huizhou, Guangdong since 2019.",
           "privacy_title": "Privacy Policy – Fortune Stone",
           "privacy_h1": "Privacy Policy",
           "privacy_sub": "How we handle the information you send us through this website.",
           "updated": "Last updated"},
    "zh": {"cert_title": "证书与检测报告 | ISO 9001 · CE · SGS — 广东鑫润石新材料有限公司",
           "cert_h1": "证书与检测报告",
           "cert_sub": "软瓷（MCM 柔性石材）墙板的质量认证与 SGS 第三方检测结果。",
           "cert_note": "以下证书与 SGS 报告均归属于广东鑫润石新材料有限公司。可点击下方图片查看证书原件；完整 PDF 报告可向我们索取。",
           "tbl_item": "检测项目", "tbl_std": "执行标准", "tbl_res": "检测结果",
           "tbl_title": "关键 SGS 检测结果",
           "cert_cta_h": "需要完整检测报告？",
           "cert_cta_p": "可提供完整 SGS 报告与证书 PDF，用于您的合规备案。",
           "cert_cta_b": "索取资料 →",
           "about_title": "关于我们 | 软瓷制造商 — 广东鑫润石新材料有限公司",
           "about_h1": "关于鑫润石",
           "about_sub": "自有工厂，不是贸易公司 — 2019 年起在广东惠州生产 MCM 软瓷墙板。",
           "privacy_title": "隐私政策 — 广东鑫润石新材料有限公司",
           "privacy_h1": "隐私政策",
           "privacy_sub": "我们如何处理您通过本站提交的信息。",
           "updated": "最近更新"},
    "ru": {"cert_title": "Сертификаты и протоколы испытаний | ISO 9001 · CE · SGS",
           "cert_h1": "Сертификаты и протоколы испытаний",
           "cert_sub": "Сертификаты качества и независимые результаты испытаний SGS для панелей гибкого камня.",
           "cert_note": "Все сертификаты и отчёты SGS выданы компании Guangdong Fortune Stone New Material Co., Ltd. Скан-копии открываются ниже, полные PDF-отчёты — по запросу.",
           "tbl_item": "Показатель", "tbl_std": "Стандарт", "tbl_res": "Результат",
           "tbl_title": "Ключевые результаты испытаний SGS",
           "cert_cta_h": "Нужен полный протокол испытаний?",
           "cert_cta_p": "По запросу отправляем полные PDF-отчёты SGS и сертификаты для вашего комплаенс-досье.",
           "cert_cta_b": "Запросить документы →",
           "about_title": "О компании | Производитель гибкого камня — Fortune Stone",
           "about_h1": "О компании",
           "about_sub": "Собственное производство, а не торговый дом: гибкий камень MCM из Хуэйчжоу, Гуандун, с 2019 года.",
           "privacy_title": "Политика конфиденциальности — Fortune Stone",
           "privacy_h1": "Политика конфиденциальности",
           "privacy_sub": "Как мы обрабатываем данные, которые вы отправляете через сайт.",
           "updated": "Обновлено"},
    "ko": {"cert_title": "인증서 및 시험 성적서 | ISO 9001 · CE · SGS — 포춘 스톤",
           "cert_h1": "인증서 및 시험 성적서",
           "cert_sub": "플렉시블 스톤 벽재의 품질 인증과 SGS 제3자 시험 결과입니다.",
           "cert_note": "아래 인증서와 SGS 성적서는 모두 Guangdong Fortune Stone New Material Co., Ltd. 명의로 발급되었습니다. 인증서 원본 이미지는 아래에서 확인하실 수 있으며, 전체 PDF 성적서는 요청 시 제공해 드립니다.",
           "tbl_item": "시험 항목", "tbl_std": "기준", "tbl_res": "결과",
           "tbl_title": "주요 SGS 시험 결과",
           "cert_cta_h": "전체 시험 성적서가 필요하신가요?",
           "cert_cta_p": "컴플라이언스 자료용 SGS 성적서와 인증서 PDF를 요청 시 보내드립니다.",
           "cert_cta_b": "자료 요청 →",
           "about_title": "회사 소개 | 플렉시블 스톤 제조사 — 포춘 스톤",
           "about_h1": "회사 소개",
           "about_sub": "무역상이 아닌 자체 공장 — 2019년부터 중국 광둥성 후이저우에서 MCM 플렉시블 스톤을 생산합니다.",
           "privacy_title": "개인정보 처리방침 — 포춘 스톤",
           "privacy_h1": "개인정보 처리방침",
           "privacy_sub": "본 사이트를 통해 보내주신 정보를 어떻게 처리하는지 안내드립니다.",
           "updated": "최종 수정"},
    "fr": {"cert_title": "Certificats | ISO 9001, CE, rapports SGS – Fortune Stone",
           "cert_h1": "Certificats et rapports d'essais",
           "cert_sub": "Certifications qualité et résultats d'essais SGS vérifiés de façon indépendante pour nos panneaux en pierre flexible MCM.",
           "cert_note": "Tous les certificats et rapports SGS listés ici sont émis pour Guangdong Fortune Stone New Material Co., Ltd. Les copies scannées s'ouvrent ci-dessous ; les rapports PDF complets sont disponibles sur demande.",
           "tbl_item": "Essai", "tbl_std": "Norme", "tbl_res": "Résultat",
           "tbl_title": "Principaux résultats d'essais SGS",
           "cert_cta_h": "Besoin du rapport complet ?",
           "cert_cta_p": "Nous envoyons les rapports SGS complets et les certificats pour votre dossier de conformité.",
           "cert_cta_b": "Demander les documents →",
           "about_title": "À propos de Fortune Stone | Fabricant de pierre flexible à Huizhou, Chine",
           "about_h1": "À propos de Fortune Stone",
           "about_sub": "Une usine, pas une société de négoce — pierre flexible MCM fabriquée à Huizhou, Guangdong depuis 2019.",
           "privacy_title": "Politique de confidentialité – Fortune Stone",
           "privacy_h1": "Politique de confidentialité",
           "privacy_sub": "Comment nous traitons les informations que vous nous envoyez via ce site.",
           "updated": "Dernière mise à jour"},
    "es": {"cert_title": "Certificados | ISO 9001, CE, informes SGS – Fortune Stone",
           "cert_h1": "Certificados e informes de ensayo",
           "cert_sub": "Certificaciones de calidad y resultados de ensayos SGS verificados de forma independiente para nuestros paneles de piedra flexible MCM.",
           "cert_note": "Todos los certificados e informes SGS listados aquí han sido emitidos para Guangdong Fortune Stone New Material Co., Ltd. Las copias escaneadas se abren abajo; los informes PDF completos están disponibles bajo pedido.",
           "tbl_item": "Ensayo", "tbl_std": "Norma", "tbl_res": "Resultado",
           "tbl_title": "Resultados clave de ensayos SGS",
           "cert_cta_h": "¿Necesitas el informe completo?",
           "cert_cta_p": "Enviamos los informes SGS completos y los certificados para tu expediente de cumplimiento.",
           "cert_cta_b": "Solicitar documentos →",
           "about_title": "Sobre Fortune Stone | Fabricante de piedra flexible en Huizhou, China",
           "about_h1": "Sobre Fortune Stone",
           "about_sub": "Una fábrica, no una comercializadora: piedra flexible MCM fabricada en Huizhou, Cantón, desde 2019.",
           "privacy_title": "Política de privacidad – Fortune Stone",
           "privacy_h1": "Política de privacidad",
           "privacy_sub": "Cómo tratamos la información que nos envías a través de este sitio.",
           "updated": "Última actualización"},
    "ar": {"cert_title": "الشهادات | ISO 9001 وCE وتقارير SGS – Fortune Stone",
           "cert_h1": "الشهادات وتقارير الاختبار",
           "cert_sub": "شهادات جودة ونتائج اختبارات SGS تم التحقق منها بشكل مستقل لألواح الحجر المرن MCM لدينا.",
           "cert_note": "جميع الشهادات وتقارير SGS المدرجة هنا صادرة لصالح Guangdong Fortune Stone New Material Co., Ltd. يمكن فتح النسخ الممسوحة أدناه، والتقارير الكاملة PDF متاحة عند الطلب.",
           "tbl_item": "الاختبار", "tbl_std": "المعيار", "tbl_res": "النتيجة",
           "tbl_title": "نتائج اختبارات SGS الرئيسية",
           "cert_cta_h": "هل تحتاج التقرير الكامل؟",
           "cert_cta_p": "نرسل تقارير SGS الكاملة والشهادات لملف الامتثال الخاص بك عند الطلب.",
           "cert_cta_b": "اطلب المستندات →",
           "about_title": "من نحن | مصنّع الحجر المرن في هويتشو، الصين",
           "about_h1": "من نحن",
           "about_sub": "مصنع وليس شركة تجارة — حجر مرن MCM يُصنع في هويتشو، قوانغدونغ منذ 2019، على مساحة 20,000 م² مع خطوط إنتاج مؤتمتة ومختبر جودة وشهادات ISO/CE/SGS.",
           "privacy_title": "سياسة الخصوصية – Fortune Stone",
           "privacy_h1": "سياسة الخصوصية",
           "privacy_sub": "كيف نتعامل مع المعلومات التي ترسلها لنا عبر هذا الموقع.",
           "updated": "آخر تحديث"},
}


def rel_link(cfg, path):
    """Link from a page inside cfg['dir'] to a site path."""
    return f"{cfg['rel']}{path}" if path else cfg["rel"] or "./"



SITE_KEYWORDS = {
    "en": "flexible stone veneer, MCM flexible stone, soft stone wall panel, flexible stone cladding, soft porcelain, flexible stone tile, lightweight stone panel, stone veneer, flexible stone manufacturer, faux stone panel",
    "zh": "软瓷, 柔性石材, MCM软瓷, 软瓷墙板, 柔性饰面砖, 轻质石材, 软瓷厂家, 软瓷外墙, 软瓷贴片",
    "ru": "гибкий камень, гибкий камень MCM, мягкий камень, гибкая каменная панель, облицовка гибким камнем, лёгкий камень, гибкий камень для фасада",
    "ko": "플렉시블 스톤, MCM 플렉시블 스톤, 소프트 스톤, 플렉시블 스톤 벽재, 경량 석재, 플렉시블 스톤 클래딩",
    "fr": "pierre flexible, pierre flexible MCM, pierre souple, placage pierre flexible, revêtement pierre flexible, pierre légère, parement pierre flexible",
    "es": "piedra flexible, piedra flexible MCM, piedra blanda, revestimiento de piedra flexible, piedra ligera, panel de piedra flexible",
    "ar": "حجر مرن, حجر مرن MCM, حجر ناعم, كسوة حجر مرن, حجر خفيف, لوح حجر مرن",
}

def head_html(lang, title, desc, canon, schema):
    cfg = LANGS[lang]
    rel = cfg["rel"]
    alts = []
    for code in ("en", "zh", "ru", "ko", "fr", "es", "ar"):
        c = LANGS[code]
        alts.append(f'<link rel="alternate" hreflang="{code}" href="{BASE}{"/" + c["dir"] if c["dir"] else ""}/{canon}">')
    alts.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}/{canon}">')
    rtl = ' dir="rtl"' if lang == "ar" else ""
    return f"""<!DOCTYPE html>
<html lang="{cfg['html']}"{rtl}>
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
<title>{title}</title>
<link rel="icon" type="image/x-icon" href="{rel}images/logo-icon.png">
<link rel="shortcut icon" type="image/x-icon" href="{rel}images/logo-icon.png">
<meta name="description" content="{desc}">
<meta name="keywords" content="{SITE_KEYWORDS[lang]}">
<link rel="canonical" href="{BASE}{"/" + cfg["dir"] if cfg["dir"] else ""}/{canon}">
{chr(10).join(alts)}
<link rel="stylesheet" href="{rel}css/style.css?v=30">
<link rel="alternate" type="application/rss+xml" title="Fortune Stone RSS" href="{BASE}/feed.xml">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{BASE}/images/logo-icon.png">
<meta property="og:url" content="{BASE}{"/" + cfg["dir"] if cfg["dir"] else ""}/{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fortune Stone">
<meta property="og:locale" content="{cfg['locale']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema}</script>
</head>
<body>
<main class="page-main">
{header_html(lang)}
"""


def header_html(lang, active=""):
    cfg = LANGS[lang]
    rel = cfg["rel"]
    drops = cfg.get("dropdowns", {})
    skip = {"applications", "news", "faq"}  # moved into Projects dropdown
    items = []
    for label, path in cfg["nav"]:
        if path in skip:
            continue
        cls = ' class="active"' if path == active else ""
        if path in drops:
            sub = "".join(f'<li><a href="{pp}">{ll}</a></li>' for ll, pp in drops[path])
            items.append(f'        <li class="has-dropdown"><a href="{path}"{cls}>{label}</a><ul class="dropdown">{sub}</ul></li>')
        else:
            href = path or "./"
            items.append(f'        <li><a href="{href}"{cls}>{label}</a></li>')
    return f"""<header class="site-header">
  <div class="container">
    <a href="./" class="logo"><img src="{rel}images/logo-icon.png" alt="Fortune Stone" class="logo-icon">Fortune<span>Stone</span></a>
    <nav>
      <ul class="nav-links">
{chr(10).join(items)}
      </ul>
      <button class="mobile-toggle" aria-label="Menu"><span></span><span></span><span></span></button>
    </nav>
  </div>
</header>
"""


def footer_html(lang):
    cfg = LANGS[lang]
    rel = cfg["rel"]
    org_name = ORG_ZH if lang == "zh" else ORG
    copy = cfg["footer_copy"]
    return f"""</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col"><h3>{org_name}</h3><p>{cfg['footer_about']}</p><p style="margin-top:12px"><a href="https://www.facebook.com/FortuneFlexibleStone" target="_blank" rel="noopener" style="display:inline-block;margin-right:14px">Facebook</a></p></div>
      <div class="footer-col"><h3>{cfg['footer_quick']}</h3><a href="products">{cfg['nav'][1][0]}</a><a href="applications">{cfg['nav'][3][0]}</a><a href="projects">{cfg['nav'][4][0]}</a><a href="factory">{cfg['nav'][5][0]}</a></div>
      <div class="footer-col"><h3>{cfg['footer_res']}</h3><a href="resources">{cfg['nav'][7][0]}</a><a href="certificates">{cfg['nav'][2][0]}</a><a href="news">{cfg['nav'][6][0]}</a><a href="faq">{cfg['nav'][8][0]}</a><a href="about">{cfg['about_label']}</a><a href="privacy">{cfg['privacy_label']}</a></div>
      <div class="footer-col"><h3>{cfg['footer_contact']}</h3><p>📧 jaysonlai@fortuneflexiblestone.com<br>📱 +86 13927320985<br>🏭 {ADDRESS_EN}<br>Opening Hours: Mon-Sat 08:00-18:00 (GMT+8)</p></div>
    </div>
    <div class="footer-bottom"><span>© 2026 {org_name} · {copy}</span><span>{cfg['footer_certs']}</span><span><a href="https://www.fortuneflexiblestone.cn" style="color:inherit;text-decoration:underline">CN Site</a></span></div>
  </div>
</footer>

<div class="float-wa">💬</div>
<div class="float-wa-popup">
  <h3>{cfg['wa_title']}</h3>
  <p>{cfg['wa_text']}</p>
  <a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp">{cfg['wa_btn']}</a>
</div>

<script src="{rel}js/gsap.min.js?v=1" defer></script><script src="{rel}js/ScrollTrigger.min.js?v=1" defer></script><script src="{rel}js/lenis.min.js?v=1" defer></script><script src="{rel}js/main.js?v=18" defer></script>
</body>
</html>
"""


def write_page(lang, filename, html):
    d = ROOT / LANGS[lang]["dir"]
    d.mkdir(exist_ok=True)
    (d / filename).write_text(html, encoding="utf-8")


# ── certificates ────────────────────────────────────────────────────────────
def certificates_page(lang):
    cfg, t = LANGS[lang], HEAD[lang]
    rel = cfg["rel"]
    lang_index = {"en": 0, "zh": 1, "ru": 2, "ko": 3, "fr": 4, "es": 5, "ar": 6}[lang]
    certs = json.loads((ROOT / "data" / "certs.json").read_text(encoding="utf-8"))
    cards = []
    for c in certs:
        names = CERT_NAMES.get(c["id"])
        name = names[lang_index] if names else c["name"]
        desc = CERT_DESCS[lang].get(c["id"], c.get("desc", ""))
        cards.append(f"""      <div class="cert-card">
        <a href="{rel}{c['image']}" target="_blank" rel="noopener">
          <div class="cert-img"><img src="{rel}{c['image']}" alt="{name} — {desc}" loading="lazy"></div>
        </a>
        <div class="cert-body"><h3>{name}</h3><p>{desc}</p></div>
      </div>""")
    rows = "".join(
        f"<tr><td>{i}</td><td>{s}</td><td>{r}</td></tr>" for i, s, r in TESTS[lang]
    )
    canon = "certificates"
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": LANGS[lang]["nav"][0][0], "item": BASE + "/" + (LANGS[lang]["dir"] + "/" if LANGS[lang]["dir"] else "")},
                {"@type": "ListItem", "position": 2, "name": t["cert_h1"], "item": BASE + "/" + (LANGS[lang]["dir"] + "/" if LANGS[lang]["dir"] else "") + "certificates"}]},
            {"@type": "CollectionPage", "name": t["cert_h1"],
             "url": BASE + "/" + (LANGS[lang]["dir"] + "/" if LANGS[lang]["dir"] else "") + "certificates",
             "description": t["cert_sub"], "inLanguage": cfg["html"],
             "about": {"@id": BASE + "/#organization"},
             "hasPart": [{"@type": "CreativeWork", "name": CERT_NAMES.get(c["id"], (c["name"],))[lang_index],
                          "about": "Flexible stone wall panels"} for c in certs]},
        ]
    }, ensure_ascii=False, indent=2)

    html = head_html(lang, t["cert_title"], t["cert_sub"], canon, schema)
    html += f"""
<section class="page-header">
  <div class="container"><h1>{t['cert_h1']}</h1><p>{t['cert_sub']}</p></div>
</section>

<div class="section" style="padding-top:20px">
  <div class="container">
    <div class="breadcrumb"><a href="./">{cfg['nav'][0][0]}</a> / <span>{t['cert_h1']}</span></div>

    <p style="max-width:760px;margin-bottom:32px;font-size:1.05rem;color:#4A5568">{t['cert_note']}</p>

    <div class="certs-grid">
{chr(10).join(cards)}
    </div>

    <h2 class="section-title" style="margin:56px 0 20px">{t['tbl_title']}</h2>
    <div class="report-table-wrap">
      <table class="report-table">
        <thead><tr><th>{t['tbl_item']}</th><th>{t['tbl_std']}</th><th>{t['tbl_res']}</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  </div>
</div>

<section class="cta-bar">
  <div class="container">
    <h2>{t['cert_cta_h']}</h2>
    <p>{t['cert_cta_p']}</p>
    <a href="contact" class="btn btn-primary btn-lg">{t['cert_cta_b']}</a>
  </div>
</section>
"""
    html += footer_html(lang)
    write_page(lang, "certificates.html", html)


# ── about ───────────────────────────────────────────────────────────────────
ABOUT = {
    "en": [
        ("Who we are",
         f"{ORG} is a manufacturer of MCM flexible stone wall panels based in Boluo County, Huizhou, Guangdong Province. We were founded in 2019 and produce on our own lines — we are not a trading company reselling another factory's material."),
        ("What we make",
         "90 textures across seven series: travertine (35), texture collection (30), limestone (6), slate (6), litchi (5), wood (4) and brick (4). Panels run from 2.5 mm to 11 mm and 4.2 to 8.6 kg/m², are A2-s1,d0 fire rated and bend around columns and arches. Standard sheet 1200×600 mm, with 1200×2400 mm and 1200×3000 mm available."),
        ("How we work",
         "Design, mixing, casting, curing, coating and QC all happen on one 20,000 m² site with in-house R&D and a test lab that checks fire, weathering, adhesion and colour consistency batch by batch. We support OEM and private label: your brand, your carton, your back-coating and exclusive textures."),
        ("Certified and tested",
         "ISO 9001:2015, ISO 14001:2015, ISO 45001:2018, CE marking under EN 15102:2007+A1:2011, China Green Product certification, and SGS test reports covering fire class A2-s1,d0, RoHS, antibacterial rate above 99.9 %, 1500-hour weathering, flexibility, density and thermal conductivity."),
        ("Who we serve",
         "Importers, distributors, façade contractors and interior fit-out companies in more than 50 countries, from Middle East heat to Russian winters. We ship FOB and can quote CIF, and we send sample kits before an order so you can check texture and colour yourself."),
    ],
    "zh": [
        ("我们是谁",
         f"{ORG_ZH}是一家软瓷（MCM 柔性石材）墙板制造商，工厂位于广东省惠州市博罗县。公司成立于 2019 年，自有生产线，不是转卖别家货的贸易公司。"),
        ("我们做什么",
         "90 款纹理、七大系列：洞石（35）、纹理合集（30）、莱姆石（6）、板岩（6）、荔枝面（5）、木纹（4）、砖纹（4）。厚度 2.5–11mm，重量 4.2–8.6kg/㎡，A2-s1,d0 级防火，可弯曲包柱、贴合弧面。标准板 1200×600mm，另有 1200×2400mm、1200×3000mm。"),
        ("我们怎么做",
         "设计、配料、成型、固化、涂装、质检都在同一个 2 万㎡厂区内完成，配有自有研发与检测实验室，逐批检测防火、耐候、粘结强度与色差。支持 OEM/ODM：贴你的品牌、做你的纸箱、背涂处理和独家纹理。"),
        ("认证与检测",
         "ISO 9001:2015、ISO 14001:2015、ISO 45001:2018、CE（EN 15102:2007+A1:2011）、中国绿色产品认证，以及 SGS 检测报告：A2-s1,d0 防火、RoHS、抗菌率 >99.9%、1500 小时人工老化、柔韧性、表面密度与导热系数。"),
        ("我们服务谁",
         "50 多个国家的进口商、经销商、幕墙与装饰工程公司——从中东高温到俄罗斯严寒都有项目。支持 FOB，也可报 CIF；下单前可先寄样，让你亲手确认纹理和颜色。"),
    ],
    "ru": [
        ("Кто мы",
         f"{ORG} — производитель стеновых панелей из гибкого камня (MCM) с заводом в уезде Боло, Хуэйчжоу, провинция Гуандун. Компания основана в 2019 году и работает на собственном производстве, а не перепродаёт продукцию другой фабрики."),
        ("Что мы производим",
         "90 текстур в семи сериях: травертин (35), коллекция текстур (30), известняк (6), сланец (6), «личи» (5), дерево (4) и кирпич (4). Толщина от 2,5 до 11 мм, вес от 4,2 до 8,6 кг/м², класс пожарной опасности A2-s1,d0, панель гнётся по радиусу. Стандартный лист 1200×600 мм, также 1200×2400 и 1200×3000 мм."),
        ("Как мы работаем",
         "Проектирование, смешивание, формовка, отверждение, нанесение покрытия и контроль качества — на одной площадке 20 000 м², со своей лабораторией: каждая партия проверяется на огнестойкость, атмосферостойкость, адгезию и стабильность цвета. Работаем по OEM/private label: ваш бренд, ваша упаковка, тыльное покрытие и эксклюзивные текстуры."),
        ("Сертификаты и испытания",
         "ISO 9001:2015, ISO 14001:2015, ISO 45001:2018, маркировка CE по EN 15102:2007+A1:2011, сертификат China Green Product и протоколы SGS: класс A2-s1,d0, RoHS, антибактериальный эффект более 99,9 %, старение 1500 ч, гибкость, плотность и теплопроводность."),
        ("С кем мы работаем",
         "С импортёрами, дистрибьюторами, фасадными и отделочными подрядчиками более чем в 50 странах — от жаркого Ближнего Востока до российской зимы. Отгружаем на условиях FOB, можем рассчитать CIF, перед заказом отправляем набор образцов."),
    ],
    "ko": [
        ("회사 소개",
         f"{ORG}는 중국 광둥성 후이저우시 보뤄현에 위치한 MCM 플렉시블 스톤 벽재 제조사입니다. 2019년에 설립되었으며 자체 생산 라인을 보유하고 있어, 다른 공장 제품을 되파는 무역상이 아닙니다."),
        ("생산 품목",
         "7개 시리즈, 90가지 텍스처: 트래버틴(35), 텍스처 컬렉션(30), 라임스톤(6), 슬레이트(6), 리치(5), 우드(4), 브릭(4). 두께 2.5–11mm, 무게 4.2–8.6kg/㎡, A2-s1,d0 등급이며 기둥과 곡면에 휘어 붙일 수 있습니다. 기본 규격 1200×600mm, 1200×2400mm·1200×3000mm도 생산합니다."),
        ("생산 방식",
         "설계·배합·성형·양생·코팅·품질검사를 20,000㎡ 단일 부지에서 진행하며, 자체 연구개발팀과 시험실에서 배치마다 내화성·내후성·접착력·색상 편차를 검사합니다. OEM·자사 브랜드 생산도 지원합니다: 브랜드, 포장, 배면 코팅, 전용 텍스처까지 맞춰 드립니다."),
        ("인증과 시험",
         "ISO 9001:2015, ISO 14001:2015, ISO 45001:2018, EN 15102:2007+A1:2011 기준 CE 인증, 중국 그린 제품 인증, 그리고 SGS 시험 성적서(A2-s1,d0, RoHS, 항균률 99.9% 이상, 1500시간 내후성, 유연성, 표면 밀도, 열전도율)를 보유하고 있습니다."),
        ("거래 고객",
         "50개국 이상의 수입사·유통사·외장 및 인테리어 시공사와 거래합니다. 중동의 고온에서 러시아의 혹한까지 적용 실적이 있으며, FOB 기준으로 공급하고 CIF 견적도 가능합니다. 주문 전 샘플 키트를 보내 직접 질감과 색상을 확인하실 수 있습니다."),
    ],

    "fr": [
        ("Qui sommes-nous", "Guangdong Fortune Stone New Material Co., Ltd est un fabricant de panneaux muraux en pierre flexible MCM basé dans le comté de Boluo, à Huizhou, dans le Guangdong. Fondée en 2019, l'entreprise produit sur ses propres lignes — nous ne sommes pas une société de négoce revendant la matière d'une autre usine."),
        ("Ce que nous fabriquons", "90 textures en sept séries : travertin (35), collection de textures (30), calcaire (6), ardoise (6), litchi (5), bois (4) et brique (4). Les panneaux vont de 2,5 mm à 11 mm et de 4,2 à 8,6 kg/m², sont classés A2-s1,d0 et s'incurvent autour des colonnes et des arcs. Feuille standard 1200×600 mm, avec 1200×2400 mm et 1200×3000 mm disponibles."),
        ("Comment nous travaillons", "Conception, mélange, coulage, durcissement, revêtement et contrôle qualité se font sur un même site de 20 000 m², avec R&D interne et un laboratoire qui vérifie feu, vieillissement, adhérence et stabilité des couleurs, lot par lot. Nous proposons OEM et marque privée : votre marque, votre carton, votre sous-couche et des textures exclusives."),
        ("Certifié et testé", "ISO 9001:2015, ISO 14001:2015, ISO 45001:2018, marquage CE selon EN 15102:2007+A1:2011, certification China Green Product et rapports SGS couvrant le classement feu A2-s1,d0, RoHS, taux antibactérien supérieur à 99,9 %, vieillissement 1500 h, flexibilité, densité et conductivité thermique."),
        ("Qui servons-nous", "Importateurs, distributeurs, entreprises de façade et d'aménagement intérieur dans plus de 50 pays, de la chaleur du Moyen-Orient aux hivers russes. Nous expédions FOB et pouvons chiffrer CIF ; nous envoyons un kit d'échantillons avant commande pour que vous vérifiiez texture et couleur."),
    ],
    "es": [
        ("Quiénes somos", "Guangdong Fortune Stone New Material Co., Ltd es un fabricante de paneles de pared de piedra flexible MCM con sede en el condado de Boluo, Huizhou, Cantón. Fundada en 2019, produce en sus propias líneas: no somos una comercializadora que revende material de otra fábrica."),
        ("Qué fabricamos", "90 texturas en siete series: travertino (35), colección de texturas (30), caliza (6), pizarra (6), lichi (5), madera (4) y ladrillo (4). Los paneles van de 2,5 mm a 11 mm y de 4,2 a 8,6 kg/m², son de clase A2-s1,d0 y se curvan en columnas y arcos. Lámina estándar 1200×600 mm, con 1200×2400 mm y 1200×3000 mm disponibles."),
        ("Cómo trabajamos", "Diseño, mezcla, vertido, curado, recubrimiento y control de calidad se realizan en una misma planta de 20 000 m², con I+D propia y un laboratorio que verifica fuego, envejecimiento, adherencia y estabilidad del color, lote a lote. Ofrecemos OEM y marca privada: tu marca, tu caja, tu capa posterior y texturas exclusivas."),
        ("Certificado y probado", "ISO 9001:2015, ISO 14001:2015, ISO 45001:2018, marcado CE según EN 15102:2007+A1:2011, certificación China Green Product e informes SGS que cubren clase de fuego A2-s1,d0, RoHS, tasa antibacteriana superior al 99,9 %, envejecimiento 1500 h, flexibilidad, densidad y conductividad térmica."),
        ("A quién servimos", "Importadores, distribuidores, contratistas de fachadas e interiorismo en más de 50 países, del calor de Oriente Medio a los inviernos rusos. Enviamos FOB y podemos cotizar CIF; mandamos un kit de muestras antes del pedido para que verifiques textura y color."),
    ],
    "ar": [
        ("من نحن", "شركة Guangdong Fortune Stone New Material Co., Ltd هي مصنّع لألواح الجدران من الحجر المرن MCM مقرها في محافظة بولو بمدينة هويتشو في قوانغدونغ. تأسست عام 2019 وتنتج على خطوطها الخاصة — لسنا شركة تجارة تعيد بيع خامة مصنع آخر."),
        ("ماذا نصنع", "90 خامة ضمن سبع سلاسل: ترافرتين (35)، مجموعة الخامات (30)، حجر جيري (6)، أردواز (6)، ليتشي (5)، خشب (4)، وطوب (4). تتراوح الألواح بين 2.5 و11 مم، وبين 4.2 و8.6 كجم/م²، وهي من فئة A2-s1,d0 وتنحني حول الأعمدة والأقواس. اللوح القياسي 1200×600 مم، مع توفر 1200×2400 مم و1200×3000 مم."),
        ("كيف نعمل", "التصميم والخلط والصب والمعالجة والطلاء ومراقبة الجودة تتم في موقع واحد بمساحة 20,000 م²، مع قسم بحث وتطوير داخلي ومختبر يفحص الحريق والتقادم والالتصاق وثبات اللون لكل دفعة. نوفر OEM والعلامة الخاصة: علامتك وعلبتك وطبقتك الخلفية وخامات حصرية."),
        ("معتمد ومُختبر", "ISO 9001:2015 وISO 14001:2015 وISO 45001:2018 وعلامة CE وفق EN 15102:2007+A1:2011 وشهادة China Green Product وتقارير SGS التي تغطي فئة الحريق A2-s1,d0 وRoHS ومعدل مضاد للبكتيريا يتجاوز 99.9% والتقادم 1500 ساعة والمرونة والكثافة والموصلية الحرارية."),
        ("من نخدم", "المستوردين والموزعين وشركات الواجهات والديكور الداخلي في أكثر من 50 دولة، من حرارة الشرق الأوسط إلى شتاء روسيا. نشحن FOB ويمكننا تسعير CIF؛ ونرسل مجموعة عينات قبل الطلب لتتحقق بنفسك من الخامة واللون."),
    ],
}

ABOUT_CTA = {
    "en": ("Want to check the material yourself?", "Request a free sample kit — we send texture panels, the catalogue and specification sheets.", "Request free samples →"),
    "zh": ("想先拿到实物确认？", "可申请免费样品包：包含纹理样块、产品画册与规格书。", "申请免费样品 →"),
    "ru": ("Хотите проверить материал сами?", "Запросите бесплатный набор образцов: панели текстур, каталог и спецификации.", "Запросить образцы →"),
    "ko": ("직접 질감을 확인해 보시겠어요?", "무료 샘플 키트를 보내드립니다. 텍스처 샘플, 카탈로그, 규격서가 포함됩니다.", "무료 샘플 신청 →"),
    "fr": ("Envie de vérifier le matériau vous-même ?", "Demandez un kit d'échantillons gratuit — nous envoyons panneaux de textures, catalogue et fiches de spécifications.", "Demander des échantillons gratuits →"),
    "es": ("¿Quieres comprobar el material tú mismo?", "Solicita un kit de muestras gratuito: paneles de texturas, catálogo y fichas de especificaciones.", "Solicitar muestras gratis →"),
    "ar": ("هل تريد التحقق من الخامة بنفسك؟", "اطلب مجموعة عينات مجانية — نرسل ألواح الخامات والكتالوج وأوراق المواصفات.", "اطلب عينات مجانية →"),
}

FACTS = {
    "en": [("Founded", "2019"), ("Facility", "20,000 m²"), ("Production lines", "24"),
           ("Monthly capacity", "600,000 m²"), ("Patents", "16 invention"),
           ("Textures", "90 / 7 series"), ("Fire rating", "A2-s1, d0"),
           ("Export", "50+ countries"), ("Team", "60+ staff")],
    "zh": [("成立", "2019 年"), ("厂区", "2 万㎡"), ("生产线", "24 条"),
           ("月产能", "60 万㎡"), ("专利", "16 项发明专利"),
           ("纹理", "90 款 / 7 系列"), ("防火", "A2-s1, d0"),
           ("出口", "50+ 国家"), ("员工", "60+ 人")],
    "ru": [("Основана", "2019"), ("Площадка", "20 000 м²"), ("Производственные линии", "24"),
           ("Месячная мощность", "600 000 м²"), ("Патенты", "16 изобретений"),
           ("Текстур", "90 / 7 серий"), ("Класс", "A2-s1, d0"),
           ("Экспорт", "50+ стран"), ("Сотрудников", "60+")],
    "ko": [("설립", "2019년"), ("부지", "20,000㎡"), ("생산 라인", "24개"),
           ("월 생산능력", "600,000㎡"), ("특허", "16건"),
           ("텍스처", "90종 / 7시리즈"), ("난연 등급", "A2-s1, d0"),
           ("수출", "50개국 이상"), ("임직원", "60명 이상")],
    "fr": [("Fondée", "2019"), ("Site", "20 000 m²"), ("Lignes de production", "24"),
           ("Capacité mensuelle", "600 000 m²"), ("Brevets", "16"),
           ("Textures", "90 / 7 séries"), ("Feu", "A2-s1, d0"),
           ("Export", "50+ pays"), ("Équipe", "60+ personnes")],
    "es": [("Fundación", "2019"), ("Planta", "20 000 m²"), ("Líneas de producción", "24"),
           ("Capacidad mensual", "600 000 m²"), ("Patentes", "16"),
           ("Texturas", "90 / 7 series"), ("Fuego", "A2-s1, d0"),
           ("Exportación", "50+ países"), ("Equipo", "60+ personas")],
    "ar": [("التأسيس", "2019"), ("المنشأة", "20,000 م²"), ("خطوط الإنتاج", "24"),
           ("الطاقة الشهرية", "600,000 م²"), ("براءات الاختراع", "16"),
           ("الخامات", "90 / 7 سلاسل"), ("الحريق", "A2-s1, d0"),
           ("التصدير", "أكثر من 50 دولة"), ("الفريق", "أكثر من 60 شخصًا")],
}

CONTACT_BLOCK = {
    "en": ("Visit or contact us", "Factory address", "Working hours", "Mon–Sat, 8:00–18:00 (GMT+8)"),
    "zh": ("联系我们或来厂参观", "工厂地址", "工作时间", "周一至周六 8:00–18:00（北京时间）"),
    "ru": ("Приезжайте или напишите", "Адрес завода", "Часы работы", "Пн–Сб, 8:00–18:00 (GMT+8)"),
    "ko": ("방문·문의 안내", "공장 주소", "업무 시간", "월–토 08:00–18:00 (GMT+8)"),
    "fr": ("Rendez-nous visite ou contactez-nous", "Adresse de l'usine", "Horaires", "Lun–sam, 8h00–18h00 (GMT+8)"),
    "es": ("Visítanos o contáctanos", "Dirección de la fábrica", "Horario", "Lun–sáb, 8:00–18:00 (GMT+8)"),
    "ar": ("تفضل بزيارتنا أو تواصل معنا", "عنوان المصنع", "ساعات العمل", "الاثنين–السبت 08:00–18:00 (GMT+8)"),
}


def about_page(lang):
    cfg, t = LANGS[lang], HEAD[lang]
    rel = cfg["rel"]
    org_name = ORG_ZH if lang == "zh" else ORG
    canon = BASE + "/" + (cfg["dir"] + "/" if cfg["dir"] else "") + "about"
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": cfg["nav"][0][0], "item": BASE + "/" + (cfg["dir"] + "/" if cfg["dir"] else "")},
                {"@type": "ListItem", "position": 2, "name": t["about_h1"], "item": canon}]},
            {"@type": "AboutPage", "name": t["about_h1"], "url": canon,
             "description": t["about_sub"], "inLanguage": cfg["html"],
             "about": {"@id": BASE + "/#organization"}},
            {"@type": ["Organization", "Manufacturer"], "@id": BASE + "/#organization", "name": org_name,
             "url": BASE, "foundingDate": "2019",
             "sameAs": ["https://gdfortunestone.en.alibaba.com", "https://wa.me/8613927320985", "https://www.fortuneflexiblestone.cn", "https://www.facebook.com/FortuneFlexibleStone"],
             "slogan": "Lightweight flexible stone (MCM) for global architecture",
             "knowsAbout": ["flexible stone", "MCM flexible stone", "modified clay material", "facade cladding",
                            "facade renovation", "flexible stone installation", "fire-rated wall panels",
                            "flexible stone veneer", "soft porcelain"],
             "foundingLocation": {"@type": "Place", "name": "Huizhou, Guangdong, China"},
             "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Flexible Stone Products", "itemListElement": [
                 {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "Flexible Stone Wall Panels"}},
                 {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "MCM Flexible Stone"}},
                 {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "Travertine Flexible Stone"}},
                 {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "Flexible Stone Facade Systems"}},
             ]}, "numberOfEmployees": {"@type": "QuantitativeValue", "minValue": 60},
             "address": {"@type": "PostalAddress", "streetAddress": "Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village",
                         "addressLocality": "Huizhou", "addressRegion": "Guangdong", "postalCode": "516100", "addressCountry": "CN"},
             "email": "jaysonlai@fortuneflexiblestone.com", "telephone": "+8613927320985"},
        ]
    }, ensure_ascii=False, indent=2)

    blocks = "".join(
        f"""    <section style="margin-bottom:34px">
      <h2 style="font-size:1.35rem;margin-bottom:10px">{h}</h2>
      <p style="color:#4A5568;line-height:1.85">{p}</p>
    </section>"""
        for h, p in ABOUT[lang]
    )
    facts = "".join(
        f'<div class="stat-item"><div class="stat-num" style="font-size:1.4rem">{v}</div><div class="stat-label">{k}</div></div>'
        for k, v in FACTS[lang]
    )
    cta_h, cta_p, cta_b = ABOUT_CTA[lang]
    cb = CONTACT_BLOCK[lang]

    html = head_html(lang, t["about_title"], t["about_sub"], "about", schema)
    html += f"""
<section class="page-header">
  <div class="container"><h1>{t['about_h1']}</h1><p>{t['about_sub']}</p></div>
</section>

<div class="section" style="padding-top:20px">
  <div class="container">
    <div class="breadcrumb"><a href="./">{cfg['nav'][0][0]}</a> / <span>{t['about_h1']}</span></div>

    <div class="company-grid" style="margin-bottom:40px">
      <div class="company-text">
        <div class="company-stats">{facts}</div>
      </div>
      <div class="company-image">
        <img src="{rel}images/factory/factory-01.jpg" alt="{org_name}" loading="lazy">
      </div>
    </div>

{blocks}

    <section style="margin-bottom:34px;padding:22px;background:#F8FAFC;border-radius:10px">
      <h2 style="font-size:1.2rem;margin-bottom:10px">{cb[0]}</h2>
      <p style="color:#4A5568;line-height:1.8;margin-bottom:6px"><strong>{cb[1]}:</strong> {ADDRESS_EN}</p>
      <p style="color:#4A5568;line-height:1.8"><strong>{cb[2]}:</strong> {cb[3]}</p>
      <p style="color:#4A5568;line-height:1.8;margin-top:8px">jaysonlai@fortuneflexiblestone.com · +86 13927320985 (WhatsApp)</p>
    </section>
  </div>
</div>

<section class="cta-bar">
  <div class="container">
    <h2>{cta_h}</h2>
    <p>{cta_p}</p>
    <a href="contact" class="btn btn-primary btn-lg">{cta_b}</a>
  </div>
</section>
"""
    html += footer_html(lang)
    write_page(lang, "about.html", html)


# ── privacy ─────────────────────────────────────────────────────────────────
PRIVACY = {
    "en": [
        ("What this policy covers",
         "This policy explains how Guangdong Fortune Stone New Material Co., Ltd handles personal data submitted through fortuneflexiblestone.com. It applies to the inquiry form, email and WhatsApp conversations that start from this site."),
        ("What we collect",
         "Through the inquiry form: your name, company name, email address, phone or WhatsApp number, country, interest category and message. Through WhatsApp or email: whatever you choose to send us. We do not run advertising trackers and we do not use cookies to profile visitors."),
        ("Why we use it",
         "Only to answer your inquiry: to quote prices, send samples, confirm specifications, arrange shipping and keep a record of the commercial relationship. We do not sell, rent or trade your data to anyone."),
        ("Who processes it",
         "The inquiry form is delivered by FormSubmit (formsubmit.co), which relays the message to our mailbox at Zoho Mail. The website is hosted on Cloudflare Pages. These providers process the data only to deliver and store it for us."),
        ("How long we keep it",
         "Inquiry records are kept for up to 24 months after the last contact, so we can pick up a project you paused. You can ask us to delete them sooner."),
        ("Your rights",
         "You may ask for a copy of the data we hold about you, ask us to correct or delete it, or object to being contacted again. Write to jaysonlai@fortuneflexiblestone.com and we will act within 30 days."),
        ("Changes",
         "If this policy changes we update the date below. Material changes affecting how we use your data will be communicated to active contacts by email."),
    ],
    "zh": [
        ("适用范围",
         "本政策说明广东鑫润石新材料有限公司如何处理通过 fortuneflexiblestone.com 提交的个人信息，适用于本站询盘表单、邮件及从本站开始的 WhatsApp 沟通。"),
        ("我们收集什么",
         "通过询盘表单：姓名、公司名称、邮箱、电话或 WhatsApp、国家/地区、咨询类型与留言内容；通过 WhatsApp 或邮件：您主动发送的内容。本站不投放广告追踪，也不使用 Cookie 对访客做画像。"),
        ("用途",
         "仅用于回复您的询盘：报价、寄样、确认规格、安排出货，并保留商业往来记录。我们不会出售、出租或交换您的数据。"),
        ("谁在处理",
         "询盘表单由 FormSubmit（formsubmit.co）转投至我们的 Zoho 企业邮箱；网站托管在 Cloudflare Pages。上述服务商仅为完成投递与存储而处理数据。"),
        ("保存期限",
         "询盘记录自最后一次联系起最多保留 24 个月，以便接续您搁置的项目；您也可以要求提前删除。"),
        ("您的权利",
         "您可要求查阅我们持有的您的数据、要求更正或删除，或要求不再联系。请致信 jaysonlai@fortuneflexiblestone.com，我们将在 30 天内处理。"),
        ("政策更新",
         "政策变更时我们会更新下方日期；若涉及数据使用方式的实质性变化，会通过邮件通知仍在联系的客户。"),
    ],
    "ru": [
        ("О чём эта политика",
         "Политика описывает, как Guangdong Fortune Stone New Material Co., Ltd обрабатывает персональные данные, отправленные через fortuneflexiblestone.com: форму запроса, электронную почту и переписку в WhatsApp, начатую с сайта."),
        ("Какие данные мы собираем",
         "В форме запроса: имя, компания, e-mail, телефон или WhatsApp, страна, категория интереса и текст сообщения. В WhatsApp и почте — то, что вы решите нам сообщить. Мы не используем рекламные трекеры и не строим профили посетителей."),
        ("Зачем мы их используем",
         "Только чтобы ответить на запрос: рассчитать цену, отправить образцы, подтвердить спецификацию, организовать отгрузку и вести историю сделки. Мы не продаём и не передаём данные третьим лицам."),
        ("Кто обрабатывает",
         "Форма отправляется через FormSubmit (formsubmit.co) на наш ящик Zoho Mail. Сайт размещён на Cloudflare Pages. Эти сервисы обрабатывают данные только для доставки и хранения."),
        ("Срок хранения",
         "Записи о запросах хранятся до 24 месяцев с момента последнего контакта, чтобы можно было вернуться к отложенному проекту. Вы можете попросить удалить их раньше."),
        ("Ваши права",
         "Вы вправе запросить копию своих данных, их исправление или удаление, а также отказаться от дальнейших контактов. Напишите на jaysonlai@fortuneflexiblestone.com — ответим в течение 30 дней."),
        ("Изменения",
         "При изменении политики обновляется дата ниже; о существенных изменениях сообщим активным контактам по e-mail."),
    ],
    "ko": [
        ("적용 범위",
         "본 방침은 Guangdong Fortune Stone New Material Co., Ltd.가 fortuneflexiblestone.com을 통해 수집한 개인정보를 어떻게 처리하는지 설명합니다. 사이트의 문의 양식, 이메일, WhatsApp 상담에 적용됩니다."),
        ("수집 항목",
         "문의 양식: 이름, 회사명, 이메일, 전화 또는 WhatsApp 번호, 국가, 문의 유형, 메시지. WhatsApp·이메일: 고객이 직접 보내신 내용. 본 사이트는 광고 추적 도구를 사용하지 않으며 방문자 프로파일링 쿠키를 쓰지 않습니다."),
        ("이용 목적",
         "문의 응대만을 위해 사용합니다. 견적 산출, 샘플 발송, 사양 확인, 출하 일정 조율, 거래 이력 관리가 포함됩니다. 고객 정보를 제3자에게 판매·대여·교환하지 않습니다."),
        ("처리 위탁",
         "문의 양식은 FormSubmit(formsubmit.co)을 통해 Zoho Mail로 전달되며, 웹사이트는 Cloudflare Pages에 호스팅됩니다. 해당 서비스는 전달과 보관 목적으로만 데이터를 처리합니다."),
        ("보관 기간",
         "문의 기록은 마지막 연락일로부터 최대 24개월 보관하여 보류된 프로젝트를 이어갈 수 있도록 합니다. 더 이른 삭제를 요청하실 수 있습니다."),
        ("고객의 권리",
         "보관 중인 정보의 열람, 정정, 삭제, 추가 연락 중단을 요청하실 수 있습니다. jaysonlai@fortuneflexiblestone.com으로 연락 주시면 30일 이내 처리합니다."),
        ("방침 변경",
         "방침이 변경되면 하단 날짜를 갱신합니다. 데이터 이용 방식에 중대한 변경이 있으면 거래 중인 고객에게 이메일로 안내드립니다."),
    ],

    "fr": [
        ("Ce que couvre cette politique", "Cette politique explique comment Guangdong Fortune Stone New Material Co., Ltd traite les données personnelles soumises via fortuneflexiblestone.com. Elle s'applique au formulaire de demande, aux emails et aux conversations WhatsApp démarrées depuis ce site."),
        ("Ce que nous collectons", "Via le formulaire : votre nom, société, email, téléphone ou WhatsApp, pays, catégorie d'intérêt et message. Via WhatsApp ou email : ce que vous choisissez de nous envoyer. Nous n'utilisons pas de traceurs publicitaires ni de cookies de profilage."),
        ("Pourquoi nous les utilisons", "Uniquement pour répondre à votre demande : chiffrer, envoyer des échantillons, confirmer les spécifications, organiser l'expédition et conserver la relation commerciale. Nous ne vendons, louons ni échangeons vos données."),
        ("Qui les traite", "Le formulaire est transmis par FormSubmit (formsubmit.co) vers notre boîte Zoho Mail. Le site est hébergé sur Cloudflare Pages. Ces prestataires traitent les données uniquement pour la livraison et le stockage."),
        ("Durée de conservation", "Les demandes sont conservées jusqu'à 24 mois après le dernier contact, pour reprendre un projet interrompu. Vous pouvez demander une suppression plus tôt."),
        ("Vos droits", "Vous pouvez demander une copie, la correction ou la suppression de vos données, ou refuser d'être recontacté. Écrivez à jaysonlai@fortuneflexiblestone.com ; nous répondons sous 30 jours."),
        ("Modifications", "Si cette politique change, la date ci-dessous est mise à jour. Les changements importants seront communiqués par email aux contacts actifs."),
    ],
    "es": [
        ("Qué cubre esta política", "Esta política explica cómo Guangdong Fortune Stone New Material Co., Ltd trata los datos personales enviados a través de fortuneflexiblestone.com. Aplica al formulario de consulta, a los correos y a las conversaciones de WhatsApp iniciadas desde este sitio."),
        ("Qué recopilamos", "Mediante el formulario: nombre, empresa, email, teléfono o WhatsApp, país, categoría de interés y mensaje. Mediante WhatsApp o correo: lo que decidas enviarnos. No usamos rastreadores publicitarios ni cookies de perfilado."),
        ("Por qué los usamos", "Solo para responder a tu consulta: cotizar, enviar muestras, confirmar especificaciones, organizar el envío y conservar la relación comercial. No vendemos, alquilamos ni intercambiamos tus datos."),
        ("Quién los procesa", "El formulario se entrega mediante FormSubmit (formsubmit.co) a nuestro buzón de Zoho Mail. El sitio está alojado en Cloudflare Pages. Estos proveedores procesan los datos solo para entrega y almacenamiento."),
        ("Cuánto los conservamos", "Las consultas se conservan hasta 24 meses tras el último contacto, para retomar un proyecto pausado. Puedes pedir que se eliminen antes."),
        ("Tus derechos", "Puedes solicitar una copia, la corrección o la eliminación de tus datos, u oponerte a ser contactado de nuevo. Escribe a jaysonlai@fortuneflexiblestone.com y actuaremos en 30 días."),
        ("Cambios", "Si esta política cambia, se actualiza la fecha abajo. Los cambios importantes se comunicarán por correo a los contactos activos."),
    ],
    "ar": [
        ("ما الذي تغطيه هذه السياسة", "توضح هذه السياسة كيفية تعامل Guangdong Fortune Stone New Material Co., Ltd مع البيانات الشخصية المقدمة عبر fortuneflexiblestone.com. تنطبق على نموذج الاستفسار والبريد الإلكتروني ومحادثات واتساب التي تبدأ من هذا الموقع."),
        ("ما الذي نجمعه", "عبر النموذج: الاسم واسم الشركة والبريد الإلكتروني والهاتف أو واتساب والدولة وفئة الاهتمام والرسالة. عبر واتساب أو البريد: ما تختار إرساله. لا نستخدم أدوات تتبع إعلانية ولا ملفات تعريف الارتباط لتحليل الزوار."),
        ("لماذا نستخدمها", "فقط للرد على استفسارك: التسعير وإرسال العينات وتأكيد المواصفات وترتيب الشحن وحفظ سجل العلاقة التجارية. لا نبيع بياناتك أو نؤجرها أو نتبادلها مع أي طرف."),
        ("من يعالجها", "يُسلَّم النموذج عبر FormSubmit (formsubmit.co) إلى بريدنا في Zoho Mail. الموقع مستضاف على Cloudflare Pages. يعالج هؤلاء المزودون البيانات فقط للتسليم والتخزين."),
        ("مدة الاحتفاظ", "تُحفظ الاستفسارات حتى 24 شهرًا بعد آخر تواصل لمواصلة مشروع توقف. يمكنك طلب حذفها قبل ذلك."),
        ("حقوقك", "يمكنك طلب نسخة من بياناتك أو تصحيحها أو حذفها، أو الاعتراض على التواصل مجددًا. راسلنا على jaysonlai@fortuneflexiblestone.com وسنتصرف خلال 30 يومًا."),
        ("التغييرات", "إذا تغيرت هذه السياسة نحدّث التاريخ أدناه. وسيُبلَّغ العملاء النشطون بالتغييرات الجوهرية عبر البريد الإلكتروني."),
    ],
}

PRIVACY_TITLE = {
    "en": ("What this policy covers", "What we collect", "Why we use it", "Who processes it",
           "How long we keep it", "Your rights", "Changes"),
}


def privacy_page(lang):
    cfg, t = LANGS[lang], HEAD[lang]
    rel = cfg["rel"]
    canon = BASE + "/" + (cfg["dir"] + "/" if cfg["dir"] else "") + "privacy"
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": cfg["nav"][0][0], "item": BASE + "/" + (cfg["dir"] + "/" if cfg["dir"] else "")},
                {"@type": "ListItem", "position": 2, "name": t["privacy_h1"], "item": canon}]},
            {"@type": "WebPage", "name": t["privacy_h1"], "url": canon,
             "description": t["privacy_sub"], "inLanguage": cfg["html"]},
        ]
    }, ensure_ascii=False, indent=2)

    blocks = "".join(
        f"""    <section style="margin-bottom:28px">
      <h2 style="font-size:1.15rem;margin-bottom:8px">{h}</h2>
      <p style="color:#4A5568;line-height:1.85">{p}</p>
    </section>"""
        for h, p in PRIVACY[lang]
    )
    today = datetime.now().strftime("%Y-%m-%d")

    html = head_html(lang, t["privacy_title"], t["privacy_sub"], "privacy", schema)
    html += f"""
<section class="page-header">
  <div class="container"><h1>{t['privacy_h1']}</h1><p>{t['privacy_sub']}</p></div>
</section>

<div class="section" style="padding-top:20px">
  <div class="container" style="max-width:820px">
    <div class="breadcrumb"><a href="./">{cfg['nav'][0][0]}</a> / <span>{t['privacy_h1']}</span></div>
    <p style="color:#9CA3AF;font-size:0.9rem;margin-bottom:28px">{t['updated']}: {today}</p>
{blocks}
    <p style="color:#4A5568;line-height:1.85">Guangdong Fortune Stone New Material Co., Ltd · {ADDRESS_EN} · jaysonlai@fortuneflexiblestone.com</p>
  </div>
</div>
"""
    html += footer_html(lang)
    write_page(lang, "privacy.html", html)


def main():
    for lang in LANGS:
        certificates_page(lang)
        about_page(lang)
        privacy_page(lang)
    print("Generated certificates.html + about.html + privacy.html for en/zh/ru/ko")


if __name__ == "__main__":
    main()
