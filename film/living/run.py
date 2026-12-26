"""The render loop every service scene shares. main(Scene, tag) reads: <out> <frames> [w h spp] [gpu] [redo] [jpg]"""
import json
import os
import sys
import time

import bpy


def frames(s):
    if s.startswith("@"):                                # a plan: every 4th frame, the other whole ones, the in-betweens
        ts = json.load(open(s[1:]))["times"]
        whole = [t for t in ts if t == int(t)]
        return [t for t in whole if t % 4 == 0] + [t for t in whole if t % 4] + [t for t in ts if t != int(t)]
    if ":" in s:
        a, b, c = (int(v) for v in s.split(":"))
        return list(range(a, b, c))
    return [float(v) for v in s.split(",")]


def main(Scene, tag):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out, fr = argv[:2]
    w, h, spp = (int(v) for v in (argv[2:5] or (960, 540, 32)))
    t = time.time()
    S = Scene(gpu="gpu" in argv)
    print(f"[{tag}] built {time.time() - t:.1f}s", flush=True)
    sc = S.sc
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, spp
    os.makedirs(out, exist_ok=True)
    ext, tail = (".jpg", b"\xff\xd9") if "jpg" in argv else (".png", b"IEND\xaeB`\x82")
    if ext == ".jpg":
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 97
    for f in frames(fr):
        p = os.path.join(out, f"{int(f):04d}" + (f"_{round(f % 1 * 1000):03d}" if f % 1 else "") + ext)
        if "redo" not in argv and os.path.exists(p) and open(p, "rb").read().endswith(tail):
            continue
        t = time.time()
        S.pose(f)
        part = p[:-4] + ".part" + ext
        sc.render.filepath = part
        bpy.ops.render.render(write_still=True)
        os.replace(part, p)
        print(f"[{tag}] f{f:g} {time.time() - t:.1f}s", flush=True)
