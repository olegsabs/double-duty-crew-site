"""The memory wall: photos printed, framed and hung for one price. A page of its own with a wall the visitor arranges.

"on": false in memory_wall.json keeps it at an unlisted address: noindex, no ad tags, and a form that cannot send.
"on": true moves it to /lp/memory-wall/ with the ad tags and the live form. Launch steps: README, "Memory wall"."""
import hashlib
import json
import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "memory_wall.json"), encoding="utf-8") as _f:
    W = json.load(_f)
URL = W["live"] if W["on"] else W["preview"]
V = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in ("mw.css", "mw.js"))).hexdigest()[:8]
PHOTOS = 15


def usd(n):
    return f"${n:,}"


def _pick(kind, value, inner, on):
    return (f'<label class="mw-opt mw-{kind}"><input type="radio" name="mw-{kind}" value="{value}"{" checked" if on else ""}>'
            f'<span>{inner}</span></label>')


TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


# Outer size of a frame in inches: the print, a 2 inch mat and the frame. A lower-case letter is the same frame on its side.
SIZE = {"S": (13.75, 15.75), "M": (16.75, 19.75), "L": (21.75, 25.75)}
GAP = 2.2
# The print inside each frame, in inches: what the visitor's photo is cropped to, and what "too small to print" is measured against.
PRINT = {"S": (8, 10), "M": (11, 14), "L": (16, 20)}
# The face finder runs in the visitor's browser and is fetched only after they pick photos (static/mw/face, see README).
FACE_V = "1.7.15"


def boxes(cols):
    """Where each frame of a layout sits, in inches from the layout's own top left corner: (x, y, w, h). mw.js draws the wall the same way."""
    def size(k):
        w, h = SIZE[k.upper()]
        return (w, h) if k.isupper() else (h, w)
    tall = max(sum(size(k)[1] for k in c) + GAP * (len(c) - 1) for c in cols)
    out, x = [], 0
    for c in cols:
        w = max(size(k)[0] for k in c)
        y = (tall - sum(size(k)[1] for k in c) - GAP * (len(c) - 1)) / 2
        for k in c:
            out.append((x + (w - size(k)[0]) / 2, y, *size(k)))
            y += size(k)[1] + GAP
        x += w + GAP
    return out, x - GAP, tall


def sketch(cols):
    bs, w, h = boxes(cols)
    rects = "".join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1"/>' for x, y, bw, bh in bs)
    return f'<svg class="mw-sk" viewBox="-2 {-(60 - h) / 2 - 2:.1f} {w + 4:.1f} 64" aria-hidden="true">{rects}</svg>'


LOW = min(W["prices"][str(s["n"])] for s in W["sets"])  # the cheapest wall, for every "from"


def per_frame():
    """What one frame costs in each set, and what each of the five frames added by the next set costs. Whole dollars."""
    p, ns = W["prices"], [s["n"] for s in W["sets"]]
    each = {n: round(p[str(n)] / n) for n in ns}
    step = {b: round((p[str(b)] - p[str(a)]) / (b - a)) for a, b in zip(ns, ns[1:])}
    return each, step


def _set(s, each, step, prev):
    n = s["n"]
    more = f'<small class="mw-next">next {n - prev} frames at {usd(step[n])} each</small>' if n in step else ""
    pick = f'<i class="mw-pick">{escape(s["pick"])}</i>' if s.get("pick") else ""
    return (f'{pick}<b>{escape(s["title"])}</b><small>{escape(s["name"])} · {escape(s["note"])}</small>'
            f'<em>{usd(W["prices"][str(n)])}</em><small class="mw-per">{usd(each[n])} a frame</small>{more}')


def sizes():
    """The three frames drawn to one scale, beside the small stick-on tile people know, so the size reads without a ruler."""
    names = {"S": "Small", "M": "Medium", "L": "Large"}
    tile = 8
    total = sum(SIZE[k][0] for k in "LMS") + tile
    out = legend = ""
    for i, k in enumerate("LMS"):
        (w, h), (pw, ph) = SIZE[k], PRINT[k]
        out += (f'<figure style="--w:{w / total:.4f}"><div class="mw-sz-f" style="padding:{0.875 / w * 100:.2f}%"><div style="padding:{2 / (w - 1.75) * 100:.2f}%">'
                f'<img src="/mw/p{(2, 5, 9)[i]}.webp" alt="" loading="lazy" style="aspect-ratio:{pw}/{ph}"></div></div><figcaption>{names[k]}</figcaption></figure>')
        legend += f'<li><b>{names[k]}</b><span>{pw} × {ph} in print</span><span>{round(w)} × {round(h)} in framed</span></li>'
    out += f'<figure style="--w:{tile / total:.4f}"><div class="mw-sz-t"></div><figcaption>Tile</figcaption></figure>'
    legend += f'<li><b>Tile</b><span>a stick-on photo tile, {tile} × {tile} in</span><span>here only for scale</span></li>'
    return (f'<div class="mw-sz">{out}</div><ul class="mw-sz-l">{legend}</ul><p class="mw-sz-note">Drawn to one scale. Every print sits behind a 2-inch white mat '
            f'in a wood frame, so the large frame is nearly two feet wide and over two feet tall. Sizes are rounded to the inch.</p>')


