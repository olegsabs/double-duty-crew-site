"""Seasons and family stories: a layer over a finished page. A silent film of a finished wall opens it; the film, one line and the first story change with the date.

Today it dresses one unlisted sample, a copy of the memory wall page, so the wall's own files stay untouched.
"on": false in seasons.json gives the neutral version all year. ?season=<id> shows any season, ?season=base the neutral one.
"orders_on": false hides the "order by" line until the wall is on sale."""
import hashlib
import json
import os
from html import escape

import memory_wall as wall

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "seasons.json"), encoding="utf-8") as _f:
    S = json.load(_f)
URL = S["preview"]
STORY = {s["id"]: s for s in S["stories"]}


def _read(name):
    with open(os.path.join(HERE, "static", name), encoding="utf-8") as f:
        return f.read()


V = hashlib.sha1((_read("season.css") + _read("season.js")).encode()).hexdigest()[:8]
PICK = _read("season-pick.js")


def check():
    ids = [s["id"] for s in S["seasons"]]
    assert len(set(ids)) == len(ids), "two seasons share an id"
    for s in S["seasons"] + [dict(S["base"], id="base")]:
        assert s["lead_story"] in STORY, f'season {s["id"]}: no such story'
        assert s["film"] in S["film"]["clips"], f'season {s["id"]}: no such film'
    for film in S["film"]["clips"]:
        for name, limit in (("wide.mp4", 3_000_000), ("tall.mp4", 1_700_000), ("wide.webp", 160_000), ("tall.webp", 90_000)):
            assert os.path.getsize(os.path.join(HERE, "static", "seasons", f"{film}-{name}")) < limit, f"the film is too heavy: {film}-{name}"


def config():
    keep = ("id", "rule", "eyebrow", "line", "tint", "prompt", "order_by")
    base = {"id": "base", "eyebrow": S["base"]["eyebrow"], "line": "", "tint": S["base"]["tint"], "story": S["base"]["lead_story"], "film": S["base"]["film"]}
    seasons = [{k: s[k] for k in keep if s.get(k)} | {"story": s["lead_story"], "film": s["film"]} for s in S["seasons"]]
    data = {"on": S["on"], "orders": S["orders_on"], "days": S["lead_days"], "base": base, "seasons": seasons}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def poster(film):
    f = f"/seasons/{film}"
    return f'<source media="(min-width:700px)" srcset="{f}-wide.webp" width="1600" height="900"><img src="{f}-tall.webp" alt="{escape(S["base"]["alt"])}" width="720" height="1120" fetchpriority="high">'


def hero(price):
    """The picture comes from the script, so a phone loads the first frame of this season's film only."""
    b = S["base"]
    h1 = escape(b["h1"]).replace(". ", ".<br>", 1).replace(". ", '. <br class="sn-br">', 1)
    return f"""<section class="sn-top" data-sn-film>
  <picture data-alt="{escape(b['alt'])}"></picture><noscript><picture>{poster(b['film'])}</picture></noscript>
  <video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>
  <div class="wrap sn-in">
    <p class="sn-eye" data-sn="eyebrow">{escape(b['eyebrow'])}</p>
    <h1>{h1}</h1>
    <p class="sn-line" data-sn="line" hidden></p>
    <p class="sn-order" data-sn="order" hidden></p>
    <div class="sn-act"><button type="button" class="btn btn-accent" data-sn-add="hero">{escape(S['cta']['button'])}</button><p>5 frames, printed and hung<b>{wall.usd(price)}</b></p></div>
  </div>
  <span class="mw-tag">3D room, stock footage</span>
  <button type="button" class="sn-pause" aria-label="Pause the film" hidden><i></i></button>
</section>
<section class="sn-lead"><div class="wrap"><p>{escape(b['lead'])}</p><small>{escape(S['cta']['under'])}</small></div></section>
<script>window.DDC_SEASONS={config()};
{PICK}</script>"""


def stories():
    cards = "".join(f"""<li class="sn-card" data-story="{s['id']}"><img src="/seasons/f-{s['id']}-540.webp" srcset="/seasons/f-{s['id']}-540.webp 540w, /seasons/f-{s['id']}-900.webp 900w" sizes="(min-width:900px) 25vw, 78vw" alt="{escape(s['alt'])}" width="900" height="1125" loading="lazy" decoding="async">
<h3>{escape(s['title'])}</h3><p>{escape(s['text'])}</p><button type="button" class="sn-have" data-sn-add="{s['id']}">I have one like this</button></li>""" for s in S["stories"])
    return f"""<section class="sn-stories"><div class="wrap"><h2>{escape(S['stories_intro']['h2'])}</h2><p class="lead">{escape(S['stories_intro']['p'])}</p></div>
<ul class="sn-strip" tabindex="0" aria-label="Kinds of photos for a wall">{cards}</ul>
<script>(function(l,c){{c=l.querySelector('[data-story="'+DDC_SEASONS.shown.story+'"]');if(c)l.insertBefore(c,l.firstChild)}})(document.querySelector('.sn-strip'))</script>
<div class="wrap"><p class="sn-note">{escape(S['stock_note'])}</p></div></section>"""


def hunt():
    items = "".join(f'<li><button type="button" aria-pressed="false">{escape(x)}</button></li>' for x in S["prompts"]["items"])
    return f"""<section class="sn-hunt"><div class="wrap sn-hunt-in"><div><h2>{escape(S['prompts']['h2'])}</h2><p class="lead">{escape(S['prompts']['p'])} Tap the ones you found.</p></div>
<div><ul data-sn-hunt>{items}</ul>
<div class="sn-found"><p aria-live="polite" data-sn-count>Nothing found yet. Start with the oldest one.</p><button type="button" class="btn btn-accent" data-sn-add="hunt">{escape(S['cta']['button'])}</button></div></div></div></section>"""


def walker():
    """For the owner only: a row of buttons that shows the page in any season."""
    links = "".join(f'<a href="?season={s["id"]}" data-walk="{s["id"]}">{escape(s["name_ru"].split(" (")[0])}</a>' for s in S["seasons"])
    return f'<nav class="sn-walk" lang="ru" aria-label="Сезоны"><b>Год:</b><a href="?season=base" data-walk="base">Без сезона</a>{links}</nav>'


def swap(html, old, new):
    assert html.count(old) == 1, f"the memory wall page has changed, no single place for: {old[:60]}"
    return html.replace(old, new)


def page(b):
    check()
    html = wall.page(b).replace(wall.URL, URL)
    start = html.index('<section class="mw-top">')
    end = html.index("</section>", start) + len("</section>")
    html = html[:start] + hero(wall.W["prices"]["5"]) + html[end:]
    html = swap(html, '<section class="mw-how">', stories() + hunt() + '<section class="mw-how">')
    html = swap(html, "</head>", f'<link rel="stylesheet" href="/season.css?v={V}">\n</head>')
    html = swap(html, "</body>", f'<script src="/season.js?v={V}" defer></script>\n</body>')
    if not wall.W["on"]:
        html = swap(html, "</header>\n", "</header>\n" + walker())
    return html
