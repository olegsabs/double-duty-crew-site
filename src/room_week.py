"""The room of the week: one 3D room after a move, a budget, and the crew's own menu. Every tap changes the room.

Words in room_week.json, the game in static/rw.js, the look in static/rw.css, the pictures made by room_week_3d/ (its README).
"on": false in room_week.json keeps the page at an unlisted address: noindex, no analytics, an email form and a request that
cannot send. "on": true moves it to /room-of-the-week/ with the live form. Prices are menu codes, never numbers."""
import hashlib
import json
import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "room_week.json"), encoding="utf-8") as _f:
    W = json.load(_f)
ON = W["on"]
BASE = W["live"] if ON else W["preview"]
DIR = os.path.join(HERE, "static", "room-week")
FILES = ("rw.css", "rw.js")
_h = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in FILES))
for _n in sorted(os.listdir(DIR)):
    with open(os.path.join(DIR, _n), "rb") as _f:
        _h.update(_f.read())
V = _h.hexdigest()[:8]
BUDGET = 500                    # play money, not a price of ours
# job: menu code, what must be done first, where its tag hangs (percent of the picture)
JOBS = {"tv": ("W1", "", 46, 57), "dresser": ("A3", "", 21, 63), "curtain": ("W5", "", 9, 34), "shelf": ("W6", "", 74, 53), "art": ("W3M", "", 62, 68),
        "cord": ("W1d", "tv", 51, 66), "bar": ("W1c", "tv", 40, 54), "anchor": ("S1", "dresser", 21, 50)}
FROM = ("dresser",)             # assembly is "from" until the photo of the box label (principles/PRODUCT.md)
LAYERS = ("curtain", "tvfloor", "tv", "cords", "cover", "bar", "box", "dresser", "anchor", "art0", "art", "boards", "shelves")


def url(b, lang):
    return b.PREFIX[lang] + BASE


def form(b, lang):
    import newsletter as NL
    html = NL.form(b, lang, "room_week", "btn-dark")
    if ON:
        return html + f'<script src="/news.js?v={NL.V}" defer></script>'
    html = re.sub(r' data-(sitekey|link|mail)="[^"]*"', "", html).replace(" data-nl ", " data-rw-demo ", 1)
    assert "data-nl " not in html and "data-sitekey" not in html, "the closed page must not send an address"
    return html


