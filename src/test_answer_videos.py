"""python3 src/test_answer_videos.py: no entry means no trace of video on the site; an entry shows
on its page in four languages, and a half-ready entry stops the build."""
import contextlib
import copy
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import answer_videos as AV  # noqa: E402
import build  # noqa: E402

SLUG = "hide-tv-wires-condo"
SAMPLE = {"youtube": "abcdefghijk", "date": "2027-01-05", "seconds": 45, "size": [1080, 1920], "lang": "en", "consent": "own", "start": 12,
          "title": {l: f"Title {l}" for l in AV.LANGS}, "transcript": {l: [f"First {l}.", "From $[W1]."] for l in AV.LANGS}}


def built(videos):
    AV.VIDEOS = videos
    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
        build.main(out)
        pages = {}
        for d, _, files in os.walk(out):
            for f in files:
                p = os.path.join(d, f)
                pages[os.path.relpath(p, out)] = open(p, encoding="utf-8").read() if f.endswith((".json", ".html", ".css", ".js")) else ""
        return pages


def page(lang):
    return build.answer_url(lang, SLUG).strip("/") + "/index.html"


off = built({})
assert "av.js" not in off and not [p for p, t in off.items() if "data-av=" in t or "VideoObject" in t], "video on a site without videos"
assert "YouTube" not in off["privacy/index.html"]

with tempfile.TemporaryDirectory() as posters:
    AV.POSTERS = posters
    open(os.path.join(posters, SLUG + ".webp"), "wb").close()
    on = built({SLUG: SAMPLE})
    changed = {p for p in off if off[p] != on[p]}
    assert changed == {page(l) for l in AV.LANGS} | {"privacy/index.html"}, changed
    feed = []
    for AV.VIDEOS in ({}, {SLUG: SAMPLE}):
        feed.append(AV.questions(build.G.ANSWERS, "https://example.com")["questions"])
    assert len(feed[0]) == len(build.G.ANSWERS) and not any(q["video"] for q in feed[0])
    assert [q["id"] for q in feed[1] if q["video"]] == [SLUG] == [feed[1][-1]["id"]]
    assert feed[0][0]["lost_queries"] and not [p for p in on if p.endswith("questions.json")], "the list of questions is not for the site"
    assert set(on) - set(off) == {"av.js", "av.css", f"av/{SLUG}.webp"}
    for lang in AV.LANGS:
        t = on[page(lang)]
        assert f"Title {lang}" in t and "$[" not in t and "<iframe" not in t
        assert t.index('class="hero') < t.index("data-av=") < t.index('<ol class="steps"')
        assert not re.search(r'(?:src|srcset)="[^"]*(?:youtu|ytimg)', t), "YouTube is contacted before the press"
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        assert [b["duration"] for b in blocks if b.get("@type") == "VideoObject"] == ["PT45S"]
    for key in set(SAMPLE) - {"start"}:
        broken = copy.deepcopy(SAMPLE)
        del broken[key]
        try:
            built({SLUG: broken})
        except SystemExit:
            continue
        raise AssertionError(f"built without {key}")
runs = lambda *n: {("q", "google_web"): [(f"2027-01-{d:02}", x) for d, x in zip((4, 11, 18), n)]}  # noqa: E731
assert [AV.effect(runs(*n), "2027-01-05") for n in ((0, 1, 2), (2, 1, 1), (1, 1, 1), (0, 3))] == ["up", "down", "same", "waiting"]
assert AV.effect({}, "2027-01-05") == "waiting"
print("answer videos: ok")
