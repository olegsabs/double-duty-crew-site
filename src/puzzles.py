"""The 3D puzzles: a hub and one page for each. Words in puzzles.json, pictures made by puzzles_3d/ (its README), the game in static/pz.js.

The order on a page: play, the result at once, then an email opens our breakdown (the newsletter's own form), then a ZIP code
of South Florida opens the price. A reader who signed up once sees every breakdown open.

"on": false in puzzles.json keeps the pages at an unlisted address: noindex, no analytics, and an email form that cannot send.
"on": true moves them to /puzzles/ with the live form. "count": true turns on "8 of 10 people"; the Worker must know /api/puzzle first.
Answers come only from pages of this site and from our own timings. Prices are menu codes."""
import hashlib
import json
import os
import re
from html import escape

import memory_wall as mw

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "puzzles.json"), encoding="utf-8") as _f:
    W = json.load(_f)
ON = W["on"]
BASE = W["live"] if ON else W["preview"]
DIR = os.path.join(HERE, "static", "puzzles")
FILES = ("pz.css", "pz.js")
_h = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in FILES))
for _n in sorted(os.listdir(DIR)):
    with open(os.path.join(DIR, _n), "rb") as _f:
        _h.update(_f.read())
V = _h.hexdigest()[:8]
SLUG = {"tv": "what-holds-the-tv", "minutes": "how-many-hours", "five": "five-mistakes", "sofa": "over-the-sofa"}
# Where the answers come from: pages of this site. "tv/" pages live in the TV guide, the rest among the answers.
FROM = {"tv": ("mount-tv-concrete-wall-condo", "tv/big-tv-86-inch-and-up"), "minutes": (),
        "five": ("tv/how-high-to-mount-tv", "hide-tv-wires-condo", "baby-proofing-anchor-furniture-tv", "hang-heavy-mirror-art-concrete-wall", "curtain-rods-blinds-concrete-condo"),
        "sofa": ("hang-heavy-mirror-art-concrete-wall",)}
WALLS = (("concrete", "anchor"), ("wood", "lag"), ("steel", "other"))
TURN = 13                       # pictures of a wall, 6 degrees apart
SOFA, WIDE = 84.0, 3150 / 25.4  # inches: the sofa and the whole picture (puzzles_3d/sofa.py)
ROWS = ("MLM", "MMMMM", "SMLMS")
MIDDLE = 31.5                   # percent of the picture's height where the middle of the frames hangs
# Where to tap, in percent of the picture: left, top, right, bottom. The first match wins.
SPOTS = (("mir", 49.2, 26.5, 59.3, 59.6), ("rod", 57.6, 13.5, 99, 23), ("rod", 58, 23, 69, 89), ("rod", 87, 18, 99, 68), ("tv", 20, 21, 46.6, 48.2), ("cord", 39.5, 48.2, 51.5, 81.5), ("cab", 0, 21, 15.2, 90.5))


def url(b, lang, pid=""):
    return b.PREFIX[lang] + BASE + (SLUG[pid] + "/" if pid else "")


def width(row):
    return sum(mw.SIZE[k][0] for k in row) + mw.GAP * (len(row) - 1)


def facts():
    """The numbers in the texts must be the numbers of the memory wall and of the review."""
    prints, walls = [sum(mw.PRINT[k][0] for k in r) for r in ROWS], [width(r) for r in ROWS]
    text = W["en"]["p"]["sofa"]["out"][2][1]
    for n in [str(p) for p in prints] + [f"{w:.1f}" for w in walls]:
        assert re.search(rf"\b{re.escape(n)}\b", text), f"over-the-sofa: the text must say {n}"
    assert [w < SOFA for w in walls] == [True, False, False]


def shell(b, lang, title, desc, pid=""):
    import newsletter as NL
    path, paths = url(b, lang, pid), {l: url(b, l, pid) for l in b.LANGS}
    html = NL.shell(b, lang, title, desc, path, paths)
    links = f'<link rel="stylesheet" href="/news.css?v={NL.V}">\n<link rel="stylesheet" href="/pz.css?v={V}">\n'
    if not ON:
        tags = b.tracking()
        assert html.count(tags) == 1, "the head has changed: the closed page must not load analytics"
        html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html.replace(tags, ""))
        links += '<meta name="robots" content="noindex, nofollow, noarchive">\n<meta name="referrer" content="no-referrer">\n'
        html = html.replace('<header class="top">', f'<p class="pz-closed">{escape(W[lang]["preview"])}</p><header class="top">', 1)
    return html.replace("</head>", links + "</head>", 1)


def form(b, lang, pid):
    import newsletter as NL
    html = NL.form(b, lang, "puzzle_" + pid, "btn-accent")
    if ON:
        return html + f'<script src="/news.js?v={NL.V}" defer></script>'
    html = re.sub(r' data-(sitekey|link|mail)="[^"]*"', "", html).replace(" data-nl ", " data-pz-demo ", 1)
    assert "data-nl " not in html and "data-sitekey" not in html, "the closed page must not send an address"
    return html


