"""The photo wall: the visitor's own picture printed as wallpaper and hung. They see it in a room or on a photo of their own wall, set the size and get the price.

A sister of the memory wall (memory_wall.py) and it wears the same clothes: mw.css for the panel, the ticket and the sections, fw.css for the wall itself.
"on": false in photo_wall.json keeps it at an unlisted address: noindex, no ad tags, and a form that cannot send.
"on": true moves it to /lp/photo-wall/ with the ad tags and the live form. Launch steps: README, "Photo wall"."""
import hashlib
import json
import os
import re
from html import escape

import memory_wall as mw

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "photo_wall.json"), encoding="utf-8") as _f:
    W = json.load(_f)
URL = W["live"] if W["on"] else W["preview"]
V = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in ("fw.css", "fw.js"))).hexdigest()[:8]
usd, TICK = mw.usd, mw.TICK


def price(w, h):
    """Dollars for a wall w by h feet. fw.js counts the same way."""
    p = W["price"]
    return p["base"] + p["sqft"] * max(p["min_sqft"], w * h)


LOW = price(0, 0)
_lo, _hi = W["size"]["w"], W["size"]["h"]
START = price(_lo[2], _hi[2])
assert price(_lo[1], _hi[1]) < W["price"]["top"], "the biggest wall on the slider passes the limit for one job"


def amounts():
    return {LOW, START}


def _slider(key, label):
    lo, hi, now = W["size"][key]
    return (f'<label class="fw-size"><span>{label}</span><output data-fw-out="{key}">{now} ft</output>'
            f'<input type="range" min="{lo}" max="{hi}" step="0.5" value="{now}" data-fw="{key}"></label>')


def designer(icon):
    first = W["samples"][0]
    samples = "".join(mw._pick("sample", s["id"], f'<img src="/fw/{s["id"]}-s.webp" alt="" loading="lazy"><b>{escape(s["name"])}</b>', s is first) for s in W["samples"])
    surfaces = "".join(mw._pick("surface", s["id"], f'<b>{escape(s["name"])}</b><small>{escape(s["note"])}</small>', s["id"] == "smooth") for s in W["surfaces"])
    kinds = "".join(mw._pick("kind", s["id"], f'<b>{escape(s["name"])}</b><small>{escape(s["note"])}</small>', s["id"] == "peel") for s in W["kinds"])
    data = escape(json.dumps({"price": W["price"], "strip": W["size"]["strip"], "dpi": W["dpi"], "samples": {s["id"]: [s["w"], s["h"], s.get("x", .5)] for s in W["samples"]}}))
    return f"""<section class="mw-lab fw-lab" id="wall" data-fw-lab="{data}">
  <div class="fw-view">
  <div class="mw-room fw-room" data-fw-room>
    <img class="fw-photo" src="/mw/room-900.webp" srcset="/mw/room-900.webp 900w, /mw/room-1600.webp 1600w" sizes="(min-width:900px) 60vw, 100vw" width="1600" height="1466" alt="A room with the picture printed across the whole wall" fetchpriority="high">
    <canvas class="fw-clean" aria-hidden="true"></canvas>
    <div class="fw-layer"><div class="fw-print"><img src="/fw/{first["id"]}.webp" alt="" fetchpriority="high"></div></div>
    <canvas class="fw-back" aria-hidden="true"></canvas>
    <div class="fw-corners" hidden>{"".join(f'<button type="button" data-c="{i}" aria-label="{n} corner of the wall, arrow keys move it"></button>' for i, n in enumerate(("Top left", "Top right", "Bottom right", "Bottom left")))}</div>
    <span class="mw-tag" data-fw-tag>Example, stock photos</span>
  </div>
  <div class="fw-tools" data-fw-tools hidden>
    <p data-fw-tip></p>
    <div><button type="button" data-tool="corners" aria-pressed="true">Corners</button><button type="button" data-tool="brush" aria-pressed="false">Bring furniture forward</button><button type="button" data-tool="undo" hidden>Undo</button><button type="button" data-tool="sample">Sample room</button></div>
  </div>
  </div>
  <div class="mw-panel">
    <label class="mw-try"><input type="file" accept="image/*" data-fw-file>{icon("camera")}<span><b data-fw-try>Start with your photo</b><small>It stays on your phone while you try things.</small></span></label>
    <label class="mw-try mw-try2"><input type="file" accept="image/*" data-fw-wall>{icon("camera")}<span><b>See it on your own wall</b><small>Stand facing it and take the pictures down first. It stays on your phone too.</small></span></label>
    <fieldset data-fw-samples><legend>Or play with one of these</legend><div class="mw-row mw-four fw-samples">{samples}</div></fieldset>
    <fieldset><legend>How big is the wall?</legend><div class="fw-sizes">{_slider("w", "Wide")}{_slider("h", "High")}</div></fieldset>
    <fieldset><legend>What part of the photo?</legend>
      <div class="fw-sheet" data-fw-sheet tabindex="0" role="group" aria-label="The whole print. Drag it, or use the arrow keys, to choose what shows"><img src="/fw/{first["id"]}.webp" alt=""><i></i></div>
      <label class="fw-zoom">Zoom<input type="range" min="1" max="3" step="0.01" value="1" data-fw-zoom></label>
      <p class="fw-note">This is the whole print. Drag it to move the photo. <span data-fw-strips></span></p>
      <p class="fw-q" data-fw-q role="status"></p>
    </fieldset>
    <fieldset><legend>How does the wall feel?</legend><div class="mw-row">{surfaces}</div><p class="fw-note" data-fw-prep hidden>A bumpy wall has to be made smooth first. You get that price from a photo, before you decide.</p></fieldset>
    <fieldset><legend>Which wallpaper? <span>Same price</span></legend><div class="mw-row mw-two">{kinds}</div></fieldset>
    <div class="mw-sum"><p><output class="mw-total" data-fw-total>{usd(START)}</output><small>Print, delivery and hanging. Before sales tax.</small></p><a class="btn btn-accent" href="#quote">I want this wall</a></div>
  </div>
</section>"""


