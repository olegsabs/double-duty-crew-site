"""The request form of the inner pages: tap a picture, show a photo, leave a number (principles/PRODUCT.md, 4).

One question at a time, answered with pictures. A page about one service starts with what exactly; a page about one thing
(a furniture review, a guide) shows that thing on a card and asks nothing. The number is the only field that must be filled in.
Look: static/ask.css, shared with the home page. Behaviour: static/ask.js. Sending, the draft and the human check: static/app.js.
Pictures: static/pick/<name>-1.webp and, for the wide screen, <name>-1-l.webp; our own 3D, sources in src/ask_3d/.
"""
from html import escape

LANGS = ("en", "ru", "uk", "es")

# picture: what it is called on a tile
THINGS = {
    "bed": ("Bed", "Кровать", "Ліжко", "Cama"),
    "wardrobe": ("Wardrobe", "Шкаф", "Шафа", "Armario"),
    "dresser": ("Dresser", "Комод", "Комод", "Cómoda"),
    "desk": ("Desk", "Рабочий стол", "Робочий стіл", "Escritorio"),
    "crib": ("Crib", "Детская кроватка", "Дитяче ліжечко", "Cuna"),
    "table": ("Table", "Стол", "Стіл", "Mesa"),
    "sofa": ("Sofa", "Диван", "Диван", "Sofá"),
    "boxes": ("Boxes", "Коробки", "Коробки", "Cajas"),
    "tv": ("TV", "Телевизор", "Телевізор", "TV"),
    "pictures": ("Pictures", "Картины", "Картини", "Cuadros"),
    "mirror": ("Mirror", "Зеркало", "Дзеркало", "Espejo"),
    "shelf": ("Shelves", "Полки", "Полиці", "Repisas"),
    "curtains": ("Curtains", "Шторы", "Штори", "Cortinas"),
    "hole": ("Hole in the wall", "Дырка в стене", "Дірка в стіні", "Hueco en la pared"),
    "door": ("Door", "Дверь", "Двері", "Puerta"),
    "cabinet": ("Cabinet doors", "Дверцы шкафчика", "Дверцята шафки", "Puertas de gabinete"),
    "wallpaper": ("Wallpaper", "Обои", "Шпалери", "Papel tapiz"),
    "arrive": ("We are arriving", "К приезду", "До приїзду", "Para la llegada"),
    "leave": ("We are leaving", "К отъезду", "До від'їзду", "Para la salida"),
    "storm": ("Before a storm", "К шторму", "До шторму", "Antes de la tormenta"),
    "closet-one": ("A narrow one", "Узкий шкаф", "Вузька шафа", "Uno angosto"),
    "closet-two": ("A wide one", "Широкий шкаф", "Широка шафа", "Uno ancho"),
    "closet-wall": ("The whole wall", "Шкаф во всю стену", "Шафа на всю стіну", "Toda la pared"),
    "closet-open": ("Open shelves and rods", "Открытые полки и штанги", "Відкриті полиці та штанги", "Repisas y barras abiertas"),
    "caulk": ("Tub or shower caulk", "Герметик в ванной", "Герметик у ванній", "Sellado de bañera"),
    "shade": ("Blinds or shades", "Жалюзи", "Жалюзі", "Persianas"),
    "anchor": ("Anchor furniture", "Закрепить мебель", "Закріпити меблі", "Anclar muebles"),
    "gate": ("Baby gate", "Детские ворота", "Дитячі ворота", "Puerta para bebé"),
    "childlock": ("Cabinet locks", "Замки на шкафчики", "Замки на шафки", "Seguros de gabinete"),
    "bath": ("Towel bar, hooks", "Держатели, крючки", "Тримачі, гачки", "Toallero, ganchos"),
    "lock": ("Door lock", "Дверной замок", "Дверний замок", "Cerradura"),
    "slider": ("Sliding glass door", "Раздвижная дверь", "Розсувні двері", "Puerta corrediza"),
    "grill": ("Grill", "Гриль", "Гриль", "Parrilla"),
    "patio": ("Patio set", "Уличная мебель", "Вуличні меблі", "Juego de patio"),
    "treadmill": ("Fitness gear", "Тренажёр", "Тренажер", "Equipo de gimnasio"),
    "screen": ("Projector screen", "Экран проектора", "Екран проєктора", "Pantalla de proyector"),
    "else": ("Something else", "Другое", "Інше", "Otra cosa"),
}
PIC = {"else": "other", "tv": "tv-mounting", "pictures": "small-repairs", "bed": "furniture-assembly", "sofa": "heavy-lifting", "boxes": "setup-day"}