def tv(b, c, u):
    tabs = "".join(f'<button type="button" data-w="{i}" aria-pressed="{"true" if i == 0 else "false"}">{escape(c["wall"])} {i + 1}</button>' for i in range(3))
    opts = "".join(f'<button type="button" class="pz-opt" data-o="{k}" aria-pressed="false">{escape(v)}</button>' for k, v in c["opts"].items())
    return f"""<div class="pz-two"><div>
  <div class="pz-seg" role="group">{tabs}</div>
  <div class="pz-turn" data-turn><img src="/puzzles/concrete-ask-00.webp?v={V}" width="820" height="820" alt="" fetchpriority="high" draggable="false"></div>
  <label class="pz-range"><span>{escape(c["turn"])}</span><input type="range" min="0" max="{TURN - 1}" value="0"></label>
</div><div class="pz-side"><p class="pz-now" data-now>{escape(c["wall"])} 1</p><div class="pz-opts">{opts}</div><button class="btn btn-accent" type="button" data-check disabled>{escape(u["check"])}</button></div></div>"""


def minutes(b, c, u, lang):
    r = next(x for x in b.FR.REVIEWS if x["slug"] == "meble-aria-117-wardrobe")
    live = b.FR.live(r, r[lang]).replace("btn btn-accent", "btn btn-dark", 1)
    return f"""{live}
<div class="pz-guess"><label for="pz-h">{escape(c["label"])}</label><output data-out for="pz-h"></output>
<input id="pz-h" type="range" min="1" max="12" step="0.25" value="2"><button class="btn btn-accent" type="button" data-check>{escape(u["check"])}</button></div>"""


def five(b, c, u):
    lay = "".join(f'<img src="/puzzles/five-{n}.webp?v={V}" data-lay="{n}" alt="" loading="lazy" draggable="false">' for n in ("tv", "cord", "tvcord", "mir", "rod", "mirrod", "cab", "right"))
    names = "".join(f'<li data-n="{k}"><span>{escape(v)}</span></li>' for k, v in c["names"].items())
    return f"""<p class="pz-swipe">{escape(c["swipe"])}</p><div class="pz-pan" tabindex="0" role="group" aria-label="{escape(c["alt"])}"><div class="pz-room" data-room>
  <img src="/puzzles/five-wrong.webp?v={V}" width="1800" height="1012" alt="{escape(c["alt"])}" fetchpriority="high" draggable="false">{lay}</div></div>
<div class="pz-bar"><p role="status"><b data-found>{escape(c["found"].replace("{n}", "0"))}</b> <span data-time aria-hidden="true">0:00</span> <span data-say></span></p><button class="btn btn-light" type="button" data-rest>{escape(c["rest"])}</button></div>
<ul class="pz-names">{names}</ul>"""


def sofa(b, c, u):
    rows, n = "", 0
    for i, row in enumerate(ROWS):
        x, out = (WIDE - width(row)) / 2, ""
        for k in row:
            (w, h), (pw, ph) = mw.SIZE[k], mw.PRINT[k]
            out += (f'<i style="left:{x / WIDE * 100:.2f}%;top:calc({MIDDLE}% - {h / WIDE * 100 / 2:.2f}cqw);width:{w / WIDE * 100:.2f}%;aspect-ratio:{w}/{h};--e:{0.875 / WIDE * 100:.3f}cqw;--m:{2 / WIDE * 100:.3f}cqw">'
                    f'<img src="/mw/p{n % mw.PHOTOS + 1}.webp" alt="" loading="lazy" style="aspect-ratio:{pw}/{ph}"></i>')
            x, n = x + w + mw.GAP, n + 1
        rows += f'<div class="pz-row" data-row="{i}">{out}</div>'
    opts = "".join(f'<button type="button" class="pz-opt" data-o="{i}" aria-pressed="false"><b>{escape(a)}</b><span>{escape(d)}</span><em data-wide="{width(ROWS[i]):.1f}"></em></button>' for i, (a, d) in enumerate(c["opts"]))
    lines = "".join(f'<u style="left:{(WIDE + s * SOFA) / 2 / WIDE * 100:.2f}%"></u>' for s in (-1, 1))
    return f"""<div class="pz-two"><div class="pz-wall" data-wall><img src="/puzzles/sofa.webp?v={V}" width="1600" height="1200" alt="{escape(c["alt"])}" fetchpriority="high">{lines}{rows}</div>
<div class="pz-side"><div class="pz-opts">{opts}</div><button class="btn btn-accent" type="button" data-check disabled>{escape(u["check"])}</button></div></div>"""


