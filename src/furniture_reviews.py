"""Furniture reviews by the people who built the piece: /furniture-reviews/<slug>/, in four languages.

One entry of furniture_reviews.json is one piece that the crew assembled. The rules:
- only our own hands: the hours, the faults and the advice come from that job, never from other reviews;
- our own photos only, cropped to the piece, with the owner's yes: no faces, no client name or address. A store's or a brand's picture needs its permission;
- the store's price is dated and lives in "store_price"; our own price is a menu code in "work";
- no links to stores or brands (Oleg, December 26, 2026): the store and the date of its price are named in words, and the page says who paid;
- three readers, three next steps (choosing, bought, stuck): a button names the thing and the price, a photo is asked for only with the reason."""
import hashlib
import json
import os
from html import escape
from urllib.parse import quote

from prices import P

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "furniture_reviews.json"), encoding="utf-8") as _f:
    REVIEWS = json.load(_f)
with open(os.path.join(HERE, "static", "furniture-review.css"), encoding="utf-8") as _f:
    CSS = _f.read()

HUB = {"en": "Furniture we built and reviewed", "ru": "Обзоры мебели, которую мы собрали", "uk": "Огляди меблів, які ми зібрали", "es": "Reseñas de muebles que armamos"}
HUB_P = {
    "en": "We review only what we put together ourselves: how many hours it took, what annoyed us, what it costs with assembly. Every review opens with a 3D model you can open and turn.",
    "ru": "Пишем только о том, что собрали сами: сколько часов ушло, что раздражало, сколько выходит вместе со сборкой. В начале каждого обзора 3D-модель, её можно открыть и повернуть.",
    "uk": "Пишемо лише про те, що зібрали самі: скільки годин пішло, що дратувало, скільки виходить разом зі збиранням. На початку кожного огляду 3D-модель, її можна відкрити й повернути.",
    "es": "Reseñamos solo lo que armamos nosotros: cuántas horas llevó, qué nos molestó y cuánto cuesta con el armado. Cada reseña empieza con un modelo 3D que se puede abrir y girar.",
}
ALL = {"en": "All furniture reviews", "ru": "Все обзоры мебели", "uk": "Усі огляди меблів", "es": "Todas las reseñas de muebles"}


SHARE = {  # button, copy, copied, message app, mail, the link field
    "en": ("Share", "Copy link", "Link copied", "Messages", "Email", "Link to this review"),
    "ru": ("Поделиться", "Скопировать ссылку", "Ссылка скопирована", "Сообщение", "Почта", "Ссылка на обзор"),
    "uk": ("Поділитися", "Скопіювати посилання", "Посилання скопійовано", "Повідомлення", "Пошта", "Посилання на огляд"),
    "es": ("Compartir", "Copiar enlace", "Enlace copiado", "Mensaje", "Correo", "Enlace a la reseña"),
}
FOLLOW = {  # the words before the link to our own page, the link itself
    "en": ("New reviews also go up on", "our Facebook page"),
    "ru": ("Новые обзоры выкладываем и на", "нашей странице в Facebook"),
    "uk": ("Нові огляди публікуємо й на", "нашій сторінці у Facebook"),
    "es": ("También publicamos las reseñas nuevas en", "nuestra página de Facebook"),
}
# Marks of the networks: simple-icons (CC0).
MARKS = {
    "whatsapp": "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z",
    "telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
    "facebook": "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z",
    "pinterest": "M12.017 0C5.396 0 .029 5.367.029 11.987c0 5.079 3.158 9.417 7.618 11.162-.105-.949-.199-2.403.041-3.439.219-.937 1.406-5.957 1.406-5.957s-.359-.72-.359-1.781c0-1.663.967-2.911 2.168-2.911 1.024 0 1.518.769 1.518 1.688 0 1.029-.653 2.567-.992 3.992-.285 1.193.6 2.165 1.775 2.165 2.128 0 3.768-2.245 3.768-5.487 0-2.861-2.063-4.869-5.008-4.869-3.41 0-5.409 2.562-5.409 5.199 0 1.033.394 2.143.889 2.741.099.12.112.225.085.345-.09.375-.293 1.199-.334 1.363-.053.225-.172.271-.401.165-1.495-.69-2.433-2.878-2.433-4.646 0-3.776 2.748-7.252 7.92-7.252 4.158 0 7.392 2.967 7.392 6.923 0 4.135-2.607 7.462-6.233 7.462-1.214 0-2.354-.629-2.758-1.379l-.749 2.848c-.269 1.045-1.004 2.352-1.498 3.146 1.123.345 2.306.535 3.55.535 6.607 0 11.985-5.365 11.985-11.987C23.97 5.39 18.592.026 11.985.026L12.017 0z",
    "x": "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z",
}
LINE = {
    "nextdoor": '<path d="M3.5 11 12 4l8.5 7M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>',  # its own mark is a word, unreadable this small
    "share": '<path d="M12 15V3.5M7.5 7.5 12 3l4.5 4.5M7 11H5v9.5h14V11h-2"/>',
    "sms": '<path d="M20 11.5a8 8 0 0 1-11.8 7L4 20l1.4-4A8 8 0 1 1 20 11.5Z"/>',
    "email": '<rect x="3.5" y="5.5" width="17" height="13" rx="1.5"/><path d="m4 7 8 6 8-6"/>',
}
with open(os.path.join(HERE, "static", "furniture-review-share.js"), encoding="utf-8") as _f:
    SHARE_JS = _f.read()