# What a thing costs at least: a code of the price menu (prices.json). No code, no price on the tile.
COST = {"bed": "A1", "wardrobe": "A4", "dresser": "A3", "desk": "A5", "crib": "A6", "tv": "W1", "pictures": "W3M", "mirror": "W3M", "shelf": "W6",
        "curtains": "W5", "hole": "R3", "door": "R5", "cabinet": "R1", "caulk": "R4", "shade": "W7", "anchor": "S1", "gate": "S2", "childlock": "S3",
        "bath": "R1", "lock": "R2", "slider": "R6", "grill": "A9", "patio": "A7", "treadmill": "A10"}
PRICED = ("furniture-assembly", "tv-mounting", "small-repairs")   # elsewhere the same things are carried or counted by the day

# service: (question, the things to tap)
SOME = {
    "furniture-assembly": (("What are we building?", "Что собираем?", "Що збираємо?", "¿Qué armamos?"), ("bed", "wardrobe", "dresser", "desk", "crib", "else")),
    "tv-mounting": (("What goes on the wall?", "Что вешаем?", "Що вішаємо?", "¿Qué colgamos?"), ("tv", "pictures", "mirror", "shelf", "curtains", "else")),
    "small-repairs": (("What should we hang or fix?", "Что повесить или починить?", "Що повісити чи полагодити?", "¿Qué colgamos o arreglamos?"), ("pictures", "curtains", "hole", "door", "lock", "caulk", "cabinet", "wallpaper", "else")),
    "heavy-lifting": (("What needs lifting?", "Что поднять или переставить?", "Що підняти чи переставити?", "¿Qué hay que levantar?"), ("sofa", "wardrobe", "bed", "dresser", "table", "boxes")),
    "setup-day": (("What is on the list?", "Что в списке?", "Що у списку?", "¿Qué hay en la lista?"), ("bed", "tv", "pictures", "curtains", "shelf", "sofa")),
    "home-setup": (("What are we getting ready for?", "К чему готовим квартиру?", "До чого готуємо квартиру?", "¿Para qué preparamos su casa?"), ("arrive", "leave", "storm")),
    "closets": (("Which one looks like yours?", "Что похоже на ваш?", "Що схоже на ваш?", "¿Cuál se parece al suyo?"), ("closet-one", "closet-two", "closet-wall", "closet-open")),
}
# A guide about one job opens the form with that job already tapped and its neighbours beside it, at the price the guide itself names.
# page: (service of the request, the things to tap, the first of them is chosen; "thing:CODE" takes another line of the menu, a question of its own or None)
WALL = ("tv", "shelf", "pictures", "mirror", "curtains", "else")
SAFE = ("What should we make safe?", "Что сделать безопасным?", "Що зробити безпечним?", "¿Qué hacemos seguro?")
TOPIC = {
    "baby-proofing-anchor-furniture-tv": ("small-repairs", ("anchor", "gate", "childlock", "shade", "shelf", "else"), SAFE),
    "bathroom-accessories-towel-bar-install": ("small-repairs", ("bath", "caulk", "mirror", "shelf", "door", "else"), None),
    "recaulk-shower-tub-cost": ("small-repairs", ("caulk", "bath", "mirror", "door", "cabinet", "else"), None),
    "door-sticks-wont-latch-fix": ("small-repairs", ("door", "lock", "cabinet", "hole", "pictures", "else"), None),
    "replace-door-lock-florida-handyman": ("small-repairs", ("lock", "door", "cabinet", "hole", "pictures", "else"), None),
    "drywall-hole-patch-cost-condo": ("small-repairs", ("hole", "wallpaper", "pictures", "door", "curtains", "else"), None),
    "sliding-glass-door-hard-to-slide": ("small-repairs", ("slider", "door", "lock", "shade", "hole", "else"), None),
    "curtain-rods-blinds-concrete-condo": ("tv-mounting", ("curtains", "shade", "pictures", "mirror", "shelf", "tv"), None),
    "hang-heavy-mirror-art-concrete-wall": ("tv-mounting", ("mirror:W3L", "pictures", "shelf", "curtains", "tv", "else"), None),
    "floating-shelves-concrete-wall-cost": ("tv-mounting", ("shelf", "pictures", "mirror", "curtains", "tv", "else"), None),
    "hide-tv-wires-condo": ("tv-mounting", WALL, None),
    "mount-tv-concrete-wall-condo": ("tv-mounting", WALL, None),
    "tv-mounting-cost-sunny-isles-aventura": ("tv-mounting", WALL, None),
    "mount-tv-over-fireplace-tile-stone": ("tv-mounting", ("tv:W2X",) + WALL[1:], None),
    "big-tv-86-inch-and-up": ("tv-mounting", ("tv:W2X",) + WALL[1:], None),
    "how-high-to-mount-tv": ("tv-mounting", WALL, None),
    "anchor-furniture-concrete-wall": ("small-repairs", ("anchor", "shelf", "pictures", "mirror", "hole", "else"), None),
    "mount-tv-plaster-wall-miami-beach": ("tv-mounting", ("else", "tv", "shelf", "pictures", "mirror", "curtains"), None),
    "how-high-to-hang-curtain-rods": ("tv-mounting", ("curtains", "shade", "pictures", "mirror", "shelf", "tv"), None),
    "soundbar-distance-below-tv": ("tv-mounting", ("else", "tv", "shelf", "pictures", "mirror", "curtains"), None),
    "tv-mount-loose-tilting-forward": ("tv-mounting", ("else", "tv", "shelf", "pictures", "mirror", "curtains"), None),
    "how-much-weight-drywall-anchors-hold": ("tv-mounting", ("shelf", "pictures", "mirror", "curtains", "tv", "else"), None),
    "closet-door-off-track": ("small-repairs", ("else", "door", "lock", "cabinet", "hole", "pictures"), None),
    "mount-tv-metal-studs-condo": ("tv-mounting", WALL, None),
    "tv-mount-height-bedroom": ("tv-mounting", WALL, None),
    "outlet-behind-tv": ("tv-mounting", WALL, None),
    "blackout-curtains-sliding-glass-door": ("tv-mounting", ("curtains:W5L", "shade", "pictures", "mirror", "shelf", "tv"), None),
    "ikea-kallax-wall-mount": ("small-repairs", ("else", "anchor", "shelf", "pictures", "mirror", "curtains"), None),
    "ikea-besta-wall-mount": ("small-repairs", ("else", "anchor", "shelf", "pictures", "mirror", "curtains"), None),
    "tv-brands-samsung-lg-sony-mounting": ("tv-mounting", WALL, None),
    "tv-mount-types-fixed-tilt-full-motion": ("tv-mounting", WALL, None),
    "projector-screen-installation": ("tv-mounting", ("screen", "tv", "shelf", "pictures", "mirror", "else"), None),
    "ikea-pax-assembly-time": ("furniture-assembly", ("wardrobe", "bed", "dresser", "desk", "crib", "else"), None),
    "grill-patio-furniture-assembly-cost": ("furniture-assembly", ("grill", "patio", "treadmill", "desk", "bed", "else"), None),
    "treadmill-fitness-equipment-assembly-cost": ("furniture-assembly", ("treadmill", "desk", "bed", "dresser", "grill", "else"), None),
    "storm-panels-hurricane-shutters-put-up": ("home-setup", ("storm:H2", "arrive", "leave"), None),
    "condo-balcony-hurricane-prep": ("home-setup", ("storm:H3", "arrive", "leave"), None),
    "close-condo-for-summer-checklist": ("home-setup", ("leave:H3", "arrive", "storm"), None),
    "airbnb-rental-setup-cost-south-florida": ("setup-day", ("", "bed", "tv", "pictures", "curtains", "shelf", "sofa"), None),   # a whole flat: nothing chosen
    "closet-system-installation-elfa-boaxel": ("closets", ("closet-open:W9", "closet-one", "closet-two", "closet-wall"), None),
}
# the first question: service, name on the tile
FIRST = (
    ("furniture-assembly", ("Furniture", "Мебель", "Меблі", "Muebles")),
    ("tv-mounting", ("TV on the wall", "Телевизор", "Телевізор", "TV en la pared")),
    ("small-repairs", ("Hang or fix", "Повесить, починить", "Повісити, полагодити", "Colgar o arreglar")),
    ("heavy-lifting", ("Something heavy", "Тяжёлое", "Важке", "Algo pesado")),
    ("setup-day", ("A whole list", "Список дел", "Список справ", "Una lista entera")),
    ("other", ("Something else", "Другое", "Інше", "Otra cosa")),
)
SERVICE_PIC = {"home-setup": "arrive", "closets": "closet-open"}
SAY = {
    "many": ("one or several", "можно несколько", "можна кілька", "una o varias"),
    "change": ("Change", "Изменить", "Змінити", "Cambiar"),
    "yours": ("Your request", "Ваша заявка", "Ваша заявка", "Su solicitud"),
    "plan": ("Your list", "Ваш список", "Ваш список", "Su lista"),
    "photo": ("Add photos", "Добавить фото", "Додати фото", "Agregar fotos"),
    "more": ("More details", "Ещё детали", "Ще деталі", "Más detalles"),
    "inside": ("city, day, name", "город, день, имя", "місто, день, ім'я", "ciudad, día, nombre"),
    "tell": ("Tell us in a few words", "Расскажите в двух словах", "Розкажіть двома словами", "Cuéntenos en pocas palabras"),
    "note": ("Anything we should know?", "Что ещё важно знать?", "Що ще важливо знати?", "¿Algo más que debamos saber?"),
    "text": ("Text us", "Написать", "Написати", "Escribir"),
    "text_why": ("You can send photos too", "Можно сразу с фото", "Можна одразу з фото", "También puede enviar fotos"),
    "again": ("Send another request", "Отправить ещё одну заявку", "Надіслати ще одну заявку", "Enviar otra solicitud"),
}


