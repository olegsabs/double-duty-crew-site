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
    "else": ("Something else", "Другое", "Інше", "Otra cosa"),
}
PIC = {"else": "other", "tv": "tv-mounting", "pictures": "small-repairs", "bed": "furniture-assembly", "sofa": "heavy-lifting", "boxes": "setup-day"}

# What a thing costs at least: a code of the price menu (prices.json). No code, no price on the tile.
COST = {"bed": "A1", "wardrobe": "A4", "dresser": "A3", "desk": "A5", "crib": "A6", "tv": "W1", "pictures": "W3M", "mirror": "W3M", "shelf": "W6",
        "curtains": "W5", "hole": "R3", "door": "R5", "cabinet": "R1"}
PRICED = ("furniture-assembly", "tv-mounting", "small-repairs")   # elsewhere the same things are carried or counted by the day

# service: (question, the things to tap)
SOME = {
    "furniture-assembly": (("What are we building?", "Что собираем?", "Що збираємо?", "¿Qué armamos?"), ("bed", "wardrobe", "dresser", "desk", "crib", "else")),
    "tv-mounting": (("What goes on the wall?", "Что вешаем?", "Що вішаємо?", "¿Qué colgamos?"), ("tv", "pictures", "mirror", "shelf", "curtains", "else")),
    "small-repairs": (("What should we hang or fix?", "Что повесить или починить?", "Що повісити чи полагодити?", "¿Qué colgamos o arreglamos?"), ("pictures", "curtains", "hole", "door", "cabinet", "wallpaper")),
    "heavy-lifting": (("What needs lifting?", "Что поднять или переставить?", "Що підняти чи переставити?", "¿Qué hay que levantar?"), ("sofa", "wardrobe", "bed", "dresser", "table", "boxes")),
    "setup-day": (("What is on the list?", "Что в списке?", "Що у списку?", "¿Qué hay en la lista?"), ("bed", "tv", "pictures", "curtains", "shelf", "sofa")),
    "home-setup": (("What are we getting ready for?", "К чему готовим квартиру?", "До чого готуємо квартиру?", "¿Para qué preparamos su casa?"), ("arrive", "leave", "storm")),
    "closets": (("Which one looks like yours?", "Что похоже на ваш?", "Що схоже на ваш?", "¿Cuál se parece al suyo?"), ("closet-one", "closet-two", "closet-wall", "closet-open")),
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


def some(b, t, key, shown):
    lang = t["lang"]
    i, (q, things) = LANGS.index(lang), SOME[key]
    cost = {n: f'{t["from"]} ${b.P[COST[n]]}' for n in things if key in PRICED and n in COST}
    tiles = "".join(tile(THINGS[n][i], pic(n), f'data-item="{n}" data-ev="pick_{n.replace("-", "_")}"', cost.get(n, "")) for n in things)
    return (f'<fieldset class="ask-q" data-some="{key}"{"" if shown else " hidden"}><legend tabindex="-1">{escape(q[i])} <small>{escape(say("many", lang))}</small></legend>'
            f'<div class="ask-tiles n{len(things)}">{tiles}</div></fieldset>')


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


def form(b, t, city=None, service=None, sub=None, about=None):
    """service: the name of the page's own service. about: the one thing the page is about,
    {"send": what the crew reads, "name": what the visitor reads, "pic", "pic_l", "price", "why": what to photograph}."""
    lang, a, i = t["lang"], b.ASK[t["lang"]], LANGS.index(t["lang"])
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
        ask, scene, tag = some(b, t, known, True), pic(picture_of(known), True), price[known]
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
