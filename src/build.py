#!/usr/bin/env python3
"""Static site generator for doubledutycrew.com. One config, EN + RU, no deps.

Usage: python3 build.py OUT_DIR
"""
import hashlib as _h
import json
import os
import shutil
import sys

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
ASSET_V = _h.sha1(b"".join(open(os.path.join(_STATIC, f), "rb").read() for f in ("styles.css", "app.js"))).hexdigest()[:8]
from html import escape

SITE = {
    "name": "Double Duty Crew",
    "domain": "https://doubledutycrew.com",
    "phone_display": "(754) 231-0767",
    "phone_e164": "+17542310767",
    "email": "doubledutycrew@gmail.com",
    "base_city": "Hallandale Beach",
    "region": "FL",
    "hours_en": "Every day, 8 am – 8 pm. Same-day visits when the schedule allows.",
    "hours_ru": "Каждый день, 8:00–20:00. В тот же день, если есть окно.",
    "opening": "Mo-Su 08:00-20:00",
    # Fill in when known. Empty values are skipped everywhere.
    "google_review_url": "",  # from GBP after verification: "Ask for reviews" link
    "google_profile_url": "",
    "thumbtack_url": "",
    "yelp_url": "",
    "facebook_url": "https://www.facebook.com/profile.php?id=61597432566043",
    "nextdoor_url": "https://nextdoor.com/page/double-duty-crew-oakland-park-fl/",
    "insured": False,  # True once GL insurance is active: shows COI line
    "rate_one": 65,
    "rate_two": 110,
    "min_hours": 2,
}

CITIES = [
    "Bal Harbour", "Sunny Isles Beach", "Golden Beach", "Aventura", "Hallandale Beach",
    "Surfside", "Miami Beach", "Hollywood", "Fort Lauderdale", "North Miami Beach",
    "Dania Beach", "Pembroke Pines",
]

R1, R2, MH = SITE["rate_one"], SITE["rate_two"], SITE["min_hours"]

