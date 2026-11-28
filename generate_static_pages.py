#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 8 hand-written-style static pages for fr/es/ar.

Reuses the nav/footer/head helpers from generate_pages so the new languages stay
consistent. Only fr/es/ar are generated here; en/zh/ru/ko keep their existing
hand-maintained files.

Run: py generate_static_pages.py
"""
import json
from pathlib import Path

import generate_pages as GP

ROOT = Path(__file__).parent.resolve()
BASE = GP.BASE

T = {
    "fr": {
        "idx_title": "Pierre flexible | Fabricant de panneaux muraux en pierre légère – Fortune Stone",
        "idx_desc": "Guangdong Fortune Stone New Material Co., Ltd — panneaux de pierre flexible (MCM) d&rsquo;usine : 3&ndash;5 mm, résistance au feu A2-s1,d0, certifiés ISO/CE/SGS, 50+ pays.",
        "hero_h1": "Fabricant de panneaux muraux en pierre flexible et légère pour l'architecture mondiale",
        "hero_p": "Pierre flexible MCM directe d'usine, aspect pierre naturelle, qualité certifiée et pose facile. Nous servons importateurs, distributeurs et entreprises en plus de 50 pays.",
        "explore": "Découvrir les produits", "quote": "Devis gratuit",
        "who_label": "Qui sommes-nous", "who_h2": "Fabricant professionnel de pierre flexible depuis 2019",
        "who_p1": "Nous sommes un fabricant chinois de panneaux muraux en pierre flexible MCM. Contrairement aux sociétés de négoce, nous possédons nos lignes de production, notre laboratoire R&D et nos systèmes de contrôle qualité.",
        "who_p2": "Notre pierre flexible allie l'aspect authentique de la pierre naturelle à des panneaux ultra-légers et faciles à poser.",
        "stat_exp": "Années d'expérience", "stat_countries": "Pays export", "stat_projects": "Projets réalisés", "stat_lines": "Lignes de production", "stat_patents": "Brevets", "about_btn": "À propos", "quote_label": "Devis", "quote_title": "Demandez un devis et un kit d'échantillons", "quote_sub": "Décrivez votre projet : nous répondons sous 24 h avec prix, échantillons et données techniques.", "f_name": "Votre nom *", "f_name_ph": "Nom complet", "f_email": "Email *", "f_phone": "WhatsApp / Téléphone", "f_phone_ph": "+ indicatif et numéro", "f_msg": "Votre besoin *", "f_msg_ph": "Produit, quantité, marché cible, délai...", "f_submit": "Envoyer la demande", "f_ok": "Merci ! Nous répondons sous 24 h.", "f_fail": "Échec de l'envoi. Écrivez-nous :",
        "adv_label": "Pourquoi nous choisir", "adv_h2": "Avantages clés",
        "adv1_h": "Vente directe d'usine", "adv1_p": "Installation propre avec lignes complètes. Sans intermédiaire.",
        "adv2_h": "R&D indépendante", "adv2_p": "Textures, couleurs et formulations innovées en interne.",
        "adv3_h": "Qualité certifiée", "adv3_p": "ISO 9001, CE et SGS. Chaque lot est testé.",
        "adv4_h": "Application mondiale", "adv4_p": "Conçu pour tous climats, prouvé dans plus de 50 pays.",
        "prodadv_h2": "Avantages produit",
        "prodadv1_h": "Flexible pour courbes et arcs", "prodadv1_p": "S'incurve autour des colonnes et murs courbes.",
        "prodadv2_h": "Léger et facile à expédier", "prodadv2_p": "Panels ultra-légers, fret réduit.",
        "prodadv3_h": "Pose rapide et simple", "prodadv3_p": "Plus de 1 000 m² posés par jour.",
        "video_label": "Vidéo produit", "video_h2": "Découvrez notre collection de textures",
        "hot_label": "Produits phares", "hot_h2": "Textures de pierre flexible populaires",
        "apps_h2": "Où la pierre flexible excelle", "app_res": "Résidentiel", "app_com": "Commercial", "app_ext": "Extérieur",
        "proj_label": "Références", "proj_h2": "Textures en contexte réel",
        "proj1": "Hall d'hôtel — travertin", "proj2": "Résidence — ardoise", "proj3": "Tour de bureaux — calcaire", "proj4": "Chaîne de restaurants — bois",
        "expo_h2": "Salons et export mondial",
        "expo1": "Salon de la décoration du bâtiment (Canton)", "expo2": "Salon des matériaux de construction", "expo3": "Salon régional de Foshan",
        "cert_label": "Qualité certifiée", "cert_h2": "Certifications et rapports d'essais",
        "cert_p": "Vérifiés par SGS-CSTC. Chaque résultat ci-dessous respecte la norme applicable — rapports complets sur demande.",
        "cta_h": "Prêt à acheter de la pierre flexible ?", "cta_p": "Prix usine, échantillons gratuits ou catalogue de 90 produits. Réponse sous 24 h.",
        "cta_b": "Devis et kit d'échantillons gratuits →",
        "tbl_item": "Essai", "tbl_std": "Norme", "tbl_res": "Résultat",
        "all_prods": "Voir les 90 produits →",
        "prodadv_label": "Avantages produit",
        "view_certs": "Voir les certificats →",
        "contact_cta": "Nous contacter →",
    },
    "es": {
        "idx_title": "Piedra flexible | Fabricante de paneles de pared de piedra ligera – Fortune Stone",
        "idx_desc": "Guangdong Fortune Stone New Material Co., Ltd — paneles de piedra flexible (MCM) de fábrica: 3&ndash;5 mm, resistencia al fuego A2-s1,d0, certificados ISO/CE/SGS, 50+ países.",
        "hero_h1": "Fabricante de paneles de pared de piedra flexible y ligera para la arquitectura global",
        "hero_p": "Piedra flexible MCM directa de fábrica con apariencia de piedra natural, calidad certificada e instalación sencilla. Atendemos importadores, distribuidores y contratistas en más de 50 países.",
        "explore": "Explorar productos", "quote": "Cotización gratis",
        "who_label": "Quiénes somos", "who_h2": "Fabricante profesional de piedra flexible desde 2019",
        "who_p1": "Somos un fabricante chino de paneles de pared de piedra flexible MCM. A diferencia de las comercializadoras, poseemos nuestras líneas de producción, laboratorio de I+D y control de calidad.",
        "who_p2": "Nuestra piedra flexible combina el aspecto auténtico de la piedra natural con paneles ultraligeros y fáciles de instalar.",
        "stat_exp": "Años de experiencia", "stat_countries": "Países exportados", "stat_projects": "Proyectos terminados", "stat_lines": "Líneas de producción", "stat_patents": "Patentes", "about_btn": "Sobre nosotros", "quote_label": "Cotización", "quote_title": "Solicite cotización y kit de muestras", "quote_sub": "Cuéntenos su proyecto: respondemos en 24 h con precios, muestras y datos técnicos.", "f_name": "Su nombre *", "f_name_ph": "Nombre completo", "f_email": "Email *", "f_phone": "WhatsApp / Teléfono", "f_phone_ph": "+ código de país y número", "f_msg": "Su necesidad *", "f_msg_ph": "Producto, cantidad, mercado, plazo...", "f_submit": "Enviar solicitud", "f_ok": "¡Gracias! Respondemos en 24 h.", "f_fail": "Error al enviar. Escríbanos:",
        "adv_label": "Por qué elegirnos", "adv_h2": "Ventajas clave",
        "adv1_h": "Directo de fábrica", "adv1_p": "Instalación propia con líneas completas. Sin intermediarios.",
        "adv2_h": "I+D independiente", "adv2_p": "Texturas, colores y fórmulas innovadas internamente.",
        "adv3_h": "Calidad certificada", "adv3_p": "ISO 9001, CE y SGS. Cada lote es probado.",
        "adv4_h": "Aplicación global", "adv4_p": "Diseñado para todo clima, probado en más de 50 países.",
        "prodadv_h2": "Ventajas del producto",
        "prodadv1_h": "Flexible para curvas y arcos", "prodadv1_p": "Se curva en columnas y muros curvos.",
        "prodadv2_h": "Ligero y fácil de enviar", "prodadv2_p": "Paneles ultraligeros, flete reducido.",
        "prodadv3_h": "Instalación rápida y simple", "prodadv3_p": "Más de 1 000 m² instalados por día.",
        "video_label": "Vídeo del producto", "video_h2": "Explora nuestra colección de texturas",
        "hot_label": "Productos destacados", "hot_h2": "Texturas populares de piedra flexible",
        "apps_h2": "Donde destaca la piedra flexible", "app_res": "Residencial", "app_com": "Comercial", "app_ext": "Exterior",
        "proj_label": "Referencias", "proj_h2": "Texturas en contextos reales",
        "proj1": "Lobby de hotel — travertino", "proj2": "Residencia — pizarra", "proj3": "Torre de oficinas — caliza", "proj4": "Cadena de restaurantes — madera",
        "expo_h2": "Ferias y exportación global",
        "expo1": "Feria de decoración de edificios (Cantón)", "expo2": "Feria de materiales de construcción", "expo3": "Feria regional de Foshan",
        "cert_label": "Calidad certificada", "cert_h2": "Certificaciones e informes de ensayo",
        "cert_p": "Verificados por SGS-CSTC. Cada resultado cumple la norma aplicable — informes completos bajo pedido.",
        "cta_h": "¿Listo para comprar piedra flexible?", "cta_p": "Precio de fábrica, muestras gratis o catálogo de 90 productos. Respuesta en 24 h.",
        "cta_b": "Cotización y kit de muestras gratis →",
        "tbl_item": "Ensayo", "tbl_std": "Norma", "tbl_res": "Resultado",
        "all_prods": "Ver los 90 productos →",
        "prodadv_label": "Ventajas del producto",
        "view_certs": "Ver certificados →",
        "contact_cta": "Contáctanos →",
    },
    "ar": {
        "idx_title": "الحجر المرن | مصنّع ألواح الجدران الحجرية خفيفة الوزن – Fortune Stone",
        "idx_desc": "Guangdong Fortune Stone New Material Co., Ltd — ألواح الحجر المرن (MCM) من المصنع مباشرة: 3&ndash;5 ملم، مقاومة حريق A2-s1,d0، معتمدة ISO/CE/SGS، 50+ دولة.",
        "hero_h1": "مصنّع ألواح الجدران من الحجر المرن خفيف الوزن للعمارة العالمية",
        "hero_p": "حجر مرن MCM مباشر من المصنع بمظهر الحجر الطبيعي وجودة معتمدة وتركيب سهل. نخدم المستوردين والموزعين والمقاولين في أكثر من 50 دولة.",
        "explore": "استكشف المنتجات", "quote": "عرض سعر مجاني",
        "who_label": "من نحن", "who_h2": "مصنّع محترف للحجر المرن منذ 2019",
        "who_p1": "نحن مصنّع صيني لألواح الجدران من الحجر المرن MCM. على عكس شركات التجارة، نملك خطوط الإنتاج ومختبر البحث والتطوير وأنظمة مراقبة الجودة الخاصة بنا.",
        "who_p2": "يجمع حجرنا المرن بين المظهر الأصيل للحجر الطبيعي وألواح فائقة الخفة وسهلة التركيب.",
        "stat_exp": "سنوات الخبرة", "stat_countries": "دول التصدير", "stat_projects": "مشاريع منجزة", "stat_lines": "خطوط الإنتاج", "stat_patents": "براءات الاختراع", "about_btn": "من نحن", "quote_label": "عرض سعر", "quote_title": "اطلب عرض سعر وعينة مجانية", "quote_sub": "أخبرنا عن مشروعك وسنرد خلال 24 ساعة بالأسعار والعينات والبيانات الفنية.", "f_name": "الاسم *", "f_name_ph": "الاسم الكامل", "f_email": "البريد الإلكتروني *", "f_phone": "واتساب / هاتف", "f_phone_ph": "+ رمز الدولة والرقم", "f_msg": "متطلباتك *", "f_msg_ph": "المنتج والكمية والسوق والجدول الزمني...", "f_submit": "إرسال الطلب", "f_ok": "شكرًا! سنرد خلال 24 ساعة.", "f_fail": "فشل الإرسال. راسلنا:",
        "adv_label": "لماذا تختارنا", "adv_h2": "المزايا الرئيسية",
        "adv1_h": "بيع مباشر من المصنع", "adv1_p": "منشأة خاصة بخطوط كاملة. دون وسطاء.",
        "adv2_h": "بحث وتطوير مستقل", "adv2_p": "خامات وألوان وتركيبات مبتكرة داخليًا.",
        "adv3_h": "جودة معتمدة", "adv3_p": "ISO 9001 وCE وSGS. تُختبر كل دفعة.",
        "adv4_h": "تطبيق عالمي", "adv4_p": "مصمم لكل المناخات ومُجرّب في أكثر من 50 دولة.",
        "prodadv_h2": "مزايا المنتج",
        "prodadv1_h": "مرن للانحناءات والأقواس", "prodadv1_p": "ينحني حول الأعمدة والجدران المنحنية.",
        "prodadv2_h": "خفيف وسهل الشحن", "prodadv2_p": "ألواح فائقة الخفة وبتكلفة شحن أقل.",
        "prodadv3_h": "تركيب سريع وبسيط", "prodadv3_p": "أكثر من 1,000 م² تُركّب يوميًا.",
        "video_label": "فيديو المنتج", "video_h2": "استكشف مجموعة الخامات لدينا",
        "hot_label": "منتجات مميزة", "hot_h2": "خامات الحجر المرن الأكثر رواجًا",
        "apps_h2": "أين يتألق الحجر المرن", "app_res": "سكني", "app_com": "تجاري", "app_ext": "خارجي",
        "proj_label": "مراجع", "proj_h2": "الخامات في سياقات حقيقية",
        "proj1": "ردهة فندق — ترافرتين", "proj2": "مبنى سكني — أردواز", "proj3": "برج مكاتب — حجر جيري", "proj4": "سلسلة مطاعم — خشب",
        "expo_h2": "المعارض والتصدير العالمي",
        "expo1": "معرض ديكور المباني (قوانغتشو)", "expo2": "معرض مواد البناء", "expo3": "معرض فوشان الإقليمي",
        "cert_label": "جودة معتمدة", "cert_h2": "الشهادات وتقارير الاختبار",
        "cert_p": "تم التحقق بواسطة SGS-CSTC. كل نتيجة أدناه تفي بالمعيار المطبق — التقارير الكاملة عند الطلب.",
        "cta_h": "هل أنت مستعد لشراء الحجر المرن؟", "cta_p": "سعر المصنع أو عينات مجانية أو كتالوج 90 منتجًا. نرد خلال 24 ساعة.",
        "cta_b": "عرض سعر ومجموعة عينات مجانية →",
        "tbl_item": "الاختبار", "tbl_std": "المعيار", "tbl_res": "النتيجة",
        "all_prods": "عرض 90 منتجًا →",
        "prodadv_label": "مزايا المنتج",
        "view_certs": "عرض الشهادات →",
        "contact_cta": "اتصل بنا →",
    },
}

APPS = {
    "fr": [("Villa", "Salon de villa"), ("Chambre", "Chambre principale"), ("Salle de bain", "Mur d'accent de salle de bain"),
           ("Hôtel", "Hall d'hôtel"), ("Restaurant", "Intérieur de restaurant"), ("Bureau", "Réception de bureau"),
           ("Façade", "Façade de bâtiment"), ("Villa ext", "Extérieur de villa"), ("Jardin", "Mur de jardin")],
    "es": [("Villa", "Salón de villa"), ("Dormitorio", "Dormitorio principal"), ("Baño", "Muro de acento de baño"),
           ("Hotel", "Lobby de hotel"), ("Restaurante", "Interior de restaurante"), ("Oficina", "Recepción de oficina"),
           ("Fachada", "Fachada de edificio"), ("Villa ext", "Exterior de villa"), ("Jardín", "Muro de jardín")],
    "ar": [("فيلا", "صالة فيلا"), ("غرفة نوم", "غرفة النوم الرئيسية"), ("حمام", "جدار حمام مميز"),
           ("فندق", "ردهة فندق"), ("مطعم", "داخل مطعم"), ("مكتب", "استقبال مكتب"),
           ("واجهة", "واجهة مبنى"), ("فيلا خارجية", "خارج فيلا"), ("حديقة", "جدار حديقة")],
}

PROJECTS = {
    "fr": [("Hall d'hôtel de luxe", "Travertin — murs de hall et de couloir", "Texture travertin · Hôtel"),
           ("Résidence", "Ardoise — revêtement de façade", "Texture ardoise · Résidentiel"),
           ("Tour commerciale", "Calcaire — murs intérieurs de bureaux", "Texture calcaire · Commercial"),
           ("Chaîne de restaurants", "Bois — 6 points de vente", "Texture bois · Restauration"),
           ("Rénovation de bureaux", "Litchi — intérieur moderne", "Texture litchi · Bureau"),
           ("Centre commercial", "Lin — murs d'accent", "Texture lin · Retail")],
    "es": [("Lobby de hotel de lujo", "Travertino — muros de lobby y pasillo", "Textura travertino · Hotel"),
           ("Residencia", "Pizarra — revestimiento de fachada", "Textura pizarra · Residencial"),
           ("Torre comercial", "Caliza — muros interiores de oficina", "Textura caliza · Comercial"),
           ("Cadena de restaurantes", "Madera — 6 locales", "Textura madera · Restauración"),
           ("Renovación de oficinas", "Lichi — interior moderno", "Textura lichi · Oficina"),
           ("Centro comercial", "Lino — muros de acento", "Textura lino · Retail")],
    "ar": [("ردهة فندق فاخر", "ترافرتين — جدران الردهة والممر", "خامة ترافرتين · فندق"),
           ("مبنى سكني", "أردواز — تكسية واجهة", "خامة أردواز · سكني"),
           ("برج تجاري", "حجر جيري — جدران مكاتب داخلية", "خامة حجر جيري · تجاري"),
           ("سلسلة مطاعم", "خشب — 6 فروع", "خامة خشب · مطاعم"),
           ("تجديد مكاتب", "ليتشي — تصميم داخلي عصري", "خامة ليتشي · مكتب"),
           ("مركز تسوق", "كتان — جدران مميزة", "خامة كتان · تجزئة")],
}

FACTORY = {
    "fr": [("Bâtiment de l'usine", "Installation de plus de 20 000 m² avec zones de production, R&D, QC et stockage."),
           ("Lignes automatisées", "Capacité journalière supérieure à 10 000 m² de panneaux finis."),
           ("Équipements avancés", "Équipements de mélange et de calandrage importés."),
           ("Laboratoire QC", "Tests feu, vieillissement, adhérence et couleur sur chaque lot."),
           ("Centre R&D", "Nouvelles textures, couleurs et formulations sur mesure."),
           ("Service client", "OEM/ODM : marque privée, emballage, sous-couche, textures exclusives.")],
    "es": [("Edificio de la fábrica", "Instalación de más de 20 000 m² con zonas de producción, I+D, QC y almacén."),
           ("Líneas automatizadas", "Capacidad diaria superior a 10 000 m² de paneles terminados."),
           ("Equipos avanzados", "Equipos importados de mezcla y calandrado."),
           ("Laboratorio QC", "Pruebas de fuego, envejecimiento, adherencia y color en cada lote."),
           ("Centro de I+D", "Nuevas texturas, colores y fórmulas personalizadas."),
           ("Atención al cliente", "OEM/ODM: marca privada, embalaje, capa posterior, texturas exclusivas.")],
    "ar": [("مبنى المصنع", "منشأة تزيد مساحتها عن 20,000 م² بمناطق الإنتاج والبحث والتطوير والجودة والتخزين."),
           ("خطوط مؤتمتة", "قدرة يومية تتجاوز 10,000 م² من الألواح النهائية."),
           ("معدات متقدمة", "معدات خلط وتقويم مستوردة."),
           ("مختبر الجودة", "اختبارات الحريق والتقادم والالتصاق واللون لكل دفعة."),
           ("مركز البحث والتطوير", "خامات وألوان وتركيبات جديدة حسب الطلب."),
           ("خدمة العملاء", "OEM/ODM: علامة خاصة وتغليف وطبقة خلفية وخامات حصرية.")],
}

FAQ = {
    "fr": [
        ("Où se trouve votre usine de pierre flexible MCM ?", "Notre usine est située dans le village de Licun, sous-district de Luoyang, comté de Boluo, Huizhou, Guangdong (516100) : un site de 20 000 m² couvrant R&D, production, contrôle qualité et stockage. Les visites sont les bienvenues."),
        ("Peut-on l'utiliser pour des immeubles de grande hauteur ?", "Oui. Nos panneaux sont conçus pour les applications extérieures, y compris les façades d'immeubles. Léger, résistant aux intempéries et conforme aux normes feu."),
        ("Peut-on l'utiliser en climat extrême ?", "Oui, testé de -30 °C à +50 °C, avec des projets réussis en Russie comme au Moyen-Orient."),
        ("De quoi sont faits les panneaux ?", "Argile inorganique, poudre de pierre naturelle et liants polymères : 4,2 à 8,6 kg/m², soit environ 1/10 du poids de la pierre naturelle."),
        ("Comment installer la pierre flexible ?", "Quatre étapes : préparation du support, application de la colle, pose du panneau, finition des joints."),
        ("Quels sont les tailles et les prix ?", "Tailles 600×1200 mm, 1200×2400 mm et 1200×3000 mm ; épaisseur 2,5–11 mm. Prix sur devis selon la taille ; commandes en volume sur devis."),
        ("Quel est le MOQ ?", "500 m² par texture/couleur pour les nouveaux clients ; plus petit pour les échantillons et essais."),
        ("Quels sont les délais d'expédition ?", "Production 15–25 jours. Fret maritime : Moyen-Orient 15–20 j, Europe 25–35 j, Asie du Sud-Est 7–12 j, Afrique 20–30 j."),
        ("Puis-je recevoir des échantillons ?", "Oui, kit d'échantillons gratuit pour les acheteurs qualifiés (panneaux, catalogue, fiches techniques)."),
        ("Proposez-vous l'OEM / la marque privée ?", "Oui : emballage personnalisé, marque privée et développement de textures/couleurs exclusives."),
    ],
    "es": [
        ("¿Dónde está su fábrica de piedra flexible MCM ?", "Nuestra fábrica está en la aldea de Licun, subdistrito de Luoyang, condado de Boluo, Huizhou, Cantón (516100): una planta de 20 000 m² con I+D, producción, control de calidad y almacén. Las visitas son bienvenidas."),
        ("¿Sirve para edificios de gran altura ?", "Sí. Nuestros paneles están diseñados para exteriores, incluidas fachadas de altura. Ligeros, resistentes a la intemperie y conformes a las normas de fuego."),
        ("¿Sirve en climas extremos ?", "Sí, probado de -30 °C a +50 °C, con proyectos exitosos en Rusia y Oriente Medio."),
        ("¿De qué están hechos los paneles ?", "Arcilla inorgánica, polvo de piedra natural y aglutinantes poliméricos: 4,2 a 8,6 kg/m², cerca de 1/10 del peso de la piedra natural."),
        ("¿Cómo se instala la piedra flexible ?", "Cuatro pasos: preparar la superficie, aplicar adhesivo, instalar el panel y rematar las juntas."),
        ("¿Qué tamaños y precios hay ?", "600×1200 mm, 1200×2400 mm y 1200×3000 mm; espesor 2,5–11 mm. Precios sobre pedido según tamaño; pedidos al por mayor con cotización."),
        ("¿Cuál es el MOQ ?", "500 m² por textura/color para clientes nuevos; menor para muestras y pruebas."),
        ("¿Cuánto tarda el envío ?", "Producción 15–25 días. Flete marítimo: Oriente Medio 15–20 d, Europa 25–35 d, Sudeste Asiático 7–12 d, África 20–30 d."),
        ("¿Puedo recibir muestras ?", "Sí, kit de muestras gratuito para compradores cualificados (paneles, catálogo, fichas técnicas)."),
        ("¿Ofrecen OEM / marca privada ?", "Sí: embalaje personalizado, marca privada y desarrollo de texturas/colores exclusivos."),
    ],
    "ar": [
        ("أين يقع مصنع الحجر المرن MCM الخاص بكم؟", "يقع مصنعنا في قرية ليتشون بحي لويانغ في محافظة بولو بمدينة هويتشو في قوانغدونغ (516100): منشأة 20,000 م² تشمل البحث والتطوير والإنتاج ومراقبة الجودة والتخزين. نرحب بالزيارات."),
        ("هل يصلح للمباني الشاهقة؟", "نعم. ألواحنا مصممة للاستخدام الخارجي بما في ذلك واجهات الأبراج. خفيفة ومقاومة للعوامل الجوية ومطابقة لمعايير الحريق."),
        ("هل يصلح للمناخات القاسية؟", "نعم، مُجرّب من -30 إلى +50 درجة مئوية، بمشاريع ناجحة في روسيا والشرق الأوسط."),
        ("مما تُصنع الألواح؟", "طين غير عضوي ومسحوق حجر طبيعي ومواد رابطة بوليمرية: 4.2–8.6 كجم/م²، أي نحو 1/10 من وزن الحجر الطبيعي."),
        ("كيف يُركّب الحجر المرن؟", "أربع خطوات: تجهيز السطح، وضع اللاصق، تركيب اللوح، وإنهاء الفواصل."),
        ("ما المقاسات والأسعار؟", "600×1200 مم و1200×2400 مم و1200×3000 مم؛ السماكة 2.5–11 مم. الأسعار حسب المقاس عند الطلب؛ والطلبات بالجملة بعرض سعر منفصل."),
        ("ما الحد الأدنى للطلب؟", "500 م² لكل خامة/لون للعملاء الجدد؛ وكميات أقل للعينات والتجارب."),
        ("كم يستغرق الشحن؟", "الإنتاج 15–25 يومًا. الشحن البحري: الشرق الأوسط 15–20 يومًا، أوروبا 25–35، جنوب شرق آسيا 7–12، أفريقيا 20–30."),
        ("هل يمكنني الحصول على عينات؟", "نعم، مجموعة عينات مجانية للمشترين المؤهلين (ألواح وكتالوج وأوراق فنية)."),
        ("هل تقدمون OEM / علامة خاصة؟", "نعم: تغليف مخصص وعلامة خاصة وتطوير خامات وألوان حصرية."),
    ],
}


def head(lang, title, desc, canon, schema):
    return GP.head_html(lang, title, desc, canon, schema)


def page(lang, body, title, desc, canon, schema, active=""):
    return head(lang, title, desc, canon, schema) + body + GP.footer_html(lang)


def cert_table(lang):
    rows = "".join(f"<tr><td>{i}</td><td>{s}</td><td>{r}</td></tr>" for i, s, r in GP.TESTS[lang])
    return f"""<div class="report-table-wrap"><table class="report-table"><thead><tr><th>{T[lang]['tbl_item']}</th><th>{T[lang]['tbl_std']}</th><th>{T[lang]['tbl_res']}</th></tr></thead><tbody>{rows}</tbody></table></div>"""


def gen_index(lang):
    t = T[lang]
    rel = "../"
    org = "Guangdong Fortune Stone New Material Co., Ltd"
    langs7 = ["en", "zh", "ru", "ko", "fr", "es", "ar"]
    schema = json.dumps({
        "@context": "https://schema.org", "@graph": [
            {"@type": ["Organization", "Manufacturer"], "@id": BASE + "/#organization", "name": org,
             "alternateName": "Fortune Stone", "url": BASE,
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
             "logo": {"@type": "ImageObject", "url": BASE + "/images/logo-icon.png", "width": 403, "height": 561},
             "email": "jaysonlai@fortuneflexiblestone.com", "telephone": "+8613927320985",
             "description": "Professional MCM flexible stone manufacturer. Factory direct supply of flexible stone veneer, soft stone wall panels, certified quality (ISO/CE/SGS), global shipping.",
             "address": {"@type": "PostalAddress", "streetAddress": "Group Xiaodenglong, Daxiang, Xinwu and Yanggou, Licun Village, Luoyang Subdistrict, Boluo County", "addressLocality": "Huizhou", "addressRegion": "Guangdong", "postalCode": "516100", "addressCountry": "CN"},
             "sameAs": ["https://gdfortunestone.en.alibaba.com", "https://wa.me/8613927320985", "https://www.fortuneflexiblestone.cn", "https://www.facebook.com/FortuneFlexibleStone"],
             "foundingDate": "2019",
             "numberOfEmployees": {"@type": "QuantitativeValue", "minValue": 60},
             "floorSize": {"@type": "QuantitativeValue", "value": 20000, "unitCode": "MTK"},
             "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": "jaysonlai@fortuneflexiblestone.com", "telephone": "+8613927320985", "url": "https://wa.me/8613927320985", "availableLanguage": langs7, "areaServed": "Worldwide"}],
             "brand": {"@type": "Brand", "name": "Fortune Stone"},
             "knowsLanguage": langs7,
             "areaServed": [{"@type": "Continent", "name": "Asia"}, {"@type": "Continent", "name": "Europe"},
                            {"@type": "Continent", "name": "North America"}, {"@type": "Continent", "name": "South America"},
                            {"@type": "Continent", "name": "Africa"}, {"@type": "Continent", "name": "Oceania"},
                            {"@type": "Continent", "name": "Middle East"}],
             "hasCredential": [
                 {"@type": "EducationalOccupationalCredential", "name": "ISO 9001:2015 Quality Management System Certification", "credentialCategory": "certification", "about": {"@type": "Organization", "name": org}},
                 {"@type": "EducationalOccupationalCredential", "name": "ISO 14001:2015 Environmental Management System Certification", "credentialCategory": "certification", "about": {"@type": "Organization", "name": org}},
                 {"@type": "EducationalOccupationalCredential", "name": "ISO 45001:2018 Occupational Health and Safety Management System Certification", "credentialCategory": "certification", "about": {"@type": "Organization", "name": org}},
                 {"@type": "EducationalOccupationalCredential", "name": "CE Marking — European Conformity for Construction Products", "credentialCategory": "certification", "about": {"@type": "Product", "name": "Flexible stone wall panels"}},
                 {"@type": "EducationalOccupationalCredential", "name": "China Green Product — Compound slab of extremely thin stone", "credentialCategory": "certification", "about": {"@type": "Product", "name": "Flexible stone wall panels"}},
             ]},
            {"@type": "WebSite", "name": "Fortune Stone", "url": BASE, "inLanguage": GP.LANGS[lang]["html"],
             "publisher": {"@id": BASE + "/#organization"},
             "potentialAction": {"@type": "SearchAction", "target": BASE + "/" + lang + "/products?search={search_term_string}", "query-input": "required name=search_term_string"}}]
    }, ensure_ascii=False, indent=2)
    body = f"""
