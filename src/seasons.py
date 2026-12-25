"""Seasons and family stories: a layer over a finished page. The scene and one line change with the date, the page itself does not.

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
        assert os.path.exists(os.path.join(HERE, "static", "seasons", f'{s["id"]}-800.webp')), f'season {s["id"]}: no picture'
        assert os.path.getsize(os.path.join(HERE, "static", "seasons", f'{s["id"]}-800.webp')) < 62000, f'season {s["id"]}: the phone picture is too heavy'


def config():
    keep = ("id", "rule", "eyebrow", "line", "alt", "tint", "prompt", "order_by", "pos", "up")
    base = {"id": "base", "eyebrow": S["base"]["eyebrow"], "line": "", "alt": S["base"]["alt"], "tint": S["base"]["tint"], "story": S["base"]["lead_story"]}
    seasons = [{k: s[k] for k in keep if s.get(k)} | {"story": s["lead_story"]} for s in S["seasons"]]
    data = {"on": S["on"], "orders": S["orders_on"], "days": S["lead_days"], "base": base, "seasons": seasons, "alts": {s["id"]: s["alt"] for s in S["stories"]}}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def hero(price):
    b = S["base"]
    pic = f"/seasons/base-800.webp"
    return f"""<section class="sn-top"><div class="wrap sn-in">
  <div class="sn-say">
    <p class="sn-eye" data-sn="eyebrow">{escape(b['eyebrow'])}</p>
    <h1>{escape(b['h1'])}</h1>
    <p class="sn-line" data-sn="line" hidden></p>
  </div>
  <div class="sn-scene">
    <img data-sn="scene" alt="" width="800" height="1000" fetchpriority="high">
    <div class="sn-print"><p class="sn-tag">5 frames, hung <b>{wall.usd(price)}</b><i></i></p><span><img data-sn="print" alt="" width="240" height="300"></span></div>
    <span class="mw-tag">Stock photos</span>
    <noscript><style>.sn-scene>[data-sn],.sn-print{{display:none!important}}</style><img src="{pic}" alt="{escape(b['alt'])}" width="800" height="1000"></noscript>
  </div>
  <div class="sn-act"><p class="lead">{escape(b['lead'])}</p><p class="sn-order" data-sn="order" hidden></p><button type="button" class="btn btn-accent" data-sn-add="hero">{escape(S['cta']['button'])}</button><small>{escape(S['cta']['under'])}</small></div>
</div></section>
<script>window.DDC_SEASONS={config()};
{PICK}</script>"""


def stories():
    looks = ("oak", "gallery", "gold")
    cards = "".join(f"""<li class="sn-card" data-story="{s['id']}"><span class="sn-frame sn-{looks[i % 3]}"><img src="/seasons/s-{s['id']}-640.webp" alt="{escape(s['alt'])}" width="640" height="800" loading="lazy" decoding="async"></span>
<div><h3>{escape(s['title'])}</h3><p>{escape(s['text'])}</p><p class="sn-hint"><b>Look for:</b> {escape(s['hint'])}</p>
<button type="button" class="sn-have" data-sn-add="{s['id']}">I have one like this</button></div></li>""" for i, s in enumerate(S["stories"]))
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
