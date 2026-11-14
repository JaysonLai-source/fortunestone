#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a categorised FAQ page for all 7 languages.

Combines the site's original FAQ with the company sales manual (鑫润石话术100).
Six categories x 5 questions each. Outputs faq.html for every language and
replaces the hand-maintained faq.html files.

Run: py generate_faq.py
"""
import json
from pathlib import Path

import generate_pages as GP

ROOT = Path(__file__).parent.resolve()
BASE = GP.BASE

CATS = {
    "en": ["Product & Material", "Performance & Specifications", "Installation & Construction",
           "Pricing & Ordering", "Certifications & Warranty", "Applications & Comparison"],
    "zh": ["产品认知", "性能参数", "施工安装", "价格与订购", "认证与质保", "应用与对比"],
    "ru": ["О продукте", "Характеристики и параметры", "Монтаж", "Цены и заказ",
           "Сертификаты и гарантия", "Применение и сравнение"],
    "ko": ["제품 이해", "성능 및 사양", "시공", "가격 및 주문", "인증 및 보증", "적용 및 비교"],
    "fr": ["Produit & matériau", "Performances & spécifications", "Pose", "Prix & commande",
           "Certifications & garantie", "Applications & comparaison"],
    "es": ["Producto y material", "Rendimiento y especificaciones", "Instalación",
           "Precios y pedidos", "Certificaciones y garantía", "Aplicaciones y comparación"],
    "ar": ["المنتج والخامة", "الأداء والمواصفات", "التركيب", "الأسعار والطلب",
           "الشهادات والضمان", "التطبيقات والمقارنة"],
}

QA = {
    "en": [
        ("Product & Material", [
            ("What exactly is flexible stone?", "Flexible stone (soft porcelain) is a 'modified inorganic mineral flexible veneer'. It is made from inorganic minerals that are modified and formed, so it is essentially 'bendable stone' — not plastic and not resin."),
            ("How does it differ from tile, stone paint and natural stone?", "Tile is hard, brittle and heavy (18–30 kg/m²); stone paint is a coating that needs redoing in 5–8 years; natural stone is heavy and expensive. Flexible stone is soft, light (2–8 kg/m²) and thin, and can bond directly onto old walls."),
            ("Why can it bend?", "The 'modification' process makes the inorganic mineral structure flexible. It keeps the hardness of stone while adding toughness, so a panel can bend up to 180°."),
            ("What textures can it imitate?", "90+ textures in three series, imitating stone (travertine, limestone, slate, granite), wood (pine, beech, charred wood), brick and woven looks."),
            ("Does it crack or fade?", "Under normal use it will not crack — it is flexible and absorbs minor movement. Colour is through-body (not surface printed) and passed a 4000-hour xenon weathering test, with no visible fading after 10+ years outdoors."),
        ]),
        ("Performance & Specifications", [
            ("What are the thickness and weight?", "Thin grade 2.5–2.8 mm at ~4.2 kg/m²; medium 3–4 mm at 5.2–5.6 kg/m²; thick 4–11 mm at 8.4–8.6 kg/m² — about 1/5 of tile and 1/8 of natural stone weight."),
            ("What is the fire rating?", "Standard is B1 flame-retardant; fire-retardant modified grades reach A2-s1,d0 (per the factory test report)."),
            ("Is it eco-friendly? Does it contain formaldehyde?", "It is an inorganic mineral material with no organic glue added. SGS testing shows no detectable formaldehyde or benzene and Class A radioactivity, so it is suitable for kindergartens and hospitals."),
            ("How long does it last?", "Designed service life is 10–15 years (third-party accelerated aging). The earliest installations show no visible aging after 8+ years."),
            ("Can it withstand freeze-thaw and typhoons?", "It passes 50 freeze-thaw cycles with no cracking, and withstands up to Category 12 typhoon winds when properly bonded (high-rise projects need pull-off testing)."),
        ]),
        ("Installation & Construction", [
            ("What substrate is required? Do I have to strip old walls?", "Sound cement render, well-bonded old tile, or non-powdery old paint all work. Old walls usually do not need stripping — only loose, hollow or powdery areas need local treatment."),
            ("What adhesive should I use?", "You must use the flexible-stone special adhesive. Ordinary tile adhesive or cement mortar will cause hollowing and debonding."),
            ("What are the installation steps?", "Four steps: prepare the surface, apply adhesive, press the panel, finish the joints. Installation is about 50% faster than traditional stone."),
            ("How much can one worker install per day? How long is a project?", "A skilled worker does 30–40 m²/day on exterior walls. A 3,000 m² facade takes about 20–30 days including substrate prep."),
            ("What temperature and curing are required?", "Best between 5°C and 35°C. Keep dry for 24 hours after installation, cure for 3–7 days, and full adhesive cure takes about 14 days."),
        ]),
        ("Pricing & Ordering", [
            ("How much does it cost per square metre?", "Factory prices are quoted by size and series; volume orders are priced separately — contact us for a current quote."),
            ("What is the minimum order quantity?", "Standard is 500 m² per texture/colour for new clients; smaller quantities are available for samples and trial orders. Export stock starts from one carton."),
            ("Can I get samples?", "Yes — we provide a free sample kit (texture panels, catalogue and specification sheets). The first shipment may involve freight cost."),
            ("What are the lead time and shipping?", "Stock products ship in 3–7 days; custom or large orders take 15–30 days. We support FOB and CIF export."),
            ("Do you offer OEM / private label?", "Yes, on a dedicated OEM line, with custom texture, size and packaging. Minimum order quantities are agreed case by case."),
        ]),
        ("Certifications & Warranty", [
            ("What certifications and reports do you have?", "ISO 9001, ISO 14001, ISO 45001, CE marking, China Green Product and SGS reports (fire, RoHS, antibacterial, weathering). Every batch ships with a certificate."),
            ("How long is the warranty?", "Product warranty is 10–15 years (per contract). The manufacturer covers product defects during the warranty period."),
            ("What if panels fall off or hollow?", "We first diagnose the cause (substrate, adhesive or weather). Small areas can be grout-injected; large areas are redone. After-sales assesses on site before deciding."),
            ("What about breakage or re-orders?", "Check on receipt and report within 24 hours with photos for replacement. For re-orders, give the original order number so we can match the batch."),
            ("How fast is after-sales response?", "Customer service responds within 24 hours, provides a plan within 48 hours, and arranges an on-site visit within 3–7 working days if needed."),
        ]),
        ("Applications & Comparison", [
            ("Is it for indoor or outdoor use?", "Both. Exterior is the main application (renovation, hotels, high-rise); indoors it is used for feature walls and public areas."),
            ("Can it be used on high-rise buildings and in extreme climates?", "Yes — proven from −30°C to +50°C. High-rise applications need engineered system reinforcement."),
            ("How does it compare to stone paint, dry-hang stone and aluminium?", "Stone paint is cheap but needs redoing; natural stone looks great but is heavy and expensive; aluminium is modern but costly. Flexible stone is light, about 60% cheaper than stone, and twice as fast to install."),
            ("Can it be used as flooring or around a pool?", "Standard products are for walls. Floors need the thicker grade and wet areas need anti-slip — tell us the use case so we can select correctly."),
            ("How is market acceptance and the outlook?", "Flexible stone has been in China for about 15 years and is growing in renovation, cultural-tourism and overseas prefab markets — it is on an upward curve."),
        ]),
        ("Dealership & Partnership", [
            ("What is the franchise fee? Any requirements?", "Zero franchise fee — a few thousand yuan for the sample rack gets you started. Building-materials or renovation experience and local customer resources are preferred."),
            ("How are territories divided?", "City-level exclusive agency, with territory protection written into the contract."),
            ("Do distributors need to hold inventory?", "No — zero-inventory model: the factory ships directly when the customer orders."),
            ("What support does HQ provide?", "Full free training (product, installation, sales scripts and short-video marketing), up to 50% advertising reimbursement, and 3%–8% tiered rebates."),
            ("How do I apply to become an agent?", "Contact our partnership team, send your details, then visit the factory or join an online briefing; if it's a fit we sign and ship the sample racks."),
        ]),
    ],
    "zh": [
        ("产品认知", [
            ("软瓷到底是什么材料？", "软瓷全称「改性无机矿物柔性饰面材料」，以无机矿物为原料经改性、成型而成，本质是「会弯的石头」，不是塑料也不是树脂。"),
            ("软瓷和瓷砖、真石漆、天然石材有什么区别？", "瓷砖硬、脆、重（18–30kg/㎡）；真石漆是涂料，5–8 年要翻新；天然石材重且贵。软瓷柔、轻（2–8kg/㎡）、薄，可直贴旧墙。"),
            ("软瓷为什么能弯曲？", "关键在于「改性」工艺——把无机矿物分子结构柔性化，保留石材的硬度又增加韧性，所以能弯到 180°。"),
            ("软瓷有哪些纹理、能仿什么材质？", "90+ 款三大系列，可仿石材（洞石/莱姆石/板岩/花岗岩）、仿木（松木/榉木/炭烧木）、仿砖和仿编织。"),
            ("软瓷会开裂、褪色吗？", "正常使用不会开裂（柔性可适应轻微形变）；采用坯体通体着色，通过 4000 小时氙灯耐候测试，户外 10 年以上无明显变色。"),
        ]),
        ("性能参数", [
            ("厚度和重量是多少？", "薄款 2.5–2.8mm、约 4.2kg/㎡；中厚 3–4mm、5.2–5.6kg/㎡；厚款 4–11mm、8.4–8.6kg/㎡——约为瓷砖的 1/5、天然石材的 1/8。"),
            ("防火等级是多少？", "常规 B1 级难燃，阻燃改性款可达 A2-s1,d0（以出厂检测报告为准）。"),
            ("环保吗？有甲醛吗？", "无机矿物材料、不添加有机胶水，SGS 检测甲醛/苯系物未检出，放射性 A 类，可用于幼儿园、医院。"),
            ("使用寿命多久？", "设计使用年限 10–15 年（第三方加速老化测试），最早一批已使用 8 年+无明显老化。"),
            ("能抗冻融和台风吗？", "通过 50 次冻融循环无开裂；粘贴牢固前提下可抗 12 级台风（高层项目需做拉拔试验）。"),
        ]),
        ("施工安装", [
            ("施工需要什么基层？旧墙要铲吗？", "牢固的水泥砂浆、不空鼓的旧瓷砖、不粉化的旧涂料都可以；旧墙大多不用铲，只有空鼓/粉化处才局部处理。"),
            ("用什么粘结剂？", "必须用软瓷专用粘结剂，禁用普通瓷砖胶或水泥砂浆，否则容易空鼓脱落。"),
            ("施工步骤是什么？", "四步：基层处理 → 刮胶 → 粘贴 → 勾缝；比传统石材快 50% 以上。"),
            ("一人一天能贴多少？工期多久？", "熟练工外墙约 30–40㎡/天；3000㎡ 外墙参考工期 20–30 天（含基层处理）。"),
            ("施工气温和养护要求？", "5℃–35℃ 为宜；贴完 24 小时内避雨，养护 3–7 天，粘结剂完全固化约 14 天。"),
        ]),
        ("价格与订购", [
            ("多少钱一平米？", "出厂价按尺寸和系列分档，批量订单面谈——具体价格请联系我们获取报价。"),
            ("最小起订量是多少？", "新客户标准 500㎡/纹理/色，样品和试单可更小；出口常规款 1 箱起发。"),
            ("能拿样品吗？", "可以，提供免费样品包（纹理样块+画册+规格书），首次寄样可能产生运费。"),
            ("发货周期和物流？", "常规款 3–7 天，定制/大批量 15–30 天；支持 FOB/CIF 出口。"),
            ("能做 OEM/贴牌吗？", "可以，有专属 OEM 线，支持定制纹理/尺寸/包装，起订量面谈。"),
        ]),
        ("认证与质保", [
            ("有哪些认证和检测报告？", "ISO 9001、ISO 14001、ISO 45001、CE、中国绿色产品，以及 SGS 报告（防火/RoHS/抗菌/耐候等），每批有合格证。"),
            ("质保多久？", "产品质保 10–15 年（以合同约定为准），质保期内产品自身质量问题厂家负责。"),
            ("脱落、空鼓了怎么办？", "先排查原因（基层/粘结剂/天气），小面积可注浆修复，大面积需返工；售后到现场看了再定方案。"),
            ("破损怎么补？能补单吗？", "收货当场验货，24 小时内拍照报损补发；补单提供原订单号，尽量调同批次。"),
            ("售后响应多久？", "客服 24 小时响应，48 小时出初步方案，需现场的 3–7 个工作日协调到场。"),
        ]),
        ("应用与对比", [
            ("适合室内还是室外？", "内外墙都行；外墙是主力（旧改/酒店/高层），室内多做背景墙和公区。"),
            ("高层和极端气候能用吗？", "可以，-30℃～+50℃ 都有案例；高层需按设计做系统加强。"),
            ("软瓷 vs 真石漆 vs 干挂石材 vs 铝板？", "真石漆便宜但需翻新；石材质感好但重且贵；铝板现代但成本高；软瓷质轻、造价约为石材的 60%、工期快 2 倍。"),
            ("能当地面或泳池边用吗？", "常规款主打墙面，地面需厚款，湿区需防滑款——提前告知使用场景以便选型。"),
            ("市场接受度和前景？", "软瓷在国内发展约 15 年，旧改+文旅+海外装配式三赛道放量，处于上升期。"),
        ]),
        ("招商代理", [
            ("招商加盟费多少？有什么门槛？", "0 加盟费，配几千元的样品展架即可启动；有建材/装修经验、本地客户资源者优先。"),
            ("代理区域怎么划分？", "城市独家代理，区域保护白纸黑字写进合同。"),
            ("代理要压库存吗？", "不需要——0 库存模式，客户下单工厂直发。"),
            ("总部给代理什么支持？", "全套免费培训（产品/施工/话术/短视频）+ 最高报销 50% 广告费 + 阶梯返利 3%–8%。"),
            ("怎么申请成为代理？", "联系招商部，发资料+沟通，约考察工厂或线上宣讲，合适就签约配样品。"),
        ]),
    ],
    "ru": [
        ("О продукте", [
            ("Что такое гибкий камень?", "Гибкий камень (мягкий фарфор) — это «модифицированный неорганический минеральный гибкий облицовочный материал». Его делают из неорганических минералов, поэтому это, по сути, «гнущийся камень» — не пластик и не смола."),
            ("Чем он отличается от плитки, каменной краски и природного камня?", "Плитка твёрдая, хрупкая и тяжёлая (18–30 кг/м²); каменная краска — покрытие, которое надо обновлять через 5–8 лет; природный камень тяжёлый и дорогой. Гибкий камень мягкий, лёгкий (2–8 кг/м²) и тонкий, клеится прямо на старые стены."),
            ("Почему он гнётся?", "Процесс «модификации» делает структуру неорганического минерала гибкой: сохраняется твёрдость камня, но добавляется эластичность — панель гнётся до 180°."),
            ("Какие текстуры он имитирует?", "Более 90 текстур в трёх сериях: камень (травертин, известняк, сланец, гранит), дерево (сосна, бук, обугленное дерево), кирпич и плетение."),
            ("Трескается или выцветает?", "При нормальной эксплуатации не трескается — он гибкий и гасит небольшие подвижки. Цвет — по всей массе (не печать), прошёл 4000-часовой ксеноновый тест, после 10+ лет на улице выцветания нет."),
        ]),
        ("Характеристики и параметры", [
            ("Какая толщина и вес?", "Тонкий: 2,5–2,8 мм и ~4,2 кг/м²; средний: 3–4 мм и 5,2–5,6 кг/м²; толстый: 4–11 мм и 8,4–8,6 кг/м² — примерно 1/5 веса плитки и 1/8 веса природного камня."),
            ("Какой класс пожарной опасности?", "Стандарт — B1 (трудногорючий); модифицированные огнестойкие варианты достигают A2-s1,d0 (по заводскому протоколу)."),
            ("Это экологично? Есть ли формальдегид?", "Неорганический минеральный материал без органического клея. SGS: формальдегид и бензол не обнаружены, радиоактивность класса A — подходит для детских садов и больниц."),
            ("Сколько он служит?", "Расчётный срок службы 10–15 лет (ускоренное старение по третьей стороне). Самые ранние объекты после 8+ лет не имеют видимых следов старения."),
            ("Выдерживает ли мороз и тайфуны?", "Проходит 50 циклов замораживания-оттаивания без трещин; при правильной приклейке выдерживает ветер до 12 баллов (высотные проекты требуют испытаний на отрыв)."),
        ]),
        ("Монтаж", [
            ("Какое основание нужно? Снимать ли старые стены?", "Подходят прочная цементная штукатурка, хорошо держащаяся старая плитка, не осыпающаяся старая краска. Старые стены обычно не снимают — обрабатывают только рыхлые/отслоившиеся участки."),
            ("Какой клей использовать?", "Только специальный клей для гибкого камня. Обычный плиточный клей или цементный раствор вызовут отслоение."),
            ("Какие этапы монтажа?", "Четыре шага: подготовка поверхности → нанесение клея → прижатие панели → затирка швов. Примерно вдвое быстрее природного камня."),
            ("Сколько монтирует один рабочий в день? Сроки проекта?", "Опытный монтажник — 30–40 м²/день на фасаде. Фасад 3000 м² занимает около 20–30 дней с подготовкой основания."),
            ("Какая температура и выдержка нужны?", "Лучше 5–35°C. Не мочить 24 часа после монтажа, выдержка 3–7 дней, полное отверждение клея около 14 дней."),
        ]),
        ("Цены и заказ", [
            ("Сколько стоит за квадратный метр?", "Заводские цены рассчитываются по размеру и серии; объёмные заказы считаются отдельно — свяжитесь с нами для актуальной цены."),
            ("Какой минимальный объём заказа?", "Стандарт — 500 м² на текстуру/цвет для новых клиентов; для образцов и проб — меньше. Экспорт со склада — от одной коробки."),
            ("Можно получить образцы?", "Да, бесплатный набор образцов (панели текстур, каталог, спецификации). Первая отправка может включать стоимость доставки."),
            ("Сроки производства и доставка?", "Со склада — 3–7 дней; кастом/крупные заказы — 15–30 дней. Поддерживаем отгрузку FOB и CIF."),
            ("Есть ли OEM / private label?", "Да, на отдельной OEM-линии: кастомная текстура, размер и упаковка. Минимальные объёмы — по договорённости."),
        ]),
        ("Сертификаты и гарантия", [
            ("Какие сертификаты и протоколы есть?", "ISO 9001, ISO 14001, ISO 45001, маркировка CE, China Green Product и протоколы SGS (огонь, RoHS, антибактериальный, атмосферостойкость). Каждая партия — с паспортом."),
            ("Какая гарантия?", "Гарантия на продукт 10–15 лет (по договору). Производитель отвечает за заводские дефекты в гарантийный срок."),
            ("Что делать при отклеивании или пустотах?", "Сначала выясняем причину (основание, клей, погода). Малые участки инъектируются, большие — переделываются. Сервис оценивает на месте."),
            ("Как с бойем и дозаказом?", "Проверяйте при приёмке и сообщайте с фото в течение 24 часов — заменим. Для дозаказа укажите номер заказа, чтобы подобрать ту же партию."),
            ("Как быстро реагирует сервис?", "Ответ в течение 24 часов, план — в течение 48 часов, выезд на объект — 3–7 рабочих дней."),
        ]),
        ("Применение и сравнение", [
            ("Для интерьера или экстерьера?", "Для обоих. Основное — фасады (реновация, отели, высотки); в интерьере — акцентные стены и общественные зоны."),
            ("Подходит для высоток и экстремального климата?", "Да — проверено от −30°C до +50°C. Для высоток нужно инженерное усиление системы."),
            ("Сравнение с каменной краской, навесным камнем и алюминием?", "Краска дёшева, но требует обновления; камень красив, но тяжёл и дорог; алюминий современен, но дорог. Гибкий камень лёгкий, примерно на 60% дешевле камня и вдвое быстрее в монтаже."),
            ("Можно ли как пол или у бассейна?", "Стандартные продукты — для стен. Для пола нужна утолщённая серия, для влажных зон — противоскользящая; сообщите сценарий, и мы подберём."),
            ("Принятие рынком и перспективы?", "В Китае гибкий камень около 15 лет, растёт в реновации, культурном туризме и зарубежном сборном строительстве — на восходящей кривой."),
        ]),
        ("Дистрибуция и партнёрство", [
            ("Какой вступительный взнос? Есть ли требования?", "Взноса нет — достаточно нескольких тысяч юаней на стенд с образцами. Приветствуется опыт в стройматериалах/ремонте и местные клиенты."),
            ("Как делятся территории?", "Эксклюзивное агентство по городу, защита территории прописана в договоре."),
            ("Нужно ли держать склад?", "Нет — модель без склада: заказ клиента отгружается напрямую с завода."),
            ("Какую поддержку даёт штаб-квартира?", "Бесплатное обучение (продукт, монтаж, скрипты, короткие видео), компенсация до 50% рекламы и ступенчатые бонусы 3–8%."),
            ("Как стать агентом?", "Свяжитесь с отделом партнёрства, отправьте данные, посетите завод или онлайн-презентацию; если подходите — подписываем и отгружаем стенды."),
        ]),
    ],
    "ko": [
        ("제품 이해", [
            ("플렉시블 스톤은 정확히 무엇인가요?", "플렉시블 스톤(소프트 포슬린)은 '개질 무기질 미네랄 플렉시블 마감재'입니다. 무기질 미네랄을 개질·성형해 만들며, 본질적으로 '휘어지는 돌'입니다 — 플라스틱도, 레진도 아닙니다."),
            ("타일·스톤페인트·천연석과 어떻게 다른가요?", "타일은 단단하고 깨지기 쉬우며 무겁고(18–30kg/㎡), 스톤페인트는 5–8년마다 다시 칠해야 하는 도료이며, 천연석은 무겁고 비쌉니다. 플렉시블 스톤은 부드럽고 가벼우며(2–8kg/㎡) 얇아서 오래된 벽에 바로 부착할 수 있습니다."),
            ("왜 휘어질 수 있나요?", "'개질' 공정이 무기질 미네랄 구조를 유연하게 만듭니다. 돌의 경도는 유지하면서 인성(韧性)을 더해 패널이 180°까지 휘어집니다."),
            ("어떤 질감을 구현하나요?", "90종 이상의 텍스처를 3개 시리즈로 제공합니다: 석재(트래버틴·라임스톤·슬레이트·화강암), 목재(소나무·너도밤나무·탄화목), 벽돌 및 직조 질감."),
            ("균열이나 변색이 생기나요?", "정상 사용에서는 균열이 생기지 않습니다(유연해서 미세한 움직임을 흡수). 색상은 표면 인쇄가 아닌 통체 착색이며, 4000시간 크세논 내후성 테스트를 통과해 야외 10년 이상 변색이 없습니다."),
        ]),
        ("성능 및 사양", [
            ("두께와 무게는 어떻게 되나요?", "박형 2.5–2.8mm·약 4.2kg/㎡, 중형 3–4mm·5.2–5.6kg/㎡, 후형 4–11mm·8.4–8.6kg/㎡입니다 — 타일의 약 1/5, 천연석의 약 1/8 무게입니다."),
            ("내화 등급은 무엇인가요?", "기본은 B1 난연이며, 난연 개질 제품은 A2-s1,d0까지 구현합니다(출하 시험 성적서 기준)."),
            ("친환경인가요? 포름알데히드가 있나요?", "무기질 미네랄 소재로 유기 접착제를 첨가하지 않습니다. SGS 검사에서 포름알데히드·벤젠 불검출, 방사능 A등급으로 유치원·병원에 사용할 수 있습니다."),
            ("수명은 얼마나 되나요?", "설계 수명 10–15년(제3자 촉진 내후성 기준)이며, 가장 이른 시공 사례도 8년 이상 지나 노화가 거의 없습니다."),
            ("동결융해와 태풍에 견디나요?", "동결융해 50회를 균열 없이 통과하며, 올바르게 부착된 경우 태풍 12등급 풍속까지 견딥니다(고층은 부착 강도 시험 필요)."),
        ]),
        ("시공", [
            ("어떤 바탕이 필요한가요? 기존 벽을 떼어내야 하나요?", "견고한 시멘트 모르타르, 들뜨지 않은 기존 타일, 가루가 떨어지지 않는 기존 도장면 모두 가능합니다. 기존 벽은 대부분 철거가 필요 없고, 들뜨거나 가루가 나는 부분만 국소 처리합니다."),
            ("어떤 접착제를 써야 하나요?", "플렉시블 스톤 전용 접착제를 사용해야 합니다. 일반 타일 접착제나 시멘트 모르타르는 들뜸·탈락을 유발합니다."),
            ("시공 순서는 어떻게 되나요?", "4단계: 바탕 정리 → 접착제 도포 → 패널 압착 → 줄눈 마감. 전통 석재보다 약 50% 빠릅니다."),
            ("하루 시공량과 공기는?", "숙련공 기준 외벽 하루 30–40㎡입니다. 3000㎡ 외벽은 바탕 정리를 포함해 약 20–30일 걸립니다."),
            ("시공 온도와 양생 조건은?", "5°C–35°C가 적합합니다. 시공 후 24시간 우수 노출을 피하고 3–7일 양생, 접착제 완전 경화는 약 14일입니다."),
        ]),
        ("가격 및 주문", [
            ("㎡당 가격은 얼마인가요?", "공장 가격은 규격·시리즈별로 산정되며, 대량 주문은 별도 협의합니다. 정확한 가격은 문의해 주세요."),
            ("최소 주문 수량은 얼마인가요?", "신규 고객 기준 텍스처/색상당 500㎡이며, 샘플·시험 주문은 더 적게 가능합니다. 수출 재고는 1박스부터 출하합니다."),
            ("샘플을 받을 수 있나요?", "네, 무료 샘플 키트(텍스처 샘플·카탈로그·규격서)를 제공합니다. 첫 배송은 운임이 발생할 수 있습니다."),
            ("생산 기간과 배송은?", "재고 제품은 3–7일, 맞춤·대량 주문은 15–30일입니다. FOB/CIF 수출을 지원합니다."),
            ("OEM / 자체 브랜드가 가능한가요?", "네, 전용 OEM 라인에서 텍스처·규격·포장을 맞춤 제작하며, 최소 주문 수량은 협의합니다."),
        ]),
        ("인증 및 보증", [
            ("어떤 인증과 시험 성적서가 있나요?", "ISO 9001, ISO 14001, ISO 45001, CE, 중국 그린 제품 인증과 SGS 성적서(내화·RoHS·항균·내후성)가 있습니다. 모든 배치에 합격증이 제공됩니다."),
            ("보증 기간은 얼마인가요?", "제품 보증은 10–15년(계약 기준)이며, 보증 기간 내 제품 자체 하자는 제조사가 책임집니다."),
            ("탈락이나 들뜸이 생기면 어떻게 하나요?", "먼저 원인(바탕·접착제·날씨)을 확인합니다. 소규모는 주입 보수, 대규모는 재시공하며, AS가 현장을 확인한 뒤 방안을 정합니다."),
            ("파손·추가 주문은 어떻게 하나요?", "수령 시 즉시 검수하고 24시간 내 사진과 함께 신고하면 교체해 드립니다. 추가 주문은 원 주문번호를 알려주시면 같은 배치를 맞춰 드립니다."),
            ("AS 응대 속도는?", "고객센터는 24시간 내 응답, 48시간 내 초안 제시, 현장 필요 시 3–7영업일 내 방문을 조율합니다."),
        ]),
        ("적용 및 비교", [
            ("실내용인가요, 실외용인가요?", "둘 다 가능합니다. 외벽이 주력(리노베이션·호텔·고층)이며, 실내는 포인트 월과 공용 공간에 사용합니다."),
            ("고층이나 극한 기후에 사용할 수 있나요?", "네, -30°C~+50°C까지 실적이 있습니다. 고층은 설계에 따른 시스템 보강이 필요합니다."),
            ("스톤페인트·건식 석재·알루미늄과 비교하면?", "페인트는 저렴하지만 재도장이 필요하고, 석재는 아름답지만 무겁고 비싸며, 알루미늄은 현대적이지만 비쌉니다. 플렉시블 스톤은 가볍고 석재보다 약 60% 저렴하며 시공이 2배 빠릅니다."),
            ("바닥이나 수영장 주변에 사용할 수 있나요?", "기본 제품은 벽면용입니다. 바닥은 후형 제품, 습윤 구역은 미끄럼 방지 제품이 필요하니 용도를 알려주시면 선정해 드립니다."),
            ("시장 수용도와 전망은?", "중국에서 약 15년 성장해 왔고, 리노베이션·문화관광·해외 조립식 건축에서 확대되고 있어 상승 추세에 있습니다."),
        ]),
        ("대리점 및 파트너십", [
            ("가맹비가 있나요? 자격 요건은?", "가맹비는 0원이며, 샘플 스탠드 비용 수천 위안으로 시작할 수 있습니다. 건축자재·인테리어 경력과 현지 고객 보유 시 우대합니다."),
            ("지역은 어떻게 나뉘나요?", "도시 단위 독점 대리점이며, 지역 보호를 계약서에 명시합니다."),
            ("재고를 보유해야 하나요?", "아니요 — 무재고 모델로, 고객 주문 시 공장에서 직배송합니다."),
            ("본사는 어떤 지원을 하나요?", "제품·시공·세일즈 스크립트·숏폼 마케팅 무료 교육, 광고비 최대 50% 지원, 3~8% 누적 리베이트."),
            ("대리점 신청은 어떻게 하나요?", "파트너십 부서에 연락해 자료를 보내고, 공장 방문 또는 온라인 설명회 후 적합하면 계약하고 샘플을 출하합니다."),
        ]),
    ],
    "fr": [
        ("Produit & matériau", [
            ("Qu'est-ce que la pierre flexible exactement ?", "La pierre flexible (porcelaine souple) est un « revêtement flexible en minéral inorganique modifié ». Faite de minéraux inorganiques modifiés et formés, c'est essentiellement de la « pierre qui se plie » — ni plastique ni résine."),
            ("Quelle différence avec le carrelage, l'enduit pierre et la pierre naturelle ?", "Le carrelage est dur, cassant et lourd (18–30 kg/m²) ; l'enduit pierre est un revêtement à refaire en 5–8 ans ; la pierre naturelle est lourde et chère. La pierre flexible est souple, légère (2–8 kg/m²) et fine, et se colle directement sur les anciens murs."),
            ("Pourquoi peut-elle se plier ?", "Le procédé de « modification » rend la structure minérale flexible : elle garde la dureté de la pierre tout en gagnant en souplesse, jusqu'à 180°."),
            ("Quelles textures imite-t-elle ?", "Plus de 90 textures en trois séries : pierre (travertin, calcaire, ardoise, granit), bois (pin, hêtre, bois brûlé), brique et tressage."),
            ("Se fissure-t-elle ou se décolore-t-elle ?", "En usage normal elle ne se fissure pas (elle est souple et absorbe les petits mouvements). La couleur est dans la masse (pas imprimée), validée par 4000 h de vieillissement au xénon, sans décoloration visible après 10 ans dehors."),
        ]),
        ("Performances & spécifications", [
            ("Quels sont l'épaisseur et le poids ?", "Fine 2,5–2,8 mm à ~4,2 kg/m² ; moyenne 3–4 mm à 5,2–5,6 kg/m² ; épaisse 4–11 mm à 8,4–8,6 kg/m² — environ 1/5 du carrelage et 1/8 de la pierre naturelle."),
            ("Quelle est la classification au feu ?", "Standard B1 difficilement inflammable ; les versions modifiées ignifugées atteignent A2-s1,d0 (selon le rapport d'usine)."),
            ("Est-ce écologique ? Contient-elle du formaldéhyde ?", "Matériau minéral inorganique sans colle organique. SGS : formaldéhyde et benzène non détectés, radioactivité classe A — utilisable en crèches et hôpitaux."),
            ("Quelle durée de vie ?", "Durée de vie prévue 10–15 ans (vieillissement accéléré tiers). Les premières poses ne montrent aucun vieillissement après plus de 8 ans."),
            ("Résiste-t-elle au gel-dégel et aux typhons ?", "Elle passe 50 cycles gel-dégel sans fissure, et résiste à des vents de force 12 (typhon) lorsqu'elle est bien collée — les projets en hauteur exigent des essais d'arrachement."),
        ]),
        ("Pose", [
            ("Quel support est requis ? Faut-il décaper les vieux murs ?", "Un enduit ciment sain, un ancien carrelage bien adhérent ou une ancienne peinture non poudreuse conviennent. Les vieux murs n'ont généralement pas besoin d'être décapés — seules les zones creuses/poudreuses sont traitées."),
            ("Quelle colle utiliser ?", "Uniquement la colle spéciale pierre flexible. Une colle carrelage ordinaire ou un mortier ciment provoqueront décollement et creux."),
            ("Quelles sont les étapes de pose ?", "Quatre étapes : préparation du support → colle → pression du panneau → finition des joints. Environ 50 % plus rapide que la pierre traditionnelle."),
            ("Combien pose un ouvrier par jour ? Délai d'un chantier ?", "Un poseur confirmé fait 30–40 m²/jour en façade. Une façade de 3 000 m² prend 20–30 jours, préparation incluse."),
            ("Température et séchage requis ?", "Idéalement 5–35°C. Éviter l'eau 24 h après pose, séchage 3–7 jours, prise complète de la colle ~14 jours."),
        ]),
        ("Prix & commande", [
            ("Combien coûte le mètre carré ?", "Les prix usine sont établis par taille et par série ; les commandes en volume font l'objet d'un devis — contactez-nous pour un tarif à jour."),
            ("Quelle est la quantité minimum ?", "500 m² par texture/couleur pour les nouveaux clients ; moins pour échantillons et essais. Export du stock dès un carton."),
            ("Puis-je recevoir des échantillons ?", "Oui — kit d'échantillons gratuit (panneaux, catalogue, fiches techniques). Le premier envoi peut entraîner un coût de transport."),
            ("Délais de production et livraison ?", "Stock : 3–7 jours ; sur-mesure/grandes séries : 15–30 jours. Export FOB et CIF."),
            ("Proposez-vous l'OEM / la marque privée ?", "Oui, sur une ligne OEM dédiée : texture, taille et emballage personnalisés. Quantités minimales à convenir."),
        ]),
        ("Certifications & garantie", [
            ("Quels certificats et rapports avez-vous ?", "ISO 9001, ISO 14001, ISO 45001, marquage CE, China Green Product et rapports SGS (feu, RoHS, antibactérien, vieillissement). Chaque lot part avec un certificat."),
            ("Quelle est la garantie ?", "Garantie produit 10–15 ans (selon contrat). Le fabricant couvre les défauts du produit pendant la période."),
            ("Que faire en cas de décollement ou de creux ?", "On diagnostique d'abord la cause (support, colle, météo). Les petites zones s'injectent, les grandes se refont. Le SAV évalue sur place."),
            ("Casse ou réassort ?", "Vérifiez à réception et signalez sous 24 h avec photos pour remplacement. Pour un réassort, donnez le numéro de commande pour retrouver le même lot."),
            ("Quel délai de réponse SAV ?", "Réponse sous 24 h, plan sous 48 h, visite sur site sous 3–7 jours ouvrés si nécessaire."),
        ]),
        ("Applications & comparaison", [
            ("Pour l'intérieur ou l'extérieur ?", "Les deux. L'extérieur est l'usage principal (rénovation, hôtels, grande hauteur) ; à l'intérieur, murs d'accent et espaces publics."),
            ("Peut-elle servir en grande hauteur et climats extrêmes ?", "Oui — éprouvée de −30°C à +50°C. La grande hauteur exige un renfort d'ingénierie."),
            ("Comparée à l'enduit pierre, la pierre agrafée et l'aluminium ?", "L'enduit est bon marché mais à refaire ; la pierre est belle mais lourde et chère ; l'aluminium est moderne mais coûteux. La pierre flexible est légère, ~60 % moins chère que la pierre et deux fois plus rapide à poser."),
            ("Peut-elle servir de sol ou autour d'une piscine ?", "Les produits standards sont pour murs. Le sol exige la série épaisse, les zones humides l'antidérapant — précisez l'usage pour un bon choix."),
            ("Acceptation du marché et perspectives ?", "Présente en Chine depuis ~15 ans, elle croît en rénovation, tourisme culturel et préfabriqué export — une courbe ascendante."),
        ]),
        ("Devenir distributeur", [
            ("Y a-t-il des frais de franchise ? Des prérequis ?", "Aucun frais — quelques milliers de yuans pour le présentoir d'échantillons suffisent pour démarrer. Expérience bâtiment/rénovation et clients locaux appréciés."),
            ("Comment les territoires sont-ils répartis ?", "Agence exclusive par ville, protection de territoire inscrite au contrat."),
            ("Faut-il détenir du stock ?", "Non — modèle zéro stock : la commande du client est expédiée directement par l'usine."),
            ("Quel soutien apporte le siège ?", "Formation gratuite complète (produit, pose, scripts, vidéo courte), remboursement publicité jusqu'à 50 % et remises progressives de 3 à 8 %."),
            ("Comment devenir agent ?", "Contactez l'équipe partenariats, envoyez vos informations, visitez l'usine ou assistez à un brief en ligne ; si ça convient, on signe et on expédie les présentoirs."),
        ]),
    ],
    "es": [
        ("Producto y material", [
            ("¿Qué es exactamente la piedra flexible?", "La piedra flexible (porcelana blanda) es un «revestimiento flexible de mineral inorgánico modificado». Está hecha de minerales inorgánicos modificados y moldeados, por lo que es esencialmente «piedra que se dobla» — ni plástico ni resina."),
            ("¿En qué se diferencia del azulejo, el revestimiento pétreo y la piedra natural?", "El azulejo es duro, frágil y pesado (18–30 kg/m²); el revestimiento pétreo es una pintura que hay que rehacer en 5–8 años; la piedra natural es pesada y cara. La piedra flexible es blanda, ligera (2–8 kg/m²) y fina, y se pega directamente sobre muros viejos."),
            ("¿Por qué puede doblarse?", "El proceso de «modificación» vuelve flexible la estructura mineral: conserva la dureza de la piedra y gana tenacidad, doblándose hasta 180°."),
            ("¿Qué texturas imita?", "Más de 90 texturas en tres series: piedra (travertino, caliza, pizarra, granito), madera (pino, haya, madera carbonizada), ladrillo y tejidos."),
            ("¿Se agrieta o decolora?", "En uso normal no se agrieta (es flexible y absorbe pequeños movimientos). El color es en masa (no impreso), pasó 4000 h de envejecimiento xenón, sin decoloración visible tras 10+ años al exterior."),
        ]),
        ("Rendimiento y especificaciones", [
            ("¿Qué espesor y peso tiene?", "Fino 2,5–2,8 mm a ~4,2 kg/m²; medio 3–4 mm a 5,2–5,6 kg/m²; grueso 4–11 mm a 8,4–8,6 kg/m² — cerca de 1/5 del azulejo y 1/8 de la piedra natural."),
            ("¿Qué clasificación de fuego tiene?", "Estándar B1 retardante; las versiones modificadas ignífugas alcanzan A2-s1,d0 (según el informe de fábrica)."),
            ("¿Es ecológica? ¿Contiene formaldehído?", "Material mineral inorgánico sin cola orgánica. SGS: formaldehído y benceno no detectados, radiactividad clase A — apta para guarderías y hospitales."),
            ("¿Cuánto dura?", "Vida útil de diseño 10–15 años (envejecimiento acelerado por terceros). Las primeras obras no muestran envejecimiento tras 8+ años."),
            ("¿Soporta hielo-deshielo y tifones?", "Pasa 50 ciclos de hielo-deshielo sin grietas, y soporta vientos de categoría 12 (tifón) bien pegada — en altura se exigen ensayos de arrancamiento."),
        ]),
        ("Instalación", [
            ("¿Qué sustrato se requiere? ¿Hay que retirar muros viejos?", "Sirven un revoque de cemento sano, azulejo viejo bien adherido o pintura vieja que no se descascara. Los muros viejos normalmente no se retiran — solo se tratan las zonas sueltas o huecas."),
            ("¿Qué adhesivo debo usar?", "Solo el adhesivo especial para piedra flexible. El adhesivo de azulejo común o el mortero de cemento causan despegue y huecos."),
            ("¿Cuáles son los pasos de instalación?", "Cuatro pasos: preparar la superficie, aplicar adhesivo, presionar el panel y rematar las juntas. Un 50% más rápido que la piedra tradicional."),
            ("¿Cuánto instala un operario al día? ¿Plazos de obra?", "Un operario experto hace 30–40 m²/día en fachada. Una fachada de 3 000 m² tarda 20–30 días con preparación."),
            ("¿Qué temperatura y curado se necesitan?", "Lo ideal es 5–35°C. Evitar agua 24 h tras instalar, curar 3–7 días; el curado total del adhesivo toma ~14 días."),
        ]),
        ("Precios y pedidos", [
            ("¿Cuánto cuesta el metro cuadrado?", "Los precios de fábrica se establecen por tamaño y serie; los pedidos al por mayor se cotizan aparte — contáctenos para una tarifa actualizada."),
            ("¿Cuál es el pedido mínimo?", "500 m² por textura/color para clientes nuevos; menos para muestras y pruebas. Exportación desde una caja."),
            ("¿Puedo recibir muestras?", "Sí: kit de muestras gratis (paneles, catálogo y fichas técnicas). El primer envío puede implicar flete."),
            ("¿Plazos de producción y envío?", "Stock: 3–7 días; personalizado/grandes: 15–30 días. Soportamos FOB y CIF."),
            ("¿Ofrecen OEM / marca privada?", "Sí, en línea OEM dedicada: textura, tamaño y embalaje personalizados. Mínimos a convenir."),
        ]),
        ("Certificaciones y garantía", [
            ("¿Qué certificaciones e informes tienen?", "ISO 9001, ISO 14001, ISO 45001, marcado CE, China Green Product e informes SGS (fuego, RoHS, antibacteriano, envejecimiento). Cada lote sale con certificado."),
            ("¿Cuál es la garantía?", "Garantía de producto de 10–15 años (según contrato). El fabricante cubre defectos de producto durante el período."),
            ("¿Qué hacer si se despega o quedan huecos?", "Primero se diagnostica la causa (sustrato, adhesivo, clima). Zonas pequeñas se inyectan; grandes se rehacen. El servicio evalúa en obra."),
            ("¿Roturas o repedidos?", "Verifica al recibir y reporta con fotos en 24 h para reposición. Para repedidos, indica el número de pedido para igualar el lote."),
            ("¿Qué velocidad de respuesta posventa?", "Respuesta en 24 h, plan en 48 h, visita en 3–7 días laborables si hace falta."),
        ]),
        ("Aplicaciones y comparación", [
            ("¿Para interior o exterior?", "Ambos. El exterior es el uso principal (renovación, hoteles, altura); en interior, muros de acento y zonas públicas."),
            ("¿Sirve en altura y climas extremos?", "Sí — probado de −30°C a +50°C. En altura se requiere refuerzo de sistema."),
            ("¿Comparada con revestimiento pétreo, piedra colgada y aluminio?", "El revestimiento es barato pero hay que rehacerlo; la piedra es bella pero pesada y cara; el aluminio es moderno pero costoso. La piedra flexible es ligera, ~60% más barata que la piedra y el doble de rápida de instalar."),
            ("¿Sirve como suelo o junto a piscina?", "Los productos estándar son para muros. El suelo exige la serie gruesa y las zonas húmedas la antideslizante — indícanos el uso para elegir bien."),
            ("¿Aceptación del mercado y perspectivas?", "Lleva ~15 años en China y crece en renovación, turismo cultural y prefabricado de exportación — en curva ascendente."),
        ]),
        ("Distribución y franquicia", [
            ("¿Hay cuota de franquicia? ¿Requisitos?", "Cuota cero — unos miles de yuanes por el expositor de muestras bastan para empezar. Se valora experiencia en materiales/renovación y clientes locales."),
            ("¿Cómo se reparten los territorios?", "Agencia exclusiva por ciudad, con protección de territorio en contrato."),
            ("¿Hay que mantener stock?", "No — modelo sin stock: la fábrica envía directo cuando el cliente pide."),
            ("¿Qué apoyo da la central?", "Formación gratuita completa (producto, instalación, guiones, vídeo corto), reembolso de publicidad de hasta el 50% y rebates escalonados de 3–8%."),
            ("¿Cómo me hago agente?", "Contacta al equipo de alianzas, envía tu información, visita la fábrica o asiste a una sesión online; si encaja, firmamos y enviamos expositores."),
        ]),
    ],
    "ar": [
        ("المنتج والخامة", [
            ("ما هو الحجر المرن بالضبط؟", "الحجر المرن (البورسلين الناعم) هو «كسوة مرنة من معادن غير عضوية معدّلة». يُصنع من معادن غير عضوية تُعدّل وتُشكّل، فهو في جوهره «حجر ينحني» — ليس بلاستيكًا ولا راتينجًا."),
            ("ما الفرق بينه وبين البلاط ودهان الحجر والحجر الطبيعي؟", "البلاط صلب وهش وثقيل (18–30 كجم/م²)؛ دهان الحجر طلاء يحتاج إعادة كل 5–8 سنوات؛ الحجر الطبيعي ثقيل ومكلف. الحجر المرن ناعم وخفيف (2–8 كجم/م²) ورقيق، ويُلصق مباشرة على الجدران القديمة."),
            ("لماذا يمكن أن ينحني؟", "عملية «التعديل» تجعل البنية المعدنية غير العضوية مرنة: تحافظ على صلابة الحجر وتضيف متانة، فينحني حتى 180 درجة."),
            ("ما الخامات التي يحاكيها؟", "أكثر من 90 خامة في ثلاث سلاسل: حجر (ترافرتين وحجر جيري وأردواز وغرانيت)، وخشب (صنوبر وزان وخشب محروق)، وطوب ونسيج."),
            ("هل يتشقق أو يبهت؟", "في الاستخدام العادي لا يتشقق (مرن ويمتص الحركة البسيطة). اللون في كامل السماكة (غير مطبوع)، واجتاز اختبار تقادم زينون 4000 ساعة دون بهتان ظاهر بعد 10+ سنوات في الخارج."),
        ]),
        ("الأداء والمواصفات", [
            ("ما السماكة والوزن؟", "رقيق 2.5–2.8 مم بوزن ~4.2 كجم/م²؛ متوسط 3–4 مم بوزن 5.2–5.6 كجم/م²؛ سميك 4–11 مم بوزن 8.4–8.6 كجم/م² — نحو 1/5 وزن البلاط و1/8 وزن الحجر الطبيعي."),
            ("ما فئة مقاومة الحريق؟", "الأساسية B1 مثبطة للهب؛ النسخ المعدّلة المقاومة للحريق تصل إلى A2-s1,d0 (حسب تقرير المصنع)."),
            ("هل هو صديق للبيئة؟ هل يحتوي فورمالدهيد؟", "مادة معدنية غير عضوية دون غراء عضوي. فحص SGS: فورمالدهيد وبنزين غير مكتشفين، والنشاط الإشعاعي فئة A — يصلح للحضانات والمستشفيات."),
            ("كم عمره الافتراضي؟", "عمر التصميم 10–15 سنة (تقادم مُسرَّع بجهة خارجية). أقدم المشاريع لا تُظهر تقادمًا ظاهرًا بعد 8+ سنوات."),
            ("هل يتحمل التجميد والذوبان والأعاصير؟", "يجتاز 50 دورة تجميد وذوبان دون تشقق، ويتحمل رياحًا حتى الفئة 12 (إعصار) عند التثبيت الجيد — والمباني العالية تتطلب اختبارات نزع."),
        ]),
        ("التركيب", [
            ("ما الأساس المطلوب؟ هل يجب إزالة الجدران القديمة؟", "تناسب المحارة الأسمنتية المتينة والبلاط القديم المتماسك والدهان القديم غير المتفتت. الجدران القديمة غالبًا لا تُزال — تُعالج المناطق المفككة أو المجوفة فقط."),
            ("ما اللاصق المستخدم؟", "يجب استخدام اللاصق المخصص للحجر المرن. اللاصق العادي للبلاط أو الملاط الأسمنتي يسبب التفريغ والتساقط."),
            ("ما خطوات التركيب؟", "أربع خطوات: تجهيز السطح، وضع اللاصق، الضغط على اللوح، وإنهاء الفواصل. أسرع بنحو 50% من الحجر التقليدي."),
            ("كم يركّب العامل يوميًا؟ وما مدة المشروع؟", "العامل الماهر يركّب 30–40 م² يوميًا للواجهات. واجهة 3000 م² تستغرق نحو 20–30 يومًا مع التجهيز."),
            ("ما درجة الحرارة والمعالجة المطلوبة؟", "الأفضل 5–35 درجة مئوية. تجنّب الماء 24 ساعة بعد التركيب، والمعالجة 3–7 أيام، والتصلب الكامل للاصق نحو 14 يومًا."),
        ]),
        ("الأسعار والطلب", [
            ("كم سعر المتر المربع؟", "تُحتسب أسعار المصنع حسب المقاس والسلسلة؛ وتُسعّر الطلبات بالجملة بعرض سعر منفصل — تواصل معنا للحصول على سعر محدّث."),
            ("ما الحد الأدنى للطلب؟", "500 م² لكل خامة/لون للعملاء الجدد؛ وأقل للعينات والتجارب. التصدير من المخزون يبدأ من صندوق واحد."),
            ("هل يمكنني الحصول على عينات؟", "نعم — مجموعة عينات مجانية (ألواح خامات وكتالوج وأوراق مواصفات). الشحنة الأولى قد تتضمن تكلفة الشحن."),
            ("ما مهلة الإنتاج والشحن؟", "من المخزون 3–7 أيام؛ الطلبات المخصصة/الكبيرة 15–30 يومًا. ندعم التصدير FOB وCIF."),
            ("هل تقدمون OEM / علامة خاصة؟", "نعم، على خط OEM مخصص: خامة ومقاس وتغليف حسب الطلب، والحد الأدنى يُتفق عليه."),
        ]),
        ("الشهادات والضمان", [
            ("ما الشهادات والتقارير لديكم؟", "ISO 9001 وISO 14001 وISO 45001 وعلامة CE وChina Green Product وتقارير SGS (حريق وRoHS ومضاد للبكتيريا وتقادم). كل دفعة تُشحن بشهادة."),
            ("ما مدة الضمان؟", "ضمان المنتج 10–15 سنة (حسب العقد)، ويغطي المصنع عيوب المنتج خلال فترة الضمان."),
            ("ماذا عند التساقط أو التفريغ؟", "نشخّص السبب أولًا (الأساس أو اللاصق أو الطقس). المناطق الصغيرة تُعالج بالحقن، والكبيرة تُعاد، ويقيّم فريق ما بعد البيع في الموقع."),
            ("ماذا عن الكسر أو إعادة الطلب؟", "افحص عند الاستلام وأبلغ بالصور خلال 24 ساعة للاستبدال. لإعادة الطلب قدّم رقم الطلب الأصلي لمطابقة الدفعة."),
            ("ما سرعة استجابة ما بعد البيع؟", "رد خلال 24 ساعة، وخطة خلال 48 ساعة، وزيارة موقع خلال 3–7 أيام عمل عند الحاجة."),
        ]),
        ("التطبيقات والمقارنة", [
            ("هل هو للاستخدام الداخلي أم الخارجي؟", "كلاهما. الاستخدام الخارجي هو الأساسي (التجديد والفنادق والمباني العالية)؛ وداخليًا يُستخدم للجدران المميزة والمناطق العامة."),
            ("هل يصلح للمباني العالية والمناخات القاسية؟", "نعم — مُجرّب من -30 إلى +50 درجة مئوية. المباني العالية تتطلب تعزيزًا هندسيًا للنظام."),
            ("مقارنة بدهان الحجر والحجر المعلّق والألمنيوم؟", "الدهان رخيص لكنه يحتاج إعادة؛ الحجر جميل لكنه ثقيل ومكلف؛ الألمنيوم عصري لكنه مكلف. الحجر المرن خفيف وأرخص من الحجر بنحو 60% وأسرع تركيبه بمرتين."),
            ("هل يصلح كأرضية أو حول حوض سباحة؟", "المنتجات الأساسية للجدران. الأرضية تحتاج السلسلة السميكة، والمناطق الرطبة تحتاج المضادة للانزلاق — أخبرنا بالاستخدام لنختار الصحيح."),
            ("ما تقبّل السوق وآفاقه؟", "موجود في الصين منذ نحو 15 سنة وينمو في التجديد والسياحة الثقافية والبناء الجاهز للتصدير — في منحنى صاعد."),
        ]),
        ("الوكالة والشراكة", [
            ("هل هناك رسوم وكالة؟ وما الشروط؟", "لا رسوم — بضعة آلاف يوان لحامل العينات تكفي للبدء. تُفضَّل الخبرة في مواد البناء/التشطيب ووجود عملاء محليين."),
            ("كيف تُقسَّم المناطق؟", "وكالة حصرية لكل مدينة، مع حماية المنطقة المنصوص عليها في العقد."),
            ("هل يجب الاحتفاظ بمخزون؟", "لا — نموذج بدون مخزون: يُشحن طلب العميل مباشرة من المصنع."),
            ("ما الدعم الذي تقدمه الإدارة؟", "تدريب مجاني كامل (المنتج والتركيب والنصوص والتسويق بالفيديو القصير)، وسداد حتى 50% من الإعلانات، وحوافز متدرجة 3–8%."),
            ("كيف أصبح وكيلًا؟", "تواصل مع فريق الشراكات، وأرسل بياناتك، ثم زر المصنع أو احضر عرضًا عبر الإنترنت؛ وإن كان مناسبًا نوقّع ونشحن حوامل العينات."),
        ]),
    ],
}


# merge the extra 5 Q&A per category (faq_extra.py) into the base 5
try:
    import faq_extra
    for _lang, _cats in faq_extra.EXTRA.items():
        for _i, _extra in enumerate(_cats):
            QA[_lang][_i][1].extend(_extra)
except ImportError:
    pass


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def faq_schema(lang):
    main = []
    for cat, qas in QA[lang]:
        for q, a in qas:
            main.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": main}, ensure_ascii=False)


def build(lang):
    t_head = GP.HEAD[lang]
    body_parts = [
        f'<section class="page-header"><div class="container"><h1>{GP.LANGS[lang]["nav"][7][0]}</h1><p>{t_head["privacy_sub"]}</p></div></section>',
        '<div class="section" style="padding-top:20px"><div class="container">',
        f'<div class="breadcrumb"><a href="./">{GP.LANGS[lang]["nav"][0][0]}</a> / <span>{GP.LANGS[lang]["nav"][7][0]}</span></div>',
    ]
    for cat, qas in QA[lang]:
        body_parts.append(f'<h2 class="section-title" style="margin:36px 0 16px">{esc(cat)}</h2><div class="faq-list">')
        for i, (q, a) in enumerate(qas, 1):
            body_parts.append(f'<div class="faq-item"><button class="faq-q">Q{i}: {esc(q)}</button><div class="faq-a"><p>{esc(a)}</p></div></div>')
        body_parts.append("</div>")
    body_parts.append('</div></div>')
    body_parts.append(f'<section class="cta-bar"><div class="container"><h2>{GP.ABOUT_CTA[lang][0]}</h2><p>{GP.ABOUT_CTA[lang][1]}</p><a href="contact" class="btn btn-primary btn-lg">{GP.ABOUT_CTA[lang][2]}</a></div></section>')
    body = "\n".join(body_parts)
    desc = FAQ_DESC[lang]
    return GP.head_html(lang, GP.LANGS[lang]["nav"][7][0], desc, "faq", faq_schema(lang)) + body + GP.footer_html(lang)


FAQ_DESC = {
    "en": "Answers about flexible stone (MCM) \u2014 material, specifications, installation, pricing, certifications and warranty. 70 questions across 7 categories, answered by the manufacturer.",
    "zh": "软瓷（MCM 柔性石材）常见问题解答：材质、规格参数、施工安装、价格与订购、认证质保、应用对比。7 大类共 70 个问答，厂家直答，帮您快速了解软瓷墙板。",
    "ru": "Ответы о гибком камне (MCM): материал, характеристики, монтаж, цены, сертификаты и гарантия. 70 вопросов в 7 категориях — от производителя.",
    "ko": "플렉시블 스톤(MCM)에 대한 답변 — 소재, 사양, 시공, 가격, 인증 및 보증. 7개 카테고리 70개 질문, 제조사가 직접 답변합니다.",
    "fr": "Réponses sur la pierre flexible (MCM) — matériau, spécifications, pose, prix, certifications et garantie. 70 questions en 7 catégories, par le fabricant.",
    "es": "Respuestas sobre la piedra flexible (MCM) — material, especificaciones, instalación, precios, certificaciones y garantía. 70 preguntas en 7 categorías, del fabricante.",
    "ar": "إجابات عن الحجر المرن (MCM) — الخامة والمواصفات والتركيب والأسعار والشهادات والضمان. 70 سؤالًا في 7 فئات، يجيب عنها المصنع مباشرة.",
}


DIRS = {"en": "", "zh": "zh", "ru": "ru", "ko": "ko", "fr": "fr", "es": "es", "ar": "ar"}


def main():
    for lang in QA:
        d = DIRS[lang]
        out = ROOT / d / "faq.html" if d else ROOT / "faq.html"
        out.write_text(build(lang), encoding="utf-8")
        print(f"Generated {d + '/' if d else ''}faq.html ({sum(len(q) for _, q in QA[lang])} Q&A)")


if __name__ == "__main__":
    main()