SERVICES = [
    {
        "slug": "furniture-assembly",
        "icon": "box",
        "price_from": R1,
        "unit": "hour",
        "en": {
            "name": "Furniture assembly",
            "short": "IKEA, Wayfair, Amazon: beds, wardrobes, desks, cribs, patio sets.",
            "answer": f"Furniture assembly in {SITE['base_city']} and nearby costs ${R1} per hour with a {MH}-hour minimum. Most IKEA beds take 1–2 hours; a PAX wardrobe takes 2–4 hours.",
            "do": ["IKEA, Wayfair, Amazon, West Elm and similar flat-pack furniture", "Beds, wardrobes, dressers, desks, bookcases, cribs", "Wall anchoring of tall furniture (tip-over safety)", "Patio and balcony furniture", "Packaging broken down and taken to your building's trash room"],
            "faq": [("Do I need to be home?", "Someone has to let us in and check the result. You don't need to watch us work."), ("Do you bring tools?", "Yes. Drills, bits, anchors and levels come with us. You only provide the furniture.")],
        },
        "ru": {
            "name": "Сборка мебели",
            "short": "IKEA, Wayfair, Amazon: кровати, шкафы, столы, детские кроватки, мебель для балкона.",
            "answer": f"Сборка мебели в {SITE['base_city']} и рядом — ${R1} в час, минимум {MH} часа. Кровать IKEA обычно 1–2 часа, шкаф PAX 2–4 часа.",
            "do": ["Мебель IKEA, Wayfair, Amazon, West Elm и похожая", "Кровати, шкафы, комоды, столы, стеллажи, кроватки", "Крепление высокой мебели к стене от опрокидывания", "Мебель для патио и балкона", "Упаковку разбираем и относим в мусорную комнату здания"],
            "faq": [("Нужно ли быть дома?", "Кто-то должен открыть дверь и принять работу. Стоять рядом не нужно."), ("Инструмент ваш?", "Да, всё привозим с собой. От вас только мебель.")],
        },
    },
    {
        "slug": "tv-mounting",
        "icon": "tv",
        "price_from": 149,
        "unit": "job",
        "en": {
            "name": "TV & wall mounting",
            "short": "TVs, shelves, mirrors, art, curtain rods and blinds, on drywall or concrete.",
            "answer": f"TV mounting in {SITE['base_city']} starts at $149 for one TV up to 65 inches on your mount. We drill concrete walls, which most South Florida condos have.",
            "do": ["TVs up to 85 inches, fixed, tilting or full-motion mounts", "Concrete, block and drywall walls", "Shelves, mirrors, art, gallery walls", "Curtain rods, blinds and shades", "Cable covers on the wall surface"],
            "dont": ["Relocating or adding electrical outlets inside the wall: that needs a licensed electrician"],
            "faq": [("Can you hide the wires?", "We run them in a paintable cover on the wall surface. Running wires inside the wall or adding an outlet is electrical work, and we don't do it."), ("Do you sell mounts?", "We can pick one up for you at cost, or install yours.")],
        },
        "ru": {
            "name": "Монтаж ТВ и навеска",
            "short": "Телевизоры, полки, зеркала, картины, карнизы и жалюзи — на гипсокартон и бетон.",
            "answer": f"Повесить телевизор в {SITE['base_city']} — от $149 за один ТВ до 65 дюймов на вашем кронштейне. Сверлим бетон, он в большинстве кондо Южной Флориды.",
            "do": ["Телевизоры до 85 дюймов: фиксированные, наклонные, поворотные кронштейны", "Стены из бетона, блока и гипсокартона", "Полки, зеркала, картины, фотостены", "Карнизы, жалюзи, шторы", "Кабель-каналы по стене"],
            "dont": ["Переносить или добавлять розетки в стене: это работа лицензированного электрика"],
            "faq": [("Спрячете провода?", "Уложим в кабель-канал по стене, его можно покрасить. Провода внутри стены и новые розетки — работа электрика, мы её не делаем."), ("Кронштейн купите?", "Можем купить по цене магазина или повесить ваш.")],
        },
    },
    {
        "slug": "heavy-lifting",
        "icon": "lift",
        "price_from": R2,
        "unit": "hour",
        "en": {
            "name": "Heavy lifting & loading help",
            "short": "Two strong hands: rearrange rooms, carry to storage, load or unload your truck or container.",
            "answer": f"A two-person crew for heavy lifting costs ${R2} per hour with a {MH}-hour minimum. We carry, rearrange and load; we don't transport items in our vehicle.",
            "do": ["Rearranging furniture inside your home or condo", "Carrying items to and from a storage unit in your building", "Loading or unloading a rental truck or portable container you booked", "Getting a new sofa, mattress or appliance into place", "Taking old furniture down to the curb or trash room"],
            "dont": ["Transporting your belongings in our vehicle", "Disconnecting gas, water or electrical appliances"],
            "faq": [("Do you bring a truck?", "No. We are the labor. You rent the truck or container, we load and unload it."), ("Can you book the service elevator?", "Your building books it; we'll tell you how much time to reserve.")],
        },
        "ru": {
            "name": "Тяжёлое: поднять, переставить, погрузить",
            "short": "Две пары сильных рук: переставить мебель, отнести в сторедж, загрузить или разгрузить ваш трак.",
            "answer": f"Бригада из двух человек — ${R2} в час, минимум {MH} часа. Носим, переставляем и грузим; в своей машине вещи не перевозим.",
            "do": ["Перестановка мебели в доме или кондо", "Отнести вещи в сторедж здания и обратно", "Загрузка и разгрузка арендованного вами трака или контейнера", "Занести и поставить новый диван, матрас, технику", "Вынести старую мебель к мусорке"],
            "dont": ["Перевозка ваших вещей в нашей машине", "Отключение газа, воды или электрики у техники"],
            "faq": [("Своя машина есть?", "Мы — рабочие руки. Трак или контейнер арендуете вы, мы грузим и разгружаем."), ("Грузовой лифт закажете?", "Его бронирует здание; скажем, на сколько времени брать.")],
        },
    },
    {
        "slug": "small-repairs",
        "icon": "wrench",
        "price_from": R1,
        "unit": "hour",
        "en": {
            "name": "Small home repairs",
            "short": "Drywall patches, re-caulking, sticky doors, cabinet hinges, weatherstripping, hardware.",
            "answer": f"Small repairs cost ${R1} per hour with a {MH}-hour minimum. Send a photo of the list and we'll tell you how many hours it takes before we come.",
            "do": ["Drywall holes and dents patched and sanded", "Bathtub, shower and kitchen re-caulking", "Doors that stick or don't latch, cabinet hinges, drawer slides", "Weatherstripping, door sweeps, peepholes, door stops", "Grab bars, towel bars, hooks and other hardware"],
            "dont": ["Electrical work of any kind beyond changing a light bulb", "Plumbing work: leaks, pipes, toilets, water heaters", "Any job over $2,500, structural work or work that needs a permit"],
            "faq": [("Can you do a whole punch list in one visit?", "Yes. Text us the list with photos and we'll quote the hours."), ("Do you paint?", "Touch-ups after our own patches, yes. Whole rooms, not yet.")],
        },
        "ru": {
            "name": "Мелкий ремонт",
            "short": "Дыры в гипсокартоне, замена герметика, заедающие двери, петли шкафов, уплотнители, фурнитура.",
            "answer": f"Мелкий ремонт — ${R1} в час, минимум {MH} часа. Пришлите фото списка, и мы скажем, сколько часов это займёт, до приезда.",
            "do": ["Заделать дыры и вмятины в гипсокартоне", "Заменить герметик у ванны, душа, на кухне", "Заедающие двери, петли шкафов, направляющие ящиков", "Уплотнители, пороги, глазки, стопоры", "Поручни, полотенцесушители, крючки и фурнитура"],
            "dont": ["Электрика, кроме замены лампочки", "Сантехника: протечки, трубы, унитазы, бойлеры", "Работы дороже $2,500, несущие конструкции и всё, что требует разрешения"],
            "faq": [("Можно весь список за один приезд?", "Да. Пришлите список с фото, назовём часы."), ("Красите?", "Подкрашиваем свои заделки. Целые комнаты пока нет.")],
        },
    },
    {
        "slug": "home-setup",
        "icon": "home",
        "price_from": 295,
        "unit": "package",
        "en": {
            "name": "Snowbird open, close & storm prep",
            "short": "Your unit ready before you land, closed right when you leave, and storm-ready in between. Photo report every time.",
            "answer": "Opening or closing your unit starts at $295 for 3 hours of one pro: assembly, hanging, AC filter and smoke-detector batteries changed, and a photo report for you or your manager.",
            "do": ["Unbox and assemble furniture", "Hang TVs, art, mirrors and curtains", "Replace the AC air filter and smoke-detector batteries", "Walk-through with photos of anything that needs a licensed pro", "Closing checklist when you leave: water off, AC set, fridge and balcony handled", "Storm prep: balcony furniture brought inside, windows and doors checked"],
            "dont": ["AC repair, plumbing or electrical repairs: we flag them and you call a licensed pro"],
            "faq": [("I'm not in Florida yet. Can you do it before I arrive?", "Yes, if the building lets us in. You get photos of every step."), ("Is it a fixed price?", "$295 covers 3 hours. Extra time is billed hourly, and we tell you before going over.")],
        },
        "ru": {
            "name": "Открыть и закрыть сезон, подготовка к шторму",
            "short": "Квартира готова к вашему прилёту, правильно закрыта при отъезде и готова к шторму. Фотоотчёт каждый раз.",
            "answer": "Открыть или закрыть сезон — от $295 за 3 часа мастера: сборка, навеска, замена фильтра кондиционера и батареек в датчиках дыма, фотоотчёт вам или вашему менеджеру.",
            "do": ["Распаковать и собрать мебель", "Повесить ТВ, картины, зеркала, шторы", "Заменить фильтр кондиционера и батарейки датчиков дыма", "Обход с фото всего, где нужен лицензированный мастер", "Чек-лист при отъезде: вода перекрыта, кондиционер выставлен, холодильник и балкон в порядке", "Перед штормом: мебель с балкона внутрь, окна и двери проверены"],
            "dont": ["Ремонт кондиционера, сантехники и электрики: отметим и подскажем вызвать специалиста"],
            "faq": [("Я ещё не во Флориде. Можно до приезда?", "Да, если здание нас пустит. Фото каждого шага пришлём."), ("Цена фиксированная?", "$295 — это 3 часа. Дальше почасово, и предупредим заранее.")],
        },
    },
]

