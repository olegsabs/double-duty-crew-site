"""Seal a crew job card into an unlisted page of the site: /j/<token>/#<key>.

The repository is public, so the card (client's address, photos, phone) is stored only as
AES-256-GCM ciphertext. The key travels in the link's #fragment, which browsers never send to
the server: whoever has the link opens the card at once, on any device, with no login or
password; whoever browses the repository sees noise. The page is noindex and /j/ is
disallowed in robots.txt; it is never in the sitemap.

Usage: python3 src/seal_job.py CARD.html [--token TOKEN] [--key KEY]
  Images referenced as src="img/x.jpg" next to CARD.html are inlined as data: URIs.
  Re-sealing an existing card: pass its --token and --key so the link stays the same.
  Prints the link. Needs the `cryptography` package (only here; the site build has no deps).
"""

import argparse
import base64
import mimetypes
import os
import re
import secrets
import sys

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(HERE, "jobs")
DOMAIN = "https://doubledutycrew.com"


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def unb64u(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def inline_images(html: str, base: str) -> str:
    def repl(m):
        path = os.path.join(base, m.group(2))
        if not os.path.isfile(path):
            return m.group(0)
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            data = base64.b64encode(fh.read()).decode()
        return f'{m.group(1)}="data:{mime};base64,{data}"'

    return re.sub(r'(src)="((?!https?:|data:)[^"]+)"', repl, html)


LOADER = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<title>Double Duty Crew</title>
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;background:#f6f2ea;color:#14201f}p{max-width:30em;padding:1.5em;text-align:center}</style>
</head><body><p id="m">Открываю карточку…</p>
<script id="c" type="application/octet-stream">__CIPHER__</script>
<script>
addEventListener("load", async () => {
  const m = document.getElementById("m");
  const b = s => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), c => c.charCodeAt(0));
  const k = location.hash.slice(1);
  if (!k) { m.textContent = "Ссылка неполная: в ней нет ключа после #. Скопируй её целиком."; return; }
  try {
    const raw = b(document.getElementById("c").textContent.trim());
    const key = await crypto.subtle.importKey("raw", b(k), "AES-GCM", false, ["decrypt"]);
    const html = new TextDecoder().decode(await crypto.subtle.decrypt({name: "AES-GCM", iv: raw.slice(0, 12)}, key, raw.slice(12)));
    document.open(); document.write(html); document.close();
  } catch (e) { m.textContent = "Не открылось: ссылка повреждена или устарела."; }
});
</script></body></html>
"""


def seal(card: str, token: str | None, key: str | None) -> str:
    with open(card, encoding="utf-8") as fh:
        html = inline_images(fh.read(), os.path.dirname(os.path.abspath(card)))
    token = token or b64u(secrets.token_bytes(12))
    raw_key = unb64u(key) if key else AESGCM.generate_key(bit_length=256)
    nonce = secrets.token_bytes(12)
    cipher = nonce + AESGCM(raw_key).encrypt(nonce, html.encode("utf-8"), None)
    out = os.path.join(JOBS, token)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(LOADER.replace("__CIPHER__", b64u(cipher)))
    return f"{DOMAIN}/j/{token}/#{b64u(raw_key)}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("card")
    ap.add_argument("--token")
    ap.add_argument("--key")
    a = ap.parse_args()
    print(seal(a.card, a.token, a.key))
    sys.exit(0)
