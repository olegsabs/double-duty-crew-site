"""python3 src/test_links.py: the site as it stands passes the link rules, and each broken rule stops the build with words that help."""
import contextlib
import copy
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

LK = build.LK  # the copy the build uses
PAGE, ALONE = "/answers/door-sticks-wont-latch-fix/", "/answers/a-new-page/"
with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
    build.main(out)
    urls = {"/" + os.path.relpath(d, out).replace(os.sep, "/") + "/" for d, _, files in os.walk(out) if "index.html" in files}
good = copy.deepcopy(LK.LINKS)


def broken(change, *said):
    """The links with one change are refused, and the message has these words."""
    LK.LINKS.clear()
    LK.LINKS.update(copy.deepcopy(good))
    change(LK.LINKS)
    try:
        LK.check(build, urls)
    except SystemExit as e:
        for x in said:
            assert x in str(e), f"no «{x}» in:\n{e}"
    else:
        raise AssertionError(f"passed, though it should say {said}")
    finally:
        LK.LINKS.clear()
        LK.LINKS.update(copy.deepcopy(good))


def say(**words):
    return lambda links: links[PAGE][0].update(words)


LK.check(build, urls)
broken(say(en="Read more about sliding doors"), "empty words")
broken(say(ru="Дверь починим за $89, пишите"), "a typed price in ru")
broken(say(uk="Двері"), "characters in uk")
broken(say(es="La puerta " * 12), "characters in es")
broken(lambda links: links[PAGE][0].update(en=links["/tv/how-high-to-mount-tv/"][0]["en"]), "the same words on")
broken(lambda links: links.pop(PAGE), PAGE + ": has no links")

# A new page nobody leads to: refused, with the closest places on the site.
new = copy.deepcopy(next(a for a in build.G.ANSWERS if a["slug"] in PAGE))
new["slug"] = "a-new-page"
build.G.ANSWERS.append(new)
urls |= {p + ALONE for p in build.PREFIX.values()}
broken(lambda links: None, ALONE + ": 0 pages lead to it, 2 are needed", f"a link to {ALONE} fits here", PAGE + ' at "')
build.G.ANSWERS.pop()
print("links: the rules hold")
