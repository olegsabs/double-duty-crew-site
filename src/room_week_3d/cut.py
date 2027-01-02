"""From the renders to the layers of the site: python3 cut.py <dir of the renders> [check.png]   writes src/static/room-week/.

A layer is everything a thing changes in the empty room, its own pixels and its shadow, as a see-through picture; so any set of
jobs is a stack of layers. With a second argument the stacks of "before" and "after" are saved side by side for the eye."""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

LAYERS = ("curtain", "tvfloor", "tv", "cords", "cover", "bar", "box", "dresser", "anchor", "art0", "art", "boards", "shelves")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "room-week")


def blur(a, kind):
    return np.asarray(Image.fromarray((a.clip(0, 1) * 255).astype("uint8")).filter(kind)).astype("float32") / 255


def main(src, check=None):
    os.makedirs(OUT, exist_ok=True)

    def read(name, mode="RGB"):
        im = Image.open(f"{src}/{name}.png").convert(mode)
        k = im.width / 1200
        return np.asarray(im.crop((0, round(40 * k), im.width, round(1040 * k))).resize((1200, 1000), Image.LANCZOS)).astype("float32") / 255

    E = read("empty")
    Image.fromarray((E * 255).round().astype("uint8")).save(f"{OUT}/empty.webp", quality=84, method=6)
    for n in LAYERS:
        F, M = read(n), read(n + "-mask", "RGBA")[..., 3]
        near = blur(M, ImageFilter.MaxFilter(9)) > 0        # light bounced far away would veil the neighbours
        d = F - E
        need = np.maximum(np.where(d < 0, -d / np.maximum(E, .02), 0), np.where((d > 0) & near[..., None], d / np.maximum(1 - E, .02), 0)).max(2)
        need = np.clip((blur(need, ImageFilter.GaussianBlur(3)) - .035) / .965 * 1.12, 0, 1)
        a = np.maximum(M, need)[..., None]
        C = np.where(a > .004, (F - (1 - a) * E) / np.maximum(a, .004), 0).clip(0, 1)
        C = np.where(M[..., None] > .98, F, C)
        Image.fromarray((np.dstack([C, a]) * 255).round().astype("uint8"), "RGBA").save(f"{OUT}/{n}.webp", quality=82, alpha_quality=88, method=6)
    if check:
        two = Image.new("RGB", (2400, 1000))
        for i, on in enumerate((("tvfloor", "box", "art0", "boards"), ("curtain", "tv", "cover", "bar", "dresser", "anchor", "art", "shelves"))):
            im = Image.open(f"{OUT}/empty.webp").convert("RGBA")
            for n in on:
                im = Image.alpha_composite(im, Image.open(f"{OUT}/{n}.webp").convert("RGBA"))
            two.paste(im.convert("RGB"), (1200 * i, 0))
        two.save(check)


if __name__ == "__main__":
    main(*sys.argv[1:])
