"""Condo watch: sensors, visits and one owner page for a condo that stands empty. The visitor builds the plan and sees the price.

A sister of the memory wall (memory_wall.py): mw.css dresses the panel, the ticket and the sections, cw.css the floor plan.
"on": false in condo_watch.json keeps it at an unlisted address: noindex, no ad tags, and a form that cannot send.
"on": true moves it to /lp/condo-watch/ with the ad tags and the live form. Launch steps: README, "Condo watch"."""
import hashlib
import json
import os
import re
from html import escape

import memory_wall as mw

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "condo_watch.json"), encoding="utf-8") as _f:
    W = json.load(_f)
with open(os.path.join(HERE, "condo_watch_plan.svg"), encoding="utf-8") as _f:
    PLAN = _f.read().strip()
URL = W["live"] if W["on"] else W["preview"]
V = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in ("cw.css", "cw.js"))).hexdigest()[:8]
P, usd, TICK = W["prices"], mw.usd, mw.TICK
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
START = {"size": "2", "plan": "two", "from": 4, "to": 10}  # two bedrooms, every two weeks, away from May to November
SEASON = P[START["plan"]] * (START["to"] - START["from"]) + P["kit"]


def amounts():
    return set(P.values()) | {SEASON}


def _radio(kind, value, inner, on):
    return (f'<label class="mw-opt"><input type="radio" name="cw-{kind}" value="{value}"{" checked" if on else ""}>'
            f'<span>{inner}</span></label>')


def _months(name, label, on):
    opts = "".join(f'<option value="{i}"{" selected" if i == on else ""}>{m}</option>' for i, m in enumerate(MONTHS))
    return f'<label>{label}<select data-cw-{name}>{opts}</select></label>'


def designer():
    first = W["trouble"][0]
    trouble = "".join(f'<button type="button" data-cw-t="{x["id"]}" aria-pressed="{"true" if x is first else "false"}">{escape(x["name"])}</button>' for x in W["trouble"])
    line = "".join(f"<li><b>{escape(a)}</b><span>{escape(c)}</span></li>" for a, c in first["steps"])
    sizes = "".join(_radio("size", v, f"<b>{escape(n)}</b>" + (f"<small>+{usd(P['room'])} a month</small>" if v == "3" else ""), v == START["size"]) for v, n in W["sizes"])
    plans = "".join(_radio("plan", v, f"<b>{escape(n)}</b><em>{usd(P[v])}</em><small>a month</small>", v == START["plan"]) for v, n, _ in W["plans"])
    near = "".join(_radio("near", n, f"<b>{n}{'+' if n == W['neighbors'] else ''}</b>", n == 0) for n in range(W["neighbors"] + 1))
    extras = "".join(f'<label class="cw-ck"><input type="checkbox" data-cw-x="{k}"><span>{escape(n)}</span><b>+{usd(P[k])}{per}</b></label>' for k, n, per in W["extras"])
    away = range(START["from"], START["to"])
    cal = "".join(f'<li class="{"is-away" if i in away else ""}{" is-storm" if 4 < i < 11 else ""}">{m[0]}</li>' for i, m in enumerate(MONTHS))
    data = escape(json.dumps({"p": P, "plans": W["plans"], "sizes": W["sizes"], "extras": W["extras"], "trouble": W["trouble"], "months": MONTHS}, ensure_ascii=False))
    return f"""<section class="cw-try"><div class="wrap" data-cw="{data}">
  <div class="cw-plan">{PLAN}<p>A drawing, not a real condo. Each dot is a sensor, and the times are an example.</p></div>
  <div><h2>Cause some trouble. See what happens.</h2><div class="cw-seg" role="group" aria-label="What goes wrong">{trouble}</div><ol class="cw-line" data-cw-line aria-live="polite">{line}</ol></div>
</div></section>
<section class="cw-build" id="plan"><div class="wrap">
  <div class="mw-panel">
    <h2>Build it for your condo</h2>
    <fieldset><legend>How big is it?</legend><div class="cw-3">{sizes}</div></fieldset>
    <fieldset><legend>When are you away?</legend><div class="cw-when">{_months("from", "I leave in", START["from"])}{_months("to", "I am back in", START["to"])}</div><ol class="cw-cal" data-cw-cal aria-hidden="true">{cal}</ol><p class="cw-tip">Red line: hurricane season, June to November.</p></fieldset>
    <fieldset><legend>How often should we visit?</legend><div class="cw-3">{plans}</div></fieldset>
    <fieldset><legend>Anything else? <span>Optional</span></legend>{extras}</fieldset>
    <fieldset><legend>How many neighbors in your building join too?</legend><div class="cw-4">{near}</div><p class="cw-tip">Each one takes {usd(P["neighbor"])} a month off for everyone there. One trip instead of two, and we share the saving.</p></fieldset>
  </div>
  <div class="cw-bill mw-sum"><p role="status"><output class="mw-total" data-cw-total>{usd(P[START["plan"]])}</output><small>a month, visits and sensor alerts included. Before any sales tax.</small></p><dl data-cw-bill><div><dt>Sensors and setup, one time</dt><dd>{usd(P["kit"])}</dd></div><div><dt>Whole season, {START["to"] - START["from"]} months</dt><dd>{usd(SEASON)}</dd></div></dl><a class="btn btn-accent" href="#quote">I want this plan</a></div>
</div></section>"""