def page(b, lang):
    import newsletter as NL
    import prices
    c = W[lang]
    html = NL.shell(b, lang, c["title"], c["desc"], url(b, lang), {l: url(b, l) for l in b.LANGS})
    links = f'<link rel="stylesheet" href="/news.css?v={NL.V}">\n<link rel="stylesheet" href="/rw.css?v={V}">\n'
    if not ON:
        tags = b.tracking()
        assert html.count(tags) == 1, "the head has changed: the closed page must not load analytics"
        html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html.replace(tags, ""))
        links += '<meta name="robots" content="noindex, nofollow, noarchive">\n<meta name="referrer" content="no-referrer">\n'
        html = html.replace('<header class="top">', f'<p class="rw-closed">{escape(c["closed"])}</p><header class="top">', 1)
    html = html.replace("</head>", links + "</head>", 1)
    data = {"v": V, "live": ON, "budget": BUDGET, "min": prices.P["MIN"], "home": b.T[lang]["home"], "layers": LAYERS, "from": FROM,
            "jobs": [{"id": k, "price": prices.P[code], "need": need, "name": c["jobs"][k]} for k, (code, need, _, _) in JOBS.items()],
            "say": {k: v for k, v in c.items() if k not in ("title", "desc", "closed", "alt", "jobs")}}
    usd = lambda k: f"$[{JOBS[k][0]}]"  # noqa: E731
    cost = lambda k: escape(c["from_"]).replace("{p}", usd(k)) if k in FROM else usd(k)  # noqa: E731
    menu = "".join(f'<button type="button" class="rw-job" data-job="{k}" aria-pressed="false"><b>{escape(c["jobs"][k])}</b><em></em><span>{cost(k)}</span></button>' for k in JOBS)
    tags = "".join(f'<button type="button" class="rw-tag" data-tag="{k}" tabindex="-1" aria-hidden="true" style="left:{x}%;top:{y}%"{" hidden" if need else ""}><i>{cost(k)}</i></button>' for k, (_, need, x, y) in JOBS.items())
    layers = "".join(f'<img src="/room-week/{n}.webp?v={V}" data-l="{n}" alt="" draggable="false"{" class=on" if n in ("tvfloor", "box", "art0", "boards") else ""}>' for n in LAYERS)
    return html + f"""<main id="main" class="rw" data-rw="{escape(json.dumps(data, ensure_ascii=False))}">
<div class="wrap rw-wrap">
<p class="rw-came" data-came hidden>{escape(c["came"])}</p>
<h1 data-h1 tabindex="-1">{escape(c["h1"])}</h1>
<div class="rw-two">
<div class="rw-stage"><div class="rw-room" data-room role="img" aria-label="{escape(c["alt"])}"><img src="/room-week/empty.webp?v={V}" width="1200" height="1000" alt="" fetchpriority="high" draggable="false">{layers}</div><div class="rw-tags" data-tags>{tags}</div>
<div class="rw-bar" data-bar><p><strong data-left>$500</strong> <span>{escape(c["left"])}</span></p><div class="rw-meter" aria-hidden="true"><i></i></div><button class="btn btn-dark" type="button" data-go disabled>{escape(c["go"])}</button></div>
<p class="rw-tip" data-tip role="status">{escape(c["tip"]["start"])}</p></div>
<div class="rw-menu" data-menu>{menu}</div>
<div class="rw-end" data-end hidden>
<section class="rw-pair" data-pair hidden></section>
<h2 data-style></h2><p data-say></p><p class="rw-sum" data-sum></p><ul data-list></ul><p class="rw-loose" data-loose hidden>{escape(c["loose"])}</p>
<div class="rw-acts"><button class="btn btn-accent" type="button" data-friend>{escape(c["friend"])}</button><button class="btn btn-light" type="button" data-order aria-expanded="false"></button></div>
<p class="rw-link" data-link role="status"></p>
<div class="rw-order" data-box hidden><form class="nl" data-zip novalidate><label class="nl-l" for="rw-zip">{escape(c["zip"])}</label><div class="nl-row"><input id="rw-zip" inputmode="numeric" autocomplete="postal-code" maxlength="5"><button class="btn btn-dark" type="submit">{escape(c["zip_go"])}</button></div><p class="nl-note" role="alert"></p></form><div data-ready hidden></div></div>
<button class="rw-again" type="button" data-again>{escape(c["again"])}</button></div>
</div>
<section class="rw-mail" data-mail hidden><div><h2>{escape(c["mail_h"])}</h2><p>{escape(c["mail_p"])}</p></div>{form(b, lang)}</section>
<p class="rw-made">{escape(c["made"])}</p>
</div></main>
<script src="/rw.js?v={V}" defer></script>
""" + b.footer(b.T[lang], bar=False)


def check():
    """The layers on the disk, the four languages and the budget agree."""
    have = {n[:-5] for n in os.listdir(DIR) if n.endswith(".webp")}
    assert have == {"empty", *LAYERS}, f"room-week pictures: {have ^ {'empty', *LAYERS}}"
    import prices
    assert sum(prices.P[j[0]] for j in JOBS.values()) > BUDGET, "the whole room must cost more than the budget"
    shape = lambda o: {k: shape(v) for k, v in o.items()} if isinstance(o, dict) else type(o).__name__  # noqa: E731
    assert all(shape(W[x]) == shape(W["en"]) for x in ("ru", "uk", "es")), "room_week.json: the languages differ"


def pages(b):
    check()
    out = {url(b, l): page(b, l) for l in b.LANGS}
    for html in out.values():
        if not ON:
            assert "noindex" in html and "data-nl " not in html and "/news.js" not in html and "gtag" not in html, "the closed page must stay closed"
    return out
