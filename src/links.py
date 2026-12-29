"""Links that answer the reader's next question, in the place where the question comes up. How to write them: principles/LINKS.md.

links.json holds them: page -> [{at, kind, to, en, ru, uk, es}]. Furniture reviews and guides keep their own in the "links" of their JSON.
  at    place on the page: "a" under the first answer, "s3" step 3, "h1" section 1 of a TV guide (from 0), "note", "end" before the form;
        on a service page "do" (what is included) and "faq", then "steps" on furniture-assembly, tv-mounting and setup-day, "more" (right under "do") on the others; in a guide "s1" is a step of "wall", "end" is after them
  kind  proof: how it really went; price: what about my case; same: I have that too; also: what else in the same visit; down: one step closer to the request
  only  the languages of a link that makes sense only there

How new links appear. check() stops the build when a link breaks a rule and when a page has too few links leading to it: a new page cannot go out alone.
For such a page the build prints where on the site a link to it fits best.
    python3 src/links.py          the pages with the fewest ways in and the places for their next links
    python3 src/links.py /tv/x/   the same for one page
    python3 src/links.py words    every link alone, to read without the page around it
"""
import collections
import json
import math
import os
import re
import sys
from html import escape

KINDS = ("proof", "price", "same", "also", "down")
LANGS = ("en", "ru", "uk", "es")
MAX = 4
ENOUGH = 2  # pages that lead to every answer, guide and review, in each language
LONGEST, SHORTEST = 90, 12  # characters
# Words that say nothing about the page behind the link, and marks we do not shout with.
EMPTY = re.compile(r"\b(read more|learn more|click here|see also|more info|find out more|подробнее|читайте также|узнать больше|узнайте больше|жмите|нажмите здесь|смотрите также"
                   r"|детальніше|докладніше|читайте також|дізнатися більше|дізнайтеся більше|дивіться також|натисніть тут|leer más|lea más|ver más|más información|haga clic|vea también)\b|[!—]", re.I)
LINKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "links.json"), encoding="utf-8"))
_placed = set()


def anchors(b, lang, links, tag="p"):
    out = "".join(f'<a class="hop{" hop-down" if x["kind"] == "down" else ""}" href="{b.PREFIX[lang]}{x["to"]}" data-ev="link_{x["kind"]}">{escape(b.fill(x[lang]))}</a>'
                  for x in links if lang in x.get("only", LANGS))
    return f'<{tag} class="hop-p">{out}</{tag}>' if out and tag else out


def on(b, lang, page, at, tag="p"):
    """The link of this page at this place, or nothing. Two links in one place are a mistake: check() finds it."""
    here = [x for x in LINKS.get(page, ()) if x["at"] == at]
    if any(lang in x.get("only", LANGS) for x in here):
        _placed.add((page, at, lang))
    return anchors(b, lang, here, tag)


def sources(b):
    """page -> (its links, "answer", "service", "review" or "guide")"""
    out = {p: (x, "service" if p.startswith("/services/") else "answer") for p, x in LINKS.items()}
    for kind, items in (("review", b.FR.REVIEWS), ("guide", b.GD.GUIDES)):
        out.update({b.FR.url(b, "en", r): (r.get("links", []), kind) for r in items})
    return out


def incoming(b):
    """page -> language -> the pages that lead to it"""
    into = collections.defaultdict(lambda: {l: set() for l in LANGS})
    for page, (links, _) in sources(b).items():
        for x in links:
            for l in x.get("only", LANGS):
                into[x["to"].split("#")[0]][l].add(page)
    return into


