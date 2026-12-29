"""Cuts the rendered pieces into the pictures of the request form: python cut.py OUT NAME=FILE.png ...
Small 400x340 for the tiles, large 1000x850 for the wide screen. The shadow fades out before the picture's edge."""
import sys
import numpy as np
from PIL import Image

W, H = 400, 340
out = sys.argv[1]
for pair in sys.argv[2:]:
    name, f = pair.split("=")
    im = Image.open(f).convert("RGBA")
    a = np.asarray(im)[..., 3]
    rows, cols = np.where((a > 250).any(1))[0], np.where((a > 250).any(0))[0]   # the object itself, without its shadow
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    k = max((x1 - x0) / (W * .86), (y1 - y0) / (H * .84))
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2 + 6 * k, W * k, H * k
    box = [round(v) for v in (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)]
    cut = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    cut.paste(im, (-box[0], -box[1]))
    # where the render itself ended, the shadow must not show a straight edge
    A = np.asarray(cut).copy()
    solid = A[..., 3] > 250
    def ramp(n, lo, hi):
        q = np.arange(n, dtype=float)
        v = np.clip(np.minimum(q - lo, hi - 1 - q) / (n * .07), 0, 1)
        return v * v * (3 - 2 * v)
    fade = np.minimum.outer(ramp(A.shape[0], max(0, -box[1]), min(A.shape[0], im.height - box[1])), ramp(A.shape[1], max(0, -box[0]), min(A.shape[1], im.width - box[0])))
    A[..., 3] = np.where(solid, A[..., 3], A[..., 3] * fade)
    cut = Image.fromarray(A)
    cut.resize((W, H), Image.LANCZOS).save(f"{out}/{name}-1.webp", quality=80, method=6)
    cut.resize((1000, 850), Image.LANCZOS).save(f"{out}/{name}-1-l.webp", quality=76, method=6)
