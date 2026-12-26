"""The nursery: the crib's left end goes onto its dowels and is bolted, the dresser is pushed to the wall and strapped to it.
python3 nursery.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math
import random

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roombase as B
from roombase import MM, C, LV, T, Matrix, Vector, at, bx, cyl, geo, materials, opal, over, planb, room, rotz, studio
import bmesh
import bpy
from mathutils import Euler

import build
import hardware
import house
from physics import FPS, G, Run

# ------------------------------------------------------------------ sizes and motion
UNC = 1.27                                  # 1/4-20: twenty threads to the inch
NUT = 5.25                                  # thread that is left when the tip meets the barrel nut, about one nut height
TURNS = NUT / UNC                           # 4.13
HAND = 14.25                                # the way before that, pushed by hand
BOLT_L = 63.5                               # 2-1/2 in


def thread(t0):
    """A driver on low, then the head meets the washer: the last 0.4 turn takes 14 frames, and it stops dead."""
    return Run((t0, 0), (t0 + 4, 1.0), (t0 + 56, 1.0), (t0 + 70, 0.06), dist=TURNS * 360.0)


def push(t0):
    return Run((t0, 0), (t0 + 4, 1.0), (t0 + 8, 1.0), (t0 + 12, 0), dist=HAND)


R = dict(
    end=Run((2, 0), (8, 1.0), (15, 1.0), (19, 0.4), (30, 0.4), dist=60.0),       # 45 mm free, then the dowels bite
    TF_p=push(32), TF_t=thread(46), TB_p=push(35), TB_t=thread(49),
    BF_p=push(120), BF_t=thread(134), BB_p=push(123), BB_t=thread(137),
    dresser=Run((210, 0), (218, 1.0), (230, 1.0), (242, 0), dist=120.0),
    S0=Run((250, 0), (256, 1.0), (264, 1.0), (270, 0.15), dist=1.0),
    S1=Run((274, 0), (280, 1.0), (288, 1.0), (294, 0.15), dist=1.0),
)
FREE = 215.0                                # strap between its brackets before it is pulled
ANCH_W = (-7.0, 930.0)                      # y, z where it leaves the wall bracket
ANCH_D = (-23.0, 829.0)                     # and where it enters the buckle, dresser home
TAIL0 = 24.0                                # what hangs out of the buckle at first
STRAPS = (1180.0, 1420.0)


def check_motion():
    assert R["end"].accel() < 0.3 * G and R["end"].hit() < 40
    assert R["dresser"].accel() < 0.25 * G, "the things on the dresser would slide"
    for k in R:
        if k.endswith("_t"):
            assert R[k].peak() <= 25.0, k
        if k.endswith("_p"):
            assert R[k].accel() < 0.62 * G, k
    assert R["dresser"].t0 >= max(R[k].t1 for k in R if k.endswith("_t"))
    assert R["S0"].t0 >= R["dresser"].t1
    for f in range(205, 300):
        for i in (0, 1):
            fr, tail = strap_lengths(i, f)
            assert abs(fr + tail - FREE - TAIL0) < 1e-6
    return True


def chord(f):
    return math.hypot(ANCH_W[0] - (ANCH_D[0] - R["dresser"].left(f)), ANCH_W[1] - ANCH_D[1])


def strap_lengths(i, f):
    """(between the brackets, tail): what the loop loses the tail gains."""
    pull = (FREE - chord(1000)) * R[f"S{i}"].share(f)
    return FREE - pull, TAIL0 + pull


def strap_path(i, f, n=60):
    """The strap's middle line in y, z: wall bracket, slack bow, buckle, tail lying on the top. Returns points at equal steps of cloth."""
    fr, tail = strap_lengths(i, f)
    d = R["dresser"].left(f)
    a, b = Vector(ANCH_W), Vector((ANCH_D[0] - d, ANCH_D[1]))
    ch = b - a
    nrm = Vector((ch.y, -ch.x)).normalized()                                  # to the room and up: webbing is stiff, it bows out
    if nrm.x > 0:
        nrm = -nrm

    def curve(k, m=160):
        out = []
        for j in range(m + 1):
            u = j / m
            s = math.sin(math.pi * u ** 0.86) ** 1.15 if 0 < u < 1 else 0.0
            out.append(a + ch * u + nrm * k * s)
        return out

    def length(p):
        return sum((q - r).length for q, r in zip(p, p[1:]))
    lo, hi = 0.0, 200.0
    if fr <= ch.length + 1e-6:
        hi = 0.0
    for _ in range(40):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if length(curve(k)) < fr else (lo, k)
    p = curve((lo + hi) / 2)
    # behind the buckle: down to the dresser's top in 36 mm, then along it
    y, z = b
    top = 820.0 + 1.3
    for j in range(1, 25):
        u = j / 24
        p.append(Vector((y - 36 * u, z + (top - z) * u * u * (3 - 2 * u))))
    p.append(Vector((y - 400, top)))
    s = [0.0]
    for q, r in zip(p, p[1:]):
        s.append(s[-1] + (r - q).length)
    total, out, j = FREE + TAIL0, [], 0
    for m in range(n + 1):
        w = total * m / n
        while s[j + 1] < w:
            j += 1
        u = (w - s[j]) / (s[j + 1] - s[j])
        out.append(p[j].lerp(p[j + 1], u))
    return out