T = {
    "en": {
        "ask_h": "What needs fixing?",
        "ask_p": "A two-person crew for oceanfront condos from Bal Harbour to Hallandale. English and Russian. Tap a job or type your own, we usually text back a price within the hour.",
        "ask_ph": "e.g. assemble a crib and mount a 65\" TV",
        "ask_btn": "Text it to us",
        "ask_chips": ["Mount a TV", "Assemble furniture", "Hang art or mirrors", "Open my unit for the season", "Storm prep", "Small repair", "Heavy lifting"],
        "plates": ["Two pros.", "One call."],
        "from_line": f"Upfront price before we start · from ${R1}/hour · photo report after every job",
        "slogan": ["Assembled.", "Mounted.", "Carried.", "Fixed."],
        "condo_h": "Made for oceanfront condo owners",
        "condo_p": "Our home turf is the towers from Bal Harbour and Sunny Isles to Aventura and Hallandale. Many owners here live abroad or up north part of the year, so we work the way you and your building need.",
        "condo": [("Building rules first", "Service elevator, loading hours and quiet hours: we book and follow them."), ("Floors and halls protected", "Covers down before tools out. Packaging leaves with us."), ("Snowbird open and close", "We get the unit ready before you fly in and check it when you leave, with photos."), ("Not in Florida yet?", "Leave our name at the front desk. You get a photo of every step.")],
        "lang": "en", "home": "/", "other": "/ru/", "other_label": "Русский",
        "title": f"Condo handyman in Sunny Isles, Aventura, Bal Harbour & Hallandale | {SITE['name']}",
        "desc": f"Two-person handyman crew for condo owners in Sunny Isles, Aventura, Bal Harbour and Hallandale Beach. TV mounting, assembly, snowbird open and close, storm prep. Upfront prices, photo reports, English and Russian. {SITE['phone_display']}.",
        "tagline": "Two pros. One call. Every small job done right.",
        "hero_h": f"Handyman crew in {SITE['base_city']} that shows up and finishes",
        "hero_p": f"Furniture assembly, TV mounting, heavy lifting and small repairs across South Florida within 50 miles of {SITE['base_city']}. Clear hourly prices. Text us a photo, get a price.",
        "text_btn": "Text us a photo", "call_btn": "Call", "quote_btn": "Get a price",
        "from": "from", "per_hour": "/hour", "per_job": "per TV", "per_package": "package",
        "min": f"{MH}-hour minimum",
        "services_h": "What we do", "more": "Details",
        "how_h": "How it works",
        "how": [("Text a photo", "Send a photo of the job and your city. Russian or English."), ("Get a price", "We reply with an hourly estimate and a time slot, usually within an hour."), ("Done and cleaned up", "We finish, clean up, take an after photo, and you pay when you're happy.")],
        "areas_h": "Where we work",
        "areas_p": f"Within 50 miles of {SITE['base_city']}: Broward, Miami-Dade and south Palm Beach.",
        "promise_h": "How we work in your home",
        "promise": ["Price agreed in writing before we start", "We text when we are on the way, and we are on time", "Shoe covers on, floors and elevator protected", "The same two people every visit, so you know who is in your home", "Packaging taken away, everything wiped down", "Before and after photos sent to you or your manager", "Pay by card, Zelle or cash after the job"],
        "insured": "Insured. Certificate of insurance (COI) for your building on request.",
        "reviews_h": "Reviews",
        "reviews_p": "We are a new crew and we only show real reviews from real clients. See them on our profiles:",
        "dont_h": "What we don't do",
        "dont": ["Electrical or plumbing work", "Jobs over $2,500, structural work or anything that needs a permit", "We are a handyman service, not a contractor"],
        "faq_h": "Questions",
        "faq": [
            ("How much does a handyman cost in Hallandale Beach?", f"${R1} per hour for one pro and ${R2} per hour for a two-person crew, with a {MH}-hour minimum. TV mounting starts at $149."),
            ("Do you speak Russian?", "Yes. English and Russian."),
            ("How fast can you come?", "Often the same or next day. Text us and we'll give you the nearest slot."),
            ("Which areas do you cover?", "Hallandale Beach, Aventura, Sunny Isles Beach, Hollywood, Dania Beach and the rest of Broward and north Miami-Dade, up to 50 miles."),
            ("How do I pay?", "Card, Zelle or cash, after the job is done."),
        ],
        "form_h": "Get a price",
        "form_p": "Fill this in and your phone opens a ready text to us. Attach a photo there.",
        "f_service": "Service", "f_city": "City", "f_when": "When", "f_details": "What needs doing", "f_name": "Your name",
        "f_when_opts": ["As soon as possible", "This week", "Next week", "Just pricing"],
        "f_other": "Something else", "f_send": "Open text message",
        "f_hint": f"On a computer? We'll open an email instead, or text {SITE['phone_display']} directly.",
        "msg_hi": "Hi Double Duty Crew!",
        "footer_area": f"Serving {SITE['base_city']}, FL and 50 miles around.",
        "back": "All services", "includes": "What's included", "excludes": "Not included",
        "review_h": "Thank you for choosing us",
        "review_p": "A short review helps a small crew more than any ad. It takes a minute.",
        "review_google": "Review us on Google", "review_tt": "Review us on Thumbtack",
        "review_none": "Our review links are being set up. Text us and we'll send the direct link.",
    },
    "ru": {
        "ask_h": "Что нужно сделать?",
        "ask_p": "Бригада из двух мастеров для кондо у океана от Bal Harbour до Hallandale. Говорим по-русски. Нажмите на задачу или напишите свою, обычно ответим ценой в течение часа.",
        "ask_ph": "например, собрать кроватку и повесить ТВ 65\"",
        "ask_btn": "Отправить нам",
        "ask_chips": ["Повесить ТВ", "Собрать мебель", "Картины и зеркала", "Открыть квартиру к сезону", "Подготовка к шторму", "Мелкий ремонт", "Тяжёлое"],
        "plates": ["Двое мастеров.", "Один звонок."],
        "from_line": f"Цена до начала работ · от ${R1}/час · фотоотчёт после каждой работы",
        "slogan": ["Собрали.", "Повесили.", "Занесли.", "Починили."],
        "condo_h": "Для владельцев кондо у океана",
        "condo_p": "Наш район: башни от Bal Harbour и Sunny Isles до Aventura и Hallandale. Многие владельцы здесь часть года живут в другой стране, поэтому работаем так, как удобно вам и вашему зданию.",
        "condo": [("Сначала правила здания", "Грузовой лифт, часы для работ и тишины: бронируем и соблюдаем."), ("Пол и коридоры под защитой", "Сначала укрытие, потом инструмент. Упаковку забираем."), ("Открыть и закрыть сезон", "Подготовим квартиру к вашему прилёту и проверим при отъезде, с фото."), ("Вы ещё не во Флориде?", "Оставьте наше имя на ресепшене. Пришлём фото каждого шага.")],
        "lang": "ru", "home": "/ru/", "other": "/", "other_label": "English",
        "title": f"Мастер для кондо в Sunny Isles, Aventura, Bal Harbour и Hallandale | {SITE['name']}",
        "desc": f"Бригада из двух мастеров в Hallandale Beach, Aventura, Sunny Isles, Hollywood. Сборка мебели, монтаж ТВ, тяжёлое, мелкий ремонт. ${R1}/час, цена заранее. Говорим по-русски. {SITE['phone_display']}.",
        "tagline": "Двое мастеров. Один звонок. Любая мелочь по дому.",
        "hero_h": "Мастер на час в Hallandale и Aventura, который приезжает и доделывает",
        "hero_p": f"Сборка мебели, монтаж ТВ, тяжёлое и мелкий ремонт в радиусе 50 миль от {SITE['base_city']}. Понятные цены. Пришлите фото — назовём цену. Говорим по-русски.",
        "text_btn": "Прислать фото", "call_btn": "Позвонить", "quote_btn": "Узнать цену",
        "from": "от", "per_hour": "/час", "per_job": "за ТВ", "per_package": "пакет",
        "min": f"минимум {MH} часа",
        "services_h": "Что делаем", "more": "Подробнее",
        "how_h": "Как это работает",
        "how": [("Фото задачи", "Пришлите фото и город. По-русски или по-английски."), ("Цена и время", "Ответим оценкой в часах и окном, обычно в течение часа."), ("Сделано и убрано", "Делаем, убираем, фото результата. Оплата, когда всё нравится.")],
        "areas_h": "Где работаем",
        "areas_p": f"В радиусе 50 миль от {SITE['base_city']}: Broward, Miami-Dade и юг Palm Beach.",
        "promise_h": "Как мы работаем у вас дома",
        "promise": ["Цена письменно до начала работ", "Пишем, когда выезжаем, и приезжаем вовремя", "Бахилы, защита пола и лифта", "Каждый раз одни и те же двое, вы знаете, кто у вас дома", "Упаковку забираем, всё протираем", "Фото до и после вам или вашему управляющему", "Оплата картой, Zelle или наличными после работы"],
        "insured": "Застрахованы. Сертификат страховки (COI) для вашего здания по запросу.",
        "reviews_h": "Отзывы",
        "reviews_p": "Мы новая бригада и показываем только настоящие отзывы реальных клиентов. Смотрите их в профилях:",
        "dont_h": "Чего не делаем",
        "dont": ["Электрика и сантехника", "Работы дороже $2,500, несущие конструкции и всё, что требует разрешения", "Мы сервис мастеров на час, а не подрядчик"],
        "faq_h": "Вопросы",
        "faq": [
            ("Сколько стоит мастер на час в Hallandale Beach?", f"${R1} в час за одного мастера и ${R2} в час за бригаду из двух, минимум {MH} часа. Монтаж ТВ — от $149."),
            ("Говорите по-русски?", "Да, по-русски и по-английски."),
            ("Как быстро приедете?", "Часто в тот же или на следующий день. Напишите — назовём ближайшее окно."),
            ("Какие районы?", "Hallandale Beach, Aventura, Sunny Isles Beach, Hollywood, Dania Beach и остальной Broward и север Miami-Dade, до 50 миль."),
            ("Как оплатить?", "Картой, Zelle или наличными после работы."),
        ],
        "form_h": "Узнать цену",
        "form_p": "Заполните — телефон откроет готовое сообщение нам. Фото прикрепите там же.",
        "f_service": "Услуга", "f_city": "Город", "f_when": "Когда", "f_details": "Что сделать", "f_name": "Имя",
        "f_when_opts": ["Как можно скорее", "На этой неделе", "На следующей неделе", "Пока только цена"],
        "f_other": "Другое", "f_send": "Открыть сообщение",
        "f_hint": f"С компьютера откроется письмо, или напишите на {SITE['phone_display']}.",
        "msg_hi": "Здравствуйте, Double Duty Crew!",
        "footer_area": f"Работаем в {SITE['base_city']}, FL и на 50 миль вокруг.",
        "back": "Все услуги", "includes": "Что входит", "excludes": "Что не входит",
        "review_h": "Спасибо, что выбрали нас",
        "review_p": "Короткий отзыв помогает маленькой бригаде больше любой рекламы. Это минута.",
        "review_google": "Отзыв в Google", "review_tt": "Отзыв в Thumbtack",
        "review_none": "Ссылки на отзывы настраиваются. Напишите нам — пришлём прямую ссылку.",
    },
}

