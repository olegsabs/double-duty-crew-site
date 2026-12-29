"""Links that answer the reader's next question, in the place where the question comes up.

links.json holds them: page -> [{at, kind, to, en, ru, uk, es}]. The furniture reviews keep their own in furniture_reviews.json.
  at    place on the page: "a" under the first answer, "s3" step 3, "h1" section 1 of a TV guide (from 0), "note", "end" before the form;
        on a service page "steps", "do" (what is included), "more" (right under it), "faq"
  kind  proof: how it really went; price: what about my case; same: I have that too; also: what else in the same visit; down: one step closer to the request
  only  the languages of a link that makes sense only there
The words are a question or a fact, never "read more". check() stops the build when a link breaks a rule.
"""
import json
import os
import re
from html import escape

KINDS = ("proof", "price", "same", "also", "down")
LANGS = ("en", "ru", "uk", "es")
MAX = 3
LINKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "links.json"), encoding="utf-8"))
_placed = set()


def on(b, lang, page, at, tag="p"):
    """The link of this page at this place, or nothing. Two links in one place are a mistake: check() finds it."""
    out = ""
    for x in LINKS.get(page, ()):
        if x["at"] == at and lang in x.get("only", LANGS):
            _placed.add((page, at, lang))
            out += f'<a class="hop{" hop-down" if x["kind"] == "down" else ""}" href="{b.PREFIX[lang]}{x["to"]}" data-ev="link_{x["kind"]}">{escape(b.fill(x[lang]))}</a>'
    return f'<{tag} class="hop-p">{out}</{tag}>' if out and tag else out


def check(b, urls, reviews, review_path):
    """urls: every address the build wrote. Raises with the full list of broken rules."""
    bad, into = [], {l: set() for l in LANGS}
    pages = {p: (x, False) for p, x in LINKS.items()}
    pages.update({review_path(r): (r.get("links", []), True) for r in reviews})
    for page, (links, review) in pages.items():
        places = [x["at"] for x in links]
        if len(links) > MAX + review:  # the price button of a review is its way down
            bad.append(f"{page}: more than {MAX} links")
        if not review and len(set(places)) != len(places):
            bad.append(f"{page}: two links in one place")
        if not review and not page.startswith("/services/") and [x["kind"] for x in links].count("down") != 1:
            bad.append(f"{page}: needs exactly one link down")
        for x in links:
            only = x.get("only", LANGS)
            if x["kind"] not in KINDS:
                bad.append(f"{page}: unknown kind {x['kind']}")
            if not re.match(r"/[a-z0-9/-]+/(#[a-z]+)?$", x["to"]):
                bad.append(f"{page}: not a page of this site: {x['to']}")
            if x["to"].split("#")[0] == page:
                bad.append(f"{page}: links to itself")
            for l in only:
                if b.PREFIX[l] + x["to"].split("#")[0] not in urls:
                    bad.append(f"{page}: no such page in {l}: {x['to']}")
                if not x.get(l, "").strip():
                    bad.append(f"{page}: no words in {l} at {x['at']}")
                if not review and (page, x["at"], l) not in _placed:
                    bad.append(f"{page}: nothing on the page stands at \"{x['at']}\" ({l})")
                into[l].add(x["to"].split("#")[0])
        for l in LANGS:
            words = [x[l] for x in links if l in x.get("only", LANGS)]
            if len(set(words)) != len(words):
                bad.append(f"{page}: the same words twice in {l}")
    # Every answer and guide has its links, and something leads to it.
    for u in urls:
        if re.match(r"/(answers|tv)/[^/]+/$", u):
            if u not in LINKS:
                bad.append(f"{u}: has no links in links.json")
            for l in LANGS:
                if u not in into[l] and not any(u == x["to"] and l not in x.get("only", LANGS) for xs in LINKS.values() for x in xs):
                    bad.append(f"{u}: nothing links to it in {l}")
    for r in reviews:
        for page in r.get("linked_from", ()):
            if page in LINKS and page != "/services/furniture-assembly/" and review_path(r) not in [x["to"] for x in LINKS[page]]:
                bad.append(f"{page}: does not link back to {review_path(r)}")
    if bad:
        raise SystemExit("links.json:\n  " + "\n  ".join(bad))
