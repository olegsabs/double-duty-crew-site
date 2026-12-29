#!/usr/bin/env python3
"""Draw the picture a shared furniture review or a guide shows in a messenger: one per review and language.

    python3 src/og/draw_reviews.py SLUG PICTURE

PICTURE is the review's cover, at least 1600 px wide. The words come from "card" in src/furniture_reviews.json or src/guides.json.
Needs Chrome or Chromium (CHROME=/path/to/chrome) and Pillow. Then rebuild the site."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from html import escape

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/opt/pw-browsers/chromium")
chrome = os.environ.get("CHROME") or next((p for p in PLACES if os.path.isfile(p)), None) or shutil.which("google-chrome") or shutil.which("chromium")
if not chrome:
    raise SystemExit("no Chrome found: set CHROME=/path/to/chrome")
slug, picture = sys.argv[1:]
found = []
for name in ("furniture_reviews.json", "guides.json"):
    with open(os.path.join(HERE, "..", name), encoding="utf-8") as f:
        found += [r for r in json.load(f) if r["slug"] == slug]
review = found[0]
with open(os.path.join(HERE, "review.html"), encoding="utf-8") as f:
    layout = f.read()
with tempfile.TemporaryDirectory() as tmp:
    cover = os.path.join(tmp, "cover.png")
    im = Image.open(picture).convert("RGB")
    im.thumbnail((2400, 2400))
    im.save(cover)
    for lang in ("en", "ru", "uk", "es"):
        eye, big, small = review[lang]["card"]
        page, shot = os.path.join(HERE, "_draw.html"), os.path.join(tmp, "shot.png")  # beside review.html, so its fonts load
        words = {"{pic}": f"file://{cover}", "{cyr}": "cyr" if lang in ("ru", "uk") else "", "{eye}": escape(eye), "{big}": escape(big), "{small}": escape(small)}
        html = layout
        for k, v in words.items():
            html = html.replace(k, v)
        try:
            with open(page, "w", encoding="utf-8") as f:
                f.write(html)
            subprocess.run([chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1", f"--user-data-dir={tmp}/profile",
                            "--allow-file-access-from-files", "--virtual-time-budget=3000", "--window-size=1200,630", f"--screenshot={shot}", f"file://{page}"],
                           check=True, stderr=subprocess.DEVNULL, timeout=60)
        finally:
            os.remove(page)
        out = os.path.join(HERE, "..", "static", review.get("base", "furniture-reviews"), f"{slug}-card-{lang}.jpg")
        Image.open(shot).convert("RGB").save(out, quality=86, progressive=True)  # messengers do not all read webp
        print(os.path.relpath(out), os.path.getsize(out))
