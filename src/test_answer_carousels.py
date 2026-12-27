"""python3 src/test_answer_carousels.py: no entry means no trace on the site; an entry shows on its page
in four languages with the words of every slide as text, and a half-ready entry stops the build."""
import contextlib
import io
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import answer_carousels as AC  # noqa: E402
import answer_videos as AV  # noqa: E402
import build  # noqa: E402

SLUG = "hide-tv-wires-condo"
CARD = {"code": "c1B2c3", "date": "2027-01-05", "consent": "own", "langs": ["en", "ru"], "size": [1080, 1350], "generated": [2], "machine": ["es"],
        "title": {l: f"Title {l}" for l in AV.LANGS}, "slides": [{l: f"Slide {n} {l}" for l in AV.LANGS} for n in (1, 2, 3)]}


def built(cards):
    AC.CAROUSELS, AV.VIDEOS = cards, {}
    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
        build.main(out)
        return {os.path.relpath(os.path.join(d, f), out): open(os.path.join(d, f), "rb").read() for d, _, files in os.walk(out) for f in files}


def page(lang):
    return build.answer_url(lang, SLUG).strip("/") + "/index.html"


def put(folder, card):
    os.makedirs(os.path.join(folder, card["code"]), exist_ok=True)
    for f in AC.files(card):
        open(os.path.join(folder, f), "wb").close()


off = built({})
assert "ac.css" not in off and not [p for p, t in off.items() if p.endswith(".html") and b"data-ac=" in t], "carousel on a site without carousels"
with tempfile.TemporaryDirectory() as AC.SLIDES:
    put(AC.SLIDES, CARD)
    OLD = {**CARD, "code": "old000", "date": "2026-12-20", "title": {l: "Old" for l in AV.LANGS}}
    on = built({SLUG: [OLD, CARD]})
    assert {p for p in off if off[p] != on[p]} == {page(l) for l in AV.LANGS}
    assert set(on) - set(off) == {"ac.css"} | {"ac/" + f for f in AC.files(CARD)}
    for lang in AV.LANGS:
        t = on[page(lang)].decode()
        assert all(f"<p>Slide {n} {lang}</p>" in t for n in (1, 2, 3)) and ">Old<" not in t
        assert t.index('class="hero') < t.index("data-ac=") < t.index('<ol class="steps"')
        assert set(re.findall(r"/ac/c1B2c3/(\w+)-\d", t)) == {lang if lang == "ru" else "en"}
        assert AC.UI[lang]["gen"].format(n=2) in t and (AV.UI[lang]["mt"] in t) == (lang == "es")

    GONE = {"code": "c1B2c3", "date": "2027-01-05", "withdrawn": "2027-02-01"}
    bad = [[{k: v for k, v in CARD.items() if k != key}] for key in set(CARD) - {"machine"}]
    bad += [[], [GONE], [CARD, OLD], [{**CARD, "generated": [4]}], [{**CARD, "machine": ["en"]}], [{**CARD, "langs": ["en", "uk"]}], [{**CARD, "slides": CARD["slides"][:2]}]]
    bad += [[{**CARD, "slides": CARD["slides"][:2] + [{**CARD["slides"][2], "es": x}]}] for x in ("", "From $149", "10% off")]
    for versions in bad:
        AC.CAROUSELS = {SLUG: versions}
        try:
            AC.check({SLUG})
        except SystemExit:
            continue
        raise AssertionError(f"accepted {versions}")
    AC.CAROUSELS = {SLUG: [CARD]}
    for clash in ({"code": "v00000", "date": CARD["date"]}, {"code": CARD["code"], "date": "2027-03-01"}):  # a video of the same day, then of the same code
        AV.VIDEOS = {SLUG: [clash]}
        try:
            AC.check({SLUG})
        except SystemExit:
            continue
        raise AssertionError(f"accepted next to {clash}")
    AV.VIDEOS = {}
    with open(os.path.join(AC.SLIDES, AC.files(CARD)[0]), "wb") as f:
        f.write(b"0" * (AC.MAX_BYTES + 1))
    try:
        AC.check({SLUG})
    except SystemExit:
        pass
    else:
        raise AssertionError("accepted a heavy picture")

    # the feed: both formats of a question with their own results; the later card closes the window of the earlier one
    windows, real = [], AV.effect
    AV.effect = lambda cells, day, until: windows.append((day, until)) or "waiting"
    AV.VIDEOS = {SLUG: [{"code": "v00000", "youtube": "abcdefghijk", "date": "2026-12-28"}]}
    q = AV.questions(build.G.ANSWERS, "https://example.com", {SLUG: [OLD, CARD]})["questions"][-1]
    AV.effect = real
    assert q["id"] == SLUG and [c["code"] for c in q["carousels"]] == ["old000", "c1B2c3"] and [v["code"] for v in q["videos"]] == ["v00000"]
    assert sorted(windows) == [("2026-12-20", "2026-12-28"), ("2026-12-28", "2027-01-05"), ("2027-01-05", "9999")]

with tempfile.TemporaryDirectory() as AC.SLIDES:
    assert built({SLUG: [OLD, GONE]}) == off, "a withdrawn carousel left a trace on the site"
print("answer carousels: ok")