def page(b):
    """b is the build module: its header, form and footer pieces are shared with the other ad pages."""
    t, SITE, icon = b.T["en"], b.SITE, b.icon
    html = b.head(t, W["title"], W["desc"], URL, {l: URL for l in b.LANGS})
    html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html[:html.index('<div class="rvbar">')])
    if not W["on"]:
        html = html.replace(b.tracking(), "")
    robots = "noindex" if W["on"] else "noindex, nofollow, noarchive"
    html = html.replace("</head>", f'<meta name="robots" content="{robots}">\n<link rel="stylesheet" href="/lp.css?v={b.LP_V}">\n<link rel="stylesheet" href="/mw.css?v={mw.V}">\n'
                                   f'<link rel="stylesheet" href="/fw.css?v={V}">\n</head>', 1)
    form = b.ads_form(t, {"service": "photo-wall", "more": "See everything we do", "details": "Your wall",
                          "form_h": "Like it? Let's put it up.", "form_p": "Leave your number. We text you back, you send the photo, and you see your real wall before you pay anything."}, "Photo wall")
    form = form.replace(escape(t["f_photo"].replace("[PH]", SITE["phone_display"])), "You pay only after you see your wall and like it.")
    old = '<label>Your wall<textarea name="details" rows="3" maxlength="600"></textarea></label>'
    assert old in form, "the shared form changed: the photo wall ticket no longer fits it"
    form = form.replace(old, '<textarea name="details" maxlength="600" hidden></textarea>'
                             '<label>Anything we should know? <span class="mw-opt-note">Optional</span>'
                             '<textarea data-fw-notes rows="2" maxlength="300" placeholder="A door or outlets on that wall, fresh paint, a date you need it by"></textarea></label>')
    form = form.replace(f'>{escape(t["api_send"])}</button>', '>Send my wall</button>')
    ticket = f"""<div class="mw-ticket">
      <div class="fw-mini" data-fw-mini inert aria-hidden="true"></div>
      <div class="mw-tk">
        <p class="mw-tprice"><output data-fw-total>{usd(START)}</output><small>All of this is in the price: the check of your photo, the print, delivery and hanging by the two of us. Before sales tax.</small></p>
        <ul class="mw-chips" data-fw-chips></ul>
        <a class="mw-change" href="#wall">Change something</a>
      </div>
      <ul class="mw-promise"><li>{TICK}Pay nothing today</li><li>{TICK}You see your wall first</li><li>{TICK}Two rounds of changes included</li></ul>
    </div>"""
    banner = ""
    if not W["on"]:
        form = form.replace('id="qform"', 'id="mw-off" inert', 1).replace(f'data-api="{SITE["lead_api"]}"', 'data-api=""').replace('type="submit"', 'type="button" disabled')
        form = form.replace("<form ", '<p class="mw-closed">Preview. This service is not on sale yet, so the form is switched off.</p><form ', 1)
        assert 'id="qform"' not in form and 'type="submit"' not in form and SITE["lead_api"] not in form, "the closed page must not send requests"
        banner = '<p class="mw-banner">Preview. Not on sale yet.</p>'
    at = form.index('<p class="mw-closed">' if not W["on"] else "<form ")
    form = form[:at] + ticket + form[at:]
    steps = "".join(f'<li><i>{i}</i><div><b>{escape(x)}</b><p>{escape(y)}</p></div></li>' for i, (x, y) in enumerate(W["steps"], 1))
    inc = "".join(f"<li>{escape(x)}</li>" for x in W["included"])
    call = f'href="tel:{SITE["phone_e164"]}" data-ev="call"'
    return html + f"""{banner}<header class="top"><div class="wrap top-in">
  <span class="logo">{b.logo()}</span>
  <a class="btn btn-sm btn-light lp-tel" {call}>{icon("phone")}{SITE['phone_display']}</a>
</div></header>
<main id="main" class="lp mw">
<section class="mw-top"><div class="wrap">
  <h1>{escape(W['h1'])}</h1>
  <p class="lead">{escape(W['lead'])} <b>From {usd(LOW)}.</b></p>
</div></section>
{designer(icon)}
<section class="mw-how"><div class="wrap"><h2>One photo. We do the rest.</h2><ol>{steps}</ol></div></section>
{b.sec("All of this is in the price", f'<ul class="ticks mw-inc">{inc}</ul>')}
{form}
<section class="mw-priv"><div class="wrap"><h2>{escape(W['privacy'][0])}</h2><p>{escape(W['privacy'][1])}</p></div></section>
{b.faq_html(t, W["faq"])}
</main>
<footer class="foot"><div class="wrap">
  <div class="row"><span class="logo">{b.logo()}</span><span class="place">{escape(t['footer_area'])}</span><a {call}>{SITE['phone_display']}</a><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a></div>
  <div class="row"><span>{escape(SITE['hours_en'])}</span><a class="push" href="/privacy/">{escape(t['pp'])}</a><a href="/terms/">{escape(t['terms'])}</a></div>
  <p class="fine">{escape(t['fine'])} The room and the sample pictures are stock photos, not our job. The preview is approximate.</p>
</div></footer>
<div class="sticky" data-sticky><a class="btn btn-accent" href="#quote" data-fw-bar>I want this wall</a><a class="btn btn-light" {call}>Call</a></div>
<script src="/app.js?v={b.ASSET_V}" defer></script>
<script src="/fw.js?v={V}" defer></script>
</body>
</html>
"""