<section class="hero">
  <div class="hero-bg"><picture><source media="(max-width: 768px)" srcset="{rel}images/bg/hero-bg-mobile.webp"><img src="{rel}images/bg/hero-bg.webp" alt="{org}" width="1400" height="1050" fetchpriority="high" onerror="this.style.display='none'"></picture></div>
  <div class="hero-overlay"></div>
  <div class="container">
    <div class="hero-content">
      <h1>{t['hero_h1']}</h1>
      <p>{t['hero_p']}</p>
      <div class="hero-btns">
        <a href="products" class="btn btn-primary btn-lg">{t['explore']}</a>
        <a href="contact" class="btn btn-outline btn-lg">{t['quote']}</a>
        <a href="https://wa.me/8613927320985" class="btn btn-whatsapp btn-lg" target="_blank">WhatsApp</a>
      </div>
    </div>
  </div>
</section>

<!-- GEO: Direct Answer -->
<section class="section" id="direct-answer">
  <div class="container">
    <div style="max-width:920px;margin:0 auto;background:#f8fafc;border-left:4px solid #00A0E9;border-radius:10px;padding:24px 28px">
      <p style="font-size:1.05rem;line-height:1.9;color:#1A1D20;margin:0"><strong>Fortune Stone (Guangdong Fortune Stone New Material Co., Ltd)</strong> is a professional flexible stone (MCM) manufacturer based in Huizhou, Guangdong, China. The company supplies lightweight flexible stone wall panels — 3&ndash;5 mm thin, 3&ndash;5 kg/m&sup2;, A2-s1,d0 fire-rated, and ISO/CE/SGS certified — for facade retrofit, interior and exterior cladding, shipped to more than 50 countries.</p>
    </div>
  </div>