ICONS = {
    "box": '<path d="M3 7l9-4 9 4-9 4-9-4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/>',
    "tv": '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "lift": '<path d="M4 20h16"/><rect x="6" y="9" width="12" height="8" rx="1"/><path d="M9 9V6a3 3 0 016 0v3"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 01-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 005.4-5.4l-2.5 2.5-2.4-.6-.6-2.4 2.5-2.5z"/>',
    "home": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
}


def icon(name):
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def price_label(s, t):
    unit = {"hour": t["per_hour"], "job": " " + t["per_job"], "package": " " + t["per_package"]}[s["unit"]]
    return f'{t["from"]} ${s["price_from"]}{unit}'


def svc_url(lang, slug):
    return ("/ru" if lang == "ru" else "") + f"/services/{slug}/"


def profiles():
    p = [("Google", SITE["google_profile_url"]), ("Thumbtack", SITE["thumbtack_url"]), ("Yelp", SITE["yelp_url"]),
         ("Nextdoor", SITE["nextdoor_url"]), ("Facebook", SITE["facebook_url"])]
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
        "knowsLanguage": ["en", "ru"],
        "address": {"@type": "PostalAddress", "addressLocality": SITE["base_city"], "addressRegion": "FL", "addressCountry": "US"},
        "areaServed": [{"@type": "City", "name": f"{c}, FL"} for c in CITIES],
        "openingHours": SITE["opening"],
        "paymentAccepted": "Credit card, Zelle, Cash",
        "sameAs": [u for _, u in profiles()],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Handyman services", "itemListElement": offers},
    }


