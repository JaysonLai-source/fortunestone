#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add French, Spanish and Arabic localisation to data/products.json.

For each of the 90 SKUs this writes:
  nameFr/descriptionFr/categoryLabelFr
  nameEs/descriptionEs/categoryLabelEs
  nameAr/descriptionAr/categoryLabelAr

Slugs stay English (slugify(p["name"])), so localised names are display-only
and never break existing URLs. Run once:

    py add_langs.py

A timestamped backup of products.json is written before changes.
"""
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
DATA = ROOT / "data" / "products.json"

SERIES = {
    "fr": {"limestone": "Calcaire", "litchi": "Litchi", "slate": "Ardoise",
           "travertine": "Travertin", "wood": "Bois", "brick": "Brique", "texture": "Texture"},
    "es": {"limestone": "Caliza", "litchi": "Lichi", "slate": "Pizarra",
           "travertine": "Travertino", "wood": "Madera", "brick": "Ladrillo", "texture": "Textura"},
    "ar": {"limestone": "حجر جيري", "litchi": "ليتشي", "slate": "أردواز",
           "travertine": "ترافرتين", "wood": "خشب", "brick": "طوب", "texture": "خامة"},
}

CATLABEL = {
    "fr": {"limestone": "Texture calcaire", "litchi": "Texture litchi", "slate": "Texture ardoise",
           "travertine": "Texture travertin", "wood": "Texture bois", "brick": "Texture brique",
           "texture": "Collection Textures"},
    "es": {"limestone": "Textura caliza", "litchi": "Textura lichi", "slate": "Textura pizarra",
           "travertine": "Textura travertino", "wood": "Textura madera", "brick": "Textura ladrillo",
           "texture": "Colección Texturas"},
    "ar": {"limestone": "خامة حجر جيري", "litchi": "خامة ليتشي", "slate": "خامة أردواز",
           "travertine": "خامة ترافرتين", "wood": "خامة خشب", "brick": "خامة طوب",
           "texture": "مجموعة الخامات"},
}

FINISH = {
    "fr": {"limestone": "grain fin de calcaire", "litchi": "surface litchi bouchardée",
           "slate": "face d'ardoise fendue", "travertine": "veinage de travertin ouvert",
           "wood": "grain de bois scié", "brick": "motif de brique", "texture": "texture décorative sculptée"},
    "es": {"limestone": "grano fino de caliza", "litchi": "superficie litchi abujardada",
           "slate": "cara de pizarra partida", "travertine": "veteado de travertino abierto",
           "wood": "veta de madera aserrada", "brick": "patrón de ladrillo", "texture": "textura decorativa esculpida"},
    "ar": {"limestone": "حبيبات دقيقة من الحجر الجيري", "litchi": "سطح ليتشي مُنقّر",
           "slate": "وجه أردواز مشقوق", "travertine": "عروق ترافرتين مفتوحة",
           "wood": "عروق خشب منشور", "brick": "نمط طوب", "texture": "خامة زخرفية منحوتة"},
}

TONE_DEFAULT = {
    "fr": {"limestone": "gris doux", "litchi": "gris clair", "slate": "gris anthracite",
           "travertine": "beige chaud", "wood": "chêne naturel", "brick": "terre cuite", "texture": "gris neutre"},
    "es": {"limestone": "gris suave", "litchi": "gris claro", "slate": "gris carbón",
           "travertine": "beige cálido", "wood": "roble natural", "brick": "terracota", "texture": "gris neutro"},
    "ar": {"limestone": "رمادي ناعم", "litchi": "رمادي فاتح", "slate": "رمادي فحمي",
           "travertine": "بيج دافئ", "wood": "بلوط طبيعي", "brick": "طيني", "texture": "رمادي محايد"},
}

# zh colour token -> (fr, es, ar)
TONES = [
    ("水泥灰深", "gris ciment foncé", "gris cemento oscuro", "رمادي أسمنتي داكن"),
    ("浅米黄", "crème clair", "crema claro", "كريمي فاتح"),
    ("浅灰色", "gris clair", "gris claro", "رمادي فاتح"),
    ("溪砂灰", "gris sable de rivière", "gris arena de río", "رمادي رمل النهر"),
    ("溪砂白", "blanc sable de rivière", "blanco arena de río", "أبيض رمل النهر"),
    ("黄金麻", "granit doré", "granito dorado", "جرانيت ذهبي"),
    ("芝麻灰", "granit gris", "granito gris", "جرانيت رمادي"),
    ("原木色", "bois naturel", "madera natural", "خشب طبيعي"),
    ("水泥灰", "gris ciment", "gris cemento", "رمادي أسمنتي"),
    ("紫罗兰", "violet", "violeta", "بنفسجي"),
    ("米黄色", "crème", "crema", "كريمي"),
    ("砖红色", "rouge brique", "rojo ladrillo", "أحمر طوبي"),
    ("咖啡色", "café", "café", "بني قهوة"),
    ("香槟", "champagne", "champán", "شمبانيا"),
    ("金箔", "feuille d'or", "pan de oro", "رقائق ذهب"),
    ("鎏金", "doré", "dorado", "مذهّب"),
    ("白色", "blanc", "blanco", "أبيض"),
    ("米色", "beige", "beige", "بيج"),
    ("灰色", "gris", "gris", "رمادي"),
    ("黑色", "noir", "negro", "أسود"),
    ("黄色", "jaune", "amarillo", "أصفر"),
    ("红色", "rouge", "rojo", "أحمر"),
    ("绿色", "vert", "verde", "أخضر"),
    ("蓝色", "bleu", "azul", "أزرق"),
    ("棕色", "brun", "marrón", "بني"),
    ("金色", "or", "oro", "ذهبي"),
    ("银色", "argent", "plata", "فضي"),
]

USE = {
    "fr": {
        "limestone": "murs d'accent intérieurs, zones de réception et habillage de colonnes",
        "litchi": "façades extérieures et surfaces murales à fort passage",
        "slate": "revêtements extérieurs et murs d'entrée",
        "travertine": "halls d'hôtel, murs d'accent et accents de façade",
        "wood": "murs intérieurs, plafonds et commerces chaleureux",
        "brick": "murs de briques rétro, bars et restaurants",
        "texture": "intérieurs commerciaux, murs d'art et façades décoratives",
    },
    "es": {
        "limestone": "muros de acento interiores, recepciones y revestimiento de columnas",
        "litchi": "fachadas exteriores y superficies de alto tránsito",
        "slate": "revestimientos exteriores y muros de entrada",
        "travertine": "lobbies de hotel, muros de acento y detalles de fachada",
        "wood": "muros interiores, techos y comercios cálidos",
        "brick": "muros de ladrillo retro, bares y restaurantes",
        "texture": "interiores comerciales, muros artísticos y fachadas decorativas",
    },
    "ar": {
        "limestone": "الجدران الداخلية المميزة ومناطق الاستقبال وتكسية الأعمدة",
        "litchi": "الواجهات الخارجية وأسطح الجدران كثيفة الاستخدام",
        "slate": "التكسيات الخارجية وجدران المداخل",
        "travertine": "ردهات الفنادق والجدران المميزة وواجهات بارزة",
        "wood": "الجدران الداخلية والأسقف والمتاجر الدافئة",
        "brick": "جدران الطوب الرجعية والبارات والمطاعم",
        "texture": "المساحات التجارية والجدران الفنية والواجهات الزخرفية",
    },
}

# english base name (lowercase, GR code removed) -> (fr, es, ar)
NAME_MAP = {
    "limestone-white": ("Calcaire blanc", "Caliza blanca", "حجر جيري أبيض"),
    "slate-white": ("Ardoise blanche", "Pizarra blanca", "أردواز أبيض"),
    "dacite white": ("Dacite blanche", "Dacita blanca", "داسيت أبيض"),
    "travertine-white": ("Travertin blanc", "Travertino blanco", "ترافرتين أبيض"),
    "litchi-white": ("Litchi blanc", "Lichi blanco", "ليتشي أبيض"),
    "flooring limestone mr-121": ("Calcaire sol MR-121", "Caliza suelo MR-121", "حجر جيري للأرضيات MR-121"),
    # texture collection series
    "sand panel 02": ("Panneau sable 02", "Panel arena 02", "لوح رملي 02"),
    "cement board 02": ("Panneau ciment 02", "Panel cemento 02", "لوح أسمنتي 02"),
    "travertine mosaic 01": ("Mosaïque travertin 01", "Mosaico travertino 01", "فسيفساء ترافرتين 01"),
    "travertine mosaic 02": ("Mosaïque travertin 02", "Mosaico travertino 02", "فسيفساء ترافرتين 02"),
    "round linear stone": ("Pierre linéaire ronde", "Piedra lineal redonda", "حجر خطي دائري"),
    "square linear stone": ("Pierre linéaire carrée", "Piedra lineal cuadrada", "حجر خطي مربع"),
    "stacked stones-white": ("Pierres empilées blanc", "Piedras apiladas blanco", "أحجار متراصة أبيض"),
    "travertine mosaic-white": ("Mosaïque travertin blanc", "Mosaico travertino blanco", "فسيفساء ترافرتين أبيض"),
    "cloth pattern light yellow": ("Motif toile jaune clair", "Patrón tela amarillo claro", "نقشة قماش أصفر فاتح"),
    "coarse-grained slate goldstone marble": ("Ardoise granit doré à gros grain", "Pizarra granito dorado de grano grueso", "أردواز ذهبي خشن الحبيبات"),
    "star moon stone gilded": ("Pierre étoile lune dorée", "Piedra estrella luna dorada", "حجر نجمة قمر مذهّب"),
    "wave board cement 02": ("Panneau ondulé ciment 02", "Panel ondulado cemento 02", "لوح مموج أسمنتي 02"),
    "sawing wood texture-light yellow": ("Texture bois scié jaune clair", "Textura madera aserrada amarillo claro", "خامة خشب منشور أصفر فاتح"),
    "firecrackers texture-red": ("Texture pétards rouge", "Textura petardos rojo", "خامة مفرقعات أحمر"),
    "foamed aluminum silver color": ("Aluminium expansé argenté", "Aluminio espumado plata", "ألومنيوم رغوي فضي"),
    "linen weaving": ("Tissage lin", "Tejido lino", "نسيج كتان"),
    "stone slabs light grey": ("Dalles de pierre gris clair", "Losas de piedra gris claro", "ألواح حجرية رمادي فاتح"),
    "sandstone mosaics light gray": ("Mosaïque grès gris clair", "Mosaico arenisca gris claro", "فسيفساء حجر رملي رمادي فاتح"),
    "ridge stone white": ("Pierre à arêtes blanc", "Piedra cresta blanco", "حجر حرف أبيض"),
    "shale-white": ("Schiste blanc", "Pizarra blanca", "شيل أبيض"),
    "linen weaving (coarse)-white": ("Tissage lin grossier blanc", "Tejido lino grueso blanco", "نسيج كتان خشن أبيض"),
    "linen weaving (coarse)-yellow": ("Tissage lin grossier jaune", "Tejido lino grueso amarillo", "نسيج كتان خشن أصفر"),
    "linen weaving (coarse)-grey": ("Tissage lin grossier gris", "Tejido lino grueso gris", "نسيج كتان خشن رمادي"),
    "new linear stone": ("Nouvelle pierre linéaire", "Nueva piedra lineal", "حجر خطي جديد"),
    "cement pouring board medium gray": ("Panneau coulé ciment gris moyen", "Panel vertido cemento gris medio", "لوح صب أسمنتي رمادي متوسط"),
    "splicing travertine": ("Travertin assemblé", "Travertino ensamblado", "ترافرتين مُجمّع"),
    "rammed earth slab": ("Dalle terre compactée", "Losa tierra compactada", "لوح أرض مدكوكة"),
    "charred wood": ("Bois brûlé", "Madera carbonizada", "خشب محروق"),
    "rough-faced granite": ("Granit à face brute", "Granito cara rugosa", "جرانيت خشن الوجه"),
    "pine wood texture tr-121": ("Texture bois de pin TR-121", "Textura madera de pino TR-121", "خامة خشب صنوبر TR-121"),
}


def split_name(name):
    m = re.search(r"\s*(GR[\s\-]*\d+)\s*$", name or "", re.I)
    if m:
        return (name[: m.start()].strip(), m.group(1))
    return (name or "").strip(), ""


def localized_name(p, lang):
    base, gr = split_name(p["name"])
    key = base.lower().strip()
    if key in NAME_MAP:
        out = NAME_MAP[key][{"fr": 0, "es": 1, "ar": 2}[lang]]
        return out + (" " + gr if gr else "")
    # composable: leading series word(s) + code
    b = base.lower()
    cat = p.get("category", "texture")
    prefixes = {
        "limestone": ["limestone"], "litchi": ["litchi"], "slate": ["slate"],
        "travertine": ["travertine"], "wood": ["wood texture", "wood"], "brick": ["brick"],
    }
    code = ""
    for w in prefixes.get(cat, []):
        if b.startswith(w):
            code = base[len(w):].strip()
            break
    if not code:
        code = base
    return f"{SERIES[lang][cat]} {code}" + (" " + gr if gr else "")


def digits(value, default=""):
    m = re.search(r"[\d.]+(?:-[\d.]+)?", str(value or ""))
    return m.group(0) if m else default


def sheet_sizes(p):
    out = []
    for item in p.get("prices") or []:
        s = re.sub(r"\s*mm$", "", (item.get("size") or "").strip())
        if s and s not in out:
            out.append(s)
    return out


def min_price(p):
    vals = [float(i["price"]) for i in p.get("prices") or [] if isinstance(i.get("price"), (int, float))]
    return min(vals) if vals else None


def tone_of(p, lang):
    name_zh = p.get("nameZh", "") or ""
    idx = {"fr": 1, "es": 2, "ar": 3}[lang]
    for tok, fr, es, ar in TONES:
        if tok in name_zh:
            return [None, fr, es, ar][idx]
    return TONE_DEFAULT[lang].get(p.get("category", "texture"), TONE_DEFAULT[lang]["texture"])


def desc(p, lang, idx):
    cat = p.get("category", "texture")
    fin = FINISH[lang][cat]
    tone = tone_of(p, lang)
    specs = p.get("specs") or {}
    t = digits(specs.get("thickness"), "2.5-2.8")
    w = digits(specs.get("weight"), "4.2")
    price = min_price(p)
    sizes = sheet_sizes(p)
    code = re.search(r"GR[\s\-]*(\d+)", p.get("name", ""), re.I)
    code = f"GR{int(code.group(1)):02d}" if code else p.get("id", "")
    if lang == "fr":
        sizes_t = " / ".join(sizes) + " mm" if sizes else "1200×600 mm"
        unit = "kg/m²"
        pstr = f"{price:.2f}" if price else ""
        v = idx % 3
        if v == 0:
            return (f"{code} — {fin}, ton {tone}. Panneau de {t} mm, {w} {unit} qui s'incurve "
                    f"autour des colonnes, classé A2-s1,d0 et fixé par adhésif. Convient à {USE['fr'][cat]}. "
                    f"À partir de US${pstr}/m² en {sizes_t}.")
        if v == 1:
            return (f"{code} — {t} mm, {w} {unit}, avec {fin}, ton {tone}. Assez souple pour habiller "
                    f"colonnes et arcs, A2-s1,d0, posé à l'adhésif. Spécifié pour {USE['fr'][cat]}. "
                    f"Prix usine dès US${pstr}/m² ({sizes_t}).")
        return (f"{code} — {fin}, ton {tone}, sur une feuille légère de {t} mm à {w} {unit}. "
                f"S'incurve sur les murs courbes, A2-s1,d0. Recommandé pour {USE['fr'][cat]}. "
                f"Dès US${pstr}/m², tailles {sizes_t}.")
    if lang == "es":
        sizes_t = " / ".join(sizes) + " mm" if sizes else "1200×600 mm"
        unit = "kg/m²"
        pstr = f"{price:.2f}" if price else ""
        v = idx % 3
        if v == 0:
            return (f"{code} — {fin}, tono {tone}. Panel de {t} mm y {w} {unit} que se curva "
                    f"alrededor de columnas, clase A2-s1,d0 y fijado con adhesivo. Apto para {USE['es'][cat]}. "
                    f"Desde US${pstr}/m² en {sizes_t}.")
        if v == 1:
            return (f"{code} — {t} mm, {w} {unit}, con {fin}, tono {tone}. Flexible para envolver "
                    f"columnas y arcos, A2-s1,d0, adherido. Especificado para {USE['es'][cat]}. "
                    f"Precio de fábrica desde US${pstr}/m² ({sizes_t}).")
        return (f"{code} — {fin}, tono {tone}, en una lámina ligera de {t} mm a {w} {unit}. "
                f"Se curva en muros curvos, A2-s1,d0. Recomendado para {USE['es'][cat]}. "
                f"Desde US${pstr}/m², medidas {sizes_t}.")
    # arabic
    sizes_t = " / ".join(sizes) + " مم" if sizes else "1200×600 مم"
    unit = "كجم/م²"
    pstr = f"{price:.2f}" if price else ""
    v = idx % 3
    if v == 0:
        return (f"{code} — {fin} بلون {tone}. لوح بسماكة {t} مم ووزن {w} {unit} ينحني حول الأعمدة، "
                f"فئة A2-s1,d0 ضد الحريق ويُثبّت باللاصق. مناسب لـ{USE['ar'][cat]}. "
                f"بسعر يبدأ من ${pstr}/م² بمقاسات {sizes_t}.")
    if v == 1:
        return (f"{code} — سماكة {t} مم ووزن {w} {unit}، بسطح {fin} بلون {tone}. مرن ليلتف حول "
                f"الأعمدة والأقواس، فئة A2-s1,d0 ويُثبّت باللاصق. مُخصّص لـ{USE['ar'][cat]}. "
                f"سعر المصنع يبدأ من ${pstr}/م² ({sizes_t}).")
    return (f"{code} — {fin} بلون {tone} على لوح خفيف بسماكة {t} مم ووزن {w} {unit}. "
            f"ينحني على الجدران المنحنية، فئة A2-s1,d0. يُنصح به لـ{USE['ar'][cat]}. "
            f"يبدأ من ${pstr}/م²، مقاسات {sizes_t}.")


def main():
    products = json.loads(DATA.read_text(encoding="utf-8"))
    backup = DATA.with_name(f"products.backup-{datetime.now():%Y%m%d-%H%M%S}.json")
    shutil.copyfile(DATA, backup)

    for i, p in enumerate(products):
        for lang in ("fr", "es", "ar"):
            cap = lang.capitalize() if lang != "ar" else "Ar"
            p[f"name{cap}"] = localized_name(p, lang)
            p[f"categoryLabel{cap}"] = CATLABEL[lang][p.get("category", "texture")]
            p[f"description{cap}"] = desc(p, lang, i)

    DATA.write_text(json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added fr/es/ar to {len(products)} products; backup -> {backup.name}")


if __name__ == "__main__":
    main()
