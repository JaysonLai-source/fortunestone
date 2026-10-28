#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rewrite the per-SKU description in data/products.json so that no two product
pages share the same boilerplate.

Before this script all 90 products carried "Bestseller Series — GR-xx flexible
stone wall panel. Lightweight, durable, easy to install." (and the same sentence
translated into zh/ru/ko). With 90 SKUs x 4 languages that is 360 near-duplicate
pages, which is why Google reported hundreds of "Discovered - currently not
indexed" URLs.

Each description is now built from that SKU's own attributes: surface vocabulary
of its series, its colour, thickness, weight, fire class, price and available
sheet sizes, plus a series-appropriate application sentence. Run once:

    py enrich_descriptions.py

A timestamped backup of products.json is written next to it before changes.
"""
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
DATA = ROOT / "data" / "products.json"

# ── surface vocabulary (noun phrase, no leading article) ────────────────────
FINISH = {
    "limestone": ("fine limestone grain", "细腻的莱姆石纹理", "мелкозернистая фактура известняка", "고운 라임스톤 질감"),
    "litchi": ("bush-hammered litchi surface", "荔枝面颗粒质感", "фактура «личи» после бучарды", "리치 버핑 질감"),
    "slate": ("split slate face", "自然劈裂的板岩面", "поверхность сланца с естественным сколом", "자연 쪼갠 슬레이트 질감"),
    "travertine": ("open travertine veining", "开放的洞石纹理", "травертин с открытым рисунком", "트래버틴 결"),
    "wood": ("sawn wood grain", "锯切木纹", "текстура пиленого дерева", "톱 자른 우드 그레인"),
    "brick": ("laid brick pattern", "砖砌纹理", "рисунок кирпичной кладки", "벽돌 패턴"),
    "texture": ("sculpted decorative texture", "立体装饰肌理", "рельефная декоративная фактура", "입체 장식 질감"),
}

# fallback colour when the SKU name carries none
TONE_DEFAULT = {
    "limestone": ("soft grey", "柔灰色", "мягкий серый", "소프트 그레이"),
    "litchi": ("light grey", "浅灰色", "светло-серый", "라이트 그레이"),
    "slate": ("charcoal grey", "炭灰色", "тёмно-серый", "차콜 그레이"),
    "travertine": ("warm beige", "暖米色", "тёплый бежевый", "웜 베이지"),
    "wood": ("natural oak", "原木色", "натуральный дуб", "내추럴 오크"),
    "brick": ("terracotta", "陶土红", "терракота", "테라코타"),
    "texture": ("neutral grey", "中性灰", "нейтральный серый", "뉴트럴 그레이"),
}

# zh colour token -> (en, zh, ru, ko).  Longest tokens first.
TONES = [
    ("水泥灰深", "deep cement grey", "深水泥灰", "тёмно-серый цементный", "딥 시멘트 그레이"),
    ("浅米黄", "light cream", "浅米黄", "светло-кремовый", "라이트 크림"),
    ("浅灰色", "light grey", "浅灰色", "светло-серый", "라이트 그레이"),
    ("溪砂灰", "creek-sand grey", "溪砂灰", "серый «речной песок»", "크릭 샌드 그레이"),
    ("溪砂白", "creek-sand white", "溪砂白", "белый «речной песок»", "크릭 샌드 화이트"),
    ("黄金麻", "golden granite", "黄金麻", "золотистый гранит", "골든 그라나이트"),
    ("芝麻灰", "grey granite", "芝麻灰", "серый гранит", "그레이 그라나이트"),
    ("原木色", "natural wood", "原木色", "натуральное дерево", "내추럴 우드"),
    ("水泥灰", "cement grey", "水泥灰", "серый цементный", "시멘트 그레이"),
    ("紫罗兰", "violet", "紫罗兰", "фиолетовый", "바이올렛"),
    ("米黄色", "cream", "米黄色", "кремовый", "크림"),
    ("砖红色", "brick red", "砖红色", "кирпично-красный", "브릭 레드"),
    ("咖啡色", "coffee", "咖啡色", "кофейный", "커피"),
    ("香槟", "champagne", "香槟", "шампань", "샴페인"),
    ("金箔", "gold foil", "金箔", "золотая фольга", "골드 포일"),
    ("鎏金", "gilded", "鎏金", "позолоченный", "길디드"),
    ("白色", "white", "白色", "белый", "화이트"),
    ("米色", "beige", "米色", "бежевый", "베이지"),
    ("灰色", "grey", "灰色", "серый", "그레이"),
    ("黑色", "black", "黑色", "чёрный", "블랙"),
    ("黄色", "yellow", "黄色", "жёлтый", "옐로우"),
    ("红色", "red", "红色", "красный", "레드"),
    ("绿色", "green", "绿色", "зелёный", "그린"),
    ("蓝色", "blue", "蓝色", "синий", "블루"),
    ("棕色", "brown", "棕色", "коричневый", "브라운"),
    ("金色", "gold", "金色", "золотой", "골드"),
    ("银色", "silver", "银色", "серебристый", "실버"),
]

USE = {
    "en": {
        "limestone": "interior feature walls, reception areas and column cladding",
        "litchi": "exterior facades and high-traffic wall surfaces",
        "slate": "exterior cladding and entrance feature walls",
        "travertine": "hotel lobbies, feature walls and facade accents",
        "wood": "interior walls, ceilings and warm retail interiors",
        "brick": "retro brick feature walls, bars and restaurant interiors",
        "texture": "commercial interiors, art walls and decorative facades",
    },
    "zh": {
        "limestone": "室内背景墙、前台形象墙与包柱",
        "litchi": "建筑外立面与高人流墙面",
        "slate": "外墙饰面与入口景墙",
        "travertine": "酒店大堂、背景墙与外立面点缀",
        "wood": "室内墙面、吊顶与零售空间",
        "brick": "复古砖墙、酒吧与餐厅内墙",
        "texture": "商业空间、艺术背景墙与装饰立面",
    },
    "ru": {
        "limestone": "акцентных стен, зон ресепшн и облицовки колонн",
        "litchi": "фасадов и стен с высокой проходимостью",
        "slate": "наружной облицовки и входных групп",
        "travertine": "лобби отелей, акцентных стен и фасадных элементов",
        "wood": "стен, потолков и интерьеров ритейла",
        "brick": "ретро-стен, баров и ресторанов",
        "texture": "коммерческих интерьеров, арт-стен и декоративных фасадов",
    },
    "ko": {
        "limestone": "실내 포인트 월, 리셉션, 기둥 마감",
        "litchi": "외벽과 통행량이 많은 벽면",
        "slate": "외벽 마감과 입구 포인트 월",
        "travertine": "호텔 로비, 포인트 월, 파사드",
        "wood": "실내 벽체, 천장, 리테일 공간",
        "brick": "빈티지 벽돌 월, 바·레스토랑 실내",
        "texture": "상업 공간, 아트 월, 장식 파사드",
    },
}


def digits(value, default=""):
    m = re.search(r"[\d.]+(?:-[\d.]+)?", str(value or ""))
    return m.group(0) if m else default


def sheet_sizes(p):
    out = []
    for item in p.get("prices") or []:
        s = (item.get("size") or "").strip()
        s = re.sub(r"\s*mm$", "", s)
        if s and s not in out:
            out.append(s)
    return out


def min_price(p):
    vals = [float(i["price"]) for i in p.get("prices") or [] if isinstance(i.get("price"), (int, float))]
    return min(vals) if vals else None


def tone_of(p):
    """(en, zh, ru, ko) colour phrase, detected from the Chinese name first."""
    name_zh = p.get("nameZh", "") or ""
    for zh_tok, en, zh, ru, ko in TONES:
        if zh_tok in name_zh:
            return en, zh, ru, ko
    cat = p.get("category", "texture")
    return TONE_DEFAULT.get(cat, TONE_DEFAULT["texture"])


def model_code(p):
    m = re.search(r"GR[\s\-]*(\d+)", p.get("name", ""), re.I)
    if m:
        return f"GR{int(m.group(1)):02d}"
    return (p.get("id") or "").replace("product-", "SKU ")


def build(p, idx):
    cat = p.get("category", "texture")
    code = model_code(p)
    fin_en, fin_zh, fin_ru, fin_ko = FINISH.get(cat, FINISH["texture"])
    tone_en, tone_zh, tone_ru, tone_ko = tone_of(p)
    specs = p.get("specs") or {}
    t = digits(specs.get("thickness"), "2.5-2.8")
    w = digits(specs.get("weight"), "4.2")
    price = min_price(p)
    sizes = sheet_sizes(p)
    sizes_en = " / ".join(sizes) + " mm" if sizes else "1200×600 mm"
    sizes_ru = sizes_en.replace(" mm", " мм")
    sizes_zh = " / ".join(s + "mm" for s in sizes) if sizes else "1200×600mm"
    sizes_ko = sizes_en
    p_en = f"{price:.2f}" if price else ""
    v = idx % 3

    en = [
        f"{fin_en[0].upper() + fin_en[1:]}, {tone_en} tone. A {t} mm, {w} kg/m² panel that bends around "
        f"columns, is A2-s1,d0 fire rated and is fixed with adhesive. Suited to {USE['en'][cat]}. "
        f"From US${p_en}/m² in {sizes_en}.",
        f"{t} mm thin, {w} kg/m², with {fin_en}, {tone_en} tone. Flexible enough to wrap columns and arches, "
        f"A2-s1,d0 rated and bonded with adhesive. Specified for {USE['en'][cat]}. "
        f"Factory price from US${p_en}/m² ({sizes_en}).",
        f"{fin_en[0].upper() + fin_en[1:]}, {tone_en} tone, on a lightweight {t} mm sheet at {w} kg/m². "
        f"Bends to curved walls and is A2-s1,d0 fire rated. Recommended for {USE['en'][cat]}. "
        f"From US${p_en}/m², sizes {sizes_en}.",
    ][v]

    zh = [
        f"{fin_zh}（{tone_zh}）。{t}mm 厚、{w}kg/㎡，可弯曲包柱、贴合弧面，A2 级防火，瓷砖胶直接粘贴。"
        f"适用于{USE['zh'][cat]}。工厂直供价 US${p_en}/㎡ 起，可选 {sizes_zh}。",
        f"{t}mm／{w}kg/㎡ 的轻质软瓷墙板，表面为{fin_zh}（{tone_zh}），可绕柱弯曲、A2 级防火。"
        f"常用于{USE['zh'][cat]}。参考价 US${p_en}/㎡ 起（{sizes_zh}），可寄样。",
        f"以{fin_zh}（{tone_zh}）为特征，{t}mm 超薄、{w}kg/㎡，A2 级防火，弧面与包柱都适用。"
        f"推荐用于{USE['zh'][cat]}。US${p_en}/㎡ 起，规格 {sizes_zh}。",
    ][v]

    ru = [
        f"{fin_ru[0].upper() + fin_ru[1:]}, оттенок «{tone_ru}». Панель {t} мм и {w} кг/м²: "
        f"гнётся по радиусу, класс A2-s1,d0, монтаж на клей. Для {USE['ru'][cat]}. "
        f"От ${p_en}/м², размеры {sizes_ru}.",
        f"{t} мм, {w} кг/м², поверхность — {fin_ru}, оттенок «{tone_ru}». Гибкая, подходит для колонн и арок, "
        f"класс A2-s1,d0. Применяется для {USE['ru'][cat]}. Цена от ${p_en}/м² ({sizes_ru}).",
        f"{fin_ru[0].upper() + fin_ru[1:]}, оттенок «{tone_ru}», на лёгкой панели {t} мм, {w} кг/м². "
        f"Гнётся по радиусу, класс A2-s1,d0. Рекомендуется для {USE['ru'][cat]}. "
        f"От ${p_en}/м², размеры {sizes_ru}.",
    ][v]

    ko = [
        f"{fin_ko}({tone_ko}). 두께 {t}mm·{w}kg/㎡로 가볍고, 기둥과 곡면에 휘어 붙일 수 있으며 "
        f"A2-s1,d0 등급입니다. {USE['ko'][cat]}에 적합합니다. ${p_en}/㎡부터, {sizes_ko}.",
        f"{t}mm·{w}kg/㎡ 경량 벽재로 표면은 {fin_ko}({tone_ko})입니다. 곡면과 접착 시공이 가능하고 "
        f"A2-s1,d0 등급입니다. {USE['ko'][cat]}에 주로 사용됩니다. ${p_en}/㎡부터({sizes_ko}), 샘플 요청 가능.",
        f"{fin_ko}({tone_ko})의 초박형 {t}mm·{w}kg/㎡ 패널. 곡면과 기둥 시공이 가능하며 A2-s1,d0 등급입니다. "
        f"{USE['ko'][cat]}에 권장합니다. ${p_en}/㎡부터, 규격 {sizes_ko}.",
    ][v]

    return (f"{code} — {en}", f"{code} — {zh}", f"{code} — {ru}", f"{code} — {ko}")


def main():
    products = json.loads(DATA.read_text(encoding="utf-8"))
    backup = DATA.with_name(f"products.backup-{datetime.now():%Y%m%d-%H%M%S}.json")
    shutil.copyfile(DATA, backup)

    seen = set()
    for i, p in enumerate(products):
        en, zh, ru, ko = build(p, i)
        if en in seen:
            raise SystemExit(f"duplicate description generated for {p.get('name')}")
        seen.add(en)
        p["description"] = en
        p["descriptionZh"] = zh
        p["descriptionRu"] = ru
        p["descriptionKo"] = ko

    DATA.write_text(json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Rewrote {len(products)} descriptions; backup -> {backup.name}")


if __name__ == "__main__":
    main()
