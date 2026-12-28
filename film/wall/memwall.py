"""The memory wall film: old nail holes are filled and painted over, a laser level draws its line, two screws go in, a large oak frame closes on the wall, a tape reads its width,
nine more frames land in pairs, the lens looks along the wall, then the whole room.
python3 memwall.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see ../living/roombase.py, main

Millimetres; x right, y into the wall (its face is y = 0), z up. One take, 24 frames a second.
Sizes of the frames and their places are the page's own (src/memory_wall.py). What is not confirmed by a real order yet is
one constant each, below. DD_GLAZE=0 renders the frames without their acrylic."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.environ.get("DD_ROOMS") or os.path.join(HERE, "..", "living")]
import roombase as B  # sets the search paths
from roombase import MM, LV, T, Matrix, Vector, at, bx, cyl, geo, materials, planb, room, rotz, studio
import bmesh
import bpy
from mathutils import Euler

import common
from house import pillow
from physics import FPS, G, Run

TEX = os.path.join(HERE, "tex")
IN = 25.4
GLAZE = os.environ.get("DD_GLAZE", "1") != "0"               # acrylic in the frames: NOT confirmed
DEPTH = 32.0                                                 # frame, front to back: NOT confirmed
MAT_T = 1.4                                                  # mat board: NOT confirmed
FACE = 0.875 * IN                                            # the oak seen from the front
SIZE = {"S": (13.75, 15.75), "M": (16.75, 19.75), "L": (21.75, 25.75)}
PRINT = {"S": (8, 10), "M": (11, 14), "L": (16, 20)}
GAP = 2.2
COLS = ["MM", "Lm", "mL", "Lm", "MM"]                        # "Mixed", ten frames; a small letter lies on its side
ZC = 1520.0                                                  # middle of the group over the floor
HOOK = 6.0                                                   # a frame hangs itself on by coming down this far
STOP = 90.0                                                  # and waits this far off the wall before it goes in
PROUD = 4.0                                                  # the screw's head stands this far off the wall
PITCH, TURNS = 3.2, 2.5
OFF = 186                                                    # the wall is made ready first; every other time below counts from here


def layout():
    """[(name, letter, x, z, w, h)] with x, z the middle of each frame, column by column, top to bottom: the page's boxes()."""
    def size(k):
        w, h = SIZE[k.upper()]
        return (w, h) if k.isupper() else (h, w)
    tall = max(sum(size(k)[1] for k in c) + GAP * (len(c) - 1) for c in COLS)
    wide = sum(max(size(k)[0] for k in c) for c in COLS) + GAP * (len(COLS) - 1)
    out, x = [], 0.0
    for c in COLS:
        w = max(size(k)[0] for k in c)
        y = (tall - sum(size(k)[1] for k in c) - GAP * (len(c) - 1)) / 2
        for k in c:
            fw, fh = size(k)
            out.append((f"F{len(out)}", k, (x + w / 2 - wide / 2) * IN, ZC + (tall / 2 - y - fh / 2) * IN, fw * IN, fh * IN))
            y += fh + GAP
        x += w + GAP
    return out, wide * IN, tall * IN


FR, WIDE, TALLW = layout()
HERO = 2                                                     # column 2, upper: large, upright
HX, HZ, HW, HH = FR[HERO][2:]
HL, HR, HT = HX - HW / 2, HX + HW / 2, HZ + HH / 2           # its left, right and top edge
TOP = ZC + TALLW / 2                                         # the laser's height: the tops of columns 2, 3 and 4

# ------------------------------------------------------------------ motion
SEAT = {HERO: 136, 3: 326, 4: 340, 5: 343, 0: 354, 1: 357, 6: 368, 7: 371, 8: 382, 9: 385}


def drive(t0, n):
    return Run((t0, 0), (t0 + 5, 1.0), (t0 + n - 12, 1.0), (t0 + n - 4, 0.4), (t0 + n, 0.12), dist=TURNS * 360.0)


R = dict(SC_L=drive(1, 40), SC_R=drive(4, 40))
for _i, _t in SEAT.items():
    R[f"in{_i}"] = Run((_t - 26, 0), (_t - 20, 1.0), (_t - 17, 0.9), (_t - 11, 0), dist=STOP)
    R[f"dn{_i}"] = Run((_t - 8, 0), (_t - 5, 1.0), (_t - 2, 0.7), (_t, 0.3), dist=HOOK)
    a = _t - (90 if _i == HERO else 82)
    b = _t - 30
    n = b - a
    # which way it comes from the room: the outer columns from their own side, the middle from straight ahead
    d = {HERO: (0, 1000), 3: (0, 1500), 4: (0, 2300), 5: (0, 2300), 0: (-1500, 1500), 1: (-1500, 1500), 6: (1300, 1700), 7: (1300, 1700), 8: (700, 2300), 9: (700, 2300)}[_i]
    R[f"fly{_i}"] = Run((a, 0), (a + n * 0.3, 1.0), (a + n * 0.58, 1.0), (b, 0), dist=math.hypot(*d))
    R[f"fly{_i}"].dir = (d[0] / math.hypot(*d), -d[1] / math.hypot(*d))
R["tp_fly"] = Run((146, 0), (157, 1.0), (166, 1.0), (182, 0), dist=420.0)
R["tp_dn"] = Run((184, 0), (187, 1.0), (191, 0.4), dist=12.0)
CASE0, CASE1 = 6.0, 21.75 * IN + 26.0                        # the case's mouth from the hook: closed, drawn out past the corner
R["tp_run"] = Run((206, 0), (216, 1.0), (232, 1.0), (246, 0), dist=CASE1 - CASE0)
R["tp_up"] = Run((264, 0), (272, 1.0), (290, 1.0), dist=900.0)
LASER_OFF = 424
TAPE_GONE = 289
END = 490 + OFF