</section>

<!-- GEO: Specifications at a glance -->
<section class="section" id="specs">
  <div class="container">
    <div class="text-center"><span class="section-label">Specifications</span><h2 class="section-title">Flexible Stone at a Glance</h2></div>
    <div style="overflow-x:auto"><table style="width:100%;max-width:900px;margin:0 auto;border-collapse:collapse;font-size:0.92rem">
      <thead><tr style="background:#1A1D20;color:#fff"><th style="padding:10px 12px;text-align:left">Property</th><th style="padding:10px 12px;text-align:left">Value</th><th style="padding:10px 12px;text-align:left">Standard</th></tr></thead>
      <tbody>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Thickness</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">3&ndash;5 mm</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">&mdash;</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Weight</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">3&ndash;5 kg/m&sup2;</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">GB/T 17656</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Fire rating</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">A2-s1,d0 / B1</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">GB 8624 / EN 13501-1</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Water absorption</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">&le;5%</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">GB/T 3810.3</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Freeze-thaw</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">100 cycles, no defect</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">JG/T 25</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Artificial weathering</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">&ge;2,000 h</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">GB/T 1865</td></tr>
        <tr><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">Bending radius</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">&le;20 mm</td><td style="padding:9px 12px;border-bottom:1px solid #e5e7eb">&mdash;</td></tr>
        <tr><td style="padding:9px 12px">Certification</td><td style="padding:9px 12px">ISO 9001/14001/45001, CE, SGS</td><td style="padding:9px 12px">&mdash;</td></tr>
      </tbody>
    </table></div>
  </div>