def base(r):
    """The section of the site, also its folder in static/. The guides (guides.py) share the look, the photos and the share block."""
    return r.get("base", "furniture-reviews")


def url(b, lang, r):
    return f'{b.PREFIX[lang]}/{base(r)}/{r["slug"]}/'


def work_price(r):
    n, code = r["work"].split("*")
    return int(n) * P[code]


def money(r, text):
    work = work_price(r)
    names = {"store": r["store_price"], "work": work, "total": round(r["store_price"] + work), **{k[6:]: v for k, v in r.items() if k.startswith("store_") and k != "store_price"}}
    for k, v in names.items():
        text = text.replace("{%s}" % k, f"${v:,}" if v == int(v) else f"${v:,.2f}")
    return text


def rich(r, text):
    return escape(money(r, text))


def client(b, r, c):
    """The client's own review of this very job, word for word from the site's list and in its language, a translation under it.
    Signed by the job, not by name: next to photos of a home a name says too much."""
    if not r.get("client_review"):
        return ""
    quote = next(q for q, name, _ in b.REVIEWS if name == r["client_review"])
    who, where = c["client_by"]
    tr = f'<p class="fr-tr"><b>{escape(c["client_tr"][0])}</b> {escape(c["client_tr"][1])}</p>' if "client_tr" in c else ""
    return b.sec(escape(c["client_h"]), f'<figure class="rv"><blockquote lang="en">{escape(quote)}</blockquote>{tr}<figcaption><b>{escape(who)}</b> · {escape(where)}</figcaption></figure>')


def onward(b, lang, r, at):
    """A link in the place where the reader starts to wonder. "links" in the JSON: where to, of what kind, at which place, the words in four languages."""
    return "".join(f' <a class="fr-on" href="{b.PREFIX[lang]}{x["to"]}" data-ev="link_{x["kind"]}">{escape(x[lang])}</a>' for x in r.get("links", ()) if x["at"] == at)


def line(name):
    return f'<svg class="ic" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">{LINE[name]}</svg>'


def card(r, lang):
    """The picture a messenger shows with the link (drawn by og/draw_reviews.py). A new address for every change: messengers keep the old one."""
    name = f'{r["slug"]}-card-{lang}.jpg'
    with open(os.path.join(HERE, "static", base(r), name), "rb") as f:
        return f"/{base(r)}/{name}?v={hashlib.sha1(f.read()).hexdigest()[:8]}"


def share_button(lang):
    """Beside the title. A phone opens its own share sheet, where Instagram and the rest live; a computer goes to the block below."""
    return f'<a class="btn btn-light fr-share-go" href="#share" data-ev="share_open">{line("share")}{SHARE[lang][0]}</a>'


