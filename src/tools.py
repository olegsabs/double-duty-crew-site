"""Free tools: /tools/<slug>/, in four languages. Words in tools.json, look in static/tools.css, the counting in static/tools-hang.js.

A tool gives the visitor a result on the page (principles/PRODUCT.md, 8) and is useful to people far from Florida too:
the request form at the end says where we work. The rules:
- the page counts with plain geometry and says so; a habit of galleries or decorators is named as theirs, never as our rule;
- what we do on a job comes from the answers of /answers/ and nothing is added to it;
- the first result is counted here, so the page reads whole without scripts; tools-hang.js counts the same way.
"""
import json
import os
from html import escape

import links as LK

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "tools.json"), encoding="utf-8") as _f:
    TOOLS = json.load(_f)
with open(os.path.join(HERE, "static", "tools.css"), encoding="utf-8") as _f:
    CSS = _f.read()
with open(os.path.join(HERE, "static", "tools-hang.js"), encoding="utf-8") as _f:
    HANG_JS = _f.read()

EYE = 57    # inches from the floor to the middle of a picture: the height galleries hang at
ABOVE = 8   # inches between the top of the furniture and the bottom of the frame: decorators name 6 to 10
SIDE = 24   # inches of wall drawn on each side of the furniture
ROOM = 96   # the height of the wall in the drawing: 8 feet


def url(b, lang, tool=None):
    return f'{b.PREFIX[lang]}/tools/' + (f'{tool["slug"]}/' if tool else "")


def eighths(x):
    """Inches the way a tape measure shows them: 57 3/8."""
    n = round(x * 8)
    whole, part = divmod(n, 8)
    if not part:
        return str(whole)
    for d in (2, 4, 8):
        if part * d % 8 == 0:
            return f"{whole} {part * d // 8}/{d}" if whole else f"{part * d // 8}/{d}"


def hang(v):
    """Where the nails go. v: count, width, height, gap, drop, span and base (0 = a bare wall), all in inches.
    Returns (height of the nails from the floor, their distances from the left edge, top of the frames) or None when the row is wider than the wall or the furniture."""
    row = v["count"] * v["width"] + (v["count"] - 1) * v["gap"]
    if row > v["span"]:
        return None
    top = v["base"] + ABOVE + v["height"] if v["base"] else EYE + v["height"] / 2
    left = (v["span"] - row) / 2
    return top - v["drop"], [left + i * (v["width"] + v["gap"]) + v["width"] / 2 for i in range(v["count"])], top


def drawing(v, res):
    """The wall to scale: frames, nails, the furniture or the floor."""
    y, xs, top = res
    pad = SIDE if v["base"] else 0
    wide = v["span"] + 2 * pad
    out = [f'<rect class="tl-wall" x="0" y="0" width="{wide:g}" height="{ROOM}"/>']
    if v["base"]:
        out.append(f'<rect class="tl-base" x="{pad:g}" y="{ROOM - v["base"]:g}" width="{v["span"]:g}" height="{v["base"]:g}" rx="2"/>')
    for i, x in enumerate(xs):
        out.append(f'<rect class="tl-frame" x="{pad + x - v["width"] / 2:g}" y="{ROOM - top:g}" width="{v["width"]:g}" height="{v["height"]:g}"/>')
        out.append(f'<circle class="tl-nail" cx="{pad + x:g}" cy="{ROOM - y:g}" r="1.3"/>')
    return f'<svg class="tl-draw" viewBox="0 0 {wide:g} {ROOM}" role="img" aria-label="{{label}}" preserveAspectRatio="xMidYMax meet">{"".join(out)}<line class="tl-floor" x1="0" y1="{ROOM}" x2="{wide:g}" y2="{ROOM}"/></svg>'


def say(lang, x):
    """Inches first; centimetres in brackets where people think in them."""
    return f'{eighths(x)}"' + (f" ({round(x * 2.54)} см)" if lang in ("ru", "uk") else "")


