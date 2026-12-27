"""Carousels on the answer pages: one carousel answers one question, slide by slide. See README.md, "Answer carousels".

The same rules as the videos: a page with no entry in answer_carousels.json is built exactly as before,
and an entry that misses something stops the build. The words of every slide also stand under it as text:
that is what a search engine, an AI agent and a screen reader get."""
import json
import os
import re
from html import escape

import answer_videos as AV

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.join(HERE, "static", "ac")
CAROUSELS = json.load(open(os.path.join(HERE, "answer_carousels.json"), encoding="utf-8"))
MAX_BYTES = 300_000

UI = {
    "en": {"slide": "Slide {n} of {of}", "other": "The words on the pictures are in {l}.", "gen": "Generated pictures, not photos of our work: slide {n}."},
    "ru": {"slide": "Слайд {n} из {of}", "other": "Надписи на картинках {l}.", "gen": "Сгенерированные картинки, не фото нашей работы: слайд {n}."},
    "uk": {"slide": "Слайд {n} з {of}", "other": "Написи на картинках {l}.", "gen": "Згенеровані картинки, не фото нашої роботи: слайд {n}."},
    "es": {"slide": "Imagen {n} de {of}", "other": "Los textos de las imágenes están en {l}.", "gen": "Imágenes generadas, no son fotos de nuestro trabajo: {n}."},
}
WRITTEN = {**AV.SPOKEN, "es": {"en": "Spanish", "ru": "на испанском", "uk": "іспанською", "es": "español"}}


def current(slug):
    return AV.current(slug, CAROUSELS)


def shown():
    return [c for c in map(current, CAROUSELS) if c]


def files(c):
    return [os.path.join(c["code"], f"{lang}-{n}.webp") for lang in c["langs"] for n in range(1, len(c["slides"]) + 1)]


def check(slugs):
    """Stops the build on an entry that is not ready to be shown."""
    codes = [c.get("code") for cards in (CAROUSELS, AV.VIDEOS) for versions in cards.values() for c in versions]
    for slug, versions in CAROUSELS.items():
        def need(ok, what):
            if not ok:
                raise SystemExit(f"answer_carousels.json, {slug}: {what}")
        need(slug in slugs, "no such answer page")
        need(versions, "the list of versions is empty")
        for c in versions:
            need(re.fullmatch(r"[A-Za-z0-9]{6}", c.get("code", "")), "code must be the factory's 6 letters and digits")
            need(codes.count(c["code"]) == 1, f"code {c['code']} is used twice")
            need(re.fullmatch(r"\d{4}-\d\d-\d\d", c.get("date", "")), "date must be the publishing day, YYYY-MM-DD")
            if "withdrawn" in c:   # consent taken back: only the fact that it was there stays
                need(set(c) == {"code", "date", "withdrawn"}, f"withdrawn card {c['code']} keeps only code, date and withdrawn")
                need(re.fullmatch(r"\d{4}-\d\d-\d\d", c["withdrawn"]), "withdrawn must be the day, YYYY-MM-DD")
                need(not os.path.exists(os.path.join(SLIDES, c["code"])), f"delete the folder static/ac/{c['code']}")
                continue
            need(c.get("consent") in ("client", "own"), "consent must be client (the client agreed) or own (no client's home in the pictures)")
            langs, slides = c.get("langs", []), c.get("slides", [])
            need(langs and set(langs) <= set(AV.LANGS) and len(langs) == len(set(langs)), "langs lists the languages the pictures are made in")
            need(set(c.get("machine", [])) <= set(AV.LANGS) - set(langs[:1]), "machine lists texts no person has checked; the first of langs is always checked")
            need(len(c.get("size", [])) == 2 and all(isinstance(n, int) and n > 0 for n in c["size"]), "size must be [width, height]")
            need(3 <= len(slides) <= 10, "a carousel has 3 to 10 slides")
            need(isinstance(c.get("generated"), list) and set(c["generated"]) <= set(range(1, len(slides) + 1)), "generated must list the numbers of slides with a generated picture, [] if there are none")
            for lang in AV.LANGS:
                need(c.get("title", {}).get(lang), f"no title in {lang}")
                for n, s in enumerate(slides, 1):
                    need(s.get(lang), f"slide {n}: no text in {lang}")
                    need(not AV.PRICED.search(s[lang]), f"slide {n}, {lang}: no prices or discounts on a picture, they change")
        dates = [c["date"] for c in versions]
        need(dates == sorted(set(dates)), "versions go from the oldest to the newest, one a day")
        need(not set(dates) & {v["date"] for v in AV.VIDEOS.get(slug, [])}, "a video and a carousel of one question need different days, or their results cannot be told apart")
        for f in files(current(slug)) if current(slug) else []:
            path = os.path.join(SLIDES, f)
            need(os.path.exists(path), f"no picture static/ac/{f}")
            need(os.path.getsize(path) <= MAX_BYTES, f"static/ac/{f} is over {MAX_BYTES // 1000} KB")


def block(lang, slug):
    """(title, body) of the page section, or None when the page has no carousel."""
    c = current(slug)
    if not c:
        return None
    u, (w, h), title, of = UI[lang], c["size"], c["title"][lang], len(c["slides"])
    pics = lang if lang in c["langs"] else c["langs"][0]
    notes = [u["other"].format(l=WRITTEN[pics][lang])] if pics != lang else []
    notes += [u["gen"].format(n=", ".join(map(str, c["generated"])))] if c["generated"] else []
    notes += [AV.UI[lang]["mt"]] if lang in c.get("machine", []) else []
    items = "".join(f'<li><img src="/ac/{c["code"]}/{pics}-{n}.webp" width="{w}" height="{h}" alt="{escape(u["slide"].format(n=n, of=of))}" loading="lazy" decoding="async">'
                    f'<p>{escape(s[lang])}</p></li>' for n, s in enumerate(c["slides"], 1))
    return escape(title), (f'<ol class="ac" tabindex="0" aria-label="{escape(title)}" data-ac="{c["code"]}">{items}</ol>'
                           + (f'<p class="ac-note">{escape(" ".join(notes))}</p>' if notes else ""))