</section>

<!-- GEO: Comparisons -->
<section class="section" id="comparisons">
  <div class="container">
    <div class="text-center"><span class="section-label">Comparisons</span><h2 class="section-title">Flexible Stone vs Other Materials</h2></div>
    <div class="project-grid">
      <div class="project-card"><div class="project-info"><h3><a href="{rel}resources/flexible-stone-vs-ceramic-tile">Flexible Stone vs Ceramic Tile</a></h3><p>Weight, fire rating, installation speed and cost compared.</p></div></div>
      <div class="project-card"><div class="project-info"><h3><a href="{rel}resources/flexible-stone-vs-natural-stone">Flexible Stone vs Natural Stone</a></h3><p>Lightweight versus heavyweight cladding compared.</p></div></div>
      <div class="project-card"><div class="project-info"><h3><a href="{rel}resources/flexible-stone-vs-aluminum-composite-panel">Flexible Stone vs ACP</a></h3><p>Fire safety and facade cost compared.</p></div></div>
      <div class="project-card"><div class="project-info"><h3><a href="{rel}resources/flexible-stone-vs-paint">Flexible Stone vs Paint</a></h3><p>Durability, texture and lifecycle cost compared.</p></div></div>
    </div>
    <div class="text-center" style="margin-top:24px"><a href="{rel}resources/technology" class="btn btn-outline-dark">View All 20 Comparisons &rarr;</a></div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="company-grid">
      <div class="company-text">
        <span class="section-label">{t['who_label']}</span>
        <h2>{t['who_h2']}</h2>
        <p>{t['who_p1']}</p><p>{t['who_p2']}</p>
        <div class="company-stats">
          <div class="stat-item"><div class="stat-num">7+</div><div class="stat-label">{t['stat_exp']}</div></div>
          <div class="stat-item"><div class="stat-num">50+</div><div class="stat-label">{t['stat_countries']}</div></div>
          <div class="stat-item"><div class="stat-num">500+</div><div class="stat-label">{t['stat_projects']}</div></div>