def owner():
    facts = "".join(f"<li><b>{escape(a)}</b>{escape(c)}</li>" for a, c in W["facts"])
    visit = "".join(f"<div><dt>{escape(a)}</dt><dd>{escape(c)}</dd></div>" for a, c in W["visit"])
    return (f'<ul class="cw-facts">{facts}</ul><div class="cw-visit"><h3>Last visit, July 14</h3><dl>{visit}</dl></div>'
            '<p class="cw-tip">A sample of the page you get. The condo, the numbers and the visit are made up.</p>')


def page(b):
    """b is the build module: its header, form and footer pieces are shared with the other ad pages."""
    t, SITE, icon = b.T["en"], b.SITE, b.icon
    html = b.head(t, W["title"], W["desc"], URL, {l: URL for l in b.LANGS})
    html = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', "", html[:html.index('<div class="rvbar">')])
    if not W["on"]:
        html = html.replace(b.tracking(), "")
    robots = "noindex" if W["on"] else "noindex, nofollow, noarchive"
    html = html.replace("</head>", f'<meta name="robots" content="{robots}">\n<link rel="stylesheet" href="/lp.css?v={b.LP_V}">\n<link rel="stylesheet" href="/mw.css?v={mw.V}">\n'
                                   f'<link rel="stylesheet" href="/cw.css?v={V}">\n</head>', 1)
    form = b.ads_form(t, {"service": "condo-watch", "more": "See everything we do", "details": "Your condo",
                          "form_h": "Want us to look after it?", "form_p": "Leave your number. We text you back and agree on a day to meet at the condo."}, "Condo watch")
    form = form.replace(escape(t["f_photo"].replace("[PH]", SITE["phone_display"])), "Please do not send door codes or say where a key is.")
    old = '<label>Your condo<textarea name="details" rows="3" maxlength="600"></textarea></label>'
    assert old in form, "the shared form changed: the condo watch ticket no longer fits it"
    form = form.replace(old, '<textarea name="details" maxlength="600" hidden></textarea>'
                             '<label>Anything we should know? <span class="mw-opt-note">Optional</span>'
                             '<textarea data-cw-note rows="2" maxlength="250" placeholder="The building, the day you leave, plants"></textarea></label>')
    form = form.replace(f'>{escape(t["api_send"])}</button>', '>Send my plan</button>')
    ticket = f"""<div class="mw-ticket">
      <div class="mw-tk">
        <p class="mw-tprice"><output data-cw-total>{usd(P[START["plan"]])}</output><small>a month, plus <span data-cw-once>{usd(P["kit"])} once for the sensors and setup</span></small></p>
        <ul class="mw-chips" data-cw-chips></ul>
        <a class="mw-change" href="#plan">Change something</a>
      </div>
      <ul class="mw-promise"><li>{TICK}Pay nothing today</li><li>{TICK}We meet first</li><li>{TICK}No repair without your yes</li></ul>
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
    honest = "".join(f"<li><b>{escape(x)}</b> {escape(y)}</li>" for x, y in W["honest"])
    call = f'href="tel:{SITE["phone_e164"]}" data-ev="call"'
    return html + f"""{banner}<header class="top"><div class="wrap top-in">
  <span class="logo">{b.logo()}</span>
  <a class="btn btn-sm btn-light lp-tel" {call}>{icon("phone")}{SITE['phone_display']}</a>
</div></header>
<main id="main" class="lp mw">
<section class="mw-top"><div class="wrap">
  <h1>{escape(W['h1'])}</h1>
  <p class="lead">{escape(W['lead'])} <b>From {usd(P["month"])} a month.</b></p>
</div></section>
{designer()}
<section class="mw-how"><div class="wrap"><h2>Three steps, then you relax</h2><ol>{steps}</ol></div></section>
{b.sec("Your condo on one page", owner())}
{b.sec("What we do not promise", f'<ul class="cw-honest">{honest}</ul>')}
{form}
{b.faq_html(t, W["faq"])}
</main>
<footer class="foot"><div class="wrap">
  <div class="row"><span class="logo">{b.logo()}</span><span class="place">{escape(t['footer_area'])}</span><a {call}>{SITE['phone_display']}</a><a href="mailto:{SITE['email']}" data-ev="email">{SITE['email']}</a></div>
  <div class="row"><span>{escape(SITE['hours_en'])}</span><a class="push" href="/privacy/">{escape(t['pp'])}</a><a href="/terms/">{escape(t['terms'])}</a></div>
  <p class="fine">{escape(t['fine'])}</p>
</div></footer>
<div class="sticky" data-sticky><a class="btn btn-accent" href="#quote" data-cw-bar>I want this plan</a><a class="btn btn-light" {call}>Call</a></div>
<script src="/app.js?v={b.ASSET_V}" defer></script>
<script src="/cw.js?v={V}" defer></script>
</body>
</html>
"""
