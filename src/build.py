#!/usr/bin/env python3
"""Static site generator for doubledutycrew.com. One config, EN + RU, no deps.

Usage: python3 build.py OUT_DIR
"""
import hashlib as _h
import json
import os
import re
import shutil
import sys

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
ASSET_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("styles.css", "app.js", "track.js", "photos.js", "photos.css"))).hexdigest()[:8]
from html import escape, unescape
from urllib.parse import quote
import datetime

from prices import P, brief, check_sources, fill
import ask_form

SITE = {
    "name": "Double Duty Crew",
    "domain": "https://doubledutycrew.com",
    "phone_display": "(754) 231-0767",
    "phone_e164": "+17542310767",
    "email": "doubledutycrew@gmail.com",
    "base_city": "Hallandale Beach",
    "region": "FL",
    "hours_en": "Every day, 8 am – 8 pm; Sunday visits from 1:30 pm. Same-day visits when the schedule allows.",
    "hours_uk": "Щодня, 8:00–20:00; у неділю приїжджаємо з 13:30. Того ж дня, якщо є вікно.",
    "hours_es": "Todos los días, 8 am – 8 pm; los domingos, visitas desde la 1:30 pm. Visitas el mismo día cuando la agenda lo permite.",
    "hours_ru": "Каждый день, 8:00–20:00; в воскресенье приезжаем с 13:30. В тот же день, если есть окно.",
    # The same hours for machines (JSON-LD); keep in step with hours_* above: on Sunday the first visit is at 1:30 pm.
    "opening": [(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "08:00", "20:00"),
                (["Sunday"], "13:30", "20:00")],
    # Fill in when known. Empty values are skipped everywhere.
    "google_review_url": "",  # from GBP after verification: "Ask for reviews" link
    "google_profile_url": "",
    "thumbtack_url": "",
    # Thumbtack "Copy shareable link" (profile > Reviews): reviews from clients who did not
    # hire through Thumbtack, up to 10. Thumbtack clients get the request inside Thumbtack.
    "thumbtack_review_url": "https://www.thumbtack.com/reviews/services/598086987298037783/write-customer-review?token=1%2C598086987298037783%2C1800038888%2C47b7ce4e70ad627092fe2043cba564db93bfea07a54d4c861cd9ccafcc00c427",
    "yelp_url": "",
    "facebook_url": "https://www.facebook.com/profile.php?id=61597432566043",
    "nextdoor_url": "https://nextdoor.com/page/double-duty-crew-oakland-park-fl/",
    "instagram_url": "https://www.instagram.com/doubledutycrew/",
    "threads_url": "https://www.threads.com/@doubledutycrew",
    "youtube_url": "https://www.youtube.com/@doubledutycrew",
    "substack_url": "https://doubledutycrew.substack.com",
    # Messengers, analytics and search verification: empty = not shown / not loaded.
    "whatsapp_e164": "",       # digits only with country code, e.g. "17542310767"
    "telegram_username": "",   # without @
    "lead_api": "/api/lead",   # served by the Worker in worker/
    # Scroll film of the DD-01 console on the home page. Frames live on the ddc-film Worker (film/), never in docs/.
    # "on": False builds the page without it, which is also the rollback. "version" is the package folder, e.g. "dd01-1a2b3c4d".
    "film": {"on": True, "version": "dd01-0a0872d4", "set": "home", "room": "stage", "cut": "home2", "screens": 7, "told": "4,5,7", "light": "studio", "cut_frame": 348},
    # The coast board, section "Where we work" on the home page. "on": False builds a plain list of the cities instead (the rollback).
    # "version" names the package of scroll frames on the ddc-shore Worker, e.g. "shore-1a2b3c4d" (never in docs/); empty means
    # there is none: the board stands still on its last picture and takes no scroll of its own.
    "coast": {"on": True, "version": "shore-219faa3d"},
    "newsletter": True,  # src/newsletter.py; False takes it off the whole site
    "turnstile_sitekey": "0x4AAAAAAG5aL__Bjr9G7gDF",   # public site key; empty keeps the form on the text-message path
    "ga4_id": "G-NLW1N5JJJ5",  # e.g. "G-XXXXXXXXXX"
    "meta_pixel_id": "1816630559408556",  # Meta Pixel id; the Worker sends the same Lead server-side (worker/README.md)
    "cf_web_analytics": True,  # Cloudflare Web Analytics, switched on in the Cloudflare dashboard (beacon injected by the proxy)
    "clarity_id": "zxmw9qgtay",  # Microsoft Clarity project id: session recordings + heatmaps, form fields masked
    "gads_id": "AW-18647650214",             # Google Ads tag, e.g. "AW-123456789"
    "gads_lead_label": "QGcBCNOejdMdEKaf8rtF",     # conversion label for a lead the Worker saved
    "gads_call_label": "aVT0CNaejdMdEKaf8rtF",     # conversion label for a tap on the phone number
    "gsc_verification": "",    # Google Search Console meta tag content
    "bing_verification": "",
    "geo": (25.9812, -80.1484),
    "insured": False,  # True once GL insurance is active: shows COI line
    "rate_one": 65,
    "rate_two": 110,
    "min_hours": 2,
    "visit_min": P["MIN"],  # price menu v2: charged when the order adds up to less
    # Friend gift (/gift/?from=Kim&c=KIM-7Q): the friend gets money off a first job; the client
    # who shares it may earn a thank-you (5 and 10 paid friends), disclosed on the page. Change the amounts here only; the page is built from them.
    "gift": {"small_usd": 50, "small_min_usd": 249, "big_usd": 100, "big_min_usd": 599, "valid_days": 90},
}

# The core condo cities: chips on the home page and the short lists in structured data.
CITIES = [
    "Bal Harbour", "Sunny Isles Beach", "Golden Beach", "Aventura", "Hallandale Beach",
    "Surfside", "Miami Beach", "Hollywood", "Fort Lauderdale", "North Miami Beach",
    "Dania Beach", "Pembroke Pines",
]
# The whole service area, Southeast Florida, by county. The quote form offers every one of them.
COUNTIES = [
    ("Miami-Dade", [
        "Aventura", "Bal Harbour", "Bay Harbor Islands", "Coral Gables", "Cutler Bay", "Doral", "Golden Beach",
        "Hialeah", "Homestead", "Kendall", "Key Biscayne", "Miami", "Miami Beach", "Miami Gardens", "Miami Lakes",
        "Miami Shores", "North Bay Village", "North Miami", "North Miami Beach", "Palmetto Bay", "Pinecrest",
        "South Miami", "Sunny Isles Beach", "Surfside",
    ]),
    ("Broward", [
        "Coconut Creek", "Cooper City", "Coral Springs", "Dania Beach", "Davie", "Deerfield Beach",
        "Fort Lauderdale", "Hallandale Beach", "Hollywood", "Lauderdale-by-the-Sea", "Lauderhill",
        "Lighthouse Point", "Margate", "Miramar", "Oakland Park", "Parkland", "Pembroke Pines", "Plantation",
        "Pompano Beach", "Sunrise", "Tamarac", "Weston", "Wilton Manors",
    ]),
    ("Palm Beach", [
        "Boca Raton", "Boynton Beach", "Delray Beach", "Highland Beach", "Jupiter", "Lake Worth Beach",
        "Palm Beach", "Palm Beach Gardens", "Wellington", "West Palm Beach",
    ]),
]
ALL_CITIES = [c for _, cs in COUNTIES for c in cs]
assert set(CITIES) <= set(ALL_CITIES) and len(ALL_CITIES) == len(set(ALL_CITIES))

# Real client reviews, word for word as posted on Thumbtack. Never edit the text; add only real ones.
REVIEWS = [
    ("Very nice responded right away. Price was very affordable, and I got it done before Christmas to have my family over to enjoy. I definitely highly recommend", "Sabrina E.", "Thumbtack"),
    ("They are two nice gentlemen and worked pretty quickly for a fair price.", "Yanick R.", "Thumbtack"),
    ("Excellent work very professional and very friendly.", "Marco B.", "Thumbtack"),
    ("Amazing! Very kind and thoughtful! Made sure everything was where i wanted it and was able to make time for me ion such short notice. Would recommend and totally appreciate them :) Will be using their services again!", "Skyler V.", "Thumbtack"),
    ("Double Duty Crew raises the standard of service in Miami. The team assembled a large European wardrobe with precision, efficiency, and excellent attention to detail. Their professionalism, respect for our home, and thoughtful approach throughout the installation were particularly appreciated. They also followed up to ensure everything was functioning properly. Quality workmanship, strong work ethic, and high professional standards. Well worth hiring.", "Jhon N.", "Thumbtack"),
    ("Great experience from start to finish! They responded to my inquiry promptly and made the scheduling process seamless. They arrived on time, worked efficiently, and completed the job much quicker than I anticipated. I truly appreciated their professionalism and would definitely use their services again. Highly recommend!", "Finn J.", "Thumbtack"),
    ("Everything was done perfect. The nicest gentleman who were not only knowledgeable but personable and communicative. *****5 Stars!!!!!", "Jody J.", "Thumbtack"),
]
# What the job was, as Thumbtack shows it (Jhon N. names it in the text). No label: the site does not say.
REVIEW_JOB = {"Sabrina E.": "furniture-assembly", "Yanick R.": "furniture-assembly", "Finn J.": "furniture-assembly",
              "Jhon N.": "furniture-assembly", "Skyler V.": "tv-mounting", "Marco B.": "fitness"}
FITNESS = {"en": "Fitness equipment assembly", "ru": "Сборка тренажёра", "uk": "Складання тренажера", "es": "Montaje de equipo de ejercicio"}
# Which reviews stand on which service page; on a page with a price builder the first one is under the builder.
# Finn J. is left off the furniture page: the photo of that job is there and must not be tied to a name.
REVIEW_PICKS = {
    "tv-mounting": ("Skyler V.", "Finn J.", "Yanick R.", "Jody J."),
    "furniture-assembly": ("Sabrina E.", "Jhon N.", "Yanick R.", "Marco B."),
    "setup-day": ("Jody J.", "Jhon N.", "Finn J.", "Skyler V."),
    "home-setup": ("Skyler V.", "Finn J.", "Jody J."),
    "small-repairs": ("Jody J.", "Skyler V.", "Finn J."),
    "heavy-lifting": ("Yanick R.", "Jody J.", "Finn J."),
    "closets": ("Jhon N.", "Sabrina E.", "Yanick R."),
    "city": ("Skyler V.", "Jhon N."),
    "fitness": ("Marco B.", "Jhon N.", "Sabrina E.", "Yanick R."),   # the ad page of gym and patio assembly
}
assert all(len(set(v)) == len(v) and set(v) <= {n for _, n, _ in REVIEWS} for v in REVIEW_PICKS.values())
assert "Finn J." not in REVIEW_PICKS["furniture-assembly"]
R1, R2, MH = SITE["rate_one"], SITE["rate_two"], SITE["min_hours"]
VM = SITE["visit_min"]
# Furniture visit minimum: with assembly in the order the floor is this, not the general one.
FVM = P["MINF"]

SERVICES = [
    {
        "slug": "furniture-assembly",
        "icon": "box",
        "price_from": FVM,
        "unit": "visit",
        "en": {
            "name": "Furniture assembly",
            "short": "IKEA, Wayfair, Amazon: beds, wardrobes, desks, cribs, patio sets.",
            "answer": f"Furniture assembly in {SITE['base_city']} and nearby is priced by the model: bed frame up to queen from $[A1] (king from $[A1k]), dresser from $[A3], desk, table or TV stand from $[A5], nightstand from $[A3n], IKEA PAX from $[A4] per section. Three or four pieces in one visit: 5% off the assembly; five or more: 10% off. The visit minimum with furniture is ${FVM}, and we confirm the total from a photo of the box label before we come.",
            "do": ["IKEA, Wayfair, Amazon, West Elm and similar flat-pack furniture", "Beds, wardrobes, dressers, desks, bookcases, cribs", "Wall anchoring of tall furniture against tipping: $[S1] a piece; for IKEA PAX it is in the section price", "Patio and balcony furniture", "Packaging broken down and taken to your building's trash room"],
            "faq": [("Do I need to be home?", "Someone has to let us in and check the result. You don't need to watch us work."), ("Do you bring tools?", "Yes. Drills, bits, anchors and levels come with us. You only provide the furniture.")],
        },
        "ru": {
            "name": "Сборка мебели",
            "short": "IKEA, Wayfair, Amazon: кровати, шкафы, столы, детские кроватки, мебель для балкона.",
            "answer": f"Сборка мебели в {SITE['base_city']} и рядом считается по модели: каркас кровати до queen от $[A1] (king от $[A1k]), комод от $[A3], стол или тумба под ТВ от $[A5], тумбочка от $[A3n], шкаф IKEA PAX от $[A4] за секцию. Три-четыре предмета за один выезд: скидка 5% на сборку, от пяти предметов 10%. Минимальный выезд с мебелью ${FVM}, точный итог называем до приезда по фото этикетки на коробке.",
            "do": ["Мебель IKEA, Wayfair, Amazon, West Elm и похожая", "Кровати, шкафы, комоды, столы, стеллажи, кроватки", "Крепление высокой мебели к стене от опрокидывания: $[S1] за предмет; у IKEA PAX входит в цену секции", "Мебель для патио и балкона", "Упаковку разбираем и относим в мусорную комнату здания"],
            "faq": [("Нужно ли быть дома?", "Кто-то должен открыть дверь и принять работу. Стоять рядом не нужно."), ("Вы приезжаете со своим инструментом?", "Да, всё привозим с собой. От вас только мебель.")],
        },
    },
    {
        "slug": "tv-mounting",
        "icon": "tv",
        "price_from": P["W1"],
        "unit": "job",
        "en": {
            "name": "TV & wall mounting",
            "short": "TVs, shelves, mirrors, art, curtain rods and blinds, on drywall or concrete.",
            "answer": f"TV mounting in {SITE['base_city']} starts at $[W1] for one TV up to 55 inches on your mount; 56-65 inches is $[W1L]. Concrete, block or metal-stud walls, which most South Florida condos have, add $[W1a].",
            "do": ["TVs up to 85 inches, fixed, tilting or full-motion mounts", "Concrete, block and drywall walls", "Shelves, mirrors, art, gallery walls", "Curtain rods, blinds and shades", "Cable covers on the wall surface"],
            "dont": ["Relocating or adding electrical outlets inside the wall: that needs a licensed electrician"],
            "faq": [("Can you hide the wires?", "We run them in a paintable cover on the wall surface. You buy the cover, and we send a link to one that fits. Running wires inside the wall or adding an outlet is electrical work, and we don't do it."), ("Do you sell mounts?", "The mount is yours to buy: we send a link to one that fits, or install the one you have.")],
        },
        "ru": {
            "name": "Монтаж ТВ и навеска",
            "short": "Телевизоры, полки, зеркала, картины, карнизы и жалюзи — на гипсокартон и бетон.",
            "answer": f"Повесить телевизор в {SITE['base_city']} — от $[W1] за один ТВ до 55 дюймов на вашем кронштейне; 56–65 дюймов — $[W1L]. Бетон, блок или металлические стойки, как в большинстве кондо Южной Флориды, +$[W1a].",
            "do": ["Телевизоры до 85 дюймов: фиксированные, наклонные, поворотные кронштейны", "Стены из бетона, блока и гипсокартона", "Полки, зеркала, картины, фотостены", "Карнизы, жалюзи, шторы", "Кабель-каналы по стене"],
            "dont": ["Переносить или добавлять розетки в стене: это работа лицензированного электрика"],
            "faq": [("Спрячете провода?", "Уложим в кабель-канал по стене, его можно покрасить. Короб покупаете вы, мы пришлём ссылку на подходящий. Провода внутри стены и новые розетки — работа электрика, мы её не делаем."), ("Кронштейн купите?", "Кронштейн покупаете вы: пришлём ссылку на подходящий или повесим ваш.")],
        },
    },
    {
        "slug": "heavy-lifting",
        "icon": "lift",
        "price_from": P["L1"],
        "unit": "block",
        "en": {
            "name": "Heavy lifting & rearranging",
            "short": "Two pairs of strong hands: rearrange rooms, carry to storage in your building, bring in a new sofa.",
            "answer": "A two-person crew for heavy lifting costs $[L1] for up to 2 hours, $[L1h3] for up to 3 and $[L1h4] for up to 4. We carry and rearrange inside your home and building; we don't load trucks or transport items.",
            "do": ["Rearranging furniture inside your home or condo", "Carrying items to and from a storage unit in your building", "Getting a new sofa, mattress or appliance into place", "Taking old furniture down to the curb or trash room"],
            "dont": ["Loading or unloading trucks and containers", "Transporting your belongings in our vehicle", "Disconnecting gas, water or electrical appliances"],
            "faq": [("Do you load rental trucks or containers?", "No. We work inside your home and building: carry, lift and rearrange."), ("Can you book the service elevator?", "Your building books it; we'll tell you how much time to reserve.")],
        },
        "ru": {
            "name": "Тяжёлое: поднять, переставить, занести",
            "short": "Две пары сильных рук: переставить мебель, отнести вещи в кладовую здания, занести новый диван.",
            "answer": "Бригада из двух человек — $[L1] до 2 часов, $[L1h3] до 3 часов, $[L1h4] до 4 часов. Носим и переставляем внутри дома и здания; траки не грузим и вещи не перевозим.",
            "do": ["Перестановка мебели в доме или кондо", "Отнести вещи в кладовую здания и обратно", "Занести и поставить новый диван, матрас, технику", "Вынести старую мебель к мусорке"],
            "dont": ["Загрузка и разгрузка траков и контейнеров", "Перевозка ваших вещей в нашей машине", "Отключение газа, воды или электрики у техники"],
            "faq": [("Арендованный трак загрузите?", "Нет. Работаем внутри дома и здания: поднять, перенести, переставить."), ("Грузовой лифт закажете?", "Его бронирует здание; скажем, на сколько времени брать.")],
        },
    },
    {
        "slug": "small-repairs",
        "icon": "wrench",
        "price_from": VM,
        "unit": "visit",
        "en": {
            "name": "Small home repairs",
            "short": "Drywall patches, re-caulking, sticky doors, cabinet hinges, weatherstripping, hardware.",
            "answer": f"Small repairs have flat prices: the first small fix is $[R1] and each extra one is $[R1x]; a drywall patch or a re-caulked tub is $[R3]. The visit minimum is ${VM}. Send a photo of the list and we'll send one total before we come. If something can't be judged from a photo, you get a price range first and a firm price on site before we start.",
            "do": ["Drywall holes and dents patched and sanded", "Bathtub, shower and kitchen re-caulking", "Doors that stick or don't latch, cabinet hinges, drawer slides", "Your new door lock in the same holes: $[R2], a battery smart lock $[R2S]", "Weatherstripping, door sweeps, peepholes, door stops", "Towel bars, hooks and other hardware"],
            "dont": ["Electrical work of any kind beyond changing a light bulb", "Plumbing work: leaks, pipes, toilets, water heaters", "Any job of $2,500 or more, structural work or work that needs a permit"],
            "faq": [("Can you do a whole punch list in one visit?", "Yes. Text us the list with photos and we'll send one flat total."), ("Do you paint?", "Touch-ups after our own patches, yes. Whole rooms, not yet.")],
        },
        "ru": {
            "name": "Мелкий ремонт",
            "short": "Дыры в гипсокартоне, замена герметика, заедающие двери, петли шкафов, уплотнители, фурнитура.",
            "answer": f"Мелкий ремонт по фиксированным ценам: первая мелкая починка $[R1], каждая следующая $[R1x]; заделка гипсокартона или новый герметик у ванны $[R3]. Минимальный выезд ${VM}. Пришлите фото списка, и мы назовём общую сумму до приезда. Если по фото не понять, сначала назовём вилку, а твёрдую цену на месте, до начала работы.",
            "do": ["Заделать дыры и вмятины в гипсокартоне", "Заменить герметик у ванны, душа, на кухне", "Заедающие двери, петли шкафов, направляющие ящиков", "Ваш новый дверной замок в те же отверстия: $[R2], умный на батарейках $[R2S]", "Уплотнители, пороги, глазки, стопоры", "Полотенцедержатели, крючки и фурнитура"],
            "dont": ["Электрика, кроме замены лампочки", "Сантехника: протечки, трубы, унитазы, бойлеры", "Работы от $2,500, несущие конструкции и всё, что требует разрешения"],
            "faq": [("Можно весь список за один приезд?", "Да. Пришлите список с фото, назовём одну сумму."), ("Красите?", "Подкрашиваем свои заделки. Целые комнаты пока нет.")],
        },
    },
    {
        "slug": "home-setup",
        "icon": "home",
        "price_from": P["H3"],
        "unit": "package",
        "en": {
            "name": "Snowbird open, close & storm prep",
            "short": "Your unit ready before you land, closed right when you leave, and storm-ready in between. Photo report every time.",
            "answer": "Opening or closing your unit starts at $[H3] for the two of us for 1.5 hours: assembly, hanging, AC filter and smoke-detector batteries changed, and a photo report for you or your manager. Your storm panels go up or come down on their existing tracks from $[H2], priced by photo.",
            "do": ["Unbox and assemble furniture", "Hang TVs, art, mirrors and curtains", "Replace the AC air filter and smoke-detector batteries", "Walk-through with photos of anything that needs a licensed pro", "Closing checklist when you leave: water off, AC set, fridge and balcony handled", "Storm prep: balcony furniture brought inside, windows and doors checked", "Your own storm panels put up or taken down on the tracks you already have"],
            "dont": ["New storm panels, shutters or tracks", "AC repair, plumbing or electrical repairs: we flag them and you call a licensed pro"],
            "faq": [("I'm not in Florida yet. Can you do it before I arrive?", "Yes, if the building lets us in. You get photos of every step."), ("Is it a fixed price?", "$[H3] covers the two of us for 1.5 hours. Extra time is billed hourly, and we tell you before going over.")],
        },
        "ru": {
            "name": "Квартира к приезду и отъезду, подготовка к шторму",
            "short": "Квартира готова к вашему прилёту, правильно закрыта при отъезде и готова к шторму. После каждого визита присылаем фотоотчёт.",
            "answer": "Подготовить квартиру к приезду или закрыть её на время отъезда — от $[H3] за 1,5 часа работы вдвоём: сборка, навеска, замена фильтра кондиционера и батареек в датчиках дыма, фотоотчёт вам или вашему менеджеру. Ваши штормовые панели ставим и снимаем на готовых рельсах от $[H2], цена по фото.",
            "do": ["Распаковать и собрать мебель", "Повесить ТВ, картины, зеркала, шторы", "Заменить фильтр кондиционера и батарейки датчиков дыма", "Обход с фото всего, где нужен лицензированный мастер", "Чек-лист при отъезде: вода перекрыта, кондиционер выставлен, холодильник и балкон в порядке", "Перед штормом: мебель с балкона внутрь, окна и двери проверены", "Ваши штормовые панели: поставить или снять на рельсах, которые уже есть"],
            "dont": ["Новые штормовые панели, ставни и рельсы", "Ремонт кондиционера, сантехники и электрики: отметим и подскажем вызвать специалиста"],
            "faq": [("Я ещё не во Флориде. Можно до приезда?", "Да, если здание нас пустит. Фото каждого шага пришлём."), ("Цена фиксированная?", "$[H3] — это 1,5 часа работы вдвоём. Дальше почасово, и предупредим заранее.")],
        },
    },
    {
        "slug": "setup-day",
        "icon": "home",
        "price_from": VM,
        "unit": "visit",
        "en": {
            "name": "Setup Day: your home in one day",
            "short": "New address, everything still in boxes? Two of us assemble, hang and place it all in one visit.",
            "answer": "Tell us what is on your list. We text you a fixed price for exactly that, and the smallest visit it fits: one task from $[MIN], two hours with one of us for $[B2], a half day with one of us for $[B3], a half day with both of us for $[B4h], or a full day with both of us for $[B4]. We assemble the furniture, hang the TVs, art, mirrors and curtains, place everything and take the packaging out.",
            "do": ["Furniture assembled and anchored to the wall", "TVs, art, mirrors, shelves, curtain rods and blinds on the wall", "Everything placed where you want it", "Floors and walls protected while we work", "Packaging taken to your building's trash or recycling area, vacuum before we leave", "Photos of the finished rooms the same day"],
            "dont": ["Electrical, plumbing, AC and wiring inside the wall", "Mounts, special anchors and other goods: yours", "Transport of furniture between addresses"],
            "faq": [("Will everything fit in one day?", "Send photos of the rooms and the boxes with a list. We tell you what fits before you book. If the list needs more time, you hear it and the price before the day, not on site."), ("What if my list is short?", "Then you don't need a Setup Day. We price it per task, from $[MIN], or as two hours or a half day with one of us, whichever costs you less."), ("Do I need to be home?", "Someone has to let us in, show where things go and check the result. You don't need to watch us work.")],
        },
        "ru": {
            "name": "Setup Day: дом за один день",
            "short": "Новый адрес, а всё ещё в коробках? Вдвоём соберём, повесим и расставим за один приезд.",
            "answer": "Расскажите, что у вас в списке. Пришлём фиксированную цену именно за него и самый короткий визит, в который он помещается: одна работа от $[MIN], два часа одного мастера $[B2], полдня одного мастера $[B3], полдня вдвоём $[B4h] или целый день вдвоём $[B4]. Собираем мебель, вешаем телевизоры, картины, зеркала и шторы, всё расставляем и выносим упаковку.",
            "do": ["Собираем мебель и крепим её к стене", "Вешаем телевизоры, картины, зеркала, полки, карнизы и жалюзи", "Расставляем всё так, как вам нужно", "Защищаем пол и стены, пока работаем", "Выносим упаковку туда, где в вашем здании мусор или переработка, и пылесосим перед уходом", "В тот же день присылаем фото готовых комнат"],
            "dont": ["Электрика, сантехника, кондиционеры и проводка в стене", "Кронштейны, особый крепёж и другие товары: ваши", "Перевозка мебели между адресами"],
            "faq": [("Всё успеете за один день?", "Пришлите фото комнат и коробок и список. До бронирования скажем, что помещается в день. Если нужно больше времени, вы узнаете об этом и о цене заранее, а не на месте."), ("А если список короткий?", "Тогда Setup Day вам не нужен. Посчитаем по ценам за каждую работу, от $[MIN], или как два часа либо полдня одного мастера: что для вас дешевле."), ("Нужно ли быть дома?", "Кто-то должен открыть дверь, показать, что куда, и принять работу. Стоять рядом не нужно.")],
        },
    },
    {
        "slug": "closets",
        "icon": "closet",
        "price_from": P["W9"],
        "unit": "photo",
        "en": {
            "name": "Closets and wardrobes, installed",
            "short": "elfa, BOAXEL, ClosetMaid or PAX: you buy the system, two of us install it level and anchored.",
            "answer": "You buy the closet system, we install it. A wall-hung system such as elfa, IKEA BOAXEL or ClosetMaid starts at $[W9], priced from your plan and photos. IKEA PAX and similar large wardrobes start at $[A4] per section. You get one total before we come.",
            "do": ["Your store plan compared with the photos and sizes of the room before we name the price", "Parts counted against the order list before we drill", "Top track set level and fixed into studs, or into concrete with the right anchors", "Standards, shelves, rods, drawers and baskets hung to your plan", "PAX frames joined, fixed to the wall and doors aligned, all in the section price", "Shelves and rods load-tested by hand before we leave"],
            "dont": ["Custom carpentry and built-ins made to order", "Wired lighting: that is an electrician's job", "Taking walls down, or any work that needs a permit"],
            "faq": [("Do you sell the closet system?", "No. You buy it in your own name, so the store's warranty and returns stay with you. We install what you bought."), ("What if a part is missing?", "We count the parts against the order list first. If something is missing, you know it before the first hole, and you can ask the store for it."), ("Can you hang a closet on a concrete wall?", "Yes. Concrete, block, wood studs and metal studs each take different anchors. Send a photo of the empty wall and tell us what you know about it."), ("Can you take down the old shelves?", "Yes. Taking down old shelving and patching the holes goes into the same total. Send a photo of what is there now.")],
        },
        "ru": {
            "name": "Гардеробные и шкафы: установка",
            "short": "elfa, BOAXEL, ClosetMaid или PAX: систему покупаете вы, мы вдвоём ставим её ровно и надёжно крепим.",
            "answer": "Систему покупаете вы, мы её устанавливаем. Навесная система вроде elfa, IKEA BOAXEL или ClosetMaid стоит от $[W9], считаем по вашему плану и фото. IKEA PAX и похожие большие шкафы: от $[A4] за секцию. Общую сумму вы знаете до нашего приезда.",
            "do": ["До цены сверяем план из магазина с фото и размерами комнаты", "До сверления пересчитываем детали по списку заказа", "Верхнюю рейку ставим по уровню и крепим в стойки, а в бетон на подходящие анкеры", "Вешаем стойки, полки, штанги, ящики и корзины по вашему плану", "Секции PAX соединяем, крепим к стене, двери выравниваем: всё входит в цену секции", "Перед уходом проверяем полки и штанги нагрузкой руками"],
            "dont": ["Столярка и встроенная мебель на заказ", "Проводная подсветка: это работа электрика", "Снос стен и всё, что требует разрешения"],
            "faq": [("Вы продаёте гардеробные системы?", "Нет. Вы покупаете на своё имя, поэтому гарантия и возврат в магазине остаются за вами. Мы ставим то, что вы купили."), ("А если не хватает детали?", "Сначала пересчитываем детали по списку заказа. Если чего-то нет, вы узнаете об этом до первого отверстия и сможете запросить деталь в магазине."), ("Можно повесить гардеробную на бетонную стену?", "Да. Для бетона, блока, деревянных и металлических стоек нужен разный крепёж. Пришлите фото пустой стены и напишите, что о ней знаете."), ("Снимете старые полки?", "Да. Демонтаж старых полок и заделка отверстий войдут в ту же сумму. Пришлите фото того, что висит сейчас.")],
        },
    },
]