def say(key, lang):
    return SAY[key][LANGS.index(lang)]


def pic(name, big=False):
    return f"/pick/{PIC.get(name, name)}-1{'-l' if big else ''}.webp"


def picture_of(key):
    """The picture that stands for a whole service."""
    return SERVICE_PIC.get(key, key)


def tile(name, img, attrs, price=""):
    return (f'<button type="button" {attrs} aria-pressed="false"><img src="{img}" width="400" height="340" alt="" loading="lazy" decoding="async">'
            f'<span>{escape(name)}</span>{f"<small>{escape(price)}</small>" if price else ""}</button>')


def some(b, t, key, shown, topic=None):
    lang = t["lang"]
    i, (q, things) = LANGS.index(lang), SOME[key]
    if topic:
        things, q = TOPIC[topic][1], TOPIC[topic][2] or q
    tiles = ""
    for n, thing in enumerate(things):
        if not thing:
            continue
        name, _, code = thing.partition(":")
        code = code or (COST.get(name) if key in PRICED else None)
        on = " data-on" if topic and n == 0 else ""      # chosen when the page opens and again after a request is sent
        one = tile(THINGS[name][i], pic(name), f'data-item="{name}" data-ev="pick_{name.replace("-", "_")}"{on}', f'{t["from"]} ${b.P[code]}' if code else "")
        tiles += one.replace('aria-pressed="false"', 'aria-pressed="true"') if on else one
    return (f'<fieldset class="ask-q" data-some="{key}"{f' data-keep="{topic}"' if topic else ""}{"" if shown else " hidden"}><legend tabindex="-1">{escape(q[i])} <small>{escape(say("many", lang))}</small></legend>'
            f'<div class="ask-tiles n{len([x for x in things if x])}">{tiles}</div></fieldset>')