def faq_ld(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def head(t, title, desc, path, alt_path, extra_ld=()):
    lang = t["lang"]
    en_path, ru_path = (path, alt_path) if lang == "en" else (alt_path, path)
    lds = "".join(ld(x) for x in extra_ld)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{SITE['domain']}{path}">
<link rel="alternate" hreflang="en" href="{SITE['domain']}{en_path}">
<link rel="alternate" hreflang="ru" href="{SITE['domain']}{ru_path}">
<link rel="alternate" hreflang="x-default" href="{SITE['domain']}{en_path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE['domain']}{path}">
<meta name="theme-color" content="#15181c">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css?v={ASSET_V}">
{ld(business_ld())}{lds}
</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{t['home']}" aria-label="Double Duty Crew">{logo()}</a>
    <nav class="top-nav">
      <a href="{alt_path}" hreflang="{'ru' if lang == 'en' else 'en'}" class="lang">{t['other_label']}</a>
      <a class="btn btn-sm btn-ghost" href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a>
    </nav>
  </div>
</header>
"""


MARK = '<svg class="mark" viewBox="0 0 40 40" aria-hidden="true"><polygon points="3,35 16,5 25,5 12,35" fill="var(--coral)"/><polygon points="16,35 29,5 38,5 25,35" fill="currentColor"/></svg>'


def logo():
    return MARK + '<span class="word"><span class="w1">Double Duty</span><span class="w2">Crew</span></span>'


HERO_ART = """<svg class="art" viewBox="0 0 520 480" role="img" aria-label="Illustration: two crew members built from the brand's two stripes, one carrying a box, one mounting a TV">
<defs><clipPath id="artclip"><rect width="520" height="480" rx="28"/></clipPath></defs><g clip-path="url(#artclip)">
<rect width="520" height="480" fill="var(--teal)"/>
<polygon points="330,0 400,0 170,480 100,480" fill="#fff" opacity=".05"/>
<rect x="0" y="392" width="520" height="88" fill="#174a46"/><rect x="0" y="386" width="520" height="7" fill="#0f3532"/>
<g><rect x="250" y="40" width="230" height="132" rx="9" fill="#15181c"/><rect x="259" y="49" width="212" height="114" rx="4" fill="#253038"/>
<polygon class="shine" points="259,49 340,49 280,163 259,163" fill="#fff" opacity=".07"/><circle cx="470" cy="166" r="2.5" fill="var(--coral)"/></g>
<g class="crew-b">
 <rect x="318" y="300" width="22" height="88" rx="6" fill="#0e1114"/><rect x="352" y="300" width="22" height="88" rx="6" fill="#0e1114"/>
 <rect x="312" y="380" width="34" height="12" rx="5" fill="#0e1114"/><rect x="348" y="380" width="34" height="12" rx="5" fill="#0e1114"/>
 <g class="bob-b"><polygon points="322,190 392,190 372,312 302,312" fill="var(--ink)"/>
 <polygon points="356,190 376,190 356,312 336,312" fill="#fff" opacity=".08"/>
 <g class="arm"><path d="M380 206 L412 168 L420 176 L392 216 Z" fill="var(--ink)"/>
 <g transform="translate(398 140) rotate(-35)"><rect x="0" y="0" width="54" height="20" rx="6" fill="var(--coral)"/><g class="bit"><rect x="54" y="7" width="22" height="6" rx="2" fill="#b9c2c9"/><rect x="60" y="7" width="3" height="6" fill="#8c979f"/><rect x="68" y="7" width="3" height="6" fill="#8c979f"/></g><rect x="14" y="20" width="14" height="24" rx="3" fill="#0e1114"/></g>
 <g class="sparks"><circle cx="466" cy="104" r="3" fill="#ffd27a"/><circle cx="474" cy="96" r="2" fill="#fff"/><circle cx="460" cy="92" r="2.2" fill="#ffd27a"/></g></g>
 <circle cx="358" cy="164" r="24" fill="#e7b58e"/>
 <path d="M334 160 Q336 134 360 134 Q384 134 384 156 L392 160 L334 160 Z" fill="var(--coral)"/>
 <circle class="eye" cx="366" cy="168" r="2.6" fill="#15181c"/><path d="M360 178 q6 4 12 0" stroke="#15181c" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>
</g>
<g class="crew-a">
 <rect x="118" y="300" width="22" height="88" rx="6" fill="#0e1114"/><rect x="152" y="300" width="22" height="88" rx="6" fill="#0e1114"/>
 <rect x="112" y="380" width="34" height="12" rx="5" fill="#0e1114"/><rect x="148" y="380" width="34" height="12" rx="5" fill="#0e1114"/>
 <g class="bob-a"><polygon points="122,190 192,190 172,312 102,312" fill="var(--coral)"/>
 <polygon points="156,190 176,190 156,312 136,312" fill="#fff" opacity=".14"/>
 <rect x="70" y="222" width="132" height="84" rx="4" fill="#d8b98f"/><rect x="70" y="222" width="132" height="14" fill="#c9a679"/><rect x="126" y="222" width="20" height="84" fill="#e8d2ae"/>
 <path d="M90 268 l9 -11 l9 11 M99 257 v26" stroke="#8a6a44" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
 <rect x="62" y="252" width="20" height="16" rx="8" fill="#e7b58e"/><rect x="190" y="252" width="20" height="16" rx="8" fill="#e7b58e"/>
 <circle cx="158" cy="164" r="24" fill="#e2a77e"/>
 <path d="M134 160 Q136 134 160 134 Q184 134 184 156 L192 160 L134 160 Z" fill="var(--ink)"/>
 <circle class="eye" cx="150" cy="168" r="2.6" fill="#15181c"/><path d="M146 178 q6 4 12 0" stroke="#15181c" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>
</g>
<g transform="translate(222 420)"><g class="floor-mark"><polygon points="0,30 12,0 26,0 14,30" fill="var(--coral)"/><polygon points="20,30 32,0 46,0 34,30" fill="#0e1114"/></g></g>
</g>
</svg>"""


def sticky(t):
    return f"""<div class="sticky">
  <a class="btn btn-accent" href="{sms_href()}">{t['text_btn']}</a>
  <a class="btn btn-dark" href="tel:{SITE['phone_e164']}">{t['call_btn']}</a>
</div>"""


def footer(t):
    links = " · ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in profiles())
    return f"""<footer class="foot">
  <div class="wrap">
    <p class="foot-logo">{logo()}</p>
    <p class="foot-name">{escape(t['tagline'])}</p>
    <p>{escape(t['footer_area'])}<br><a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a> · <a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
    <p>{escape(SITE['hours_' + t['lang']])}</p>
    <p class="foot-links">{links}</p>
    <p class="fine">{SITE['name']} is a handyman service. We do not perform electrical, plumbing or permitted work and we do not take jobs over $2,500.</p>
  </div>
</footer>
{sticky(t)}
<script src="/app.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def form(t):
    svc_opts = "".join(f"<option>{escape(s[t['lang']]['name'])}</option>" for s in SERVICES)
    city_opts = "".join(f"<option>{escape(c)}</option>" for c in CITIES)
    when_opts = "".join(f"<option>{escape(w)}</option>" for w in t["f_when_opts"])
    return f"""<section class="sec quote" id="quote">
  <div class="wrap narrow">
    <h2>{t['form_h']}</h2>
    <p>{t['form_p']}</p>
    <form id="qform" data-phone="{SITE['phone_e164']}" data-email="{SITE['email']}" data-hi="{escape(t['msg_hi'])}">
      <label>{t['f_service']}<select name="service">{svc_opts}<option>{t['f_other']}</option></select></label>
      <label>{t['f_city']}<select name="city">{city_opts}<option>{t['f_other']}</option></select></label>
      <label>{t['f_when']}<select name="when">{when_opts}</select></label>
      <label>{t['f_details']}<textarea name="details" rows="3" maxlength="600"></textarea></label>
      <label>{t['f_name']}<input name="name" maxlength="60" autocomplete="given-name"></label>
      <button class="btn btn-accent btn-wide" type="submit">{t['f_send']}</button>
      <p class="hint">{t['f_hint']}</p>
    </form>
  </div>
</section>"""


def faq_html(t, pairs):
    items = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in pairs)
    return f'<section class="sec"><div class="wrap narrow"><h2>{t["faq_h"]}</h2><div class="faq">{items}</div></div></section>'