# making the wall ready, in frames of the whole film: a knife fills two old holes, a small roller paints over, the laser comes on
PX, PZ = HX + 40, TOP - 150                                  # the middle of the place
X0, X1 = -200.0, 190.0                                       # the filler's ends, from there
HOLES = ((-95.0, 13.0, 1.0), (62.0, -16.0, 1.25))
ROLL_R, ROLL_L = 24.0, 124.0
R["kn_fly"] = Run((-20, 0), (-10, 1.0), (24, 1.0), (34, 0), dist=560.0 * 44 / 15.5)      # already on its way when the film starts: its shadow slides in, too
R["kn_run"] = Run((35, 0), (42, 1.0), (52, 1.0), (62, 0), dist=X1 - X0)
R["kn_out"] = Run((63, 0), (74, 1.0), (84, 1.0), dist=650.0)
R["ro_fly"] = Run((48, 0), (57, 1.0), (62, 1.0), (74, 0), dist=560.0)
R["ro_run"] = Run((75, 0), (82, 1.0), (94, 1.0), (102, 0), dist=X1 - X0 + 40)
R["ro_out"] = Run((103, 0), (114, 1.0), (124, 1.0), dist=700.0)
LASER_ON = 138
R["sc_fly"] = Run((-15, 0), (-10, 1.0), (-6, 1.0), (0, 0), dist=260.0)
LEVEL = (-640.0, -1250.0)                                    # where the tripod stands
LEVEL_GONE = OFF + 12                                        # taken away while only the screws are in the picture
ROOM_IN = {i: OFF - 5 + i % 4 for i in range(10)}            # the frames and the tape come into the room a few at a time, unseen, while the lens dives to the screw:
TAPE_IN = OFF - 3                                            # they take some light off the wall, and all at once that shows
SCREWS_IN = {i: OFF + (195 if i == 4 else -14) for i in range(10)}      # the other frames' screws: in from here, each pair while it is out of the picture


def check_motion():
    for k in ("SC_L", "SC_R"):
        assert R[k].peak() < 38, (k, R[k].peak())             # a cross repeats every 90 degrees: under 45 it cannot seem to turn back
    for k, r in R.items():
        if k.startswith("SC") or k in ("tp_up", "kn_out", "ro_out"):
            continue
        assert r.accel() < 0.45 * G, f"{k} {r.accel() / G:.2f}"
        if k.startswith("dn"):
            assert (r.t1 - r.t0) / FPS > (2 * r.dist / G) ** 0.5 and r.hit() < 40, k
    return True


# ------------------------------------------------------------------ camera: az + = the lens on the left
KP = dict(at=room(PX + 10, 0, PZ - 6), az=33.0, el=4.0, w=0.60, lens=60, fstop=11)
KL = dict(at=room(-500, 0, 1955), az=20.0, el=1.0, w=2.0, lens=40, fstop=16)
K1 = dict(at=room(HL + 72, -7, HT - 37), az=81.0, el=4.0, w=0.090, lens=90, fstop=18)
K3 = dict(at=room(HL + 20, -58, HT - 62), az=79.0, el=4.0, w=0.44, lens=70, fstop=16)
K5 = dict(at=room(HL + 70, -30, HT - 26), az=30.0, el=7.0, w=0.30, lens=90, fstop=11)
K6 = dict(at=room(HR - 62, -30, HT - 26), az=24.0, el=7.0, w=0.34, lens=90, fstop=11)
K7 = dict(at=room(0, 0, 1500), az=12.0, el=3.0, w=3.40, lens=35, fstop=8)
K8 = dict(at=room(60, -16, 1790), az=76.0, el=5.0, w=1.65, lens=50, fstop=16)
K9 = dict(at=room(60, 0, 1275), az=7.0, el=2.0, w=4.60, lens=35, fstop=8)


def image_uv(name, path, rough=0.4, **k):
    m, g, b = materials._new(name)
    im = bpy.data.images.load(path)
    t = g.add("ShaderNodeTexImage", {"image": im, "extension": "EXTEND"}, Vector=g.add("ShaderNodeUVMap", {"uv_map": "UV"}).outputs[0])
    g.set(b, "Base Color", t.outputs[0])
    g.set(b, "Roughness", rough)
    materials._made[name] = m
    return m, g, b, t


def oak(name):
    """White oak from a scan; u runs along the grain, v round the stick, in metres. Fibres and open pores are added on top."""
    m, g, b = materials._new(name)
    u, v, _w = g.sep(g.add("ShaderNodeUVMap", {"uv_map": "UV"}).outputs[0])
    img = bpy.data.images.load(os.path.join(TEX, "oak.jpg"))
    t = g.add("ShaderNodeTexImage", {"image": img, "extension": "MIRROR"}, Vector=g.comb(g.math("DIVIDE", u, 1.0), g.math("DIVIDE", v, 0.429), 0.0)).outputs[0]
    at_ = lambda a, c: g.comb(g.math("MULTIPLY", u, a), g.math("MULTIPLY", v, c), 0.0)      # noqa: E731
    fibre = g.noise(at_(28.0, 2600.0), 1.0, 3.0, 0.6)
    broad = g.noise(at_(3.0, 190.0), 1.0, 2.0, 0.5)
    pore = g.math("MULTIPLY", g.maprange(g.noise(at_(130.0, 3600.0), 1.0, 1.0, 0.5), 0.62, 0.72, 0.0, 1.0, smooth=True), g.maprange(broad, 0.40, 0.60, 0.25, 1.0))
    fleck = g.maprange(g.noise(at_(70.0, 420.0), 1.0, 1.0, 0.5), 0.70, 0.80, 0.0, 0.35, smooth=True)       # the silver grain of a rift cut
    c = g.mul(t, g.maprange(g.math("ADD", g.math("MULTIPLY", fibre, 0.6), g.math("MULTIPLY", broad, 0.4)), 0.3, 0.7, 0.82, 1.14))
    c = g.mix(fleck, c, (0.62, 0.47, 0.31, 1))
    c = g.mix(g.math("MULTIPLY", pore, 0.62), c, (0.17, 0.095, 0.045, 1))
    g.set(b, "Base Color", c)
    g.set(b, "Roughness", g.maprange(fibre, 0.3, 0.7, 0.42, 0.58))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.55, Distance=0.00012, Height=g.math("SUBTRACT", g.math("MULTIPLY", fibre, 0.35), pore)).outputs[0])
    materials._made[name] = m


