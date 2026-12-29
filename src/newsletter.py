"""The newsletter: the page /newsletter/, the block at the end of guides and furniture reviews, and /newsletter/letter/,
where the buttons of our letters lead. Words in newsletter.json, the list itself in worker/src/news.js.

The rules:
- one field, the email; the ZIP is asked after it and may be skipped;
- the block comes after the reader got something (a guide, a review), never as a window over the page, and its button is dark:
  the coral one belongs to the request;
- the words next to the button are the consent. A new wording needs a new TERMS name in worker/src/news.js;
- /newsletter/letter/ loads no analytics: its address carries the reader's own key.
SITE["newsletter"] = False takes everything away: the page, the blocks, the footer link and the words in /privacy/ and /terms/."""
import hashlib
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "newsletter.json"), encoding="utf-8") as _f:
    W = json.load(_f)
FILES = ("news.css", "news.js")
V = hashlib.sha1(b"".join(open(os.path.join(HERE, "static", f), "rb").read() for f in FILES)).hexdigest()[:8]
# What a reader can try at once: page, picture, its size.
TRY = (("/guides/wallpaper-small-hallway-pattern/#leaf-wall", "/leaf-wall/poster-wide.webp"),
       ("/furniture-reviews/meble-aria-117-wardrobe/", "/furniture-reviews/meble-aria-117-wardrobe-model-wide-1300.webp"),
       ("/furniture-reviews/hauoms-thacuok-lighted-vanity/", "/furniture-reviews/hauoms-thacuok-lighted-vanity-model-wide-1300.webp"))
SAY = ("busy", "bad", "err", "limit", "wait_h", "wait_p", "mail_h", "mail_p", "zip", "zip_p", "zip_go", "zip_ok", "zip_bad", "pals", "share", "copied")


def url(b, lang):
    return b.PREFIX[lang] + "/newsletter/"


def assets():
    return f'<link rel="stylesheet" href="/news.css?v={V}"><script src="/news.js?v={V}" defer></script>'


def form(b, lang, src, btn):
    c = W[lang]
    say = escape(json.dumps({k: c[k] for k in SAY}, ensure_ascii=False))
    return (f'<form class="nl" data-nl data-src="{src}" data-sitekey="{b.SITE["turnstile_sitekey"]}" data-mail="{b.SITE["email"]}" data-link="{b.SITE["domain"]}{url(b, lang)}" data-say="{say}" data-clarity-mask="True" novalidate>'
            f'<label class="nl-l" for="nl-email">{escape(c["email"])}</label>'
            f'<div class="nl-row"><input id="nl-email" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" maxlength="254" required aria-describedby="nl-note nl-fine">'
            f'<button class="btn {btn}" type="submit">{escape(c["go"])}</button></div>'
            f'<input class="nl-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<p class="nl-note" id="nl-note" role="alert"></p><div class="ts" data-nl-ts></div>'
            f'<p class="nl-fine" id="nl-fine">{escape(c["fine"])} <a href="/privacy/#newsletter">{escape(b.T[lang]["pp"])}</a></p></form>')


def block(b, lang, src):
    """After the share block of a guide or a review."""
    if not b.SITE["newsletter"]:
        return ""
    c = W[lang]
    return (f'<section class="sec nl-sec" id="newsletter">{assets()}<div class="wrap split"><header><h2>{escape(c["h"])}</h2><p class="sub">{escape(c["p"])}</p></header>'
            f'<div>{form(b, lang, src, "btn-dark")}</div></div></section>')


def foot_link(b, lang):
    return f'<a href="{url(b, lang)}">{escape(W[lang]["foot"])}</a>' if b.SITE["newsletter"] else ""


def shell(b, lang, title, desc, path, paths, ld=()):
    """The common head; the page has no request form, so the button in the header leads to the home page's one."""
    html = b.head(b.T[lang], f'{title} | {b.SITE["name"]}', desc, path, paths, ld)
    old = 'top-cta" href="#quote"'
    assert html.count(old) == 1, "the head has changed: the header's button must lead to a form"
    return html.replace(old, f'top-cta" href="{b.T[lang]["home"]}#quote"')