T = {
    "en": {
        "ask_h": "What needs fixing?",
        "ask_p": "A two-person crew for oceanfront condos from Bal Harbour to Hallandale. English, Russian and Ukrainian. Tap a job or type your own, we usually text back a price within the hour.",
        "ask_ph": "e.g. assemble a crib and mount a 65\" TV",
        "ask_btn": "Text it to us",
        "ask_chips": ["Mount a TV", "Assemble furniture", "Hang art or mirrors", "Open my unit for the season", "Storm prep", "Small repair", "Heavy lifting"],
        "plates": ["Two pros.", "One call."],
        "from_line": f"Flat price before we start · visit minimum ${VM} · photo report after every job",
        "slogan": ["Assembled.", "Mounted.", "Carried.", "Fixed."],
        "condo_h": "Made for oceanfront condo owners",
        "condo_p": "Our home turf is the towers from Bal Harbour and Sunny Isles to Aventura and Hallandale. Many owners here live abroad or up north part of the year, so we work the way you and your building need.",
        "condo": [("Building rules first", "Service elevator, loading hours and quiet hours: we check them with your building and follow them."), ("Floors and halls protected", "Covers down before tools out. Packaging leaves with us."), ("Snowbird open and close", "We get the unit ready before you fly in and check it when you leave, with photos."), ("Not in Florida yet?", "Leave our name at the front desk. You get a photo of every step.")],
        "lang": "en", "home": "/", "other": "/ru/", "other_label": "Русский",
        "title": f"Condo handyman in Sunny Isles, Aventura, Bal Harbour & Hallandale | {SITE['name']}",
        "desc": f"Two-person handyman crew for condo owners in Sunny Isles, Aventura, Bal Harbour and Hallandale Beach. TV mounting, assembly, snowbird open and close, storm prep. Upfront prices, photo reports, English, Russian and Ukrainian. {SITE['phone_display']}.",
        "tagline": "Two pros. One call. Every small job done right.",
        "hero_h": f"Handyman crew in {SITE['base_city']} that shows up and finishes",
        "hero_p": f"Furniture assembly, TV mounting, heavy lifting and small repairs across Southeast Florida: Miami-Dade, Broward and Palm Beach. Flat prices per task. Text us a photo, get a price.",
        "text_btn": "Text us a photo", "call_btn": "Call", "quote_btn": "Get a price",
        "from": "from", "per_hour": "/hour", "per_job": "per TV", "per_package": "for 1.5 hours", "per_visit": "per visit", "per_block": "up to 2 hours",
        "min": f"{MH}-hour minimum",
        "services_h": "What we do", "more": "Details",
        "how_h": "How it works",
        "how": [("Text a photo", "Send a photo of the job and your city. Write in any language."), ("Get a price", "We reply with a flat price and a time slot, usually within an hour."), ("Done and cleaned up", "We finish, clean up, take an after photo, and you pay when you're happy.")],
        "areas_h": "Where we work",
        "areas_p": f"All of Southeast Florida: Miami-Dade, Broward and Palm Beach counties. We are based in {SITE['base_city']}.",
        "promise_h": "How we work in your home",
        "guarantee_h": "Our come-back promise",
        "guarantee_p": "12 months on what we mount on the wall, 90 days on assembly and repairs. If our work fails in that time, we come back and fix it at no charge. No arguing, no extra trip fee.",
        "promise": ["Price agreed in writing before we start", "We text when we are on the way, and we are on time", "Shoe covers on, floors and elevator protected", "The same two people every visit, so you know who is in your home", "Packaging taken away, everything wiped down", "Before and after photos sent to you or your manager", "Pay by card, Zelle or cash after the job"],
        "insured": "Insured. Certificate of insurance (COI) for your building on request.",
        "reviews_h": "Reviews",
        "rv_read": "Client reviews", "rv_leave": "Leave a review", "rv_more": "All reviews",
        "reviews_p": "Real reviews from real clients, word for word from Thumbtack. More on our profiles:",
        "dont_h": "What we don't do",
        "dont": ["Electrical or plumbing work", "Jobs of $2,500 or more, structural work or anything that needs a permit", "We are a handyman service, not a contractor"],
        "faq_h": "Questions",
        "faq": [
            ("How much does a handyman cost in Hallandale Beach?", f"Each task has a flat price and the visit minimum is ${VM}. TV mounting is $[W1] for a TV up to 55 inches and $[W1L] for 56-65 inches, a bed frame up to queen starts at $[A1], the first small fix is $[R1]. Three or more different tasks in one visit get 10% off, up to $[CAP]."),
            ("Do you speak Russian or Ukrainian?", "Yes. English, Russian and Ukrainian."),
            ("How fast can you come?", "Often the same or next day. Text us and we'll give you the nearest slot."),
            ("Which areas do you cover?", "Bal Harbour, Sunny Isles Beach, Golden Beach, Aventura, Hallandale Beach, Hollywood and the rest of Southeast Florida: all of Miami-Dade, Broward and Palm Beach counties."),
            ("How do I pay?", "Card, Zelle or cash, after the job is done."),
        ],
        "form_h": "Get a price",
        "form_p": "Fill this in and your phone opens a ready text to us. Attach a photo there.",
        "f_service": "Service", "f_city": "City", "f_when": "When", "f_details": "What needs doing", "f_name": "Your name",
        "f_when_opts": ["As soon as possible", "This week", "Next week", "Just pricing"],
        "f_other": "Something else", "f_pick": "Choose…", "f_send": "Open text message",
        "f_hint": f"On a computer? We'll open an email instead, or text {SITE['phone_display']} directly.",
        "msg_hi": "Hi Double Duty Crew!",
        "footer_area": f"Based in {SITE['base_city']}, FL. Serving Miami-Dade, Broward and Palm Beach.",
        "back": "All services", "includes": "What's included", "excludes": "Not included",
        "review_h": "Thank you for choosing us",
        "review_p": "A short review helps a small crew more than any ad. It takes a minute.",
        "review_google": "Review us on Google", "review_tt": "Review us on Thumbtack",
        "review_fb": "Recommend us on Facebook", "review_nd": "Recommend us on Nextdoor",
        "review_pick": "Pick the one you already use. More than one helps even more.",
        "review_none": "Our review links are being set up. Text us and we'll send the direct link.",
    },
    "ru": {
        "ask_h": "Что нужно сделать?",
        "ask_p": "Бригада из двух мастеров для кондо у океана от Bal Harbour до Hallandale. Говорим по-русски. Нажмите на задачу или напишите свою, обычно ответим ценой в течение часа.",
        "ask_ph": "например, повесить ТВ 65\"",
        "ask_btn": "Отправить нам",
        "ask_chips": ["Повесить ТВ", "Собрать мебель", "Картины и зеркала", "Подготовить квартиру к приезду", "Подготовка к шторму", "Мелкий ремонт", "Тяжёлое"],
        "plates": ["Двое мастеров.", "Один звонок."],
        "from_line": f"Фиксированная цена до начала работ · минимальный выезд ${VM} · фотоотчёт после каждой работы",
        "slogan": ["Собрали.", "Повесили.", "Занесли.", "Починили."],
        "condo_h": "Для владельцев кондо у океана",
        "condo_p": "Наш район: башни от Bal Harbour и Sunny Isles до Aventura и Hallandale. Многие владельцы здесь часть года живут в другой стране, поэтому работаем так, как удобно вам и вашему зданию.",
        "condo": [("Сначала правила здания", "Грузовой лифт, часы для работ и тишины: уточняем у здания и соблюдаем."), ("Пол и коридоры под защитой", "Сначала укрытие, потом инструмент. Упаковку забираем."), ("К приезду и на время отъезда", "Подготовим квартиру к вашему прилёту и проверим при отъезде, с фото."), ("Вы ещё не во Флориде?", "Оставьте наше имя на ресепшене. Пришлём фото каждого шага.")],
        "lang": "ru", "home": "/ru/", "other": "/", "other_label": "English",
        "title": f"Мастер для кондо в Sunny Isles, Aventura, Bal Harbour и Hallandale | {SITE['name']}",
        "desc": f"Бригада из двух мастеров для владельцев кондо в Sunny Isles, Aventura, Bal Harbour и Hallandale Beach. Монтаж ТВ, сборка мебели, подготовка квартиры к приезду и отъезду, подготовка к шторму. Цена заранее, фотоотчёт, говорим по-русски. {SITE['phone_display']}.",
        "tagline": "Двое мастеров. Один звонок. Любая мелочь по дому.",
        "hero_h": "Мастер на час в Hallandale и Aventura, который приезжает и доделывает",
        "hero_p": f"Сборка мебели, монтаж ТВ, тяжёлое и мелкий ремонт по всей юго-восточной Флориде: Miami-Dade, Broward и Palm Beach. Понятные цены. Пришлите фото — назовём цену. Говорим по-русски.",
        "text_btn": "Прислать фото", "call_btn": "Позвонить", "quote_btn": "Узнать цену",
        "from": "от", "per_hour": "/час", "per_job": "за ТВ", "per_package": "за 1,5 часа", "per_visit": "за выезд", "per_block": "до 2 часов",
        "min": f"минимум {MH} часа",
        "services_h": "Что делаем", "more": "Подробнее",
        "how_h": "Как это работает",
        "how": [("Фото задачи", "Пришлите фото и город. Пишите на любом языке."), ("Цена и время", "Ответим фиксированной ценой и окном, обычно в течение часа."), ("Сделано и убрано", "Делаем, убираем, фото результата. Оплата, когда всё нравится.")],
        "areas_h": "Где работаем",
        "areas_p": f"Вся юго-восточная Флорида: округа Miami-Dade, Broward и Palm Beach. Наша база в {SITE['base_city']}.",
        "promise_h": "Как мы работаем у вас дома",
        "guarantee_h": "Обещание вернуться",
        "guarantee_p": "12 месяцев на то, что повесили на стену, 90 дней на сборку и ремонт. Если за это время наша работа подведёт, вернёмся и исправим бесплатно. Без споров и без платы за выезд.",
        "promise": ["Цена письменно до начала работ", "Пишем, когда выезжаем, и приезжаем вовремя", "Бахилы, защита пола и лифта", "Каждый раз одни и те же двое, вы знаете, кто у вас дома", "Упаковку забираем, всё протираем", "Фото до и после вам или вашему управляющему", "Оплата картой, Zelle или наличными после работы"],
        "insured": "Застрахованы. Сертификат страховки (COI) для вашего здания по запросу.",
        "reviews_h": "Отзывы",
        "rv_read": "Отзывы клиентов", "rv_leave": "Оставить отзыв", "rv_more": "Все отзывы",
        "reviews_p": "Настоящие отзывы реальных клиентов, дословно с Thumbtack. Остальные в профилях:",
        "dont_h": "Чего не делаем",
        "dont": ["Электрика и сантехника", "Работы от $2,500, несущие конструкции и всё, что требует разрешения", "Мы сервис мастеров на час, а не подрядчик"],
        "faq_h": "Вопросы",
        "faq": [
            ("Сколько стоит мастер на час в Hallandale Beach?", f"У каждой работы фиксированная цена, минимальный выезд ${VM}. Монтаж ТВ до 55 дюймов $[W1], 56–65 дюймов $[W1L], сборка каркаса кровати до queen от $[A1], первая мелкая починка $[R1]. Три и больше разных работ за один приезд: скидка 10%, до $[CAP]."),
            ("Говорите по-русски?", "Да, по-русски, по-украински и по-английски."),
            ("Как быстро приедете?", "Часто в тот же или на следующий день. Напишите — назовём ближайшее окно."),
            ("Какие районы?", "Bal Harbour, Sunny Isles Beach, Golden Beach, Aventura, Hallandale Beach, Hollywood и вся остальная юго-восточная Флорида: округа Miami-Dade, Broward и Palm Beach."),
            ("Как оплатить?", "Картой, Zelle или наличными после работы."),
        ],
        "form_h": "Узнать цену",
        "form_p": "Заполните — телефон откроет готовое сообщение нам. Фото прикрепите там же.",
        "f_service": "Услуга", "f_city": "Город", "f_when": "Когда", "f_details": "Что сделать", "f_name": "Имя",
        "f_when_opts": ["Как можно скорее", "На этой неделе", "На следующей неделе", "Пока только цена"],
        "f_other": "Другое", "f_pick": "Выберите…", "f_send": "Открыть сообщение",
        "f_hint": f"С компьютера откроется письмо, или напишите на {SITE['phone_display']}.",
        "msg_hi": "Здравствуйте, Double Duty Crew!",
        "footer_area": f"База в {SITE['base_city']}, FL. Работаем в Miami-Dade, Broward и Palm Beach.",
        "back": "Все услуги", "includes": "Что входит", "excludes": "Что не входит",
        "review_h": "Спасибо, что выбрали нас",
        "review_p": "Короткий отзыв помогает маленькой бригаде больше любой рекламы. Это минута.",
        "review_google": "Отзыв в Google", "review_tt": "Отзыв в Thumbtack",
        "review_fb": "Рекомендация в Facebook", "review_nd": "Рекомендация в Nextdoor",
        "review_pick": "Выберите площадку, которой уже пользуетесь. Если их несколько, это помогает ещё больше.",
        "review_none": "Ссылки на отзывы настраиваются. Напишите нам — пришлём прямую ссылку.",
    },
}

LANGS = ("en", "ru", "uk", "es")
PREFIX = {"en": "", "ru": "/ru", "uk": "/uk", "es": "/es"}
LANG_LABEL = {"en": "EN", "ru": "RU", "uk": "UA", "es": "ES"}


def _fmt(x):
    if isinstance(x, str):
        return x.replace("{R1}", str(R1)).replace("{R2}", str(R2)).replace("{MH}", str(MH)).replace("{PHONE}", SITE["phone_display"]).replace("{CITY}", SITE["base_city"])
    if isinstance(x, list):
        return [tuple(_fmt(i)) if isinstance(i, list) else _fmt(i) for i in x]
    if isinstance(x, dict):
        return {k: _fmt(v) for k, v in x.items()}
    return x


for _code in ("uk", "es"):  # translations kept as JSON next to this file
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"{_code}.json"), encoding="utf-8") as _f:
        _TR = _fmt(json.load(_f))
    T[_code] = _TR["T"]
    for _s in SERVICES:
        _s[_code] = _TR["S"][_s["slug"]]


# Strings added by the QA pass. Kept apart so every language sits side by side.
X = {
    "en": {
        "work_h": 'Recent work', "work_p": "A vacation rental home in Delray Beach, set up in one day in December 2026. Photos shared with the owner's permission.",
        "work": ['Glass end tables assembled, TV mounted on the wall', 'Canvas art hung in line with the window shade', 'Brass rod and floor-length curtains in the bedroom', 'Curtain rod and panels over the French doors'],
        "optin": "I agree to receive texts and calls (including from an AI assistant) from Double Duty Crew about my request. Msg frequency varies, msg & data rates may apply. Reply STOP to opt out, HELP for help.",
        "optin_msg": "I agree to receive texts and calls from Double Duty Crew about this request.",
        "pp": "Privacy Policy",
        "terms": "SMS Terms",
        "skip": "Skip to content", "miles": "3 counties", "privacy": "Privacy",
        "fine": f"{SITE['name']} is a handyman service. We do not perform electrical, plumbing or permitted work and we only take jobs under $2,500, materials included.",
        "pm_h": "For property managers, realtors and designers",
        "pm_p": "Send the punch list for a unit and we handle it in one visit. You and the owner both get the price in writing before we start and a photo report when we finish.",
        "pm": [("One contact", "The same two people on every job, reachable by text, call or email."), ("Clear paperwork", "Written price up front, itemized receipt after the job."), ("Owner away", "We arrange access with the front desk or with you and send photos of every step.")],
        "pm_btn": "Email the list", "pm_subject": "Punch list for a unit",
        "faq_extra": [("Can you work while I'm away?", "Yes, if your building lets us in. Leave our names at the front desk or with your manager. You get photos before, during and after."), ("Is the estimate free?", "Yes. Send photos and we reply with a price in writing. You pay only for the job.")],
        "f_building": "Building or condo name (optional)",
        "f_phone": "Mobile number", "f_min": "Flat price agreed before we start. Visit minimum $[VM].", "f_photo": "Have a photo? Send this first, then text the photo to [PH].", "api_p": "Tell us what needs doing. We text back a flat price within the hour, 8 am to 8 pm.", "api_send": "Send request", "api_hint": "No spam. We use your number only for this request.", "sending": "Sending…", "phone_err": "Please enter a 10-digit US mobile number.", "ok_h": "Got it. Your request is in.", "ok_p": "We text you a flat price within the hour between 8 am and 8 pm, and first thing in the morning after that. A photo helps: text it to ",
        "sent_h": "Your message is ready", "sent_p": "Send it the way that suits you. We reply within the hour between 8 am and 8 pm, and first thing in the morning after that.",
        "sent_email": "Open email", "sent_copy": "Copy text", "sent_copied": "Copied", "sent_or": "Or text it to",
        "alt_line": "Prefer a messenger?",
        "nf_h": "This page does not exist", "nf_p": "The address may have changed. Start from the home page:",
    },
    "ru": {
        "work_h": 'Недавняя работа', "work_p": 'Дом под краткосрочную аренду в Delray Beach, подготовили за один день в декабре 2026. Фото публикуем с разрешения владелицы.',
        "work": ['Собрали стеклянные столики, повесили телевизор на стену', 'Повесили картину на одной линии с жалюзи', 'Латунный карниз и шторы в пол в спальне', 'Карниз и шторы над французской дверью'],
        "optin": "Я согласен(на) получать SMS и звонки (в том числе от ИИ-ассистента) от Double Duty Crew по моей заявке. Частота сообщений бывает разной, может взиматься плата за сообщения и передачу данных. Ответьте STOP, чтобы отказаться, HELP, чтобы получить помощь.",
        "optin_msg": "Я согласен(на) получать SMS и звонки от Double Duty Crew по этой заявке.",
        "pp": "Политика конфиденциальности",
        "terms": "Условия SMS",
        "skip": "К содержимому", "miles": "3 округа", "privacy": "Конфиденциальность",
        "fine": f"{SITE['name']} — сервис мастеров на час. Мы не делаем электрику, сантехнику и работы, требующие разрешения, и берём только заказы дешевле $2,500 вместе с материалами.",
        "pm_h": "Управляющим, риелторам и дизайнерам",
        "pm_p": "Пришлите список работ по квартире, сделаем его за один приезд. Вы и владелец получаете цену письменно до начала и фотоотчёт по окончании.",
        "pm": [("Один контакт", "Каждый раз одни и те же двое, на связи по SMS, телефону и почте."), ("Понятные документы", "Цена письменно заранее, чек с расшифровкой после работы."), ("Владелец в отъезде", "Договоримся о доступе с ресепшеном или с вами и пришлём фото каждого шага.")],
        "pm_btn": "Отправить список на почту", "pm_subject": "Список работ по квартире",
        "faq_extra": [("Можно сделать работу, пока меня нет?", "Да, если здание нас пустит. Оставьте наши имена на ресепшене или у управляющего. Пришлём фото до, во время и после."), ("Оценка бесплатная?", "Да. Пришлите фото, ответим ценой письменно. Платите только за работу.")],
        "f_building": "Здание или название кондо (необязательно)",
        "f_phone": "Мобильный номер", "f_min": "Цену согласуем до начала работ. Минимальный выезд $[VM].", "f_photo": "Есть фото? Отправьте заявку, потом пришлите фото сообщением на [PH].", "api_p": "Напишите, что нужно сделать. Пришлём фиксированную цену в течение часа, с 8:00 до 20:00.", "api_send": "Отправить заявку", "api_hint": "Без спама. Номер нужен только для этой заявки.", "sending": "Отправляем…", "phone_err": "Введите мобильный номер США из 10 цифр.", "ok_h": "Заявка у нас.", "ok_p": "С 8:00 до 20:00 пришлём фиксированную цену в течение часа, позже — утром. Фото поможет: отправьте его на ",
        "sent_h": "Сообщение готово", "sent_p": "Отправьте его, как вам удобно. С 8:00 до 20:00 отвечаем в течение часа, позже — утром.",
        "sent_email": "Открыть письмо", "sent_copy": "Скопировать текст", "sent_copied": "Скопировано", "sent_or": "Или отправьте SMS на",
        "alt_line": "Удобнее в мессенджере?",
        "nf_h": "Такой страницы нет", "nf_p": "Возможно, адрес изменился. Начните с главной:",
    },
    "uk": {
        "work_h": 'Нещодавня робота', "work_p": 'Будинок під короткострокову оренду в Delray Beach, підготували за один день у грудні 2026. Фото публікуємо з дозволу власниці.',
        "work": ['Зібрали скляні столики, повісили телевізор на стіну', 'Повісили картину на одній лінії з жалюзі', 'Латунний карниз і штори до підлоги у спальні', 'Карниз і штори над французькими дверима'],
        "optin": "Я погоджуюся отримувати SMS і дзвінки (зокрема від ШІ-асистента) від Double Duty Crew щодо моєї заявки. Частота повідомлень буває різною, може стягуватися плата за повідомлення та передачу даних. Надішліть STOP, щоб відмовитися, HELP, щоб отримати допомогу.",
        "optin_msg": "Я погоджуюся отримувати SMS і дзвінки від Double Duty Crew щодо цієї заявки.",
        "pp": "Політика конфіденційності",
        "terms": "Умови SMS",
        "skip": "До вмісту", "miles": "3 округи", "privacy": "Конфіденційність",
        "fine": f"{SITE['name']} — сервіс майстрів на годину. Ми не робимо електрику, сантехніку та роботи, що потребують дозволу, і беремо лише замовлення, дешевші за $2,500 разом із матеріалами.",
        "pm_h": "Керуючим, рієлторам і дизайнерам",
        "pm_p": "Надішліть список робіт по квартирі, зробимо його за один приїзд. Ви і власник отримуєте ціну письмово до початку і фотозвіт після завершення.",
        "pm": [("Один контакт", "Щоразу ті самі двоє, на зв'язку через SMS, телефон і пошту."), ("Зрозумілі документи", "Ціна письмово наперед, чек із розшифровкою після роботи."), ("Власник у від'їзді", "Домовимося про доступ із ресепшеном або з вами і надішлемо фото кожного кроку.")],
        "pm_btn": "Надіслати список на пошту", "pm_subject": "Список робіт по квартирі",
        "faq_extra": [("Можна зробити роботу, поки мене немає?", "Так, якщо будівля нас пустить. Залиште наші імена на ресепшені або в керуючого. Надішлемо фото до, під час і після."), ("Оцінка безкоштовна?", "Так. Надішліть фото, відповімо ціною письмово. Платите лише за роботу.")],
        "f_building": "Будівля або назва кондо (необов'язково)",
        "f_phone": "Мобільний номер", "f_min": "Ціну погоджуємо до початку робіт. Мінімальний виїзд $[VM].", "f_photo": "Є фото? Надішліть заявку, потім надішліть фото повідомленням на [PH].", "api_p": "Напишіть, що треба зробити. Надішлемо фіксовану ціну протягом години, з 8:00 до 20:00.", "api_send": "Надіслати заявку", "api_hint": "Без спаму. Номер потрібен лише для цієї заявки.", "sending": "Надсилаємо…", "phone_err": "Введіть мобільний номер США з 10 цифр.", "ok_h": "Заявка у нас.", "ok_p": "З 8:00 до 20:00 надішлемо фіксовану ціну протягом години, пізніше — вранці. Фото допоможе: надішліть його на ",
        "sent_h": "Повідомлення готове", "sent_p": "Надішліть його, як вам зручно. З 8:00 до 20:00 відповідаємо протягом години, пізніше — вранці.",
        "sent_email": "Відкрити лист", "sent_copy": "Скопіювати текст", "sent_copied": "Скопійовано", "sent_or": "Або надішліть SMS на",
        "alt_line": "Зручніше в месенджері?",
        "nf_h": "Такої сторінки немає", "nf_p": "Можливо, адреса змінилася. Почніть з головної:",
    },
    "es": {
        "work_h": 'Trabajo reciente', "work_p": 'Una casa de alquiler vacacional en Delray Beach, preparada en un día en diciembre de 2026. Fotos publicadas con permiso de la propietaria.',
        "work": ['Mesas auxiliares de vidrio armadas y televisor montado en la pared', 'Cuadro colgado a la altura de la persiana', 'Barra de latón y cortinas hasta el piso en el dormitorio', 'Barra y cortinas sobre las puertas francesas'],
        "optin": "Acepto recibir mensajes de texto y llamadas (incluso de un asistente de IA) de Double Duty Crew sobre mi solicitud. La frecuencia de los mensajes varía; pueden aplicarse tarifas de mensajes y datos. Responda STOP para darse de baja, HELP para obtener ayuda.",
        "optin_msg": "Acepto recibir mensajes de texto y llamadas de Double Duty Crew sobre esta solicitud.",
        "pp": "Política de privacidad",
        "terms": "Términos de SMS",
        "skip": "Ir al contenido", "miles": "3 condados", "privacy": "Privacidad",
        "fine": f"{SITE['name']} es un servicio de handyman. No hacemos trabajos eléctricos, de plomería ni que requieran permiso, y solo aceptamos trabajos de menos de $2,500, materiales incluidos.",
        "pm_h": "Para administradores, realtors y diseñadores",
        "pm_p": "Envíe la lista de pendientes de una unidad y la resolvemos en una visita. Usted y el dueño reciben el precio por escrito antes de empezar y un reporte con fotos al terminar.",
        "pm": [("Un solo contacto", "Las mismas dos personas en cada trabajo, por mensaje, llamada o correo."), ("Papeles claros", "Precio por escrito antes, recibo detallado después del trabajo."), ("Dueño de viaje", "Coordinamos el acceso con recepción o con usted y enviamos fotos de cada paso.")],
        "pm_btn": "Enviar la lista por correo", "pm_subject": "Lista de pendientes de una unidad",
        "faq_extra": [("¿Pueden trabajar mientras no estoy?", "Sí, si su edificio nos deja entrar. Deje nuestros nombres en recepción o con su administrador. Recibe fotos antes, durante y después."), ("¿El estimado es gratis?", "Sí. Envíe fotos y le respondemos con un precio por escrito. Solo paga por el trabajo.")],
        "f_building": "Edificio o nombre del condominio (opcional)",
        "f_phone": "Número de celular", "f_min": "Precio fijo acordado antes de empezar. Visita mínima $[VM].", "f_photo": "¿Tiene una foto? Envíe la solicitud y luego mande la foto por mensaje al [PH].", "api_p": "Cuéntenos qué necesita. Le enviamos un precio fijo en menos de una hora, de 8 am a 8 pm.", "api_send": "Enviar solicitud", "api_hint": "Sin spam. Usamos su número solo para esta solicitud.", "sending": "Enviando…", "phone_err": "Ingrese un número de celular de EE. UU. de 10 dígitos.", "ok_h": "Recibido. Su solicitud ya está con nosotros.", "ok_p": "Le enviamos un precio fijo en menos de una hora entre 8 am y 8 pm, y a primera hora de la mañana fuera de ese horario. Una foto ayuda: envíela al ",
        "sent_h": "Su mensaje está listo", "sent_p": "Envíelo como prefiera. Respondemos en menos de una hora entre 8 am y 8 pm, y a primera hora de la mañana fuera de ese horario.",
        "sent_email": "Abrir correo", "sent_copy": "Copiar texto", "sent_copied": "Copiado", "sent_or": "O envíe un mensaje al",
        "alt_line": "¿Prefiere un mensajero?",
        "nf_h": "Esta página no existe", "nf_p": "La dirección puede haber cambiado. Empiece en la página principal:",
    },
}
for _l in LANGS:
    for _k, _v in X[_l].items():
        T[_l].setdefault(_k, _v)
    T[_l]["faq"] = list(T[_l]["faq"]) + X[_l]["faq_extra"]
OG_LOCALE = {"en": "en_US", "ru": "ru_RU", "uk": "uk_UA", "es": "es_US"}
# Inner pages use the same two faces the home page embeds, served from /fonts/ (no third-party request).
def font_preloads(lang):
    files = ["inter-var-latin"] + (["inter-var-cyrillic"] if lang in ("ru", "uk") else ["fraunces-500-latin"])
    return "".join(f'<link rel="preload" href="/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n' for f in files)


def messengers():
    m = []
    if SITE["whatsapp_e164"]:
        m.append(("WhatsApp", f"https://wa.me/{SITE['whatsapp_e164']}", "whatsapp"))
    if SITE["telegram_username"]:
        m.append(("Telegram", f"https://t.me/{SITE['telegram_username']}", "telegram"))
    return m


def tracking():
    out = ""
    if SITE["gsc_verification"]:
        out += f'<meta name="google-site-verification" content="{SITE["gsc_verification"]}">\n'
    if SITE["bing_verification"]:
        out += f'<meta name="msvalidate.01" content="{SITE["bing_verification"]}">\n'
    tags = [t for t in (SITE["ga4_id"], SITE["gads_id"]) if t]
    if tags:
        # A device opened once with ?ddc_me=1 is ours (?ddc_me=0 undoes it): GA4 stays off
        # there and track.js tags the Clarity visit as own. The mark leaves the address at once, so a
        # copied link cannot mark a client. Ads and Pixel are untouched: their tests run from our own browsers.
        out += ("<script>(function(){try{var u=new URL(location.href),m=u.searchParams.get('ddc_me');if(m!==null){"
                "if(m==='1')localStorage.setItem('ddc_me','1');else localStorage.removeItem('ddc_me');window.ddcMark=m;"
                "u.searchParams.delete('ddc_me');history.replaceState(history.state,'',u.pathname+u.search+u.hash)}"
                "window.ddcMe=localStorage.getItem('ddc_me')==='1'}catch(e){}})();</script>\n")
        cfg = "".join(f"gtag('config','{t}');" for t in tags)
        # Google's own opt-out: no GA4 hit at all from our devices. traffic_type was tried first, but the page_view the
        # Google tag sends by itself ignores it, so our visits would still be counted (checked live 2026-12-28).
        if SITE["ga4_id"]:
            cfg = f"if(window.ddcMe)window['ga-disable-{SITE['ga4_id']}']=true;" + cfg
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={tags[0]}"></script>\n'
                f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());{cfg}</script>\n")
    if SITE["gads_id"]:
        conv = {k: f'{SITE["gads_id"]}/{SITE[f"gads_{k}_label"]}' for k in ("lead", "call") if SITE[f"gads_{k}_label"]}
        if conv:
            out += f"<script>window.ddcAds={json.dumps(conv)};</script>\n"
    if SITE["meta_pixel_id"]:
        out += ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
                "s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                f"fbq('init','{SITE['meta_pixel_id']}');fbq('track','PageView');</script>\n")
    if SITE["clarity_id"]:
        out += ('<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};'
                't=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];'
                f'y.parentNode.insertBefore(t,y)}})(window,document,"clarity","script","{SITE["clarity_id"]}");</script>\n')
    if SITE["ga4_id"] or SITE["clarity_id"] or SITE["meta_pixel_id"]:
        out += f'<script src="/track.js?v={ASSET_V}" defer></script>\n'
    return out

# One hand for every icon: 24 px grid, 1.65 px stroke, round caps, no fills (the stroke is set in CSS).
ICONS = {
    "bulb": '<path d="M9.2 17.5h5.6M10 20.5h4M8.9 14.6a6.4 6.4 0 1 1 6.2 0c-.5.6-.7 1.3-.7 2.9H9.6c0-1.6-.2-2.3-.7-2.9Z"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="12" cy="13" r="3.4" fill="none" stroke="currentColor" stroke-width="1.8"/>',
    "box": '<rect x="4" y="4" width="16" height="13" rx="1.5"/><path d="M4 10.5h16M10.5 7.3h3M10.5 13.8h3M6.5 17v3M17.5 17v3"/>',
    "tv": '<rect x="3" y="5" width="18" height="11.5" rx="1.5"/><path d="M12 16.5V20M8 20h8"/>',
    "lift": '<rect x="5" y="10" width="14" height="10" rx="1.5"/><path d="M5 14.5h14M12 7V2.8M9.5 5.2 12 2.7l2.5 2.5"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 1-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4 2.5-2.5Z"/>',
    "closet": '<rect x="4" y="3.5" width="16" height="17" rx="1.5"/><path d="M12 3.5v17M4 8h8M6.5 11v4M9.5 11v4M12 9h8M12 14.5h8"/>',
    "home": '<path d="M3.5 11 12 4l8.5 7M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>',
    "phone": '<path d="M6 3H4a1.5 1.5 0 0 0-1.5 1.6C3 13 11 21 19.4 21.5A1.5 1.5 0 0 0 21 20v-3a1.5 1.5 0 0 0-1.1-1.5l-3.8-1a1.5 1.5 0 0 0-1.5.45L13 16.45a16.6 16.6 0 0 1-5.45-5.5L9 9.5A1.5 1.5 0 0 0 9.45 8L8.5 4A1.5 1.5 0 0 0 7 3Z"/>',
    "star": '<path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9l-5.2 2.8 1-5.9L3.5 9.7l5.9-.8Z"/>',
    "right": '<path d="M4 12h16m-6-6 6 6-6 6"/>',
    "msg": '<path d="M20 11.5a8 8 0 0 1-11.8 7L4 20l1.4-4A8 8 0 1 1 20 11.5Z"/>',
}


def icon(name, cls="ic"):
    return f'<svg class="{cls}" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def price_label(s, t):
    unit = {"hour": t["per_hour"], "job": " " + t["per_job"], "package": " " + t["per_package"],
            "visit": " " + t["per_visit"], "block": " " + t["per_block"], "photo": ""}[s["unit"]]
    return f'{t["from"]} ${s["price_from"]}{unit}'


def svc_url(lang, slug):
    return PREFIX[lang] + f"/services/{slug}/"


def profiles():
    p = [("Google", SITE["google_profile_url"]), ("Thumbtack", SITE["thumbtack_url"]), ("Yelp", SITE["yelp_url"]),
         ("Nextdoor", SITE["nextdoor_url"]), ("Facebook", SITE["facebook_url"])]
    return [(n, u) for n, u in p if u]


def socials():
    """Where we post. Kept apart from profiles(): those stand under the reviews, and nobody can leave a review here."""
    p = [("Instagram", SITE["instagram_url"]), ("YouTube", SITE["youtube_url"]), ("Threads", SITE["threads_url"]), ("Substack", SITE["substack_url"])]
    return [(n, u) for n, u in p if u]


def sms_href(body=""):
    return f"sms:{SITE['phone_e164']}" + (f"?&body={body}" if body else "")


def business_ld():
    offers = []
    for s in SERVICES:
        offers.append({
            "@type": "Offer",
            "itemOffered": {"@type": "Service", "name": s["en"]["name"], "description": s["en"]["answer"],
                            "url": SITE["domain"] + svc_url("en", s["slug"])},
            "priceSpecification": {"@type": "PriceSpecification", "price": s["price_from"], "priceCurrency": "USD",
                                   "minPrice": s["price_from"]},
        })
    return {
        "@context": "https://schema.org",
        "@type": "HomeAndConstructionBusiness",
        "@id": SITE["domain"] + "/#business",
        "name": SITE["name"],
        "slogan": T["en"]["tagline"],
        "description": T["en"]["desc"],
        "url": SITE["domain"] + "/",
        "telephone": SITE["phone_e164"],
        "email": SITE["email"],
        "priceRange": "$$",
        "knowsLanguage": ["en", "ru", "uk"],
        "address": {"@type": "PostalAddress", "addressLocality": SITE["base_city"], "addressRegion": "FL", "addressCountry": "US"},
        "additionalType": "https://en.wikipedia.org/wiki/Handyman",
        "areaServed": [{"@type": "AdministrativeArea", "name": f"{c} County, FL"} for c, _ in COUNTIES]
        + [{"@type": "City", "name": f"{c}, FL"} for c in CITIES]
        + [{"@type": "AdministrativeArea", "name": f"{county} County, FL"} for county, _ in COUNTIES],
        "knowsAbout": ["TV mounting on concrete walls", "Furniture assembly", "IKEA assembly", "Condo move-in setup",
                       "Snowbird condo opening and closing", "Hurricane preparation for condos", "Small home repairs"],
        "contactPoint": {"@type": "ContactPoint", "telephone": SITE["phone_e164"], "contactType": "customer service",
                         "availableLanguage": ["English", "Russian", "Ukrainian"], "areaServed": "US-FL"},
        "openingHours": [f"{days[0][:2]}{'-' + days[-1][:2] if len(days) > 1 else ''} {a}-{b}" for days, a, b in SITE["opening"]],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": a, "closes": b}
                                      for days, a, b in SITE["opening"]],
        "geo": {"@type": "GeoCoordinates", "latitude": SITE["geo"][0], "longitude": SITE["geo"][1]},
        "image": SITE["domain"] + "/og.png",
        "logo": SITE["domain"] + "/apple-touch-icon.png",
        "paymentAccepted": "Credit card, Zelle, Cash",
        "sameAs": [u for _, u in profiles() + socials()],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Handyman services", "itemListElement": offers},
    }


