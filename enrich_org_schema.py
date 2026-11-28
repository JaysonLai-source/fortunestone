# -*- coding: utf-8 -*-
"""Enrich the Organization JSON-LD on the 4 hand-written homepages (en/zh/ru/ko).

Adds entity-strength fields that some languages were missing (sameAs, contactPoint,
brand, areaServed, numberOfEmployees, floorSize, foundingDate, description,
hasCredential) and sets knowsLanguage / availableLanguage to all 7 languages.

Run once (idempotent):  py enrich_org_schema.py
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent.resolve()
FILES = ["index.html", "zh/index.html", "ru/index.html", "ko/index.html"]

LANGS = ["en", "zh", "ru", "ko", "fr", "es", "ar"]

EXTRA = {
    "description": "Professional MCM flexible stone manufacturer. Factory direct supply of flexible stone veneer, soft stone wall panels, certified quality (ISO/CE/SGS), global shipping.",
    "sameAs": ["https://gdfortunestone.en.alibaba.com", "https://wa.me/8613927320985", "https://www.fortuneflexiblestone.cn", "https://www.facebook.com/FortuneFlexibleStone"],
    "foundingDate": "2019",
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
    ]},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "08:00", "closes": "18:00"}],
    "numberOfEmployees": {"@type": "QuantitativeValue", "minValue": 60},
    "floorSize": {"@type": "QuantitativeValue", "value": 20000, "unitCode": "MTK"},
    "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": "jaysonlai@fortuneflexiblestone.com",
                      "telephone": "+8613927320985", "availableLanguage": LANGS, "areaServed": "Worldwide"}],
    "brand": {"@type": "Brand", "name": "Fortune Stone"},
    "knowsLanguage": LANGS,
    "areaServed": [
        {"@type": "Continent", "name": "Asia"},
        {"@type": "Continent", "name": "Europe"},
        {"@type": "Continent", "name": "North America"},
        {"@type": "Continent", "name": "South America"},
        {"@type": "Continent", "name": "Africa"},
        {"@type": "Continent", "name": "Oceania"},
        {"@type": "Continent", "name": "Middle East"},
    ],
}

CREDENTIALS = [
    {"@type": "EducationalOccupationalCredential", "name": "ISO 9001:2015 Quality Management System Certification",
     "credentialCategory": "certification", "about": {"@type": "Organization", "name": "Guangdong Fortune Stone New Material Co., Ltd"}},
    {"@type": "EducationalOccupationalCredential", "name": "ISO 14001:2015 Environmental Management System Certification",
     "credentialCategory": "certification", "about": {"@type": "Organization", "name": "Guangdong Fortune Stone New Material Co., Ltd"}},
    {"@type": "EducationalOccupationalCredential", "name": "ISO 45001:2018 Occupational Health and Safety Management System Certification",
     "credentialCategory": "certification", "about": {"@type": "Organization", "name": "Guangdong Fortune Stone New Material Co., Ltd"}},
    {"@type": "EducationalOccupationalCredential", "name": "CE Marking — European Conformity for Construction Products",
     "credentialCategory": "certification", "about": {"@type": "Product", "name": "Flexible stone wall panels"}},
    {"@type": "EducationalOccupationalCredential", "name": "China Green Product — Compound slab of extremely thin stone",
     "credentialCategory": "certification", "about": {"@type": "Product", "name": "Flexible stone wall panels"}},
]

BLOCK = re.compile(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', re.S)


def enrich(text):
    m = BLOCK.search(text)
    if not m:
        return text, "no-org-script"
    data = json.loads(m.group(1))
    org = next((n for n in data.get("@graph", [])
                if n.get("@type") == "Organization"
                or (isinstance(n.get("@type"), list) and "Organization" in n.get("@type"))), None)
    if org is None:
        return text, "no-org-node"
    changed = False
    if org.get("@type") == "Organization":
        org["@type"] = ["Organization", "Manufacturer"]
        changed = True
    for k, v in EXTRA.items():
        if k not in org:
            org[k] = v
            changed = True
    # ensure sameAs includes the .cn sub-site (bidirectional entity link)
    sa = org.get("sameAs")
    if isinstance(sa, list) and "https://www.fortuneflexiblestone.cn" not in sa:
        sa.append("https://www.fortuneflexiblestone.cn")
        changed = True
    org["knowsLanguage"] = LANGS
    if "contactPoint" in org:
        for cp in org["contactPoint"]:
            cp["availableLanguage"] = LANGS
    if "hasCredential" not in org:
        org["hasCredential"] = CREDENTIALS
        changed = True
    if not changed:
        return text, "unchanged"
    new_block = '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + "\n</script>"
    return text[:m.start()] + new_block + text[m.end():], "ok"


def main():
    for f in FILES:
        p = ROOT / f
        text = p.read_text(encoding="utf-8")
        new, status = enrich(text)
        if status == "ok":
            p.write_text(new, encoding="utf-8")
        print(f"{f}: {status}")


if __name__ == "__main__":
    main()