def page(b, lang):
    c, path, paths = W[lang], url(b, lang), {l: url(b, l) for l in b.LANGS}
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": c["title"], "description": c["desc"], "inLanguage": lang, "url": b.SITE["domain"] + path, "publisher": {"@id": b.SITE["domain"] + "/#business"}}
    cards = "".join(f'<li><a href="{b.PREFIX[lang]}{to}" data-ev="news_try"><img src="{pic}" width="1300" height="650" loading="lazy" decoding="async" alt=""><h3>{escape(h)}</h3></a><p>{escape(p)}</p></li>'
                    for (to, pic), (h, p) in zip(TRY, c["try"], strict=True))
    ask = "".join(f"<li>{escape(x)}</li>" for x in c["ask"])
    html = shell(b, lang, c["title"], c["desc"], path, paths, [ld])
    return html + f"""<main id="main">{assets()}
<section class="hero hero-text"><div class="wrap nl-top">
  <div><h1>{escape(c["h1"])}</h1>
  <p class="lead">{escape(c["lead"])}</p>
  {form(b, lang, "page", "btn-accent")}</div>
  <img class="nl-pic" src="/leaf-wall/poster-wide.webp" width="1300" height="1560" alt="" loading="lazy" decoding="async">
</div></section>
<section class="sec"><div class="wrap"><h2>{escape(c["try_h"])}</h2><p class="nl-sub">{escape(c["try_p"])}</p><ul class="nl-try">{cards}</ul></div></section>
{b.sec(escape(c["ask_h"]), f'<ul class="ticks">{ask}</ul>')}
</main>
""" + b.footer(b.T[lang], bar=False)


def letter(b, lang):
    """The landing of our letters: #yes=<key> confirms, #stop=<key> leaves. A button, because mail scanners open links by themselves."""
    c, path, paths = W[lang], url(b, lang) + "letter/", {l: url(b, l) + "letter/" for l in b.LANGS}
    html = shell(b, lang, c["l_title"], c["l_title"], path, paths)
    tags = b.tracking()
    assert html.count(tags) == 1, "the head has changed: this page must not load analytics"
    html = html.replace(tags, "").replace("</head>", '<meta name="robots" content="noindex">\n<meta name="referrer" content="no-referrer">\n</head>', 1)
    say = escape(json.dumps({k[2:]: v for k, v in c.items() if k.startswith("l_")} | {"busy": c["busy"], "err": c["err"]}, ensure_ascii=False))
    return html + f"""<main id="main">{assets()}
<section class="hero"><div class="wrap prose nl-letter" data-nl-letter data-mail="{b.SITE["email"]}" data-say="{say}">
  <h1 tabindex="-1">{escape(c["l_none_h"])}</h1><p class="lead">{escape(c["l_none_p"])}</p>
  <div class="cta"><button class="btn btn-dark" type="button" hidden></button><a class="btn btn-light" href="{url(b, lang)}">{escape(c["l_back"])}</a></div>
  <p class="nl-note" role="alert"></p>
</div></section></main>
""" + b.footer(b.T[lang], bar=False)


PRIVACY = """<h2 id="newsletter">Email newsletter</h2>
<p>If you ask for our letters, we keep your email address, the language and the page you signed up on, how you came to it (the tags in the link, and the friend whose link you used), the time and the wording you agreed to, and your ZIP code if you add it. We use them to send the letters and to choose what to write about, and nothing else. The list lives on our own server at Cloudflare; the company that delivers our emails receives your address to deliver them. We write only after you confirm the address. If you do not confirm it within 30 days of our confirmation email, we delete it.</p>
<p>Every letter has an unsubscribe link. One tap erases your address from the list; what stays is a scrambled mark that someone left. You can also ask by email or phone. A friend who signs up through your link is only counted: we never show you who it was. We do not sell your address or give it to anyone for their own marketing.</p>
"""
TERMS = """<h2>Email newsletter</h2>
<p>Our email newsletter is separate from the texts above. You get it only if you type your email into the newsletter form and confirm it. We send stories, 3D puzzles, news and now and then an offer, one letter a week at most. It is free, it is not a condition of any purchase, and signing up for it is not consent to texts or calls. Unsubscribe at any time with the link in every letter.</p>
"""