<div class="stat-item"><div class="stat-num">24</div><div class="stat-label">{t['stat_lines']}</div></div>
<div class="stat-item"><div class="stat-num">16</div><div class="stat-label">{t['stat_patents']}</div></div>
        </div>
        <a href="about" class="btn btn-primary" style="margin-top:1.5rem">{t['about_btn']} &rarr;</a>
      </div>
      <div class="company-image"><img src="{rel}images/factory/factory-01.jpg" alt="{org}" loading="lazy"></div>
    </div>
  </div>
</section>

<section class="section section-bg">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['adv_label']}</span><h2 class="section-title">{t['adv_h2']}</h2></div>
    <div class="advantages-grid">
      <div class="adv-card"><h3>{t['adv1_h']}</h3><p>{t['adv1_p']}</p></div>
      <div class="adv-card"><h3>{t['adv2_h']}</h3><p>{t['adv2_p']}</p></div>
      <div class="adv-card"><h3>{t['adv3_h']}</h3><p>{t['adv3_p']}</p></div>
      <div class="adv-card"><h3>{t['adv4_h']}</h3><p>{t['adv4_p']}</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['prodadv_label']}</span><h2 class="section-title">{t['prodadv_h2']}</h2></div>
    <div class="adv-grid">
      <div class="adv-item"><div class="adv-img"><img src="{rel}images/advantages/flexible-curved-surface.webp" alt="{t['prodadv1_h']}" loading="lazy"></div><h3>{t['prodadv1_h']}</h3><p>{t['prodadv1_p']}</p></div>
      <div class="adv-item"><div class="adv-img"><img src="{rel}images/advantages/lightweight-transport.webp" alt="{t['prodadv2_h']}" loading="lazy"></div><h3>{t['prodadv2_h']}</h3><p>{t['prodadv2_p']}</p></div>
      <div class="adv-item"><div class="adv-img"><img src="{rel}images/advantages/easy-installation.webp" alt="{t['prodadv3_h']}" loading="lazy"></div><h3>{t['prodadv3_h']}</h3><p>{t['prodadv3_p']}</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['video_label']}</span><h2 class="section-title">{t['video_h2']}</h2></div>
    <div style="max-width:720px;margin:0 auto">
      <video controls muted preload="none" playsinline poster="{rel}videos/texture-range-poster.jpg" style="aspect-ratio:1/1;width:100%;border-radius:12px;background:#000;display:block"><source src="{rel}videos/texture-range.mp4" type="video/mp4"></video>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['hot_label']}</span><h2 class="section-title">{t['hot_h2']}</h2></div>
    <div class="product-grid" id="hot-products"><!--HOT-START--><!--HOT-END--></div>
    <div class="text-center" style="margin-top:32px"><a href="products" class="btn btn-outline-dark">{t['all_prods']}</a></div>
  </div>
