#!/usr/bin/env python3
"""Take a hand-over of the film team's player into the site.

    python3 film/take_player.py <folder with player.js, player.css, index.html (ru), en.html, uk.html, es.html> [home|furniture] [--cards-only]

Writes src/static/film.js (their player.js as it is), src/static/film.css (their player.css without the film's own page,
then the site's additions, kept from the film.css that is there) and src/film_<name>.json (that film's cards in four
languages with the track's marks, read from their sample pages; "home" unless named). The site's link and tracking hook
replace the sample's on the last card: the home film's button goes to #plan, a service page's to #calc.
--cards-only leaves the player and its styles as they are. Nothing here switches a version: that is done in src/build.py by hand.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
OWN = "/* ---------------------------------------------------------------- the site's own additions"
PAGE = "/* ================================================================ the film's own page"
PAGES = {"en": "en.html", "ru": "index.html", "uk": "uk.html", "es": "es.html"}


def one(pattern, text, what):
    m = re.findall(pattern, text, re.S)
    assert len(m) == 1, f"{what}: found {len(m)}, want 1"
    return m[0]


def main(d, name="home", cards_only=False):
    goes, film = {"home": "#plan", "furniture": "#calc"}[name], name
    read = lambda n: open(os.path.join(d, n), encoding="utf-8").read()
    js, css = read("player.js"), read("player.css")
    if not cards_only:
        assert "ddcFilm" in js and PAGE in css and OWN not in css
        old = open(os.path.join(SRC, "static", "film.css"), encoding="utf-8").read()
        assert OWN in old, "film.css has lost the site's additions"
        high = os.path.join(d, "player-high.css")      # a block the film team appended after their sample page's part, handed over alone too
        more = open(high, encoding="utf-8").read().strip() if os.path.exists(high) else ""
        assert more in css and ".film-page" not in more
        css = css[:css.index(PAGE)].rstrip() + "\n\n" + (more.rstrip() + "\n\n" if more else "")
        css = css.replace("[data-room].film-page, ", "").replace('[data-room="studio"].film-page, ', "")
        assert ".film-page" not in css.split("*/", 1)[1], "a rule of the film's own page is left in the film part"
        open(os.path.join(SRC, "static", "film.js"), "w", encoding="utf-8").write(js)
        open(os.path.join(SRC, "static", "film.css"), "w", encoding="utf-8").write(css + old[old.index(OWN):])

    out, shared = {}, None
    for lang, name in PAGES.items():
        h = read(name)
        sec = one(r'<section class="v2-film-track".*?</section>', h, name + " film section")
        head = sec[:sec.index(">")]
        cards = one(r'<ol class="v2-film-beats">(.*?)</ol>', sec, name + " cards")
        cards = "".join(line.strip() for line in cards.splitlines())
        assert cards.count("<li ") == cards.count("</li>") and "<script" not in cards.lower() and not re.search(r"<[^>]*\son\w+\s*=|javascript:", cards, re.I)
        link = one(r'<a class="cta" href="[^"]*">', cards, name + " button on the last card")
        cards = cards.replace(link, f'<a class="v2-film-cta" href="{goes}" data-ev="film_cta">')
        told = one(r'data-told="([^"]*)"', head, "data-told")
        screens = int(one(r'--screens:\s*(\d+)', head, "--screens"))
        marks = json.loads(one(r"data-marks='([^']*)'", head, "data-marks"))
        ids = re.findall(r'<li data-card="([a-z0-9]+)"', cards)
        now = {"told": told, "screens": screens, "marks": marks, "ids": ids}
        assert shared in (None, now), f"{name}: the track differs from the other languages"
        shared = now
        out[lang] = {
            "label": one(r'aria-label="([^"]*)"', head, "aria-label"),
            "skip": one(r'<a class="v2-film-skip"[^>]*>([^<]*)</a>', sec, "skip link"),
            "done_alt": one(r'<img src="[^"]*done-w\.webp" alt="([^"]*)"', sec, "done picture"),
            "ask": one(r'<button class="v2-film-ask"[^>]*>([^<]*)</button>', sec, "ask button"),
            "cards": cards,
        }
    out.update(shared)
    json.dump(out, open(os.path.join(SRC, f"film_{film}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(film, "player kept" if cards_only else "player taken", "cards", shared["ids"], "screens", shared["screens"], "told", shared["told"])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], args[1] if len(args) > 1 else "home", "--cards-only" in sys.argv)
