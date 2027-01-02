"""python3 src/test_answer_videos.py: no entry means no trace of video on the site; an entry shows
on its page in four languages, and a half-ready entry stops the build."""
import contextlib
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
SAMPLE = {"code": "a1B2c3", "youtube": "abcdefghijk", "date": "2027-01-05", "seconds": 45, "size": [1080, 1920], "lang": "en", "consent": "own", "start": 12, "end": 40, "machine": ["es"],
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
assert "loaded from YouTube" not in off["privacy/index.html"]  # the footer links to our channel on every page

with tempfile.TemporaryDirectory() as posters:
    AV.POSTERS = posters
    open(os.path.join(posters, f"a1B2c3-{SLUG}.webp"), "wb").close()
    OLD = {**SAMPLE, "code": "old000", "date": "2026-12-20", "title": {l: "Old" for l in AV.LANGS}}
    on = built({SLUG: [OLD, SAMPLE]})
    changed = {p for p in off if off[p] != on[p]}
    assert changed == {page(l) for l in AV.LANGS} | {"privacy/index.html"}, changed
    feed = []
    for AV.VIDEOS in ({}, {SLUG: [OLD, SAMPLE]}):
        feed.append(AV.questions(build.G.ANSWERS, "https://example.com")["questions"])
    assert len(feed[0]) == len(build.G.ANSWERS) and not any(q["videos"] for q in feed[0])
    assert [q["id"] for q in feed[1] if q["videos"]] == [SLUG] == [feed[1][-1]["id"]]
    assert [v["code"] for v in feed[1][-1]["videos"]] == ["old000", "a1B2c3"]
    assert all(q["spoken_facts"] and "$" not in " ".join(q["spoken_facts"]) for q in feed[0])
    assert feed[0][0]["lost_queries"] and not [p for p in on if p.endswith("questions.json")], "the list of questions is not for the site"
    assert set(on) - set(off) == {"av.js", "av.css", f"av/a1B2c3-{SLUG}.webp"}
    for lang in AV.LANGS:
        t = on[page(lang)]
        assert f"Title {lang}" in t and "$[" not in t and "<iframe" not in t and ">Old<" not in t
        assert (AV.UI[lang]["mt"] in t) == (lang == "es")
        assert t.index('class="hero') < t.index("data-av=") < t.index('<ol class="steps"')
        assert not re.search(r'(?:src|srcset)="[^"]*(?:youtu|ytimg)', t), "YouTube is contacted before the press"
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)]
        assert [b["duration"] for b in blocks if b.get("@type") == "VideoObject"] == ["PT45S"]
    GONE = {"code": "a1B2c3", "date": "2027-01-05", "withdrawn": "2027-02-01"}
    half = [{k: v for k, v in SAMPLE.items() if k != key} for key in set(SAMPLE) - {"start", "end", "machine"}]
    for versions in [[b] for b in half] + [[], [{**SAMPLE, "end": 46}], [{**SAMPLE, "machine": ["en"]}], [{**SAMPLE, "withdrawn": "2027-02-01"}], [GONE], [SAMPLE, OLD], [SAMPLE, {**SAMPLE, "date": "2027-02-01"}]]:
        AV.VIDEOS = {SLUG: versions}
        try:
            AV.check({SLUG})
        except SystemExit:
            continue
        raise AssertionError(f"accepted {versions}")
    # one long video answers two questions: a card, a poster and a moment of its own on each page
    PAIR = "mount-tv-concrete-wall-condo"
    second = {**SAMPLE, "start": 41, "end": 45}
    open(os.path.join(posters, f"a1B2c3-{PAIR}.webp"), "wb").close()
    two = built({SLUG: [SAMPLE], PAIR: [second]})
    assert set(two) - set(off) == {"av.js", "av.css", f"av/a1B2c3-{SLUG}.webp", f"av/a1B2c3-{PAIR}.webp"}
    for slug, start in ((SLUG, 12), (PAIR, 41)):
        t = two[f"answers/{slug}/index.html"]
        assert f'data-start="{start}"' in t and set(re.findall(r"a1B2c3-([\w-]+)\.webp", t)) == {slug}
    for other in ({**second, "youtube": "zzzzzzzzzzz"}, {**second, "date": "2027-01-06"}, {**GONE}):
        AV.VIDEOS = {SLUG: [SAMPLE], PAIR: [other]}
        try:
            AV.check({SLUG, PAIR})
        except SystemExit as e:
            assert "a1B2c3" in str(e) and "poster" not in str(e), e
            continue
        raise AssertionError(f"accepted {other}")
    os.remove(os.path.join(posters, f"a1B2c3-{SLUG}.webp"))
    AV.VIDEOS = {SLUG: [GONE]}
    try:
        AV.check({SLUG})
        raise AssertionError("a poster of a withdrawn video was left behind")
    except SystemExit:
        os.remove(os.path.join(posters, f"a1B2c3-{PAIR}.webp"))
    assert built({SLUG: [GONE], PAIR: [GONE]}) == off
    assert built({SLUG: [OLD, GONE]}) == off, "a withdrawn video left a trace on the site"
runs = lambda *n: {("q", "google_web"): [(f"2027-01-{d:02}", x) for d, x in zip((4, 11, 18), n)]}  # noqa: E731
assert [AV.effect(runs(*n), "2027-01-05") for n in ((0, 1, 2), (2, 1, 1), (1, 1, 1), (0, 3))] == ["up", "down", "same", "waiting"]
assert AV.effect({}, "2027-01-05") == "waiting" == AV.effect(runs(0, 1, 2), "2027-01-05", "2027-01-12")
print("answer videos: ok")