def breakdown(b, lang, pid, c, u):
    if pid == "five":
        items = "".join(f"<li><h3>{escape(c['names'][k])}</h3><p>{escape(v)}</p></li>" for k, v in c["out"].items())
    else:
        items = "".join(f"<li><h3>{escape(a)}</h3><p>{escape(p)}</p></li>" for a, p in c["out"])
    links = []
    for s in FROM[pid]:
        a = next(x for x in (b.G.TV_ARTICLES if s.startswith("tv/") else b.G.ANSWERS) if x["slug"] == s.removeprefix("tv/"))
        links.append(((b.tv_url if s.startswith("tv/") else b.answer_url)(lang, a["slug"]), a[lang]["q"]))
    if pid == "minutes":
        r = next(x for x in b.FR.REVIEWS if x["slug"] == "meble-aria-117-wardrobe")
        links.append((b.FR.url(b, lang, r), r[lang]["link"]))
    more = "".join(f'<li><a href="{h}">{escape(t)}</a></li>' for h, t in links)
    stock = f' {escape(c["stock"])}' if "stock" in c else ""
    return f"""<section class="sec pz-why" data-why hidden><div class="wrap split"><header><h2 tabindex="-1">{escape(u["why"])}</h2></header><div><ol>{items}</ol>
<div class="pz-fl" data-fl hidden><h3>{escape(u["fl"])}</h3><p>{escape(c["fl"])}</p><a class="btn btn-dark" href="{b.T[lang]["home"]}#quote">{escape(u["ask"])}</a></div>
<ul class="pz-more">{more}</ul><p class="pz-made">{escape(u["made"])}{stock}</p></div></div></section>"""


def page(b, lang, pid):
    u, c = W[lang], W[lang]["p"][pid]
    ids = list(SLUG)
    nxt = ids[(ids.index(pid) + 1) % len(ids)]
    game = minutes(b, c, u, lang) if pid == "minutes" else {"tv": tv, "five": five, "sofa": sofa}[pid](b, c, u)
    say = {k: v for k, v in c.items() if k in ("wall", "res", "h", "m", "exact", "off", "better", "same", "worse", "found", "miss", "all", "wide", "yes", "no", "tap", "card_r", "card_t", "crowd")}
    import newsletter as NL
    say |= {k: u[k] for k in ("you", "shared", "save", "demo_h", "demo_p")} | {k: NL.W[lang][k] for k in ("bad", "zip", "zip_go", "zip_bad", "zip_p", "zip_ok")} | {"h1": c["h1"], "name": b.SITE["name"]}
    data = {"id": pid, "v": V, "say": say, "live": ON, "count": "/api/puzzle" if ON and W["count"] else "", "pic": f"/puzzles/card-{pid}.webp?v={V}",
            "right": {"tv": [r for _, r in WALLS], "sofa": 0, "minutes": 7.25, "five": 5}[pid], "walls": [w for w, _ in WALLS], "turn": TURN, "spots": SPOTS if pid == "five" else []}
    html = shell(b, lang, c["title"], c["desc"], pid)
    fr = f"<style>{b.FR.CSS}</style>" if pid == "minutes" else ""
    return html + f"""<main id="main" class="pz" data-pz="{escape(json.dumps(data, ensure_ascii=False))}">{fr}
<section class="pz-top"><div class="wrap"><a class="pz-back" href="{url(b, lang)}">{escape(u["all"])}</a><h1>{escape(c["h1"])}</h1><p class="lead">{escape(c["lead"])}</p>
<div class="pz-game" data-game>{game}</div>
<div class="pz-res" data-res hidden><h2 tabindex="-1" data-res-h></h2><p data-res-p hidden></p><p data-crowd hidden></p>
<div class="cta"><button class="btn btn-light" type="button" data-share>{escape(u["share"])}</button><a class="btn btn-light" href="{url(b, lang, nxt)}">{escape(u["next"])}</a></div><div data-card></div></div>
</div></section>
<section class="sec nl-sec" data-gate hidden><div class="wrap split"><header><h2>{escape(u["gate_h"])}</h2><p class="sub">{escape(u["gate_p"])}</p></header><div>{form(b, lang, pid)}</div></div></section>
{breakdown(b, lang, pid, c, u)}
</main>
<script src="/pz.js?v={V}" defer></script>
""" + b.footer(b.T[lang], bar=False)


def hub(b, lang):
    u = W[lang]
    h = u["hub"]
    cards = "".join(f'<li><a href="{url(b, lang, p)}"><img src="/puzzles/card-{p}.webp?v={V}" width="900" height="675" alt="" {"" if i < 2 else "loading=lazy "}decoding="async"><h2>{escape(u["p"][p]["card"])}</h2></a><p>{escape(u["p"][p]["card_p"])}</p></li>' for i, p in enumerate(SLUG))
    return shell(b, lang, h["title"], h["desc"]) + f"""<main id="main" class="pz"><section class="pz-top"><div class="wrap"><h1>{escape(h["h1"])}</h1><p class="lead">{escape(h["lead"])}</p><ul class="pz-hub">{cards}</ul></div></section></main>
""" + b.footer(b.T[lang], bar=False)


def pages(b):
    """address -> page, in every language"""
    facts()
    out = {}
    for lang in b.LANGS:
        out[url(b, lang)] = hub(b, lang)
        out |= {url(b, lang, p): page(b, lang, p) for p in SLUG}
    if not ON:
        for u, html in out.items():
            assert "noindex, nofollow" in html and "/news.js" not in html and "data-nl " not in html, f"{u}: a closed page must stay closed"
    return out
