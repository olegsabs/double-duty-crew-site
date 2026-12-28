"""Pull-out shelves for the visitor's own kitchen cabinets. They tap a cabinet, it opens, they choose the shelves and see the price.

A sister of the memory wall (memory_wall.py) and it wears the same clothes: mw.css for the panel, the ticket and the sections, ks.css for the kitchen.
"on": false in pullout_shelves.json keeps it at an unlisted address: noindex, no ad tags, and a form that cannot send.
"on": true moves it to /lp/pull-out-shelves/ with the ad tags and the live form. Launch steps: README, "Pull-out shelves"."""
import hashlib
import json
import os
import re
from html import escape

import memory_wall as mw

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "pullout_shelves.json"), encoding="utf-8") as _f:
    W = json.load(_f)
URL = W["live"] if W["on"] else W["preview"]
V = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in ("ks.css", "ks.js"))).hexdigest()[:8]
usd, TICK = mw.usd, mw.TICK
CAB = {c["id"]: c for c in W["cabinets"]}


def price(n):
    """Dollars for n shelves. ks.js counts the same way."""
    p = W["price"]
    return p["base"] + p["shelf"] * max(p["min"], n)


COUNT = sum(W["start"])
LOW, START = price(0), price(COUNT)
EACH = round(START / COUNT)
assert price(W["price"]["max"]) < 2500, "the biggest kitchen with a shown price passes the limit for one job"
assert len(W["run"]) == len(W["start"]) and COUNT <= W["price"]["max"]


def amounts():
    return {LOW, START, EACH}


def _img(kind, state):
    """One slice of the kitchen: every slice is 106 inches high at 14 pixels per inch, so slices stand side by side."""
    w = W["stove"] if kind == "r" else CAB[kind]["w"]
    return f'<img src="/ks/{kind}{state}.webp" width="{w * 14}" height="1484" alt="">'


def designer():
    run = ""
    for kind, n in zip(W["run"], W["start"]):
        if kind == "r":
            run += f'<div class="ks-c" style="--w:{W["stove"]}">{_img("r", 0)}</div>'
        else:
            run += f'<button type="button" class="ks-c" data-k="{kind}" data-n="{n}" style="--w:{CAB[kind]["w"]}" aria-label="{escape(CAB[kind]["name"])} cabinet">{_img(kind, n)}</button>'
    total = sum(W["stove"] if k == "r" else CAB[k]["w"] for k in W["run"])
    add = "".join(f'<button type="button" data-add="{c["id"]}"><b>+ {escape(c["name"])}</b><small>{escape(c["note"])}</small></button>' for c in W["cabinets"])
    data = escape(json.dumps({"price": W["price"], "extra": W["extra"], "cab": CAB}))
    return f"""<section class="mw-lab ks-lab" id="kitchen" data-ks="{data}">
  <div class="ks-view">
    <div class="ks-room" style="--all:{total}"><div class="ks-run" data-ks-run>{run}</div></div>
    <div class="ks-seg" role="group" aria-label="What to show"><button type="button" data-show="today" aria-pressed="false">Today</button><button type="button" data-show="new" aria-pressed="true">With pull-outs</button></div>
    <span class="mw-tag">3D picture, not our job</span>
  </div>
  <div class="mw-panel">
    <fieldset><legend>Which cabinets drive you crazy?</legend><p class="ks-tip">Tap one in the picture, or use the buttons. Every width costs the same.</p><ul class="ks-list" data-ks-list></ul></fieldset>
    <fieldset><legend>Got more cabinets? <span>Add them</span></legend><div class="ks-add">{add}</div><p class="ks-tip" data-ks-full hidden>That is as many as fit in this picture. Tell us about the rest in the note below.</p></fieldset>
    <div class="mw-sum"><p role="status"><output class="mw-total" data-ks-total>{usd(START)}</output><small><span data-ks-per>{COUNT} shelves, {usd(EACH)} each.</span> {escape(W["in_price"])} Before sales tax.</small></p><a class="btn btn-accent" href="#quote">I want these shelves</a></div>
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
                                   f'<link rel="stylesheet" href="/ks.css?v={V}">\n</head>', 1)
    form = b.ads_form(t, {"service": "pull-out-shelves", "more": "See everything we do", "details": "Your kitchen",
                          "form_h": "Ready to stop kneeling?", "form_p": "Leave your number. We text you back, you send a few photos, and we agree on a day to measure."}, "Pull-out shelves")
    form = form.replace(escape(t["f_photo"].replace("[PH]", SITE["phone_display"])), "You pay only after we measure and you say yes to the list.")
    old = '<label>Your kitchen<textarea name="details" rows="3" maxlength="600"></textarea></label>'
    assert old in form, "the shared form changed: the pull-out shelves ticket no longer fits it"
    form = form.replace(old, '<textarea name="details" maxlength="600" hidden></textarea>'
                             '<label>Anything we should know? <span class="mw-opt-note">Optional</span>'
                             '<textarea data-ks-note rows="2" maxlength="250" placeholder="A cabinet that leaked, a corner, a date you need it by"></textarea></label>')
    form = form.replace(f'>{escape(t["api_send"])}</button>', '>Send my kitchen</button>')
    ticket = f"""<div class="mw-ticket">
      <div class="ks-mini" data-ks-mini inert aria-hidden="true"></div>
      <div class="mw-tk">
        <p class="mw-tprice"><output data-ks-total>{usd(START)}</output><small>{escape(W["in_price"])} Before sales tax.</small></p>
        <ul class="mw-chips" data-ks-chips></ul>
        <a class="mw-change" href="#kitchen">Change something</a>
      </div>
      <ul class="mw-promise"><li>{TICK}Pay nothing today</li><li>{TICK}We measure first</li><li>{TICK}Your kitchen stays</li></ul>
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
    facts = "".join(f"<li><b>{escape(x)}</b><span>{escape(y)}</span></li>" for x, y in W["facts"])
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
{designer()}
<section class="mw-how"><div class="wrap"><h2>No new kitchen. Just new shelves.</h2><ol>{steps}</ol></div></section>
{b.sec("Will it fit yours?", f'<ul class="ks-facts">{facts}</ul>')}
{b.sec("All of this is in the price", f'<ul class="ticks mw-inc">{inc}</ul>')}
{form}
{b.faq_html(t, W["faq"])}
</main>
<footer class="foot"><div class="wrap">
  <div class="row"><span class="logo">{b.logo()}</span><span class="place">{escape(t['footer_area'])}</span><a {call}>{SITE['phone_display']}</a><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a></div>
  <div class="row"><span>{escape(SITE['hours_en'])}</span><a class="push" href="/privacy/">{escape(t['pp'])}</a><a href="/terms/">{escape(t['terms'])}</a></div>
  <p class="fine">{escape(t['fine'])} The kitchen is a 3D picture, not our job. Your shelves are made to your cabinets and look a little different.</p>
</div></footer>
<div class="sticky" data-sticky><a class="btn btn-accent" href="#quote" data-ks-bar>I want these shelves</a><a class="btn btn-light" {call}>Call</a></div>
<script src="/app.js?v={b.ASSET_V}" defer></script>
<script src="/ks.js?v={V}" defer></script>
</body>
</html>
"""
