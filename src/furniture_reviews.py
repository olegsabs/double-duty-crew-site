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

from prices import P

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "furniture_reviews.json"), encoding="utf-8") as _f:
    REVIEWS = json.load(_f)
with open(os.path.join(HERE, "static", "furniture-review.css"), encoding="utf-8") as _f:
    CSS = _f.read()

HUB = {"en": "Furniture we built and reviewed", "ru": "Обзоры мебели, которую мы собрали", "uk": "Огляди меблів, які ми зібрали", "es": "Reseñas de muebles que armamos"}


def url(b, lang, r):
    return f'{b.PREFIX[lang]}/furniture-reviews/{r["slug"]}/'


def work_price(r):
    n, code = r["work"].split("*")
    return int(n) * P[code]


def money(r, text):
    work = work_price(r)
    return (text.replace("{store}", f'${r["store_price"]:,}').replace("{work}", f"${work:,}").replace("{other}", f'${r.get("store_other", 0):,}')
            .replace("{total}", f'${r["store_price"] + work:,}'))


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


def after(b, r, c):
    """What next: one step for the reader who is choosing, who has bought, who is stuck."""
    cards = "".join(f'<li><h3>{escape(h)}</h3><p>{rich(r, p)}</p>' + (f'<a class="btn btn-accent" href="#quote">{escape(go)}</a>' if how == "form"
                    else f'<a class="btn btn-light" href="{b.sms_href()}" data-ev="sms">{escape(go)}</a>') + "</li>" for h, p, go, how in c["next"])
    return (f'<section class="sec" id="next"><div class="wrap"><h2>{escape(c["next_h"])}</h2><ul class="fr-next-steps">{cards}</ul>'
            f'<p class="fr-cap">{escape(c["next_p"])}</p></div></section>')


def order(b, t, r, c, svc):
    """The site's own form that already knows the piece and the price."""
    own = {**t, "form_h": escape(c["form_h"]), "form_p": rich(r, c["form_p"]), "api_p": rich(r, c["form_p"]), "f_photo": c["form_photo"],
           "f_when_opts": [*t["f_when_opts"], c["form_when"]]}
    html, box = b.form(own, None, svc, own["api_p"]), 'name="details" rows="3" maxlength="600">'
    assert html.count(box) == 1, "the form has changed: the review's request must still name the piece"
    return html.replace(box, box + escape(r["product"]))


def photo(r, c, name, eager=False):
    w, h = r["photos"][name]
    f = f'/furniture-reviews/{r["slug"]}-{name}'
    cap = escape(c["caps"][name])
    return (f'<figure><img src="{f}-720.webp" srcset="{f}-720.webp 720w, {f}-{w}.webp {w}w" sizes="(min-width:900px) 46vw, 92vw" width="{w}" height="{h}" '
            + ('fetchpriority="high"' if eager else 'loading="lazy"') + f' decoding="async" alt="{escape(r["product"])}. {cap}"><figcaption>{cap}</figcaption></figure>')


def version(slug):
    """Browsers keep these files for hours: a new address for every change, or a new page would meet an old viewer."""
    base, h = os.path.join(HERE, "static", "furniture-reviews"), hashlib.sha1()
    for folder in ("3d", f"{slug}-3d"):
        for name in sorted(os.listdir(os.path.join(base, folder))):
            with open(os.path.join(base, folder, name), "rb") as f:
                h.update(f.read())
    return h.hexdigest()[:8]


def live(r, c):
    """The 3D model to open and turn, first thing in the article. The picture stands in until the model has loaded, after the page itself."""
    f, v = f'/furniture-reviews/{r["slug"]}', version(r["slug"])
    return (f'<div class="fr-model" id="model">'
            f'<div class="fr-live" data-live="{f}-3d/" data-v="{v}" data-err="{escape(c["live_err"])}" data-wait="{escape(c["live_wait"])}" data-name="{escape(r["product"])}. {escape(c["live_cap"])}">'
            f'<picture><source media="(max-width:699px)" srcset="{f}-model-tall-1000.webp" width="1000" height="1000"><img src="{f}-model-wide-2400.webp" srcset="{f}-model-wide-1300.webp 1300w, {f}-model-wide-2400.webp 2400w" sizes="(min-width:1400px) 1290px, 92vw" width="2400" height="1200" fetchpriority="high" decoding="async" alt="{escape(r["product"])}. {escape(c["live_cap"])}"></picture>'
            f'<button class="btn btn-accent" type="button">{escape(c["live_go"])}</button><p class="fr-note" role="status"></p></div>'
            f'<div class="fr-keys" hidden><button class="btn btn-light" type="button" data-all="{escape(c["live_all"])}" data-shut="{escape(c["live_shut"])}">{escape(c["live_all"])}</button></div>'
            f'<p class="fr-cap">{escape(c["live_p"])} {escape(c["live_cap"])}</p></div>\n<script type="module" src="/furniture-reviews/3d/page.js?v={v}"></script>')