def card(lang, head, img, name, price, change):
    tail = f'<button type="button" data-change>{escape(say("change", lang))}</button>' if change else ""
    return (f'<div class="ask-card"{" data-chosen hidden" if change else ""}><img src="{img}" width="400" height="340" alt="" loading="lazy" decoding="async">'
            f'<p>{f"<small>{escape(head)}</small>" if head else ""}<b>{escape(name)}</b><span>{escape(price)}</span></p>{tail}</div>')


# The four parts that the home page (home_v2 in build.py) shares with this form.
def photo_row(b, lang, why):
    return f'<div class="ask-photo" data-photos="{escape(say("photo", lang))}" data-why="{escape(why)}">{b.icon("camera")}</div>'


def phone_field(t):
    return (f'<label class="ask-tel">{escape(t["f_phone"])}<span class="ask-num"><i aria-hidden="true">+1</i><input name="phone" type="tel" inputmode="tel" maxlength="20" autocomplete="tel" '
            'placeholder="(305) 555-0123" aria-describedby="ask-err" required></span></label>\n      <p class="ask-err" id="ask-err" role="alert" hidden></p>')


def fold_head(lang):
    inside = escape(say("inside", lang))
    return f'<summary data-ev="form_more"><span>{escape(say("more", lang))}<small data-inside="{inside}">{inside}</small></span></summary>'