def matboard(name, col, rough=0.95):
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    n = g.noise(p, 1500.0, 4.0, 0.65)
    g.set(b, "Base Color", g.mix(n, (*[c * 0.96 for c in col], 1), (*col, 1)))
    g.set(b, "Roughness", rough)
    g.set(b, "Specular IOR Level", 0.25)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.5, Distance=0.00010, Height=n).outputs[0])
    materials._made[name] = m


def acrylic(name):
    """One thin sheet: clear, with the window faintly in it. No refraction, so the sun still falls on the mat."""
    m, g, b = materials._new(name)
    t = m.node_tree
    out = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
    mix = g.add("ShaderNodeMixShader")
    geom = g.add("ShaderNodeNewGeometry")                     # Schlick on both sides: the Fresnel node takes the back for the inside of a block and stops the sun
    c = g.math("ABSOLUTE", g.vmath("DOT_PRODUCT", geom.outputs["Incoming"], geom.outputs["Normal"]))
    t.links.new(g.math("ADD", 0.075, g.math("MULTIPLY", 0.925, g.math("POWER", g.math("SUBTRACT", 1.0, c), 5.0))), mix.inputs[0])
    t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    t.links.new(g.add("ShaderNodeBsdfGlossy", Roughness=0.02).outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    materials._made[name] = m


def glowline(name):
    m, g, b = materials._new(name)
    g.set(b, "Base Color", (0, 0, 0, 1))
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])[2]
    core = g.maprange(g.math("ABSOLUTE", z), 0.0, 0.0014, 1.0, 0.0, smooth=True)           # a bright thread with soft sides
    grain = g.maprange(g.noise(g.add("ShaderNodeTexCoord").outputs["Object"], 900.0, 2.0, 0.6), 0.3, 0.7, 0.75, 1.2)
    g.set(b, "Emission Color", (0.05, 1.0, 0.16, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", g.math("MULTIPLY", on, 2.6), grain))
    g.set(b, "Alpha", g.math("MULTIPLY", g.math("POWER", core, 1.6), on))
    materials._made[name] = m


def quad(bm, uv, pts, uvs, mi=0):
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.material_index = mi
    for loop, q in zip(f.loops, uvs):
        loop[uv].uv = q
    return f


def sticks(w, h, seed):
    """Four mitred lengths of one oak moulding: the face, a softened outer edge, the lip over the mat, a rabbet behind it."""
    D, a = DEPTH, FACE
    prof = [(0.0, -0.4), (0.0, -D + 1.6), (0.35, -D + 0.7), (0.9, -D + 0.2), (1.8, -D), (a - 1.0, -D), (a - 0.35, -D + 0.3), (a, -D + 1.0), (a, -D + 6.0), (a - 6.5, -D + 6.0), (a - 6.5, -0.4)]
    rnd = __import__("random").Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UV")
    run = [0.0]
    for p, q in zip(prof, prof[1:] + prof[:1]):
        run.append(run[-1] + math.dist(p, q))
    for L, H, turn in ((w, h, 0), (h, w, 90), (w, h, 180), (h, w, 270)):
        M = Matrix.Rotation(math.radians(-turn), 4, "Y")
        u0, v0 = rnd.uniform(0, 3), rnd.uniform(0, 2)
        ends = []
        for s in (-1, 1):                                    # cut at 45 degrees; the joint is a hairline, not nothing
            ends.append([bm.verts.new(M @ Vector((s * (L / 2 - p - 0.05), y, H / 2 - p))) for p, y in prof])
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((ends[0][i], ends[1][i], ends[1][j], ends[0][j]))
            for loop, (x, v) in zip(f.loops, ((-L / 2 + prof[i][0], run[i]), (L / 2 - prof[i][0], run[i]), (L / 2 - prof[j][0], run[i + 1]), (-L / 2 + prof[j][0], run[i + 1]))):
                loop[uv].uv = (u0 + (x + L) * MM, v0 + v * MM)
        for e in ends:
            bm.faces.new(e)
    return bm


class Wall(B.Base):
    NAME = "wall"
    XL, XR, YB, HT = -3000.0, 2700.0, -5300.0, 2750.0
    WIN = (-2130.0, -505.0, 850.0, 2560.0)
    DOOR = (900.0, 1800.0, 2080.0)
    SUN = Vector((0.9305, 0.3387, -0.139)).normalized()
    WALL = (0.56, 0.51, 0.435)
    WINLIGHT, BACKLIGHT, SUNLIGHT = 22.0, 19.0, 12.0
    END = END
    SUNSET = (END + 100, END + 200)                          # the day does not end in this film
    KEYS = ([dict(KP, f=0, w=0.63), dict(KP, f=98)] + planb._move(104, KP, 134, KL, 1) + planb._move(150, KL, OFF, K1, 2) + [dict(k, f=k["f"] + OFF) for k in planb._move(44, K1, 90, K3, 1) + planb._move(142, K3, 186, K5, 1) + planb._move(206, K5, 246, K6, 1)
            + planb._move(262, K6, 314, K7, 2) + planb._move(390, K7, 416, K8, 0) + planb._move(430, K8, 476, K9, 1) + [dict(K9, w=4.56, f=490)]])
    TALL = ([0, 104, 134, 150] + [t + OFF for t in (0, 44, 90, 142, 186, 206, 246, 262, 314, 390, 416, 430, 476, 490)], [0.62, 0.62, 0.80, 0.80] + [0.50, 0.50, 0.50, 0.50, 0.60, 0.60, 0.60, 0.60, 0.88, 0.88, 0.60, 0.60, 0.68, 0.68])

    def group(self, name, obs):
        e = bpy.data.objects.new(name, None)
        self.col.objects.link(e)
        for o in obs:
            o.parent = e
        return e

    def mesh(self, name, bm, mats, smooth=35.0):
        me = geo.finish(bm, name, smooth_angle=smooth)
        for k in mats:
            me.materials.append(materials._made[k])
        o = bpy.data.objects.new(name, me)
        self.col.objects.link(o)
        return o

    # -------------------------------------------------- what is in the room
    def build(self):
        H, O = self.H, self.H.ob
        oak("oakf")
        matboard("mat", (0.80, 0.785, 0.75))
        matboard("core", (0.88, 0.875, 0.86), 0.8)
        acrylic("acryl")
        glowline("laser")
        materials.simple("kraft", (0.60, 0.50, 0.38), 0.9, bump=0.4, bump_scale=900.0)
        materials.simple("steelp", (0.58, 0.57, 0.54), 0.28, metallic=1.0, rough_var=0.0)
        materials.simple("zinc", (0.62, 0.60, 0.55), 0.24, metallic=1.0, rough_var=0.04)
        materials.simple("tpblack", (0.018, 0.018, 0.020), 0.55, bump=0.6, bump_scale=1600.0)
        materials.simple("tpyellow", (0.74, 0.37, 0.006), 0.36, coat=0.15)
        LV.woven("rugb", (0.42, 0.36, 0.28), (0.58, 0.51, 0.41), 150.0, 0.0060, 0.2)
        LV.woven("sofaw", (0.40, 0.35, 0.28), (0.56, 0.50, 0.41), 800.0)
        LV.woven("rustw", (0.30, 0.12, 0.07), (0.44, 0.20, 0.12), 800.0)
        LV.linen_shade("lshade")
        LV.speckled("speck")
        materials.wood("oak_x", "xyz", "x", {**materials.BIRCH, "seed": 5.0, "dark": (0.20, 0.115, 0.055), "mid": (0.36, 0.235, 0.125), "light": (0.47, 0.33, 0.19)})
        self.frames = [self.frame(i) for i in range(len(FR))]
        self.screws()
        self.tape()
        o = O("LASER", [(geo.box((self.XL + 5, -0.45, -2.2), (self.XR - 5, -0.35, 2.2)), 0)], ["laser"], (0, 0, TOP + 3.0), smooth=0)
        o.visible_shadow = False
        self.laser = o
        self.prepare()
        self.things()

    def frame(self, i):
        name, k, x, z, w, h = FR[i]
        pw, ph = PRINT[k.upper()]
        pw, ph = ((pw, ph) if k.isupper() else (ph, pw))
        pw, ph = pw * IN, ph * IN
        D = DEPTH
        obs = [self.mesh(name + "_OAK", sticks(w, h, 31 + i * 7), ["oakf"])]
        # the mat: its face, then the cut edge at 45 degrees with the white core in it
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UV")
        y0, y1 = -D + 8.2, -D + 8.2 + MAT_T
        R0, R1, R2 = (w / 2 - FACE + 5, h / 2 - FACE + 5), (pw / 2 + MAT_T, ph / 2 + MAT_T), (pw / 2, ph / 2)
        ring = lambda r, y: [(-r[0], y, -r[1]), (r[0], y, -r[1]), (r[0], y, r[1]), (-r[0], y, r[1])]                     # noqa: E731
        for a, b, mi in ((ring(R0, y0), ring(R1, y0), 0), (ring(R1, y0), ring(R2, y1), 1)):
            for j in range(4):
                n = (j + 1) % 4
                quad(bm, uv, (a[j], a[n], b[n], b[j]), ((0, 0),) * 4, mi)
        obs.append(self.mesh(name + "_MAT", bm, ["mat", "core"], 0))
        # the print, cropped the way the page crops it (middle, a little above the centre)
        path = os.path.join(TEX, "hero.jpg" if i == HERO else f"p{i + 1}.jpg")
        _m, g, b, t = image_uv("ph" + name, path, 0.42)
        iw, ih = t.image.size
        ka = (pw / ph) / (iw / ih)
        cu, cv = (min(1, ka), min(1, 1 / ka))
        u0, v0 = (1 - cu) * 0.5, (1 - cv) * (1 - 0.28)
        g.set(b, "Specular IOR Level", 0.35)
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.25, Distance=0.00005, Height=g.noise(g.add("ShaderNodeTexCoord").outputs["Object"], 2600.0, 2.0, 0.5)).outputs[0])
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UV")
        e = 4.0
        pts = [(-pw / 2 - e, -ph / 2 - e), (pw / 2 + e, -ph / 2 - e), (pw / 2 + e, ph / 2 + e), (-pw / 2 - e, ph / 2 + e)]
        quad(bm, uv, [(a, y1 + 0.1, c) for a, c in pts], [(u0 + (a / pw + 0.5) * cu, v0 + (c / ph + 0.5) * cv) for a, c in pts])
        obs.append(self.mesh(name + "_PRINT", bm, ["ph" + name], 0))
        if GLAZE:
            bm = bmesh.new()
            uv = bm.loops.layers.uv.new("UV")
            quad(bm, uv, ring(R0, -D + 6.9), ((0, 0),) * 4)
            obs.append(self.mesh(name + "_GLZ", bm, ["acryl"], 0))
        # behind: a board and the steel rail with two keyholes that finds the screws
        bk = [(geo.box((-R0[0], y1 + 0.5, -R0[1]), (R0[0], y1 + 3.5, R0[1])), 0)]
        cut = []
        zs = h / 2 - 40
        for s in (-1, 1):
            xs = s * (w / 2 - 60)
            q = geo.cylinder(5.6, -3, 3, 40)
            geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
            cut += [geo.temp_object(T._moved(q, (xs, -0.9, zs - HOOK)), "k"), geo.temp_object(geo.box((xs - 2.6, -4, zs - HOOK), (xs + 2.6, 2, zs + 2.4)), "k")]
        rail = geo.boolean_diff(geo.temp_object(geo.box((-w / 2 + FACE - 5, -1.35, zs - 19), (w / 2 - FACE + 5, -0.55, zs + 12)), "rail"), cut)
        obs += [self.H.ob(name + "_BACK", bk, ["kraft"], smooth=0), self.H.ob(name + "_RAIL", [(rail, 0)], ["steelp"], smooth=0)]
        return self.group(name, obs)

    def screw(self):
        """A pan-head wood screw, its axis z, the head's top at 0."""
        n = 48
        head = geo.lathe([(0, 0), (1.6, -0.02), (3.0, -0.28), (3.9, -0.9), (4.25, -1.7), (4.3, -2.35), (4.1, -2.6), (0, -2.6)], n)
        head = geo.boolean_diff(geo.temp_object(head, "head"), geo.pozi_cutters(0.0, 2.1, 1.7, 1.0, ticks=False))
        return [(head, 0), (geo.cylinder(1.35, -24, -2.5, 32), 0), (geo.thread(1.35, 2.05, PITCH, -2.7, 21.0, n_theta=36), 0)]

    def screws(self):
        """Two per frame, 60 mm in from its sides and 40 under its top. The hero's two are driven in the film."""
        X = Matrix.Rotation(math.radians(90), 4, "X")
        self.hung, self.turns, self.pairs = {}, {}, {}
        for i, (_n, _k, x, z, w, h) in enumerate(FR):
            rest = []
            for s, side in ((-1, "SC_L"), (1, "SC_R")):
                p = (x + s * (w / 2 - 60), 0, z + h / 2 - 40)
                if i == HERO:
                    o = self.H.ob(side, self.screw(), ["zinc"], smooth=40)
                    o["home"] = p
                    self.hung[side] = o
                else:
                    for bm, m in self.screw():
                        geo.transform(bm, X @ Matrix.Rotation(math.radians((i * 37 + s * 20) % 90), 4, "Z"))
                        rest.append((T._moved(bm, (p[0], -PROUD, p[2])), m))
            if rest:
                self.pairs[i] = self.H.ob(f"SCREWS{i}", rest, ["zinc"], smooth=40)

    def tape(self):
        """Hook, blade, case. The blade is whole from the start; what is still inside the case is not drawn (object property "out")."""
        L, W = 25 * IN, 19.0
        _m, g, b, t = image_uv("blade", os.path.join(TEX, "tape.png"), 0.30)
        g.set(b, "Coat Weight", 0.4)
        x = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])[0]
        out = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "out"}).outputs["Fac"]
        g.set(b, "Alpha", g.math("LESS_THAN", x, out))
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UV")
        n = 10
        for i in range(n):                                   # a blade is a shallow trough, hollow side to the reader
            v0, v1 = i / n, (i + 1) / n
            y = lambda v: 2.6 * (1 - (2 * v - 1) ** 2)                                                                    # noqa: E731
            quad(bm, uv, ((0, y(v0), v0 * W), (L, y(v0), v0 * W), (L, y(v1), v1 * W), (0, y(v1), v1 * W)), ((0, v0), (1, v0), (1, v1), (0, v1)))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        self.blade = self.mesh("TP_BLADE", bm, ["blade"], 80)
        hook = [(bx((-1.3, -0.6, -7.0), (-0.1, 4.0, W - 0.5), 0.4, 2), 0), (bx((-0.6, -1.0, 1.5), (15, -0.1, W - 1.5), 0.4, 2), 0)] + [(T._moved(self._rivet(), (xr, -1.0, zr)), 0) for xr, zr in ((4, 5.5), (4, 13.5), (11, 9.5))]
        self.hook = self.H.ob("TP_HOOK", hook, ["steelp"], smooth=40)
        # the case lies on its side, because the blade stands on its edge
        case = [(bx((0, -34, 0.6), (68, 26, 33), 9, 5), 0), (bx((-3.5, -3.5, 0.8), (4, 6.0, 21.5), 1.2, 3), 1), (bx((6, -34.8, 10), (62, -30, 24), 2.0, 3), 1)]
        for r, z0, z1, m in ((22, 32, 34.2, 1), (15, 33, 35.0, 0)):
            case.append((T._moved(geo.lathe([(0, z0), (r, z0), (r, z1 - 0.6), (r - 0.6, z1), (0, z1)], 64), (34, -4, 0)), m))
        self.case = self.H.ob("TP_CASE", case, ["tpyellow", "tpblack"], smooth=50)
        self.tp = self.group("TAPE", [self.blade, self.hook, self.case])

    @staticmethod
    def _rivet():
        q = geo.lathe([(0, 0), (1.6, 0), (1.5, 0.5), (0.8, 0.9), (0, 1.0)], 24)
        geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
        return q

    def decal(self, name, mat, y, w, h):
        """A thin film on the wall round the place that is made ready; its material says where it shows."""
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UV")
        quad(bm, uv, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], ((0, 0),) * 4)
        o = self.mesh(name, bm, [mat], 0)
        o.location = Vector((PX, y, PZ)) * MM
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False      # or the clear part shows as a darker sheet
        return o

    def prepare(self):
        """Two old nail holes, the filler, the fresh paint; a putty knife, a small roller, a laser level on its tripod."""
        def start(name):
            m, g, b = materials._new(name)
            materials._made[name] = m
            p = g.add("ShaderNodeTexCoord").outputs["Object"]
            x, _y, z = g.sep(p)
            return g, b, p, x, z, lambda k: g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": k}).outputs["Fac"]
        g, b, p, x, z, at_ = start("holes")
        rough = g.noise(p, 260.0, 4.0, 0.7)
        near = None
        for hx, hz, k in HOLES:
            d = g.math("SQRT", g.math("ADD", g.math("POWER", g.math("SUBTRACT", x, hx * MM), 2.0), g.math("POWER", g.math("SUBTRACT", z, hz * MM), 2.0)))
            d = g.math("DIVIDE", d, k)
            near = d if near is None else g.math("MINIMUM", near, d)
        d = g.math("ADD", near, g.math("MULTIPLY", g.math("SUBTRACT", rough, 0.5), 0.011))
        g.set(b, "Base Color", g.mix(g.maprange(near, 0.0026, 0.0034, 0.0, 1.0), (0.012, 0.010, 0.008, 1), (0.74, 0.72, 0.68, 1)))
        g.set(b, "Roughness", 0.95)
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=1.0, Distance=0.0012, Height=g.math("ADD", g.maprange(d, 0.002, 0.0095, 0.0, 1.0, smooth=True), g.math("MULTIPLY", rough, 0.4))).outputs[0])
        g.set(b, "Alpha", g.math("MULTIPLY", g.math("LESS_THAN", d, 0.0095), g.math("GREATER_THAN", x, at_("knife"))))

        g, b, p, x, z, at_ = start("filler")
        q = g.comb(g.math("MULTIPLY", x, 9.0), 0.0, g.math("MULTIPLY", z, 420.0))            # drawn out along the knife's way
        drag = g.noise(q, 1.0, 3.0, 0.6)
        edge = g.maprange(g.math("ADD", g.math("ABSOLUTE", z), g.math("MULTIPLY", g.math("SUBTRACT", drag, 0.5), 0.016)), 0.038, 0.047, 1.0, 0.0, smooth=True)
        end = g.maprange(g.math("ADD", x, g.math("MULTIPLY", g.math("SUBTRACT", drag, 0.5), 0.05)), X0 * MM, (X0 + 34) * MM, 0.0, 1.0, smooth=True)
        g.set(b, "Base Color", (0.82, 0.81, 0.78, 1))
        g.set(b, "Roughness", 0.7)
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.6, Distance=0.0003, Height=drag).outputs[0])
        g.set(b, "Alpha", g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", edge, end), g.maprange(drag, 0.25, 0.6, 0.72, 1.0)),
                                 g.math("MULTIPLY", g.math("LESS_THAN", x, at_("knife")), g.math("GREATER_THAN", x, at_("roller")))))

        g, b, p, x, z, at_ = start("wet")                     # the wall's own colour, still wet: a little darker, with a sheen that dries off
        n = g.noise(p, 900.0, 3.0, 0.6)
        soft = g.maprange(g.math("ADD", g.math("ABSOLUTE", z), g.math("MULTIPLY", g.math("SUBTRACT", n, 0.5), 0.008)), 0.057, 0.063, 1.0, 0.0, smooth=True)
        g.set(b, "Base Color", (*[c * 0.62 for c in self.WALL], 1))
        g.set(b, "Roughness", 0.30)
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.5, Distance=0.0004, Height=n).outputs[0])
        g.set(b, "Alpha", g.math("MULTIPLY", g.math("MULTIPLY", soft, at_("wet")), g.math("MULTIPLY", g.math("LESS_THAN", x, at_("roller")), g.maprange(g.math("ADD", x, g.math("MULTIPLY", n, 0.02)), (X0 - 22) * MM, (X0 + 14) * MM, 0.0, 1.0, smooth=True))))
        self.decals = [self.decal("PREP_HOLES", "holes", -0.10, 460, 120), self.decal("PREP_FILL", "filler", -0.22, 460, 120), self.decal("PREP_WET", "wet", -0.34, 520, 140)]

        materials.simple("putty", (0.82, 0.81, 0.78), 0.65, bump=0.5, bump_scale=500.0)
        materials.simple("bladest", (0.235, 0.245, 0.26), 0.38, metallic=0.9, rough_var=0.10)
        materials.simple("nap", tuple(c * 0.86 for c in self.WALL), 0.55, bump=1.0, bump_scale=420.0)
        materials.simple("lvblack", (0.022, 0.023, 0.025), 0.42, bump=0.3, bump_scale=1400.0)
        materials.simple("lvgrey", (0.20, 0.21, 0.215), 0.38, rough_var=0.03)
        materials.simple("alu", (0.60, 0.60, 0.59), 0.30, metallic=1.0, rough_var=0.03)
        m, g, b = materials._new("lvglass")                   # the window the line leaves by: dark, green when it is on
        on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
        g.set(b, "Base Color", (0.01, 0.02, 0.014, 1))
        g.set(b, "Roughness", 0.05)
        g.set(b, "Emission Color", (0.05, 1.0, 0.16, 1))
        g.set(b, "Emission Strength", g.math("MULTIPLY", on, 5.0))
        materials._made["lvglass"] = m

        # the knife: its edge is the z axis, the blade leans the way it is drawn
        lean = Matrix.Rotation(math.radians(-38), 4, "Z")
        bm = bmesh.new()
        pts = [(0, -50), (0, 50), (62, 46), (92, 17), (112, 14), (112, -14), (92, -17), (62, -46)]
        for y in (-0.35, 0.35):
            bm.faces.new([bm.verts.new((a, y, c)) for a, c in pts])
        bm.verts.ensure_lookup_table()
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new([bm.verts[i], bm.verts[j], bm.verts[8 + j], bm.verts[8 + i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        grip = [(bx((104, -9, -15), (128, 9, 15), 4, 3), 2), (bx((126, -12, -17), (232, 12, 17), 11, 6), 1), (bx((230.5, -11, -16), (240, 11, 16), 4, 3), 2)]
        bead = geo.lathe([(0, -41), (3.4, -38), (5.2, -20), (4.6, 0), (5.6, 18), (3.6, 37), (0, 41)], 32)
        parts = [(bm, 0)] + grip + [(T._moved(bead, (9, -3.2, 0)), 3)]
        for q, _m in parts:
            geo.transform(q, lean)
        self.knife = self.H.ob("KNIFE", parts, ["bladest", "oak_x", "brassy", "putty"], smooth=40)

        L = ROLL_L / 2
        self.roll = self.H.ob("ROLL", [(geo.lathe([(0, -L), (ROLL_R - 3, -L), (ROLL_R - 0.8, -L + 1), (ROLL_R, -L + 4), (ROLL_R, L - 4), (ROLL_R - 0.8, L - 1), (ROLL_R - 3, L), (0, L)], 96), 0),
                                       (geo.lathe([(0, L), (12, L), (12, L + 2.5), (0, L + 2.5)], 48), 1), (bx((4, -2, L + 2), (10, 2, L + 3.5), 0.6, 2), 2)], ["nap", "lvblack", "steelp"], smooth=50)
        wire = B.C.tube([(0, 0, -L + 6), (0, 0, -L - 16), (0, -10, -L - 24), (0, -52, -L - 30), (0, -62, -L - 42), (0, -62, -L - 84)], 3.2, 20)
        self.rframe = self.H.ob("ROLL_FRAME", [(wire, 0), (cyl(0, -62, -L - 200, -L - 78, 11, 13), 1), (cyl(0, -62, -L - 206, -L - 199, 9, 11), 1)], ["steelp", "lvblack"], smooth=50)
        self.roller = self.group("ROLLER", [self.roll, self.rframe])

        # the level: a small box on a tripod, its window at the height of the line, turned to the wall
        z0 = TOP + 3.0
        body = [(bx((-36, -48, z0 - 62), (36, 44, z0 + 46), 11, 6), 0), (bx((-39, -30, z0 - 66), (39, 28, z0 - 34), 9, 5), 1), (bx((-39, -30, z0 + 24), (39, 28, z0 + 50), 9, 5), 1),
                (bx((-12, -51, z0 + 2), (12, -46, z0 + 14), 2, 3), 1), (cyl(0, 0, z0 - 84, z0 - 65, 24), 1)]
        self.level = self.H.ob("LEVEL", body, ["lvgrey", "lvblack"], (*LEVEL, 0), smooth=45)
        eye = [(bx((-15, 40, z0 - 14), (15, 49, z0 + 14), 5, 4), 0), (bx((-5, -52.4, z0 + 6), (5, -50.5, z0 + 10), 0.8, 2), 0)]
        self.eye = self.H.ob("LEVEL_EYE", eye, ["lvglass"], (*LEVEL, 0), smooth=45)
        legs = [(cyl(0, 0, 640, z0 - 83, 11), 0), (cyl(0, 0, z0 - 640, z0 - 520, 19), 1), (cyl(0, 0, 690, 730, 17), 1)]
        for i in range(3):
            c, s_ = math.cos(math.radians(120 * i + 30)), math.sin(math.radians(120 * i + 30))
            legs += [(B.C.tube([(22 * c, 22 * s_, z0 - 560), (250 * c, 250 * s_, 800)], 11, 20), 0), (B.C.tube([(246 * c, 246 * s_, 810), (430 * c, 430 * s_, 14)], 8, 20), 0),
                     (B.C.tube([(244 * c, 244 * s_, 822), (256 * c, 256 * s_, 778)], 15, 20), 1), (B.C.tube([(428 * c, 428 * s_, 24), (433 * c, 433 * s_, 6)], 12, 20), 1)]
        self.legs = self.H.ob("LEVEL_LEGS", legs, ["alu", "lvblack"], (*LEVEL, 0), smooth=45)

    def pose_prepare(self, f):
        off_ = []
        a, run, z = R["kn_fly"].left(f), R["kn_run"].left(f), R["kn_out"]
        go = z.dist - z.left(f)
        e = X1 - run                                          # the knife's edge, from the middle of the place
        self.knife.location = Vector((PX + e - a * 0.80 + go * 0.55, -0.7 - a * 0.60 - go * 0.80, PZ + a * 0.08 + go * 0.2)) * MM
        b, run2, z = R["ro_fly"].left(f), R["ro_run"].left(f), R["ro_out"]
        go2 = z.dist - z.left(f)
        c = X1 + 20 - run2                                    # where the roller touches
        self.roller.location = Vector((PX + c - b * 0.60 + go2 * 0.5, -ROLL_R - 0.5 - b * 0.78 - go2 * 0.85, PZ - b * 0.15 - go2 * 0.15)) * MM
        self.roll.rotation_euler = (0, 0, (R["ro_run"].dist - run2) / ROLL_R)
        for o in self.decals:
            o["knife"] = (e if f >= R["kn_run"].t0 else -999.0) * MM
            o["roller"] = (c if f >= R["ro_run"].t0 else -999.0) * MM
            o["wet"] = 0.42 * (1.0 - common.span(f, 80, 114))
        for o, off in [(self.knife, f > 90), (self.roll, f < 48 or f > 126), (self.rframe, f < 48 or f > 126)] + [(d, f > OFF) for d in self.decals] + [(q, f >= LEVEL_GONE) for q in (self.level, self.eye, self.legs)]:
            o.hide_render = bool(off)
        for i, o in enumerate(self.frames):                   # nothing waits in the room while the lens looks at all of it
            for k in o.children:
                k.hide_render = f < ROOM_IN[i]
                off_.append((k, "hide_render"))
        for o in self.hung.values():
            o.hide_render = f < OFF - 15
            off_.append((o, "hide_render"))
        on = common.span(f, LASER_ON, LASER_ON + 2)
        self.eye["on"] = on
        for i, o in self.pairs.items():
            o.hide_render = f < SCREWS_IN[i]
            off_.append((o, "hide_render"))
        out = [(self.knife, "location"), (self.roller, "location"), (self.roll, "rotation_euler"), (self.eye, '["on"]')]
        for o in self.decals:
            out += [(o, f'["{k}"]') for k in ("knife", "roller", "wet")]
        out += [(o, "hide_render") for o in (self.knife, self.roll, self.rframe, *self.decals, self.level, self.eye, self.legs)]
        return out + off_, on * (1.0 + 0.9 * (1.0 - common.span(f, OFF - 30, OFF)))   # seen from afar the thread needs more light

    def things(self):
        """The client's room: a low oak sideboard with a jug, a lamp, the end of a sofa. They give the wall its scale."""
        H, O = self.H, self.H.ob
        w, d, h, foot = 3000.0, 420.0, 480.0, 130.0
        b = [(bx((-w / 2, -d, h - 34), (w / 2, -4, h), 4, 4), 0), (bx((-w / 2 + 12, -d + 14, foot), (w / 2 - 12, -6, h - 34.5), 4, 3), 0)]
        for i in range(4):
            x0 = -w / 2 + 20 + i * (w - 40) / 4 + 2
            b.append((bx((x0, -d + 1, foot + 8), (x0 + (w - 40) / 4 - 4, -d + 16, h - 42), 2.5, 3), 0))
        O("SIDEB", b, ["oak_x"])
        O("SIDEB_L", [(cyl(s * (w / 2 - a), y, 0, foot + 3, 11, 17), 0) for s in (-1, 1) for a in (110, 1050) for y in (-90, -d + 60)], ["brassy"], smooth=40)
        jug = [(0, 0), (62, 0), (68, 5), (100, 60), (112, 118), (104, 172), (74, 214), (48, 236), (42, 258), (47, 284), (43, 285), (37, 258), (42, 234), (0, 200)]
        O("JUG", [(geo.lathe(jug, 128), 0)] + [(B.C.tube([(s * 44, 0, 262), (s * 78, 0, 266), (s * 104, 0, 240), (s * 108, 0, 200), (s * 98, 0, 176)], 9, 16), 0) for s in (-1, 1)], ["speck"], (-1130, -215, h), smooth=70)
        O("JUG2", [(geo.lathe([(p * 0.52, q * 0.55) for p, q in jug], 96), 0)], ["speck"], (-930, -180, h), smooth=70)
        z = h
        for (bw, bd, bh, a, c) in ((290, 215, 30, 6, "cover2"), (262, 190, 24, -5, "cover1")):
            H.put("BK" + c, [(q, [c, "pages"].index(m)) for q, m in LV.book(bw, bd, bh, c)], [c, "pages"], at(980, -215, z) @ rotz(a))
            z += bh
        # lamp, 1600 tall
        x, y = 1800.0, -330.0
        O("FL", [(geo.lathe([(0, 0), (140, 0), (142, 4), (138, 18), (20, 24), (0, 24)], 96), 0), (cyl(x * 0, 0, 20, 1420, 9), 0)], ["brassy"], (x, y, 0), smooth=50)
        O("FL_SH", [(geo.lathe([(200, 1310), (160, 1600), (158.4, 1600), (198.4, 1310)], 128, closed=True), 0)], ["lshade"], (x, y, 0), smooth=60)
        O("FL_RIM", [(geo.lathe([(r - 3, zz - 2), (r + 1, zz - 2), (r + 1, zz + 2), (r - 3, zz + 2)], 128, closed=True), 0) for r, zz in ((200, 1310), (160, 1600))], ["linenc"], (x, y, 0), smooth=40)
        self.bulb = H.lamp((x, y, 1440), 0.0, 40, (1.0, 0.62, 0.32))
        # the sofa's end, coming in from the right
        sx, sy = 2080.0, -1500.0
        b = [(bx((-420, -470, 120), (420, 470, 400), 45, 6), 0), (bx((-420, 300, 380), (420, 480, 800), 60, 7), 0), (bx((-440, -480, 122), (-260, 478, 620), 60, 7), 0), (bx((-256, -500, 396), (420, 300, 540), 55, 7), 0)]
        H.put("SOFA", b, ["sofaw"], at(sx, sy, 0) @ rotz(-90), 60)
        H.put("SOFA_L", [(cyl(a * 370, c * 410, 13 if a else 0, 124, 13, 18), 0) for a in (-1, 1) for c in (-1, 1)], ["brassy"], at(sx, sy, 0) @ rotz(-90), 40)
        H.put("SOFA_P", [(pillow(480, 460, 170, 5, 48), 0)], ["rustw"], at(sx + 170, sy - 10, 740) @ Euler((math.radians(64), 0, math.radians(-90))).to_matrix().to_4x4(), 80)
        H.put("RUG", [(bx((-1600, -900, 0.5), (1600, 900, 13), 6, 3), 0)], ["rugb"], at(300, -1750, 0))
        p = common.plant(H, 0.95, 5)
        p.location = Vector((-1960.0, -420.0, 0)) * MM

    def lights(self):
        g = bpy.data.objects
        self.metal = studio.area("Metal", (-1.05, -0.42, 2.45), ((HL + 60) * MM, 0, (HT - 40) * MM), 0.30, 0.5, (1.0, 0.96, 0.90), size_y=0.30, collection=self.col)
        self.metal.visible_camera = False
        self.only(self.metal, [g["SC_L"], g["SC_R"]], "MetalS")

    def groups(self):
        out = {n: (int(R[f"fly{i}"].t0) + OFF, SEAT[i] + OFF, [self.frames[i]]) for i, n in ((i, f"F{i}") for i in SEAT)}
        out["TAPE"] = (146 + OFF, 290 + OFF, [self.tp])
        out["KNIFE"] = (0, 90, [self.knife])
        out["ROLLER"] = (48, 126, [self.roller])
        out["SC"] = (OFF - 15, OFF + 44, list(self.hung.values()))
        return out

    # -------------------------------------------------- where everything is at frame f
    def pose_parts(self, f):
        out, lit = self.pose_prepare(f)
        f -= OFF                                             # from here on the times count from the first turn of the screws
        for i, o in enumerate(self.frames):
            fl = R[f"fly{i}"]
            s = fl.left(f)
            o.location = Vector((FR[i][2] + fl.dir[0] * s, fl.dir[1] * s - R[f"in{i}"].left(f), FR[i][3] + R[f"dn{i}"].left(f))) * MM
            out.append((o, "location"))
        for k, o in self.hung.items():
            turn = R[k].left(f)
            p = o["home"]
            o.location = Vector((p[0], -PROUD - turn / 360.0 * PITCH - R["sc_fly"].left(f), p[2])) * MM
            o.rotation_mode = "QUATERNION"
            q = Matrix.Rotation(math.radians(90), 4, "X").to_quaternion() @ Matrix.Rotation(math.radians(turn + 20), 4, "Z").to_quaternion()
            last = self.turns.get(k)
            if last and last.dot(q) < 0:                     # the short way round between two keys
                q.negate()
            self.turns[k] = o.rotation_quaternion = q
            out += [(o, "location"), (o, "rotation_quaternion")]
        up, away = R["tp_dn"].left(f), R["tp_fly"].left(f)
        go = 900.0 - R["tp_up"].left(f)
        self.tp.location = Vector((HL - 0.05 - away * 0.35, -DEPTH + 3.5 - away * 0.30 - go * 0.4, HT + 0.5 + up + away + go * 0.6)) * MM
        for o in (self.blade, self.hook, self.case):          # gone out over the top of the picture
            o.hide_render = f >= TAPE_GONE or f < TAPE_IN - OFF
            out.append((o, "hide_render"))
        d = CASE1 - R["tp_run"].left(f)
        self.case.location.x = d * MM
        self.blade["out"] = (d + 8) * MM
        self.laser["on"] = lit * (1.0 - common.span(f, LASER_OFF - 3, LASER_OFF + 3))
        self.laser.hide_render = f > LASER_OFF + 3
        self.metal.data.energy = 1e-6 + 0.5 * (1 - common.span(f, 60, 100))
        self.bulb.data.energy = 2.0
        out += [(self.tp, "location"), (self.case, "location"), (self.blade, '["out"]'), (self.laser, '["on"]'), (self.laser, "hide_render"), (self.metal.data, "energy")]
        return out


if __name__ == "__main__":
    check_motion()
    B.main(Wall)
