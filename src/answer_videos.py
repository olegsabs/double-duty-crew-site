"""Short videos on the answer pages. One video answers one question, see README.md, "Answer videos".

A page with no entry in answer_videos.json is built exactly as before. An entry that misses
something stops the build, so a half-ready video never reaches a page."""
import glob
import json
import os
import re
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
POSTERS = os.path.join(HERE, "static", "av")
VIDEOS = json.load(open(os.path.join(HERE, "answer_videos.json"), encoding="utf-8"))
LANGS = ("en", "ru", "uk", "es")

UI = {
    "en": {"play": "Play video", "text": "Video transcript", "yt": "The video opens from YouTube when you press play.", "other": "The video is in {l}.", "mt": "Machine translation."},
    "ru": {"play": "Смотреть видео", "text": "Расшифровка видео", "yt": "Видео загрузится с YouTube, когда вы нажмёте на кнопку.", "other": "Видео {l}.", "mt": "Машинный перевод."},
    "uk": {"play": "Дивитися відео", "text": "Розшифровка відео", "yt": "Відео завантажиться з YouTube, коли ви натиснете кнопку.", "other": "Відео {l}.", "mt": "Машинний переклад."},
    "es": {"play": "Ver el video", "text": "Transcripción del video", "yt": "El video se carga desde YouTube cuando pulsa el botón.", "other": "El video está en {l}.", "mt": "Traducción automática."},
}
SPOKEN = {"en": {"en": "English", "ru": "на английском", "uk": "англійською", "es": "inglés"},
          "uk": {"en": "Ukrainian", "ru": "на украинском", "uk": "українською", "es": "ucraniano"},
          "ru": {"en": "Russian", "ru": "на русском", "uk": "російською", "es": "ruso"}}
PRIVACY = (" Some pages have a video from YouTube. Nothing is loaded from YouTube until you press play; after that YouTube (Google)"
           " receives your IP address and device details and may store data on your device.")


PRICED = re.compile(r"\$|\d\s?%|\bmenu price\b")


def current(slug, cards=None):
    """The card the page shows: the last of its versions, or none when that one is withdrawn: an earlier version
    can show the same home. Earlier cards stay in the file for their results."""
    cards = VIDEOS if cards is None else cards
    last = cards[slug][-1] if slug in cards else None
    return None if last and "withdrawn" in last else last


def shown():
    """(page, card) of every video on the site."""
    return [(slug, current(slug)) for slug in VIDEOS if current(slug)]


def poster(slug, v):
    return f"{v['code']}-{slug}.webp"


def check(slugs):
    """Stops the build on an entry that is not ready to be shown."""
    for slug, versions in VIDEOS.items():
        def need(ok, what):
            if not ok:
                raise SystemExit(f"answer_videos.json, {slug}: {what}")
        need(slug in slugs, "no such answer page")
        need(versions, "the list of versions is empty")
        for v in versions:
            need(re.fullmatch(r"[A-Za-z0-9]{6}", v.get("code", "")), "code must be the factory's 6 letters and digits")
            need(sum(x.get("code") == v["code"] for x in versions) == 1, f"code {v['code']} is used twice on this page")
            for other in (x for cards in VIDEOS.values() for x in cards if x.get("code") == v["code"]):   # one long video may answer the questions of several pages
                need(("withdrawn" in other) == ("withdrawn" in v), f"code {v['code']} is withdrawn on one page only: withdraw all its cards")
                need(all(other.get(k) == v.get(k) for k in ("youtube", "date", "seconds", "size", "lang", "consent", "withdrawn")), f"code {v['code']} stands on another page with other data of the video")
            if "withdrawn" in v:   # consent taken back: nothing of the video stays, only the fact that it was there
                need(set(v) == {"code", "date", "withdrawn"}, f"withdrawn card {v['code']} keeps only code, date and withdrawn")
                need(re.fullmatch(r"\d{4}-\d\d-\d\d", v["withdrawn"]), "withdrawn must be the day, YYYY-MM-DD")
                need(not glob.glob(os.path.join(POSTERS, v["code"] + "*")), f"delete the posters static/av/{v['code']}-*.webp")
                continue
            need(re.fullmatch(r"[\w-]{11}", v.get("youtube", "")), "youtube must be the 11-character video id")
            need(re.fullmatch(r"\d{4}-\d\d-\d\d", v.get("date", "")), "date must be the publishing day, YYYY-MM-DD")
            need(v.get("lang") in SPOKEN, f"lang must be one of {', '.join(SPOKEN)}")
            need(isinstance(v.get("seconds"), int) and v["seconds"] > 0, "seconds must be the length of the whole video")
            start, end = v.get("start", 0), v.get("end", v["seconds"])
            need(isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= v["seconds"], "start and end must be seconds inside the video")
            need(v.get("consent") in ("client", "own"), "consent must be client (the client agreed) or own (no client's home in the frame)")
            need(set(v.get("machine", [])) <= set(LANGS) - {v["lang"]}, "machine lists translations no person has checked; the spoken language is always checked")
            need(len(v.get("size", [])) == 2 and all(isinstance(n, int) and n > 0 for n in v["size"]), "size must be [width, height]")
            for lang in LANGS:
                need(v.get("title", {}).get(lang), f"no title in {lang}")
                need(v.get("transcript", {}).get(lang), f"no transcript in {lang}")
        need([v["date"] for v in versions] == sorted({v["date"] for v in versions}), "versions go from the oldest to the newest, one a day")
        need(not current(slug) or os.path.exists(os.path.join(POSTERS, poster(slug, versions[-1]))), f"no poster static/av/{poster(slug, versions[-1])}")