def share(b, lang, r, c):
    """Send the review on: plain links, no scripts of the networks and nothing sent to them before a tap."""
    go, copy, copied, sms, mail, field = SHARE[lang]
    link, pic = b.SITE["domain"] + url(b, lang, r), b.SITE["domain"] + card(r, lang)
    u, h, both = quote(link, safe=""), quote(c["h1"], safe=""), quote(f'{c["h1"]}\n{link}', safe="")
    ways = [("whatsapp", "WhatsApp", f"https://wa.me/?text={both}"), ("telegram", "Telegram", f"https://t.me/share/url?url={u}&text={h}"),
            ("facebook", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
            ("nextdoor", "Nextdoor", f"https://nextdoor.com/sharekit/?source=doubledutycrew&body={both}"),
            ("pinterest", "Pinterest", f'https://www.pinterest.com/pin/create/button/?url={u}&media={quote(pic, safe="")}&description={h}'),
            ("x", "X", f"https://x.com/intent/tweet?url={u}&text={h}"),
            ("sms", sms, f"sms:?&body={both}"), ("email", mail, f"mailto:?subject={h}&body={both}")]
    items = "".join(f'<li><a href="{escape(href)}" data-ev="share_{k}"' + (' target="_blank" rel="noopener"' if href.startswith("https") else "") + ">"
                    + (f'<svg class="fr-mark" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="{MARKS[k]}"/></svg>' if k in MARKS else line(k))
                    + f"<span>{escape(name)}</span></a></li>" for k, name, href in ways)
    return (f'<section class="sec" id="share"><div class="wrap fr-share"><img src="{card(r, lang)}" width="1200" height="630" loading="lazy" decoding="async" alt="{escape(" ".join(c["card"]))}">'
            f'<div><h2>{escape(c["share_h"])}</h2><p>{escape(c["share_p"])}</p>'
            f'<ul class="fr-ways">{items}</ul>'
            f'<div class="fr-copy"><input type="text" readonly value="{link}" aria-label="{field}"><button class="btn btn-dark" type="button" data-ev="share_copy" data-done="{copied}">{copy}</button></div>'
            f'<p class="fr-copied" role="status"></p>'
            f'<p class="fr-cap">{escape(c.get("follow", FOLLOW[lang][0]))} <a href="{escape(b.SITE["facebook_url"])}" data-ev="facebook_page" target="_blank" rel="noopener">{FOLLOW[lang][1]}</a>.</p></div></div></section>\n<script>{SHARE_JS}</script>')


def after(b, lang, r, c):
    """What next: one step for the reader who is choosing, who has bought, who is stuck."""
    cards = "".join(f'<li><h3>{escape(h)}</h3><p>{rich(r, p)}{onward(b, lang, r, "choosing") if not i else ""}</p>' + (f'<a class="btn btn-accent" href="#quote">{escape(go)}</a>' if how == "form"
                    else f'<a class="btn btn-light" href="{b.sms_href()}" data-ev="sms">{escape(go)}</a>') + "</li>" for i, (h, p, go, how) in enumerate(c["next"]))
    return (f'<section class="sec" id="next"><div class="wrap"><h2>{escape(c["next_h"])}</h2><ul class="fr-next-steps">{cards}</ul>'
            f'<p class="fr-cap">{escape(c["next_p"])}</p></div></section>')


def order(b, t, r, c, svc):
    """The site's own form that already knows the piece and the price."""
    own = {**t, "form_h": escape(c["form_h"]), "form_p": rich(r, c["form_p"]), "api_p": rich(r, c["form_p"]), "f_photo": c["form_photo"],
           "f_when_opts": [*t["f_when_opts"], c["form_when"]]}
    html, box = b.form(own, None, svc, own["api_p"]), 'name="details" rows="3" maxlength="600">'
    assert html.count(box) == 1, "the form has changed: the review's request must still name the piece"
    return html.replace(box, box + escape(r["product"]))


def photo(r, c, name, eager=False, more=""):
    w, h = r["photos"][name]
    f = f'/{base(r)}/{r["slug"]}-{name}'
    cap = escape(c["caps"][name])
    return (f'<figure{" class=fr-tall" if h > w else ""}><img src="{f}-720.webp" srcset="{f}-720.webp 720w, {f}-{w}.webp {w}w" sizes="(min-width:900px) 46vw, 92vw" width="{w}" height="{h}" '
            + ('fetchpriority="high"' if eager else 'loading="lazy"') + f' decoding="async" alt="{escape(r["product"])}. {cap}"><figcaption>{cap}{more}</figcaption></figure>')


def version(slug):
    """Browsers keep these files for hours: a new address for every change, or a new page would meet an old viewer."""
    base, h = os.path.join(HERE, "static", "furniture-reviews"), hashlib.sha1()
    for folder in ("3d", f"{slug}-3d"):
        for name in sorted(os.listdir(os.path.join(base, folder))):
            with open(os.path.join(base, folder, name), "rb") as f:
                h.update(f.read())
    return h.hexdigest()[:8]


def live(r, c):
    """The 3D model to open and turn, first thing in the article. The picture stands in until the model has loaded, after the page itself.
    "model" in the JSON: the viewer's script and the name of the model's file (furniture_3d/README.md)."""
    f, v = f'/furniture-reviews/{r["slug"]}', version(r["slug"])
    return (f'<div class="fr-model" id="model">'
            f'<div class="fr-live" data-live="{f}-3d/" data-viewer="{r["model"]["viewer"]}" data-files="{" ".join(r["model"]["files"])}" data-v="{v}" data-err="{escape(c["live_err"])}" data-wait="{escape(c["live_wait"])}" data-name="{escape(r["product"])}. {escape(c["live_cap"])}">'
            f'<picture><source media="(max-width:699px)" srcset="{f}-model-tall-1000.webp" width="1000" height="1000"><img src="{f}-model-wide-2400.webp" srcset="{f}-model-wide-1300.webp 1300w, {f}-model-wide-2400.webp 2400w" sizes="(min-width:1400px) 1290px, 92vw" width="2400" height="1200" fetchpriority="high" decoding="async" alt="{escape(r["product"])}. {escape(c["live_cap"])}"></picture>'
            f'<button class="btn btn-accent" type="button">{escape(c["live_go"])}</button><p class="fr-note" role="status"></p></div>'
            f'<div class="fr-keys" hidden><button class="btn btn-light" type="button" data-all="{escape(c["live_all"])}" data-shut="{escape(c["live_shut"])}">{escape(c["live_all"])}</button></div>'
            f'<p class="fr-cap">{escape(c["live_p"])} {escape(c["live_cap"])}</p></div>\n<script type="module" src="/furniture-reviews/3d/page.js?v={v}"></script>')


def drawing(r, p):
    return DRAWINGS[r["drawing"]](r, p)


def arrows(x, right, y, base, p, size=15):
    """The width above, the height on the right."""
    return (f'<path d="M0 {base:.1f}H640" stroke="#14201f" stroke-width="2"/>'
            f'<path d="M{x} 28H{right:.1f}M{x} 21v14M{right:.1f} 21v14M{right + 18:.1f} {y}V{base:.1f}M{right + 11:.1f} {y}h14M{right + 11:.1f} {base:.1f}h14" stroke="#ab412c" stroke-width="2" fill="none"/>'
            f'<text x="{(x + right) / 2:.1f}" y="17" text-anchor="middle">{escape(p["w"])}</text><text x="{right + 30:.1f}" y="{(y + base) / 2:.1f}">{escape(p["h"])}</text>')


def draw_vanity(r, p):
    """The desk with a lit mirror from the front: five drawers, two doors, shelves on both sides of the mirror."""
    k, x, y, z = 9.0, 40, 48, r["size"]
    w, h = z["width"] * k, z["height"] * k
    side, desk, base = 11 * k + 26, y + h * .43, y + h
    right, box = x + w, lambda a, b, c, d, fill="#f6f4ef", rx=2: f'<rect x="{a:.1f}" y="{b:.1f}" width="{c:.1f}" height="{d:.1f}" rx="{rx}" fill="{fill}" stroke="#8d9693" stroke-width="1.5"/>'
    pull = lambda cx, cy: f'<path d="M{cx - 14:.1f} {cy + 5:.1f}h28" stroke="#b08a4e" stroke-width="4"/>'
    g = [box(x, y, w, desk - y, "#e4e1da", 8)]
    mw = z["mirror"] * k
    mx = x + (w - mw) / 2
    for a in (x, mx + mw):
        g += [f'<path d="M{a:.1f} {y + (desk - y) * f:.1f}h{(w - mw) / 2:.1f}" stroke="#8d9693" stroke-width="4"/>' for f in (.36, .72)]
    g.append(box(mx, y, mw, desk - y - 8, "url(#fr-glass)") + f'<rect x="{mx + 14:.1f}" y="{y + 14}" width="{mw - 28:.1f}" height="{desk - y - 36:.1f}" rx="12" fill="none" stroke="#fff" stroke-width="7"/>')
    low = desk + 12
    small, mid = 33, 60
    for a in (x + 6, right - side - 6):
        g.append(box(a, low, side, base - low, "#ece9e2"))
        fx, fw = (a + 26, side - 28) if a < x + 50 else (a + 2, side - 28)
        for top, tall in ((low + 2, small), (low + small + 5, mid), (low + small + mid + 8, base - low - small - mid - 22)):
            g.append(box(fx, top, fw, tall) + pull(fx + fw / 2, top))
    g.append(box(x + side + 8, low + 2, w - 2 * side - 16, small + 10) + pull(x + w / 2, low + 2))
    g.append(box(x, desk, w, 12, "#fff", 4))
    return (f'<svg class="fr-pic" viewBox="0 0 640 {base + 14:.0f}" role="img" aria-label="{escape(p["alt"])}"><defs>'
            '<linearGradient id="fr-glass" x2="1" y2="1"><stop stop-color="#cfdcd9"/><stop offset="1" stop-color="#8fa6a1"/></linearGradient></defs>'
            + "".join(g) + arrows(x, right, y, base, p) + "</svg>")


def draw_wardrobe(r, p):
    """The wardrobe from the front with its sizes, in our own lines."""
    k, x, y, z = 4.4, 20, 48, r["size"]
    w, h, s, m = (z[n] * k for n in ("width", "height", "side", "middle"))
    base, g = y + h, []
    for left in (x, x + s + m):
        g.append(f'<rect x="{left:.1f}" y="{y + 10}" width="{s:.1f}" height="{h - 10:.1f}" fill="#59615f"/>'
                 f'<rect x="{left + 4:.1f}" y="{y + 22}" width="{s - 8:.1f}" height="{h - 34:.1f}" fill="url(#fr-door)"/>')
        g += [f'<path d="M{left + 4:.1f} {y + 22 + i * (h - 34) / 5:.1f}h{s - 8:.1f}" stroke="#c9d0cd" stroke-width="1.5"/>' for i in range(1, 5)]
    g.append(f'<rect x="{x + s - 3:.1f}" y="{y}" width="{m + 6:.1f}" height="{h:.1f}" fill="#8d9693"/>'
             f'<rect x="{x + s - 3:.1f}" y="{y}" width="{m + 6:.1f}" height="13" fill="#aeb6b3"/>')
    for i in range(3):
        left, dw = x + s + 3 + i * (m - 6) / 3, (m - 6) / 3 - 3
        g.append(f'<rect x="{left:.1f}" y="{y + 17}" width="{dw:.1f}" height="{h - 29:.1f}" fill="url(#fr-glass)" stroke="#d9dedb" stroke-width="3"/>'
                 f'<path d="M{left + dw * .2:.1f} {y + h * .5:.1f}L{left + dw * .72:.1f} {y + h * .18:.1f}M{left + dw * .2:.1f} {y + h * .62:.1f}L{left + dw * .86:.1f} {y + h * .21:.1f}" stroke="#fff" stroke-width="4" opacity=".6"/>')
    right, low = x + w, base + 28
    g.append(f'<path d="M0 {base:.1f}H640" stroke="#14201f" stroke-width="2"/>'
             f'<path d="M{x} 28h{w:.1f}M{x} 21v14M{right:.1f} 21v14M{right + 18:.1f} {y}V{base:.1f}M{right + 11:.1f} {y}h14M{right + 11:.1f} {base:.1f}h14" stroke="#ab412c" stroke-width="2" fill="none"/>')
    for tx, ty, text in ((x + w / 2, 17, p["w"]), (x + s / 2, low, p["s"]), (x + s + m / 2, low, p["m"]), (x + s * 1.5 + m, low, p["s"])):
        g.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle">{escape(text)}</text>')
    g.append(f'<text x="{right + 30:.1f}" y="{y + h / 2:.1f}">{escape(p["h"])}</text>')
    return (f'<svg class="fr-pic" viewBox="0 0 640 {base + 38:.0f}" role="img" aria-label="{escape(p["alt"])}"><defs>'
            '<linearGradient id="fr-glass" x2="1" y2="1"><stop stop-color="#e4ecea"/><stop offset="1" stop-color="#a9bcb8"/></linearGradient>'
            '<linearGradient id="fr-door" x2="1" y2="1"><stop stop-color="#7d8784"/><stop offset="1" stop-color="#565f5d"/></linearGradient></defs>'
            + "".join(g) + "</svg>")


DRAWINGS = {"wardrobe": draw_wardrobe, "vanity": draw_vanity}


def compare(b, r, c):
    """Two pieces side by side, when one review holds both."""
    if "versus" not in c:
        return ""
    head, *rows = c["versus"]
    cells = lambda row, tag: f'<th scope="{"col" if tag == "th" else "row"}">{escape(row[0])}</th>' + "".join(f"<{tag}>{escape(x)}</{tag}>" for x in row[1:])
    return b.sec(escape(c["versus_h"]), f'<table class="fr-versus"><thead><tr>{cells(head, "th")}</tr></thead><tbody>' + "".join(f"<tr>{cells(x, 'td')}</tr>" for x in rows) + "</tbody></table>")


def hub_url(b, lang):
    return f"{b.PREFIX[lang]}/furniture-reviews/"


def links(b, lang):
    """For the furniture assembly page: what we have built and reviewed."""
    return b.link_list([(r[lang]["link"], url(b, lang, r)) for r in REVIEWS] + [(ALL[lang], hub_url(b, lang))])


def hub(b, lang):
    """All reviews on one page, the newest first: the picture, the hours, the price of assembly."""
    t, path, paths, dom = b.T[lang], hub_url(b, lang), {l: hub_url(b, l) for l in b.LANGS}, b.SITE["domain"]
    svc = b.SVC_BY_SLUG["furniture-assembly"][lang]["name"]
    shown = list(reversed(REVIEWS))
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": HUB[lang], "description": HUB_P[lang], "inLanguage": lang, "url": dom + path, "publisher": {"@id": dom + "/#business"},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "url": dom + url(b, lang, r), "name": r[lang]["h1"]} for i, r in enumerate(shown, 1)]}}
    cards = ""
    for i, r in enumerate(shown):
        c, f = r[lang], f'/furniture-reviews/{r["slug"]}-model'
        hours, how = c["facts"][0]
        cards += (f'<li><a href="{url(b, lang, r)}"><img src="{f}-tall-1000.webp" width="1000" height="1000" {"" if i else 'fetchpriority="high" '}decoding="async" alt="{escape(r["product"])}. {escape(c["live_cap"])}">'
                  f'<h2>{escape(c["h1"])}</h2></a><p><b>{escape(hours)}</b> {escape(how)}</p><p class="price">{escape(money(r, c["ask"]))}</p></li>')
    html = b.head(t, f'{HUB[lang]} | {b.SITE["name"]}', HUB_P[lang], path, paths, [ld]).replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{b.svc_url(lang, 'furniture-assembly')}">{escape(svc)}</a>
  <h1>{escape(HUB[lang])}</h1>
  <p class="lead">{escape(HUB_P[lang])}</p>
  <ul class="fr-all">{cards}</ul>
</div></section>
{b.form(t, None, svc)}
</main>
"""
    return html + b.footer(t)


def page(b, lang, r):
    t, c = b.T[lang], r[lang]
    path, paths = url(b, lang, r), {l: url(b, l, r) for l in b.LANGS}
    svc = b.SVC_BY_SLUG["furniture-assembly"][lang]["name"]
    dom, shots = b.SITE["domain"], list(r["photos"])
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "description": c["desc"], "inLanguage": lang, "url": dom + path,
          "datePublished": r["updated"], "dateModified": r["updated"], "image": [dom + card(r, lang), f'{dom}/furniture-reviews/{r["slug"]}-{shots[0]}-{r["photos"][shots[0]][0]}.webp'], "about": {"@type": "Thing", "name": r["product"]},
          "author": {"@id": dom + "/#business"}, "publisher": {"@id": dom + "/#business"}}
    points = lambda items: "".join(f"<li><b>{escape(h)}</b> {rich(r, p)}</li>" for h, p in items)
    plain = lambda items: "".join(f"<li>{escape(x)}</li>" for x in items)
    top = max(r["hours"])
    bars = "".join(f'<li class="fr-{k}"><span>{escape(name)}</span><b>{escape(val)}</b><i style="width:{h / top * 100:.0f}%"></i></li>'
                   for k, h, (name, val) in zip(r["bars"], r["hours"], c["bars"]))
    facts = "".join(f"<li><b>{escape(n)}</b><span>{escape(x)}</span></li>" for n, x in c["facts"])
    ask = money(r, c["ask"])
    pics = [photo(r, c, n, more=onward(b, lang, r, n)) for n in (shots if r.get("model") else shots[1:])]
    pics.insert(-1, f'<figure>{drawing(r, c["pic"])}<figcaption>{escape(c["caps"]["size"])}</figcaption></figure>')
    pics = "".join(pics)
    model = live(r, c) if r.get("model") else ""
    html = b.head({**t, "quote_btn": escape(ask)}, f'{c["h1"]} | {b.SITE["name"]}', c["desc"], path, paths, [ld]).replace('top-cta" href="#quote"', 'top-cta" href="#next"').replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
    for old, new in (("website", "article"), (f"{dom}/og.png", dom + card(r, lang))):
        assert f'content="{old}"' in html, "the head has changed: a shared review must show its own card"
        html = html.replace(f'content="{old}"', f'content="{new}"')
    html = html.replace('<meta property="og:image:height" content="630">', f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{escape(" ".join(c["card"]))}">', 1)
    html += f"""<main id="main">
<article>
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{hub_url(b, lang)}">{escape(ALL[lang])}</a>
  <div class="{'fr-first' if model else 'fr-top'}"><div>
  <p class="fr-eye">{escape(c['eyebrow'])}</p>
  <h1>{escape(c['h1'])}</h1>
  {model}<p class="lead">{escape(c['lead'])}</p>
  <p class="from">{escape(c['meta'])}</p>
  <div class="cta"><a class="btn btn-accent" href="#next">{escape(ask)}{b.icon("right")}</a>{share_button(lang)}</div>
  </div>{"" if model else photo(r, c, shots[0], True)}</div>
  <ul class="fr-facts">{facts}</ul>
</div></section>
{b.sec(escape(c['time_h']), f'<ul class="fr-bars">{bars}</ul>', escape(c['time_p']))}
<section class="sec"><div class="wrap"><h2>{escape(c['shots_h'])}</h2><div class="fr-shots">{pics}</div></div></section>
{compare(b, r, c)}
{b.sec(escape(c['minus_h']), f'<ol class="steps fr-list">{points(c["minus"])}</ol>')}
{b.sec(escape(c['diy_h']), f'<ol class="steps fr-list">{points(c["diy"])[:-5]}{onward(b, lang, r, "diy")}</li></ol>')}
{b.sec(escape(c['cost_h']), f'<p>{rich(r, c["cost"])}</p>')}
{b.sec(escape(c['yes_h']), f'<ul class="ticks">{plain(c["yes"])}</ul><h2>{escape(c["no_h"])}</h2><ul class="crosses">{plain(c["no"])}</ul>')}
<section class="sec"><div class="wrap"><div class="fr-say"><h2>{escape(money(r, c['say_h']))}</h2><p>{escape(c['say'])}</p></div></div></section>
{client(b, r, c)}
{after(b, lang, r, c)}
{b.sec(escape(c['paid_h']), f'<p>{escape(c["paid"])}</p><p class="from">{escape(c["src"])}</p>')}
{share(b, lang, r, c)}
{b.NL.block(b, lang, "review")}
</article>
{order(b, t, r, c, svc)}
</main>
"""
    return html + b.footer({**t, "sticky_ask": money(r, c["bar"])})