def calculator(b, lang, tool, c):
    f, w = tool["fields"], c["fields"]
    first = {k: f[k][0] for k in f}
    res = hang(first)
    num = lambda k: (f'<label>{escape(w[k])}<input name="{k}" type="number" inputmode="decimal" value="{f[k][0]:g}" min="{f[k][1]:g}" max="{f[k][2]:g}" step="any"></label>')
    over = "".join(f'<label class="tl-pick"><input type="radio" name="over" value="{k}"{" checked" if k == "wall" else ""}><span>{escape(c["over"][k])}</span></label>' for k in ("wall", "base"))
    fields = (f'<fieldset class="tl-over"><legend>{escape(c["over_h"])}</legend>{over}</fieldset>'
              + "".join(num(k) for k in ("count", "width", "height", "gap", "drop", "span"))
              + f'<label data-base hidden>{escape(w["base"])}<input name="base" type="number" inputmode="decimal" value="30" min="{f["base"][1]:g}" max="{f["base"][2]:g}" step="any"></label>')
    nails = "".join(f"<li>{escape(say(lang, x))}</li>" for x in res[1])
    data = " ".join(f'data-{k}="{escape(c["out"][k])}"' for k in c["out"]) + f' data-cm="{int(lang in ("ru", "uk"))}" data-span-wall="{escape(w["span"])}" data-span-base="{escape(w["span_base"])}"'
    return (f'<section class="sec tl-sec" id="tool"><div class="wrap"><div class="tl" data-hang {data}>'
            f'<form class="tl-form">{fields}</form>'
            f'<div class="tl-res" role="status"><p class="tl-big"><b data-y>{escape(say(lang, res[0]))}</b><span>{escape(c["out"]["y"])}</span></p>'
            f'<p class="tl-sub" data-x-h>{escape(c["out"]["x_wall"])}</p><ol class="tl-nails" data-x>{nails}</ol>'
            f'<p class="tl-note" data-note>{escape(c["out"]["rule_wall"])}</p></div>'
            f'<figure class="tl-fig" data-fig>{drawing(first, res).replace("{label}", escape(c["out"]["draw"]))}<figcaption>{escape(c["out"]["scale"])}</figcaption></figure>'
            f'</div></div></section>\n<script>{HANG_JS}</script>')


def page(b, lang, tool):
    t, c = b.T[lang], tool[lang]
    path, paths, dom = url(b, lang, tool), {l: url(b, l, tool) for l in b.LANGS}, b.SITE["domain"]
    who = {"@id": dom + "/#business"}
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": c["h1"], "description": c["desc"], "url": dom + path, "inLanguage": lang,
           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "datePublished": tool["published"], "dateModified": tool["updated"], "publisher": who},
          {"@context": "https://schema.org", "@type": "HowTo", "name": c["how_h"], "inLanguage": lang,
           "step": [{"@type": "HowToStep", "position": i, "name": h, "text": p} for i, (h, p) in enumerate(c["how"], 1)]},
          {**b.faq_ld(c["faq"]), "inLanguage": lang}]
    steps = lambda items: '<ol class="steps">' + "".join(f"<li><b>{escape(h)}</b> {escape(p)}</li>" for h, p in items) + "</ol>"
    ticks = '<ul class="ticks">' + "".join(f"<li>{escape(x)}</li>" for x in c["drill"]) + "</ul>"
    faq = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in c["faq"])
    svc = b.SVC_BY_SLUG[tool["service"]][lang]["name"]
    html = b.head(t, f'{c["title"]} | {b.SITE["name"]}', c["desc"], path, paths, ld).replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
    html += f"""<main id="main">
<section class="hero hero-text"><div class="wrap">
  <p class="tl-eye">{escape(c['eyebrow'])}</p>
  <h1>{escape(c['h1'])}</h1>
  <p class="lead">{escape(c['lead'])}</p>
</div></section>
{calculator(b, lang, tool, c)}
{b.sec(escape(c['how_h']), steps(c["how"]) + f'<p class="from">{escape(c["how_note"])}</p>', sid="how")}
{b.sec(escape(c['drill_h']), ticks + LK.anchors(b, lang, tool["links"]), escape(c['drill_p']), sid="drill")}
{b.sec(t["faq_h"], f'<div class="faq">{faq}</div>')}
{b.form({**t, "form_h": escape(c["form_h"])}, None, svc, escape(c["form_p"]))}
</main>
"""
    return html + b.footer(t, bar=False)  # the bar of the phone would lie over the fields