def faq_ld(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


TITLE_MAX = 60  # about what Google shows in a result; the words after it are cut off


def fit_title(title):
    """A title longer than a search result shows gives up the brand suffix first: the searched words matter more."""
    if len(title) > TITLE_MAX and " | " in title:
        title = title.rsplit(" | ", 1)[0]
    return title


# Own search titles and descriptions, by the English path of the page and by language. A page or a language
# without an entry keeps the title and the description its own code gives it.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_text.json"), encoding="utf-8") as _f:
    SEARCH_TEXT = json.load(_f)


def head(t, title, desc, path, paths, extra_ld=()):
    lang = t["lang"]
    own = SEARCH_TEXT.get(paths.get("en", path), {}).get(lang, {})
    if own.get("title"):
        title = f'{own["title"]} | {SITE["name"]}'
    desc = own.get("desc") or desc
    title = fit_title(title)
    dom = SITE["domain"]
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{dom}{paths[l]}">\n' for l in LANGS)
    switch = "".join(
        f'<a href="{paths[l]}" hreflang="{l}" class="lang' + (' on" aria-current="page"' if l == lang else '"') + f'>{LANG_LABEL[l]}</a>'
        for l in LANGS)
    lds = "".join(ld(x) for x in extra_ld)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{SITE['domain']}{path}">
{alts}<link rel="alternate" hreflang="x-default" href="{SITE['domain']}{paths['en']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE['domain']}{path}">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta property="og:image" content="{SITE['domain']}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE['domain']}/og.png">
<meta name="theme-color" content="#14201f">
{font_preloads(lang)}<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>document.documentElement.className='js'</script>
<link rel="stylesheet" href="/styles.css?v={ASSET_V}">
{tracking()}{ld(business_ld())}{lds}
</head>
<body>
<a class="skip" href="#main">{escape(t['skip'])}</a>
<div class="rvbar"><div class="wrap"><a href="{t['home']}#reviews">{icon("star", "ic star")}{escape(t['rv_read'])}</a><a class="rvbar-go" href="{PREFIX[t['lang']]}/review/">{escape(t['rv_leave'])}{icon("right")}</a></div></div>
<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{t['home']}" aria-label="Double Duty Crew">{logo()}</a>
    <nav class="top-nav" aria-label="Main">
      <span class="langs">{switch}</span>
      <a class="top-tel" href="tel:{SITE['phone_e164']}" data-ev="call" aria-label="{SITE['phone_display']}">{icon("phone")}<span>{SITE['phone_display']}</span></a>
      <a class="btn btn-sm btn-dark top-cta" href="#quote">{t['quote_btn']}{icon("right")}</a>
    </nav>
  </div>
</header>
"""


MARK = '<svg class="mark" width="40" height="36" viewBox="0 0 40 36" aria-hidden="true"><path fill="var(--coral)" d="M1 34 9 2H21L13 34Z"/><path fill="currentColor" d="M18 34 26 2H38L30 34Z"/></svg>'


def logo():
    return MARK + '<span class="word">Double Duty</span>'


HERO_ART = """<svg class="art" viewBox="0 0 520 600" role="img" aria-label="Illustration: an oceanfront condo living room with a mounted TV and a leveled shelf">
<defs><clipPath id="artclip"><rect width="520" height="600" rx="6"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe0dc"/><stop offset="1" stop-color="#eef0e8"/></linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f6f6a"/><stop offset="1" stop-color="#1d4c49"/></linearGradient></defs>
<g clip-path="url(#artclip)">
<rect width="520" height="600" fill="#ece5d9"/>
<g><rect x="40" y="56" width="300" height="330" fill="url(#sky)"/>
 <circle class="sun" cx="250" cy="236" r="30" fill="#f3d9b8"/>
 <rect x="40" y="250" width="300" height="136" fill="url(#sea)"/>
 <g class="waves" stroke="#ffffff" stroke-opacity=".35" stroke-width="2" fill="none" stroke-linecap="round">
  <path d="M60 280 q12 -5 24 0 t24 0"/><path d="M180 300 q12 -5 24 0 t24 0"/><path d="M110 330 q12 -5 24 0 t24 0"/><path d="M250 352 q12 -5 24 0 t24 0"/></g>
 <rect x="40" y="56" width="300" height="330" fill="none" stroke="#14201f" stroke-width="10"/>
 <rect x="186" y="56" width="8" height="330" fill="#14201f"/>
</g>
<rect x="0" y="420" width="520" height="180" fill="#d9cfbf"/><rect x="0" y="416" width="520" height="6" fill="#c9bda9"/>
<g><rect x="372" y="120" width="128" height="76" rx="3" fill="#14201f"/><rect x="377" y="125" width="118" height="66" fill="#26343a"/>
 <polygon class="shine" points="377,125 420,125 392,191 377,191" fill="#fff" opacity=".07"/></g>
<g><rect x="372" y="262" width="128" height="7" fill="#14201f"/>
 <rect x="410" y="252" width="44" height="10" rx="2" fill="#c8553d"/><rect x="426" y="254" width="12" height="6" rx="3" fill="#f6e7b8"/>
 <rect x="384" y="236" width="10" height="26" fill="#efe9df"/><rect x="396" y="242" width="7" height="20" fill="#14201f"/>
 <rect x="472" y="240" width="16" height="22" rx="2" fill="#efe9df"/></g>
<g><rect x="356" y="350" width="150" height="70" rx="3" fill="#14201f"/><rect x="366" y="362" width="62" height="46" fill="#1f2c2b"/><rect x="434" y="362" width="62" height="46" fill="#1f2c2b"/>
 <rect x="364" y="420" width="6" height="16" fill="#14201f"/><rect x="492" y="420" width="6" height="16" fill="#14201f"/></g>
<g class="leaf"><rect x="70" y="440" width="48" height="58" rx="4" fill="#c8553d"/>
 <path d="M94 440 C74 400 60 392 52 372 C80 384 92 404 94 440 Z" fill="#2f6f6a"/>
 <path d="M94 440 C104 396 124 384 140 370 C130 400 112 418 94 440 Z" fill="#3d8079"/>
 <path d="M94 440 C92 410 96 380 98 352 C106 384 102 414 94 440 Z" fill="#245a56"/></g>
<g transform="translate(196 520)"><polygon points="0,30 12,0 26,0 14,30" fill="#c8553d"/><polygon points="20,30 32,0 46,0 34,30" fill="#14201f"/></g>
</g>
</svg>"""


def sticky(t):
    # sticky_ask: on a page to read (a review) "Text us a photo" means nothing to the reader; the button names the price and goes to the form.
    text = (f'<a class="btn btn-accent" href="#quote">{escape(t["sticky_ask"])}</a>' if t.get("sticky_ask")
            else f'<a class="btn btn-accent" href="{sms_href()}" data-ev="sms">{t["text_btn"]}</a>')
    return f"""<div class="sticky" data-sticky>
  {text}
  <a class="btn btn-light" href="tel:{SITE['phone_e164']}" data-ev="call">{t.get('sticky_call', t['call_btn'])}</a>
</div>"""


FOOT_V = _h.sha1(open(os.path.join(_STATIC, "foot.css"), "rb").read()).hexdigest()[:8]
# The lamp in the evening room: what the page says with the light on, with the light off, and on the switch.
EVE = {
    "en": ("Everything is in place. You can turn off the light.", "Good night. We are here from 8 am.", "Light off", "Light on", "Lamp in the picture", "Back to top"),
    "ru": ("Всё на местах. Можно выключать свет.", "Спокойной ночи. Мы на связи с 8:00.", "Выключить", "Включить", "Лампа на картинке", "Наверх"),
    "uk": ("Усе на місцях. Можна вимикати світло.", "На добраніч. Ми на зв'язку з 8:00.", "Вимкнути", "Увімкнути", "Лампа на картинці", "Вгору"),
    "es": ("Todo está en su sitio. Ya puede apagar la luz.", "Buenas noches. Le atendemos desde las 8 am.", "Apagar", "Encender", "Lámpara de la imagen", "Volver arriba"),
}


EVE_REVIEWS = {"en": "Furniture reviews", "ru": "Обзоры мебели", "uk": "Огляди меблів", "es": "Reseñas de muebles"}


def evening(t):
    """The footer of the home page and of every inner page: our 3D room at night, the phone, all services."""
    lang = t["lang"]
    day, night, off, on, lamp, up = EVE[lang]
    bulb = icon("bulb")
    pic = lambda m, cls: (f'<picture><source media="(max-width:699px)" srcset="/rooms/eve/{m}-r1-s.webp"><img{cls} src="/rooms/eve/{m}-r1.webp" width="2400" height="744" alt="" loading="lazy" decoding="async"></picture>')
    two = lambda s: "".join(f"<span>{escape(x)}</span> " for x in re.split(r"(?<=\.) ", s))  # one sentence, one line
    svcs = "".join(f'<a href="{svc_url(lang, s["slug"])}" data-ev="service_page">{escape(s[lang]["name"])}</a>' for s in SERVICES)
    say = "".join(f'<a href="{u}" rel="noopener"' + (f' data-ev="{e}"' if e else "") + f">{n}</a>" for n, u, e in messengers() + [(n, u, "") for n, u in profiles() + socials()])
    return f"""<footer class="eve"><link rel="stylesheet" href="/foot.css?v={FOOT_V}">
  <div class="eve-room">{pic("on", "")}{pic("off", ' class="eve-off"')}
    <label class="eve-sw"><input type="checkbox" aria-label="{escape(lamp)}: {escape(off.lower())}" data-ev="lamp" autocomplete="off"><span class="eve-a" aria-hidden="true">{bulb}{escape(off)}</span><span class="eve-b" aria-hidden="true">{bulb}{escape(on)}</span></label></div>
  <div class="eve-in">
    <div class="eve-who"><p class="eve-h"><span class="eve-day">{two(day)}</span><span class="eve-night">{two(night)}</span></p></div>
    <div class="eve-who"><a class="eve-tel" href="tel:{SITE['phone_e164']}" data-ev="call">{SITE['phone_display']}</a><p>{escape(SITE['hours_' + lang])}</p><p>{escape(t['footer_area'])}</p>
      <div class="eve-say"><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a>{say}</div></div>
    <nav class="eve-list" aria-label="{escape(t['f_service'])}">{svcs}<a href="{answer_url(lang)}">{escape(G.ANSWER_T[lang]['hub_h'])}</a><a href="{FR.hub_url(sys.modules[__name__], lang)}">{EVE_REVIEWS[lang]}</a>{NL.foot_link(sys.modules[__name__], lang)}</nav>
    <div class="eve-end"><a class="eve-logo" href="{t['home']}" aria-label="Double Duty Crew">{logo()}</a><a href="/privacy/" data-ev="privacy">{escape(t['pp'])}</a><a href="/terms/" data-ev="terms">{escape(t['terms'])}</a><a class="eve-up" href="#top" data-ev="up">{escape(up)} ↑</a>
      <p class="eve-fine">{escape(t['fine'])}</p></div>
  </div>
</footer>"""


def footer(t, bar=True):
    return f"""{evening(t)}
{sticky(t) if bar else ""}
<script src="/app.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def form_data(t):
    wa = SITE["whatsapp_e164"]
    return (f'data-phone="{SITE["phone_e164"]}" data-phone-display="{SITE["phone_display"]}" data-email="{SITE["email"]}" data-wa="{wa}" '
            f'data-hi="{escape(t["msg_hi"])}" data-sent-h="{escape(t["sent_h"])}" data-sent-p="{escape(t["sent_p"])}" '
            f'data-sent-email="{escape(t["sent_email"])}" data-sent-copy="{escape(t["sent_copy"])}" '
            f'data-sent-copied="{escape(t["sent_copied"])}" data-sent-or="{escape(t["sent_or"])}" data-optin="{escape(t["optin_msg"])}" '
            f'data-api="{SITE["lead_api"] if SITE["turnstile_sitekey"] else ""}" data-sitekey="{SITE["turnstile_sitekey"]}" data-lang="{t["lang"]}" '
            f'data-sending="{escape(t["sending"])}" data-phone-err="{escape(t["phone_err"])}" data-ok-h="{escape(t["ok_h"])}" data-ok-p="{escape(t["ok_p"])}"')


def sec(title, body, sub="", cls="", sid=""):
    """A page section: title on the left edge, content in the shared second column."""
    sub = f'<p class="sub">{sub}</p>' if sub else ""
    return (f'<section class="sec{" " + cls if cls else ""}"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><div class="wrap split">'
            f'<header><h2>{title}</h2>{sub}</header><div>{body}</div></div></section>')


# The words of the request form; the form itself is in ask_form.py (principles/PRODUCT.md, 4).
ASK = {
    "en": {"min_f": "Flat price agreed before we start. Visit minimum with furniture $[FVM].",
           "min_2": "Flat price agreed before we start. Visit minimum $[VM], with furniture $[FVM].",
           "pick": "What do you need?",
           "p": "Tap a picture and leave your number. We reply within the hour, 8 am to 8 pm, and ask the rest then.",
           "p1": "Leave your number. We reply within the hour, 8 am to 8 pm, and ask the rest then.",
           "or": "Or reach us right now", "name": "Your name",
           "photo": ("Show us the job, and we name the exact price", "Snap the box label: the model gives you the exact price", "Snap the box label: we check it is the same model"), "call": "Ask your question and pick a day",
           "ok": "We reply within the hour between 8 am and 8 pm, and first thing in the morning after that.",
           "ok_photo": "A photo gets you a price faster: text it to"},
    "ru": {"min_f": "Цену согласуем до начала работ. Минимальный выезд с мебелью $[FVM].",
           "min_2": "Цену согласуем до начала работ. Минимальный выезд $[VM], с мебелью $[FVM].",
           "pick": "Что сделать?",
           "p": "Нажмите на картинку и оставьте номер. Ответим в течение часа, с 8:00 до 20:00, остальное спросим сами.",
           "p1": "Оставьте номер. Ответим в течение часа, с 8:00 до 20:00, остальное спросим сами.",
           "or": "Или прямо сейчас", "name": "Имя",
           "photo": ("Покажите задачу, и мы назовём точную цену", "Снимите этикетку на коробке: по модели назовём точную цену", "Снимите этикетку на коробке: проверим, та ли это модель"), "call": "Спросите голосом и сразу выберите день",
           "ok": "С 8:00 до 20:00 ответим в течение часа, позже — утром.",
           "ok_photo": "С фото назовём цену быстрее: отправьте его на"},
    "uk": {"min_f": "Ціну погоджуємо до початку робіт. Мінімальний виїзд із меблями $[FVM].",
           "min_2": "Ціну погоджуємо до початку робіт. Мінімальний виїзд $[VM], із меблями $[FVM].",
           "pick": "Що зробити?",
           "p": "Натисніть на картинку і залиште номер. Відповімо протягом години, з 8:00 до 20:00, решту запитаємо самі.",
           "p1": "Залиште номер. Відповімо протягом години, з 8:00 до 20:00, решту запитаємо самі.",
           "or": "Або просто зараз", "name": "Ім'я",
           "photo": ("Покажіть завдання, і ми назвемо точну ціну", "Зніміть етикетку на коробці: за моделлю назвемо точну ціну", "Зніміть етикетку на коробці: перевіримо, чи це та модель"), "call": "Запитайте голосом і одразу оберіть день",
           "ok": "З 8:00 до 20:00 відповімо протягом години, пізніше — вранці.",
           "ok_photo": "З фото назвемо ціну швидше: надішліть його на"},
    "es": {"min_f": "Precio fijo acordado antes de empezar. Visita mínima con muebles $[FVM].",
           "min_2": "Precio fijo acordado antes de empezar. Visita mínima $[VM], con muebles $[FVM].",
           "pick": "¿Qué necesita?",
           "p": "Toque una imagen y deje su número. Respondemos en menos de una hora, de 8 am a 8 pm, y lo demás lo preguntamos nosotros.",
           "p1": "Deje su número. Respondemos en menos de una hora, de 8 am a 8 pm, y lo demás lo preguntamos nosotros.",
           "or": "O contáctenos ahora mismo", "name": "Su nombre",
           "photo": ("Muéstrenos el trabajo y le decimos el precio exacto", "Fotografíe la etiqueta de la caja: con el modelo le damos el precio exacto", "Fotografíe la etiqueta de la caja: confirmamos que es el mismo modelo"), "call": "Pregunte lo que quiera y elija el día",
           "ok": "Respondemos en menos de una hora entre 8 am y 8 pm, y a primera hora de la mañana fuera de ese horario.",
           "ok_photo": "Con una foto le damos el precio más rápido: envíela al"},
}


SERVICES_BY = {s["slug"]: s for s in SERVICES}


def visit_min(t, service):
    """The visit minimum of the page's own service. Where the visit may or may not include furniture, both are named."""
    name = {k: SVC_BY_SLUG[k][t["lang"]]["name"] for k in ("furniture-assembly", "home-setup", "setup-day")}
    key = {name["furniture-assembly"]: "min_f", None: "min_2", name["home-setup"]: "min_2", name["setup-day"]: "min_2"}.get(service, "f_min")
    return {"f_min": t["f_min"], **ASK[t["lang"]]}[key].replace("[VM]", str(VM)).replace("[FVM]", str(FVM)).replace(" $", "\u00a0$")


def form(t, city=None, service=None, sub=None, about=None, topic=None):
    return ask_form.form(sys.modules[__name__], t, city, service, sub, about, topic)


def faq_html(t, pairs, after=""):
    items = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in pairs)
    return sec(t["faq_h"], f'<div class="faq">{items}</div>{after}')


WORK = ("end-tables", "art", "bedroom-curtains", "french-door-curtains")


def work(t):
    figs = "".join(
        f'<figure><img src="/work/{n}-640.jpg" srcset="/work/{n}-640.jpg 640w, /work/{n}-1200.jpg 1200w" '
        f'sizes="(min-width:700px) 540px, 92vw" width="1200" height="900" loading="lazy" decoding="async" alt="{escape(c)}">'
        f'<figcaption>{escape(c)}</figcaption></figure>' for n, c in zip(WORK, t["work"]))
    return (f'<section class="sec work" id="work" data-reveal><div class="wrap"><h2>{escape(t["work_h"])}</h2>'
            f'<p class="lead">{escape(t["work_p"])}</p><div class="work-grid">{figs}</div></div></section>')


def home(lang):
    t = T[lang]
    path, alt = t["home"], {l: T[l]["home"] for l in LANGS}
    cards = ""
    for s in SERVICES:
        c = s[lang]
        cards += f"""<a class="card" href="{svc_url(lang, s['slug'])}">
  {icon(s['icon'])}
  <h3>{escape(c['name'])}</h3>
  <p>{escape(c['short'])}</p>
  <p class="price">{price_label(s, t)}</p>
</a>"""
    how = "".join(f'<li><b>{escape(a)}</b><span>{escape(b)}</span></li>' for a, b in t["how"])
    promise = "".join(f"<li>{escape(p)}</li>" for p in t["promise"])
    if SITE["insured"]:
        promise += f"<li>{escape(t['insured'])}</li>"
    dont = "".join(f"<li>{escape(p)}</li>" for p in t["dont"])
    cities = "".join((f'<li><a href="{area_url(lang, AREA_SLUG[c])}">{escape(c)}</a></li>' if c in AREA_SLUG else f"<li>{escape(c)}</li>") for c in CITIES)
    prof = "".join(f'<a class="chip" href="{u}" rel="noopener">{n}</a>' for n, u in profiles())
    rv = "".join(f'<figure class="rv"><blockquote lang="en">“{escape(q)}”</blockquote><figcaption><b>{escape(n)}</b> · {escape(src)}</figcaption></figure>' for q, n, src in REVIEWS)
    chips = "".join(f'<button type="button" class="tchip" aria-pressed="false">{escape(c)}</button>' for c in t["ask_chips"])
    slogan = "".join(f'<span class="sw">{escape(w)}</span>' for w in t["slogan"])
    condo = "".join(f'<div class="cbox"><b>{escape(a)}</b><span>{escape(b)}</span></div>' for a, b in t["condo"])
    pm = "".join(f'<div class="cbox"><b>{escape(a)}</b><span>{escape(b)}</span></div>' for a, b in t["pm"])
    ms = messengers()
    alt_html = ('<p class="alt-line">' + escape(t["alt_line"]) + " " + " · ".join(f'<a href="{u}" rel="noopener" data-ev="{e}">{n}</a>' for n, u, e in ms) + "</p>") if ms else ""
    html = head(t, t["title"], t["desc"], path, alt, [faq_ld(t["faq"])])
    html += f"""<main id="main">
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="kicker">{MARK}<span>{escape(t['plates'][0])} {escape(t['plates'][1])}</span></p>
      <h1>{escape(t['ask_h'])}</h1>
      <p class="lead">{escape(t['ask_p'])}</p>
      <form id="ask" class="ask" {form_data(t)}>
        <div class="ask-row"><input name="job" maxlength="300" placeholder="{escape(t['ask_ph'])}" aria-label="{escape(t['ask_h'])}"><button class="btn btn-accent" type="submit">{escape(t['ask_btn'])}</button></div>
        <div class="ask-chips">{chips}</div>
      </form>
      <p class="from">{escape(t['from_line'])}</p>{alt_html}
    </div>
    <div class="hero-art">{HERO_ART}</div>
  </div>
</section>
<section class="rvstrip"><div class="wrap rvstrip-in">
  <blockquote>“{escape(REVIEWS[1][0])}” <cite>{escape(REVIEWS[1][1])} · {escape(REVIEWS[1][2])}</cite></blockquote>
  <div class="rvstrip-btns"><a class="btn btn-sm btn-line" href="#reviews">{escape(t['rv_more'])}</a><a class="btn btn-sm btn-accent" href="{PREFIX[lang]}/review/">{escape(t['rv_leave'])}</a></div>
</div></section>
<section class="band">
  <div class="wrap band-in">
    <div><b data-count="{VM}" data-pre="$">${VM}</b><span>{ {'en': 'visit minimum', 'ru': 'минимальный выезд', 'uk': 'мінімальний виїзд', 'es': 'visita mínima'}[lang] }</span></div>
    <div><b data-count="[[W1]]" data-pre="$">$[W1]</b><span>{ {'en': 'TV on the wall, up to 55 in', 'ru': 'ТВ на стену, до 55 дюймов', 'uk': 'ТВ на стіну, до 55 дюймів', 'es': 'TV en la pared, hasta 55 pulgadas'}[lang] }</span></div>
    <div><b>EN · RU · UA</b><span>{ {'en': 'we speak all three', 'ru': 'говорим на трёх языках', 'uk': 'говоримо трьома мовами', 'es': 'hablamos inglés, ruso y ucraniano'}[lang] }</span></div>
    <div><b data-count="3" data-suf="{t['miles'][1:]}">{t['miles']}</b><span>Miami-Dade · Broward · Palm Beach</span></div>
  </div>
</section>
<section class="slogan" data-reveal aria-label="{escape(' '.join(t['slogan']))}"><div class="wrap slogan-in">{slogan}</div></section>
<section class="sec" id="services" data-reveal><div class="wrap"><h2>{t['services_h']}</h2><div class="cards">{cards}</div></div></section>
<section class="sec alt" data-reveal><div class="wrap"><h2>{t['how_h']}</h2><ol class="how">{how}</ol></div></section>
{work(t)}
<section class="sec"><div class="wrap two">
  <div><h2>{t['promise_h']}</h2><ul class="ticks">{promise}</ul></div>
  <div><h2>{t['dont_h']}</h2><ul class="crosses">{dont}</ul></div>
</div></section>
<section class="sec guarantee" data-reveal><div class="wrap narrow g-in">{MARK}<div><h2>{escape(t['guarantee_h'])}</h2><p>{escape(t['guarantee_p'])}</p></div></div></section>
<section class="sec condo" data-reveal><div class="wrap"><h2>{escape(t['condo_h'])}</h2><p class="lead">{escape(t['condo_p'])}</p><div class="condo-grid">{condo}</div></div></section>
<section class="sec pm" data-reveal><div class="wrap"><h2>{escape(t['pm_h'])}</h2><p class="lead">{escape(t['pm_p'])}</p><div class="condo-grid">{pm}</div><p class="pm-cta"><a class="btn btn-line" href="mailto:{SITE['email']}?subject={quote(t['pm_subject'])}" data-ev="email">{escape(t['pm_btn'])}</a></p></div></section>
<section class="sec areas" id="areas"><div class="wrap"><h2>{t['areas_h']}</h2><p>{escape(t['areas_p'])}</p><ul class="cities">{cities}</ul></div></section>
<section class="sec" id="reviews"><div class="wrap narrow"><h2>{t['reviews_h']}</h2><p>{escape(t['reviews_p'])}</p><div class="rv-grid">{rv}</div><p class="chips">{prof}</p><p><a class="btn btn-accent" href="{PREFIX[lang]}/review/">{escape(t['rv_leave'])}</a></p></div></section>
{faq_html(t, t['faq'])}
{form(t)}
</main>
"""
    return html + footer(t)


# Landing blocks for services we send ads to. Prices are the flat menu v2.
# ---- Home page v2 -------------------------------------------------------------------------
# The page is a hand-built template (src/home_v2/index.html + static/v2.css + static/v2.js).
# The generator writes it once per language: texts from the template (EN) and from the `locales`
# table inside v2.js (RU/UK/ES), plus the head, links, form settings and the city list from here.
# v2.js is the only script on this page: app.js is NOT loaded, or the form would send twice.
_V2_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "home_v2")
V2_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("v2.css", "v2.js")) + json.dumps(P).encode()).hexdigest()[:8]


def _v2_locales():
    js = fill(open(os.path.join(_STATIC, "v2.js"), encoding="utf-8").read())
    a = js.index("const locales = ") + len("const locales = ")
    return json.loads(js[a:js.index("\n};", a) + 2])


V2_L = _v2_locales()


def v2_text(lang, key, en):
    row = V2_L.get(key)
    return en if lang == "en" or not row else row[("ru", "uk", "es").index(lang)]


FILM_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("film.css", "film.js", "film-service.css"))).hexdigest()[:8]
FILM_T = {
    "en": {"label": "Film: the DD-01 walnut console is assembled from the first bolt to the finished piece on brass legs.",
           "skip": "Skip the film", "ask": "Show the film", "more": "Keep scrolling", "next": "More below", "done_alt": "The assembled DD-01 console: walnut, brass handles and legs", "cta": "Get my price",
           "cards": [("Bolt", "The bolt goes into the side panel", "Four turns, 3 mm thread pitch."),
                     ("Docking", "The side panel meets the base", "The dowel finds its hole and the bolt head slides into the channel."),
                     ("Cam lock", "Half a turn and the gap is closed", "The cam takes the bolt by its head and pulls the panels together."),
                     ("Cap", "Brass covers the fitting", "No hardware left in sight."),
                     ("Carcass", "The side and the back panel close the carcass", "Each fitting locks with half a turn."),
                     ("Legs", "The legs meet the floor", "Four legs, each on its own plate."),
                     ("Done", "This is how we assemble yours", "Every fitting seated, every gap closed, nothing left on the floor.")]},
    "ru": {"label": "Фильм: ореховая тумба DD-01 собирается от первого болта до готового изделия на латунных ножках.",
           "skip": "Пропустить фильм", "ask": "Показать фильм", "more": "Листайте дальше", "next": "Дальше на странице", "done_alt": "Собранная тумба DD-01: орех, латунные ручки и ножки", "cta": "Узнать цену",
           "cards": [("Болт", "Болт входит в боковину", "Четыре оборота, шаг резьбы 3 мм."),
                     ("Стыковка", "Боковина идёт к основанию", "Шкант находит гнездо, головка болта уходит в канал."),
                     ("Эксцентрик", "Пол-оборота, и щель закрыта", "Эксцентрик берёт болт за головку и тянет панели друг к другу."),
                     ("Заглушка", "Латунь закрывает гнездо", "Крепежа больше не видно."),
                     ("Корпус", "Боковина и задняя стенка закрывают корпус", "Стяжки запираются на пол-оборота."),
                     ("Ножки", "Ножки встают на пол", "Четыре ножки, каждая на своей пластине."),
                     ("Готово", "Так мы собираем и вашу мебель", "Каждая стяжка на месте, каждая щель закрыта, на полу ничего не осталось.")]},
    "uk": {"label": "Фільм: горіхова тумба DD-01 збирається від першого болта до готового виробу на латунних ніжках.",
           "skip": "Пропустити фільм", "ask": "Показати фільм", "more": "Гортайте далі", "next": "Далі на сторінці", "done_alt": "Зібрана тумба DD-01: горіх, латунні ручки та ніжки", "cta": "Дізнатися ціну",
           "cards": [("Болт", "Болт входить у боковину", "Чотири оберти, крок різьби 3 мм."),
                     ("Стикування", "Боковина йде до основи", "Шкант знаходить гніздо, головка болта заходить у канал."),
                     ("Ексцентрик", "Пів оберта, і щілина закрита", "Ексцентрик бере болт за головку і стягує панелі одну до одної."),
                     ("Заглушка", "Латунь закриває гніздо", "Кріплення більше не видно."),
                     ("Корпус", "Боковина і задня стінка закривають корпус", "Стяжки замикаються на пів оберта."),
                     ("Ніжки", "Ніжки стають на підлогу", "Чотири ніжки, кожна на своїй пластині."),
                     ("Готово", "Так ми збираємо і ваші меблі", "Кожна стяжка на місці, кожна щілина закрита, на підлозі нічого не лишилося.")]},
    "es": {"label": "Película: la consola de nogal DD-01 se arma desde el primer perno hasta la pieza terminada sobre patas de latón.",
           "skip": "Saltar la película", "ask": "Ver la película", "more": "Siga bajando", "next": "Hay más abajo", "done_alt": "La consola DD-01 armada: nogal, tiradores y patas de latón", "cta": "Ver mi precio",
           "cards": [("Perno", "El perno entra en el panel lateral", "Cuatro vueltas, paso de rosca de 3 mm."),
                     ("Unión", "El lateral se une a la base", "La espiga encuentra su orificio y la cabeza del perno entra en el canal."),
                     ("Excéntrica", "Media vuelta y la junta se cierra", "La excéntrica toma el perno por la cabeza y junta los paneles."),
                     ("Tapa", "El latón cubre el herraje", "Ya no se ve ningún herraje."),
                     ("Cuerpo", "El lateral y el panel trasero cierran el cuerpo", "Cada herraje se bloquea con media vuelta."),
                     ("Patas", "Las patas tocan el piso", "Cuatro patas, cada una en su placa."),
                     ("Listo", "Así armamos también sus muebles", "Cada herraje en su lugar, cada junta cerrada, nada en el piso.")]},
}
# "<version>/<take>" -> {"screens", "hold", "pace"}: written by film/pace.py; a film without a row runs evenly
FILM_PACE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_pace.json"), encoding="utf-8"))
# Before the first paint: film-on turns the list of cards into the film, so the page has its full length at once.
FILM_HEAD = """<script>(function(h){var c=navigator.connection||{},t="deviceMemory" in navigator;var s=c.saveData||/2g$/.test(c.effectiveType||"")||(t&&(navigator.deviceMemory<=2||navigator.hardwareConcurrency<=2));h.classList.add(matchMedia("(prefers-reduced-motion: reduce)").matches?"film-calm":s?"film-ask":"film-on")})(document.documentElement)</script>
"""


def film_way_on(more):
    """What says that the page goes on: the nudge at rest, the line that runs with the scroll, the edge of the next section at the end."""
    nxt = next(t["next"] for t in FILM_T.values() if t["more"] == more)
    arrow = '<svg viewBox="0 0 16 16"><path d="M3 5.5l5 5 5-5"/></svg>'
    return f"""    <button class="v2-film-more" type="button" tabindex="-1" aria-hidden="true"><span>{escape(more)}</span>{arrow}</button>
    <i class="v2-film-line"></i>
    <button class="v2-film-next" type="button" tabindex="-1" aria-hidden="true"><span>{escape(nxt)}</span>{arrow}</button>
"""


def film_markup(*, base, room, told, screens, label, skip, skip_href, ask, more, done_alt, cards, marks=None, skip_shown=False, rooms="", cut=None, ink=""):
    """The scroll film as its own section: a still and a list of cards until its script mounts the player.
    `skip_shown`: the way past the film stays in sight on the stage.
    `rooms`: the ready switch between two rooms of the same film; the page opens in `room`, the other loads on a tap.
    `more`: the word of the nudge that shows at rest: the film goes on with the scroll.
    `cut`: the frame of the film's one hard cut; from there the player marks the track with data-after-cut.
    `ink`: "dark" where the room itself is light: dark words and no shade behind them (film-service.css).
    `cards` is the ready <li data-card> list; the player takes each card's frames from the package's meta.json."""
    r = base + room + "/"
    # how the scroll runs through this film (film/pace.py): shorter where the picture hardly moves
    way = FILM_PACE.get(base.removeprefix("/film/").rstrip("/"))
    size = f"--screens:{way['screens']};--hold:{way['hold']}" if way else f"--screens:{screens}"
    pace = f' data-pace="{",".join(map(str, way["pace"]))}"' if way else ""
    marks = f' data-marks="{escape(json.dumps(marks))}"' if marks else ""      # film frames with a name, for the words that move with it
    after = f' data-cut="{cut}"' if cut is not None else ""
    past = f'  <a class="v2-film-skip{" v2-film-skip-shown" if skip_shown else ""}" href="{skip_href}" data-ev="film_skip">{escape(skip)}</a>\n'
    return f"""<section class="v2-film-track" id="film" data-film="{base}"{after}{f' data-ink="{ink}"' if ink else ""} data-room="{room}" data-told="{told}"{marks}{pace} style="{size}" aria-label="{escape(label)}">
{"" if skip_shown else past}  <div class="v2-film-stage">
{past if skip_shown else ""}    <div class="v2-film-load"></div>
{rooms}    <div class="v2-film-pic">
      <picture class="v2-film-poster"><source media="(orientation: portrait)" srcset="{r}poster-s.webp"><img src="{r}poster-w.webp" alt="" loading="lazy" decoding="async"></picture>
      <canvas width="1280" height="720" role="img" aria-label="{escape(label)}"></canvas>
      <div class="v2-film-melt top"></div><div class="v2-film-melt bottom"></div>
    </div>
    <picture class="v2-film-done"><source media="(orientation: portrait)" srcset="{r}done-s.webp"><img src="{r}done-w.webp" alt="{escape(done_alt)}" loading="lazy" decoding="async"></picture>
    <ol class="v2-film-beats">{cards}</ol>
    <button class="v2-film-ask" type="button">{escape(ask)}</button>
{film_way_on(more)}  </div>
</section>
<script>(function(){{var t=document.getElementById("film"),h=document.documentElement,done=false;if(!t)return;
function go(){{if(done)return;done=true;var s=document.createElement("script");s.src="/film.js?v={FILM_V}";s.onload=function(){{window.ddcHomeFilm=ddcFilm.mount(t)}};s.onerror=function(){{h.classList.remove("film-on")}};document.head.appendChild(s)}}
function near(){{h.classList.add("film-font");if(h.classList.contains("film-on"))go()}}
if("IntersectionObserver" in window)new IntersectionObserver(function(e,o){{if(e[0].isIntersecting){{o.disconnect();near()}}}},{{rootMargin:"150% 0px"}}).observe(t);else near()
var a=t.querySelector(".v2-film-ask");if(a)a.addEventListener("click",function(){{h.classList.remove("film-ask","film-calm");h.classList.add("film-on","film-font");go();t.scrollIntoView()}})}})()</script>
"""


FILM_HOME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_home.json"), encoding="utf-8"))
assert all(FILM_HOME[l]["cards"].count('href="#plan" data-ev="film_cta"') == 1 for l in ("en", "ru", "uk", "es"))
assert not any('data-count-steps="0' in FILM_HOME[l]["cards"] for l in ("en", "ru", "uk", "es"))      # a card never says "0 turns": it counts from the first quarter


# The home film's two rooms: the dark one stands in SITE["film"]["room"], the light one has a Worker of its own (film/light/)
FILM_ROOMS = {"en": ("Room", "Dark", "Light"), "ru": ("Комната", "Тёмная", "Светлая"),
              "uk": ("Кімната", "Темна", "Світла"), "es": ("Sala", "Oscura", "Clara")}


def film_rooms(lang):
    """The switch between the dark and the light room. film.js drives it and reports film_room with the room's name."""
    f = SITE["film"]
    if not f.get("light"):
        return ""
    label, dark, light = (escape(w) for w in FILM_ROOMS[lang])
    return (f'    <div class="v2-film-rooms" role="group" aria-label="{label}">'
            f'<button type="button" data-room="{f["room"]}" aria-pressed="true">{dark}</button>'
            f'<button type="button" data-room="{f["light"]}" aria-pressed="false">{light}</button></div>\n')


def film_block(lang):
    """The home page's film: the DD-01 console, seven cards."""
    f, t = SITE["film"], FILM_T[lang]
    assert re.fullmatch(r"dd01-[0-9a-f]{8}", f["version"]), "SITE['film']['version'] must name a deployed package"
    if f.get("cut") == "home2":      # version two, the console and the TV: cards and marks as the film team handed them over (film/take_player.py)
        h, t = FILM_HOME, FILM_HOME[lang]
        return film_markup(base=f'/film/{f["version"]}/{f["set"]}/', room=f["room"], told=h["told"], screens=h["screens"], label=t["label"],
                           skip=t["skip"], skip_href="#setup-day", ask=t["ask"], more=FILM_T[lang]["more"], done_alt=t["done_alt"], cards=t["cards"], marks=h["marks"], skip_shown=True, rooms=film_rooms(lang), cut=f.get("cut_frame"))
    cards = ""
    names = ("bolt", "dock", "cam", "cap", "carcass", "legs", "done")      # the home cut's cards, as its meta.json names them
    assert len(t["cards"]) == len(names)
    for i, (step, h, p) in enumerate(t["cards"], 1):
        more = f'<a href="#plan" data-ev="film_cta">{escape(t["cta"])}</a>' if i == len(t["cards"]) else ""
        cards += f'<li data-card="{names[i - 1]}"><span class="v2-film-step">{i:02d} · {escape(step)}</span><h3>{escape(h)}</h3><p>{escape(p)}</p>{more}</li>'
    return film_markup(base=f'/film/{f["version"]}/{f["set"]}/', room=f["room"], told=f["told"], screens=f["screens"], label=t["label"],
                       skip=t["skip"], skip_href="#setup-day", ask=t["ask"], more=FILM_T[lang]["more"], done_alt=t["done_alt"], cards=cards, skip_shown=True)


# The cities on the coast board, by county, north to south: its pins, its labels and the list beside it are all this table.
COAST_CITIES = [
    ("Palm Beach", [
        "Jupiter", "West Palm Beach", "Palm Beach", "Boynton Beach", "Delray Beach", "Highland Beach",
        "Boca Raton",
    ]),
    ("Broward", [
        "Deerfield Beach", "Pompano Beach", "Lauderdale-by-the-Sea", "Fort Lauderdale", "Dania Beach",
        "Hollywood", "Hallandale Beach",
    ]),
    ("Miami-Dade", [
        "Golden Beach", "Aventura", "Sunny Isles Beach", "North Miami Beach", "Bal Harbour",
        "Bay Harbor Islands", "Surfside", "Miami Beach", "Miami", "Homestead",
    ]),
]
COAST_ALL = [c for _, cs in COAST_CITIES for c in cs]
assert set(COAST_ALL) <= set(ALL_CITIES) and len(COAST_ALL) == len(set(COAST_ALL)), "a city on the board is missing from the quote form"
for _county, _cs in COAST_CITIES:
    assert set(_cs) <= set(dict(COUNTIES)[_county]), _county
_COAST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coast")
COAST_PICS = ("rest-wide.webp", "rest-wide@2x.webp", "rest-tall.webp", "rest-tall@2x.webp")
COAST_V = _h.sha1(b"".join(open(p, "rb").read() for p in [os.path.join(_STATIC, f) for f in ("coast.css", "coast.js")]
                           + [os.path.join(_COAST_DIR, f) for f in ("pins.json",) + COAST_PICS])).hexdigest()[:8]
# English for the lines that are filled in here or in coast.js; their translations stand with the others in v2.js.
COAST_EN = {
    "coast.alt": "A walnut board with the coast of Southeast Florida, from Homestead to Jupiter. Brass pins mark the cities in the list.",
    "coast.picked": "{city} is in your request",
    "coast.here": "base",
    "coast.show": "Show {county} on the board",
    "coast.more": "Don’t see your city? The request form lists all {n}.",
}


def coast_pins():
    """Where the pins stand in the two rest pictures, as fractions of the picture. Written by whoever renders the board."""
    with open(os.path.join(_COAST_DIR, "pins.json"), encoding="utf-8") as f:
        pins = json.load(f)
    for shape in ("wide", "tall"):
        assert set(pins[shape]["end"]) == set(COAST_ALL), f"pins.json, {shape}: its cities are not the board's"
    return {s: {"w": pins[s]["w"], "h": pins[s]["h"], "board": pins[s]["board"], "end": [pins[s]["end"][c] for c in COAST_ALL]} for s in ("wide", "tall")}


# Before the first paint, like FILM_HEAD: data-scene gives the section its scroll length, so nothing jumps later. Only for the two
# windows that have frames of their shape; the same question is asked in coast.js (FITS). Everybody else gets the board at rest.
# SITE["coast"]["shapes"] names the shapes the deployed package holds; a window of a shape it lacks keeps the board at rest.
_COAST_FIT = {"wide": "(min-width:840px) and (min-height:500px) and (orientation:landscape)", "tall": "(max-width:839px) and (orientation:portrait)"}
COAST_FITS = ",".join(_COAST_FIT[k] for k in ("wide", "tall") if k in SITE["coast"].get("shapes", ("wide", "tall")))
COAST_HEAD = """<script>(function(s){var c=navigator.connection||{},m=navigator.deviceMemory;if(!matchMedia("(prefers-reduced-motion: reduce)").matches&&!c.saveData&&!/2g$/.test(c.effectiveType||"")&&!(m&&(m<=2||navigator.hardwareConcurrency<=2))&&matchMedia("%s").matches)s.setAttribute("data-scene","")})(document.getElementById("areas"))</script>
""" % COAST_FITS