def places(b):
    """page -> {place: the English words a link would stand under}, and the whole text of the page"""
    out = {}
    for a in b.G.ANSWERS:
        c = a["en"]
        out[f"/answers/{a['slug']}/"] = {"a": c["q"] + " " + c["a"], **{f"s{i}": x for i, x in enumerate(c["steps"], 1)}, "note": c["note"] or ""}
    for a in b.G.TV_ARTICLES:
        c = a["en"]
        out[f"/tv/{a['slug']}/"] = {"": c["q"] + " " + c["a"], **{f"h{i}": h + " " + p for i, (h, p) in enumerate(c["sections"])}, **{f"s{i}": x for i, x in enumerate(c["steps"], 1)}}
    for s in b.SERVICES:
        c = s["en"]
        out[f"/services/{s['slug']}/"] = {"": c["name"] + " " + c["answer"], "do": " ".join(c["do"]), "faq": " ".join(" ".join(x) for x in c["faq"])}
    for g in b.GD.GUIDES:
        c = g["en"]
        out[b.FR.url(b, "en", g)] = {"": " ".join([c["h1"], c["lead"], *c["why"]]), **{f"s{i}": h + " " + p for i, (h, p) in enumerate(c["wall"], 1)}}
    for r in b.FR.REVIEWS:
        c = r["en"]
        out[b.FR.url(b, "en", r)] = {"": " ".join([c["h1"], c["lead"], c["cost"], *c["yes"], *(" ".join(x) for x in c["diy"])])}
    return out


STOP = set("a an and are as at be but by can do does for from has have how if in is it its no not of on one or our so than that the their them then there they this to two up us we what when "
           "which who will with you your price priced cost costs photo visit double duty crew usd".split())


def words(text):
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP]


def suggest(b, target, n=5):
    """The pages that do not lead to the target yet, each with the place whose words are closest to it. Closest is not best: a person or a model chooses and writes the words."""
    book, linked = places(b), sources(b)
    if target not in book:
        return []
    bags = {p: collections.Counter(words(" ".join(x.values()))) for p, x in book.items()}
    df = collections.Counter(w for x in bags.values() for w in x)
    weigh = lambda bag: {w: (1 + math.log(k)) * math.log((1 + len(bags)) / df[w]) for w, k in bag.items()}
    def near(x, y):
        size = math.sqrt(sum(v * v for v in x.values()) * sum(v * v for v in y.values()))
        return sum(v * y.get(w, 0) for w, v in x.items()) / size if size else 0
    want, found = weigh(bags[target]), []
    for page, parts in book.items():
        links, kind = linked.get(page, ((), ""))
        if page == target or target in [x["to"].split("#")[0] for x in links]:
            continue
        taken = {x["at"] for x in links}
        free = [(near(weigh(collections.Counter(words(text))), want), at) for at, text in parts.items() if at and at not in taken] or [(0, "choose a place")]
        best, at = max(free)
        found.append((near(weigh(bags[page]), want) + best, page, at, len(links) >= MAX + (kind in ("review", "guide"))))
    return sorted(found, reverse=True)[:n]


def advice(b, target):
    out = [f"    a link to {target} fits here (kind and words are yours to choose, principles/LINKS.md):"]
    for _, page, at, full in suggest(b, target):
        out.append(f"      {page} at \"{at}\"" + ("  (full: it would replace a weaker link)" if full else ""))
    return "\n".join(out)


def lint(b, where, x, lang):
    raw, text = x[lang], b.fill(x[lang])
    out = []
    if not SHORTEST <= len(text) <= LONGEST or len(text.split()) < 3:
        out.append(f"{where}: {len(text)} characters in {lang}, a link has {SHORTEST} to {LONGEST} and at least 3 words: {text}")
    if EMPTY.search(text):
        out.append(f"{where}: empty words or a loud mark in {lang}: {text}")
    if re.search(r"\$\d", raw):
        out.append(f"{where}: a typed price in {lang}, write the menu code: {raw}")
    return out