def when_chips(t, empty):
    chips = "".join(f'<button type="button" data-when="{n}" aria-pressed="false">{escape(w)}</button>' for n, w in enumerate(t["f_when_opts"], 1))
    options = empty + "".join(f"<option>{escape(w)}</option>" for w in t["f_when_opts"])
    return (f'<div class="ask-when" role="group" aria-label="{escape(t["f_when"])}"><b>{escape(t["f_when"])}</b><div>{chips}</div>'
            f'<select name="when" hidden aria-hidden="true" tabindex="-1">{options}</select></div>')


def talk(b, t):
    lang, a = t["lang"], b.ASK[t["lang"]]
    return (f'<div class="ask-talk"><p>{escape(a["or"])}: {b.SITE["phone_display"]}</p>'
            f'<a href="tel:{b.SITE["phone_e164"]}" data-ev="call">{b.icon("phone")}<span><b>{escape(t["call_btn"])}</b><small>{escape(a["call"])}</small></span></a>'
            f'<a href="{b.sms_href()}" data-ev="sms">{b.icon("msg")}<span><b>{escape(say("text", lang))}</b><small>{escape(say("text_why", lang))}</small></span></a></div>')


def form(b, t, city=None, service=None, sub=None, about=None, topic=None):
    """service: the name of the page's own service. topic: the slug of a guide about one job (TOPIC). about: the one thing the page is about,
    {"send": what the crew reads, "name": what the visitor reads, "pic", "pic_l", "price", "why": what to photograph}."""
    lang, a, i = t["lang"], b.ASK[t["lang"]], LANGS.index(t["lang"])
    if topic := topic if topic in TOPIC else None:
        service = b.SVC_BY_SLUG[TOPIC[topic][0]][lang]["name"]
    known = next((s["slug"] for s in b.SERVICES if s[lang]["name"] == service), "other" if service else "")
    price = {s["slug"]: b.price_label(s, t) for s in b.SERVICES}

    def opt(n, picked=None):
        return f"<option{' selected' if n == picked else ''}>{escape(n)}</option>"
    empty = f'<option value="" disabled hidden{{}}>{escape(t["f_pick"])}</option>'
    # data-key names the service the same way here and in the home page's form, so a saved draft finds it in either list.
    # Next to it: the picture and the price that the chosen card and the wide screen show.
    names = [(s["slug"], s[lang]["name"]) for s in b.SERVICES] + [("other", t["f_other"])]
    services = empty.format("" if service else " selected") + "".join(
        f'<option data-key="{k}" data-pic="{picture_of(k)}" data-price="{escape(price.get(k, ""))}"{" selected" if n == service else ""}>{escape(n)}</option>' for k, n in names)
    # Cities come grouped by county; option order is the same in every language, so a draft keeps its place.
    cities = (empty.format("" if city in b.ALL_CITIES else " selected")
              + "".join(f'<optgroup label="{escape(county)}">' + "".join(opt(n, city) for n in cs) + "</optgroup>" for county, cs in b.COUNTIES)
              + opt(t["f_other"], city))

    if about:
        ask = card(lang, say("yours", lang), about["pic"], about["name"], about.get("price", ""), False)
        scene, tag = about.get("pic_l", about["pic"]), about.get("price", "")
    elif known in SOME:
        ask, scene, tag = some(b, t, known, True, topic), pic(picture_of(known), True), price[known]
        if topic and TOPIC[topic][1][0]:
            lead, _, code = TOPIC[topic][1][0].partition(":")
            code = code or COST.get(lead)
            scene, tag = pic(lead, True), f'{t["from"]} ${b.P[code]}' if code else ""
    elif known:
        ask, scene, tag = "", pic("other", True), ""
    else:
        first = "".join(tile(n[i], pic(k), f'data-key="{k}" data-ev="pick"') for k, n in FIRST)
        ask = (f'<fieldset class="ask-q" data-first><legend tabindex="-1">{escape(a["pick"])}</legend><div class="ask-tiles n6">{first}</div></fieldset>'
               + card(lang, "", pic("other"), "", "", True) + "".join(some(b, t, k, False) for k, _ in FIRST if k in SOME))
        scene, tag = pic("other", True), price["small-repairs"]
    why = (about or {}).get("why") or a["photo"][1 if known == "furniture-assembly" else 0]
    f_min = escape(b.visit_min(t, service))
    body = f"""<form id="qform" class="ask2" data-clarity-mask="True"{f' data-about="{escape(about["send"])}"' if about else ""} data-ok-photo="{escape(a["ok_photo"])}" data-again="{escape(say("again", lang))}" {b.form_data({**t, "ok_p": a["ok"]})}>
      <select name="service" hidden aria-hidden="true" tabindex="-1">{services}</select>
      {ask}
      <div class="ask-card ask-plan" data-plan hidden><p><small>{escape(say("plan", lang))}</small><b data-plan-sum></b><span data-plan-list></span></p><a href="#calc">{escape(say("change", lang))}</a></div>
      <div data-tell hidden></div>
      {photo_row(b, lang, why)}
      {phone_field(t)}
      <details class="ask-more" data-more>{fold_head(lang)}<div>
        <label data-note data-tell-h="{escape(say("tell", lang))}"><span>{escape(say("note", lang))}</span><textarea name="details" rows="3" maxlength="400"></textarea></label>
        <label>{escape(t["f_city"])}<select name="city">{cities}</select></label>
        {when_chips(t, empty.format(" selected"))}
        <label>{escape(a["name"])}<input name="name" maxlength="60" autocomplete="given-name"></label></div></details>
      <input type="hidden" name="building">
      <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
      <label class="optin"><input type="checkbox" name="optin" value="yes"><span>{escape(t["optin"])} <a href="/privacy/">{escape(t["pp"])}</a> · <a href="/terms/">{escape(t["terms"])}</a></span></label>
      <div class="ts" data-ts></div>
      <button class="btn btn-accent btn-wide ask-send" type="submit">{escape(t["api_send"])}</button>
      <p class="ask-fine"><b>{f_min}</b> {escape(t["api_hint"])}</p>
      {talk(b, t)}
    </form>"""
    return (f'<section class="sec quote" id="quote"><link rel="stylesheet" href="/ask.css?v={b.ASK_V}"><div class="wrap split">'
            f'<header><h2>{t["form_h"]}</h2><p class="sub">{sub or a["p1" if service else "p"]}</p>'
            f'<figure class="ask-scene" aria-hidden="true"><picture><source media="(min-width:960px)" srcset="{scene}"><img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="" loading="lazy" decoding="async"></picture>'
            f'<figcaption{"" if tag else " hidden"}>{escape(tag)}</figcaption></figure></header>'
            f'<div>{body}</div></div><script src="/ask.js?v={b.ASK_V}" defer></script></section>')