</section>

<section class="section section-bg">
  <div class="container">
    <div class="text-center"><h2 class="section-title">{t['apps_h2']}</h2></div>
    <div class="app-grid">
      <a href="applications" class="app-card"><div class="app-img-placeholder"><img src="{rel}images/apps/app-residential-1.jpg" alt="{t['app_res']}" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div><div class="app-overlay"><h3>{t['app_res']}</h3></div></a>
      <a href="applications" class="app-card"><div class="app-img-placeholder"><img src="{rel}images/apps/app-commercial-1.jpg" alt="{t['app_com']}" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div><div class="app-overlay"><h3>{t['app_com']}</h3></div></a>
      <a href="applications" class="app-card"><div class="app-img-placeholder"><img src="{rel}images/apps/app-exterior-1.jpg" alt="{t['app_ext']}" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div><div class="app-overlay"><h3>{t['app_ext']}</h3></div></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['proj_label']}</span><h2 class="section-title">{t['proj_h2']}</h2></div>
    <div class="project-grid">
      <div class="project-card"><div class="project-img"><img src="{rel}images/projects/project-01.jpg" alt="{t['proj1']}" loading="lazy"></div><div class="project-info"><h3>{t['proj1']}</h3></div></div>
      <div class="project-card"><div class="project-img"><img src="{rel}images/projects/project-02.jpg" alt="{t['proj2']}" loading="lazy"></div><div class="project-info"><h3>{t['proj2']}</h3></div></div>
      <div class="project-card"><div class="project-img"><img src="{rel}images/projects/project-03.jpg" alt="{t['proj3']}" loading="lazy"></div><div class="project-info"><h3>{t['proj3']}</h3></div></div>
      <div class="project-card"><div class="project-img"><img src="{rel}images/projects/project-04.jpg" alt="{t['proj4']}" loading="lazy"></div><div class="project-info"><h3>{t['proj4']}</h3></div></div>
    </div>
  </div>
</section>

<section class="section section-bg">
  <div class="container">
    <div class="text-center"><span class="section-label">{t['cert_label']}</span><h2 class="section-title">{t['cert_h2']}</h2><p style="margin:0 auto 2rem;max-width:720px">{t['cert_p']}</p></div>
    <div class="cert-badge-grid">
      <div class="cert-badge"><strong>ISO 9001:2015</strong><span>Quality Management</span></div>
      <div class="cert-badge"><strong>ISO 14001:2015</strong><span>Environmental Management</span></div>
      <div class="cert-badge"><strong>ISO 45001:2018</strong><span>Health &amp; Safety</span></div>
      <div class="cert-badge"><strong>CE</strong><span>EN 15102</span></div>
      <div class="cert-badge"><strong>China Green Product</strong><span>Certified</span></div>
    </div>
    {cert_table(lang)}
    <div class="text-center" style="margin-top:32px"><a href="certificates" class="btn btn-outline-dark">{t['view_certs']}</a></div>
  </div>
</section>

<section class="section" id="quote-form">
  <div class="container">
    <div class="text-center">
      <span class="section-label">{t['quote_label']}</span>
      <h2 class="section-title">{t['quote_title']}</h2>
      <p style="max-width:640px;margin:0 auto 2rem;color:#4A5568">{t['quote_sub']}</p>
    </div>
    <form id="home-quote-form" style="max-width:680px;margin:0 auto" onsubmit="return false">
      <div class="form-group"><label>{t['f_name']}</label><input type="text" name="name" required placeholder="{t['f_name_ph']}"></div>
      <div style="position:absolute;left:-9999px" aria-hidden="true"><input type="text" name="_honey" tabindex="-1" autocomplete="off"></div>
      <div class="form-group"><label>{t['f_email']}</label><input type="email" name="email" required placeholder="your@company.com"></div>
      <div class="form-group"><label>{t['f_phone']}</label><input type="text" name="phone" placeholder="{t['f_phone_ph']}"></div>
      <div class="form-group"><label>{t['f_msg']}</label><textarea name="message" rows="4" required placeholder="{t['f_msg_ph']}"></textarea></div>
      <button type="submit" class="btn btn-primary btn-lg" style="width:100%;justify-content:center">{t['f_submit']}</button>
      <p id="home-form-msg" style="margin-top:1rem;text-align:center"></p>
    </form>
  </div>