def check(b, urls):
    """urls: every address the build wrote. Raises with the full list of broken rules."""
    bad, said = [], {}
    for page, (links, kind) in sources(b).items():
        own = kind in ("answer", "service")  # kept in links.json
        spots = [x["at"] for x in links]
        if len(links) > MAX + (not own):  # the price button of a review or a guide is its way down
            bad.append(f"{page}: more than {MAX + (not own)} links")
        if not links:
            bad.append(f"{page}: leads nowhere, it has no links")
        if kind != "review" and len(set(spots)) != len(spots):
            bad.append(f"{page}: two links in one place")
        if kind == "answer" and [x["kind"] for x in links].count("down") != 1:
            bad.append(f"{page}: needs exactly one link down")
        for x in links:
            only, to = x.get("only", LANGS), x["to"].split("#")[0]
            if x["kind"] not in KINDS:
                bad.append(f"{page}: unknown kind {x['kind']}")
            if not re.match(r"/[a-z0-9/-]+/(#[a-z]+)?$", x["to"]):
                bad.append(f"{page}: not a page of this site: {x['to']}")
            if to == page:
                bad.append(f"{page}: links to itself")
            if kind == "guide" and x["at"] != "end" and x["at"] not in places(b)[page]:
                bad.append(f"{page}: nothing on the page stands at \"{x['at']}\"")
            for l in only:
                if b.PREFIX[l] + to not in urls:
                    bad.append(f"{page}: no such page in {l}: {x['to']}")
                if not x.get(l, "").strip():
                    bad.append(f"{page}: no words in {l} at {x['at']}")
                    continue
                if own and (page, x["at"], l) not in _placed:
                    bad.append(f"{page}: nothing on the page stands at \"{x['at']}\" ({l})")
                bad += lint(b, page, x, l)
                was = said.setdefault((l, x[l].strip().lower()), (to, page))
                if was[0] != to:
                    bad.append(f"{page}: \"{x[l]}\" leads to {to}, the same words on {was[1]} lead to {was[0]}")
        for l in LANGS:
            line = [x[l] for x in links if l in x.get("only", LANGS)]
            if len(set(line)) != len(line):
                bad.append(f"{page}: the same words twice in {l}")
    # Every answer, guide and review has its links, and enough pages lead to it.
    into = incoming(b)
    for u in sorted(urls):
        if not re.match(r"/(answers|tv|guides|furniture-reviews)/[^/]+/$", u):
            continue
        if u not in sources(b):
            bad.append(f"{u}: has no links in links.json")
        # A page that only some languages lead to on purpose ("only") is counted in those languages.
        langs = [l for l in LANGS if into[u][l]] if any(into[u].values()) else LANGS
        few = min(len(into[u][l]) for l in langs)
        if few < ENOUGH:
            bad.append(f"{u}: {few} pages lead to it, {ENOUGH} are needed\n{advice(b, u)}")
    for r in b.FR.REVIEWS:
        for page in r.get("linked_from", ()):
            if page in LINKS and page != "/services/furniture-assembly/" and b.FR.url(b, "en", r) not in [x["to"] for x in LINKS[page]]:
                bad.append(f"{page}: does not link back to {b.FR.url(b, 'en', r)}")
    if bad:
        raise SystemExit("Links (principles/LINKS.md):\n  " + "\n  ".join(bad))


def report(b, args):
    if args == ["words"]:
        for l in LANGS:
            print(f"\n{l}")
            for page, (links, _) in sources(b).items():
                for x in links:
                    if l in x.get("only", LANGS):
                        print(f"  {b.fill(x[l])}  ->  {x['to']}")
        return
    into = incoming(b)
    ways = {p: min((len(v) for v in into[p].values() if v), default=0) for p in places(b) if not p.startswith("/services/")}
    if not args:
        print("pages by the number of pages that lead to them:", ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(ways.values()).items())))
        print("pages with a free place for a link:", ", ".join(p for p, (x, kind) in sources(b).items() if len(x) < MAX + (kind in ("review", "guide"))))
    for p in args or sorted(ways, key=lambda p: (ways[p], p))[:5]:
        print(f"\n{p}  now from: {', '.join(sorted(set().union(*into[p].values()))) or 'nowhere'}\n{advice(b, p)}")


if __name__ == "__main__":
    import build
    report(build, sys.argv[1:])