def coast_scene():
    """What the page needs for the scroll scene, or nothing at all while no package is deployed: (attributes of the stage's holder,
    the script before the first paint, the skip link, the layer the frames are drawn in, the title over the last beat on a phone).
    The player is the furniture film's (film.js), mounted a second time: the holder is its track, the stage its stage."""
    version = SITE["coast"]["version"]
    if not version:
        return ("",) * 5
    assert re.fullmatch(r"shore-[0-9a-f]{8}", version), "SITE['coast']['version'] must name a deployed package"
    base = f"/shore/{version}/"
    with open(os.path.join(_COAST_DIR, "pins.json"), encoding="utf-8") as f:
        count = json.load(f)["wide"]["count"]
    shapes = SITE["coast"].get("shapes", ("wide", "tall"))
    assert shapes and set(shapes) <= {"wide", "tall"}, "SITE['coast']['shapes'] names wide, tall or both"
    img = '<img src="{}" alt="" loading="lazy" decoding="async">'
    poster = (f'<picture><source media="(orientation: portrait)" srcset="{base}poster-s.webp">{img.format(base + "poster-w.webp")}</picture>'
              if len(shapes) == 2 else img.format(f'{base}poster-{"w" if "wide" in shapes else "s"}.webp'))
    return (f' data-film="/shore/" data-room="{version}" data-count="{count}" data-player="/film.js?v={FILM_V}" data-fits="{COAST_FITS}" data-stops="92" data-says="map_"', COAST_HEAD,
            ' <a class="v2-coast-skip" href="#areas" data-i18n="coast.skip">To the list of cities</a>\n',
            f"""   <div class="v2-coast-film" aria-hidden="true">{poster}<canvas width="16" height="9"></canvas></div>
""",
            '   <p class="v2-coast-phrase" data-beat="c" data-i18n="coast.title" aria-hidden="true" hidden>Where we work</p>\n')


def coast_block(lang):
    """Where we work: the board and the list of its cities. Without its script it is a picture and a list of links.
    Texts are in English here: home_v2 translates every data-i18n and prefixes the links to the city pages."""
    def say(key):
        return escape(v2_text(lang, key, COAST_EN[key]))

    base = SITE["base_city"]

    def row(c):
        guide = c in AREA_SLUG
        href, ev = (f"/areas/{AREA_SLUG[c]}/", "area_page") if guide else ("#quote", "map_city")
        mark = ' class="v2-coast-base" aria-describedby="v2-coast-base"' if c == base else ""
        return f'<li><a href="{href}" data-city="{escape(c)}" data-ev="{ev}"{" data-guide" if guide else ""}{mark}>{escape(c)}</a></li>'

    groups = "".join(f'<div class="v2-coast-county" data-county="{county}"><h3>{county}</h3><ul>{"".join(map(row, cs))}</ul></div>\n' for county, cs in COAST_CITIES)
    title = '<p class="v2-eyebrow" data-i18n="coast.region">Southeast Florida</p><h2 id="v2-coast-title" data-i18n="coast.title">Where we work</h2>'
    note = '<p class="v2-coast-note" id="v2-coast-base"><span data-i18n="coast.base">Based in Hallandale Beach</span></p>'
    more = f'<p class="v2-coast-more"><a href="#quote">{say("coast.more").replace("{n}", str(len(ALL_CITIES)))}</a></p>'
    if not SITE["coast"]["on"]:
        return f"""<section id="areas" class="v2-coast-plain" aria-labelledby="v2-coast-title"><div class="v2-wrap">{title}{note}
<div class="v2-coast-list">{groups}</div>{more}</div></section>
"""
    pic, v = "/coast/", f"?v={COAST_V}"
    at_hold, head, skip, layer, third = coast_scene()
    return f"""<link rel="stylesheet" href="/coast.css{v}">
<section id="areas" class="v2-coast" aria-labelledby="v2-coast-title" data-pics="{pic}" data-v="{v}" data-here="{say("coast.here")}" data-show="{say("coast.show")}">
{head}{skip} <div class="v2-coast-track">
  <div class="v2-coast-side">
   <div class="v2-coast-head">{title}</div>
   <p class="v2-coast-help" data-i18n="coast.help">Pick a city on the board or in the list. We add it to your request.</p>
   <div class="v2-coast-bar"><p data-line="{say("coast.picked")}"></p><a class="v2-coast-go" href="#quote" data-ev="coast_request" data-i18n="coast.request">To the request</a><a class="v2-coast-guide" href="#areas" data-ev="area_page" data-i18n="coast.guide" hidden>City guide</a></div>
   <p class="v2-sr" role="status"></p>
   <div class="v2-coast-panel">
    <div class="v2-coast-list">{groups}</div>
    <div class="v2-coast-foot">{note}{more}</div>
   </div>
  </div>
  <div class="v2-coast-hold"{at_hold}><div class="v2-coast-stage">
{layer}   <picture class="v2-coast-pic"><source media="(min-width:840px)" srcset="{pic}rest-wide.webp{v} 1920w, {pic}rest-wide@2x.webp{v} 3840w" sizes="max(100vw, 177.7vh)"><img src="{pic}rest-tall.webp{v}" srcset="{pic}rest-tall.webp{v}, {pic}rest-tall@2x.webp{v} 2x" alt="{say("coast.alt")}" loading="lazy" decoding="async"></picture>
   <p class="v2-coast-phrase" data-beat="a" data-i18n="coast.beatA" hidden>Our base: Hallandale Beach</p>
   <p class="v2-coast-phrase" data-beat="b" data-i18n="coast.beatB" hidden>Three counties. One coast.</p>
{third}   <button class="v2-coast-whole" type="button" data-i18n="coast.whole" hidden>Whole coast</button>
{film_way_on(FILM_T[lang]["more"]) if third else ""}  </div></div>
 </div>
 <script type="application/json" class="v2-coast-pins">{json.dumps(coast_pins(), separators=(",", ":"))}</script>
</section>
<script defer src="/coast.js{v}"></script>
"""


def home_v2(lang):
    t = T[lang]
    path, alt = t["home"], {l: T[l]["home"] for l in LANGS}
    src = fill(open(os.path.join(_V2_DIR, "index.html"), encoding="utf-8").read())
    body = src[src.index("<body>"):src.index("</html>")]

    def once(a, b):
        nonlocal body
        assert body.count(a) == 1, a[:60]
        body = body.replace(a, b)

    once("<!-- areas: written by coast_block() in build.py -->\n", coast_block(lang))

    # Prices live in the template as numbers; they must be the menu's. A menu change fails the build here.
    fp = dict(FURN_P)
    menu = {"tv": TV_P["base"], "cover": TV_P["cord"], "sound": TV_P["soundbar"], "bed": fp["bed"], "night": fp["nightstand"], "console": fp["desk"],
            "dresser": fp["dresser"], "crib": fp["crib"], "anchor": fp["antitip"], "floats": P["W6"], "curtain": P["W5"], "art": P["W3M"], "shelf": P["A5b"], "chair": P["A5c"]}
    for key, price in menu.items():
        found = set(re.findall(rf'data-(?:key|task)="{key}" data-[pu]="(\d+)"', body))
        assert found == {str(price)}, (key, found, price)
    fp |= {"tv": TV_P["base"], "tvmid": TV_P["mid"], "tvbig": TV_P["big"]}
    for key, codes in {"tv": ("tv", "tvmid", "tvbig"), "bed": ("bed", "kingbed", "storagebed"), "dresser": ("dresser", "dresser5", "dresser7"), "twin": ("bed", "storagebed")}.items():
        assert re.search(rf'data-key="{key}" data-[pu]="\d+" data-kinds="{",".join(str(fp[c]) for c in codes)}"', body), key
    assert f'data-calc data-min="{VM}" data-min-furniture="{FVM}" data-off="{TV_P["second_off"]}"' in body
    assert body.count(f'data-min="{VM}" data-min-furniture="{FVM}"') == 1
    assert set(re.findall(r'name="wall" value="(?:metal|concrete)" data-core data-p="(\d+)"', body)) == {str(TV_P["hard"])}

    # Texts. An element with data-i18n holds text only, so everything up to the next tag is its text.
    body = re.sub(r'(<[^<>]*\sdata-i18n="([^"]+)"[^<>]*>)([^<]*)',
                  lambda m: m.group(1) + escape(v2_text(lang, m.group(2), unescape(m.group(3))), quote=False), body)
    body = re.sub(r'alt="([^"]*)" data-alt="([^"]+)"',
                  lambda m: f'alt="{escape(v2_text(lang, m.group(2), unescape(m.group(1))))}" data-alt="{m.group(2)}"', body)
    own = SEARCH_TEXT.get(alt["en"], {}).get(lang, {})  # the home page writes its own head, so it reads the file itself
    title = own.get("title") or v2_text(lang, "page.title", re.search(r"<title[^>]*>([^<]*)", src).group(1))

    # Links: service-area and review pages exist per language, privacy and terms only once.
    body = re.sub(r'href="/(areas|review)/', lambda m: f'href="{PREFIX[lang]}/{m.group(1)}/', body)
    for l in LANGS:
        a = f'data-lang-switch="{l}" data-ev="language" aria-pressed="{"true" if l == "en" else "false"}"'
        once(a, f'data-lang-switch="{l}" data-href="{alt[l]}" data-ev="language" aria-pressed="{"true" if l == lang else "false"}"')

    # Form: endpoint, Turnstile key and phone come from SITE, the city list is the full one.
    body = re.sub(r'<form method="post" action="/api/lead" id="qform"[^>]*>',
                  f'<form method="post" action="{SITE["lead_api"]}" id="qform" data-clarity-mask="True" {form_data(t)}>', body, count=1)
    once("<!-- photos and phone: written by ask_form.py -->", ask_form.photo_row(sys.modules[__name__], lang, ASK[lang]["photo"][0]).replace(" data-why", f' data-v="{ASSET_V}" data-why', 1) + "\n    " + ask_form.phone_field(t))
    once("<!-- fold: written by ask_form.py -->", ask_form.fold_head(lang))
    once("<!-- when: written by ask_form.py -->", ask_form.when_chips(t, f'<option value="" disabled hidden selected>{escape(t["f_pick"])}</option>'))
    once("<!-- talk: written by ask_form.py -->", ask_form.talk(sys.modules[__name__], t))
    once("<!-- ask.js: written by home_v2() in build.py -->", f'<script src="/ask.js?v={ASK_V}" defer></script>')
    a = body.index('<select name="city">') + len('<select name="city">')
    old = body[a:body.index("</select>", a)]
    pick, other = re.search(r'<option data-i18n="choose"[^>]*>[^<]*</option>', old).group(0), re.search(r'<option data-i18n="city13"[^>]*>[^<]*</option>', old).group(0)
    for c in re.findall(r'data-city="([^"]+)"', body):
        assert c in ALL_CITIES, c
    groups = "".join(f'<optgroup label="{escape(county)}">' + "".join(f"<option>{escape(n)}</option>" for n in cs) + "</optgroup>" for county, cs in COUNTIES)
    body = body[:a] + pick + groups + other + body[a + len(old):]

    once('href="/services/setup-day/" data-ev="setup_page"', f'href="{svc_url(lang, "setup-day")}" data-ev="setup_page"')
    once("<!-- footer: written by evening() in build.py -->", evening(t))
    once("boot.src='./v2.js'", f"boot.src='/v2.js?v={V2_V}'")
    film_head = ""
    if SITE["film"]["on"]:
        once('<section id="brands"', film_block(lang) + '<section id="brands"')
        film_head = f'<link rel="stylesheet" href="/film.css?v={FILM_V}">\n' + FILM_HEAD

    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE["domain"]}{alt[l]}">\n' for l in LANGS)
    desc = own.get("desc") or t["desc"]
    # The fonts are files (shared with the inner pages), fetched next to the stylesheet instead of inside it.
    v2_fonts = "".join(f'<link rel="preload" href="/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n' for f in
                       ["inter-var-latin", "fraunces-500-latin"] + (["inter-var-cyrillic"] if lang in ("ru", "uk") else []))
    return f"""<!doctype html>
<html lang="{lang}" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{SITE['domain']}{path}">
{alts}<link rel="alternate" hreflang="x-default" href="{SITE['domain']}{alt['en']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE['domain']}{path}">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta property="og:image" content="{SITE['domain']}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE['domain']}/og.png">
<meta name="theme-color" content="#f6f2ea">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{v2_fonts}<link rel="stylesheet" href="/v2.css?v={V2_V}">
<link rel="stylesheet" href="/ask.css?v={ASK_V}">
{film_head}{tracking()}{ld(business_ld())}
</head>
{body}</html>
"""


# Every visit we sell, from the smallest: (price, the share of each of us when we come as two). A big price is never
# the first number a visitor meets (principles/PRODUCT.md, 3), so these stand together: on the Setup Day page and in home_v2/index.html.
LADDER = (("$[MIN]", ""), ("$[B2]", ""), ("$[B3]", ""), ("$[B4h]", "$[B4h/2]"), ("$[B4]", "$[B4/2]"))
TV_P = {"base": P["W1"], "mid": P["W1L"], "big": P["W2"], "hard": P["W1a"], "motion": P["W1b"], "soundbar": P["W1c"], "cord": P["W1d"], "takedown": P["W1f"], "second_off": P["W1g"], "late": P["EVENING"]}
FURN_P = [("bed", P["A1"]), ("kingbed", P["A1k"]), ("storagebed", P["A2"]), ("dresser", P["A3"]), ("dresser5", P["A3m"]), ("dresser7", P["A3l"]), ("nightstand", P["A3n"]), ("desk", P["A5"]),
          ("pax", P["A4"]), ("slider", P["A4s"]), ("crib", P["A6"]), ("outdoor", P["A7"]), ("antitip", P["S1"])]
METAL_ARM = "On metal studs a full-motion arm is priced only by a photo of the wall and the mount's model. The price shown holds for concrete and block."
STILL_WHY = "Not with a full-motion arm: it moves and pulls the cover off the wall."
LANDINGS = {
    "furniture-assembly": {
        "photos": ("end-tables", "nightstand", "rocking-chair", "playhouse", "playhouse-pool"),
        "en": {
            "h1": "Furniture assembled, price set before we come",
            "calc_h": "Build your price", "calc_p": "Set how many of each. These are starting prices: a photo of the box label gets you the firm one before we come.",
            "items_h": "What needs assembling",
            "items": {"bed": "Bed frame, up to queen", "kingbed": "King bed frame", "dresser": "Dresser, up to 4 drawers", "dresser5": "Dresser, 5-6 drawers", "storagebed": "Bed with storage, bunk or loft bed", "dresser7": "Dresser, 7 or more drawers", "nightstand": "Nightstand", "desk": "Desk, table or TV stand", "pax": "IKEA PAX wardrobe, per section", "slider": "Big wardrobe with sliding doors, per section", "crib": "Crib", "outdoor": "Outdoor set", "antitip": "Anchor a tall piece to the wall"},
            "total": "Your price", "send": "Get my firm price", "msg": "Furniture assembly from the price builder:", "volume": "Assembly {sum}, volume discount {pct}%: −{off}",
            "note": "Three or four pieces in one visit: 5% off the assembly; five or more: 10% off. The visit minimum with furniture is $[MINF]. Evenings and Sundays add $[EVENING]. Something not on the list? Send a photo or a link and we text a flat price.",
            "photos_h": "A real job, not a stock photo",
            "caps": ("Glass end tables assembled in a Delray Beach rental, December 2026.", "One of two nightstands from the same visit, drawers aligned.", "Outdoor rocking chair, assembled and set in place.", "Barbie Dreamland playhouse, put together in one evening. December 2026.", "The same playhouse: the tower with the slide, the pool and the bridge."),
            "steps_h": "How it goes", "steps": [("Send the list", "Builder above, or photos and links by text. We confirm the price and a time window."), ("We come as two", "Tools, bits and anchors come with us. Boxes are broken down and taken to the trash room."), ("You check, then pay", "Zelle, card or cash after you have opened every drawer and door.")],
            "g_h": "90 days on the assembly", "g_p": "If something we assembled loosens or sticks within 90 days, we come back and fix it at no charge.",
            "rev_h": "What clients say",
        },
        "ru": {
            "h1": "Сборка мебели, цена за предмет известна заранее",
            "calc_h": "Соберите свою цену", "calc_p": "Укажите, сколько чего. Это цены «от»: точную назовём до приезда по фото этикетки на коробке.",
            "items_h": "Что собрать",
            "items": {"bed": "Каркас кровати до queen", "kingbed": "Каркас кровати king", "dresser": "Комод до 4 ящиков", "dresser5": "Комод, 5–6 ящиков", "storagebed": "Кровать с ящиками, двухъярусная или кровать-чердак", "dresser7": "Комод от 7 ящиков", "nightstand": "Тумбочка", "desk": "Стол или тумба под ТВ", "pax": "Шкаф IKEA PAX, за секцию", "slider": "Большой шкаф-купе, за секцию", "crib": "Детская кроватка", "outdoor": "Комплект уличной мебели", "antitip": "Закрепить высокий предмет к стене"},
            "total": "Ваша цена", "send": "Узнать точную цену", "msg": "Сборка мебели, расчёт с сайта:", "volume": "Сборка {sum}, скидка за объём {pct}%: −{off}",
            "note": "Три-четыре предмета за один выезд: скидка 5% на сборку, от пяти предметов 10%. Минимальный выезд с мебелью $[MINF]. Вечером и в воскресенье +$[EVENING]. Чего-то нет в списке? Пришлите фото или ссылку, назовём фиксированную цену.",
            "photos_h": "Наша работа, а не картинка из интернета",
            "caps": ("Стеклянные столики, собранные в доме под аренду в Делрей-Бич, декабрь 2026.", "Одна из двух тумбочек с того же визита, ящики выставлены ровно.", "Уличное кресло-качалка: собрали и поставили на место.", "Домик Barbie Dreamland, собрали за один вечер. Декабрь 2026.", "Тот же домик: башня с горкой, бассейн и мостик."),
            "steps_h": "Как это проходит", "steps": [("Пришлите список", "Расчёт выше или фото и ссылки в сообщении. Подтвердим цену и окно времени."), ("Приезжаем вдвоём", "Инструмент и крепёж привозим с собой. Коробки разбираем и относим в мусорную комнату."), ("Проверили и оплатили", "Zelle, карта или наличные, когда вы открыли каждый ящик и дверцу.")],
            "g_h": "Гарантия на сборку 90 дней", "g_p": "Если в течение 90 дней что-то из собранного нами разболтается или начнёт заедать, приедем и исправим бесплатно.",
            "rev_h": "Что говорят клиенты",
        },
        "uk": {
            "h1": "Збирання меблів, ціна за предмет відома заздалегідь",
            "calc_h": "Складіть свою ціну", "calc_p": "Вкажіть, скільки чого. Це ціни «від»: точну назвемо до приїзду за фото етикетки на коробці.",
            "items_h": "Що зібрати",
            "items": {"bed": "Каркас ліжка до queen", "kingbed": "Каркас ліжка king", "dresser": "Комод до 4 шухляд", "dresser5": "Комод, 5–6 шухляд", "storagebed": "Ліжко з шухлядами, двоярусне або ліжко-горище", "dresser7": "Комод від 7 шухляд", "nightstand": "Тумбочка", "desk": "Стіл або тумба під ТВ", "pax": "Шафа IKEA PAX, за секцію", "slider": "Велика шафа-купе, за секцію", "crib": "Дитяче ліжечко", "outdoor": "Комплект вуличних меблів", "antitip": "Закріпити високий предмет до стіни"},
            "total": "Ваша ціна", "send": "Дізнатися точну ціну", "msg": "Збирання меблів, розрахунок із сайту:", "volume": "Збирання {sum}, знижка за обсяг {pct}%: −{off}",
            "note": "Три-чотири предмети за один виїзд: знижка 5% на збирання, від п’яти предметів 10%. Мінімальний виїзд із меблями $[MINF]. Увечері та в неділю +$[EVENING]. Чогось немає у списку? Надішліть фото або посилання, назвемо фіксовану ціну.",
            "photos_h": "Наша робота, а не картинка з інтернету",
            "caps": ("Скляні столики, зібрані в орендному будинку в Делрей-Біч, грудень 2026.", "Одна з двох тумбочок із того самого візиту, шухляди виставлені рівно.", "Вуличне крісло-гойдалка: зібрали й поставили на місце.", "Будиночок Barbie Dreamland, зібрали за один вечір. Грудень 2026.", "Той самий будиночок: вежа з гіркою, басейн і місток."),
            "steps_h": "Як це відбувається", "steps": [("Надішліть список", "Розрахунок вище або фото й посилання в повідомленні. Підтвердимо ціну й вікно часу."), ("Приїжджаємо вдвох", "Інструмент і кріплення привозимо з собою. Коробки розбираємо й відносимо до сміттєвої кімнати."), ("Перевірили й оплатили", "Zelle, картка або готівка, коли ви відкрили кожну шухляду й дверцята.")],
            "g_h": "90 днів на збирання", "g_p": "Якщо протягом 90 днів щось із зібраного нами розхитається або почне заїдати, приїдемо й виправимо безкоштовно.",
            "rev_h": "Що кажуть клієнти",
        },
        "es": {
            "h1": "Muebles armados, precio definido antes de ir",
            "calc_h": "Arme su precio", "calc_p": "Indique cuántos de cada uno. Son precios desde: con una foto de la etiqueta de la caja le damos el precio final antes de ir.",
            "items_h": "Qué hay que armar",
            "items": {"bed": "Base de cama, hasta queen", "kingbed": "Base de cama king", "dresser": "Cómoda de hasta 4 cajones", "dresser5": "Cómoda de 5 a 6 cajones", "storagebed": "Cama con cajones, litera o cama alta", "dresser7": "Cómoda de 7 cajones o más", "nightstand": "Mesa de noche", "desk": "Escritorio, mesa o mueble de TV", "pax": "Clóset IKEA PAX, por sección", "slider": "Clóset grande de puertas corredizas, por sección", "crib": "Cuna", "outdoor": "Juego de exterior", "antitip": "Anclar un mueble alto a la pared"},
            "total": "Su precio", "send": "Pedir mi precio final", "msg": "Armado de muebles, cálculo del sitio:", "volume": "Armado {sum}, descuento por volumen {pct}%: −{off}",
            "note": "Tres o cuatro piezas en una visita: 5% de descuento en el armado; cinco o más: 10%. La visita mínima con muebles es de $[MINF]. Noches y domingos, $[EVENING] más. ¿Algo que no está en la lista? Envíe una foto o un enlace y le damos un precio fijo.",
            "photos_h": "Un trabajo real, no una foto de catálogo",
            "caps": ("Mesas de vidrio armadas en una casa de alquiler en Delray Beach, diciembre de 2026.", "Una de dos mesas de noche de la misma visita, con los cajones alineados.", "Mecedora de exterior, armada y colocada en su lugar.", "Casa de juegos Barbie Dreamland, armada en una tarde. Diciembre de 2026.", "La misma casa: la torre con el tobogán, la piscina y el puente."),
            "steps_h": "Cómo funciona", "steps": [("Envíe la lista", "El cálculo de arriba, o fotos y enlaces por mensaje. Confirmamos el precio y el horario."), ("Vamos los dos", "Llevamos herramientas y anclajes. Desarmamos las cajas y las llevamos al cuarto de basura."), ("Revisa y luego paga", "Zelle, tarjeta o efectivo cuando ya abrió cada cajón y puerta.")],
            "g_h": "90 días en el armado", "g_p": "Si algo que armamos se afloja o se traba en 90 días, volvemos y lo arreglamos sin cargo.",
            "rev_h": "Lo que dicen los clientes",
        },
    },
    "tv-mounting": {
        "photos": ("tv-wall", "tv-mount"),
        "en": {
            "h1": "Your TV on the wall, flat price",
            "calc_h": "Build your price", "calc_p": "Pick what fits. This is the price you pay, set before we come.",
            "size": "TV size", "size_a": "Up to 55 in", "size_m": "56 to 65 in", "size_b": "66 to 85 in",
            "wall_tip": ("In a condo?", "Most towers here have concrete or block walls. Pick the second line, it adds ${p}."), "wall": "Wall", "wall_a": "Drywall on wood studs", "wall_b": "Concrete or block", "wall_c": "Drywall on metal studs", "photo": "By photo", "photo_note": "A full-motion arm on metal studs is priced only by a photo of the wall and the mount's model. Send both with your request.",
            "mount": "Mount", "mount_a": "Fixed or tilting", "mount_b": "Full-motion arm", "cord_no": "Not with a full-motion arm: it moves and pulls the cover off the wall.",
            "extras": "Add to the visit", "soundbar": "Mount a soundbar", "cord": "Hide the cords (you buy the cover)", "takedown": "Take down the old TV",
            "second": "Second TV in the same visit", "second_note": "$[W1g] off the second one",
            "total": "Your price", "send": "Send me this price", "msg": "TV mounting from the price builder:",
            "note": "You provide the mount; we send a link to one that fits. Evenings and Sundays add $[EVENING]. Not sure about the wall? Pick drywall and send a photo, we will tell you before we come.",
            "photos_h": "A real job, not a stock photo",
            "caps": ("65-inch TV on a full-motion mount, Delray Beach, December 2026.", "The same mount: every lag bolt in solid framing, checked with a level."),
            "steps_h": "How it goes", "steps": [("Send the price", "Builder above or a photo by text. We confirm the price and a time window."), ("We come as two", "One holds, one levels. Most TVs take under an hour."), ("You check, then pay", "Zelle, card or cash after you have seen it hang straight.")],
            "g_h": "12 months on the mounting", "g_p": "If anything we mounted comes loose within a year, we come back and fix it at no charge.",
            "rev_h": "What clients say",
        },
        "ru": {
            "h1": "Телевизор на стене, цена известна заранее",
            "calc_h": "Соберите свою цену", "calc_p": "Отметьте, что подходит. Это цена, которую вы платите. Она известна до нашего приезда.",
            "size": "Диагональ", "size_a": "До 55 дюймов", "size_m": "От 56 до 65 дюймов", "size_b": "От 66 до 85 дюймов",
            "wall_tip": ("Живёте в кондо?", "В большинстве здешних башен стены из бетона или блока. Выберите вторую строку, это +${p}."), "wall": "Стена", "wall_a": "Гипсокартон на деревянных стойках", "wall_b": "Бетон или блок", "wall_c": "Гипсокартон на металлических стойках", "photo": "По фото", "photo_note": "Поворотный кронштейн на металлических стойках считаем только по фото стены и модели кронштейна. Пришлите их в заявке.",
            "mount": "Кронштейн", "mount_a": "Фиксированный или наклонный", "mount_b": "Поворотный на рычаге", "cord_no": "С подвижным кронштейном не ставим: он двигается и срывает короб со стены.",
            "extras": "Добавить к визиту", "soundbar": "Повесить саундбар", "cord": "Спрятать провода (короб ваш)", "takedown": "Снять старый телевизор",
            "second": "Второй телевизор в тот же визит", "second_note": "на второй скидка $[W1g]",
            "total": "Ваша цена", "send": "Отправить эту цену", "msg": "Монтаж ТВ, расчёт с сайта:",
            "note": "Кронштейн ваш, ссылку на подходящий пришлём. Вечером и в воскресенье +$[EVENING]. Не знаете, какая стена? Выберите гипсокартон и пришлите фото, скажем до приезда.",
            "photos_h": "Наша работа, а не картинка из интернета",
            "caps": ("Телевизор 65 дюймов на поворотном кронштейне, Делрей-Бич, декабрь 2026.", "Тот же кронштейн: каждый болт в каркасе стены, выставлено по уровню."),
            "steps_h": "Как это проходит", "steps": [("Отправьте цену", "Расчёт выше или фото в сообщении. Подтвердим цену и окно времени."), ("Приезжаем вдвоём", "Один держит, второй выставляет по уровню. Обычно меньше часа."), ("Проверили и оплатили", "Zelle, карта или наличные, когда увидели, что висит ровно.")],
            "g_h": "12 месяцев на монтаж", "g_p": "Если в течение года что-то из повешенного нами ослабнет, приедем и исправим бесплатно.",
            "rev_h": "Что говорят клиенты",
        },
        "uk": {
            "h1": "Телевізор на стіні, ціна відома заздалегідь",
            "calc_h": "Складіть свою ціну", "calc_p": "Позначте, що підходить. Це ціна, яку ви платите. Вона відома до нашого приїзду.",
            "size": "Діагональ", "size_a": "До 55 дюймів", "size_m": "Від 56 до 65 дюймів", "size_b": "Від 66 до 85 дюймів",
            "wall_tip": ("Живете в кондо?", "У більшості тутешніх веж стіни з бетону або блоку. Оберіть другий рядок, це +${p}."), "wall": "Стіна", "wall_a": "Гіпсокартон на дерев'яних стійках", "wall_b": "Бетон або блок", "wall_c": "Гіпсокартон на металевих стійках", "photo": "За фото", "photo_note": "Поворотний кронштейн на металевих стійках рахуємо лише за фото стіни та моделлю кронштейна. Надішліть їх у заявці.",
            "mount": "Кронштейн", "mount_a": "Фіксований або нахильний", "mount_b": "Поворотний на важелі", "cord_no": "З рухомим кронштейном не ставимо: він рухається і зриває короб зі стіни.",
            "extras": "Додати до візиту", "soundbar": "Повісити саундбар", "cord": "Сховати дроти (короб ваш)", "takedown": "Зняти старий телевізор",
            "second": "Другий телевізор у той самий візит", "second_note": "на другий знижка $[W1g]",
            "total": "Ваша ціна", "send": "Надіслати цю ціну", "msg": "Монтаж ТВ, розрахунок із сайту:",
            "note": "Кронштейн ваш, посилання на відповідний надішлемо. Увечері та в неділю +$[EVENING]. Не знаєте, яка стіна? Оберіть гіпсокартон і надішліть фото, скажемо до приїзду.",
            "photos_h": "Наша робота, а не картинка з інтернету",
            "caps": ("Телевізор 65 дюймів на поворотному кронштейні, Делрей-Біч, грудень 2026.", "Той самий кронштейн: кожен болт у каркасі стіни, виставлено за рівнем."),
            "steps_h": "Як це відбувається", "steps": [("Надішліть ціну", "Розрахунок вище або фото в повідомленні. Підтвердимо ціну й вікно часу."), ("Приїжджаємо вдвох", "Один тримає, другий виставляє за рівнем. Зазвичай менше години."), ("Перевірили й оплатили", "Zelle, картка або готівка, коли побачили, що висить рівно.")],
            "g_h": "12 місяців на монтаж", "g_p": "Якщо протягом року щось із повішеного нами ослабне, приїдемо й виправимо безкоштовно.",
            "rev_h": "Що кажуть клієнти",
        },
        "es": {
            "h1": "Su TV en la pared, a precio fijo",
            "calc_h": "Arme su precio", "calc_p": "Marque lo que aplica. Este es el precio que paga, definido antes de que lleguemos.",
            "size": "Tamaño del TV", "size_a": "Hasta 55 pulgadas", "size_m": "De 56 a 65 pulgadas", "size_b": "De 66 a 85 pulgadas",
            "wall_tip": ("¿Vive en un condominio?", "La mayoría de las torres de la zona tienen paredes de concreto o bloque. Elija la segunda línea, suma ${p}."), "wall": "Pared", "wall_a": "Drywall con montantes de madera", "wall_b": "Concreto o bloque", "wall_c": "Drywall con montantes de metal", "photo": "Por foto", "photo_note": "Un brazo articulado sobre montantes de metal se cotiza solo con una foto de la pared y el modelo del soporte. Envíelos con su solicitud.",
            "mount": "Soporte", "mount_a": "Fijo o inclinable", "mount_b": "Brazo articulado", "cord_no": "No va con un brazo articulado: se mueve y arranca la canaleta de la pared.",
            "extras": "Agregar a la visita", "soundbar": "Montar una barra de sonido", "cord": "Ocultar los cables (usted compra la canaleta)", "takedown": "Bajar el TV anterior",
            "second": "Segundo TV en la misma visita", "second_note": "$[W1g] menos en el segundo",
            "total": "Su precio", "send": "Enviarme este precio", "msg": "Montaje de TV, cálculo del sitio:",
            "note": "Usted pone el soporte, o lo compramos al precio de la tienda. Noches y domingos, $[EVENING] más. ¿No sabe qué pared tiene? Elija drywall y envíe una foto, le avisamos antes de ir.",
            "photos_h": "Un trabajo real, no una foto de catálogo",
            "caps": ("TV de 65 pulgadas en soporte articulado, Delray Beach, diciembre de 2026.", "El mismo soporte: cada tornillo en la estructura de la pared, revisado con nivel."),
            "steps_h": "Cómo funciona", "steps": [("Envíe el precio", "El cálculo de arriba o una foto por mensaje. Confirmamos el precio y el horario."), ("Vamos los dos", "Uno sostiene, el otro nivela. La mayoría toma menos de una hora."), ("Revisa y luego paga", "Zelle, tarjeta o efectivo cuando ya lo vio derecho.")],
            "g_h": "12 meses en el montaje", "g_p": "Si algo que montamos se afloja en un año, volvemos y lo arreglamos sin cargo.",
            "rev_h": "Lo que dicen los clientes",
        },
    },
    "setup-day": {
        "photos": ("end-tables", "art", "nightstand", "bedroom-curtains", "french-door-curtains"),
        "en": {
            "h1": "Boxes in the morning. A home by evening.",
            "calc_h": "What a visit can cost. All of it, up front.", "ask": "Tell us your list",
            "rows": ("One task", "2 hours, one of us", "Up to 4 hours, one of us", "Half day, both of us, up to 4 hours", "Full day, both of us, up to 8 hours"), "each": "{p} each",
            "send": "Text me my price",
            "note": "You don't pick one. We recommend the smallest visit your list fits. A short, clear list is priced per task when that costs less.",
            "photos_h": "One home, one day, our photos",
            "caps": ("Glass end tables assembled, TV on the wall. Delray Beach, December 2026.", "Same home: canvas art hung in line with the window shade.", "Same home: one of two nightstands, drawers aligned.", "Same home: brass rod and floor-length curtains in the bedroom.", "Same home: curtain rod and panels over the French doors."),
            "steps_h": "How it goes", "steps": [("Send photos and a list", "The rooms, the boxes, what goes where. We confirm what fits and the price."), ("We come as two", "Floors and walls get covered first. Then we assemble, hang and place."), ("You check, then pay", "Zelle, card or cash after you have walked through the rooms.")],
            "g_h": "12 months on the mounting, 90 days on the assembly", "g_p": "If something we mounted or assembled comes loose in that time, we come back and fix it at no charge.",
            "rev_h": "What clients say",
        },
        "ru": {
            "h1": "Утром коробки. Вечером дом.",
            "calc_h": "Сколько может стоить визит. Все цены сразу.", "ask": "Расскажите, что в списке",
            "rows": ("Одна работа", "2 часа, один мастер", "До 4 часов, один мастер", "Полдня вдвоём, до 4 часов", "Целый день вдвоём, до 8 часов"), "each": "по {p} за каждого",
            "send": "Пришлите мне цену",
            "note": "Выбирать не нужно. Мы посоветуем самый короткий визит, в который помещается ваш список. Короткий понятный список считаем по ценам за каждую работу, если так дешевле.",
            "photos_h": "Один дом, один день, наши фото",
            "caps": ("Собрали стеклянные столики, повесили телевизор. Делрей-Бич, декабрь 2026.", "Тот же дом: картина на одной линии с жалюзи.", "Тот же дом: одна из двух тумбочек, ящики выставлены ровно.", "Тот же дом: латунный карниз и шторы в пол в спальне.", "Тот же дом: карниз и шторы над французской дверью."),
            "steps_h": "Как это проходит", "steps": [("Пришлите фото и список", "Комнаты, коробки, что куда. Подтвердим, что успеем, и цену."), ("Приезжаем вдвоём", "Сначала закрываем пол и стены. Потом собираем, вешаем, расставляем."), ("Проверили и оплатили", "Zelle, карта или наличные, когда прошли по комнатам.")],
            "g_h": "12 месяцев на навеску, 90 дней на сборку", "g_p": "Если за это время что-то из повешенного или собранного нами ослабнет, приедем и исправим бесплатно.",
            "rev_h": "Что говорят клиенты",
        },
        "uk": {
            "h1": "Вранці коробки. Увечері дім.",
            "calc_h": "Скільки може коштувати візит. Усі ціни одразу.", "ask": "Розкажіть, що у списку",
            "rows": ("Одна робота", "2 години, один майстер", "До 4 годин, один майстер", "Пів дня вдвох, до 4 годин", "Цілий день удвох, до 8 годин"), "each": "по {p} за кожного",
            "send": "Надішліть мені ціну",
            "note": "Обирати не потрібно. Ми порадимо найкоротший візит, у який уміщується ваш список. Короткий зрозумілий список рахуємо за цінами за кожну роботу, якщо так дешевше.",
            "photos_h": "Один дім, один день, наші фото",
            "caps": ("Зібрали скляні столики, повісили телевізор. Делрей-Біч, грудень 2026.", "Той самий дім: картина на одній лінії з жалюзі.", "Той самий дім: одна з двох тумбочок, шухляди виставлені рівно.", "Той самий дім: латунний карниз і штори до підлоги у спальні.", "Той самий дім: карниз і штори над французькими дверима."),
            "steps_h": "Як це відбувається", "steps": [("Надішліть фото і список", "Кімнати, коробки, що куди. Підтвердимо, що встигнемо, і ціну."), ("Приїжджаємо вдвох", "Спочатку закриваємо підлогу і стіни. Потім збираємо, вішаємо, розставляємо."), ("Перевірили й оплатили", "Zelle, картка або готівка, коли пройшли кімнатами.")],
            "g_h": "12 місяців на навішування, 90 днів на збирання", "g_p": "Якщо за цей час щось із повішеного або зібраного нами ослабне, приїдемо й виправимо безкоштовно.",
            "rev_h": "Що кажуть клієнти",
        },
        "es": {
            "h1": "Por la mañana, cajas. Por la noche, su casa.",
            "calc_h": "Cuánto puede costar una visita. Todos los precios, desde el principio.", "ask": "Cuéntenos su lista",
            "rows": ("Una tarea", "2 horas, uno de nosotros", "Hasta 4 horas, uno de nosotros", "Medio día, los dos, hasta 4 horas", "Día completo, los dos, hasta 8 horas"), "each": "{p} por cada uno",
            "send": "Envíenme mi precio",
            "note": "No tiene que elegir. Le recomendamos la visita más corta en la que cabe su lista. Una lista corta y clara se cobra por tarea cuando sale más barato.",
            "photos_h": "Una casa, un día, nuestras fotos",
            "caps": ("Mesas de vidrio armadas, TV en la pared. Delray Beach, diciembre de 2026.", "La misma casa: cuadro colgado a la altura de la persiana.", "La misma casa: una de dos mesas de noche, con los cajones alineados.", "La misma casa: barra de latón y cortinas hasta el piso en el dormitorio.", "La misma casa: barra y cortinas sobre las puertas francesas."),
            "steps_h": "Cómo funciona", "steps": [("Envíe fotos y una lista", "Los cuartos, las cajas, qué va dónde. Confirmamos qué cabe y el precio."), ("Vamos los dos", "Primero cubrimos pisos y paredes. Luego armamos, colgamos y colocamos."), ("Revisa y luego paga", "Zelle, tarjeta o efectivo después de recorrer los cuartos.")],
            "g_h": "12 meses en el montaje, 90 días en el armado", "g_p": "Si en ese tiempo algo que montamos o armamos se afloja, volvemos y lo arreglamos sin cargo.",
            "rev_h": "Lo que dicen los clientes",
        },
    },
}