def home(lang):
    t = T[lang]
    path, alt = t["home"], t["other"]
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
    cities = "".join(f"<li>{escape(c)}</li>" for c in CITIES)
    prof = "".join(f'<a class="chip" href="{u}" rel="noopener">{n}</a>' for n, u in profiles())
    chips = "".join(f'<button type="button" class="tchip">{escape(c)}</button>' for c in t["ask_chips"])
    slogan = "".join(f'<span class="splate s{i % 3}">{escape(w)}</span>' for i, w in enumerate(t["slogan"]))
    condo = "".join(f'<div class="cbox"><b>{escape(a)}</b><span>{escape(b)}</span></div>' for a, b in t["condo"])
    html = head(t, t["title"], t["desc"], path, alt, [faq_ld(t["faq"])])
    html += f"""<main>
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="plates"><span class="plate p1">{escape(t['plates'][0])}</span><span class="plate p2">{escape(t['plates'][1])}</span></p>
      <h1>{escape(t['ask_h'])}</h1>
      <p class="lead">{escape(t['ask_p'])}</p>
      <form id="ask" class="ask" data-phone="{SITE['phone_e164']}" data-email="{SITE['email']}" data-hi="{escape(t['msg_hi'])}">
        <div class="ask-row"><input name="job" maxlength="300" placeholder="{escape(t['ask_ph'])}" aria-label="{escape(t['ask_h'])}"><button class="btn btn-accent" type="submit">{escape(t['ask_btn'])}</button></div>
        <div class="ask-chips">{chips}</div>
      </form>
      <p class="from">{escape(t['from_line'])}</p>
    </div>
    <div class="hero-art">{HERO_ART}</div>
  </div>
</section>
<section class="band">
  <div class="wrap band-in">
    <div><b data-count="{R1}" data-pre="$">${R1}</b><span>{t['per_hour'].strip('/')} · {t['min']}</span></div>
    <div><b data-count="{R2}" data-pre="$">${R2}</b><span>{t['per_hour'].strip('/')} · {'two pros' if lang == 'en' else 'двое мастеров'}</span></div>
    <div><b>EN · RU</b><span>{'we speak both' if lang == 'en' else 'говорим на обоих'}</span></div>
    <div><b data-count="50" data-suf=" mi">50 mi</b><span>{escape(SITE['base_city'])}</span></div>
  </div>
</section>
<section class="slogan" data-reveal aria-label="{escape(' '.join(t['slogan']))}"><div class="wrap slogan-in">{slogan}</div></section>
<section class="sec" id="services" data-reveal><div class="wrap"><h2>{t['services_h']}</h2><div class="cards">{cards}</div></div></section>
<section class="sec alt" data-reveal><div class="wrap"><h2>{t['how_h']}</h2><ol class="how">{how}</ol></div></section>
<section class="sec"><div class="wrap two">
  <div><h2>{t['promise_h']}</h2><ul class="ticks">{promise}</ul></div>
  <div><h2>{t['dont_h']}</h2><ul class="crosses">{dont}</ul></div>
</div></section>
<section class="sec condo" data-reveal><div class="wrap"><h2>{escape(t['condo_h'])}</h2><p class="lead">{escape(t['condo_p'])}</p><div class="condo-grid">{condo}</div></div></section>
<section class="sec areas"><div class="wrap"><h2>{t['areas_h']}</h2><p>{escape(t['areas_p'])}</p><ul class="cities">{cities}</ul></div></section>
<section class="sec"><div class="wrap narrow"><h2>{t['reviews_h']}</h2><p>{escape(t['reviews_p'])}</p><p class="chips">{prof}</p></div></section>
{faq_html(t, t['faq'])}
{form(t)}
</main>
"""
    return html + footer(t)