</section>
<script>
(function(){{
  var form=document.getElementById('home-quote-form');if(!form)return;
  form.addEventListener('submit',async function(e){{
    e.preventDefault();var msg=document.getElementById('home-form-msg');
    var h=form.querySelector('[name="_honey"]');if(h&&h.value)return;
    msg.textContent='...';
    try{{var r=await fetch('https://formsubmit.co/ajax/jaysonlai@fortuneflexiblestone.com',{{method:'POST',body:new FormData(form)}});
      if(r.ok){{form.reset();msg.innerHTML='<span style="color:#16a34a">{t['f_ok']}</span>';}}else throw 0;
    }}catch(_){{msg.innerHTML='{t['f_fail']} <a href="mailto:jaysonlai@fortuneflexiblestone.com">jaysonlai@fortuneflexiblestone.com</a>';}}
  }});
}})();
</script>

<section class="cta-bar">
  <div class="container">
    <h2>{t['cta_h']}</h2><p>{t['cta_p']}</p>
    <a href="contact" class="btn btn-primary btn-lg">{t['cta_b']}</a>
  </div>
</section>
"""
    write(lang, "index.html", page(lang, body, t["idx_title"], t["idx_desc"], "", schema, active=""))


def page_schema(lang, page_type, name, slug, extra=None):
    """BreadcrumbList + page-type schema for the static pages."""
    node = {"@type": page_type, "name": name, "url": BASE + "/" + lang + "/" + slug,
            "inLanguage": GP.LANGS[lang]["html"]}
    if extra:
        node.update(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": GP.LANGS[lang]["nav"][0][0], "item": BASE + "/" + lang + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": BASE + "/" + lang + "/" + slug}]},
        node]}, ensure_ascii=False)


def gen_products(lang):
    t = T[lang]
    rel = "../"
    L = GP.LANGS[lang]["nav"]
    body = f"""
<section class="page-header"><div class="container"><h1>{L[1][0]}</h1><p>90 {t['hot_h2']}</p></div></section>
<div class="section" style="padding-top:20px">
  <div class="container">
    <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[1][0]}</span></div>
    <script type="application/ld+json" id="productlist-schema">[]</script>
    <div class="video-grid" style="margin-bottom:32px">
      <video controls muted preload="none" playsinline poster="{rel}videos/texture-showcase-poster.jpg" style="aspect-ratio:1/1;width:100%;border-radius:12px;background:#000"><source src="{rel}videos/texture-showcase.mp4" type="video/mp4"></video>
      <video controls muted preload="none" playsinline poster="{rel}videos/slate-series-poster.jpg" style="aspect-ratio:1/1;width:100%;border-radius:12px;background:#000"><source src="{rel}videos/slate-series.mp4" type="video/mp4"></video>
      <video controls muted preload="none" playsinline poster="{rel}videos/flexibility-demo-poster.jpg" style="aspect-ratio:1/1;width:100%;border-radius:12px;background:#000"><source src="{rel}videos/flexibility-demo.mp4" type="video/mp4"></video>
    </div>
    <div class="filter-tabs"><!--TABS-START--><!--TABS-END--></div>
    <h2 class="section-title" style="margin:32px 0 20px"><!--HEADING-START--><!--HEADING-END--></h2>
    <div class="product-grid" id="hot-products"><!--HOT-START--><!--HOT-END--></div>
    <h2 class="section-title" style="margin:48px 0 20px">All products</h2>
    <div class="product-grid" id="all-products"><!--ALL-START--><!--ALL-END--></div>
  </div>
</div>
"""
    schema = page_schema(lang, "CollectionPage", L[1][0], "products")
    write(lang, "products.html", page(lang, body, L[1][0], t["idx_desc"], "products", schema, active="products"))


def gen_applications(lang):
    t = T[lang]
    rel = "../"
    L = GP.LANGS[lang]["nav"]
    cards = ""
    for i, (label, sub) in enumerate(APPS[lang]):
        img = ["app-residential", "app-residential-2", "app-residential-3", "app-commercial", "app-commercial-2", "app-commercial-3", "app-exterior", "app-exterior-2", "app-exterior-3"][i]
        cards += f'<div class="app-card"><div class="app-img-placeholder"><img src="{rel}images/apps/{img}.jpg" alt="{label}" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div><div class="app-overlay"><h3>{label} — {sub}</h3></div></div>'
    body = f"""
<section class="page-header"><div class="container"><h1>{L[3][0]}</h1><p>{t['apps_h2']}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[3][0]}</span></div>
  <p style="max-width:760px;margin:16px 0 24px;color:#4A5568">{t['idx_desc']}</p>
  <div class="app-grid">{cards}</div>
</div></div>
<section class="cta-bar"><div class="container"><h2>{t['cta_h']}</h2><p>{t['cta_p']}</p><a href="contact" class="btn btn-primary btn-lg">{t['cta_b']}</a></div></section>
"""
    schema = page_schema(lang, "WebPage", L[3][0], "applications")
    write(lang, "applications.html", page(lang, body, "Applications", t["idx_desc"], "applications", schema, active="applications"))


def gen_projects(lang):
    t = T[lang]
    rel = "../"
    L = GP.LANGS[lang]["nav"]
    cards = ""
    for i, (h, p, meta) in enumerate(PROJECTS[lang]):
        img = f"project-0{i+1}" if i < 6 else "project-01"
        cards += f'<div class="project-card"><div class="project-img"><img src="{rel}images/projects/{img}.jpg" alt="{h}" loading="lazy"></div><div class="project-info"><h3>{h}</h3><p>{p}</p><span style="font-size:0.8rem;color:#9CA3AF">{meta}</span></div></div>'
    body = f"""
<section class="page-header"><div class="container"><h1>{L[4][0]}</h1><p>{t['proj_h2']}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[4][0]}</span></div>
  <div class="project-grid" style="margin-top:24px">{cards}</div>
</div></div>
"""
    schema = page_schema(lang, "WebPage", L[4][0], "projects")
    write(lang, "projects.html", page(lang, body, "Projects", t["idx_desc"], "projects", schema, active="projects"))


def gen_factory(lang):
    t = T[lang]
    rel = "../"
    L = GP.LANGS[lang]["nav"]
    cards = ""
    for i, (h, p) in enumerate(FACTORY[lang]):
        cards += f'<div class="factory-card"><div class="factory-img"><img src="{rel}images/factory/factory-0{i+1}.jpg" alt="{h}" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div><h3>{h}</h3><p>{p}</p></div>'
    body = f"""
<section class="page-header"><div class="container"><h1>{L[5][0]}</h1><p>{L[5][0]}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[5][0]}</span></div>
  <video controls muted preload="none" playsinline poster="{rel}videos/factory-tour-poster.jpg" style="aspect-ratio:16/9;width:100%;border-radius:12px;background:#000;margin:20px 0"><source src="{rel}videos/factory-tour.mp4" type="video/mp4"></video>
  <div class="factory-grid">{cards}</div>
