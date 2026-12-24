#!/usr/bin/env python3
"""Draw static/og.png (the picture a shared link shows) from og.html with today's TV price.

Needs Chrome or Chromium; CHROME=/path/to/chrome when it is not found. Then rebuild the site."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from prices import fill  # noqa: E402

PLACES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/opt/pw-browsers/chromium")
chrome = os.environ.get("CHROME") or next((p for p in PLACES if os.path.isfile(p)), None) or shutil.which("google-chrome") or shutil.which("chromium")
if not chrome:
    raise SystemExit("no Chrome found: set CHROME=/path/to/chrome")
out = os.path.join(HERE, "..", "static", "og.png")
with tempfile.TemporaryDirectory() as profile:
    page = os.path.join(HERE, "_draw.html")  # beside og.html, so its fonts load
    try:
        with open(page, "w", encoding="utf-8") as f:
            f.write(fill(open(os.path.join(HERE, "og.html"), encoding="utf-8").read()))
        subprocess.run([chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1", f"--user-data-dir={profile}",
                        "--allow-file-access-from-files", "--virtual-time-budget=3000", "--window-size=1200,630", f"--screenshot={os.path.abspath(out)}", f"file://{page}"],
                       check=True, stderr=subprocess.DEVNULL, timeout=60)
    finally:
        os.remove(page)
with open(os.path.join(HERE, "drawn.txt"), "w") as f:
    f.write(fill("$[W1]") + "\n")
print("drawn", fill("$[W1]"))
