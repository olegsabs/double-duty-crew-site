"""Seal a crew job card into an unlisted page of the site: /j/<token>/#<key>.

The repository is public, so the card (client's address, photos, phone) is stored only as
AES-256-GCM ciphertext. The key travels in the link's #fragment, which browsers never send to
the server: whoever has the link opens the card at once, on any device, with no login or
password; whoever browses the repository sees noise. The page is noindex and /j/ is
disallowed in robots.txt; it is never in the sitemap.

Usage: python3 src/seal_job.py CARD.html [--lang uk=CARD.uk.html ...] [--token TOKEN] [--key KEY]
  CARD.html is the Russian card; each --lang adds a translation and a RU / UK switch on the
  page (the choice is remembered in the browser). Images referenced as src="img/x.jpg"
  next to the cards are stored once and shared by all languages.
  Re-sealing an existing card: pass its --token and --key so the link stays the same.
  Prints the link. Needs the `cryptography` package (only here; the site build has no deps).
"""

import argparse
from datetime import datetime, timezone
import base64
import json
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


IMG = re.compile(r'src="((?!https?:|data:)[^"]+)"')


def assets_of(html: str, base: str, into: dict) -> None:
    for rel in IMG.findall(html):
        path = os.path.join(base, rel)
        if rel in into or not os.path.isfile(path):
            continue
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        with open(path, "rb") as fh:
            into[rel] = f"data:{mime};base64,{base64.b64encode(fh.read()).decode()}"


LOADER = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">
<title>Double Duty Crew</title>
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;background:#f6f2ea;color:#14201f}p{max-width:30em;padding:1.5em;text-align:center}</style>
</head><body><p id="m">Открываю карточку…</p>
<script id="c" type="application/octet-stream">__CIPHER__</script>
<script>
let CIPHER = "", card = null;
addEventListener("load", async () => {
  const m = document.getElementById("m");
  const b = s => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), c => c.charCodeAt(0));
  const k = location.hash.slice(1);
  if (!k) { m.textContent = "Ссылка неполная: в ней нет ключа после #. Скопируй её целиком."; return; }
  try {
    CIPHER = document.getElementById("c").textContent.trim();
    const raw = b(CIPHER);
    const key = await crypto.subtle.importKey("raw", b(k), "AES-GCM", false, ["decrypt"]);
    let html = new TextDecoder().decode(await crypto.subtle.decrypt({name: "AES-GCM", iv: raw.slice(0, 12)}, key, raw.slice(12)));
    if (html[0] === "{") {
      card = JSON.parse(html); const langs = Object.keys(card.langs);
      let lang = ""; try { lang = localStorage.getItem("ddc-card-lang") || ""; } catch (e) {}
      if (!card.langs[lang]) lang = langs[0];
      html = card.langs[lang].replace(/src="([^"]+)"/g, (s, p) => card.assets[p] ? 'src="' + card.assets[p] + '"' : s);
      if (langs.length > 1) {
        const pick = langs.map(l => l === lang
          ? '<b style="padding:6px 12px;border-radius:999px;background:#14201f;color:#fff">' + l.toUpperCase() + '</b>'
          : '<a href="#" onclick="try{localStorage.setItem(&quot;ddc-card-lang&quot;,this.dataset.l)}catch(e){};location.reload();return false" data-l="' + l + '" style="padding:6px 12px;color:#14201f;text-decoration:none">' + l.toUpperCase() + '</a>').join("");
        const bar = '<div style="position:fixed;right:12px;bottom:12px;z-index:9999;display:flex;gap:2px;padding:4px;border-radius:999px;background:#fffdf9;border:1px solid #e2dccf;box-shadow:0 4px 16px rgba(0,0,0,.15);font:600 15px/1 system-ui,sans-serif">' + pick + '</div>';
        html = html.includes("</body>") ? html.replace("</body>", bar + "</body>") : html + bar;
      }
    }
    if (card && card.sealed) {
      const t = new Date(card.sealed).toLocaleString("ru-RU", {timeZone: "America/New_York", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"});
      const stamp = '<div style="position:sticky;top:0;z-index:9998;background:#14201f;color:#fff;font:600 15px/1.3 system-ui,sans-serif;padding:8px 12px;text-align:center">🕒 обновлено ' + t + '</div>';
      html = /<body[^>]*>/.test(html) ? html.replace(/<body[^>]*>/, s => s + stamp) : stamp + html;
    }
    document.open(); document.write(html); document.close();
    // A card can be re-sealed under the same link (new address, new time).
    // An open tab or a cached copy must not keep the old one: re-check the
    // page when the tab comes back and every minute while it is visible.
    const fresh = async () => {
      try {
        const r = await fetch(location.pathname + "?v=" + Date.now(), {cache: "no-store"});
        const t = await r.text(), i = t.indexOf('type="application/octet-stream">');
        if (i < 0) return;
        const c = t.slice(i + 32, t.indexOf("<" + "/script>", i)).trim();
        if (c && c !== CIPHER) location.replace(location.pathname + "?v=" + Date.now() + location.hash);
      } catch (e) {}
    };
    document.addEventListener("visibilitychange", () => { if (!document.hidden) fresh(); });
    setInterval(() => { if (!document.hidden) fresh(); }, 60000);
  } catch (e) { m.textContent = "Не открылось: ссылка повреждена или устарела."; }
});
</script></body></html>
"""


def seal(card: str, token: str | None, key: str | None, langs: list[str] = ()) -> str:
    pages, assets = {}, {}
    for lang, path in [("ru", card)] + [tuple(x.split("=", 1)) for x in langs]:
        with open(path, encoding="utf-8") as fh:
            pages[lang] = fh.read()
        assets_of(pages[lang], os.path.dirname(os.path.abspath(path)), assets)
    sealed = datetime.now(timezone.utc).isoformat(timespec="seconds")
    plain = json.dumps({"langs": pages, "assets": assets, "sealed": sealed}, ensure_ascii=False)
    token = token or b64u(secrets.token_bytes(12))
    raw_key = unb64u(key) if key else AESGCM.generate_key(bit_length=256)
    nonce = secrets.token_bytes(12)
    cipher = nonce + AESGCM(raw_key).encrypt(nonce, plain.encode("utf-8"), None)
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
    ap.add_argument("--lang", action="append", default=[], help="uk=path/to/card.uk.html")
    a = ap.parse_args()
    print(seal(a.card, a.token, a.key, a.lang))
    sys.exit(0)
