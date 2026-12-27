"""python3 vanity_tex.py <bake dir> <out dir> [quality]: wipes the noise off the light, puts the colour back; light / RANGE, sRGB curve, webp."""
import os
import sys

import numpy as np
from PIL import Image

RANGE, GLOW = 2.0, 1.0
SRC, OUT, Q = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 84


def islands(m):
    """A number for every patch of the unwrapped surface: light must not run from one patch into its neighbour."""
    ids = np.where(m, np.arange(1, m.size + 1, dtype=np.int32).reshape(m.shape), 0)
    while True:                                          # the largest number of a patch spreads along rows and columns
        old = ids
        for axis in (0, 1):
            for back in (False, True):
                v = np.flip(ids, axis) if back else ids
                v = v if axis else v.T
                cut = v == 0                              # a running maximum that starts anew after every gap
                run = np.cumsum(cut, axis=1, dtype=np.int64)
                big = np.maximum.accumulate(np.where(cut, 0, v) + run * (m.size + 2), axis=1) - run * (m.size + 2)
                v = np.where(cut, 0, big).astype(np.int32)
                v = v if axis else v.T
                ids = np.flip(v, axis) if back else v
        if np.array_equal(ids, old):
            return ids


def spread(a, m, n=8):
    """Fills the gaps between the patches with the colour of their edges."""
    a, m = np.where(m[..., None], a, 0), m.astype(np.float32)
    for _ in range(n):
        s, k = np.zeros_like(a), np.zeros_like(m)
        for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(a, (y, x), (0, 1))
            k += np.roll(m, (y, x), (0, 1))
        new = (m == 0) & (k > 0)
        a[new] = s[new] / k[new][:, None]
        m[new] = 1
    return a


def smooth(a, r, tone, ids=None):
    """A bilateral filter on the log of the light: shadows' edges stay, grain goes. Empty texels do not take part."""
    lum = np.log(a.mean(2) + 0.004)
    # the guide is itself smoothed a little, or single bright grains would keep themselves
    pad = np.pad(lum, 1, mode="edge")
    guide = sum(pad[1 + y:pad.shape[0] - 1 + y, 1 + x:pad.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9
    full = a.max(2) > 0
    top, low = np.zeros_like(a), np.zeros(lum.shape, np.float32)
    h, w = lum.shape
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y > r * r:
                continue
            s = (slice(max(0, y), h + min(0, y)), slice(max(0, x), w + min(0, x)))
            d = (slice(max(0, -y), h + min(0, -y)), slice(max(0, -x), w + min(0, -x)))
            k = np.exp(-((guide[d] - guide[s]) / tone) ** 2 - (x * x + y * y) / (r * r * 0.7)) * full[s]
            if ids is not None:
                k *= ids[d] == ids[s]
            top[d] += a[s] * k[..., None]
            low[d] += k
    return np.where(low[..., None] > 1e-6, top / np.maximum(low, 1e-6)[..., None], a)


def scaled(a, shape):
    return np.dstack([np.asarray(Image.fromarray(a[..., i]).resize(shape[1::-1], Image.BILINEAR)) for i in range(3)])


def save(a, name, rng):
    a = np.clip(a / rng, 0, 1)
    s = np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)
    q = f"{OUT}/{name}.webp"
    Image.fromarray((s * 255 + 0.5).astype(np.uint8)).save(q, quality=Q, method=6)
    print(name, os.path.getsize(q), "over", (a >= 1).mean().round(4), flush=True)


# name: how wide the grain is wiped, twice (the flutes of the fronts are fine: a narrow brush)
for g, (r1, r2) in [("floor", (5, 3)), ("shell", (5, 3)), ("things", (1, 0)), ("case", (5, 3)), ("inside", (3, 2)), ("front", (3, 2))]:
    f = lambda n: np.load(f"{SRC}/{g}{n}.npy").astype(np.float32)      # noqa: E731
    if g == "things":
        save(smooth(f(""), 1, 0.35), g, RANGE)
        continue
    col, mask = f("_col"), f("_mask").max(2) > 0
    ids = islands(mask)
    solid = mask.repeat(col.shape[0] // mask.shape[0], 0).repeat(col.shape[1] // mask.shape[1], 1)
    solid = solid & (col.max(2) > 0.004)
    mean = col[solid].mean(0)
    col = spread(col, solid, 16)
    col[col.max(2) == 0] = mean
    for part, name, rng in [("_light", g, RANGE)] + ([("_glow", "glow", GLOW)] if g == "case" else []):
        raw = f(part)
        light = spread(smooth(smooth(raw, r1, 0.4, ids), r2, 0.2, ids), mask, 16)
        light[light.max(2) == 0] = light[mask].mean(0)
        a = col * scaled(light, col.shape)
        if name == "glow":                                 # smooth light: a small picture is enough
            a = scaled(a, (1024, 1024) if col.shape[0] > 1024 else col.shape)
        save(a, name, rng)