def reviews_html(lang, page, part=slice(None)):
    """Real reviews picked for a page, in English as written, each with the job it is about."""
    by = {n: (q, src) for q, n, src in REVIEWS}
    def job(n):
        k = REVIEW_JOB.get(n)
        return f" · {escape(FITNESS[lang] if k == 'fitness' else SVC_BY_SLUG[k][lang]['name'])}" if k else ""
    return "".join(f'<figure class="rv"><blockquote lang="en">{escape(by[n][0])}</blockquote><figcaption><b>{escape(n)}</b> · {escape(by[n][1])}{job(n)}</figcaption></figure>'
                   for n in REVIEW_PICKS[page][part])


def reviews_sec(lang, page, part=slice(None)):
    return sec(escape(LANDINGS["tv-mounting"][lang]["rev_h"]), f'<div class="rv-grid">{reviews_html(lang, page, part)}</div>', cls="revs")


def price_tag(s, t):
    """The price as words around one number, for the tag pinned to the job photo."""
    return price_label(s, t).replace(f'${s["price_from"]}', f'<b>${s["price_from"]}</b>', 1)


# Where the price tag points on each landing's first photo (percent of the cropped frame), and how the photo is cropped.
SHOT = {"tv-mounting": ("38%", "52%", "center top"), "furniture-assembly": ("62%", "60%", "center bottom"), "setup-day": ("62%", "60%", "center bottom")}


# Scroll scene of a service page: slug -> take name. Empty until that service's frames are deployed.
# The slot sits between the first screen and the price builder, full width, no padding; nothing above it clips overflow,
# so a sticky stage inside works. The scene's own markup and player come from the service-scenes work (same film.js as home).
# slug -> {"take": name in service_films.json and folder inside the version, "version": deployed package under /film/,
#          "told": cards read aloud, optional "screens" (the scene's own count otherwise), "room" and "ink": "dark" (a light room)}. Empty until a package is deployed.
SERVICE_FILM = {
    # the whole first film, 16 screens; cards from film_furniture.json
    "furniture-assembly": {"page": "furniture", "take": "film", "version": "dd01-f13ee44a", "after": True},
    "tv-mounting": {"take": "tvwall", "version": "dd01-06479980", "told": "3,4,6"},
    "setup-day": {"take": "home", "version": "dd01-56ec106a", "told": "4,6,7"},
    "small-repairs": {"take": "repair", "version": "dd01-b649e134", "told": "4,6,7", "ink": "dark"},
    "heavy-lifting": {"take": "heavy", "version": "dd01-d4a6755e", "told": "4,5,7"},
    "closets": {"take": "closet", "version": "dd01-437bac37", "told": "3,6,7"},
    "home-setup": {"take": "storm", "version": "dd01-f32adfde", "told": "4,5,7"},
}
SERVICE_FILM_CARDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "service_films.json"), encoding="utf-8"))
FILM_WORD = {"en": "Film", "ru": "Фильм", "uk": "Фільм", "es": "Película"}

# The share image (static/og.png, drawn from src/og/og.html) shows this price: redraw it when the price changes.
assert open(os.path.join(_STATIC, "..", "og", "drawn.txt")).read().strip() == fill("$[W1]"), "the share image shows the old TV price: run python3 src/og/draw.py"


# While a service film fills the window the page's bottom bar steps aside: on a phone it lay over the film's own button.
SERVICE_FILM_BAR = ('<script>(function(){var t=document.getElementById("film"),h=document.documentElement;if(!t||!("IntersectionObserver" in window))return;'
                    'new IntersectionObserver(function(e){h.classList.toggle("film-in",e[0].isIntersecting)},{rootMargin:"-50% 0px -50% 0px"}).observe(t)})()</script>\n')
# Whole films handed over as pages, by name: cards in four languages, marks, told, screens.
FILM_PAGES = {"furniture": json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_furniture.json"), encoding="utf-8"))}


def service_film(s, lang):
    """A service page's own scroll film. The page has no film styles in its head, so they come with the block,
    and the class that picks film, still or ask-first is set before the section is painted."""
    f = SERVICE_FILM.get(s["slug"])
    if not f:
        return ""
    assert re.fullmatch(r"[a-z0-9]+-[0-9a-f]{8}", f["version"]), "SERVICE_FILM version must name a deployed package"
    if f.get("page"):      # a whole film handed over as pages (film/take_player.py): its cards carry their own frames
        h, tp, t = FILM_PAGES[f["page"]], FILM_PAGES[f["page"]][lang], FILM_T[lang]
        return (f'<link rel="stylesheet" href="/film.css?v={FILM_V}">\n' + FILM_HEAD
                + film_markup(base=f'/film/{f["version"]}/{f["take"]}/', room=f.get("room", "stage"), told=h["told"], screens=h["screens"], label=tp["label"],
                              skip=tp["skip"], skip_href="#film-end", ask=tp["ask"], more=FILM_T[lang]["more"], done_alt=tp["done_alt"], cards=tp["cards"], marks=h["marks"], skip_shown=True)
                + SERVICE_FILM_BAR + '<div id="film-end"></div>\n')
    scene, t = SERVICE_FILM_CARDS[f["take"]], FILM_T[lang]
    assert scene["slug"] == s["slug"], (f["take"], s["slug"])
    text = scene["text"][lang]
    # The button leads to the page's price builder, or to the request form where a page has none.
    built = s["slug"] in LANDINGS
    cards, n = "", len(text["cards"])
    for i, c in enumerate(text["cards"], 1):
        # `big` is the large line as ready markup from the scenes work: only its two span kinds may be in it
        assert not re.sub(r'</span>|<span class="v2-film-(?:whole|row)">', "", c["big"]).count("<"), c["big"]
        small = f'<p class="v2-film-small">{escape(c["p"])}</p>' if c.get("p") else ""
        # the site's main button (art direction): coral, 48 px or taller; v2-film-cta keeps the film's own link rules off it
        more = f'<p><a class="btn btn-accent v2-film-cta" href="{"#calc" if built else "#quote"}" data-ev="film_cta">{escape(text["cta"])}</a></p>' if i == n else ""
        # the frames a card stands for come with the pictures; "ranges" in service_films.json wins over them
        own = scene.get("ranges", {}).get(c["id"])
        frames = f' data-from="{own[0]}" data-to="{own[1]}"' if own else ""
        cards += (f'<li data-card="{escape(c["id"])}" data-motion="rise" data-side="{escape(c["side"])}"{frames} data-veil>'
                  f'<h2 class="v2-film-big">{c["big"]}</h2>{small}{more}</li>')
    label = f'{FILM_WORD[lang]}: {s[lang]["name"]}'
    return (f'<link rel="stylesheet" href="/film.css?v={FILM_V}">\n<link rel="stylesheet" href="/film-service.css?v={FILM_V}">\n' + FILM_HEAD
            + film_markup(base=f'/film/{f["version"]}/{f["take"]}/', room=f.get("room", "stage"), told=f.get("told", ""), screens=f.get("screens", scene["screens"]),
                          label=label, skip=t["skip"], skip_href="#calc" if built else "#film-end", ask=t["ask"], more=FILM_T[lang]["more"], done_alt=text["cards"][-1]["h"], cards=cards, skip_shown=True, ink=f.get("ink", ""))
            + SERVICE_FILM_BAR + ("" if built else '<div id="film-end"></div>\n'))


TALL = ("playhouse", "playhouse-pool")


def still_why(tag, why, cls="", usual=""):
    """A line that says why the cord cover is off while a mount that moves is chosen (app.js, data-moves)."""
    return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-still-why="{escape(why)}">{escape(usual)}</{tag}>'


def price_builder(t, s, c, L):
    """The price builder of a service with a landing; the total goes into the page's request form."""
    P = TV_P
    # assembly is priced by the model, so until we see the box label its prices read "from"
    frm = t["from"] + " " if s["slug"] == "furniture-assembly" else ""
    def radio(group, label, price, checked=False, plus=True, more=""):
        tag = (f"+${price}" if price else "$0") if plus else f"${price:,}"
        return (f'<label class="opt"><input type="radio" name="{group}" data-core data-p="{price}" data-label="{escape(label)}"'
                f'{" checked" if checked else ""}{more}><span>{escape(label)}</span><b>{tag}</b></label>')
    def check(label, price, more=""):
        return f'<label class="opt"><input type="checkbox"{more} data-p="{price}" data-label="{escape(label)}"><span>{escape(label)}</span><b>+${price}</b></label>'
    if s["slug"] == "tv-mounting":
        metal_row = radio('wall', L['wall_c'], P['hard'], more=' data-metal="only"')
        photo_note = f'<p class="hint" data-photo-only data-short="{escape(L["photo"])}" hidden>{escape(L["photo_note"])}</p>'
        fields = (f"<fieldset><legend>{escape(L['size'])}</legend>{radio('size', L['size_a'], P['base'], True, False)}{radio('size', L['size_m'], P['mid'], False, False)}{radio('size', L['size_b'], P['big'], False, False)}</fieldset>"
                  f"<fieldset><legend>{escape(L['wall'])}</legend>{radio('wall', L['wall_a'], 0, True)}{radio('wall', L['wall_b'], P['hard'])}{metal_row}"
                  f'<p class="hint tip">{icon("home")}<span><b>{escape(L["wall_tip"][0])}</b> {escape(L["wall_tip"][1].replace("{p}", str(P["hard"])))}</span></p></fieldset>'
                  f"<fieldset><legend>{escape(L['mount'])}</legend>{radio('mount', L['mount_a'], 0, True)}{radio('mount', L['mount_b'], P['motion'], more=' data-moves')}{photo_note}</fieldset>"
                  f"<fieldset><legend>{escape(L['extras'])}</legend>{check(L['soundbar'], P['soundbar'])}{check(L['cord'], P['cord'], ' data-still')}{still_why('p', L['cord_no'], 'hint')}{check(L['takedown'], P['takedown'])}"
                  f'<label class="opt"><input type="checkbox" data-second data-label="{escape(L["second"])}"><span>{escape(L["second"])}</span><b>{escape(L["second_note"])}</b></label></fieldset>')
        start, floor = P["base"], 0
    else:
        rows = "".join(
            f'<label class="opt qty"><span>{escape(L["items"][k])}</span><b>{"" if k == "antitip" else f"<small>{frm}</small>"}${pr}</b>'
            f'<input type="number" inputmode="numeric" min="0" max="20" value="{1 if k == "bed" else 0}" data-u="{pr}"{"" if k == "antitip" else ' data-piece="one"' if k in ("pax", "slider") else ' data-piece="n"'} data-label="{escape(L["items"][k])}" aria-label="{escape(L["items"][k])}"></label>'
            for k, pr in FURN_P)
        fields = f"<fieldset><legend>{escape(L['items_h'])}</legend>{rows}</fieldset>"
        start, floor = FVM, FVM
    return f"""<form class="calc" data-calc data-off="{P['second_off']}" data-msg="{escape(L['msg'])}" data-total-label="{escape(L['total'])}" data-service="{escape(c['name'])}" data-min="{floor}"{f' data-from="{escape(frm)}"' if frm else ""}{f' data-volume="{escape(L["volume"])}"' if L.get("volume") else ""}>
    {fields}
    {'<p class="hint" data-volume hidden></p>' if L.get("volume") else ""}
    <div class="calc-total"><span>{escape(L['total'])}</span><output data-total>{frm}${start:,}</output></div>
    <button class="btn btn-accent btn-wide" type="submit">{escape(L['send'])}{icon("right")}</button>
    <p class="hint">{escape(L['note'])}</p>
  </form>"""


def price_ladder(t, L):
    """All visits with their prices, to read and not to pick: we recommend the smallest one the list fits."""
    rows = "".join(f'<li><span>{escape(name)}{f"<small>{escape(L['each'].replace('{p}', share))}</small>" if share else ""}</span>'
                   f'<b>{f"<small>{escape(t['from'])}</small> " if n == 0 else ""}{price}</b></li>'
                   for n, (name, (price, share)) in enumerate(zip(L["rows"], LADDER, strict=True)))
    return f"""<div class="ladder"><ul>{rows}</ul>
    <p class="hint">{escape(L['note'])}</p>
    <a class="btn btn-accent btn-wide" href="#quote">{escape(L['send'])}{icon("right")}</a>
  </div>"""


def landing(t, s, c, L):
    # a long film stands after the price builder, so nobody who came for a price has to pass it
    film, after = service_film(s, t["lang"]), SERVICE_FILM.get(s["slug"], {}).get("after")
    photos = list(zip(LANDINGS[s["slug"]]["photos"], L["caps"], strict=True))
    # The first photo is the hero; the section below shows the others, so no picture is used twice.
    def fig(n, cap):
        # upright photos are cut 2:3 (480 and 860 px wide), the rest 4:3 (640 and 1200)
        a, b, h, cls, sizes = (480, 860, 1290, ' class="tall"', "(min-width:960px) 28vw, (min-width:620px) 45vw, 92vw") if n in TALL else (640, 1200, 900, "", "(min-width:960px) 56vw, 92vw")
        return (f'<figure{cls}><img src="/work/{n}-{a}.jpg" srcset="/work/{n}-{a}.jpg {a}w, /work/{n}-{b}.jpg {b}w" sizes="{sizes}" '
                f'width="{b}" height="{h}" loading="lazy" decoding="async" alt="{escape(cap)}"><figcaption>{escape(cap)}</figcaption></figure>')
    figs = "".join(fig(n, cap) for n, cap in photos[1:])
    steps = "".join(f"<li><b>{escape(a)}</b><span>{escape(b)}</span></li>" for a, b in L["steps"])
    do = "".join(f"<li>{escape(x)}</li>" for x in c["do"])
    dont = "".join(f"<li>{escape(x)}</li>" for x in c.get("dont", []))
    hero, hero_cap = photos[0]
    x, y, pos = SHOT[s["slug"]]
    ladder = "rows" in L   # a page with the ladder asks for the list first; the others open with their price builder
    first = ("#quote", L["ask"]) if ladder else ("#calc", L["calc_h"])
    calc = (price_ladder(t, L) if ladder else price_builder(t, s, c, L)) + f"""
  <div class="proof">{reviews_html(t['lang'], s['slug'], slice(1))}</div>"""
    included = f'<ul class="ticks">{do}</ul>' + (f'<h2>{t["excludes"]}</h2><ul class="crosses">{dont}</ul>' if dont else "")
    me = f"/services/{s['slug']}/"
    return f"""<main id="main">
<section class="hero land"><div class="wrap">
  <a class="back" href="{t['home']}#services">{t['back']}</a>
  <div class="land-grid">
  <div>
    <h1>{escape(L['h1'])}</h1>
    <p class="lead">{escape(c['answer'])}</p>
    <div class="cta"><a class="btn btn-accent" href="{first[0]}">{escape(first[1])}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
  </div>
  <figure class="shot" style="--x:{x};--y:{y};--pos:{pos}">
    <picture><source type="image/webp" srcset="/work/{hero}-640.webp 640w, /work/{hero}-900.webp 900w, /work/{hero}-1200.webp 1200w" sizes="(min-width:900px) 46vw, 92vw"><img src="/work/{hero}-640.jpg" srcset="/work/{hero}-640.jpg 640w, /work/{hero}-900.jpg 900w, /work/{hero}-1200.jpg 1200w" sizes="(min-width:900px) 46vw, 92vw" width="1200" height="900" alt="{escape(hero_cap)}" fetchpriority="high"></picture>
    <figcaption class="tag"><i aria-hidden="true"></i><span>{price_tag(s, t)}</span></figcaption>
  </figure>
  </div>
</div></section>
{"" if after else film}{sec(escape(L['calc_h']), calc, escape(L.get('calc_p', '')), sid="calc")}
{film if after else ""}{sec(escape(L['photos_h']), f'<div class="work-grid">{figs}</div>', cls="work") if figs else ""}
{sec(escape(L['steps_h']), f'<ol class="how">{steps}</ol>' + LK.on(_ME, t['lang'], me, 'steps'))}
<section class="sec alt guarantee"><div class="wrap g-in">{MARK}<div><h2>{escape(L['g_h'])}</h2><p>{escape(L['g_p'])}</p></div></div></section>
{sec(t['includes'], included + LK.on(_ME, t['lang'], me, 'do'))}
{walls_sec(t['lang']) if s['slug'] == 'tv-mounting' else ''}{reviews_sec(t['lang'], s['slug'], slice(1, None))}
{faq_html(t, c['faq'], LK.on(_ME, t['lang'], me, 'faq'))}
{tv_guides(t['lang']) if s['slug'] == 'tv-mounting' else ''}{sec(escape(FR.HUB[t['lang']]), FR.links(sys.modules[__name__], t['lang'])) if s['slug'] == 'furniture-assembly' else ''}
{form(t, service=c['name'])}
</main>
"""


# Pages for Google Ads, English only: /lp/<slug>/. One service, no menu and no way out before the request; the link to the
# whole site comes after it is sent. Out of the index and out of the sitemap, but NOT closed in robots.txt: the ads robot has to read them.
ADS_PAGES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ads_pages.json"), encoding="utf-8"))
ADS_CITIES = "Hallandale Beach · Aventura · Sunny Isles · Hollywood"


def ads_url(slug):
    return f"/lp/{slug}/"


def ads_form(t, a, name):
    """The short request form: five fields. app.js reads the service from a select, so it stays one, hidden, with a single line."""
    def opts(names):
        return f'<option value="" disabled hidden selected>{escape(t["f_pick"])}</option>' + "".join(f"<option>{escape(n)}</option>" for n in names)
    key = a["service"] if a["service"] in SVC_BY_SLUG else "other"
    cities = (f'<option value="" disabled hidden selected>{escape(t["f_pick"])}</option>'
              + "".join(f'<optgroup label="{escape(county)}">' + "".join(f"<option>{escape(n)}</option>" for n in cs) + "</optgroup>" for county, cs in COUNTIES)
              + f"<option>{escape(t['f_other'])}</option>")
    body = f"""<form id="qform" data-clarity-mask="True" {form_data(t)} data-more="{escape(a['more'])}" data-more-url="/">
      <select name="service" hidden aria-hidden="true" tabindex="-1"><option data-key="{key}" selected>{escape(name)}</option></select>
      <label>{escape(a['details'])}<textarea name="details" rows="3" maxlength="600"></textarea></label>
      <label class="half">{t['f_city']}<select name="city" required>{cities}</select></label>
      <label class="half">{t['f_when']}<select name="when" required>{opts(t["f_when_opts"])}</select></label>
      <label class="half">{t['f_name']}<input name="name" maxlength="60" autocomplete="given-name"></label>
      <label class="half">{escape(t['f_phone'])}<input name="phone" type="tel" inputmode="tel" maxlength="20" autocomplete="tel" required></label>
      <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
      <label class="optin"><input type="checkbox" name="optin" value="yes"><span>{escape(t['optin'])} <a href="/privacy/">{escape(t['pp'])}</a> · <a href="/terms/">{escape(t['terms'])}</a></span></label>
      <div class="ts" data-ts></div>
      <button class="btn btn-accent btn-wide" type="submit">{escape(t['api_send'])}</button>
      <p class="hint">{escape(t['api_hint'])} {escape(t["f_photo"].replace("[PH]", SITE["phone_display"]))}</p>
    </form>"""
    return sec(escape(a["form_h"]), body, escape(a["form_p"]), "quote", "quote")


ASK_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("ask.css", "ask.js"))).hexdigest()[:8]
LP_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("lp.css", "lp.js"))).hexdigest()[:8]


def ads_builder(a):
    """The price builder of the handyman page: its price list as ticks, with the visit minimum as the floor."""
    rows = ""
    for x, v in a["prices"]:
        n = int(fill(v).strip("$").replace(",", ""))
        if x.startswith("Each extra"):
            rows += (f'<label class="opt qty"><span>{escape(x)}</span><b>{escape(v)}</b><input type="number" inputmode="numeric" min="0" max="20" value="0" '
                     f'data-u="{n}" data-label="{escape(x)}" aria-label="{escape(x)}"></label>')
        else:
            rows += f'<label class="opt"><input type="checkbox" data-p="{n}" data-label="{escape(x)}"><span>{escape(x)}</span><b>{escape(v)}</b></label>'
    return f"""<form class="calc" data-calc data-off="0" data-msg="{escape(a['msg'])}" data-total-label="{escape(a['total'])}" data-service="{escape(a['service'])}" data-min="{VM}">
    <fieldset>{rows}</fieldset>
    <div class="calc-total"><span>{escape(a['total'])}</span><output data-total>$0</output></div>
    <button class="btn btn-accent btn-wide" type="submit">{escape(a['send'])}{icon("right")}</button>
  </form>"""


TV_SIZES = (43, 50, 55, 65, 75, 85)   # the sizes stores sell; the slider stops only on them


def ads_hero(a):
    """The picture of the first screen. TV: a wall and a TV that takes the size of the slider. Others: a room with price pins."""
    pic = (f'<img class="lp-room" src="/lp/{a["hero"]}-800.webp" srcset="/lp/{a["hero"]}-800.webp 800w, /lp/{a["hero"]}-1600.webp 1600w" '
           f'sizes="(min-width:900px) 62vw, 100vw" width="1600" height="1067" alt="{escape(a["hero_alt"])}" fetchpriority="high">')
    if a["slug"] == "tv-mounting":
        return f"""<div class="lp-stage" data-size>
    <div class="lp-pic">{pic}<div class="lp-tv" aria-hidden="true"><img src="/lp/screen-640.webp" width="640" height="360" alt=""></div></div>
    <div class="lp-dial"><label for="lp-inch">{escape(a.get('steps', a)['size_h'])}</label><output for="lp-inch"><b data-inch>55&Prime;</b> <span data-inch-price>$[W1]</span></output>
      <input id="lp-inch" type="range" min="0" max="{len(TV_SIZES) - 1}" step="1" value="{TV_SIZES.index(55)}" data-sizes="{' '.join(map(str, TV_SIZES))}" aria-valuetext="55 inches" data-base="$[W1]" data-mid="$[W1L]" data-big="$[W2]" aria-describedby="lp-scale"><p class="lp-sizes" aria-hidden="true">{''.join(f'<span>{n}</span>' for n in TV_SIZES)}</p><small id="lp-scale">{escape(a['size_note'])}</small></div>
  </div>"""
    pins = "".join(f'<button type="button" class="lp-pin" data-pick="{escape(k)}" aria-pressed="false" style="--x:{x}%;--y:{y}%"><i aria-hidden="true"></i>{escape(n)} <b>{escape(v)}</b></button>'
                   for k, n, v, x, y in a["pins"])
    return f'<div class="lp-stage"><div class="lp-pic">{pic}{pins}</div><p class="lp-hintline">{escape(a["pins_h"])}</p></div>'


def ads_picks(a, body):
    """The picture strip. A card ticks the line of the price builder that has the same label, so there is one sum on the page."""
    cards = ""
    for img, key, h, p, v in a["picks"]:
        assert f'data-label="{escape(key)}"' in body, (a["slug"], key)
        cards += (f'<li><button type="button" class="lp-card" data-pick="{escape(key)}" aria-pressed="false"><img src="/lp/{img}-640.webp" width="640" height="800" alt="" loading="lazy" decoding="async">'
                  f'<span class="lp-price">{escape(v)}</span><span class="lp-add" aria-hidden="true"></span><span class="lp-cap"><b>{escape(h)}</b>{still_why("span", STILL_WHY, usual=p) if img == "cord" else f"<span>{escape(p)}</span>"}</span></button></li>')
    return (f'<section class="lp-picks" id="picks"><div class="wrap"><h2>{escape(a["picks_h"])}</h2><p class="sub">{escape(a["picks_p"])}</p></div>'
            f'<ul class="lp-strip">{cards}</ul></section>')


def ads_window(w):
    """A small 3D picture inside the feed: its frames follow the scroll with a slight lag, and the page itself never stops.
    The frames come in one file, fetched when the picture is a screen away; without motion there are two stills."""
    return f"""<section class="lp-win" id="window"><div class="wrap">
  <div class="lp-win-h"><h2>{escape(w['h'])}</h2><p class="sub">{escape(w['p'])}</p></div>
  <div class="lp-win-pic" data-win="/lp/{w['pack']}.bin?v={LP_V}" data-sizes="{' '.join(str(n) for n in w['sizes'])}" role="img" aria-label="{escape(w['alt'])}">
    <img src="/lp/{w['pack']}-first.webp" width="720" height="720" alt="" loading="lazy" decoding="async"><img class="lp-win-last" src="/lp/{w['pack']}-last.webp" width="720" height="720" alt="" loading="lazy" decoding="async"></div>
  <div class="lp-win-say"><p>{escape(w['say'])}</p><p><b>{escape(w['keep'])}</b></p><small>{escape(w['small'])}</small></div>
</div></section>
"""


def by_model(code):
    """Assembly is priced by the model (menu rule): until a photo of the box label its price is a "from". A11 is taking the boxes out, a firm price."""
    return bool(re.fullmatch(r"A\d+[a-z]*", code)) and code != "A11"


def ads_tile(x):
    """A picture that puts a thing on the list; its counter appears once it is there. The numbers live in inputs of the price builder:
    "of" = one input per size of the thing, "first" + "extra" = one price for the first "free" pieces and another for each next one,
    "from" = the price depends on the model, so the sum says "from", "covers" = a package that does the work of those tiles (either one replaces the other),
    "clears" = those tiles go off when the package is taken, but more of them can be added after."""
    def amount(v):
        return fill(v).lstrip("$").replace(",", "")
    def num(it, more=""):
        return (f'<input class="ask-raw" type="number" min="0" max="20" value="0" data-u="{amount(it[1])}" data-code="{it[2]}" data-label="{escape(it[0])}" aria-label="{escape(it[0])}"{" data-from" if x.get("from") or by_model(it[2]) else ""}{more}>')
    raw = "".join(num(it, f' data-piece="{x["piece"]}"' if x.get("piece") else "") for it in x.get("of", []))
    if x.get("first"):
        n, v, c = x["first"]
        raw = f'<input class="ask-raw" type="checkbox" data-p="{amount(v)}" data-code="{c}" data-label="{escape(n)}" aria-label="{escape(n)}" data-first>' + (num(x["extra"], " data-extra") if x.get("extra") else "")
    if x.get("other"):
        raw = f'<input class="ask-raw" type="checkbox" data-p="0" data-code="" data-label="{escape(x["other"])}" aria-label="{escape(x["other"])}" data-first>'
    one = "" if x.get("of") or x.get("extra") else " data-one"
    pic = f'<img src="/lp/{x["img"]}.webp" width="480" height="320" alt="" loading="lazy" decoding="async">' if x.get("img") else '<i class="ask-q" aria-hidden="true">?</i>'
    sub = f'<small>{escape(x["p"])}</small>' if x.get("p") else ""
    tag = f'<em>{escape(x["tag"])}</em>' if x.get("tag") else ""
    count = "" if one else (f'<span class="ask-n"><button type="button" data-less aria-label="One less: {escape(x["t"])}">&minus;</button><b data-n>0</b>'
                            f'<button type="button" data-plus aria-label="One more: {escape(x["t"])}">+</button></span>')
    return (f'<div class="ask-tile ask-pick{" wide row" if x.get("row") else "" if x.get("img") else " half" if x.get("half") else " wide"}" data-tile="{x["k"]}" data-free="{x.get("free", 1)}"{f' data-name="{escape(x["name"])}"' if x.get("name") else ""}{f' data-covers="{" ".join(x["covers"])}"' if x.get("covers") else ""}{f' data-clears="{" ".join(x["clears"])}"' if x.get("clears") else ""}{one}>'
            f'<button type="button" class="ask-add" data-add aria-pressed="false">{pic}<span><b>{escape(x["t"])}</b>{sub}{tag}</span></button>{count}{raw}</div>')


def ads_sizes(groups):
    """The size of a thing that is on the list: moves its count to the input of that size."""
    return "".join(f'<div class="ask-sizes" data-for="{k}" role="radiogroup" aria-label="{escape(h)}"><p>{escape(h)}</p>'
                   + "".join(f'<label class="ask-chip"><input type="radio" name="size-{k}" value="{i}"><span>{escape(n)}</span><em data-of="{i}"></em></label>' for i, n in enumerate(names))
                   + "</div>" for k, h, names in groups)


def ads_steps(t, a, name):
    """One question at a time on one picture of the wall: the answers draw on it and move the one price; the request is the last tap.
    Every tile is a label around an input of the price builder, so app.js still adds up the sum."""
    v = a["steps"]
    def tile(kind, group, label, price, code, h, p, tag, img, on):
        second = price == "second"
        num = "" if second else f' data-p="{fill(price).lstrip("$")}"'
        pic = f'<img src="/lp/{img}.webp" width="480" height="360" alt="" loading="lazy" decoding="async">' if img else '<i class="ask-q" aria-hidden="true">?</i>'
        moves = " data-moves" if code == "W1b" else " data-still" if code == "W1d" else " data-metal" if code == "W1a" else ""
        small = still_why("small", STILL_WHY, usual=p) if code == "W1d" else f"<small>{escape(p)}</small>" if p else ""
        return (f'<label class="ask-tile{"" if img else " wide"}"><input type="{kind}" name="{group}"{num}{" data-second" if second else ""}{" data-from" if by_model(code) else ""}{moves} data-code="{code}" data-label="{escape(label)}"{" checked" if on else ""}>'
                f'{pic}<span><b>{escape(h)}</b>{small}<em>{escape(tag)}</em></span></label>')
    P = TV_P
    is_tv = a["slug"] == "tv-mounting"
    size = ""
    if is_tv:
        size = (f'<fieldset class="ask-size"><legend>{escape(v["size_h"])}</legend>'
                f'<label class="opt"><input type="radio" name="size" data-core data-p="{P["base"]}" data-code="W1" data-label="Up to 55 in" checked><span>Up to 55 in</span><b>${P["base"]}</b></label>'
                f'<label class="opt"><input type="radio" name="size" data-core data-p="{P["mid"]}" data-code="W1L" data-label="56 to 65 in"><span>56 to 65 in</span><b>${P["mid"]}</b></label>'
                f'<label class="opt"><input type="radio" name="size" data-core data-p="{P["big"]}" data-code="W2" data-label="66 to 85 in"><span>66 to 85 in</span><b>${P["big"]}</b></label></fieldset>')
    steps = ""
    for i, q in enumerate(v["q"], 1):
        many = q.get("many")
        note = f'<p class="ask-note">{escape(q["note"])}</p>' if q.get("note") else ""
        if any(not isinstance(x, dict) and x[4] == "W1b" for x in q.get("tiles", ())):
            note += f'<p class="ask-note" data-photo-only hidden>{escape(METAL_ARM)}</p>'
        go = (f'<button type="button" class="btn btn-accent btn-wide" data-next data-none="{escape(many[0])}" data-some="{escape(many[1])}">{escape(many[0])}</button>' if many
              else f'<button type="button" class="btn btn-accent btn-wide" data-next>{escape(q["go"])}</button>' if q.get("go")
              else '<button type="button" class="ask-keys" data-next>Next</button>')
        tiles = ads_sizes(q["sizes"]) if q.get("sizes") else f'<div class="ask-tiles">{"".join(ads_tile(x) if isinstance(x, dict) else tile(*x) for x in q["tiles"])}</div>'
        steps += (f'<fieldset data-step="{i}" data-id="{q["id"]}"{" class=" + chr(34) + "on" + chr(34) if i == 1 else ""}><legend tabindex="-1">{escape(q["h"])}</legend>'
                  f'{tiles}{note}{go}</fieldset>')
    cities = (f'<option value="" disabled hidden selected>{escape(t["f_pick"])}</option>'
              + "".join(f'<optgroup label="{escape(county)}">' + "".join(f"<option>{escape(n)}</option>" for n in cs) + "</optgroup>" for county, cs in COUNTIES)
              + f"<option>{escape(t['f_other'])}</option>")
    known = {n for _, cs in COUNTIES for n in cs}
    assert set(v["cities"]) <= known, v["cities"]
    def chips(names, sel):
        return "".join(f'<button type="button" class="ask-chip" data-set="{sel}" data-value="{escape(n)}" aria-pressed="false">{escape(n)}</button>' for n in names)
    whens = f'<option value="" disabled hidden selected>{escape(t["f_pick"])}</option>' + "".join(f"<option>{escape(n)}</option>" for n in t["f_when_opts"])
    n = len(v["q"])
    form = f"""<form id="qform" data-clarity-mask="True" {form_data(t)} data-more="{escape(a['more'])}" data-more-url="/">
      <select name="service" hidden aria-hidden="true" tabindex="-1"><option data-key="{a['service']}" selected>{escape(name)}</option></select>
      <textarea name="details" hidden aria-hidden="true" tabindex="-1"></textarea>
      <div data-step="{n + 1}" data-id="city" role="group" aria-labelledby="ask-city"><h3 id="ask-city" tabindex="-1">{escape(v['city_h'])}</h3>
        <div class="ask-chips">{chips(v['cities'], 'city')}<button type="button" class="ask-chip" data-other aria-expanded="false">{escape(v['city_more'])}</button></div>
        <label class="ask-field" data-more-city>{t['f_city']}<select name="city" required>{cities}</select></label></div>
      <div data-step="{n + 2}" data-id="when" role="group" aria-labelledby="ask-when"><h3 id="ask-when" tabindex="-1">{escape(v['when_h'])}</h3>
        <div class="ask-chips">{chips(t['f_when_opts'], 'when')}</div>
        <label class="ask-field ask-plain">{t['f_when']}<select name="when" required>{whens}</select></label>
        <p class="ask-note">{escape(v['when_note'])}</p></div>
      <div data-step="{n + 3}" data-id="phone" role="group" aria-labelledby="ask-phone"><h3 id="ask-phone" tabindex="-1">{escape(v['phone_h'])}</h3>
        <p class="ask-sum"><span data-sum></span> <button type="button" data-goto="1">{escape(v['change'])}</button></p>
        <label class="ask-field">{escape(t['f_phone'])}<input name="phone" type="tel" inputmode="tel" maxlength="20" autocomplete="tel" required></label>
        <label class="ask-field">{t['f_name']} (optional)<input name="name" maxlength="60" autocomplete="given-name"></label>
        <details class="ask-more"><summary data-note-h="{escape(v['note_h'])}" data-other-h="{escape(v.get('other_h', ''))}">{escape(v['note_h'])}</summary><textarea data-note rows="3" maxlength="400" aria-label="{escape(v['note_h'])}"></textarea></details>
        <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
        <label class="optin"><input type="checkbox" name="optin" value="yes"><span>{escape(t['optin'])} <a href="/privacy/">{escape(t['pp'])}</a> · <a href="/terms/">{escape(t['terms'])}</a></span></label>
        <div class="ts" data-ts></div>
        <button class="btn btn-accent btn-wide" type="submit">{escape(v['send'])}</button>
        <p class="hint">{escape(v['after'])} {escape(t["f_photo"].replace("[PH]", SITE["phone_display"]))}</p></div>
    </form>"""
    wall = f"""<div class="ask-wall"><div class="lp-pic" data-wall>
      <img class="lp-room" src="/lp/{a['hero']}-800.webp" width="1600" height="1067" alt="{escape(a['hero_alt'])}" loading="lazy" decoding="async">
      <i class="w-studs" aria-hidden="true"></i><i class="w-stone" aria-hidden="true"></i><i class="w-cord" aria-hidden="true"></i><i class="w-bar" aria-hidden="true"></i>
      <div class="lp-tv" aria-hidden="true"><img src="/lp/screen-640.webp" width="640" height="360" alt="" loading="lazy" decoding="async"></div>
      <p class="w-tags" aria-hidden="true"><span data-tag="old">Old TV down</span><span data-tag="second">+ second TV</span><span data-tag="stand">Stand built</span></p>
      <output class="w-price" data-price aria-live="polite">$[W1]</output></div>
      <div class="ask-inch"><button type="button" data-inch-step="-1" aria-label="Smaller TV">&minus;</button><b data-ask-inch>55&Prime; TV</b><button type="button" data-inch-step="1" aria-label="Bigger TV">+</button></div></div>"""
    calc = f'data-off="{P["second_off"]}" data-msg="TV mounting, picked on the ad page:" data-min="0"'
    total = "$[W1]"
    if not is_tv:   # no wall to draw on: the picked things gather in a small bag that stays in sight
        say = v["say"]
        wall = f"""<div class="ask-wall ask-bag" data-wall><img class="lp-room" src="/lp/{a['hero']}-800.webp" width="1600" height="1067" alt="" loading="lazy" decoding="async"><ul data-bag aria-hidden="true"></ul>
      <output class="w-price" data-price data-from="{escape(v['from'])}" aria-live="polite">{escape(v['from'])}</output>
      <p data-say data-empty="{escape(say['empty'])}" data-floor="{escape(say['min'])}" data-more="{escape(say['more'])}" data-five="{escape(say.get('five', ''))}" data-photo="{escape(say['other'])}">{escape(say['empty'])}</p></div>"""
        volume = f' data-volume="{escape(LANDINGS["furniture-assembly"]["en"]["volume"])}"' if a["service"] == "furniture-assembly" or v.get("volume") else ""
        calc = f'data-off="0" data-msg="{escape(v["msg"])}" data-min="{fill(v["min"]).lstrip("$")}"{volume}'
        size = '<p data-volume hidden></p>' if volume else ""
        total = "$0"
    return f"""<script>document.documentElement.classList.add("ask-on")</script>
<section class="lp-ask" id="quote" data-ask="{a['slug']}" data-hero="/lp/{a['hero']}-800.webp"><div class="wrap">
  <h2>{escape(v['ask_h'])}</h2>
  <div class="ask-in">{wall}
  <div class="ask-body">
    <div class="ask-nav"><button type="button" data-back hidden>{escape(v['back'])}</button><ol aria-hidden="true">{"<li></li>" * (n + 3)}</ol><button type="button" data-skip>{escape(v['skip'])}</button></div>
    <form class="calc" data-calc {calc} data-total-label="Price shown" data-service="{escape(name)}">{size}{steps}<output data-total hidden>{total}</output></form>
    {form}
    <p class="ask-talk">{escape(v['talk'])} <a href="tel:{SITE['phone_e164']}" data-ev="call">Call {SITE['phone_display']}</a></p>
  </div></div>
</div></section>
"""