def designer():
    p = W["prices"]
    each, step = per_frame()
    sets = "".join(_pick("set", s["n"], _set(s, each, step, W["sets"][i - 1]["n"] if i else 0), s["n"] == 10) for i, s in enumerate(W["sets"]))
    styles = "".join(_pick("style", s["id"], f'<i class="mw-sw mw-sw-{s["id"]}"></i><b>{escape(s["name"])}</b><small>{escape(s["note"])}</small>', s["id"] == "oak") for s in W["styles"])
    layouts = "".join(_pick("layout", l["id"], f'{sketch(l["cols"]["10"])}<b>{escape(l["name"])}</b><small>{escape(l["note"])}</small>', l["id"] == "mix") for l in W["layouts"])
    for l in W["layouts"]:
        assert all(sum(map(len, l["cols"][str(s["n"])])) == s["n"] for s in W["sets"]), f'layout {l["id"]}: the number of frames does not match the set'
    walls = "".join(_pick("wall", w["id"], f'<i class="mw-dot" style="background:{w["hex"]}"></i><b>{escape(w["name"])}</b>', w["id"] == "none") for w in W["walls"])
    sizes = (_pick("size", "std", f'<b>Regular wall</b><em>+{usd(p["paint"])}</em><small>up to 12 ft wide, 9 ft high</small>', True)
             + _pick("size", "big", "<b>Bigger wall or hallway</b><em>by photo</em><small>you get the price before you decide</small>", False))
    data = escape(json.dumps({"prices": p, "walls": {w["id"]: w["hex"] for w in W["walls"]},
                               "size": SIZE, "print": PRINT, "face": FACE_V, "gap": GAP, "layouts": {l["id"]: l["cols"] for l in W["layouts"]}}))
    return f"""<section class="mw-lab" id="wall" data-mw="{data}">
  <div class="mw-room" role="img" aria-label="Example of a memory wall over a wooden bench">
    <img src="/mw/room-900.webp" srcset="/mw/room-900.webp 900w, /mw/room-1600.webp 1600w" sizes="(min-width:900px) 60vw, 100vw" width="1600" height="1466" alt="" fetchpriority="high">
    <div class="mw-paint"></div>
    <div class="mw-frames"></div>
    <button type="button" class="mw-scale" data-mw-scale aria-pressed="false"></button>
    <span class="mw-tag">Example, stock photos</span>
    <div class="mw-own-wall" data-mw-wallbar hidden><label>Frame size<input type="range" min="0.5" max="2" step="0.01" value="1" aria-label="Size of the frames on your wall"></label><button type="button" data-wall="back">Sample room</button></div>
    <div class="mw-act" hidden><button type="button" data-act="edit">Move &amp; zoom</button><button type="button" data-act="swap">Replace</button><button type="button" data-act="done">Done</button></div>
  </div>
  <div class="mw-panel">
    <label class="mw-try"><input type="file" accept="image/*" multiple>{{camera}}<span><b>Start with your photos</b><small>Add them all at once and the wall sizes itself to fit. They stay on your phone until you send a request.</small></span></label>
    <label class="mw-try mw-try2"><input type="file" accept="image/*" data-mw-wall>{{camera}}<span><b>See it on your own wall</b><small>Take a photo of the wall, facing it. The photo stays on your phone.</small></span></label>
    <p class="mw-fit" hidden></p>
    <fieldset><legend>How many?</legend><div class="mw-row mw-two">{sets}</div></fieldset>
    <fieldset><legend>Which layout?</legend><div class="mw-row">{layouts}</div></fieldset>
    <fieldset><legend>Which frame?</legend><div class="mw-row mw-four">{styles}</div></fieldset>
    <fieldset><legend>Paint the wall? <span>Optional, +{usd(p["paint"])} for a regular wall</span></legend><div class="mw-row mw-walls">{walls}</div></fieldset>
    <fieldset class="mw-big" hidden><legend>How big is the wall?</legend><div class="mw-row mw-two">{sizes}</div></fieldset>
    <label class="mw-opt mw-holes"><input type="checkbox" name="mw-holes"><span><b>Fill the holes left by old pictures</b><em data-mw-holes>+{usd(p["holes"])}</em><small>Optional. Up to 10 small nail or screw holes on that wall: filled, sanded and touched up with your own paint.</small></span></label>
    <div class="mw-sum"><p><output class="mw-total">{usd(p["10"])}</output><small>Prints, frames, delivery and hanging. Before sales tax.</small></p><a class="btn btn-accent" href="#quote">I want this wall</a></div>
  </div>
  <dialog class="mw-ed" data-mw-ed aria-label="Move and zoom the photo"><div class="mw-ed-in">
  <div class="mw-ed-stage" data-mw-stage><img alt=""></div>
  <p class="mw-ed-tip">Drag the photo to move it. Pinch or slide to zoom.</p>
  <input type="range" min="1" max="3" step="0.01" value="1" aria-label="Zoom">
  <p class="mw-ed-q" hidden></p>
  <div class="mw-ed-row"><button type="button" class="btn btn-light" data-ed="auto">Reset</button><button type="button" class="btn btn-accent" data-ed="ok">Done</button></div>
</div></dialog>
</section>"""


