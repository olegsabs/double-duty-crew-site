#!/usr/bin/env python3
"""The pace of the scroll films: how much scroll each stretch of a film takes. Writes src/film_pace.json.

    python3 film/pace.py            # every film the built pages use (run src/build.py docs first; needs numpy, Pillow)
    python3 src/build.py docs       # then build again

Spread evenly, a film makes a hand scroll through stretches where nothing moves: the page seems to be stuck. So the
pictures' own small copies are compared (from the live host, phone and desktop sets), and a stretch gets less scroll
the less it changes; a stretch that moves keeps nearly its old pace. A phrase always keeps enough scroll to be read.
Run it again when a page gets a new package or a card gets other frames."""
import html, io, json, os, re, sys, urllib.request

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE, DOCS, OUT = "https://doubledutycrew.com", os.path.join(HERE, "..", "docs"), os.path.join(HERE, "..", "src", "film_pace.json")
# page -> film frames in one screen of an even scroll (the pace the film was cut for)
PAGES = {"": 88, "services/furniture-assembly": 87, "services/tv-mounting": 54, "services/setup-day": 75, "services/small-repairs": 67.5,
         "services/heavy-lifting": 71, "services/closets": 70, "services/home-setup": 73.5}
LIVELY = 24        # mean change (0..255) in a tenth of a screen from which on a stretch keeps its pace
LEAST = .22        # the scroll a still stretch keeps, as a share of the even pace
BRISK = .84        # everything a little quicker than it was cut
READ = {"": .62, "numbers": .72, "price": .72, "two": .85, "done": .9}      # screens a card takes at least
HOLD = .4          # screens the last picture stands before the page goes on
STEP = 8           # film frames between two points of the table


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        return r.read()


def change(base, meta, times, kind, even, g):
    """mean change of the picture per tenth of a screen, for every film frame, the larger of what g holds and this set"""
    s, step = meta[kind], meta["proxy_step"]
    (cw, ch), cols, per = s["cell"], s["cols"], s["sheets"]["per"]
    sheets = [np.asarray(Image.open(io.BytesIO(get(f"{base}{kind}p{i}.webp"))).convert("L")).astype(np.int16) for i in range(len(s["sheets"]["bytes"]))]
    last = None
    for j, i in enumerate(range(0, meta["n"], step)):
        x, y = j % per % cols * cw, j % per // cols * ch
        cell = sheets[j // per][y + 2:y + ch - 2, x + 2:x + cw - 2]
        if last is not None:
            a, b = int(times[i - step]), int(np.ceil(times[i]))
            v = np.abs(cell - last).mean() / ((times[i] - times[i - step]) / even / .1)
            g[a:b] = np.maximum(g[a:b], v)
        last = cell


def soften(w, n):
    k = np.hanning(2 * n + 1)
    return np.convolve(np.pad(w, n, "edge"), k / k.sum(), "valid")


def pace(page, even):
    text = open(os.path.join(DOCS, page, "index.html"), encoding="utf-8").read()
    track = re.search(r'<section class="v2-film-track"[^>]*>', text)[0]
    film, room = re.search(r'data-film="([^"]+)"', track)[1], re.search(r'data-room="([^"]+)"', track)[1]
    base = f"{SITE}{film}{room}/"
    meta = json.loads(get(base + "meta.json"))
    times = meta.get("times") or [meta["first"] + i * meta["every"] for i in range(meta["n"])]
    first, last = times[0], times[-1]
    assert first == 0, base
    n = int(np.ceil(last))
    g = np.zeros(n)
    for kind in "sw":
        change(base, meta, times, kind, even, g)
    w = soften(np.clip(((g + 1) / LIVELY) ** .7, LEAST, 1), 9) / even * BRISK
    set_ = {c["id"]: (c["from"], c["to"]) for c in meta.get("cards", [])}
    cards = []
    for li in re.findall(r"<li data-card=[^>]*>", text):
        own = dict(re.findall(r'data-(card|from|to)="([^"]*)"', li))
        a, b = (float(own["from"]), float(own["to"])) if "from" in own else set_[own["card"]]
        cards.append((own["card"], int(a), min(n, int(b))))
    for _ in range(6):
        for name, a, b in cards:
            need, has = READ.get(name, READ[""]) - (HOLD if b >= n - 6 else 0), w[a:b].sum()
            if has < need:
                w[a:b] *= need / has
    w = soften(w, 5)
    at = np.r_[0, np.cumsum(w)]
    points = np.interp(np.linspace(0, last, round(last / STEP) + 1), np.arange(n + 1) * last / n, at) / at[-1]
    table = [int(round(x * 10000)) for x in points]
    assert all(b > a for a, b in zip(table, table[1:])), film
    print(f"{film}: {n / even + 1:.1f} -> {at[-1] + HOLD:.1f} screens;", ", ".join(f"{c} {at[b] - at[a]:.2f}" for c, a, b in cards))
    return film.removeprefix("/film/").rstrip("/"), {"screens": round(float(at[-1]), 2), "hold": HOLD, "pace": table}


if __name__ == "__main__":
    rows = dict(pace(p, e) for p, e in PAGES.items())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in rows.items()) + "\n}\n")
