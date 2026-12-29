"""Guides from our own jobs: /guides/<slug>/, in four languages. Words in guides.json, photos in static/guides/.

The rules:
- the story, the trick and the opinion come from the job itself; rules of a maker or an agency are named as theirs, in words, without a link;
- our own photos, cropped to the work: no faces, no name, no address, nothing that tells the home apart;
- a guide gives the reader a result, not only a text (principles/PRODUCT.md, 8): here it counts the rolls;
- what we do not know yet is said plainly.
The look, the share block and its picture are those of the furniture reviews."""
import json
import os
from html import escape

import furniture_reviews as FR
import leaf_wall as LW
import links as LK

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "guides.json"), encoding="utf-8") as _f:
    GUIDES = json.load(_f)
with open(os.path.join(HERE, "static", "guides.css"), encoding="utf-8") as _f:
    CSS = _f.read()
with open(os.path.join(HERE, "static", "guides-rolls.js"), encoding="utf-8") as _f:
    ROLLS_JS = _f.read()

# slug -> function (b, lang, guide) that returns a finished <section>: an interactive scene right after the trick.
SCENES = {"wallpaper-small-hallway-pattern": LW.section}


def url(b, lang, g):
    return FR.url(b, lang, g)


def rolls(width, height, roll_w, roll_l, repeat):
    """Rolls when every strip meets the pattern: feet for the wall and the length of a roll, inches for the rest.
    None when one strip is longer than a roll. guides-rolls.js counts the same way."""
    cut = height * 12 + 4
    if repeat:
        cut = -(-cut // repeat) * repeat
    per = int(roll_l * 12 // cut)
    strips = int(-(-width * 12 // roll_w))
    return None if per < 1 else (strips, per, -(-strips // per), int(-(-width * height // (roll_w / 12 * roll_l))))


def counter(b, g, c):
    r, w = g["rolls"], c["rolls"]
    first = rolls(*(r[k][0] for k in ("width", "height", "roll_w", "roll_l", "repeat")))
    fields = "".join(f'<label>{escape(w[k])}<input name="{k}" type="number" inputmode="decimal" value="{v}" min="{lo}" max="{hi}" step="any"></label>' for k, (v, lo, hi) in r.items())
    say = w["out"]
    for k, v in zip(("{strips}", "{per}", "{rolls}", "{area}"), first):
        say = say.replace(k, str(v))
    return b.sec(escape(w["h"]), f'<form class="gd-rolls" data-rolls data-out="{escape(w["out"])}" data-long="{escape(w["long"])}" data-bad="{escape(w["bad"])}">{fields}'
                 f'<p class="gd-out" role="status"><b>{first[2]}</b><span>{escape(say)}</span></p></form><p class="from">{escape(w["note"])}</p>', escape(w["p"]), sid="rolls") + f"\n<script>{ROLLS_JS}</script>"


def order(b, t, g, c):
    """The site's own form that already knows what the request is about."""
    own = {**t, "form_h": escape(c["form_h"]), "f_photo": c["form_photo"]}
    html, box = b.form(own, None, b.SVC_BY_SLUG[g["service"]][t["lang"]]["name"], escape(c["form_p"])), 'name="details" rows="3" maxlength="600">'
    assert html.count(box) == 1, "the form has changed: the guide's request must still say what it is about"
    # The photo here is of the job, not of a box with a model on it.
    hints = b.ASK[t["lang"]]["photo"]
    assert html.count(escape(hints[2])) == 1, "the form's photo hint has changed"
    html = html.replace(escape(hints[2]), escape(hints[0]))
    return html.replace(box, box + escape(g["subject"]))


def brands(b, g, c):
    """What each maker asks for, from its own instructions, with no links to shops. On a phone every row becomes a card."""
    cols = c["brands_cols"]
    rows = "".join(f'<tr><th scope="row">{escape(n)}</th>' + "".join(f'<td data-l="{escape(h)}">{escape(x)}</td>' for h, x in zip(cols[1:], r)) + "</tr>"
                   for n, r in zip(g["brands"], c["brands"], strict=True))
    return (f'<section class="sec" id="brands"><div class="wrap"><h2>{escape(c["brands_h"])}</h2><p class="gd-sub">{escape(c["brands_p"])}</p>'
            f'<table class="gd-brands"><thead><tr>' + "".join(f'<th scope="col">{escape(h)}</th>' for h in cols) + f"</tr></thead><tbody>{rows}</tbody></table>"
            f'<div class="gd-text gd-after">' + "".join(f"<p>{escape(p)}</p>" for p in c["brands_note"]) + "</div></div></section>")


def trouble(b, c):
    items = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in c["trouble"])
    return b.sec(escape(c["trouble_h"]), f'<div class="faq">{items}</div>', escape(c["trouble_p"]), sid="trouble")


def page(b, lang, g):
    t, c = b.T[lang], g[lang]
    path, paths, dom = url(b, lang, g), {l: url(b, l, g) for l in b.LANGS}, b.SITE["domain"]
    svc = b.SVC_BY_SLUG[g["service"]][lang]["name"]
    pic = f'{dom}/guides/{g["slug"]}-{g["cover"]}-{g["photos"][g["cover"]][0]}.webp'
    who = {"@id": dom + "/#business"}
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "description": c["desc"], "inLanguage": lang, "url": dom + path,
           "datePublished": g["published"], "dateModified": g["updated"], "image": [dom + FR.card(g, lang), pic], "author": who, "publisher": who},
          {"@context": "https://schema.org", "@type": "HowTo", "name": c["trick_h"], "inLanguage": lang,
           "step": [{"@type": "HowToStep", "position": i, "name": h, "text": p} for i, (h, p) in enumerate(c["trick"], 1)]},
          {**b.faq_ld(c["trouble"]), "inLanguage": lang}]
    steps = lambda items: '<ol class="steps fr-list">' + "".join(f"<li><b>{escape(h)}</b> {escape(p)}</li>" for h, p in items) + "</ol>"
    text = lambda items: "".join(f"<p>{escape(p)}</p>" for p in items)
    shots = lambda names: '<div class="fr-shots">' + "".join(FR.photo(g, c, n) for n in names) + "</div>"
    facts = "".join(f"<li><b>{escape(n)}</b><span>{escape(x)}</span></li>" for n, x in c["facts"])
    scene = SCENES[g["slug"]](b, lang, g) if g["slug"] in SCENES else ""
    cards = "".join(f"<li><h3>{escape(h)}</h3><p>{escape(p)}</p>" + (f'<a class="btn btn-accent" href="#quote">{escape(go)}</a>' if how == "form"
                    else f'<a class="btn btn-light" href="{b.sms_href()}" data-ev="sms">{escape(go)}</a>') + "</li>" for h, p, go, how in c["next"])
    # A link stands under the step of "wall" where its question comes up ("s1" is the first one), or after the list ("end").
    def on(at, tag=""):
        return LK.anchors(b, lang, [x for x in g["links"] if x["at"] == at], tag)
    wall = '<ol class="steps fr-list">' + "".join(f"<li><b>{escape(h)}</b> {escape(p)}{on(f's{i}')}</li>" for i, (h, p) in enumerate(c["wall"], 1)) + "</ol>" + on("end", "p")
    said, by = g["client_review"], c["client_by"]
    tr = f'<p class="fr-tr"><b>{escape(c["client_tr"][0])}</b> {escape(c["client_tr"][1])}</p>' if "client_tr" in c else ""
    html = b.head(t, f'{c["title"]} | {b.SITE["name"]}', c["desc"], path, paths, ld).replace("</head>", f"<style>{FR.CSS}{CSS}</style>\n</head>", 1)
    for old, new in (("website", "article"), (f"{dom}/og.png", dom + FR.card(g, lang))):
        assert f'content="{old}"' in html, "the head has changed: a shared guide must show its own card"
        html = html.replace(f'content="{old}"', f'content="{new}"')
    html += f"""<main id="main">
<article>
<section class="hero hero-text"><div class="wrap">
  <a class="back" href="{b.svc_url(lang, g['service'])}">{escape(svc)}</a>
  <div class="fr-top"><div>
  <p class="fr-eye">{escape(c['eyebrow'])}</p>
  <h1>{escape(c['h1'])}</h1>
  <p class="lead">{escape(c['lead'])}</p>
  <p class="from">{escape(c['meta'])}</p>
  <div class="cta"><a class="btn btn-accent" href="#rolls">{escape(c['ask'])}{b.icon("right")}</a>{FR.share_button(lang)}</div>
  </div>{FR.photo(g, c, g["cover"], True)}</div>
  <ul class="fr-facts">{facts}</ul>
</div></section>
{b.sec(escape(c['why_h']), f'<div class="gd-text">{text(c["why"])}</div>')}
{counter(b, g, c)}
{b.sec(escape(c['trick_h']), steps(c["trick"]) + f'<p class="from">{escape(c["trick_note"])}</p>', escape(c['trick_p']), sid="trick")}
{scene}
<section class="sec"><div class="wrap"><h2>{escape(c['shots_h'])}</h2>{shots(g["shots"])}</div></section>
{b.sec(escape(c['wall_h']), wall)}
{trouble(b, c)}
{brands(b, g, c)}
<section class="sec"><div class="wrap"><div class="fr-say"><h2>{escape(c['say_h'])}</h2><p>{escape(c['say'])}</p></div></div></section>
{b.sec(escape(c["client_h"]), f'<figure class="rv"><blockquote lang="en">{escape(said)}</blockquote>{tr}<figcaption><b>{escape(by[0])}</b> · {escape(by[1])}</figcaption></figure>')}
<section class="sec" id="next"><div class="wrap"><h2>{escape(c["next_h"])}</h2><ul class="fr-next-steps">{cards}</ul><p class="fr-cap">{escape(c["next_p"])}</p></div></section>
{b.sec(escape(c['src_h']), f'<p>{escape(c["src"])}</p>')}
{FR.share(b, lang, g, c)}
</article>
{order(b, t, g, c)}
</main>
"""
    return html + b.footer(t)