# ------------------------------------------------------------------ the crib
CX, CW, CD, CH, CY = -980.0, 1420.0, 760.0, 940.0, -32.0
X0, X1 = CX - CW / 2, CX + CW / 2
P = 44.0                                    # post
YF, YB = CY - CD + P / 2, CY - P / 2        # middle of the front and back rails
ZT, ZB = 914.0, 270.0                       # middle of the top and bottom rails
JOINT = dict(TF=(YF, ZT), TB=(YB, ZT), BF=(YF, ZB), BB=(YB, ZB))

K1a = dict(at=room(-1700, -770, 914), az=28.0, el=14.0, w=0.22, lens=90, fstop=18)
K1b = dict(K1a, w=0.13)
K2 = dict(at=room(1180, -30, 880), az=75.0, el=22.0, w=0.70, lens=50, fstop=11)
K9 = dict(at=room(-50, -150, 800), az=-2.0, el=7.5, w=4.55, lens=35, fstop=8)
K8 = dict(K9, w=3.6)


def rrect(y, z, hy, hz, r, n=6):
    p = []
    for cy, cz, a0 in ((hy - r, hz - r, 0), (-hy + r, hz - r, 90), (-hy + r, -hz + r, 180), (hy - r, -hz + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            p.append((y + cy + r * math.cos(a), z + cz + r * math.sin(a)))
    return p


def along_x(bm, x, y, z):
    """A thing made round z, laid along x: its +z looks to the left (-x)."""
    geo.transform(bm, Matrix.Rotation(math.radians(-90), 4, "Y"))
    return T._moved(bm, (x, y, z))


def across(keys):
    """From the bolt to the dresser: the lens draws back, sees the crib and the shelf, and comes in again. Close all the way it would be a blur of bars."""
    keys[1].update(f=142, at=room(-1180, -420, 860), w=1.25, az=14.0, el=13.0, lens=62)
    keys[2].update(f=166, at=room(330, -180, 860), w=1.55, az=36.0, el=17.0, lens=54)
    return keys


class Nursery(B.Base):
    NAME = "nursery"
    XL, XR = -2100.0, 2050.0
    WALL = (0.63, 0.55, 0.40)
    END = 435
    SUNSET = (350, 392)
    KEYS = ([dict(K1a, f=0)] + planb._move(30, K1a, 60, K1b, 0) + across(planb._move(122, K1b, 190, K2, 2)) + planb._move(298, K2, 354, K8, 2) + [dict(K9, f=414), dict(K9, w=4.52, f=END)])
    TALL = ([0, 30, 60, 122, 190, 298, 354, END], [0.86, 0.80, 0.56, 0.50, 0.62, 0.62, 0.90, 0.90])
    TALL_SIDE = ([0, 300, 360, END], [0.0, 0.0, 0.045, 0.045])
    BENDS = ("STRAP0", "STRAP1")

    def build(self):
        LV.woven("rugw", (0.50, 0.46, 0.39), (0.68, 0.63, 0.55), 130.0, 0.0070, 0.2)
        LV.woven("coralw", (0.40, 0.115, 0.06), (0.56, 0.20, 0.115), 800.0)
        LV.woven("sage", (0.135, 0.185, 0.145), (0.225, 0.29, 0.235), 800.0)
        LV.woven("sheet", (0.66, 0.635, 0.585), (0.76, 0.735, 0.685), 2400.0, 0.0004, 0.15)
        LV.woven("fur", (0.21, 0.125, 0.06), (0.40, 0.265, 0.14), 420.0, 0.0050, 0.6)
        LV.woven("furl", (0.42, 0.34, 0.24), (0.56, 0.48, 0.36), 420.0, 0.0050, 0.6)
        LV.woven("rope", (0.33, 0.255, 0.16), (0.52, 0.42, 0.28), 260.0, 0.0050, 0.1)
        LV.woven("web", (0.045, 0.048, 0.052), (0.11, 0.115, 0.12), 1900.0, 0.0005, 0.15)
        LV.linen_shade("lshade")
        LV.speckled("speck")
        opal("opal")
        materials.simple("lacq", (0.62, 0.59, 0.53), 0.32, bump=0.25, bump_scale=60.0, rough_var=0.05)
        materials.simple("boltz", (0.62, 0.61, 0.58), 0.26, metallic=1.0, rough_var=0.0)
        materials.simple("dark", (0.02, 0.018, 0.016), 0.5)
        materials.simple("bead", (0.015, 0.013, 0.012), 0.12)
        materials.simple("clayp", (0.36, 0.15, 0.085), 0.8, bump=0.5, bump_scale=300.0, rough_var=0.06)
        for k, c in dict(teal=(0.035, 0.13, 0.125), must=(0.50, 0.28, 0.06), coral=(0.50, 0.14, 0.07), oat=(0.56, 0.48, 0.37)).items():
            materials.simple("paint_" + k, c, 0.42, bump=0.3, bump_scale=120.0, rough_var=0.06)
            house.PAL["cv_" + k] = (c, 0.72)
        for a, p in (("x", "xyz"), ("y", "yxz"), ("z", "zxy")):
            materials.wood("oak_" + a, p, a, {**materials.BIRCH, "seed": 5.0})
        before = set(bpy.data.objects)
        self.crib()
        self.cribs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        self.dresser()
        self.others()

    # -------------------------------------------------- things
    def crib(self):
        O = self.H.ob
        turn = Matrix.Rotation(math.radians(-90), 4, "Y")
        seed = [0.0]

        def wood(name, bms, m):
            o = O(name, bms, [m])
            seed[0] += 0.37
            o["grain_offset"] = (seed[0] % 1.7, seed[0] % 0.9, 0.0)
            return o
        end = []
        for side, x in ((-1, X0 + P / 2), (1, X1 - P / 2)):
            for nm, y in (("F", YF), ("B", YB)):
                q = bx((x - P / 2, y - P / 2, 0), (x + P / 2, y + P / 2, CH), 5, 4)
                if side < 0:
                    cut = []
                    for z in (ZT, ZB):
                        cut.append(geo.temp_object(along_x(geo.cylinder(3.7, -60, 60, 40), x, y, z), "h"))
                        for dz in (-12.5, 12.5):
                            cut.append(geo.temp_object(along_x(geo.cylinder(4.1, -P / 2 - 5, -P / 2 + 17, 32), x, y, z + dz), "d"))
                    q = geo.boolean_diff(geo.temp_object(q, "post"), cut)
                o = wood(f"POST{side}{nm}", [(q, 0)], "oak_z")
                if side < 0:
                    end.append(o)
            rails = [(T._moved(geo.transform(geo.prism(rrect(0, z, 14, 20, 5), YF + P / 2 - 1, YB - P / 2 + 1), Matrix.Rotation(math.radians(90), 4, "Z")) or None, (x, 0, 0)), 0) for z in (ZT, ZB)] if False else [
                (bx((x - 14, YF + P / 2 - 3, z - 20), (x + 14, YB - P / 2 + 3, z + 20), 5, 3), 0) for z in (ZT, ZB)]
            r = wood(f"ENDRAIL{side}", rails, "oak_y")
            b = wood(f"ENDBARS{side}", [(cyl(x, YF + (i + 1) * (YB - YF) / 9, ZB + 10, ZT - 10, 8.5), 0) for i in range(8)], "oak_z")
            if side < 0:
                end += [r, b]
        for nm, y in (("F", YF), ("B", YB)):
            for lv, z in (("T", ZT), ("B", ZB)):
                q = geo.prism(rrect(y, z, 15, 20, 5), X0 + P, X1 - P + 2)
                cut = [geo.temp_object(along_x(geo.cylinder(3.7, -60, 1, 40), X0 + P, y, z), "h")]
                n = geo.cylinder(5.05, -20, 20, 48)
                geo.transform(n, Matrix.Rotation(math.radians(90), 4, "X"))
                cut.append(geo.temp_object(T._moved(n, (X0 + P + 19, y, z)), "n"))
                q = geo.boolean_diff(geo.temp_object(q, "rail"), cut)
                wood(f"RAIL{lv}{nm}", [(q, 0)], "oak_x")
                n = geo.lathe([(0, -14.6), (4.4, -14.6), (4.95, -14.0), (4.95, 14.0), (4.4, 14.6), (0, 14.6)], 48)
                geo.transform(n, Matrix.Rotation(math.radians(90), 4, "X"))
                O(f"NUT{lv}{nm}", [(T._moved(n, (X0 + P + 19, y, z)), 0), (geo.box((X0 + P + 18.4, y - 14.72, z - 4), (X0 + P + 19.6, y - 14.5, z + 4)), 1)], ["boltz", "dark"], smooth=40)
                for i, dz in enumerate((-12.5, 12.5)):
                    me, mats = hardware.get("dowel")
                    o = bpy.data.objects.new(f"DOWEL{lv}{nm}{i}", me)
                    if not me.materials:
                        for m in mats:
                            me.materials.append(house.mat(m) if m in house.PAL else materials.get(m))
                    self.col.objects.link(o)
                    o.matrix_world = Matrix.Translation(Vector((X0 + P, y, z + dz)) * MM) @ turn
            wood(f"BARS{nm}", [(cyl(X0 + P + (i + 1) * (CW - 2 * P) / 18, y, ZB + 10, ZT - 10, 8.5), 0) for i in range(17)], "oak_z")
        # nothing in it but a mattress in its sheet
        wood("BASE", [(bx((X0 + 50, YF + 22, 262 + 20), (X1 - 50, YB - 22, 262 + 34), 3), 0)], "oak_x")
        O("CRIBMAT", [(bx((X0 + 52, YF + 24, 297), (X1 - 52, YB - 24, 418), 26, 6), 0)], ["sheet"], smooth=60)
        self.endp = bpy.data.objects.new("END_L", None)
        self.col.objects.link(self.endp)
        for o in end:
            o.parent = self.endp
        self.bolts = {}
        for k, (y, z) in JOINT.items():
            wsh = geo.lathe([(3.4, 0), (8.6, 0), (8.6, 1.0), (8.2, 1.4), (3.4, 1.4)], 64, closed=True)
            w = O("WASHER_" + k, [(wsh, 0)], ["boltz"], smooth=40)
            w.parent = self.endp
            w.matrix_parent_inverse = Matrix.Identity(4)
            w.matrix_basis = Matrix.Translation(Vector((X0, y, z)) * MM) @ turn
            head = geo.lathe([(0, 0), (6.7, 0), (6.9, 0.25), (6.9, 1.9), (6.3, 2.6), (0, 2.6)], 72)
            hx = geo.cylinder(4.0 / 2 / math.cos(math.radians(30)), 0.5, 4, 6)
            head = geo.boolean_diff(geo.temp_object(head, "head"), [geo.temp_object(hx, "hx")])
            sk = geo.thread(2.55, 3.15, UNC, -20.0, BOLT_L - 21.4, n_theta=40, k=8, flank=0.36, runout_turns=0.6)
            core = geo.lathe([(0, 0.1), (3.12, 0.1), (3.12, -19.5), (2.57, -20.2), (2.57, -BOLT_L + 2.2), (1.9, -BOLT_L + 1.2), (0, -BOLT_L + 1.2)], 40)
            mk = [(T._moved(geo.box((-0.22, -0.65, 2.55), (0.22, 0.65, 2.66)), (0, 0, 0)), 1) for _ in range(3)]
            for j, (q, _) in enumerate(mk):                                                     # the maker's strokes on the head, so the eye has something to follow
                geo.transform(q, Matrix.Rotation(math.radians(24 * j), 4, "Z") @ Matrix.Translation((4.6, 0, 0)))
            o = O("BOLT_" + k, [(head, 0), (sk, 0), (core, 0), *mk], ["boltz", "dark"], smooth=40)
            o.parent = self.endp
            o.matrix_parent_inverse = Matrix.Translation(Vector((X0 - 1.4, y, z)) * MM) @ turn
            o.matrix_basis = Matrix.Identity(4)
            self.bolts[k] = o

    def dresser(self):
        H, O = self.H, self.H.ob
        w, d, h, x = 1100.0, 480.0, 820.0, 1300.0
        self.dr = bpy.data.objects.new("DRESSER_ROOT", None)
        self.col.objects.link(self.dr)
        parts = []
        b = [(bx((-w / 2, -d, 140), (w / 2, 0, h), 6, 4), 0)]
        for i in (0, 1):
            for j in (0, 1):
                x0, z0, hh = -w / 2 + 18 + i * (w / 2 - 14), 160 + j * (h - 172) / 2, (h - 172) / 2 - 8
                b.append((bx((x0, -d - 14, z0), (x0 + w / 2 - 22, -d + 4, z0 + hh), 2.5, 3), 0))
                xm = x0 + w / 4 - 11
                b.append((C.tube([(xm - 70, -d - 36, z0 + hh / 2), (xm + 70, -d - 36, z0 + hh / 2)], 5), 1))
                for s in (-1, 1):
                    q = geo.cylinder(4, 0, 26, 24)
                    geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                    b.append((T._moved(q, (xm + s * 52, -d - 12, z0 + hh / 2)), 1))
        parts.append(O("DRESSER", b, ["lacq", "brassy"], (x, -4, 0)))
        parts.append(O("DR_LEGS", [(cyl(a * (w / 2 - 60), -d / 2 + c * (d / 2 - 60), 0, 143, 11, 17), 0) for a in (-1, 1) for c in (-1, 1)], ["brassy"], (x, -4, 0)))
        # on it: lamp, vase, two books
        lx, ly = x + 390, -250.0
        parts.append(O("DLAMP", [(B.clay_foot(), 0), (cyl(0, 0, 230, 262, 9), 1)], ["clayp", "brassy"], (lx, ly, h), smooth=60))
        sh = O("SHADE", [(geo.lathe([(150, 236), (116, 420), (114.6, 420), (148.6, 236)], 128, closed=True), 0)], ["lshade"], (lx, ly, h), smooth=60)
        parts += [sh, O("SHADERIM", [(geo.lathe([(148, 234.5), (151.3, 234.5), (151.3, 238.5), (148, 238.5)], 128, closed=True), 0), (geo.lathe([(114, 417.5), (117.3, 417.5), (117.3, 421.5), (114, 421.5)], 128, closed=True), 0)], ["linenc"], (lx, ly, h), smooth=40)]
        self.lamp = H.lamp((lx, ly, h + 320), 0.0, 28, (1.0, 0.60, 0.30))
        parts.append(self.lamp)
        parts.append(O("VASE", [(geo.lathe([(0, 0), (50, 0), (54, 4), (74, 52), (77, 108), (54, 182), (34, 220), (32, 236), (40, 252), (36, 254), (28, 236), (29, 220), (0, 200)], 96), 0)], ["speck"], (x + 170, -285, h), smooth=60))
        z = h
        for i, (bw, bd, bh, a, c) in enumerate(((250, 176, 26, 12, "cv_teal"), (226, 160, 22, 5, "cv_must"))):
            parts.append(H.put(f"DBOOK{i}", [(q, [c, "pages"].index(m)) for q, m in LV.book(bw, bd, bh, c)], [c, "pages"], at(x - 300, -300, z) @ rotz(a)))
            z += bh
        # the lower half of each strap set: a plate screwed to the top, a cam buckle standing on it
        for i, sx in enumerate(STRAPS):
            y = ANCH_D[0]
            p = [(bx((sx - 17, y - 26, h), (sx + 17, y + 14, h + 2.2), 1.0, 2), 0)]
            for s in (-1, 1):
                p.append((bx((sx + s * 15.2 - 1.3, y - 15, h + 1.5), (sx + s * 15.2 + 1.3, y + 9, h + 17), 0.8, 2), 0))
            pin = geo.cylinder(3.0, -16.8, 16.8, 32)
            geo.transform(pin, Matrix.Rotation(math.radians(90), 4, "Y"))
            p.append((T._moved(pin, (sx, y - 3, h + 13.6)), 0))
            lev = geo.prism([(y - 9, h + 11.8), (y + 1, h + 11.4), (y + 3, h + 16.8), (y - 2, h + 18.6), (y - 26, h + 23.5), (y - 27, h + 21.5)], sx - 13.3, sx + 13.3)
            p.append((lev, 0))
            q = geo.lathe([(0, 0), (3.6, 0), (3.4, 1.2), (2.2, 2.0), (0, 2.1)], 32)
            p.append((T._moved(q, (sx, y - 21, h + 2.0)), 0))
            parts.append(O(f"BUCKLE{i}", p, ["boltz"], smooth=40))
            wb = [(bx((sx - 17, -2.4, 922), (sx + 17, 0, 990), 1.0, 2), 0)]
            bar = geo.cylinder(2.4, -16.5, 16.5, 32)
            geo.transform(bar, Matrix.Rotation(math.radians(90), 4, "Y"))
            wb.append((T._moved(bar, (sx, ANCH_W[0] + 0.4, ANCH_W[1])), 0))
            for s in (-1, 1):
                wb.append((bx((sx + s * 15.4 - 1.2, -9.8, 924), (sx + s * 15.4 + 1.2, -1, 936), 0.7, 2), 0))
            for zz in (952, 976):
                q = geo.lathe([(0, 0), (4.4, 0), (4.1, 1.5), (2.6, 2.5), (0, 2.7)], 32)
                geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                wb.append((T._moved(q, (sx, -2.2, zz)), 0))
                wb.append((geo.box((sx - 2.6, -5.0, zz - 0.45), (sx + 2.6, -4.86, zz + 0.45)), 1))
                wb.append((geo.box((sx - 0.45, -5.0, zz - 2.6), (sx + 0.45, -4.87, zz + 2.6)), 1))
            O(f"WALLPLATE{i}", wb, ["boltz", "dark"], smooth=40)
        bpy.context.view_layer.update()
        for o in parts:
            m = o.matrix_world.copy()
            o.parent = self.dr
            o.matrix_world = m
        self.straps = [self.strap(i, sx) for i, sx in enumerate(STRAPS)]

    def strap(self, i, sx):
        """25 mm webbing. Its cloth never stretches: every row of the mesh is the same piece of strap on every frame."""
        hw, th, n = 12.5, 0.65, 90
        ts = [R["dresser"].t0, *range(int(R["dresser"].t0) + 1, int(R[f"S{i}"].t1) + 1)]

        def verts(f):
            p, out = strap_path(i, f, n), []
            for j, c in enumerate(p):
                t = (p[min(n, j + 1)] - p[max(0, j - 1)]).normalized()
                m = Vector((-t.y, t.x))
                for sy, sz in ((-hw, th), (-hw + 0.6, th + 0.15), (hw - 0.6, th + 0.15), (hw, th), (hw, -th), (hw - 0.6, -th - 0.15), (-hw + 0.6, -th - 0.15), (-hw, -th)):
                    q = c + m * sz
                    out.append(Vector((sx + sy, q.x, q.y)) * MM)
            return out
        v0 = verts(0)
        faces = [(j * 8 + a, j * 8 + (a + 1) % 8, j * 8 + 8 + (a + 1) % 8, j * 8 + 8 + a) for j in range(n) for a in range(8)] + [tuple(range(8)), tuple(reversed(range(n * 8, n * 8 + 8)))]
        me = bpy.data.meshes.new(f"STRAP{i}")
        me.from_pydata(v0, [], faces)
        uv = me.uv_layers.new(name="cloth")
        step = (FREE + TAIL0) / n
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uv.data[li].uv = ((v0[vi].x / MM - sx), (vi // 8) * step)
        for poly in me.polygons:
            poly.use_smooth = True
        me.materials.append(self.webbing())
        o = bpy.data.objects.new(f"STRAP{i}", me)
        self.col.objects.link(o)
        o.shape_key_add(name="Basis")
        for f in ts[1:]:
            k = o.shape_key_add(name=f"f{f}", from_mix=False)
            for a, c in enumerate(verts(f)):
                k.data[a].co = c
            for ff, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0 if f < ts[-1] else 1.0)):
                k.value = v
                k.keyframe_insert("value", frame=ff)
        return o

    @staticmethod
    def webbing():
        """Woven nylon, drawn in the strap's own millimetres so the weave travels with the cloth."""
        if "webbing" in materials._made:
            return materials._made["webbing"]
        m, g, b = materials._new("webbing")
        x, y, _z = g.sep(g.add("ShaderNodeUVMap", {"uv_map": "cloth"}).outputs[0])
        rib = g.math("SINE", g.math("MULTIPLY", y, math.tau / 1.6))
        warp = g.math("SINE", g.math("MULTIPLY", x, math.tau / 2.1))
        h = g.math("ADD", g.math("MULTIPLY", rib, 0.5), g.math("MULTIPLY", g.math("MULTIPLY", warp, rib), 0.5))
        line = g.maprange(g.math("ABSOLUTE", g.math("SUBTRACT", g.math("ABSOLUTE", x), 7.0)), 0.7, 1.0, 1.0, 0.0)
        c = g.mix(g.maprange(h, -1.0, 1.0, 0.0, 1.0), (0.035, 0.045, 0.05, 1), (0.10, 0.115, 0.12, 1))
        g.set(b, "Base Color", g.mix(line, c, (0.50, 0.20, 0.10, 1)))
        g.set(b, "Roughness", 0.7)
        g.set(b, "Sheen Weight", 0.2)
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.6, Distance=0.0004, Height=h).outputs[0])
        materials._made["webbing"] = m
        return m

    def others(self):
        H, O = self.H, self.H.ob
        O("RUG", [(geo.lathe([(0, 0.5), (1070, 0.5), (1082, 5), (1084, 12), (1074, 19), (1060, 21), (0, 21)], 160), 0)], ["rugw"], (-150, -1950, 0), smooth=60)
        # cube shelf
        w, h, d, x = 760.0, 820.0, 300.0, 290.0
        O("CUBE_S", [(bx((k * (w / 2) - (22 if k > 0 else 0), -d, 0), (k * (w / 2) + (0 if k > 0 else 22), 0, h), 2.5, 3), 0) for k in (-1, 1)] + [(bx((-11, -d + 8, 60), (11, -6, h - 20), 1.5), 0)], ["oak_z"], (x, -2, 0))
        O("CUBE_H", [(bx((-w / 2 + 20, -d + 4, z), (w / 2 - 20, -4, z + 22), 1.5), 0) for z in (40, 410, h - 22.5)], ["oak_x"], (x, -2, 0))
        O("CUBE_B", [(geo.box((-w / 2 + 10, -6, 40), (w / 2 - 10, -1, h - 10)), 0)], ["oak_z"], (x, -2, 0), smooth=0)
        for n, (k, m) in enumerate(((-1, "coralw"), (1, "sage"))):
            q = bx((k * 183 - 160, -d + 14, 64), (k * 183 + 160, -30, 330), 18, 5)
            O(f"BIN{n}", [(q, 0), (bx((k * 183 - 32, -d + 9, 262), (k * 183 + 32, -d + 15.5, 278), 2.5), 1)], [m, "walnut_x"], (x, -2, 0), smooth=60)
        rnd, q, i = random.Random(12), -w / 2 + 30, 0
        while q < -40:
            t, hh, c = rnd.uniform(12, 27), rnd.uniform(190, 285), ("cv_coral", "cv_oat", "cv_teal", "cv_must")[i % 4]
            bk = LV.book(hh, 170 + rnd.uniform(-20, 20), t - 1.2, c)                             # upright, its spine to the room
            H.put(f"KBOOK{i}", [(b, [c, "pages"].index(m)) for b, m in bk], [c, "pages"], at(x + q, -140, 432 + hh / 2) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, 0)))
            q, i = q + t, i + 1
        for i, (px, pz, m, a) in enumerate(((90, 432, "paint_must", -6), (196, 432, "paint_teal", 9), (140, 520.5, "paint_coral", 21))):
            H.put(f"BLOCK{i}", [(bx((-44, -44, 0), (44, 44, 88), 5, 4), 0)], [m], at(x + px + 16, -170, pz) @ rotz(a))
        # a folded blanket and a paper night light on top
        bl = [(bx((-150 + j * 1.5, -105 + j, j * 13.0), (150 - j * 2.0, 105 - j * 1.5, j * 13.0 + 14.2), 6.6, 4), 0) for j in range(4)]
        H.put("BLANKET", bl, ["sage"], at(x + 175, -165, h - 0.5 + 0.5) @ rotz(-4), 60)
        O("NIGHT_F", [(geo.lathe([(0, 0), (46, 0), (48, 2), (48, 9), (44, 12), (0, 12)], 64), 0)], ["walnut_x"], (x - 170, -160, h), smooth=40)
        s = bmesh.new()
        bmesh.ops.create_uvsphere(s, u_segments=96, v_segments=64, radius=88)
        for v in s.verts:                                                                       # paper over wire rings
            a = math.acos(max(-1, min(1, v.co.z / 88)))
            v.co *= 1 + 0.012 * abs(math.sin(a * 9))
        self.night = O("NIGHT", [(T._moved(s, (0, 0, 98)), 0)], ["opal"], (x - 170, -160, h), smooth=80)
        self.night["on"] = 0.0
        # a picture
        aw, ah, dd, f = 900.0, 620.0, 30.0, 22.0
        fr = [(bx(a, b, 2.5), 0) for a, b in (((-aw / 2, -dd, ah / 2 - f), (aw / 2, 0, ah / 2)), ((-aw / 2, -dd, -ah / 2), (aw / 2, 0, -ah / 2 + f)), ((-aw / 2, -dd + 0.4, -ah / 2 + f - 1), (-aw / 2 + f, 0, ah / 2 - f + 1)), ((aw / 2 - f, -dd + 0.4, -ah / 2 + f - 1), (aw / 2, 0, ah / 2 - f + 1)))]
        iw, ih = aw * 0.78 / 2, ah * 0.72 / 2
        mat = [(geo.box(a, b), 1) for a, b in (((-aw / 2 + 4, -18, ih), (aw / 2 - 4, -14, ah / 2 - 4)), ((-aw / 2 + 4, -18, -ah / 2 + 4), (aw / 2 - 4, -14, -ih)), ((-aw / 2 + 4, -18, -ih), (-iw, -14, ih)), ((iw, -18, -ih), (aw / 2 - 4, -14, ih)))]
        H.put("ART", fr + mat + [(geo.box((-iw - 3, -14, -ih - 3), (iw + 3, -11, ih + 3)), 2)], ["oak_x", "paper", "art"], at(1230, -2, 1590))["seed"] = 11.6
        # toys on the floor
        k, bx0, by0, bz0 = 1.15, 330.0, -1230.0, 21.0

        def ball(name, p, r, m, sc=(1, 1, 1)):
            q = bmesh.new()
            bmesh.ops.create_icosphere(q, subdivisions=5, radius=r * k)
            geo.transform(q, Matrix.Diagonal((*sc, 1)))
            if m in ("fur", "furl"):                                                              # short pile: thousands of thin tapered hairs, combed a little down
                rnd = random.Random(name)
                area = sum(fc.calc_area() for fc in q.faces)
                per = min(5200, int(area / 9.0)) / area
                q.faces.ensure_lookup_table()
                for fc in list(q.faces):
                    want = fc.calc_area() * per
                    for _ in range(int(want) + (rnd.random() < want % 1)):
                        u, v = sorted((rnd.random(), rnd.random()))
                        a, b, c = (w.co for w in fc.verts)
                        root = a * u + b * (v - u) + c * (1 - v)
                        d = (fc.normal + Vector((rnd.gauss(0, 0.28), rnd.gauss(0, 0.28), rnd.gauss(-0.35, 0.28)))).normalized()
                        side = d.cross(Vector((rnd.random() - 0.5, rnd.random() - 0.5, rnd.random() - 0.5))).normalized() * 0.55
                        tip = root + d * rnd.uniform(5.0, 9.0) * (1.0 if m == "fur" else 0.7)
                        q.faces.new((q.verts.new(root - side), q.verts.new(root + side), q.verts.new(tip)))
            O(name, [(q, 0)], [m], (bx0 + p[0] * k, by0 + p[1] * k, bz0 + p[2] * k), 80)
        ball("BEAR0", (0, 0, 102), 95, "fur", (1, 0.85, 1.08))
        ball("BEAR1", (0, -12, 252), 76, "fur", (1.04, 0.95, 0.96))
        ball("BEAR2", (0, -58, 98), 52, "furl", (1, 0.62, 1.15))
        for a in (-1, 1):
            ball(f"BEARE{a}", (a * 58, -4, 314), 27, "fur", (1, 0.55, 1))
            ball(f"BEARF{a}", (a * 58, -16, 313), 17, "furl", (1, 0.5, 1))
            ball(f"BEARA{a}", (a * 98, -30, 130), 36, "fur", (0.8, 0.9, 1.6))
            ball(f"BEARL{a}", (a * 62, -90, 36), 42, "fur", (0.85, 1.6, 0.85))
            ball(f"BEARP{a}", (a * 62, -154, 38), 27, "furl", (0.9, 0.25, 0.95))
            ball(f"BEARY{a}", (a * 25, -78, 270), 6.5, "bead")
        ball("BEARM", (0, -72, 236), 30, "furl", (1.1, 0.9, 0.85))
        ball("BEARN", (0, -99, 246), 9, "bead", (1.3, 0.8, 0.9))
        for i, (r, m) in enumerate(((95, "teal"), (82, "must"), (69, "coral"), (56, "oat"))):
            O(f"RING{i}", [(geo.lathe([(16, 2), (r - 18, 0), (r - 7, 4), (r, 14), (r, 31), (r - 7, 41), (r - 18, 45), (16, 43)], 96, closed=True), 0)], ["paint_" + m], (-420, -2090, 21 + i * 45), smooth=60)
        O("RINGPEG", [(geo.lathe([(0, 0), (14.5, 0), (14.5, 190), (20, 196), (24, 210), (20, 224), (0, 231)], 48), 0)], ["oak_z"], (-420, -2090, 21), smooth=60)
        n = 26                                                                                  # a basket of rope laid in rings
        prof = [(188 + 44 * math.sin(math.pi / 2 * min(1.0, j / 14)), 8 + j * 11.4) for j in range(n)]
        O("BASKET", [(geo.lathe([(r + 7.0 * math.cos(math.tau * i / 10), z + 6.6 * math.sin(math.tau * i / 10)) for i in range(10)], 96, closed=True), 0) for r, z in prof] + [(geo.cylinder(190, 2, 12, 96), 0)], ["rope"], (1720, -1500, 0), smooth=80)
        for nm, p, r, m in (("BALL0", (1665, -1540, 262), 108, "coralw"), ("BALL1", (1806, -1436, 262), 84, "sage")):
            q = bmesh.new()
            bmesh.ops.create_icosphere(q, subdivisions=5, radius=r)
            O(nm, [(q, 0)], [m], p, 80)

    def lights(self):
        self.box = studio.area("Metal", (-2.0, -1.5, 1.5), ((X0 - 5) * MM, YF * MM, ZT * MM), 0.4, 1, (1.0, 0.96, 0.90), size_y=0.4, collection=self.col)
        self.box.visible_camera = False
        self.only(self.box, [o for k in self.bolts for o in (self.bolts[k], bpy.data.objects["WASHER_" + k])], "Metal")

        # the evening light of the room reaches the crib too: soft, from the lamps' side, on the crib alone
        self.eve = studio.area("Eve", (0.15, -1.9, 1.75), (CX * MM, -0.40, 0.55), 0.9, 0, (1.0, 0.74, 0.50), size_y=0.9, collection=self.col)
        self.eve.visible_camera = self.eve.visible_glossy = False
        self.only(self.eve, self.cribs, "Eve")

    def groups(self):
        return dict(END=(2, 30, [self.endp]), DRESSER=(210, 242, [self.dr]))

    # -------------------------------------------------- where everything is at frame f
    def pose_parts(self, f):
        self.endp.location = (-R["end"].left(f) * MM, 0, 0)
        out = [(self.endp, "location")]
        for k, o in self.bolts.items():
            p, t = R[k + "_p"], R[k + "_t"]
            deg = t.left(f)
            o.location = (0, 0, (p.left(f) + deg / 360.0 * UNC) * MM)
            o.rotation_euler = (0, 0, math.radians(deg + 25))
            out += [(o, "location"), (o, "rotation_euler")]
        self.dr.location = (0, -R["dresser"].left(f) * MM, 0)
        self.lamp.data.energy = 1e-4 + 14.0 * C.span(f, 394, 400)
        self.night["on"] = 0.30 * float(C.span(f, 403, 409))
        self.box.data.energy = 1.6 * (1 - C.span(f, 124, 150)) + 1e-6
        self.eve.data.energy = 1e-6 + 7.0 * C.span(f, 394, 410)
        return out + [(self.eve.data, "energy"), (self.dr, "location"), (self.lamp.data, "energy"), (self.night, '["on"]'), (self.box.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Nursery)
