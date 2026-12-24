#!/usr/bin/env python3
"""Two folders of finished frames + pins.json -> the folder that the ddc-shore Worker serves.

    python3 shore_package.py [--wide DIR] [--tall DIR] --pins pins.json --out OUT
                             [--wide-size 1280x720] [--tall-size 648x1152] [--q 80] [--sharp-q 84]

DIR holds 0000.jpg ... NNNN.jpg (or .png), any resolution, no gaps, as many as pins.json counts. Needs Pillow.
Then:  cd OUT && npx wrangler deploy      and put the printed version into SITE["coast"]["version"] in src/build.py.

OUT/
  wrangler.toml
  assets/_headers
  assets/shore/<version>/
    meta.json                what the site's frame player (src/static/film.js) reads; "s" is its name for the upright shape
    w/pNN.webp  s/pNN.webp   the moving pictures, 24 to a file end to end: fetched whole
    wx/NNN.webp sx/NNN.webp  every picture at the size it was rendered in: one is fetched when the hand rests. Single files,
                             because Workers static assets answer a byte range with the whole file
    wp0.webp    sp0.webp     sheets of small copies of every second picture: there first, shown at any speed
    poster-w.webp poster-s.webp   the first picture
    track.json               where the pins are while the camera moves

The version is a hash over these files, which are made of the frames: other frames, or the same ones at another quality,
get another name, so a published address never changes its content. Versions already in OUT stay: deploy the new one
together with the one the live page still names, then delete the older.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import shutil
import sys
from multiprocessing import Pool

from PIL import Image

PACK, COLS, CELLS, STEP = 24, 12, 96, 2
CELL = {"w": (320, 180), "s": (180, 320)}
FILE_LIMIT, SIZE_LIMIT = 20000, 25 * 2 ** 20
TRACK_STEP = 3            # every third frame of a pin's way; the page draws a line between them
HEADERS = """/shore/*
  Cache-Control: public, max-age=31536000, immutable
  X-Robots-Tag: noindex
  Access-Control-Allow-Origin: *
"""
WRANGLER = """name = "ddc-shore"
compatibility_date = "2026-12-01"
workers_dev = false
account_id = "7a043521b64797d8e62231e5f0988329"
routes = [{ pattern = "doubledutycrew.com/shore/*", zone_name = "doubledutycrew.com" }]

[assets]
directory = "./assets"
"""


def stop(text):
    sys.exit("[shore] " + text)


def frames(folder, want, shape):
    files = sorted(f for f in glob.glob(os.path.join(folder, "[0-9]*.*")) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    names = [os.path.splitext(os.path.basename(f))[0] for f in files]
    if names != [f"{i:04d}" for i in range(want)]:
        gone = sorted(set(f"{i:04d}" for i in range(want)) - set(names))
        stop(f"{folder}: {len(files)} frames, pins.json counts {want}; missing: {', '.join(gone[:8]) or 'none'}; "
             f"the names must be 0000..{want - 1:04d}, each once")
    size = Image.open(files[0]).size
    if abs(size[0] / size[1] - shape["w"] / shape["h"]) > 0.005:
        stop(f"{folder}: frames of {size[0]}x{size[1]} are not the shape pins.json gives ({shape['w']}x{shape['h']})")
    for f in files:
        if Image.open(f).size != size:
            stop(f"{f}: not {size[0]}x{size[1]} like the first frame")
    return files, size


def one(job):
    i, src, kind, size, q, sharp_q, out = job
    img = Image.open(src).convert("RGB")
    img.save(os.path.join(out, kind + "x", f"{i:03d}.webp"), quality=sharp_q, method=6)
    moving = img if img.size == size else img.resize(size, Image.LANCZOS)
    tmp = os.path.join(out, kind, f"{i:03d}.tmp")
    moving.save(tmp, "WEBP", quality=q, method=6)
    with open(tmp, "rb") as fh:
        raw = fh.read()
    os.remove(tmp)
    return raw, None if i % STEP else img.resize(CELL[kind], Image.LANCZOS).tobytes()


def layer(files, full, size, kind, q, sharp_q, out):
    size = size if size[0] < full[0] else full            # never blow a frame up
    for d in (kind, kind + "x"):
        os.makedirs(os.path.join(out, d))
    with Pool() as pool:
        done = pool.map(one, [(i, f, kind, size, q, sharp_q, out) for i, f in enumerate(files)], chunksize=4)
    raws = [d[0] for d in done]
    for k in range(0, len(raws), PACK):
        with open(os.path.join(out, kind, f"p{k // PACK:02d}.webp"), "wb") as fh:
            fh.write(b"".join(raws[k:k + PACK]))
    cells, (cw, ch), sheet_bytes = [d[1] for d in done if d[1]], CELL[kind], []
    for k in range(0, len(cells), CELLS):
        part = cells[k:k + CELLS]
        img = Image.new("RGB", (COLS * cw, math.ceil(len(part) / COLS) * ch))
        for j, raw in enumerate(part):
            img.paste(Image.frombytes("RGB", (cw, ch), raw), ((j % COLS) * cw, (j // COLS) * ch))
        path = os.path.join(out, f"{kind}p{k // CELLS}.webp")
        img.save(path, quality=72, method=6)
        sheet_bytes.append(os.path.getsize(path))
    first = Image.open(files[0]).convert("RGB")
    most = {"w": (1920, 1080), "s": (1080, 1920)}[kind]
    (first.resize(most, Image.LANCZOS) if first.size[0] > most[0] else first).save(os.path.join(out, f"poster-{kind}.webp"), quality=75, method=6)
    sharp = sum(os.path.getsize(p) for p in glob.glob(os.path.join(out, kind + "x", "*.webp")))
    print(f"[shore] {kind}: {len(files)} frames of {full[0]}x{full[1]}; moving {size[0]}x{size[1]} {sum(map(len, raws)) / 1e6:.2f} MB, "
          f"sharp {sharp / 1e6:.2f} MB, sheets {sum(sheet_bytes) / 1e3:.0f} KB, poster {os.path.getsize(os.path.join(out, f'poster-{kind}.webp')) / 1e3:.0f} KB")
    return dict(size=list(size), bytes=sum(map(len, raws)), cell=[cw, ch], cols=COLS, sheets=dict(per=CELLS, bytes=sheet_bytes),
                sheet_bytes=sum(sheet_bytes), pack=dict(per=PACK, ext="webp", sizes=[len(r) for r in raws]),
                sharp=dict(dir=kind + "x", size=list(full), bytes=sharp))


def track(points):
    """[[frame, x, y] ...] -> runs [first, last, x, y, x, y ...] in ten-thousandths: the first frame, every third after it,
    the last. A pin that misses one or two frames goes on through them."""
    runs = []
    for p in points:
        if runs and p[0] - runs[-1][-1][0] <= 3:
            runs[-1].append(p)
        else:
            runs.append([p])
    out = []
    for run in runs:
        at, a, b = {p[0]: p[1:] for p in run}, run[0][0], run[-1][0]
        flat = [a, b]
        for f in list(range(a, b, TRACK_STEP)) + [b]:
            f = min(at, key=lambda k: (abs(k - f), k)) if f not in at else f
            flat += [round(at[f][0] * 1e4), round(at[f][1] * 1e4)]
        out.append(flat)
    return out


def size_of(text):
    w, h = text.lower().split("x")
    return int(w), int(h)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("pins", "out"):
        ap.add_argument("--" + name, required=True)
    for name in ("wide", "tall"):          # one shape alone makes a package for that shape's windows only
        ap.add_argument("--" + name)
    ap.add_argument("--wide-size", type=size_of, default=(1280, 720))
    ap.add_argument("--tall-size", type=size_of, default=(648, 1152))
    ap.add_argument("--q", type=int, default=80)
    ap.add_argument("--sharp-q", type=int, default=84)
    a = ap.parse_args()
    with open(a.pins, encoding="utf-8") as fh:
        pins = json.load(fh)
    if pins["wide"]["count"] != pins["tall"]["count"]:
        stop("the two shapes have different numbers of frames")
    n = pins["wide"]["count"]
    kinds = [(k, s, d) for k, s, d in (("w", "wide", a.wide), ("s", "tall", a.tall)) if d]
    if not kinds:
        stop("give --wide, --tall or both")
    given = {k: frames(d, n, pins[s]) for k, s, d in kinds}      # all is read before anything is written

    assets = os.path.join(os.path.abspath(a.out), "assets")
    new = os.path.join(os.path.abspath(a.out), ".new")
    shutil.rmtree(new, ignore_errors=True)
    os.makedirs(new)
    meta = dict(take="coast", first=0, n=n, every=1, fps=24, proxy_step=STEP, cards=[])
    for kind, size in (("w", a.wide_size), ("s", a.tall_size)):
        if kind not in given:
            continue
        meta[kind] = layer(*given[kind], size, kind, a.q, a.sharp_q, new)
    for name, body in (("meta.json", meta), ("track.json", {s: {c: track(p) for c, p in pins[s]["track"].items() if p} for _, s, _ in kinds})):
        with open(os.path.join(new, name), "w", encoding="utf-8") as fh:
            json.dump(body, fh, separators=(",", ":"))

    listed = sorted(os.path.relpath(os.path.join(d, f), new) for d, _, fs in os.walk(new) for f in fs)
    h = hashlib.sha256()
    for rel in listed:
        with open(os.path.join(new, rel), "rb") as fh:
            h.update(f"{rel} {hashlib.sha256(fh.read()).hexdigest()}\n".encode())
    version = "shore-" + h.hexdigest()[:8]
    there = os.path.join(assets, "shore", version)
    os.makedirs(os.path.dirname(there), exist_ok=True)
    shutil.rmtree(there, ignore_errors=True)
    os.replace(new, there)
    with open(os.path.join(assets, "_headers"), "w") as fh:
        fh.write(HEADERS)
    with open(os.path.join(os.path.abspath(a.out), "wrangler.toml"), "w") as fh:
        fh.write(WRANGLER)

    sizes = [os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(assets) for f in fs]
    if len(sizes) > FILE_LIMIT or max(sizes) > SIZE_LIMIT:
        stop(f"{len(sizes)} files, the largest {max(sizes)} bytes: over the host's {FILE_LIMIT} files or {SIZE_LIMIT} bytes. Not deployable")
    print(f"[shore] {there}: {len(listed)} files, {sum(os.path.getsize(os.path.join(there, r)) for r in listed) / 1e6:.1f} MB; "
          f"in assets/ {len(sizes)} files, the largest {max(sizes) / 1e6:.2f} MB; versions: {', '.join(sorted(os.listdir(os.path.dirname(there))))}")
    print(version)


if __name__ == "__main__":
    main()
