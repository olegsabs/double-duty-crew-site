"""python3 src/test_prices.py: a changed price reaches every page, in all four languages.

Builds the site twice in temporary folders: once as it is, once with every price of the book moved.
A dollar amount of ours that stays on a page after the move is typed by hand somewhere."""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import condo_watch  # noqa: E402
import furniture_reviews  # noqa: E402
import memory_wall  # noqa: E402
import photo_wall  # noqa: E402
import pullout_shelves  # noqa: E402
import seasons  # noqa: E402
from prices import P  # noqa: E402

MOVE = 7000
BUILD = f"""
import sys; sys.path.insert(0, {HERE!r})
import prices
prices.P.update({{k: v + {MOVE} for k, v in prices.P.items()}})
import builtins; real = builtins.open
class Drawn:  # the share image is redrawn by og/draw.py, not by the build
    def read(self): return prices.fill("$[W1]")
builtins.open = lambda f, *a, **k: Drawn() if str(f).endswith("drawn.txt") else real(f, *a, **k)
import build; build.main(sys.argv[1])
"""
USD = re.compile(r"\$\s?(\d[\d,]*)(?!\w)")
# Pages that show other money: the friend's gift, a card payment, the partners' own pages, legal texts.
SKIP = ("gift", "pay", "money", "hq", "j", "privacy", "terms", "check")
OK = {2500, 500, 1500, 4000, 10000, 0, 1}
# The ladder of visits names the share of each of two people: half of a price, so its moved value is half as big.
HALVES = ("B4h", "B4")
# The ad pages say what the visit for two is made of, too.
SHARES_LP = tuple(os.path.join("lp", s, "index.html") for s in ("new-home-setup", "handyman"))
LADDER = tuple(os.path.normpath(os.path.join(lang, page)) for lang in ("", "ru", "uk", "es") for page in ("index.html", "services/setup-day/index.html"))
# What stores ask for the closet systems themselves (closets_guide.json): not ours, and only on this page.
STORE = {os.path.join("services", "closets", "index.html"): {150, 340, 400, 1100, 2100, 3400},
         # The demo names the friend's gift, filled from SITE["gift"] like /gift/ itself; every other amount there is still checked.
         os.path.join("home", "index.html"): {50, 100, 249, 599}}

# The memory wall is not in the menu until it goes on sale; its prices live in memory_wall.json.
for _u in (memory_wall.W["preview"], memory_wall.W["live"], seasons.URL):
    STORE[os.path.join(_u.strip("/"), "index.html")] = (set(memory_wall.W["prices"].values())
                                                        | {v for d in memory_wall.per_frame() for v in d.values()})

# So do the photo wall's, in photo_wall.json.
for _u in (photo_wall.W["preview"], photo_wall.W["live"]):
    STORE[os.path.join(_u.strip("/"), "index.html")] = photo_wall.amounts()

# And the pull-out shelves', in pullout_shelves.json.
for _u in (pullout_shelves.W["preview"], pullout_shelves.W["live"]):
    STORE[os.path.join(_u.strip("/"), "index.html")] = pullout_shelves.amounts()

# And the condo watch's, in condo_watch.json.
for _u in (condo_watch.W["preview"], condo_watch.W["live"]):
    STORE[os.path.join(_u.strip("/"), "index.html")] = condo_watch.amounts()

# A review names the store's price of the piece, dated in the text.
for _r in furniture_reviews.REVIEWS:
    STORE[os.path.join("furniture-reviews", _r["slug"], "index.html")] = {int(v) for k, v in _r.items() if k.startswith("store_")}


def amounts(root):
    out = {}
    for folder, _, files in os.walk(root):
        rel = os.path.relpath(folder, root)
        if rel.split(os.sep)[0] in SKIP:
            continue
        for f in files:
            if f.endswith((".html", ".txt")) or f == "v2.js":
                text = open(os.path.join(folder, f), encoding="utf-8").read()
                assert "$[" not in text and "%5BW" not in text, (rel, f, "a price code was left on the page")
                out[os.path.join(rel, f)] = [int(x.replace(",", "") or 0) for x in USD.findall(text)]
    return out


def main():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), a], check=True, stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, "-c", BUILD, b], check=True, stdout=subprocess.DEVNULL)
        now, moved = amounts(a), amounts(b)
        with open(os.path.join(a, "v2.js"), encoding="utf-8") as f:  # filling prices must not bring the 3D engine back
            assert "function packedThree(){return ''}" in f.read(), "v2.js carries three.js again"
    assert now.keys() == moved.keys()
    ours = set(P.values())
    def store(f):
        return next((v for k, v in STORE.items() if f.endswith(k)), set())
    was, new = {P[c] // 2 for c in HALVES}, {(P[c] + MOVE) // 2 for c in HALVES}
    ladder = {f if os.sep in f else os.path.join(".", f) for f in LADDER}
    for f in ladder:
        assert was <= set(now[f]) and new <= set(moved[f]), (f, "a share in the ladder of visits does not follow its price")
    for f in SHARES_LP:
        assert P["B4h"] // 2 in now[f] and (P["B4h"] + MOVE) // 2 in moved[f], (f, "the share of each of us does not follow the price of the half day")
    halves = ladder | set(SHARES_LP) | {os.path.join(".", "v2.js")}
    stuck = {f: sorted({n for n in ns if n < 5000 and n not in OK | store(f) | (new if f in halves else set())}) for f, ns in moved.items()}
    stuck = {f: ns for f, ns in stuck.items() if ns}
    assert not stuck, stuck
    seen = sum(n in ours for ns in now.values() for n in ns)
    for home in ("index.html", "ru/index.html", "uk/index.html", "es/index.html"):
        assert P["W1"] in now[os.path.normpath(home) if "/" in home else os.path.join(".", home)], home
        # Hard walls cost the TV price plus the wall add-on, not the price of a bigger TV (they were equal once).
        with open(os.path.join(HERE, "..", "docs", home), encoding="utf-8") as f:
            walls = re.findall(r'data-i18n="usd\.W1wall">\$(\d+)<', f.read())
        assert walls == [str(P["W1"] + P["W1a"])] * 2, (home, walls)
    assert seen > 2000, seen
    print(json.dumps({"pages": len(now), "price mentions that follow the book": seen}))


if __name__ == "__main__":
    main()
