"""One price book for the whole site.

src/prices.json is written by the HQ command `ops/prices.py publish` from the crew's price menu.
Never edit it by hand and never type a price of ours into a text: write the code of the menu line.

    $[W1]              → $199
    $[W1+W1c+A5]       → the sum; 2*A3n is two of them; a trailing @5 takes 5% off
    $[B4h/2]           → the share of one of two people, rounded down
    [[W1]]             → 199, a bare number for an attribute

The build stops on an unknown code and on a typed dollar amount that is not in NOT_OURS."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "prices.json"), encoding="utf-8"))

_SUM = r"[A-Z]\w*(?:[+-](?:\d+\*)?[A-Z]\w*)*(?:@\d+|/\d+)?"
_USD, _BARE = re.compile(rf"\$\[({_SUM})\]"), re.compile(rf"\[\[({_SUM})\]\]")
# Dollar amounts that are not prices of ours: the legal limit of a job, the furniture-buying
# budgets in the staging film, a zero.
NOT_OURS = {"2,500", "500", "1,500", "4,000", "10,000", "0"}
SOURCES = ("build.py", "geo.py", "geo_answers2.py", "geo_answers3.py", "geo_areas.py", "geo_tv.py", "answer_videos.json", "es.json", "uk.json",
           "service_films.json", "puzzles.json", "room_week.json", "film_home.json", "film_furniture.json", "ads_pages.json", "furniture_reviews.json", "home_v2/index.html", "og/og.html", "static/v2.js",
           "static/app.js", "static/coast.js", "static/film.js")


def value(expr):
    expr, _, people = expr.partition("/")
    body, _, off = expr.partition("@")
    total = 0
    for sign, n, code in re.findall(r"([+-]?)(?:(\d+)\*)?([A-Z]\w*)", body):
        if code not in P:
            raise SystemExit(f"no price {code} in src/prices.json (in {expr})")
        total += (-1 if sign == "-" else 1) * int(n or 1) * P[code]
    if people:
        return total // int(people)
    return total - round(total * int(off) / 100) if off else total


def fill(text):
    text = _USD.sub(lambda m: f"${value(m[1]):,}", text)
    return _BARE.sub(lambda m: str(value(m[1])), text)


_SENTENCE_END = re.compile(r'(?:(?<=[^\W\d_]{3}[.!?])|(?<=\d[.!?]))\s+(?=[^\W\d_a-zа-яёіїєґ]|[¿¡«"$\d])')


def brief(text, size=155, least=70):
    """A search description that ends where a sentence ends.

    The text is cut after the last whole sentence that fits. A dot counts as the end of a sentence only
    after a word of three letters or more, or a number, and before a capital letter, a digit or an opening mark, so
    «$2.50», «in.» and «St. Lucie» do not end one. If no sentence of at least `least` characters fits,
    the text is cut at the last whole word and gets «…». Never cut inside a word or a price."""
    text = fill(text)
    if len(text) <= size:
        return text
    ends = [m.start() for m in _SENTENCE_END.finditer(text) if least <= m.start() <= size]
    if ends:
        return text[:ends[-1]]
    return text[:size].rsplit(" ", 1)[0].rstrip(" ,;:—–(.") + "…"


def check_sources():
    bad = []
    for name in SOURCES:
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                bad += [f"{name}:{n}: ${m[1]}" for m in re.finditer(r"\$\s?(\d[\d,]*\d|\d)(?!\w*\})", line) if m[1] not in NOT_OURS]
                bad += [f"{name}:{n}: {m[0]}" for m in re.finditer(r'data-(?:p|u|min|min-furniture|off)="[1-9]\d*"|data-count="\d\d+"', line)]
    if bad:
        raise SystemExit("typed prices; write the menu code instead, see src/prices.py:\n" + "\n".join(bad))