HOW_PACKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lp_how.json"), encoding="utf-8"))   # sizes of the frames in static/lp/how-N.bin


def ads_how(v):
    """How we work: three walnut boards. Their brass numbers land as the page scrolls (the same frames-in-one-file as ads_window),
    and the first step already works: photos.js puts its button there, the photos travel with the request. A text message stays as the second way."""
    act = (f'<div class="how-act" data-photos></div>'
           f'<a class="how-link how-text" href="{sms_href(quote(v["sms"]))}" data-ev="sms">Or text it to {SITE["phone_display"]}</a>')
    chat = f'<div class="how-chat"><p>{escape(v["chat"][0])}</p><p>{escape(v["chat"][1])}</p></div>'
    get = f'<a class="how-link" href="#quote">{escape(v["taps"])}{icon("right")}</a>'
    cards = "".join(f"""<li><div class="how-pic" data-name="lp_how{i}" data-win="/lp/how-{i}.bin?v={LP_V}" data-sizes="{' '.join(map(str, HOW_PACKS[i - 1]))}" role="img" aria-label="Step {i}">
      <img src="/lp/how-{i}-last.webp" width="640" height="480" alt="" loading="lazy" decoding="async"></div>
      <div class="how-say"><b>{escape(h)}</b><span>{escape(p)}</span>{[act, chat, get][i - 1]}</div></li>""" for i, (h, p) in enumerate(v["how"], 1))
    return f'<section class="lp-how" id="how"><div class="wrap"><h2>{escape(v["how_h"])}</h2><ol>{cards}</ol></div></section>'


def ads_sets(v):
    """Ready sets of work: the wall or the room is put together in the picture, a tap takes one piece off,
    and the button puts the set into the price builder below (lp.js). Prices are the menu lines; "fixed" is a package of the menu."""
    def price(x):
        return fill(x).lstrip("$")
    def card(c):
        fixed, rows, total, pieces, built, anyfrom = c.get("fixed"), "", 0, 0, 0, ""
        for x in c["items"]:
            if fixed:
                rows += f'<li><span class="set-row"><i></i><b>{escape(x["t"])}</b></span></li>'
                continue
            n = x.get("n", 1)
            # "v" as a list: the first window has one price, the next ones another; "lump": one price for all of them.
            lump = isinstance(x.get("v"), list) or x.get("lump")
            one = TV_P["base"] if x.get("core") else sum(int(price(c).replace(",", "")) for c in (x["v"] if isinstance(x["v"], list) else [x["v"]]))
            starts = "from " if x.get("from") or any(by_model(c.strip("$[]")) for c in (x["v"] if isinstance(x.get("v"), list) else [x.get("v", "")])) else ""
            anyfrom = anyfrom or starts
            cost = one if lump else one * n
            total += cost
            if x.get("piece"):
                pieces += n
                built += one * n
            attrs = "".join(f' data-{k}="{escape(str(x[k]))}"' for k in ("label", "for", "n", "k", "piece", "show") if k in x)
            attrs += (" data-lump" if lump else "") + (" data-from" if starts else "")
            tag = "span" if x.get("core") else "button"
            more = " data-tv" if x.get("core") else ' type="button" aria-pressed="true"'
            rows += f'<li><{tag} class="set-row" data-item data-p="{one}"{attrs}{more}><i></i><b>{escape(x["t"])}</b><em>{starts}${cost:,}</em></{tag}></li>'
        off = round(built * (10 if pieces >= 5 else 5 if pieces >= 3 else 0) / 100)
        total = int(price(fixed["v"]).replace(",", "")) if fixed else total - off
        if c.get("wall"):
            pic = (f'<div class="set-pic set-wall" role="img" aria-label="{escape(c["wall"])}">'
                   + "".join(f'<img{f" data-layer={k}" if k else ""} src="/lp/set-{n}.webp" width="960" height="800" alt="" loading="lazy" decoding="async">' if n else f'<span data-layer="{k}"></span>'
                             for k, n in (("", "wall"), ("stand", "stand"), ("tv", "tv"), ("bar", "bar"), ("cord", ""), ("boxes", "boxes"))) + "</div>")
        else:
            pic = f'<div class="set-pic"><img src="/lp/{c["img"]}.webp" width="960" height="720" alt="{escape(c["alt"])}" loading="lazy" decoding="async"></div>'
        fix = f' data-fixed="{fixed["for"]}"' if fixed else ""
        save = '<p class="set-save" data-save hidden></p>' if not fixed else ""   # the words come from lp.js
        return (f'<article class="set" data-set-id="{c["id"]}" data-name="{escape(c["name"])}"{fix}>{pic}<div class="set-say"><h3>{escape(c["name"])}</h3><output class="w-price" data-set-total aria-live="polite">{anyfrom}${total:,}</output>'
                f'<ul>{rows}</ul>{save}<button type="button" class="btn btn-accent btn-wide" data-take data-all="{escape(c["go"][0])}" data-some="{escape(c["go"][1])}" data-done="{escape(c["done"])}">{escape(c["go"][0])}</button></div></article>')
    z = v["sets"]
    return (f'<section class="lp-sets" id="sets"><div class="wrap"><h2>{escape(z["h"])}</h2><p class="sub">{escape(z["p"])}</p>'
            f'<div class="sets n{len(z["cards"])}">{"".join(card(c) for c in z["cards"])}</div><p class="ask-note">{escape(z["note"])}</p></div></section>\n')


def ads_looks(v):
    """Rooms to look at: stock pictures, and the page says so next to them."""
    figs = "".join(f'<figure><img src="/lp/{n}-800.webp" width="{w}" height="{h}" alt="{escape(alt)}" loading="lazy" decoding="async"><figcaption>{escape(cap)}</figcaption></figure>'
                   for n, cap, alt, w, h in v["looks"])
    return (f'<section class="lp-looks"><div class="wrap"><h2>{escape(v["looks_h"])}</h2><p class="sub">{escape(v["looks_p"])}</p><div class="looks">{figs}</div>'
            f'<a class="btn btn-accent" href="#quote" data-bar>Get my price</a></div></section>')


def ads_page(a):
    t, path = T["en"], ads_url(a["slug"])
    s = SVC_BY_SLUG.get(a["service"])
    L = LANDINGS[s["slug"]]["en"] if s else None
    name = s["en"]["name"] if s else a["service"]
    html = head(t, a["title"], a["desc"], path, {l: path for l in LANGS})
    html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html[:html.index('<div class="rvbar">')])
    html = html.replace("</head>", f'<meta name="robots" content="noindex">\n<link rel="stylesheet" href="/lp.css?v={LP_V}">\n</head>', 1)
    call = f'href="tel:{SITE["phone_e164"]}" data-ev="call"'
    v = a.get("steps")   # the version of one question at a time; without "steps" in ads_pages.json the page is the earlier one
    rev = s["slug"] if s else a.get("reviews", "small-repairs")
    reviews = REVIEW_PICKS[rev]
    quote_one = next(q for q, n, _ in REVIEWS if n == reviews[0])
    points = "".join(f"<li>{escape(x)}</li>" for x in a.get("points", []))
    if v:
        dont, faq = (s["en"].get("dont", []), s["en"]["faq"]) if s else (a["dont"], a["faq"])
    elif s:
        build = price_builder(t, s, s["en"], L)
        calc = sec(escape(L["calc_h"]), build, escape(L["calc_p"]), sid="calc")
        steps, promise, dont, faq = L["steps"], (L["g_h"], L["g_p"]), s["en"].get("dont", []), s["en"]["faq"]
    else:
        build = ads_builder(a)
        calc = sec(escape(a["calc_h"]), build, escape(a["prices_p"]), sid="calc")
        steps, promise, dont, faq = t["how"], (t["guarantee_h"], t["guarantee_p"]), a["dont"], a["faq"]
    if not v:
        film = service_film(SVC_BY_SLUG[a["film"]], "en")
        ask = calc + ads_form(t, a, name)
        middle = ask + film if a.get("film_last") else film + ask
        how = "".join(f"<li><b>{escape(x)}</b><span>{escape(y)}</span></li>" for x, y in steps)
    no = sec(escape(t["excludes"]), '<ul class="crosses">' + "".join(f"<li>{escape(x)}</li>" for x in dont) + "</ul>") if dont else ""
    own = "".join(f'<figure><img src="/work/{n}-640.jpg" srcset="/work/{n}-640.jpg 640w, /work/{n}-1200.jpg 1200w" sizes="(min-width:900px) 30vw, 92vw" width="1200" height="900" '
                  f'loading="lazy" decoding="async" alt="{escape(cap)}"><figcaption>{escape(cap)}</figcaption></figure>' for n, cap in a.get("own", []))
    facts = (f'<ul class="ticks">{points}</ul>\n    <figure class="lp-rv"><blockquote>“{escape(quote_one)}”</blockquote><figcaption>{escape(reviews[0])} · Thumbtack</figcaption></figure>'
             if not v else f'<a class="lp-taps" href="#window">{escape(v["taps"])}{icon("right")}</a>')
    core = (ads_window(v["win"]) + (ads_sets(v) if v.get("sets") else "") + ads_steps(t, a, name)) if v else f"{ads_picks(a, build)}\n{middle}"
    band = "" if v else (f"""<section class="lp-band"><img src="/lp/{a['band']}-800.webp" srcset="/lp/{a['band']}-800.webp 800w, /lp/{a['band']}-1600.webp 1600w" sizes="(max-width:899px) 178vw, 100vw" width="1600" height="900" alt="" loading="lazy" decoding="async">"""
                         f"""<div class="wrap"><h2>{escape(promise[0].replace('-', chr(0x2011)))}</h2><p>{escape(promise[1])}</p></div></section>""")
    how_sec = "" if v else sec(escape(t["how_h"]), f'<ol class="how">{how}</ol>')
    own_sec = sec("From our own jobs", f'<div class="lp-own">{own}</div>')
    revs = reviews_sec("en", rev, slice(0 if v else 1, None))
    below = ads_how(v) + "\n" + ads_looks(v) + "\n" + revs if v else how_sec + "\n" + own_sec + "\n" + revs
    return html + f"""<header class="top"><div class="wrap top-in">
  <span class="logo">{logo()}</span>
  <a class="btn btn-sm btn-light lp-tel" {call}>{icon("phone")}{SITE['phone_display']}</a>
</div></header>
<main id="main" class="lp">
<section class="hero lp-hero">
  {ads_hero(a)}
  <div class="lp-say">
    <h1>{escape(a['h1'])}</h1>
    <p class="lead">{escape((v or a)['lead'])}</p>
    <div class="cta"><a class="btn btn-accent" href="#quote">Get my price{icon("right")}</a><a class="btn btn-light" {call}>{icon("phone")}Call us</a></div>
    <p class="lp-where">{escape(ADS_CITIES)}</p>
    {facts}
  </div>
</section>
{core}
{band}
{below}
{no}
{faq_html(t, faq)}
</main>
<footer class="foot"><div class="wrap">
  <div class="row"><span class="logo">{logo()}</span><span class="place">{escape(t['footer_area'])}</span><a {call}>{SITE['phone_display']}</a><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a></div>
  <div class="row"><span>{escape(SITE['hours_en'])}</span><a class="push" href="/privacy/">{escape(t['pp'])}</a><a href="/terms/">{escape(t['terms'])}</a></div>
  <p class="fine">{escape(t['fine'])} Room photos are stock pictures, except where we say the job is ours.</p>
</div></footer>
<div class="sticky" data-sticky><a class="btn btn-accent" href="#quote" data-bar>Get my price</a><a class="btn btn-light" {call}>Call</a></div>
<script src="/app.js?v={ASSET_V}" defer></script>
<script src="/lp.js?v={LP_V}" defer></script>
</body>
</html>
"""


# Price card on the first screen of a service page that has no price builder. Every number is also in that service's "answer".
RATE_T = {"en": ("Flat prices", "included", "from "), "ru": ("Цены", "входит", "от "), "uk": ("Ціни", "входить", "від "), "es": ("Precios fijos", "incluido", "desde ")}
RATES = {
    "heavy-lifting": {
        "rows": [(P["L1"], {"en": "Two of us, up to 2 hours", "ru": "Вдвоём, до 2 часов", "uk": "Удвох, до 2 годин", "es": "Los dos, hasta 2 horas"}),
                 (P["L1h3"], {"en": "Up to 3 hours", "ru": "До 3 часов", "uk": "До 3 годин", "es": "Hasta 3 horas"}),
                 (P["L1h4"], {"en": "Up to 4 hours", "ru": "До 4 часов", "uk": "До 4 годин", "es": "Hasta 4 horas"})],
        "note": {"en": "Inside your home and building. We don't load trucks.", "ru": "Внутри дома и здания. Траки не грузим.",
                 "uk": "Усередині дому та будівлі. Траки не вантажимо.", "es": "Dentro de su casa y su edificio. No cargamos camiones."},
    },
    "closets": {
        "rows": [(("from", P["W9"]), {"en": "Wall-hung system, by photo", "ru": "Навесная система, по фото", "uk": "Навісна система, за фото", "es": "Sistema colgado en la pared, por foto"}),
                 (("from", P["A4"]), {"en": "PAX or similar, per section", "ru": "PAX или похожий шкаф, за секцию", "uk": "PAX або схожа шафа, за секцію", "es": "PAX o similar, por sección"}),
                 (None, {"en": "Parts counted, shelves load-tested", "ru": "Пересчёт деталей и проверка нагрузкой", "uk": "Перерахунок деталей і перевірка навантаженням", "es": "Conteo de piezas y prueba de carga"})],
        "note": {"en": "Installation only. You buy the system in your own name.", "ru": "Только установка. Систему вы покупаете на своё имя.",
                 "uk": "Лише встановлення. Систему ви купуєте на своє ім'я.", "es": "Solo instalación. Usted compra el sistema a su nombre."},
    },
    "small-repairs": {
        "rows": [(P["R1"], {"en": "First small fix", "ru": "Первая мелкая починка", "uk": "Перший дрібний ремонт", "es": "Primer arreglo pequeño"}),
                 (P["R1x"], {"en": "Each extra fix", "ru": "Каждая следующая", "uk": "Кожен наступний", "es": "Cada arreglo adicional"}),
                 (P["R3"], {"en": "Drywall patch", "ru": "Заделка гипсокартона", "uk": "Латка гіпсокартону", "es": "Parche de drywall"}),
                 (P["R4"], {"en": "Tub re-caulked", "ru": "Новый герметик у ванны", "uk": "Новий герметик біля ванни", "es": "Sellado nuevo de la tina"})],
        "note": {"en": f"Visit minimum ${VM}.", "ru": f"Минимальный выезд ${VM}.", "uk": f"Мінімальний виїзд ${VM}.", "es": f"Visita mínima ${VM}."},
    },
    "home-setup": {
        "rows": [(("from", P["H3"]), {"en": "Open or close, two of us, 1.5 hours", "ru": "Открыть или закрыть квартиру, вдвоём, 1,5 часа", "uk": "Відкрити або закрити квартиру, удвох, 1,5 години", "es": "Abrir o cerrar la unidad, los dos, 1.5 horas"}),
                 (None, {"en": "AC filter and smoke-detector batteries changed", "ru": "Замена фильтра кондиционера и батареек датчиков дыма", "uk": "Заміна фільтра кондиціонера та батарейок датчиків диму", "es": "Cambio del filtro del aire y de las pilas de los detectores"}),
                 (None, {"en": "Photo report", "ru": "Фотоотчёт", "uk": "Фотозвіт", "es": "Informe con fotos"}),
                 (("from", P["H2"]), {"en": "Your storm panels up or down, by photo", "ru": "Поставить или снять ваши штормовые панели, по фото", "uk": "Поставити або зняти ваші штормові панелі, за фото", "es": "Poner o quitar sus paneles contra tormentas, por foto"})],
        "note": {"en": "Extra time is hourly, and we tell you before going over.", "ru": "Дальше почасово, предупредим заранее.",
                 "uk": "Далі погодинно, попередимо заздалегідь.", "es": "El tiempo extra es por hora y avisamos antes."},
    },
}


def rate_card(lang, s):
    r = RATES.get(s["slug"])
    if not r:
        return ""
    title, incl, frm = RATE_T[lang]
    def val(v):
        if v is None:
            return f"<i>{incl}</i>"
        if isinstance(v, tuple):  # ("from", dollars)
            return f"<b><small>{frm}</small>${v[1]:,}</b>"
        return f"<b>${v}</b>"
    for v, _ in r["rows"]:
        if v is not None:
            n = f"${v[1] if isinstance(v, tuple) else v:,}"
            assert n in fill(s[lang]["answer"]), (s["slug"], lang, n)
    rows = "".join(f"<li><span>{escape(lab[lang])}</span>{val(v)}</li>" for v, lab in r["rows"])
    return (f'<aside class="rate"><h2>{icon(s["icon"])}{escape(title)}</h2><ul>{rows}</ul>'
            f'<p>{escape(r["note"][lang])}</p></aside>')


# The closets page is a guide first: what a budget buys, which system, how to measure. Store prices, not ours: see "checked".
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "closets_guide.json"), encoding="utf-8") as _f:
    CLOSETS_GUIDE = json.load(_f)


def closets_guide(lang):
    """Two parts: budgets and systems before "What's included", the measuring steps (folded) before the questions."""
    g = CLOSETS_GUIDE[lang]
    def tiers(rows):
        return '<ul class="tiers">' + "".join(f"<li><b>{escape(a)}</b><div><h3>{escape(h)}</h3><p>{escape(p)}</p></div></li>" for a, h, p in rows) + "</ul>"
    steps = "".join(f"<li>{escape(x)}</li>" for x in g["measure"])
    return (sec(escape(g["budget_h"]), tiers(g["budget"]), escape(g["checked"]))
            + sec(escape(g["systems_h"]), tiers(g["systems"]) + f'<p class="hint">{escape(g["names"])}</p>', escape(g["systems_p"])),
            sec(escape(g["measure_h"]), f'<div class="faq"><details><summary>{escape(g["measure_open"])}</summary><ol class="steps">{steps}</ol></details></div>', escape(g["measure_p"])))


# Hanging what the client already owns: the same menu codes as any picture on a wall, labor only.
HANG = {
    "en": {"h": "We hang what you already bought",
           "p": "Pictures, mirrors, canvases, photo sets. Photo tiles like Mixtiles came down? We put the whole set back, level.",
           "rows": [("$[W4]", "Up to 5 pieces", "Small or medium, on one wall."), ("$[W4B]", "6 to 10 pieces", "Small or medium, on one wall."),
                    ("+ $[W3S]", "Each piece after 10", "Up to 24 inches. From 24 to 48 inches it is $[W3M]. Larger ones start at $[W3L], priced from a photo.")],
           "do": ["Layout agreed with you before the first piece goes up", "Laser marking, hanging and a level check", "The wall cleaned where the old tiles let go"],
           "note": "New strips, magnets and special hooks are yours; we tell you which to get. We do not repaint the wall. No one can promise how long a sticky strip will hold, so where the piece allows it we suggest hooks and screws.",
           "ask": "Send a photo of the wall and of the back of one piece, how many there are and their size."},
    "ru": {"h": "Повесим то, что вы уже купили",
           "p": "Картины, зеркала, холсты, наборы фото. Отвалились фотоплитки вроде Mixtiles? Вернём весь набор на стену, ровно.",
           "rows": [("$[W4]", "До 5 предметов", "Маленькие или средние, на одной стене."), ("$[W4B]", "От 6 до 10 предметов", "Маленькие или средние, на одной стене."),
                    ("+ $[W3S]", "Каждый предмет после 10", "До 60 см. От 60 до 120 см: $[W3M]. Крупнее: от $[W3L], цена по фото.")],
           "do": ["Раскладку согласуем с вами до первого предмета", "Разметка лазером, навеска и проверка по уровню", "Очистим стену там, где отвалились старые плитки"],
           "note": "Новые липучки, магниты и особые крючки ваши, подскажем какие. Стену не перекрашиваем. Сколько продержится липучка, не может обещать никто, поэтому там, где можно, советуем крючки и шурупы.",
           "ask": "Пришлите фото стены и обратной стороны одного предмета, количество и размер."},
    "uk": {"h": "Повісимо те, що ви вже купили",
           "p": "Картини, дзеркала, полотна, набори фото. Відпали фотоплитки на кшталт Mixtiles? Повернемо весь набір на стіну, рівно.",
           "rows": [("$[W4]", "До 5 предметів", "Малі або середні, на одній стіні."), ("$[W4B]", "Від 6 до 10 предметів", "Малі або середні, на одній стіні."),
                    ("+ $[W3S]", "Кожен предмет після 10", "До 60 см. Від 60 до 120 см: $[W3M]. Більші: від $[W3L], ціна за фото.")],
           "do": ["Розкладку узгодимо з вами до першого предмета", "Розмітка лазером, навішування і перевірка за рівнем", "Очистимо стіну там, де відпали старі плитки"],
           "note": "Нові липучки, магніти та особливі гачки ваші, підкажемо які. Стіну не перефарбовуємо. Скільки протримається липучка, не може обіцяти ніхто, тому там, де можна, радимо гачки та шурупи.",
           "ask": "Надішліть фото стіни та зворотного боку одного предмета, кількість і розмір."},
    "es": {"h": "Colgamos lo que ya compró",
           "p": "Cuadros, espejos, lienzos, juegos de fotos. ¿Se cayeron las fotos adhesivas tipo Mixtiles? Volvemos a poner todo el juego, a nivel.",
           "rows": [("$[W4]", "Hasta 5 piezas", "Pequeñas o medianas, en una pared."), ("$[W4B]", "De 6 a 10 piezas", "Pequeñas o medianas, en una pared."),
                    ("+ $[W3S]", "Cada pieza después de 10", "Hasta 24 pulgadas (61 cm). De 24 a 48 pulgadas (61 a 122 cm): $[W3M]. Las más grandes, desde $[W3L], con precio por foto.")],
           "do": ["Acordamos la distribución con usted antes de la primera pieza", "Marcado con láser, colgado y revisión del nivel", "Limpiamos la pared donde se despegaron las fotos"],
           "note": "Las tiras nuevas, los imanes y los ganchos especiales son suyos; le decimos cuáles comprar. No repintamos la pared. Nadie puede prometer cuánto aguanta una tira adhesiva, así que, donde la pieza lo permite, sugerimos ganchos y tornillos.",
           "ask": "Envíe una foto de la pared y del reverso de una pieza, cuántas son y su tamaño."},
}


def hang_sec(lang):
    h = HANG[lang]
    rows = "".join(f"<li><b>{fill(a)}</b><div><h3>{escape(n)}</h3><p>{escape(fill(x))}</p></div></li>" for a, n, x in h["rows"])
    do = "".join(f"<li>{escape(x)}</li>" for x in h["do"])
    return sec(escape(h["h"]), f'<ul class="tiers">{rows}</ul><ul class="ticks">{do}</ul><p class="hint">{escape(h["note"])}</p>',
               escape(h["p"] + " " + h["ask"]), sid="hang")


# Prices of everything else we put on a wall, on the TV page: the answers about shelves and curtain rods lead here.
WALLS = {
    "en": {"h": "Shelves, curtains and mirrors: the prices", "p": "Same visit, same two people. We hang on drywall and on concrete.",
           "rows": [("$[W6]", "Up to 2 floating shelves", "Each extra shelf is $[W6x]. Metal studs in the wall add $[METALSHELF]."),
                    ("$[W5]", "Curtain rod with the curtains hung", "First window. Each extra window is $[W5x]. A rod over 8 feet or over a sliding door: $[W5L]."),
                    ("$[W7]", "Blinds or a shade", "First window. Each extra window is $[W7x]. With a battery motor: $[W7m], then $[W7mx]."),
                    ("$[W3M]", "Mirror or picture, 24 to 48 inches", "Larger ones start at $[W3L], priced from a photo. Up to 5 small or medium pieces on one wall: $[W4].")],
           "note": "The smallest visit is $[MIN], so it pays to put several things on one list. The shelves, rods and blinds themselves are not in the price. Work above 8 feet adds $[LADDER] once per visit."},
    "ru": {"h": "Полки, шторы и зеркала: цены", "p": "Тот же приезд, те же двое мастеров. Вешаем и на гипсокартон, и на бетон.",
           "rows": [("$[W6]", "До двух парящих полок", "Каждая следующая: $[W6x]. Стена на металлических стойках: +$[METALSHELF]."),
                    ("$[W5]", "Карниз, шторы сразу повесим", "Первое окно. Каждое следующее: $[W5x]. Карниз длиннее 2,4 м или над раздвижной дверью: $[W5L]."),
                    ("$[W7]", "Жалюзи или рулонная штора", "Первое окно. Каждое следующее: $[W7x]. С мотором на батарее: $[W7m], дальше по $[W7mx]."),
                    ("$[W3M]", "Зеркало или картина от 60 до 120 см", "Крупнее: от $[W3L], цена по фото. До пяти маленьких или средних предметов на одной стене: $[W4].")],
           "note": "Самый маленький выезд стоит $[MIN], поэтому выгодно собрать несколько дел в один список. Сами полки, карнизы и жалюзи в цену не входят. Работа выше 2,4 м: +$[LADDER] один раз за приезд."},
    "uk": {"h": "Полиці, штори й дзеркала: ціни", "p": "Той самий приїзд, ті самі двоє майстрів. Вішаємо і на гіпсокартон, і на бетон.",
           "rows": [("$[W6]", "До двох плаваючих полиць", "Кожна наступна: $[W6x]. Стіна на металевих стійках: +$[METALSHELF]."),
                    ("$[W5]", "Карниз, штори одразу повісимо", "Перше вікно. Кожне наступне: $[W5x]. Карниз довший за 2,4 м або над розсувними дверима: $[W5L]."),
                    ("$[W7]", "Жалюзі чи рулонна штора", "Перше вікно. Кожне наступне: $[W7x]. З мотором на батареї: $[W7m], далі по $[W7mx]."),
                    ("$[W3M]", "Дзеркало чи картина від 60 до 120 см", "Більші: від $[W3L], ціна за фото. До п'яти малих або середніх предметів на одній стіні: $[W4].")],
           "note": "Найменший виїзд коштує $[MIN], тож вигідно зібрати кілька справ в один список. Самі полиці, карнизи та жалюзі в ціну не входять. Робота вище 2,4 м: +$[LADDER] один раз за приїзд."},
    "es": {"h": "Repisas, cortinas y espejos: los precios", "p": "La misma visita, las mismas dos personas. Colgamos en drywall y en concreto.",
           "rows": [("$[W6]", "Hasta 2 repisas flotantes", "Cada repisa adicional: $[W6x]. Pared con perfiles metálicos: +$[METALSHELF]."),
                    ("$[W5]", "Barra con las cortinas ya colgadas", "Primera ventana. Cada adicional: $[W5x]. Barra de más de 8 pies (2,44 m) o sobre una puerta corrediza: $[W5L]."),
                    ("$[W7]", "Persianas o cortina enrollable", "Primera ventana. Cada adicional: $[W7x]. Con motor a batería: $[W7m], luego $[W7mx]."),
                    ("$[W3M]", "Espejo o cuadro de 24 a 48 pulgadas (61 a 122 cm)", "Los más grandes, desde $[W3L], con precio por foto. Hasta 5 piezas pequeñas o medianas en una pared: $[W4].")],
           "note": "La visita más pequeña cuesta $[MIN], así que conviene juntar varias cosas en una lista. Las repisas, barras y persianas no están incluidas en el precio. El trabajo a más de 8 pies (2,44 m) suma $[LADDER] una vez por visita."},
}


def walls_sec(lang):
    w = WALLS[lang]
    rows = "".join(f"<li><b>{fill(a)}</b><div><h3>{escape(n)}</h3><p>{escape(fill(x))}</p></div></li>" for a, n, x in w["rows"])
    return sec(escape(w["h"]), f'<ul class="tiers">{rows}</ul><p class="hint">{escape(fill(w["note"]))}</p>', escape(w["p"]), sid="walls")


SERVICE_TITLE_AREA = "Miami, Fort Lauderdale, Palm Beach"
SERVICE_CITIES_H = {"en": "{name} by city", "ru": "{name}: по городам", "uk": "{name}: за містами", "es": "{name} por ciudad"}


def service_cities(lang, s, c):
    """Links from a service page to its city pages, which nothing else on the service page reaches."""
    if s["slug"] not in G.CITY_SERVICES:
        return ""
    links = link_list([(G.CS_T[s["slug"]][lang]["h1"].format(c=a["city"]), cs_url(lang, a["slug"], s["slug"])) for a in CS_AREAS], cols=True)
    return sec(escape(SERVICE_CITIES_H[lang].format(name=c["name"])), links, sid="cities")


# Questions only the service page answers; the ad pages keep the first two from SERVICES.
SERVICE_FAQ = _fmt(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "service_faq.json"), encoding="utf-8")))


def service_page(lang, s):
    t = T[lang]
    c = {**s[lang], "faq": s[lang]["faq"] + SERVICE_FAQ[s["slug"]][lang]}
    path, alt = svc_url(lang, s["slug"]), {l: svc_url(l, s["slug"]) for l in LANGS}
    city = SITE["base_city"]
    # The title names the cities people search a service in. The base town stays in the heading and the texts.
    title = f"{c['name']} — {SERVICE_TITLE_AREA} | {SITE['name']}"
    do = "".join(f"<li>{escape(x)}</li>" for x in c["do"])
    dont = "".join(f"<li>{escape(x)}</li>" for x in c.get("dont", []))
    dont_block = f'<h2>{t["excludes"]}</h2><ul class="crosses">{dont}</ul>' if dont else ""
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": c["name"], "description": c["answer"],
              "provider": {"@id": SITE["domain"] + "/#business"},
              "areaServed": [f"{c} County, FL" for c, _ in COUNTIES] + [f"{x}, FL" for x in CITIES],
              "offers": {"@type": "Offer", "price": s["price_from"], "priceCurrency": "USD"}}
    html = head(t, title, c["answer"], path, alt, [svc_ld, faq_ld(c["faq"])])
    land = LANDINGS.get(s["slug"])
    if land:
        body = landing(t, s, c, land[lang])
        cut = body.rindex("</main>")
        return html + body[:cut] + service_cities(lang, s, c) + body[cut:] + footer(t)
    guide, measure = closets_guide(lang) if s["slug"] == "closets" else ("", "")
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{t['home']}#services">{t['back']}</a>
  <div class="rate-grid"><div>
  <h1>{escape(c['name'])} <span class="h1-city">{escape(city)}</span></h1>
  <p class="lead">{escape(c['answer'])}</p>
  <p class="price big">{price_label(s, t)}</p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
  </div>{rate_card(lang, s)}</div>
