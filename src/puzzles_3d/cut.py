"""From the renders to the pictures of the site: src/static/puzzles/.
python3 cut.py <dir of the walls> <dir with five-*.png and sofa.png>

A found mistake is a patch laid over the first picture. Mistakes that touch each other (the screen and its cords, the mirror and
the curtain beside it) have a patch for each and one for both. The patches have soft edges, so no seam shows."""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "puzzles")
W, H = 1800, 1012
# Areas in the coordinates of a 960 x 540 picture.
TV = [(180, 100, 466, 455), (180, 325, 498, 455)]
MIR = [(468, 68, 959, 325), (500, 325, 959, 500)]
CAB = [(0, 90, 172, 505)]
LAY = {"tv": ("tv", TV), "cord": ("cord", TV), "tvcord": ("right", TV), "mir": ("mir", MIR), "rod": ("rod", MIR), "mirrod": ("right", MIR), "cab": ("right", CAB)}


def main(walls, rooms):
    os.makedirs(OUT, exist_ok=True)
    for p in sorted(glob.glob(walls + "/*-*-*.png")):
        Image.open(p).convert("RGB").save(f"{OUT}/{os.path.basename(p)[:-4]}.webp", quality=80, method=6)
    pic = lambda n: Image.open(f"{rooms}/five-{n}.png").convert("RGB").resize((W, H), Image.LANCZOS)  # noqa: E731
    base = pic("wrong")
    base.save(f"{OUT}/five-wrong.webp", quality=84, method=6)
    for name, (src, areas) in LAY.items():
        m = Image.new("L", (W + 80, H + 80), 0)  # with a margin, so a patch at the picture's own edge stays whole there
        d = ImageDraw.Draw(m)
        for x0, y0, x1, y1 in areas:
            k = W / 960
            d.rectangle([40 + x0 * k if x0 else 0, 40 + y0 * k, 40 + x1 * k if x1 < 959 else W + 80, 40 + y1 * k], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(12 if name == "cab" else 5)).crop((40, 40, 40 + W, 40 + H))
        im = pic(src)
        im.putalpha(m)
        im.save(f"{OUT}/five-{name}.webp", quality=84, method=6)
    pic("right").save(f"{OUT}/five-right.webp", quality=84, method=6)  # the whole room, once everything is found
    sofa = Image.open(f"{rooms}/sofa.png").convert("RGB")
    sofa.save(f"{OUT}/sofa.webp", quality=84, method=6)
    # The cards of the hub and of the shared picture, 4 to 3.
    card = lambda im, n: im.resize((1080, 810), Image.LANCZOS).save(f"{OUT}/card-{n}.webp", quality=82, method=6)  # noqa: E731
    row = Image.new("RGB", (1080, 810), "#f6f2ea")
    for i, k in enumerate(("concrete", "wood", "steel")):  # three cut edges side by side, the backdrop drawn out above and below
        w = Image.open(f"{walls}/{k}-ask-10.png").convert("RGB")
        n = w.width
        w = w.crop((round(n * .22), 0, round(n * .88), n))
        w = w.resize((356, round(356 / .66)), Image.LANCZOS)
        top = (810 - w.height) // 2
        x = i * 362
        row.paste(w.crop((0, 0, 356, 1)).resize((356, top)), (x, 0))
        row.paste(w.crop((0, w.height - 1, 356, w.height)).resize((356, 810 - top - w.height)), (x, top + w.height))
        row.paste(w, (x, top))
    card(row, "tv")
    b = pic("wrong")
    card(b.crop((330, 60, 330 + 1200, 960)), "five")
    card(sofa, "sofa")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
