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


def current(slug):
    """The card the page shows: the last of its versions, or none when that one is withdrawn: an earlier version
    can show the same home. Earlier cards stay in the file for their results."""
    last = VIDEOS[slug][-1] if slug in VIDEOS else None
    return None if last and "withdrawn" in last else last


def shown():
    return [v for v in map(current, VIDEOS) if v]


def check(slugs):
    """Stops the build on an entry that is not ready to be shown."""
    codes = [v.get("code") for versions in VIDEOS.values() for v in versions]
    for slug, versions in VIDEOS.items():
        def need(ok, what):
            if not ok:
                raise SystemExit(f"answer_videos.json, {slug}: {what}")
        need(slug in slugs, "no such answer page")
        need(versions, "the list of versions is empty")
        for v in versions:
            need(re.fullmatch(r"[A-Za-z0-9]{6}", v.get("code", "")), "code must be the factory's 6 letters and digits")
            need(codes.count(v["code"]) == 1, f"code {v['code']} is used twice")
            if "withdrawn" in v:   # consent taken back: nothing of the video stays, only the fact that it was there
                need(set(v) == {"code", "date", "withdrawn"}, f"withdrawn card {v['code']} keeps only code, date and withdrawn")
                need(re.fullmatch(r"\d{4}-\d\d-\d\d", v["withdrawn"]), "withdrawn must be the day, YYYY-MM-DD")
                need(not os.path.exists(os.path.join(POSTERS, v["code"] + ".webp")), f"delete the poster static/av/{v['code']}.webp")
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
        need(not current(slug) or os.path.exists(os.path.join(POSTERS, versions[-1]["code"] + ".webp")), f"no poster static/av/{versions[-1]['code']}.webp")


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
        f'<img src="/av/{v["code"]}.webp" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
        f'<a class="av-play" href="https://www.youtube.com/watch?v={v["youtube"]}{f"&amp;t={start}s" if start else ""}" data-av="{v["youtube"]}" data-start="{start}"{f" data-end={chr(34)}{end}{chr(34)}" if end else ""} data-title="{escape(title)}" '
        f'aria-label="{escape(u["play"] + ": " + title)}"><svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg></a></div>'
        f'<p class="av-note">{escape(note)}</p>'
        f'<div class="faq"><details><summary>{escape(u["text"])}</summary>{mt}{text}</details></div>')


def video_ld(lang, slug, domain, page_url):
    v = current(slug)
    return {"@context": "https://schema.org", "@type": "VideoObject", "@id": page_url + "#video", "name": v["title"][lang],
            "description": v["transcript"][lang][0], "thumbnailUrl": [f"{domain}/av/{v["code"]}.webp"], "uploadDate": v["date"],
            "duration": f"PT{v['seconds']}S", "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['youtube']}",
            "inLanguage": v["lang"], "transcript": " ".join(v["transcript"][lang]), "publisher": {"@id": domain + "/#business"}}


def spoken_facts(texts):
    """What may be said on camera: the page's own sentences without prices and discounts, which change."""
    sentences = [x for t in texts if t for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t)]
    return [x for x in sentences if not re.search(r"\$|\d\s?%|\bmenu price\b", x)]


def effect(cells, day, until="9999"):
    """What changed in the search after a video, up to the day the next version replaced it. Only cells (query + engine) measured both before the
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


def questions(answers, domain, geo=os.path.join(HERE, "..", "geo")):
    """The list the content factory reads: every client question that has a page, what the page answers,
    whether searches for it miss us, and what its video changed. See geo/ANSWER-LAYER.md."""
    tracked = json.load(open(os.path.join(geo, "queries.json"), encoding="utf-8"))
    runs = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(geo, "runs", "*.json")))]
    out = []
    for a in answers:
        qs, cells, cited = [q for q in tracked["queries"] if q.get("page") == a["slug"]], {}, []
        for run in runs:
            for q in qs:
                r = run["results"].get(str(q["id"]), {})
                cited += [run["date"]] * len(r.get("video_cited", []))
                for e in tracked["engines"]:
                    if isinstance(r.get(e), int):
                        cells.setdefault((q["q"], e), []).append((run["date"], r[e]))
        found = {q for (q, _), history in cells.items() if history[-1][1]}
        lost = sorted({q for q, _ in cells} - found)
        versions, url = VIDEOS.get(a["slug"], []), f"{domain}/answers/{a['slug']}/"
        ends = [v["date"] for v in versions[1:]] + ["9999"]
        videos = [{"code": v["code"], "youtube": v.get("youtube"), "date": v["date"], "withdrawn": v.get("withdrawn"), "effect": effect(cells, v["date"], min(end, v.get("withdrawn", end))),
                   "cited": sum(v["date"] <= d < end for d in cited)} for v, end in zip(versions, ends)]
        out.append({"id": a["slug"], "priority": 1 if lost else 3 if found else 2,
                    "question": {l: a[l]["q"] for l in LANGS}, "answer": a["en"]["a"], "steps": a["en"]["steps"], "limits": a["en"]["note"],
                    "spoken_facts": spoken_facts([a["en"]["a"], *a["en"]["steps"], a["en"]["note"]]),
                    "tracked_queries": [q["q"] for q in qs], "lost_queries": lost,
                    "videos": videos,
                    "page": url, "link": url + "?utm_source=youtube&utm_medium=video&utm_campaign=answers&utm_content={code}"})
    out.sort(key=lambda q: (current(q["id"]) is not None, q["priority"]))
    return {"version": 1, "measured": runs[-1]["date"] if runs else None, "questions": out,
            "about": "Client questions for answer videos. Priority 1: searches miss us, 2: not measured, 3: we are found. See geo/ANSWER-LAYER.md in the site's repository."}