def block(lang, slug):
    """(title, body) of the page section, or None when the page has no video."""
    v = current(slug)
    if not v:
        return None
    u, (w, h), title = UI[lang], v["size"], v["title"][lang]
    start, end = v.get("start", 0), v.get("end", 0)
    note = (u["other"].format(l=SPOKEN[v["lang"]][lang]) + " " if v["lang"] != lang else "") + u["yt"]
    mt = f'<p><em>{escape(u["mt"])}</em></p>' if lang in v.get("machine", []) else ""
    text = "".join(f"<p>{escape(p)}</p>" for p in v["transcript"][lang])
    return escape(title), (
        f'<div class="av{" av-tall" if h > w else ""}" style="aspect-ratio:{w}/{h}">'
        f'<img src="/av/{poster(slug, v)}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
        f'<a class="av-play" href="https://www.youtube.com/watch?v={v["youtube"]}{f"&amp;t={start}s" if start else ""}" data-av="{v["youtube"]}" data-start="{start}"{f" data-end={chr(34)}{end}{chr(34)}" if end else ""} data-title="{escape(title)}" '
        f'aria-label="{escape(u["play"] + ": " + title)}"><svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg></a></div>'
        f'<p class="av-note">{escape(note)}</p>'
        f'<div class="faq"><details><summary>{escape(u["text"])}</summary>{mt}{text}</details></div>')


def video_ld(lang, slug, domain, page_url):
    v = current(slug)
    return {"@context": "https://schema.org", "@type": "VideoObject", "@id": page_url + "#video", "name": v["title"][lang],
            "description": v["transcript"][lang][0], "thumbnailUrl": [f"{domain}/av/{poster(slug, v)}"], "uploadDate": v["date"],
            "duration": f"PT{v['seconds']}S", "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['youtube']}",
            "inLanguage": v["lang"], "transcript": " ".join(v["transcript"][lang]), "publisher": {"@id": domain + "/#business"}}


def spoken_facts(texts):
    """What may be said on camera: the page's own sentences without prices and discounts, which change."""
    sentences = [x for t in texts if t for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t)]
    return [x for x in sentences if not PRICED.search(x)]


def effect(cells, day, until="9999"):
    """What changed in the search after a video or a carousel, up to the day the next card of the page came out. Only cells (query + engine) measured both before the
    publishing day and in two later runs count; it is a before/after comparison, not proof of the cause."""
    delta, compared = 0, 0
    for history in cells.values():
        before, after = [n for d, n in history if d < day], [n for d, n in history if day <= d < until]
        if before and len(after) >= 2:
            compared += 1
            delta += sum(after[-2:]) / 2 - before[-1]
    if not compared:
        return "waiting"
    return "up" if delta > 0 else "down" if delta < 0 else "same"


def questions(answers, domain, carousels=None, geo=os.path.join(HERE, "..", "geo")):
    """The list the content factory reads: every client question that has a page, what the page answers,
    whether searches for it miss us, and what its video and its carousel changed. See geo/ANSWER-LAYER.md."""
    tracked = json.load(open(os.path.join(geo, "queries.json"), encoding="utf-8"))
    runs = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(geo, "runs", "*.json")))]
    formats, out = {"video": VIDEOS, "carousel": carousels or {}}, []
    for a in answers:
        qs, cells, cited = [q for q in tracked["queries"] if q.get("page") == a["slug"]], {}, {f: [] for f in formats}
        for run in runs:
            for q in qs:
                r = run["results"].get(str(q["id"]), {})
                for f in formats:
                    cited[f] += [run["date"]] * len(r.get(f + "_cited", []))
                for e in tracked["engines"]:
                    if isinstance(r.get(e), int):
                        cells.setdefault((q["q"], e), []).append((run["date"], r[e]))
        found = {q for (q, _), history in cells.items() if history[-1][1]}
        lost = sorted({q for q, _ in cells} - found)
        url = f"{domain}/answers/{a['slug']}/"
        days = sorted(c["date"] for cards in formats.values() for c in cards.get(a["slug"], []))
        results = {f: [] for f in formats}
        for f, cards in formats.items():
            for c in cards.get(a["slug"], []):
                end = min([d for d in days if d > c["date"]] + [c.get("withdrawn", "9999")])
                results[f].append({"code": c["code"], **({"youtube": c.get("youtube")} if f == "video" else {}), "date": c["date"], "withdrawn": c.get("withdrawn"),
                                   "effect": effect(cells, c["date"], end), "cited": sum(c["date"] <= d < end for d in cited[f])})
        out.append({"id": a["slug"], "priority": 1 if lost else 3 if found else 2,
                    "question": {l: a[l]["q"] for l in LANGS}, "answer": a["en"]["a"], "steps": a["en"]["steps"], "limits": a["en"]["note"],
                    "spoken_facts": spoken_facts([a["en"]["a"], *a["en"]["steps"], a["en"]["note"]]),
                    "tracked_queries": [q["q"] for q in qs], "lost_queries": lost,
                    "videos": results["video"], "carousels": results["carousel"],
                    "page": url, "link": url + "?utm_source=youtube&utm_medium=video&utm_campaign=answers&utm_content={code}",
                    "carousel_link": url + "?utm_source={platform}&utm_medium=social&utm_campaign=answers&utm_content={code}"})
    out.sort(key=lambda q: (sum(current(q["id"], cards) is not None for cards in formats.values()), q["priority"]))
    return {"version": 1, "measured": runs[-1]["date"] if runs else None, "questions": out,
            "about": "Client questions for answer videos and carousels. Priority 1: searches miss us, 2: not measured, 3: we are found. See geo/ANSWER-LAYER.md in the site's repository."}