</div></section>
{service_film(s, lang)}{guide}{sec(t['includes'], f'<ul class="ticks">{do}</ul>' + dont_block + LK.on(_ME, lang, f'/services/{s["slug"]}/', 'do') + LK.on(_ME, lang, f'/services/{s["slug"]}/', 'more'))}
{hang_sec(lang) if s['slug'] == 'small-repairs' else ''}{reviews_sec(lang, s['slug'])}
{measure}{faq_html(t, c['faq'], LK.on(_ME, lang, f'/services/{s["slug"]}/', 'faq'))}
{form(t, service=c['name'])}
{service_cities(lang, s, c)}</main>
"""
    return html + footer(t)


# Nextdoor and Facebook have no link that opens the recommendation form itself, and their apps can land on a search screen.
REVIEW_HINT = {
    "en": {"fb": "On Facebook: open our page, tap More, then Reviews, answer \"Do you recommend Double Duty Crew?\" with Yes and write a few words. A regular post on our page does not count as a review.",
           "nd": "If Nextdoor opens its search, type Double Duty Crew, open our page and tap Recommend."},
    "ru": {"fb": "В Facebook: откройте нашу страницу, нажмите «Ещё» (More), затем «Отзывы» (Reviews), на вопрос «Do you recommend Double Duty Crew?» ответьте «Да» (Yes) и напишите пару слов. Обычный пост на нашей странице отзывом не считается.",
           "nd": "Если Nextdoor откроет поиск, введите Double Duty Crew, откройте нашу страницу и нажмите «Рекомендовать» (Recommend)."},
    "uk": {"fb": "У Facebook: відкрийте нашу сторінку, натисніть «Більше» (More), потім «Відгуки» (Reviews), на запитання «Do you recommend Double Duty Crew?» дайте відповідь «Так» (Yes) і напишіть кілька слів. Звичайний допис на нашій сторінці відгуком не вважається.",
           "nd": "Якщо Nextdoor відкриє пошук, введіть Double Duty Crew, відкрийте нашу сторінку і натисніть «Рекомендувати» (Recommend)."},
    "es": {"fb": "En Facebook: abra nuestra página, toque «Más» (More) y luego «Reseñas» (Reviews), responda «Sí» (Yes) a «Do you recommend Double Duty Crew?» y escriba unas palabras. Una publicación normal en nuestra página no cuenta como opinión.",
           "nd": "Si Nextdoor abre su buscador, escriba Double Duty Crew, abra nuestra página y toque «Recomendar» (Recommend)."},
}


def review_page(lang):
    t = T[lang]
    hint = REVIEW_HINT[lang]
    path = PREFIX[lang] + "/review/"
    alt = {l: PREFIX[l] + "/review/" for l in LANGS}
    # Hub: every place a client can review us, one tap each. No redirect, the client picks.
    fb = SITE["facebook_url"]
    links = [
        (SITE["google_review_url"], t["review_google"], ""),
        (SITE["thumbtack_review_url"], t["review_tt"], ""),
        (fb + ("&" if "?" in fb else "?") + "sk=reviews" if fb else "", t["review_fb"], hint["fb"]),
        (SITE["nextdoor_url"], t["review_nd"], hint["nd"]),
    ]
    links = [x for x in links if x[0]]
    btns = "".join(
        f'<a class="btn {"btn-accent" if i == 0 else "btn-light"} btn-wide" href="{escape(u)}" rel="noopener">{label}{icon("right")}</a>'
        + (f'<p class="hint">{escape(h)}</p>' if h else "")
        for i, (u, label, h) in enumerate(links))
    if btns:
        btns = f'<p>{escape(t["review_pick"])}</p>' + btns
    else:
        btns = f'<p>{escape(t["review_none"])}</p><a class="btn btn-accent" href="{sms_href()}">{t["text_btn"]}</a>'
    html = head(t, f'{t["review_h"]} | {SITE["name"]}', t["review_p"], path, alt).replace("</head>", '<meta name="robots" content="noindex">\n</head>')
    html += f'<main id="main"><section class="hero hero-text"><div class="wrap"><h1>{t["review_h"]}</h1><p class="lead">{t["review_p"]}</p><div class="stack">{btns}</div></div></section></main>'
    return html + footer(t, bar=False)


# City landing pages. Facts only: what kind of housing is there and what we usually do in it.
AREAS = [
    {"slug": "sunny-isles-beach", "city": "Sunny Isles Beach",
     "en": {"lead": "Sunny Isles Beach is a wall of oceanfront towers along Collins Avenue, with many owners who live here only part of the year and a large Russian-speaking community. We are a few minutes north, in Hallandale Beach.",
            "pts": ["Concrete walls in most towers: we bring the right drill and anchors for TVs, shelves and curtain rods", "Units opened before you fly in and closed when you leave, with a photo report", "English, Russian and Ukrainian, with you, your manager and the front desk"]},
     "ru": {"lead": "Sunny Isles Beach — это высотки у океана вдоль Collins Avenue, где многие владельцы живут только часть года. Здесь много русскоязычных жителей. Мы в нескольких минутах севернее, в Hallandale Beach.",
            "pts": ["В большинстве башен бетонные стены: привозим нужный перфоратор и анкеры для ТВ, полок и карнизов", "Откроем квартиру к вашему прилёту и закроем при отъезде, с фотоотчётом", "По-русски, по-украински и по-английски: с вами, управляющим и ресепшеном"]},
     "uk": {"lead": "Sunny Isles Beach — це ряд висотних будинків біля океану вздовж Collins Avenue, де багато власників живуть лише частину року, і велика російськомовна та україномовна громада. Ми за кілька хвилин на північ, у Hallandale Beach.",
            "pts": ["У більшості веж бетонні стіни: привозимо потрібний перфоратор і анкери для ТВ, полиць і карнизів", "Відкриємо квартиру до вашого прильоту і закриємо при від'їзді, з фотозвітом", "Говоримо українською, російською та англійською: з вами, з адміністрацією будинку і з рецепцією"]}},
    {"slug": "bal-harbour", "city": "Bal Harbour",
     "en": {"lead": "Bal Harbour is a small village of oceanfront condominiums at the northern tip of the Miami Beach barrier island. Buildings here run on strict rules, so we plan every visit around them.",
            "pts": ["We ask the building for its work hours and service-elevator rules before we come", "Floors, corners and elevator protected; packaging leaves with us", "Art, mirrors and TVs hung level on concrete, with wires in a paintable cover"]},
     "ru": {"lead": "Bal Harbour — небольшой посёлок кондоминиумов у океана на северной оконечности острова, где стоит Miami Beach. Здания здесь живут по строгим правилам, и мы планируем каждый приезд под них.",
            "pts": ["До приезда уточняем у здания часы работ и правила грузового лифта", "Пол, углы и лифт под защитой; упаковку забираем", "Картины, зеркала и ТВ вешаем по уровню на бетон, провода в кабель-канале под покраску"]},
     "uk": {"lead": "Bal Harbour — невелике селище кондомініумів біля океану на північному краю острова, де стоїть Miami Beach. Будівлі тут живуть за суворими правилами, і ми плануємо кожен приїзд під них.",
            "pts": ["До приїзду уточнюємо в будівлі години робіт і правила вантажного ліфта", "Підлога, кути і ліфт під захистом; пакування забираємо", "Картини, дзеркала і ТВ вішаємо за рівнем на бетон, дроти в кабель-каналі під фарбування"]}},
    {"slug": "aventura", "city": "Aventura",
     "en": {"lead": "Aventura is condo towers and gated communities around the mall and the Intracoastal, with many seasonal residents. It is the city next door to our base in Hallandale Beach. In Aventura we drill Monday to Saturday; on Sundays and holidays we come for quiet assembly only.",
            "pts": ["New furniture delivered? We assemble it, place it and take the boxes to the trash room", "A whole punch list in one visit: hinges, caulk, door stops, shelves, blinds", "Same-day or next-day visits when the schedule allows", "Construction noise hours, says the city: 7 am to 6 pm on weekdays, 8 am to 5 pm on Saturdays"]},
     "ru": {"lead": "Aventura — это башни кондо и закрытые комьюнити вокруг молла и Intracoastal, где много сезонных жителей. Это соседний город с нашей базой в Hallandale Beach. В Aventura сверлим с понедельника по субботу, а в воскресенье и праздники приезжаем только на тихую сборку.",
            "pts": ["Привезли новую мебель? Соберём, расставим и отнесём коробки в мусорную комнату", "Весь список мелочей за один приезд: петли, герметик, стопоры, полки, жалюзи", "В тот же или на следующий день, если есть окно", "Часы строительного шума, по данным города: будни с 7 до 18, суббота с 8 до 17"]},
     "uk": {"lead": "Aventura — це вежі кондо і закриті ком'юніті навколо молу та Intracoastal, де багато сезонних мешканців. Це сусіднє місто з нашою базою в Hallandale Beach. У Aventura свердлимо з понеділка по суботу, а в неділю та свята приїжджаємо лише на тихе складання.",
            "pts": ["Привезли нові меблі? Зберемо, розставимо і віднесемо коробки до сміттєвої кімнати", "Увесь список дрібниць за один приїзд: петлі, герметик, стопори, полиці, жалюзі", "Того ж або наступного дня, якщо є вікно", "Години будівельного шуму, за даними міста: будні з 7 до 18, субота з 8 до 17"]}},
    {"slug": "golden-beach", "city": "Golden Beach",
     "en": {"lead": "Golden Beach is a quiet town of single-family homes between the ocean and the Intracoastal, with no towers. It sits right between Sunny Isles and our base in Hallandale Beach.",
            "pts": ["Outdoor and patio furniture assembled and placed", "Heavy pieces carried and rearranged by two people, floors protected", "Storm prep: outdoor furniture brought in, doors and windows checked, photos sent to you"]},
     "ru": {"lead": "Golden Beach — тихий город частных домов между океаном и Intracoastal, без башен. Он находится прямо между Sunny Isles и нашей базой в Hallandale Beach.",
            "pts": ["Соберём и расставим уличную мебель и мебель для патио", "Тяжёлое носим и переставляем вдвоём, пол под защитой", "Перед штормом: уличную мебель внутрь, двери и окна проверены, фото вам"]},
     "uk": {"lead": "Golden Beach — тихе місто приватних будинків між океаном та Intracoastal, без веж. Воно розташоване просто між Sunny Isles і нашою базою в Hallandale Beach.",
            "pts": ["Зберемо і розставимо вуличні меблі та меблі для патіо", "Важке носимо і переставляємо вдвох, підлога під захистом", "Перед штормом: вуличні меблі всередину, двері та вікна перевірені, фото вам"]}},
    {"slug": "hallandale-beach", "city": "Hallandale Beach",
     "en": {"lead": "Hallandale Beach is our home base: oceanfront condos along Ocean Drive, the Three Islands and Golden Isles neighborhoods, and everything in between. Being local means the fastest slots are here.",
            "pts": ["Often the same day, because we start and end our day here", "Condo rules, service elevators and trash rooms are our daily routine", "One-item jobs welcome: a TV, a crib, a sticky door", "Old furniture: for homes with four units or fewer the city picks up bulk trash once a month, up to 6 cubic yards free, out by 7 am on your Monday"]},
     "ru": {"lead": "Hallandale Beach — наша база: кондо у океана вдоль Ocean Drive, районы Three Islands и Golden Isles и всё, что между ними. Мы местные, поэтому сюда чаще всего можем приехать быстро.",
            "pts": ["Часто в тот же день: здесь мы начинаем и заканчиваем рабочий день", "Правила кондо, грузовые лифты, вынос упаковки: мы работаем с этим каждый день", "Приедем и ради одной задачи: телевизор, кроватку, заедающую дверь", "Старая мебель: у домов до четырёх квартир город забирает крупный мусор раз в месяц, до 6 кубических ярдов бесплатно; вынести нужно к 7 утра вашего понедельника"]},
     "uk": {"lead": "Hallandale Beach — наша база: кондо біля океану вздовж Ocean Drive, райони Three Islands і Golden Isles та все, що між ними. Ми місцеві, тому сюди приїжджаємо найшвидше.",
            "pts": ["Часто того ж дня: тут ми починаємо і закінчуємо робочий день", "Правила кондо, вантажні ліфти й кімнати для сміття — ми маємо з ними справу щодня", "Беремо й одне завдання: телевізор, ліжечко, двері, що заїдають", "Старі меблі: у будинків до чотирьох квартир місто забирає великогабаритне сміття раз на місяць, до 6 кубічних ярдів безкоштовно; винести треба до 7 ранку вашого понеділка"]}},
]
AREA_T = {
    "en": {"h1": "Handyman in {c}", "title": "Handyman in {c}, FL: TV mounting, furniture assembly, condo setup", "why": "What we usually do in {c}", "svc": "Services and prices in {c}", "all": "All areas",
           "q1": "How much does a handyman cost in {c}?", "q2": "How fast can you come to {c}?", "a2_far": "We come to {c} on route days, when we already work nearby, usually within a few days. An order of $[ROUTEDAY] or more opens its own day there. Text us a photo and we name the nearest date.", "a2": "Often the same or next day. Text us a photo of the job and we reply with a price and the nearest slot."},
    "ru": {"h1": "Мастер на час в {c}", "title": "Мастер на час в {c}, FL: монтаж ТВ, сборка мебели, подготовка кондо", "why": "Что мы обычно делаем в {c}", "svc": "Услуги и цены в {c}", "all": "Все районы",
           "q1": "Сколько стоит мастер на час в {c}?", "q2": "Как быстро приедете в {c}?", "a2_far": "В {c} приезжаем в дни маршрута, когда уже работаем рядом, обычно в течение нескольких дней. Заказ от $[ROUTEDAY] открывает отдельный день там. Пришлите фото задачи, назовём ближайшую дату.", "a2": "Часто в тот же или на следующий день. Пришлите фото задачи, ответим ценой и ближайшим окном."},
    "uk": {"h1": "Майстер на годину в {c}", "title": "Майстер на годину в {c}, FL: монтаж ТВ, збирання меблів, підготовка кондо", "why": "Що ми зазвичай робимо в {c}", "svc": "Послуги та ціни в {c}", "all": "Усі райони",
           "q1": "Скільки коштує майстер на годину в {c}?", "q2": "Як швидко приїдете в {c}?", "a2_far": "У {c} приїжджаємо в дні маршруту, коли вже працюємо поруч, зазвичай протягом кількох днів. Замовлення від $[ROUTEDAY] відкриває окремий день там. Надішліть фото завдання, назвемо найближчу дату.", "a2": "Часто того ж або наступного дня. Надішліть фото завдання, відповімо ціною і найближчим вікном."},
}
AREAS_ES = {
    "sunny-isles-beach": {"lead": "Sunny Isles Beach es una hilera de torres frente al mar a lo largo de Collins Avenue, con muchos dueños que viven aquí solo parte del año. Estamos a pocos minutos al norte, en Hallandale Beach.",
                          "pts": ["Paredes de concreto en la mayoría de las torres: traemos el taladro y los anclajes correctos para TVs, repisas y barras de cortina", "Abrimos la unidad antes de que llegue y la cerramos cuando se va, con reporte de fotos", "Coordinamos en inglés con usted, su administrador y la recepción"]},
    "bal-harbour": {"lead": "Bal Harbour es un pequeño pueblo de condominios frente al mar en la punta norte de la isla de barrera donde está Miami Beach. Los edificios tienen reglas estrictas, así que planeamos cada visita según ellas.",
                    "pts": ["Antes de ir, pedimos al edificio su horario de trabajo y las reglas del ascensor de servicio", "Pisos, esquinas y ascensor protegidos; el embalaje se va con nosotros", "Cuadros, espejos y TVs nivelados sobre concreto, con cables en canaleta pintable"]},
    "aventura": {"lead": "Aventura son torres de condominios y comunidades cerradas alrededor del mall y el Intracoastal, con muchos residentes de temporada. Es la ciudad vecina de nuestra base en Hallandale Beach. En Aventura perforamos de lunes a sábado; los domingos y festivos vamos solo a armar muebles sin ruido.",
                 "pts": ["¿Le llegaron muebles nuevos? Los armamos, los colocamos y llevamos las cajas al cuarto de basura", "Toda una lista de pendientes en una visita: bisagras, sellador, topes, repisas, persianas", "Visitas el mismo día o al siguiente cuando la agenda lo permite", "Horario de ruido de obra, según la ciudad: de 7 am a 6 pm entre semana y de 8 am a 5 pm los sábados"]},
    "golden-beach": {"lead": "Golden Beach es un pueblo tranquilo de casas unifamiliares entre el mar y el Intracoastal, sin torres. Está justo entre Sunny Isles y nuestra base en Hallandale Beach.",
                     "pts": ["Muebles de exterior y de patio armados y colocados", "Piezas pesadas cargadas y reacomodadas por dos personas, con pisos protegidos", "Preparación para tormentas: muebles de exterior adentro, puertas y ventanas revisadas, fotos para usted"]},
    "hallandale-beach": {"lead": "Hallandale Beach es nuestra base: condominios frente al mar en Ocean Drive, los barrios Three Islands y Golden Isles, y todo lo que hay entre ellos. Somos locales y aquí solemos tener horarios libres antes.",
                         "pts": ["A menudo el mismo día, porque aquí empezamos y terminamos la jornada", "Reglas de condominio, ascensores de servicio y cuartos de basura son nuestra rutina diaria", "También aceptamos trabajos pequeños: un TV, una cuna, una puerta que se traba", "Muebles viejos: en casas de hasta cuatro unidades la ciudad recoge la basura voluminosa una vez al mes, hasta 6 yardas cúbicas gratis; sáquela antes de las 7 am de su lunes"]},
}
for _a in AREAS:
    _a["es"] = AREAS_ES[_a["slug"]]
AREA_T["es"] = {"h1": "Handyman en {c}", "title": "Handyman en {c}, FL: montaje de TV, armado de muebles, preparación de condominios", "why": "Lo que solemos hacer en {c}", "svc": "Servicios y precios en {c}", "all": "Todas las zonas",
                "q1": "¿Cuánto cuesta un handyman en {c}?", "q2": "¿Qué tan rápido pueden venir a {c}?", "a2_far": "Vamos a {c} en días de ruta, cuando ya trabajamos cerca, normalmente en pocos días. Un pedido de $[ROUTEDAY] o más abre su propio día allí. Envíenos una foto y le decimos la fecha más cercana.", "a2": "A menudo el mismo día o al siguiente. Envíenos una foto del trabajo y le respondemos con precio y el horario más cercano."}
from geo_areas import EXTRA_AREAS, FAR_AREAS  # noqa: E402  (GEO loop: more city pages)
AREAS += EXTRA_AREAS
AREA_SLUG = {a["city"]: a["slug"] for a in AREAS}


def area_url(lang, slug):
    return PREFIX[lang] + f"/areas/{slug}/"


def area_extra(lang, a):
    """Links from a city page to its city x service pages (GEO). Defined late: uses geo helpers."""
    if a["slug"] not in G.CS_CITIES:
        return link_list([(G.TV_HUB[lang]["h1"], tv_url(lang))])
    return link_list([(G.CS_T[sv][lang]["h1"].format(c=a["city"]), cs_url(lang, a["slug"], sv)) for sv in G.CITY_SERVICES]
                     + [(G.TV_HUB[lang]["h1"], tv_url(lang))])


def area_others(lang, a):
    """Other cities sit below the form: they are a way on, not a way out before the request."""
    others = [(o["city"], area_url(lang, o["slug"])) for o in AREAS if o is not a]
    return sec(escape(AREA_T[lang]["all"]), link_list(others, cols=True))


# The first screen of a city page: one of our 3D rooms with price tags on the things we put up or build. A tag is a link to the
# request; ask.js also taps that thing in the form, so the visitor lands on an answer already given.
# picture: (alt in four languages, (service, thing of ask_form.THINGS, left, top, where the tag stands: up, low, and which edge holds the stem))
CITY_ROOM = {
    "home": (("Room with a bed, a desk and a TV on the wall", "Комната с кроватью, столом и телевизором на стене", "Кімната з ліжком, столом і телевізором на стіні", "Habitación con cama, escritorio y TV en la pared"),
             (("furniture-assembly", "bed", 22, 46, "up"), ("tv-mounting", "tv", 70, 35, "up"), ("furniture-assembly", "desk", 84, 68, "low right"))),
    "wall": (("Living room with a TV, shelves and curtains", "Гостиная с телевизором, полками и шторами", "Вітальня з телевізором, полицями і шторами", "Sala con TV, repisas y cortinas"),
             (("tv-mounting", "tv", 39, 33, "up"), ("tv-mounting", "shelf", 83, 36, "right"), ("tv-mounting", "curtains", 9, 66, "left"))),
    "furniture": (("Bedroom with a bed and a dresser", "Спальня с кроватью и комодом", "Спальня з ліжком і комодом", "Dormitorio con cama y cómoda"),
                  (("furniture-assembly", "bed", 45, 72, "up"), ("furniture-assembly", "dresser", 90, 57, "right"))),
}
CITY_NOTE = {"en": "Tap a price and it goes into your request. Example room, not a photo of our job.",
             "ru": "Нажмите на ценник, и он попадёт в заявку. Комната для примера, это не фото нашей работы.",
             "uk": "Натисніть на цінник, і він потрапить у заявку. Кімната для прикладу, це не фото нашої роботи.",
             "es": "Toque un precio y pasa a su solicitud. Habitación de ejemplo, no es una foto de nuestro trabajo."}


def city_room(lang, name):
    i, (alt, tags) = ask_form.LANGS.index(lang), CITY_ROOM[name]
    links = "".join(f'<a class="tag {side}" href="#quote" data-want="{svc}" data-thing="{thing}" data-ev="city_{thing}" style="--x:{x}%;--y:{y}%">'
                    f'{escape(ask_form.THINGS[thing][i])} <span>{T[lang]["from"]} <b>${P[ask_form.COST[thing]]}</b></span><i></i></a>' for svc, thing, x, y, side in tags)
    return (f'<figure class="city-room"><div class="shot"><img src="/rooms/city-{name}-r1.webp" srcset="/rooms/city-{name}-r1-s.webp 720w, /rooms/city-{name}-r1.webp 1200w" '
            f'sizes="(min-width:1240px) 570px, (min-width:900px) 46vw, 92vw" width="1200" height="1000" alt="{escape(alt[i])}">{links}</div>'
            f'<figcaption>{escape(CITY_NOTE[lang])}</figcaption></figure>')


def area_page(lang, a):
    t, at, c, city = T[lang], AREA_T[lang], a[lang], a["city"]
    path, paths = area_url(lang, a["slug"]), {l: area_url(l, a["slug"]) for l in LANGS}
    a2 = at["a2_far"].format(c=city) if a["slug"] in FAR_AREAS else at["a2"]
    faq = [(at["q1"].format(c=city), T[lang]["faq"][0][1]), (at["q2"].format(c=city), a2)]
    pts = "".join(f"<li>{escape(x)}</li>" for x in c["pts"])
    cards = "".join(f'<a class="card" href="{svc_url(lang, s["slug"])}">{icon(s["icon"])}<h3>{escape(s[lang]["name"])}</h3><p>{escape(s[lang]["short"])}</p><span class="price">{price_label(s, t)}</span></a>' for s in SERVICES)
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": at["h1"].format(c=city), "description": c["lead"],
              "serviceType": "Handyman", "provider": {"@id": SITE["domain"] + "/#business"},
              "areaServed": {"@type": "City", "name": f"{city}, FL"}}
    html = head(t, f"{at['title'].format(c=city)} | {SITE['name']}", c["lead"], path, paths, [svc_ld, faq_ld(faq)])
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap land-grid"><div>
  <a class="back" href="{t['home']}#areas">{at['all']}</a>
  <h1>{escape(at['h1'].format(c=city))}</h1>
  <p class="lead">{escape(c['lead'])}</p>
  <p class="from">{escape(t['from_line'])}</p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
</div>{city_room(lang, "home")}</div></section>
{sec(escape(at['svc'].format(c=city)), f'<div class="cards">{cards}</div>{area_extra(lang, a)}')}
{sec(escape(at['why'].format(c=city)), f'<ul class="ticks">{pts}</ul>')}
{reviews_sec(lang, 'city')}
{faq_html(t, faq)}
{form(t, city)}
{area_others(lang, a)}
</main>
"""
    return html + footer(t)


# ---- GEO / AEO pages (content in geo.py; owned by the GEO loop, see geo/README.md) ----
import geo as G  # noqa: E402
import answer_videos as AV  # noqa: E402
import answer_carousels as AC  # noqa: E402
import furniture_reviews as FR  # noqa: E402
import guides as GD  # noqa: E402
import tools as TL  # noqa: E402
import newsletter as NL
import links as LK  # noqa: E402

SVC_BY_SLUG = {s["slug"]: s for s in SERVICES}
AV_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("av.css", "av.js"))).hexdigest()[:8]
AC_V = _h.sha1(open(os.path.join(_STATIC, "ac.css"), "rb").read()).hexdigest()[:8]


def answer_url(lang, slug=""):
    return PREFIX[lang] + "/answers/" + (f"{slug}/" if slug else "")


def cs_url(lang, city_slug, svc_slug):
    return PREFIX[lang] + f"/areas/{city_slug}/{svc_slug}/"


def tv_guides(lang):
    """Links from the TV mounting service page to the Double Duty TV hub and its articles."""
    return sec(escape(G.TV_HUB[lang]["h1"]), link_list(
        [(G.TV_HUB[lang]["h1"], tv_url(lang))] + [(a[lang]["q"], tv_url(lang, a["slug"])) for a in G.TV_ARTICLES]))


def link_list(items, cols=False):
    return f'<ul class="links{" cols" if cols else ""}">' + "".join(f'<li><a href="{u}">{escape(n)}</a></li>' for n, u in items) + "</ul>"


# Answers that are not about one kind of job: their form asks what is needed.
ANY_JOB = ("condo-building-rules-handyman", "handyman-vs-licensed-pro-florida", "russian-ukrainian-speaking-handyman-miami", "handyman-pricing-visit-minimum-travel")
_ME = sys.modules[__name__]


SOURCES_WORD = {"en": "Sources", "ru": "Источники", "uk": "Джерела", "es": "Fuentes"}


def sources_line(lang, a):
    """Outside pages a figure on an answer comes from: makers, laws, agencies. Never a store page for the goods."""
    src = a.get("sources")
    if not src:
        return ""
    return f'<p class="from">{SOURCES_WORD[lang]}: ' + ", ".join(f'<a href="{escape(u)}" rel="noopener">{escape(n)}</a>' for n, u in src) + "</p>"


def job_photos(lang, w):
    """Photos of a real job of ours on a guide: {"photos": names in /work/, lang: (heading, captions)}."""
    if not w:
        return ""
    heading, caps = w[lang]
    figs = "".join(f'<figure><img src="/work/{n}-640.jpg" srcset="/work/{n}-640.jpg 640w, /work/{n}-1200.jpg 1200w" sizes="(min-width:620px) 45vw, 92vw" '
                   f'width="1200" height="900" loading="lazy" decoding="async" alt="{escape(cap)}"><figcaption>{escape(cap)}</figcaption></figure>'
                   for n, cap in zip(w["photos"], caps, strict=True))
    return "\n" + sec(escape(heading), f'<div class="work-grid">{figs}</div>', cls="work")


def answer_page(lang, a):
    t, at, c = T[lang], G.ANSWER_T[lang], a[lang]
    path, paths = answer_url(lang, a["slug"]), {l: answer_url(l, a["slug"]) for l in LANGS}
    url = SITE["domain"] + path
    video = AV.block(lang, a["slug"])
    media_sec = sec(*video) + "\n" if video else ""
    carousel = AC.block(lang, a["slug"])
    media_sec += sec(*carousel) + "\n" if carousel else ""
    me = f"/answers/{a['slug']}/"
    def on(at, tag="p"):
        return LK.on(_ME, lang, me, at, tag)
    steps = "".join(f"<li>{escape(x)}{on(f's{i + 1}', '')}</li>" for i, x in enumerate(c["steps"]))
    note = (f'<p class="from">{escape(c["note"])}</p>' if c["note"] else "") + on("note")
    note += sources_line(lang, a)
    # The form already knows the job when the answer is about one; the general answers keep the pictures.
    known = None if a["slug"] in ANY_JOB else SVC_BY_SLUG[a["services"][0]][lang]["name"]
    qa_ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang,
             "dateModified": a["updated"], "url": url,
             "publisher": {"@id": SITE["domain"] + "/#business"}, "about": {"@id": SITE["domain"] + "/#business"},
             "mainEntity": [{"@type": "Question", "name": c["q"], "acceptedAnswer": {"@type": "Answer", "text": c["a"] + " " + " ".join(c["steps"])}}]}
    howto = {"@context": "https://schema.org", "@type": "HowTo", "name": c["q"], "inLanguage": lang,
             "step": [{"@type": "HowToStep", "position": i + 1, "text": x} for i, x in enumerate(c["steps"])]}
    # An answer may carry its own search title and description; the question stays as the heading.
    html = head(t, f'{c.get("title") or c["q"]} | {SITE["name"]}', c.get("desc") or brief(c["a"]), path, paths, [qa_ld, howto] + ([AV.video_ld(lang, a["slug"], SITE["domain"], url)] if video else []))
    if video:
        html = html.replace("</head>", f'<link rel="stylesheet" href="/av.css?v={AV_V}">\n<script src="/av.js?v={AV_V}" defer></script>\n</head>', 1)
    if carousel:
        html = html.replace("</head>", f'<link rel="stylesheet" href="/ac.css?v={AC_V}">\n</head>', 1)
    html += f"""<main id="main">
<article>
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{answer_url(lang)}">{escape(at['hub_h'])}</a>
  <h1>{escape(c['q'])}</h1>
  <p class="lead">{escape(c['a'])}</p>{on('a')}
  <p class="from">{escape(at['updated'])}: <time datetime="{a['updated']}">{a['updated']}</time> · {SITE['name']} · <a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a></p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
</div></section>
{media_sec}{sec(escape(at['steps']), f'<ol class="steps">{steps}</ol>{note}{on("end")}')}{job_photos(lang, a.get("work"))}
</article>
{form(t, service=known, topic=a["slug"])}
</main>
"""
    return html + footer(t)


def answers_hub(lang):
    t, at = T[lang], G.ANSWER_T[lang]
    path, paths = answer_url(lang), {l: answer_url(l) for l in LANGS}
    def group(slug):
        items = "".join(f'<details><summary>{escape(a[lang]["q"])}</summary><p>{escape(a[lang]["a"])} <a href="{answer_url(lang, a["slug"])}">{escape(at["steps"])}</a></p></details>'
                        for a in G.ANSWERS if a["services"][0] == slug)
        sv = SVC_BY_SLUG[slug]
        price = f'<a class="price" href="{svc_url(lang, slug)}">{price_label(sv, t)}</a>'
        return sec(escape(sv[lang]["name"]), f'<div class="faq">{items}</div>', price) if items else ""
    groups = "".join(group(sv["slug"]) for sv in SERVICES)
    html = head(t, f'{at["hub_title"]} | {SITE["name"]}', at["hub_p"], path, paths,
                [faq_ld([(a[lang]["q"], a[lang]["a"]) for a in G.ANSWERS])])
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap"><h1>{escape(at['hub_h'])}</h1><p class="lead">{escape(at['hub_p'])}</p></div></section>
{groups}
{form(t)}
</main>
"""
    return html + footer(t)


def city_service_page(lang, area, svc_slug):
    t, s, city = T[lang], SVC_BY_SLUG[svc_slug], area["city"]
    ct = G.CS_T[svc_slug][lang]
    d = G.DIST[area["slug"]][lang]
    path, paths = cs_url(lang, area["slug"], svc_slug), {l: cs_url(l, area["slug"], svc_slug) for l in LANGS}
    lead = ct["lead"].format(c=city, d=d)
    q2 = G.CS_Q2_HOUSES[lang] if svc_slug == "tv-mounting" and area["slug"] in G.HOUSE_TOWNS else ct["q2"]
    a2, do_list = ct["a2"], list(s[lang]["do"])
    if svc_slug == "furniture-assembly" and area["slug"] in G.HOUSE_TOWNS:
        was, now, a2 = G.CS_HOUSES_FURNITURE[lang]
        do_list[do_list.index(was)] = now  # a missing line stops the build
    faq = [(ct["q1"].format(c=city), ct["a1"]), (q2.format(c=city), a2)]
    do = "".join(f"<li>{escape(x)}</li>" for x in do_list)
    pts = "".join(f"<li>{escape(x)}</li>" for x in area[lang]["pts"])
    answers = link_list([(a[lang]["q"], answer_url(lang, a["slug"])) for a in G.ANSWERS if svc_slug in a["services"]])
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": ct["h1"].format(c=city), "description": lead,
              "serviceType": s["en"]["name"], "provider": {"@id": SITE["domain"] + "/#business"},
              "areaServed": {"@type": "City", "name": f"{city}, FL"},
              "offers": {"@type": "Offer", "price": s["price_from"], "priceCurrency": "USD"}}
    html = head(t, ct["title"].format(c=city), brief(lead), path, paths, [svc_ld, faq_ld(faq)])
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap land-grid"><div>
  <a class="back" href="{area_url(lang, area['slug'])}">{escape(AREA_T[lang]['h1'].format(c=city))}</a>
  <h1>{escape(ct['h1'].format(c=city))}</h1>
  <p class="lead">{escape(lead)}</p>
  <p class="price big">{price_label(s, t)}</p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
</div>{city_room(lang, "wall" if svc_slug == "tv-mounting" else "furniture")}</div></section>
{sec(t['includes'], f'<ul class="ticks">{do}</ul>')}
{sec(escape(AREA_T[lang]['why'].format(c=city)), f'<ul class="ticks">{pts}</ul>')}
{reviews_sec(lang, svc_slug, slice(3))}
{faq_html(t, faq)}
{form(t, city, s[lang]['name'])}
{sec(escape(G.ANSWER_T[lang]['more']), answers)}
</main>
"""
    return html + footer(t)




# ---- Double Duty TV section (/tv/, content in geo_tv.py; GEO loop) ----
CS_AREAS = [a for a in AREAS if a["slug"] in G.CS_CITIES]
TV_ANSWERS = [a for a in G.ANSWERS if "tv-mounting" in a["services"]]


def tv_url(lang, slug=""):
    return PREFIX[lang] + "/tv/" + (f"{slug}/" if slug else "")


def moved_page(to):
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{SITE["name"]}</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{SITE["domain"]}{to}">'
            f'<meta http-equiv="refresh" content="0; url={to}"></head><body><a href="{to}">{SITE["domain"]}{to}</a></body></html>')


def tv_hub(lang):
    t, h = T[lang], G.TV_HUB[lang]
    path, paths = tv_url(lang), {l: tv_url(l) for l in LANGS}
    url = SITE["domain"] + path
    rows = "".join(f"<tr><td>{escape(n)}</td><td>{escape(p)}</td></tr>" for n, p in h["prices"])
    mounts = "".join(f"<li><strong>{escape(n)}</strong>. {escape(d)}</li>" for n, d in h["mounts"])
    arts = link_list([(a[lang]["q"], tv_url(lang, a["slug"])) for a in G.TV_ARTICLES])
    ans = link_list([(a[lang]["q"], answer_url(lang, a["slug"])) for a in TV_ANSWERS])
    cities = link_list([(G.CS_T["tv-mounting"][lang]["h1"].format(c=a["city"]), cs_url(lang, a["slug"], "tv-mounting")) for a in CS_AREAS], cols=True)
    svc = SVC_BY_SLUG["tv-mounting"]
    ld = {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": h["h1"], "description": h["lead"],
          "serviceType": "TV mounting", "provider": {"@id": SITE["domain"] + "/#business"}, "inLanguage": lang,
          "areaServed": [{"@type": "AdministrativeArea", "name": f"{c} County, FL"} for c, _ in COUNTIES],
          "offers": {"@type": "Offer", "price": svc["price_from"], "priceCurrency": "USD"}}
    html = head(t, h["title"], brief(h["lead"]), path, paths, [ld])
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap">
  <h1>{escape(h['h1'])}</h1>
  <p class="lead">{escape(h['lead'])}</p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
  <p class="from"><a href="{svc_url(lang, 'tv-mounting')}">{escape(h['service_link'])}</a></p>