def film():
    """The hanging film: a picture until it is tapped, so nobody downloads it unasked. Phones get the tall cut."""
    f, p = "/mw/hang-1", W["prices"]
    return f"""<figure class="mw-film" data-mw-film="{f}">
  <picture><source media="(min-width:700px)" srcset="{f}-wide.webp" width="1920" height="1080"><img src="{f}-tall.webp" width="864" height="1080" loading="lazy" alt="Ten framed photos hung over a sideboard"></picture>
  <video muted playsinline controls preload="none" hidden></video>
  <button type="button" aria-label="Play the film, 28 seconds, no sound"><i></i><span>Watch it go up · 28 s</span></button>
  <figcaption>A rendered film, not a real home; the photos are stock examples. Filling old holes ({usd(p["holes"])}) and painting the wall ({usd(p["paint"])}) are options, not part of every wall.</figcaption>
</figure>"""


def page(b):
    """b is the build module: its header, form and footer pieces are shared with the other ad pages."""
    t, SITE, icon = b.T["en"], b.SITE, b.icon
    html = b.head(t, W["title"], W["desc"], URL, {l: URL for l in b.LANGS})
    html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html[:html.index('<div class="rvbar">')])
    if not W["on"]:
        html = html.replace(b.tracking(), "")
    robots = "noindex" if W["on"] else "noindex, nofollow, noarchive"
    html = html.replace("</head>", f'<meta name="robots" content="{robots}">\n<link rel="stylesheet" href="/lp.css?v={b.LP_V}">\n<link rel="stylesheet" href="/mw.css?v={V}">\n</head>', 1)
    form = b.ads_form(t, {"service": "memory-wall", "more": "See everything we do", "details": "Your wall",
                          "form_h": "Like it? Let's put it up.", "form_p": "Leave your number. We text you back, you send the photos, and you see your real wall before you pay anything."}, "Memory wall")
    form = form.replace(escape(t["f_photo"].replace("[PH]", SITE["phone_display"])), "You pay only after you see your wall and like it.")
    # The choices travel in the hidden "details" field; the visitor sees them as the ticket above the form and types only a note.
    old = f'<label>Your wall<textarea name="details" rows="3" maxlength="600"></textarea></label>'
    assert old in form, "the shared form changed: the memory wall ticket no longer fits it"
    form = form.replace(old, '<textarea name="details" maxlength="600" hidden></textarea>'
                             '<label>Anything we should know? <span class="mw-opt-note">Optional</span>'
                             '<textarea data-mw-note rows="2" maxlength="300" placeholder="Stairs, a TV on that wall, a date you need it by"></textarea></label>')
    form = form.replace(f'>{escape(t["api_send"])}</button>', '>Send my wall</button>')
    ticket = f"""<div class="mw-ticket">
      <div class="mw-mini" data-mw-mini inert aria-hidden="true"></div>
      <div class="mw-tk">
        <p class="mw-tprice"><output data-mw-total>{usd(W["prices"]["10"])}</output><small data-mw-per></small><small>{escape(W["in_price"])} Before sales tax.</small></p>
        <ul class="mw-chips" data-mw-chips></ul>
        <a class="mw-change" href="#wall">Change something</a>
        <p class="mw-sent" data-mw-sent role="status" hidden></p>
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
{designer().replace("{camera}", icon("camera"))}
<section class="mw-how"><div class="wrap"><h2>You send photos. We do the rest.</h2><ol>{steps}</ol></div></section>
{b.sec("How it goes on your wall", film(), cls="mw-films")}
{b.sec("Real frames, real size", sizes(), cls="mw-szs")}
{b.sec("All of this is in the price", f'<ul class="ticks mw-inc">{inc}</ul>')}
{form}
<section class="mw-priv"><div class="wrap"><h2>{escape(W['privacy'][0])}</h2><p>{escape(W['privacy'][1])}</p></div></section>
{b.faq_html(t, W["faq"])}
</main>
<footer class="foot"><div class="wrap">
  <div class="row"><span class="logo">{b.logo()}</span><span class="place">{escape(t['footer_area'])}</span><a {call}>{SITE['phone_display']}</a><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a></div>
  <div class="row"><span>{escape(SITE['hours_en'])}</span><a class="push" href="/privacy/">{escape(t['pp'])}</a><a href="/terms/">{escape(t['terms'])}</a></div>
  <p class="fine">{escape(t['fine'])} The room and the photos in it are stock pictures, not our job. Frame sizes on the wall are approximate.</p>
</div></footer>
<div class="mw-peek" data-mw-peek inert aria-hidden="true"></div>
<div class="sticky" data-sticky><a class="btn btn-accent" href="#quote" data-mw-bar>I want this wall</a><a class="btn btn-light" {call}>Call</a></div>
<script src="/app.js?v={b.ASSET_V}" defer></script>
<script src="/mw.js?v={V}" defer></script>
</body>
</html>
"""