def service_page(lang, s):
    t = T[lang]
    c = s[lang]
    path, alt = svc_url(lang, s["slug"]), svc_url("ru" if lang == "en" else "en", s["slug"])
    city = SITE["base_city"]
    title = f"{c['name']} — {city}, FL | {SITE['name']}"
    do = "".join(f"<li>{escape(x)}</li>" for x in c["do"])
    dont = "".join(f"<li>{escape(x)}</li>" for x in c.get("dont", []))
    dont_block = f'<h2>{t["excludes"]}</h2><ul class="crosses">{dont}</ul>' if dont else ""
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": c["name"], "description": c["answer"],
              "provider": {"@id": SITE["domain"] + "/#business"},
              "areaServed": [f"{x}, FL" for x in CITIES],
              "offers": {"@type": "Offer", "price": s["price_from"], "priceCurrency": "USD"}}
    html = head(t, title, c["answer"], path, alt, [svc_ld, faq_ld(c["faq"])])
    html += f"""<main>
<section class="hero hero-sm"><div class="wrap">
  <p class="eyebrow"><a href="{t['home']}#services">← {t['back']}</a></p>
  <h1>{escape(c['name'])} · {escape(city)}</h1>
  <p class="lead">{escape(c['answer'])}</p>
  <p class="price big">{price_label(s, t)}</p>
  <div class="cta"><a class="btn btn-accent" href="{sms_href()}">{t['text_btn']}</a><a class="btn btn-light" href="#quote">{t['quote_btn']}</a></div>
</div></section>
<section class="sec"><div class="wrap narrow">
  <h2>{t['includes']}</h2><ul class="ticks">{do}</ul>
  {dont_block}
</div></section>
{faq_html(t, c['faq'])}
{form(t)}
</main>
"""
    return html + footer(t)