</div></section>
{sec(escape(h['price_h']), f'<table class="prices">{rows}</table>')}
{sec(escape(h['mounts_h']), f'<ul class="ticks">{mounts}</ul>')}
{sec(escape(h['brands_h']), f'<p>{escape(h["brands_p"])}</p>')}
{sec(escape(h['proj_h']), f'<p>{escape(h["proj_p"])}</p>')}
{sec(escape(h['big_h']), f'<p>{escape(h["big_p"])}</p>')}
{sec(escape(h['articles_h']), arts)}
{sec(escape(h['reviews_h']), f'<p>{escape(h["reviews_empty"])}</p>')}
{form(t, None, svc[lang]['name'])}
{sec(escape(h['answers_h']), ans)}
{sec(escape(h['cities_h']), cities)}
</main>
"""
    return html + footer(t)


def tv_article(lang, a):
    t, h, at, c = T[lang], G.TV_HUB[lang], G.ANSWER_T[lang], a[lang]
    path, paths = tv_url(lang, a["slug"]), {l: tv_url(l, a["slug"]) for l in LANGS}
    url = SITE["domain"] + path
    def on(at, tag="p"):
        return LK.on(_ME, lang, f"/tv/{a['slug']}/", at, tag)
    steps = "".join(f"<li>{escape(x)}{on(f's{i + 1}', '')}</li>" for i, x in enumerate(c["steps"]))
    note = (f'<p class="from">{escape(c["note"])}</p>' if c["note"] else "") + on("note")
    note += sources_line(lang, a)
    body = "".join(sec(escape(h2), f"<p>{escape(p)}</p>{on(f'h{i}')}") for i, (h2, p) in enumerate(c["sections"]))
    if a.get("sizes"):  # screen edges by size, center of a 16:9 screen at 42 in
        half = lambda d: d * 9 / 337 ** .5 / 2
        cell = lambda x: f'{x:.0f}" ({x * 2.54:.0f} {"см" if lang in ("ru", "uk") else "cm"})'
        rows = "".join(f'<tr><td>{d}"</td><td>{cell(42 - half(d))}</td><td>{cell(42 + half(d))}</td></tr>' for d in a["sizes"])
        cols = "".join(f'<th scope="col" style="text-align:left;padding-right:12px">{escape(x)}</th>' for x in c["size_cols"])
        body = sec(escape(c["size_h"]), f'<table class="prices"><thead><tr>{cols}</tr></thead><tbody>{rows}</tbody></table><p class="from">{escape(c["size_p"])}</p>') + body
    art_ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["q"], "inLanguage": lang, "url": url,
              "dateModified": a["updated"], "datePublished": "2026-12-24",
              "author": {"@id": SITE["domain"] + "/#business"}, "publisher": {"@id": SITE["domain"] + "/#business"}}
    qa_ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "url": url,
             "mainEntity": [{"@type": "Question", "name": c["q"], "acceptedAnswer": {"@type": "Answer", "text": c["a"]}}]}
    html = head(t, f'{c["q"]} | {h["h1"]}', brief(c["a"]), path, paths, [art_ld, qa_ld])
    html += f"""<main id="main">
<article>
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{tv_url(lang)}">{escape(h['h1'])}</a>
  <h1>{escape(c['q'])}</h1>
  <p class="lead">{escape(c['a'])}</p>
  <p class="from">{escape(at['updated'])}: <time datetime="{a['updated']}">{a['updated']}</time> · {SITE['name']} · <a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a></p>
  <div class="cta"><a class="btn btn-accent" href="#quote">{t['quote_btn']}{icon("right")}</a><a class="btn btn-light" href="{sms_href()}" data-ev="sms">{t['text_btn']}</a></div>
</div></section>
{body}
{sec(escape(at['steps']), f'<ol class="steps">{steps}</ol>{note}{on("end")}')}
</article>
{form(t, None, SVC_BY_SLUG['tv-mounting'][lang]['name'], topic=a['slug'])}
</main>
"""
    return html + footer(t)

def simple_page(lang, path, title, body, paths=None, index=False):
    t = T[lang]
    paths = paths or {l: path for l in LANGS}
    html = head(t, f"{title} | {SITE['name']}", title, path, paths)
    if not index:
        html = html.replace("</head>", '<meta name="robots" content="noindex">\n</head>')
    return html + f'<main id="main"><section class="hero"><div class="wrap prose">{body}</div></section></main>' + footer(t, bar=False)


def not_found():
    """One page for every language: GitHub Pages serves the same 404.html everywhere, so each language gets its own way home."""
    go = {"en": "Home page", "ru": "На главную", "uk": "На головну", "es": "Página principal"}
    homes = "".join(f'<a class="btn btn-light" href="{T[l]["home"]}" lang="{l}" hreflang="{l}">{go[l]}{icon("right")}</a>' for l in LANGS)
    lines = "".join(f'<p lang="{l}">{escape(T[l]["nf_h"])}. {escape(T[l]["nf_p"].rstrip(":") + ".")}</p>' for l in LANGS if l != "en")
    body = (f'<p class="nf-num" aria-hidden="true">404</p><h1>{escape(T["en"]["nf_h"])}</h1>'
            f'<p class="lead">{escape(T["en"]["nf_p"].rstrip(":") + ".")}</p><div class="nf-more">{lines}</div><div class="cta nf-go">{homes}</div>')
    return simple_page("en", "/404.html", "Page not found", body, {l: T[l]["home"] for l in LANGS})


def privacy_page():
    third = []
    if SITE["ga4_id"]:
        third.append("Google Analytics, to count visits and see which pages and parts of a page are read")
    if SITE["clarity_id"]:
        third.append("Microsoft Clarity, which records how the site is used (clicks, scrolling, pages) so we can see where it is hard to use"
                     " (what you type into the form is hidden from these recordings)")
    if SITE["gads_id"]:
        third.append("the Google Ads tag, to measure our Google ads")
    if SITE["meta_pixel_id"]:
        third.append("the Meta Pixel, to measure our Facebook and Instagram ads")
    track = ("We use " + ("; ".join(third[:-1]) + "; and " + third[-1] if len(third) > 1 else third[0]) + ". These services set cookies and receive your IP address and device details."
             if third else "This site sets no cookies and runs no advertising trackers.")
    if AV.shown():
        track += AV.PRIVACY
    if SITE["cf_web_analytics"]:
        track += (" Cloudflare Web Analytics counts page views and measures how fast pages load for visitors;"
                  " it sets no cookies and does not follow you across sites.")
    if SITE["meta_pixel_id"]:
        track += (" When you send the quote form, we also tell Meta that a request came from an ad, with your phone number"
                  " scrambled (hashed) so Meta can match it to the ad without reading it.")
    if SITE["ga4_id"] or SITE["clarity_id"] or SITE["meta_pixel_id"]:
        track += (" Your browser also remembers for 90 days how you found us, how many times you visited, which of our pages you"
                  " opened and which parts of the text stayed on your screen longest. That note stays on your device and reaches our own server only if you send the quote form, together with"
                  " your request, so we know which ads and pages bring people. Clearing this site's data in the browser erases it.")
    if SITE["turnstile_sitekey"]:
        track += ((" The quote form and the newsletter form are" if SITE["newsletter"] else " The quote form is") + " protected from spam by Cloudflare Turnstile. When you use the form, Cloudflare checks that"
                  " a person is sending it and receives your IP address and browser details for that check.")
    if SITE["turnstile_sitekey"]:
        form_text = ("When you send the quote form, what you typed goes to our own server and from there to our phone,"
                     " so we can call or text you back. If that fails, the form prepares a text message or an email on your device"
                     f" instead, and you decide whether to send it to {SITE['phone_display']} or {SITE['email']}."
                     " Photos you send from a page also go to our own server. We cut the location and camera data out of them, open them"
                     " to price and do your job, and never publish them without your permission. They are deleted from that server"
                     " 90 days after your request, or after 14 days if you send no request.")
    else:
        form_text = ("The form does not send anything to this website. It only prepares a text message or an email on your own device,"
                     f" and you decide whether to send it. What you send reaches our phone ({SITE['phone_display']}) or our mailbox ({SITE['email']}).")
    body = f"""<h1>Privacy Policy</h1>
<p class="lead">{SITE['name']} keeps as little about you as possible.</p>
<h2>What we collect</h2>
<p>What you give us when you ask for a quote or a job: your name, phone number, email address if you write to us by email, the address or building of the job, the details and photos of the job, and the texts, emails and calls you exchange with us.{" If you sign up for our newsletter, your email address." if SITE["newsletter"] else ""}</p>
<h2>How we use it</h2>
<p>We use it to answer your request: to quote the job, confirm it, agree on a visit time, ask for photos, do the work, send your receipt and follow up on that job. Calls and texts to and from {SITE['phone_display']} may be handled by our AI assistant, and they pass through the phone and messaging providers that deliver them. We keep the messages and notes of the calls so we can handle your request.</p>
<h2>Text messages (SMS)</h2>
<p>We text you only about a request you made, and only if you contacted us or agreed to receive texts. Agreeing to texts is optional and is not a condition of any purchase. Reply STOP at any time to opt out, or HELP for help. Details are in our <a href="/terms/">SMS Terms</a>.</p>
<p><strong>We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes.</strong></p>
<h2>The quote form</h2>
<p>{form_text}</p>
<h2>Keeping and deleting</h2>
<p>We keep job records for as long as we need them for the job, the receipt and our own bookkeeping. Ask us to delete your details at any time and we will, unless the law requires us to keep a record.</p>
{NL.PRIVACY if SITE["newsletter"] else ""}<h2>Visits to this site</h2>
<p>{track} The site is hosted on GitHub Pages, and the card payment page loads its fonts from Google Fonts; both see your IP address, as any web host does.</p>
<h2>Contact</h2>
<p>{SITE['name']} · <a href="mailto:{SITE['email']}">{SITE['email']}</a> · <a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a></p>"""
    return simple_page("en", "/privacy/", "Privacy Policy", body, index=True)


def terms_page():
    body = f"""<h1>SMS Terms</h1>
<p class="lead">Program name: {SITE['name']} customer care texts.</p>
<h2>What we send</h2>
<p>When you ask {SITE['name']} for a quote or a job and agree to receive texts, we text you about that request: confirmations, requests for photos, visit times, estimates and follow-ups. We do not send marketing or promotional texts under this program.</p>
<h2>How you opt in</h2>
<p>You opt in by ticking the optional box on our quote form, or by texting or calling us first and asking us to reply by text. Consent is not a condition of any purchase.</p>
<h2>Frequency and cost</h2>
<p>Message frequency varies. Message and data rates may apply.</p>
<h2>Opt out and help</h2>
<p>Reply STOP to opt out, HELP for help. After STOP we send one message confirming that you are unsubscribed and then no more texts. For help you can also call or text <a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a> or write to <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p>
{NL.TERMS if SITE["newsletter"] else ""}<h2>Carriers</h2>
<p>Carriers are not liable for delayed or undelivered messages.</p>
<h2>Privacy</h2>
<p>We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes. See our <a href="/privacy/">Privacy Policy</a>.</p>
<h2>Contact</h2>
<p>{SITE['name']} · <a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a> · <a href="mailto:{SITE['email']}">{SITE['email']}</a></p>"""
    return simple_page("en", "/terms/", "SMS Terms", body, index=True)


def llms_txt():
    lines = [f"# {SITE['name']}", "",
             f"> Two-person handyman crew based in {SITE['base_city']}, Florida, focused on oceanfront condo owners, many of them seasonal, from Bal Harbour and Sunny Isles Beach to Aventura and Hallandale Beach. Also serves homes and condos across all of Southeast Florida (Miami-Dade, Broward and Palm Beach counties). Photo report after every job; can work while the owner is away if the building allows access. English, Russian and Ukrainian.", "",
             f"- Phone / text: {SITE['phone_display']}", f"- Email: {SITE['email']}", f"- Hours: {SITE['hours_en']}",
             f"- Prices: flat price per task (furniture assembly is priced by the model, firm after a photo of the box label), visit minimum ${VM}; TV mounting $[W1] up to 55 inches, $[W1L] for 56-65 inches (concrete or metal studs +$[W1a]); bed frame assembly up to queen from $[A1] (king from $[A1k]), visit minimum with furniture $[MINF]; first small fix $[R1]; season open or close from $[H3]; Setup Day for people moving in: the two of us for up to 8 hours on site $[B4], Setup Half Day up to 4 hours $[B4h] (assembly, TVs, art, mirrors and curtains hung, everything placed, packaging out, vacuum, photo report).",
             "- Payment: card, Zelle, cash after the job.",
             "- Not offered: electrical, plumbing, permitted or structural work, jobs of $2,500 or more. Handyman service, not a contractor.",
             "- Areas: all of Southeast Florida (Miami-Dade, Broward and Palm Beach counties): " + ", ".join(ALL_CITIES) + ".", "", "## Services", ""]
    for s in SERVICES:
        lines.append(f"- [{s['en']['name']}]({SITE['domain']}{svc_url('en', s['slug'])}): {s['en']['answer']}")
    lines += ["", "## Areas", ""] + [f"- [{a['city']}]({SITE['domain']}{area_url('en', a['slug'])}): {a['en']['lead']}" for a in AREAS]
    lines += ["", "## Answers", ""] + [f"- [{a['en']['q']}]({SITE['domain']}{answer_url('en', a['slug'])}): {a['en']['a']}" for a in G.ANSWERS]
    lines += ["", "## City services", ""] + [f"- [{G.CS_T[sv]['en']['h1'].format(c=a['city'])}]({SITE['domain']}{cs_url('en', a['slug'], sv)})" for a in CS_AREAS for sv in G.CITY_SERVICES]
    lines += ["", "## Double Duty TV", "", f"- [{G.TV_HUB['en']['h1']}]({SITE['domain']}{tv_url('en')}): {G.TV_HUB['en']['lead']}"] + [f"- [{a['en']['q']}]({SITE['domain']}{tv_url('en', a['slug'])})" for a in G.TV_ARTICLES]
    lines += ["", "## Furniture we built and reviewed", ""] + [f"- [{r['en']['link']}]({SITE['domain']}{FR.url(sys.modules[__name__], 'en', r)}): {r['en']['lead']}" for r in FR.REVIEWS]
    lines += ["", "## Free tools", ""] + [f"- [{x['en']['h1']}]({SITE['domain']}{TL.url(sys.modules[__name__], 'en', x)}): {x['en']['desc']}" for x in TL.TOOLS]
    lines += ["", "## Guides from our own jobs", ""] + [f"- [{g['en']['link']}]({SITE['domain']}{GD.url(sys.modules[__name__], 'en', g)}): {g['en']['lead']}" for g in GD.GUIDES]
    lines += ["", "## Newsletter", "", f"- [{NL.W['en']['title']}]({SITE['domain']}/newsletter/): {NL.W['en']['desc']}"] if SITE["newsletter"] else []
    lines += ["", "## Reviews (verbatim, from our public profiles)", ""] + [f'- "{txt}" — {who}, {src}' for txt, who, src in REVIEWS]
    lines += ["", "## Profiles", ""] + [f"- {n}: {u}" for n, u in profiles() + socials()]
    lines += ["", "## Other languages", "", f"- [Русская версия]({SITE['domain']}/ru/)", f"- [Українська версія]({SITE['domain']}/uk/)", f"- [Versión en español]({SITE['domain']}/es/)"]
    return "\n".join(lines) + "\n"


def gift_page(page="gift.html"):
    g = SITE["gift"]
    assert 0 < g["small_usd"] < g["big_usd"] and g["small_min_usd"] < g["big_min_usd"] and g["small_usd"] < g["small_min_usd"]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", page), encoding="utf-8") as f:
        html = f.read()
    for key, val in (("__SMALL_MIN__", g["small_min_usd"]), ("__BIG_MIN__", g["big_min_usd"]),
                     ("__SMALL__", g["small_usd"]), ("__BIG__", g["big_usd"]), ("__DAYS__", g["valid_days"])):
        html = html.replace(key, str(val))
    assert "__" not in html.replace("__name__", "")
    return html


DEMO = "/demo/k7wq2hd9xv/"  # client journey with an invented client, to show people before launch


def demo_pages():
    """index.html is the path from the request to the payment, home.html (when it exists) is everything after it."""
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "demo")
    pages = {}
    for name, rel in (("index.html", DEMO), ("home.html", DEMO + "home/")):
        path = os.path.join(src, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                pages[rel] = fill(f.read() if name == "index.html" else gift_page("demo/" + name))  # home.html also names the friend's gift
    return pages


def write(out, rel, content):
    p = os.path.join(out, rel.lstrip("/"))
    if p.endswith("/"):
        p += "index.html"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(fill(content))


OAUTH_CALLBACKS = ("/oauth/thumbtack/callback/", "/oauth/thumbtack/staging/callback/")


def oauth_callback_page():
    """Neutral landing for an OAuth redirect. The address carries a one-time code, so the page loads
    nothing from other hosts, sends no referrer, and drops the query from the address bar at once.
    The code exchange itself is not built yet."""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="robots" content="noindex, nofollow, noarchive">'
        '<meta name="referrer" content="no-referrer">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<script>if(location.search||location.hash){history.replaceState(null,"",location.pathname)}</script>'
        '<title>Connection | Double Duty Crew</title>'
        '<style>html{background:#f6f2ea;color:#14201f;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}'
        'body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px}'
        'main{max-width:34ch;text-align:center}h1{font-size:22px;font-weight:600;margin:0 0 8px}p{margin:0;color:#465652}</style>'
        '</head><body><main><h1>Double Duty Crew</h1>'
        '<p>The connection request was received. You can close this window.</p></main></body></html>\n'
    )


CHECK_AVIF = "AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAADrbWV0YQAAAAAAAAAhaGRscgAAAAAAAAAAcGljdAAAAAAAAAAAAAAAAAAAAAAOcGl0bQAAAAAAAQAAAB5pbG9jAAAAAEQAAAEAAQAAAAEAAAETAAAAJQAAAChpaW5mAAAAAAABAAAAGmluZmUCAAAAAAEAAGF2MDFDb2xvcgAAAABqaXBycAAAAEtpcGNvAAAAFGlzcGUAAAAAAAAACAAAAAgAAAAQcGl4aQAAAAADCAgIAAAADGF2MUOBAAwAAAAAE2NvbHJuY2x4AAEADQAGgAAAABdpcG1hAAAAAAAAAAEAAQQBAoMEAAAALW1kYXQSAAoIGAi/aICGg0IyFxrHh4XhzDDDAoAAAJA1jjwuU+uH4Mqw"


def check_page():
    """/check/: what this device answers to every question the home page's two animations ask before they play.
    For the owners, to find out why a phone shows stills. Sends nothing anywhere; noindex; no tags."""
    base = f'/film/{SITE["film"]["version"]}/{SITE["film"]["set"]}/{SITE["film"]["room"]}/'
    return (
        '<!doctype html><html lang="ru"><head><meta charset="utf-8">'
        '<meta name="robots" content="noindex, nofollow, noarchive">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Проверка анимаций | Double Duty Crew</title>'
        '<style>html{background:#14201f;color:#f6f2ea;font:16px/1.45 system-ui,-apple-system,sans-serif}'
        'body{margin:0;padding:20px 18px 40px}h1{font-size:20px;margin:0 0 4px}p{margin:0 0 14px;color:#b9c4c0}'
        'li{list-style:none;padding:9px 0;border-bottom:1px solid #2c3a38;display:flex;gap:10px;justify-content:space-between}'
        'ul{margin:0;padding:0}b{font-weight:600;text-align:right}.bad b{color:#ff8a70}.ok b{color:#9fe0b0}'
        '#sum{margin-top:16px;font-size:18px;color:#f6f2ea}</style></head><body>'
        '<h1>Проверка анимаций</h1><p>Сделай скриншот этого экрана, когда внизу появится итог.</p>'
        '<ul id="rows"></ul><p id="sum">Проверяю…</p>'
        '<script>(async function(){var rows=document.getElementById("rows"),bad=[];'
        'function row(name,val,ok){var li=document.createElement("li");if(ok!==null)li.className=ok?"ok":"bad";'
        'var s=document.createElement("span");s.textContent=name;var b=document.createElement("b");b.textContent=val;li.append(s,b);rows.append(li);'
        'if(ok===false)bad.push(name)}'
        'var ua=navigator.userAgent,m=ua.match(/OS (\\d+[_\\d]*) like Mac/)||ua.match(/Version\\/([\\d.]+)/);'
        'row("Система",(m?m[1].replace(/_/g,"."):"?")+(/CriOS|FxiOS|EdgiOS/.test(ua)?" (не Safari)":/Telegram|FBAN|Instagram|GSA/.test(ua)?" (встроенный браузер)":""),null);'
        'row("Экран",innerWidth+"×"+innerHeight+" @"+devicePixelRatio,null);'
        'var rm=matchMedia("(prefers-reduced-motion: reduce)").matches;row("«Уменьшение движения»",rm?"ВКЛЮЧЕНО":"выключено",!rm);'
        'var c=navigator.connection||{};var slow=!!c.saveData||/2g|3g/.test(c.effectiveType||"");'
        'row("Экономия трафика",c.saveData?"включена":(c.effectiveType||"не сообщает"),!slow);'
        'var mem=navigator.deviceMemory,cpu=navigator.hardwareConcurrency;row("Память / ядра",(mem||"?")+" / "+(cpu||"?"),!((mem&&mem<=2)||(cpu&&cpu<=2)));'
        'function gl(strict){try{return !!document.createElement("canvas").getContext("webgl2",{failIfMajorPerformanceCaveat:strict})}catch(e){return false}}'
        'var g1=gl(true),g2=gl(false);row("3D-графика (WebGL2)",g1?"есть":g2?"только медленная":"НЕТ",g1);'
        'row("Распаковка (DecompressionStream)","DecompressionStream" in window?"есть":"НЕТ","DecompressionStream" in window);'
        'row("WebAssembly",typeof WebAssembly==="object"?"есть":"нет (похоже на режим блокировки)",typeof WebAssembly==="object");'
        'function img(src){return new Promise(function(ok){var i=new Image();i.onload=function(){ok(i.naturalWidth>0)};i.onerror=function(){ok(false)};i.src=src})}'
        'var av=await img("data:image/avif;base64,' + CHECK_AVIF + '");row("Картинки AVIF",av?"открываются":"НЕ открываются",av);'
        'var fps=await new Promise(function(ok){var n=0,t0=performance.now();function f(t){n++;if(t-t0<1000)requestAnimationFrame(f);else ok(Math.round(n*1000/(t-t0)))}requestAnimationFrame(f)});'
        'row("Кадров в секунду",String(fps),fps>=45?true:fps>=24?null:false);if(fps<45&&fps>=24)rows.lastChild.lastChild.textContent=fps+" (похоже на режим энергосбережения)";'
        'var base="' + base + '",webp=false,mbit=0,st="";'
        'try{var t0=performance.now(),r=await fetch(base+"sp0.webp?x="+Date.now(),{cache:"no-store"});st=r.status;var bl=await r.blob();'
        'mbit=bl.size*8/1e6/((performance.now()-t0)/1000);'
        'try{if(typeof createImageBitmap==="function"){var bm=await createImageBitmap(bl);webp=bm.width>0}else webp=await img(URL.createObjectURL(bl))}catch(e){webp=await img(URL.createObjectURL(bl))}}catch(e){st="ошибка: "+e.message}'
        'row("Кадры фильма с сервера",st===200?"приходят":"НЕ приходят ("+st+")",st===200);'
        'row("Кадры фильма открываются",webp?"да":"НЕТ",webp);'
        'row("Скорость на кадрах",mbit?mbit.toFixed(1)+" Мбит/с":"?",mbit>=4);'
        'document.getElementById("sum").textContent=bad.length?"Мешает: "+bad.join("; "):"Помех не найдено: анимации должны играть."})()</script>'
        '</body></html>\n'
    )


def main(out):
    _me = sys.modules[__name__]
    check_sources()
    AV.check({a["slug"] for a in G.ANSWERS})
    AC.check({a["slug"] for a in G.ANSWERS})
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    urls = []
    for lang in LANGS:
        home = home_v2(lang)
        # v2.css counts on safe-area insets, and they are zero without this: PR 182 set it in the template only and the live page never had it.
        assert re.search(r'<meta name="viewport" content="[^"]*viewport-fit=cover', home), f"home page {lang}: no viewport-fit=cover"
        write(out, T[lang]["home"], home); urls.append(T[lang]["home"])
        for s in SERVICES:
            write(out, svc_url(lang, s["slug"]), service_page(lang, s)); urls.append(svc_url(lang, s["slug"]))
    for a in ADS_PAGES.values():  # ads only: not in urls, so not in the sitemap
        write(out, ads_url(a["slug"]), ads_page(a))
    import puzzles
    for rel, page in puzzles.pages(sys.modules[__name__]).items():
        write(out, rel, page)  # unlisted until "on" in puzzles.json
        urls += [rel] if puzzles.ON else []
    for f in puzzles.FILES:
        shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
    shutil.copytree(puzzles.DIR, os.path.join(out, "puzzles"), dirs_exist_ok=True)  # our own 3D, sources in src/puzzles_3d/
    import room_week
    for rel, page in room_week.pages(sys.modules[__name__]).items():
        write(out, rel, page)  # unlisted until "on" in room_week.json
        urls += [rel] if room_week.ON else []
    for f in room_week.FILES:
        shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
    shutil.copytree(room_week.DIR, os.path.join(out, "room-week"), dirs_exist_ok=True)  # our own 3D, sources in src/room_week_3d/
    import memory_wall
    write(out, memory_wall.URL, memory_wall.page(sys.modules[__name__]))  # unlisted and closed until "on" in memory_wall.json
    import photo_wall
    write(out, photo_wall.URL, photo_wall.page(sys.modules[__name__]))  # unlisted and closed until "on" in photo_wall.json
    import pullout_shelves
    write(out, pullout_shelves.URL, pullout_shelves.page(sys.modules[__name__]))  # unlisted and closed until "on" in pullout_shelves.json
    import condo_watch
    write(out, condo_watch.URL, condo_watch.page(sys.modules[__name__]))  # unlisted and closed until "on" in condo_watch.json
    import seasons
    write(out, seasons.URL, seasons.page(sys.modules[__name__]))  # an unlisted sample: the same wall, dressed by the calendar
    for a in AREAS:
        for lang in LANGS:
            write(out, area_url(lang, a["slug"]), area_page(lang, a)); urls.append(area_url(lang, a["slug"]))
    for lang in LANGS:
        write(out, answer_url(lang), answers_hub(lang)); urls.append(answer_url(lang))
        for a in G.ANSWERS:
            write(out, answer_url(lang, a["slug"]), answer_page(lang, a)); urls.append(answer_url(lang, a["slug"]))
        for a in AREAS:
            for sv in G.CITY_SERVICES:
                if a in CS_AREAS:
                    write(out, cs_url(lang, a["slug"], sv), city_service_page(lang, a, sv)); urls.append(cs_url(lang, a["slug"], sv))
                else:  # merged into the city page: keep old links working, out of the index
                    write(out, cs_url(lang, a["slug"], sv), moved_page(area_url(lang, a["slug"])))
        write(out, tv_url(lang), tv_hub(lang)); urls.append(tv_url(lang))
        for a in G.TV_ARTICLES:
            write(out, tv_url(lang, a["slug"]), tv_article(lang, a)); urls.append(tv_url(lang, a["slug"]))
        write(out, FR.hub_url(_me, lang), FR.hub(_me, lang)); urls.append(FR.hub_url(_me, lang))
        for r in FR.REVIEWS:
            write(out, FR.url(_me, lang, r), FR.page(_me, lang, r)); urls.append(FR.url(_me, lang, r))
        for g in GD.GUIDES:
            write(out, GD.url(_me, lang, g), GD.page(_me, lang, g)); urls.append(GD.url(_me, lang, g))
        for tool in TL.TOOLS:
            write(out, TL.url(_me, lang, tool), TL.page(_me, lang, tool)); urls.append(TL.url(_me, lang, tool))
        if SITE["newsletter"]:
            write(out, NL.url(_me, lang), NL.page(_me, lang)); urls.append(NL.url(_me, lang))
            write(out, NL.url(_me, lang) + "letter/", NL.letter(_me, lang))  # opened from our letters, not in the sitemap
    for lang in LANGS:
        write(out, PREFIX[lang] + "/review/", review_page(lang))
    # v2.js carries three.js packed inside for a three-file preview. The site serves it as a file of its own,
    # fetched only when the 3D scene starts, so the page script is a third of the size.
    v2 = open(os.path.join(here, "static", "v2.js"), encoding="utf-8").read()
    i, j = v2.index("function packedThree(){return '"), v2.rindex("'}")
    lic = v2[v2.rindex("/*", 0, i):i]
    packed = v2[i + len("function packedThree(){return '"):j]
    import base64, gzip
    with open(os.path.join(out, "three.module.min.js"), "wb") as f:
        f.write(lic.replace("Embedded fallback for a three-file preview. ", "").replace("ESM, gzip.", "ESM.").encode() + gzip.decompress(base64.b64decode(packed)))
    write(out, "/v2.js", v2[:v2.rindex("/*", 0, i)] + "function packedThree(){return ''}" + v2[j + 2:])  # its texts name prices
    LK.check(_ME, set(urls))
    for f in ("styles.css", "app.js", "track.js", "photos.js", "photos.css", "ask.css", "ask.js", "lp.css", "lp.js", "mw.css", "mw.js", "fw.css", "fw.js", "ks.css", "ks.js", "cw.css", "cw.js", "season.css", "season.js", "v2.css", "foot.css", "film.css", "film.js", "film-service.css", "film-fraunces.woff2", "film-fraunces-OFL.txt", "coast.css", "coast.js", "favicon.svg", "og.png", "apple-touch-icon.png"):
        shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
    for f in NL.FILES if SITE["newsletter"] else ():
        shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
    shutil.copytree(os.path.join(here, "static", "work"), os.path.join(out, "work"), dirs_exist_ok=True)
    shutil.copytree(os.path.join(here, "static", "lp"), os.path.join(out, "lp"), dirs_exist_ok=True)  # stock photos of the ad pages, sources in src/lp_photos.json
    shutil.copytree(os.path.join(here, "static", "furniture-reviews"), os.path.join(out, "furniture-reviews"), dirs_exist_ok=True)  # our own photos of the pieces we reviewed
    shutil.copytree(os.path.join(here, "static", "guides"), os.path.join(out, "guides"), dirs_exist_ok=True)  # our own photos of the jobs in the guides
    shutil.copytree(os.path.join(here, "static", "leaf-wall"), os.path.join(out, "leaf-wall"), dirs_exist_ok=True)  # the 3D scene of the wallpaper guide, our own pattern, sources in src/leaf_wall_3d/
    shutil.copytree(os.path.join(here, "static", "seasons"), os.path.join(out, "seasons"), dirs_exist_ok=True)  # scenes and stories, stock photos, sources in src/seasons.json
    shutil.copytree(os.path.join(here, "static", "pick"), os.path.join(out, "pick"), dirs_exist_ok=True)  # pictures of the request form, our own 3D
    shutil.copytree(os.path.join(here, "static", "rooms"), os.path.join(out, "rooms"), dirs_exist_ok=True)  # the rooms of the home plan: empty room + one layer per thing
    shutil.copytree(os.path.join(here, "static", "mw"), os.path.join(out, "mw"), dirs_exist_ok=True)  # the memory wall's room and sample photos
    shutil.copytree(os.path.join(here, "static", "fw"), os.path.join(out, "fw"), dirs_exist_ok=True)  # the photo wall's sample pictures, Pexels, see README
    shutil.copytree(os.path.join(here, "static", "ks"), os.path.join(out, "ks"), dirs_exist_ok=True)  # the kitchen of the pull-out shelves page, our own 3D, see README
    os.makedirs(os.path.join(out, "coast"))
    for f in COAST_PICS:
        shutil.copy(os.path.join(_COAST_DIR, f), os.path.join(out, "coast", f))
    if AV.shown():  # the files of the answer videos ship only when a page needs them
        for f in ("av.css", "av.js"):
            shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
        os.makedirs(os.path.join(out, "av"))
        for shown in AV.shown():
            shutil.copy(os.path.join(AV.POSTERS, AV.poster(*shown)), os.path.join(out, "av"))
    if AC.shown():
        shutil.copy(os.path.join(here, "static", "ac.css"), os.path.join(out, "ac.css"))
        for c in AC.shown():
            os.makedirs(os.path.join(out, "ac", c["code"]))
            for f in AC.files(c):
                shutil.copy(os.path.join(AC.SLIDES, f), os.path.join(out, "ac", f))
    shutil.copytree(os.path.join(here, "static", "fonts"), os.path.join(out, "fonts"), dirs_exist_ok=True)
    write(out, "/llms.txt", llms_txt())
    write(out, "/robots.txt", "User-agent: *\nAllow: /\nDisallow: /review/\nDisallow: /ru/review/\nDisallow: /uk/review/\nDisallow: /j/\nDisallow: /pay/\nDisallow: /money/\nDisallow: /hq/\nDisallow: /lens/\nDisallow: /gift/\nDisallow: /demo/\n\n"
          + "".join(f"User-agent: {b}\nAllow: /\nDisallow: /j/\n\n" for b in ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended", "Applebot-Extended"))
          + f"Sitemap: {SITE['domain']}/sitemap.xml\n")
    today = datetime.date.today().isoformat()
    groups = [{l: T[l]["home"] for l in LANGS}] + [{l: svc_url(l, sv["slug"]) for l in LANGS} for sv in SERVICES] + [{l: area_url(l, a["slug"]) for l in LANGS} for a in AREAS]
    groups += [{l: answer_url(l) for l in LANGS}] + [{l: answer_url(l, a["slug"]) for l in LANGS} for a in G.ANSWERS]
    groups += [{l: cs_url(l, a["slug"], sv) for l in LANGS} for a in CS_AREAS for sv in G.CITY_SERVICES]
    groups += [{l: FR.hub_url(_me, l) for l in LANGS}] + [{l: FR.url(_me, l, r) for l in LANGS} for r in FR.REVIEWS]
    groups += [{l: GD.url(_me, l, g) for l in LANGS} for g in GD.GUIDES]
    groups += [{l: TL.url(_me, l, tool) for l in LANGS} for tool in TL.TOOLS]
    groups += [{l: tv_url(l) for l in LANGS}] + [{l: tv_url(l, a["slug"]) for l in LANGS} for a in G.TV_ARTICLES]
    groups += [{l: NL.url(_me, l) for l in LANGS}] if SITE["newsletter"] else []
    groups += [{l: puzzles.url(_me, l, p) for l in LANGS} for p in ("", *puzzles.SLUG)] if puzzles.ON else []
    groups += [{l: room_week.url(_me, l) for l in LANGS}] if room_week.ON else []
    sm = ""
    for g in groups:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE["domain"]}{g[l]}"/>' for l in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE["domain"]}{g["en"]}"/>'
        for l in LANGS:
            sm += f'<url><loc>{SITE["domain"]}{g[l]}</loc><lastmod>{today}</lastmod>{alts}</url>'
    assert len(groups) * len(LANGS) == len(urls)
    write(out, "/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{sm}</urlset>\n')
    for u in OAUTH_CALLBACKS:
        write(out, u, oauth_callback_page())
    write(out, "/check/", check_page())
    write(out, "/privacy/", privacy_page())
    write(out, "/terms/", terms_page())
    for f in sorted(os.listdir(os.path.join(here, "verify"))):  # search-engine ownership files, served from the site root
        shutil.copy(os.path.join(here, "verify", f), os.path.join(out, f))
    jobs = os.path.join(here, "jobs")  # sealed crew job cards (src/seal_job.py), unlisted
    if os.path.isdir(jobs):
        shutil.copytree(jobs, os.path.join(out, "j"))
    write(out, "/gift/", gift_page())  # friend gift, unlisted
    for rel, page in demo_pages().items():
        write(out, rel, page)  # unlisted demo
    shutil.copytree(os.path.join(here, "static", "probe"), os.path.join(out, "demo", "probe"))  # what the browser of display glasses can do: a test page for the owner, unlisted
    os.makedirs(os.path.join(out, "pay"))  # card payment with a tip; talks to worker/src/pay.js
    shutil.copy(os.path.join(here, "static", "pay.html"), os.path.join(out, "pay", "index.html"))
    os.makedirs(os.path.join(out, "money"))  # the crew's sealed money page; worker/src/money.js
    shutil.copy(os.path.join(here, "static", "money.html"), os.path.join(out, "money", "index.html"))
    os.makedirs(os.path.join(out, "money", "v2"))  # its new look, unlisted and empty until HQ sends the part it draws
    shutil.copy(os.path.join(here, "static", "money-v2.html"), os.path.join(out, "money", "v2", "index.html"))
    os.makedirs(os.path.join(out, "hq"))  # the partners' HQ behind passwords; worker/src/hq.js
    shutil.copy(os.path.join(here, "static", "hq.html"), os.path.join(out, "hq", "index.html"))
    os.makedirs(os.path.join(out, "hq", "how"))  # how to put it on the phone's home screen
    shutil.copy(os.path.join(here, "static", "hq-how.html"), os.path.join(out, "hq", "how", "index.html"))
    write(out, "/prices.json", json.dumps(P, indent=1) + "\n")  # HQ reads it every hour to compare the live site with the menu
    write(out, "/404.html", not_found())
    write(out, "/CNAME", "doubledutycrew.com\n")
    write(out, "/.nojekyll", "")
    print(f"built {len(urls)} pages into {out}")


if __name__ == "__main__":
    main(sys.argv[1])
    # The question list for the content factory stays in the repository, not on the site: geo/ANSWER-LAYER.md
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "geo", "questions.json"), "w", encoding="utf-8") as f:
        f.write(fill(json.dumps(AV.questions(G.ANSWERS, SITE["domain"], AC.CAROUSELS), ensure_ascii=False, indent=1)) + "\n")