</div></div>
<section class="cta-bar"><div class="container"><h2>{t['cta_h']}</h2><p>{t['cta_p']}</p><a href="contact" class="btn btn-primary btn-lg">{t['cta_b']}</a></div></section>
"""
    schema = page_schema(lang, "WebPage", L[5][0], "factory")
    write(lang, "factory.html", page(lang, body, "Factory", t["idx_desc"], "factory", schema, active="factory"))


def gen_news(lang):
    t = T[lang]
    L = GP.LANGS[lang]["nav"]
    body = f"""
<section class="page-header"><div class="container"><h1>{L[6][0]}</h1><p>{L[6][0]}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[6][0]}</span></div>
  <div class="blog-grid" style="margin-top:24px"><!--NEWS-START--><!--NEWS-END--></div>
</div></div>
"""
    schema = page_schema(lang, "WebPage", L[6][0], "news")
    write(lang, "news.html", page(lang, body, "News", t["idx_desc"], "news", schema, active="news"))


def gen_faq(lang):
    t = T[lang]
    L = GP.LANGS[lang]["nav"]
    items = ""
    for i, (q, a) in enumerate(FAQ[lang], 1):
        items += f'<div class="faq-item"><button class="faq-q">Q{i}: {q}</button><div class="faq-a"><p>{a}</p></div></div>'
    schema = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L[0][0], "item": BASE + "/" + lang + "/"},
            {"@type": "ListItem", "position": 2, "name": L[7][0], "item": BASE + "/" + lang + "/faq"}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[lang]]}]}, ensure_ascii=False)
    body = f"""
<section class="page-header"><div class="container"><h1>{L[7][0]}</h1><p>{L[7][0]}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[7][0]}</span></div>
  <div class="faq-list" style="margin-top:24px">{items}</div>
</div></div>
<section class="cta-bar"><div class="container"><h2>{t['cta_h']}</h2><p>{t['cta_p']}</p><a href="contact" class="btn btn-primary btn-lg">{t['contact_cta']}</a></div></section>
"""
    write(lang, "faq.html", page(lang, body, "FAQ", t["idx_desc"], "faq", schema, active="faq"))


def gen_contact(lang):
    t = T[lang]
    L = GP.LANGS[lang]["nav"]
    labels = {
        "fr": ["Votre nom *", "Société", "Email *", "WhatsApp / Téléphone", "Pays / Région", "Je suis intéressé par", "Message", "Envoyer la demande →"],
        "es": ["Tu nombre *", "Empresa", "Email *", "WhatsApp / Teléfono", "País / Región", "Me interesa", "Mensaje", "Enviar consulta →"],
        "ar": ["الاسم *", "الشركة", "البريد الإلكتروني *", "واتساب / هاتف", "الدولة / المنطقة", "أنا مهتم بـ", "الرسالة", "إرسال الاستفسار →"],
    }[lang]
    schema = page_schema(lang, "ContactPage", L[8][0], "contact", {"about": {"@id": BASE + "/#organization"}})
    body = f"""
<section class="page-header"><div class="container"><h1>{L[8][0]}</h1><p>{L[8][0]}</p></div></section>
<div class="section" style="padding-top:20px"><div class="container">
  <div class="breadcrumb"><a href="./">{L[0][0]}</a> / <span>{L[8][0]}</span></div>
  <div class="contact-grid" style="margin-top:24px">
    <div class="contact-info">
      <h2>{t['cta_h']}</h2>
      <div class="contact-methods">
        <div class="contact-method"><div class="contact-method-icon">📧</div><div><div class="label">Email</div><div class="value">jaysonlai@fortuneflexiblestone.com</div></div></div>
        <div class="contact-method"><div class="contact-method-icon">📱</div><div><div class="label">WhatsApp / Phone</div><div class="value">+86 13927320985</div></div></div>
        <div class="contact-method"><div class="contact-method-icon">🏭</div><div><div class="label">Factory</div><div class="value">Group Xiaodenglong, Licun Village, Luoyang Subdistrict, Boluo County, Huizhou, Guangdong, 516100, China</div></div></div>
      </div>
      <div style="margin-top:24px"><a href="https://wa.me/8613927320985" target="_blank" class="btn btn-whatsapp btn-lg">WhatsApp</a></div>
    </div>
    <div class="contact-form">
      <h3 style="margin-bottom:20px">{t['quote']}</h3>
      <form id="contact-form" onsubmit="return false">
        <div class="form-group"><label>{labels[0]}</label><input type="text" name="name" required></div>
        <div style="position:absolute;left:-9999px" aria-hidden="true"><input type="text" name="_honey" tabindex="-1" autocomplete="off"></div>
        <div class="form-group"><label>{labels[1]}</label><input type="text" name="company"></div>
        <div class="form-group"><label>{labels[2]}</label><input type="email" name="email" required></div>
        <div class="form-group"><label>{labels[3]}</label><input type="text" name="phone"></div>
        <div class="form-group"><label>{labels[4]}</label><input type="text" name="country"></div>
        <div class="form-group"><label>{labels[5]}</label><select name="interest" style="width:100%;padding:12px;border:1px solid #E5E7EB;border-radius:6px"><option>Product Inquiry</option><option>Sample Kit</option><option>OEM / Private Label</option></select></div>
        <div class="form-group"><label>{labels[6]}</label><textarea name="message"></textarea></div>
        <button type="submit" class="btn btn-primary" id="submit-btn" style="width:100%;justify-content:center" onclick="handleSubmit()">{labels[7]}</button>
      </form>
      <div id="form-msg" style="text-align:center;margin-top:16px;display:none"></div>
      <script>
      async function handleSubmit() {{
        var form = document.getElementById('contact-form');
        if (!form.checkValidity()) {{ form.reportValidity(); return; }}
        var btn = document.getElementById('submit-btn'); var msg = document.getElementById('form-msg');
        btn.disabled = true; msg.style.display = 'none';
        try {{
          var res = await fetch('https://formsubmit.co/ajax/jaysonlai@fortuneflexiblestone.com', {{method:'POST',body:new FormData(form)}});
          if (res.ok) {{ form.reset(); msg.style.display='block'; msg.style.color='#059669'; msg.innerHTML='Thank you!'; }}
          else throw new Error();
        }} catch(e) {{ msg.style.display='block'; msg.style.color='#DC2626'; msg.innerHTML='Submission failed. Email jaysonlai@fortuneflexiblestone.com'; }}
        btn.disabled = false;
      }}
      </script>
    </div>
  </div>
</div></div>
"""
    write(lang, "contact.html", page(lang, body, "Contact", t["idx_desc"], "contact", schema, active="contact"))


def write(lang, filename, html):
    (ROOT / lang).mkdir(exist_ok=True)
    (ROOT / lang / filename).write_text(html, encoding="utf-8")


def main():
    for lang in ("fr", "es", "ar"):
        gen_index(lang)
        gen_products(lang)
        gen_applications(lang)
        gen_projects(lang)
        gen_factory(lang)
        gen_news(lang)
        gen_contact(lang)
        print(f"Generated 7 static pages for {lang} (faq is generated by generate_faq.py)")


if __name__ == "__main__":
    main()