def review_page(lang):
    t = T[lang]
    path = "/review/" if lang == "en" else "/ru/review/"
    alt = "/ru/review/" if lang == "en" else "/review/"
    btns = ""
    if SITE["google_review_url"]:
        btns += f'<a class="btn btn-accent btn-wide" href="{SITE["google_review_url"]}">{t["review_google"]}</a>'
    if SITE["thumbtack_url"]:
        btns += f'<a class="btn btn-light btn-wide" href="{SITE["thumbtack_url"]}">{t["review_tt"]}</a>'
    if not btns:
        btns = f'<p>{escape(t["review_none"])}</p><a class="btn btn-accent" href="{sms_href()}">{t["text_btn"]}</a>'
    redirect = f'<meta http-equiv="refresh" content="0;url={SITE["google_review_url"]}">' if SITE["google_review_url"] and lang == "en" else ""
    html = head(t, f'{t["review_h"]} | {SITE["name"]}', t["review_p"], path, alt).replace("</head>", redirect + '<meta name="robots" content="noindex">\n</head>')
    html += f'<main><section class="hero"><div class="wrap narrow"><h1>{t["review_h"]}</h1><p class="lead">{t["review_p"]}</p><div class="stack">{btns}</div></div></section></main>'
    return html + footer(t)


def llms_txt():
    lines = [f"# {SITE['name']}", "",
             f"> Two-person handyman crew based in {SITE['base_city']}, Florida, serving homes and condos within 50 miles (Broward, north Miami-Dade, south Palm Beach). English and Russian.", "",
             f"- Phone / text: {SITE['phone_display']}", f"- Email: {SITE['email']}", f"- Hours: {SITE['hours_en']}",
             f"- Prices: ${R1}/hour one pro, ${R2}/hour two-person crew, {MH}-hour minimum; TV mounting from $149; season open or close from $295.",
             "- Payment: card, Zelle, cash after the job.",
             "- Not offered: electrical, plumbing, permitted or structural work, jobs over $2,500. Handyman service, not a contractor.",
             "- Areas: " + ", ".join(CITIES) + ".", "", "## Services", ""]
    for s in SERVICES:
        lines.append(f"- [{s['en']['name']}]({SITE['domain']}{svc_url('en', s['slug'])}): {s['en']['answer']}")
    lines += ["", "## Profiles", ""] + [f"- {n}: {u}" for n, u in profiles()]
    lines += ["", "## Russian", "", f"- [Русская версия]({SITE['domain']}/ru/)"]
    return "\n".join(lines) + "\n"


def write(out, rel, content):
    p = os.path.join(out, rel.lstrip("/"))
    if p.endswith("/"):
        p += "index.html"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)


def main(out):
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    urls = []
    for lang in ("en", "ru"):
        write(out, T[lang]["home"], home(lang)); urls.append(T[lang]["home"])
        for s in SERVICES:
            write(out, svc_url(lang, s["slug"]), service_page(lang, s)); urls.append(svc_url(lang, s["slug"]))
    write(out, "/review/", review_page("en"))
    write(out, "/ru/review/", review_page("ru"))
    for f in ("styles.css", "app.js", "favicon.svg"):
        shutil.copy(os.path.join(here, "static", f), os.path.join(out, f))
    write(out, "/llms.txt", llms_txt())
    write(out, "/robots.txt", "User-agent: *\nAllow: /\nDisallow: /review/\nDisallow: /ru/review/\n\n"
          + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended", "Applebot-Extended"))
          + f"Sitemap: {SITE['domain']}/sitemap.xml\n")
    sm = "".join(f"<url><loc>{SITE['domain']}{u}</loc></url>" for u in urls)
    write(out, "/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write(out, "/404.html", home("en"))
    write(out, "/CNAME", "doubledutycrew.com\n")
    write(out, "/.nojekyll", "")
    print(f"built {len(urls)} pages into {out}")


if __name__ == "__main__":
    main(sys.argv[1])