def drawing(r, p):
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


def links(b, lang):
    """For the furniture assembly page: what we have built and reviewed."""
    return b.link_list([(r[lang]["link"], url(b, lang, r)) for r in REVIEWS])


def page(b, lang, r):
    t, c = b.T[lang], r[lang]
    path, paths = url(b, lang, r), {l: url(b, l, r) for l in b.LANGS}
    svc = b.SVC_BY_SLUG["furniture-assembly"][lang]["name"]
    dom = b.SITE["domain"]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "description": c["desc"], "inLanguage": lang, "url": dom + path,
          "datePublished": r["updated"], "dateModified": r["updated"], "image": f'{dom}/furniture-reviews/{r["slug"]}-open-{r["photos"]["open"][0]}.webp', "about": {"@type": "Thing", "name": r["product"]},
          "author": {"@id": dom + "/#business"}, "publisher": {"@id": dom + "/#business"}}
    points = lambda items: "".join(f"<li><b>{escape(h)}</b> {rich(r, p)}</li>" for h, p in items)
    plain = lambda items: "".join(f"<li>{escape(x)}</li>" for x in items)
    top = max(r["hours"])
    bars = "".join(f'<li class="fr-{k}"><span>{escape(name)}</span><b>{escape(val)}</b><i style="width:{h / top * 100:.0f}%"></i></li>'
                   for k, h, (name, val) in zip(("guess", "real", "next"), r["hours"], c["bars"]))
    facts = "".join(f"<li><b>{escape(n)}</b><span>{escape(x)}</span></li>" for n, x in c["facts"])
    ask = money(r, c["ask"])
    model = live(r, c) if r.get("model") else ""
    html = b.head({**t, "quote_btn": escape(ask)}, f'{c["h1"]} | {b.SITE["name"]}', c["desc"], path, paths, [ld]).replace('top-cta" href="#quote"', 'top-cta" href="#next"').replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
    html += f"""<main id="main">
<article>
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{b.svc_url(lang, 'furniture-assembly')}">{escape(svc)}</a>
  <div class="{'fr-first' if model else 'fr-top'}"><div>
  <p class="fr-eye">{escape(c['eyebrow'])}</p>
  <h1>{escape(c['h1'])}</h1>
  {model}<p class="lead">{escape(c['lead'])}</p>
  <p class="from">{escape(c['meta'])}</p>
  <div class="cta"><a class="btn btn-accent" href="#next">{escape(ask)}{b.icon("right")}</a></div>
  </div>{"" if model else photo(r, c, 'open', True)}</div>
  <ul class="fr-facts">{facts}</ul>
</div></section>
{b.sec(escape(c['time_h']), f'<ul class="fr-bars">{bars}</ul>', escape(c['time_p']))}
<section class="sec"><div class="wrap"><h2>{escape(c['shots_h'])}</h2><div class="fr-shots">{photo(r, c, "open") if r.get("model") else ""}{photo(r, c, 'closed')}{photo(r, c, 'drawers')}<figure>{drawing(r, c['pic'])}<figcaption>{escape(c['caps']['size'])}</figcaption></figure>{photo(r, c, 'boxes')}</div></div></section>
{b.sec(escape(c['minus_h']), f'<ol class="steps fr-list">{points(c["minus"])}</ol>')}
{b.sec(escape(c['diy_h']), f'<ol class="steps fr-list">{points(c["diy"])}</ol>')}
{b.sec(escape(c['cost_h']), f'<p>{rich(r, c["cost"])}</p>')}
{b.sec(escape(c['yes_h']), f'<ul class="ticks">{plain(c["yes"])}</ul><h2>{escape(c["no_h"])}</h2><ul class="crosses">{plain(c["no"])}</ul>')}
<section class="sec"><div class="wrap"><div class="fr-say"><h2>{escape(money(r, c['say_h']))}</h2><p>{escape(c['say'])}</p></div></div></section>
{client(b, r, c)}
{after(b, r, c)}
{b.sec(escape(c['paid_h']), f'<p>{escape(c["paid"])}</p><p class="from">{escape(c["src"])}</p>')}
</article>
{order(b, t, r, c, svc)}
</main>
"""
    return html + b.footer({**t, "sticky_ask": money(r, c["bar"])})
