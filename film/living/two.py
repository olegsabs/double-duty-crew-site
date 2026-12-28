"""The bedroom for two: rail and footboard hook together, two slat frames and the mattress go in, the lamp comes on, the bed is made.
python3 two.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roombase as B
from roombase import MM, C, LV, T, Matrix, Vector, at, bx, cyl, drawers, framed, geo, materials, over, planb, room, rotz, studio, table_lamp
import bmesh
import bpy
from mathutils import Euler

import house
from house import cloth, pillow
from physics import FPS, G, Run

DROP = 20.0                                                  # a hook goes this far down behind its plate

R = dict(
    rail_in=Run((2, 0), (6, 1.0), (11, 1.0), (17, 0), dist=40.0), rail_dn=Run((21, 0), (25, 1.0), (31, 0.4), dist=DROP),
    foot_fly=Run((26, 0), (42, 1.0), (58, 1.0), (82, 0), dist=1500.0), foot_in=Run((85, 0), (89, 1.0), (93, 1.0), (99, 0), dist=40.0), foot_dn=Run((103, 0), (107, 1.0), (114, 0.4), dist=DROP),
    sl_fly=Run((112, 0), (130, 1.0), (150, 1.0), (176, 0), dist=2400.0), sl_dn=Run((180, 0), (184, 1.0), (191, 0.8), (196, 0.15), dist=150.0),
    sr_fly=Run((140, 0), (157, 1.0), (176, 1.0), (200, 0), dist=2300.0), sr_dn=Run((204, 0), (208, 1.0), (215, 0.8), (220, 0.15), dist=150.0),
    mt_fly=Run((190, 0), (211, 1.0), (234, 1.0), (264, 0), dist=2700.0), mt_dn=Run((268, 0), (273, 1.0), (282, 0.8), (288, 0.15), dist=200.0),
)
LINEN = 366                                                  # the owners' own linen is on from here: the bed is out of the picture, and the first lamp comes on in the same moment


def check_motion():
    for k, r in R.items():
        assert r.accel() < 0.30 * G, f"{k} {r.accel() / G:.2f}"
        if k.endswith("_dn"):
            assert (r.t1 - r.t0) / FPS > (2 * r.dist / G) ** 0.5 and r.hit() < 60, f"{k} {r.hit():.0f}"
        if k.endswith("_fly"):
            assert r.v[-1] == 0
    return True


CX, BW, RT = -60.0, 1640.0, 25.0
RX = BW / 2 - RT / 2                                         # middle of a rail from the middle of the bed
YH, YR = -110.0, -2140.0                                     # rail ends: at the head, at the foot
Z0, Z1 = 150.0, 330.0                                        # rail
HK = 240.0                                                   # middle of the hook plates
LEDGE = 245.0
XR_ = CX + RX

K1 = dict(at=room(XR_, -128, 252), az=76.0, el=8.0, w=0.24, lens=90, fstop=18)
K2 = dict(at=room(XR_, -2160, 252), az=97.0, el=14.0, w=0.46, lens=50, fstop=11)
K3 = dict(at=room(-60, -1150, 300), az=35.0, el=32.0, w=2.40, lens=28, fstop=8)
KL = dict(at=room(1090, -210, 815), az=25.0, el=6.0, w=0.62, lens=50, fstop=5.6)
K9 = dict(at=room(60, -200, 850), az=-3.0, el=8.0, w=4.60, lens=35, fstop=8)


def hooks(x, y, z):
    """Plate let into an end that looks to the wall (+y), two hooks on it, their tongues down."""
    b = [(geo.box((x - 9, y - 3, z - 52), (x + 9, y, z + 52)), 0)]
    for zs in (z - 44, z + 6):                                # the arm's underside when it sits
        b.append((geo.prism([(y - 1, zs), (y + 3.5, zs), (y + 3.5, zs - DROP + 3), (y + 5, zs - DROP + 1.5), (y + 9, zs - DROP + 1.5), (y + 11, zs - DROP + 4), (y + 11, zs + 9), (y + 8, zs + 12), (y - 1, zs + 12)], x - 2.5, x + 2.5), 0))
    return b


def slots(x, y, z):
    """The plate that takes them, on a face that looks into the room (-y): y is its front."""
    cut = [geo.temp_object(geo.box((x - 3.7, y - 5, zs), (x + 3.7, y + 8, zs + 34)), "s") for zs in (z - 44, z + 6)]
    p = geo.boolean_diff(geo.temp_object(geo.box((x - 9, y, z - 52), (x + 9, y + 3, z + 52)), "plate"), cut)
    return [(p, 0)]


def pocket(x, y, z):
    """The hollow behind a slot plate."""
    return geo.temp_object(geo.box((x - 5, y - 5, z - 68), (x + 5, y + 20, z + 43)), "pocket")


def quilted(name, cell=0.150):
    """A mattress cover: knitted cloth stitched in diamonds, puffed between the seams (on the top only)."""
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    x, y, z = g.sep(p)
    _nx, _ny, nz = g.sep(g.add("ShaderNodeNewGeometry").outputs["True Normal"])
    top = g.maprange(nz, 0.45, 0.80, smooth=True)
    arc = lambda v: g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", v, math.pi / cell)))            # noqa: E731
    puff = g.math("POWER", g.math("MULTIPLY", arc(g.math("ADD", x, g.math("MULTIPLY", y, 0.72))), arc(g.math("SUBTRACT", x, g.math("MULTIPLY", y, 0.72)))), 0.42)
    pucker = g.math("MULTIPLY", g.noise(p, 55.0, 3.0, 0.55), g.math("SUBTRACT", 1.0, g.math("MULTIPLY", puff, 0.7)))
    h = g.math("MULTIPLY", g.math("ADD", puff, g.math("MULTIPLY", pucker, 0.32)), top)
    knit = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", g.math("ADD", x, z), 1500.0)), g.math("SINE", g.math("MULTIPLY", g.math("ADD", y, z), 1500.0)))
    n1 = g.add("ShaderNodeBump", Strength=1.0, Distance=0.016, Height=h).outputs[0]
    n2 = g.add("ShaderNodeBump", Strength=0.6, Distance=0.0009, Height=knit, Normal=n1).outputs[0]
    seam = g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.maprange(puff, 0.10, 0.42, smooth=True)), top)
    g.set(b, "Base Color", g.mix(seam, (0.66, 0.635, 0.59, 1), (0.46, 0.435, 0.39, 1)))
    g.set(b, "Roughness", 1.0)
    g.set(b, "Sheen Weight", 0.25)
    g.set(b, "Normal", n2)
    materials._made[name] = m


class Two(B.Base):
    NAME = "two"
    XL, XR = -2000.0, 2150.0
    WALL = (0.60, 0.545, 0.47)
    END = 455
    SUNSET = (318, 360)
    SUNCOLOR, SUNLIGHT = (1.0, 0.86, 0.70), 6.0          # walnut in a yellower sun turns orange
    KEYS = ([dict(K1, f=0)] + planb._move(36, K1, 78, K2, 1) + over(planb._move(118, K2, 160, K3, 1), 330) + over(planb._move(290, K3, 332, KL, 1), 60) + planb._move(374, KL, 440, K9, 2) + [dict(K9, w=4.57, f=END)])
    TALL = ([0, 36, 78, 118, 160, 290, 332, 374, 440, END], [0.55, 0.55, 0.55, 0.55, 0.88, 0.88, 0.62, 0.62, 0.90, 0.90])

    def build(self):
        H, O = self.H, self.H.ob
        LV.woven("rugb", (0.30, 0.25, 0.19), (0.44, 0.38, 0.30), 150.0, 0.0060, 0.2)
        LV.woven("oatw", (0.38, 0.32, 0.245), (0.54, 0.47, 0.375), 900.0)
        LV.woven("tealw", (0.020, 0.070, 0.066), (0.045, 0.125, 0.118), 500.0, 0.0020)
        LV.woven("cot", (0.68, 0.655, 0.61), (0.78, 0.755, 0.71), 2600.0, 0.0004, 0.15)
        LV.woven("coralw", (0.38, 0.115, 0.06), (0.54, 0.20, 0.115), 800.0)
        quilted("tick")
        LV.woven("tickg", (0.20, 0.20, 0.195), (0.30, 0.30, 0.29), 900.0, 0.0012, 0.2)
        LV.linen_shade("lshade")
        LV.speckled("speck")
        materials.simple("steelp", (0.58, 0.57, 0.54), 0.28, metallic=1.0, rough_var=0.0)
        materials.simple("rubber", (0.025, 0.025, 0.027), 0.6)
        materials.simple("clayp", (0.36, 0.15, 0.085), 0.8, bump=0.5, bump_scale=300.0, rough_var=0.06)
        for a, p in (("x", "xyz"), ("y", "yxz")):
            materials.wood("birch_" + a, p, a, {**materials.BIRCH, "seed": 3.0})
        house.PAL["cv_a"], house.PAL["cv_b"] = ((0.06, 0.12, 0.12), 0.75), ((0.45, 0.17, 0.09), 0.75)
        self.bed()
        self.linen()
        # beside it
        for s in (-1, 1):
            x = CX + s * 1150.0
            drawers(H, f"NIGHT{s}", at(x, -20, 0), 460.0, 400.0, 520.0, "walnut_x", nx=1)
        self.lampR = table_lamp(H, "LAMP_R", 1090.0, -210.0, 520.0, "clayp")
        self.lampL = table_lamp(H, "LAMP_L", -1210.0, -210.0, 520.0, "clayp")
        H.put("NBOOK", [(q, ["cv_b", "pages"].index(m)) for q, m in LV.book(178, 124, 22, "cv_b")], ["cv_b", "pages"], at(1215, -300, 520) @ rotz(-18))
        O("NCUP", [(geo.lathe([(0, 0), (27, 0), (34, 6), (41, 50), (42, 78), (39.5, 78), (38.5, 50), (30, 10), (0, 8)], 64), 0)], ["speck"], (955, -320, 520), smooth=60)
        M = at(self.XR - 26, -1560, 0) @ rotz(-90)
        drawers(H, "DRESSER", M, 1240.0, 470.0, 800.0, "walnut_x")
        H.put("DVASE", [(geo.lathe([(0, 0), (50, 0), (54, 4), (74, 52), (77, 108), (54, 182), (34, 220), (32, 236), (40, 252), (36, 254), (28, 236), (29, 220), (0, 200)], 96), 0)], ["speck"], M @ at(390, -235, 800), 60)
        z = 800.0
        for i, (w, d, h, a, c) in enumerate(((250, 176, 26, 12, "cv_a"), (226, 160, 22, 5, "cv_b"))):
            H.put(f"DBOOK{i}", [(q, [c, "pages"].index(m)) for q, m in LV.book(w, d, h, c)], [c, "pages"], M @ at(-360, -235, z) @ rotz(a))
            z += h
        framed(H, "ART", at(CX, -2, 1690), 1100.0, 700.0, 0.80, 0.74, seed=7.3)
        H.put("RUG", [(bx((-1250, -950, 0.5), (1250, 950, 13), 6, 3), 0)] + [(C.tube([(s * 1248, y, 6), (s * 1275, y + 3 * math.sin(y), 3), (s * 1296, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-940, 945, 11)], ["rugb"], at(CX, -1800, 0))

    # -------------------------------------------------- the bed
    def group(self, name, obs):
        e = bpy.data.objects.new(name, None)
        self.col.objects.link(e)
        for o in obs:
            o.parent = e
        return e

    def bed(self):
        O = self.H.ob
        w = BW
        # head: a wool panel in channels on two walnut posts, a slot plate in each
        O("HEAD", [(bx((-w / 2 - 60, -92, 392), (w / 2 + 60, -2, 1130), 30, 6), 0)] + [(bx((-w / 2 - 52 + i * (w + 104) / 6 + 1, -124, 402), (-w / 2 - 52 + (i + 1) * (w + 104) / 6 - 1, -56, 1122), 27, 6), 0) for i in range(6)], ["oatw"], (CX, -20, 0), smooth=60)
        for s in (-1, 1):
            x = CX + s * RX
            q = bx((x - 34, YH + 3, 0), (x + 34, -30, 408), 3, 3)
            q = geo.boolean_diff(geo.temp_object(q, "post"), [pocket(x, YH + 3, HK)])
            O(f"HPOST{s}", [(q, 0)], ["walnut_z"])
            O(f"HSLOT{s}", slots(x, YH, HK), ["steelp"], smooth=0)
        O("HCROSS", [(bx((CX - RX + 34, -84, 210), (CX + RX - 34, -56, 330), 3), 0)], ["walnut_x"])
        # rails: walnut, a ledge inside, hooks at the head end, a slot plate at the foot end, two legs
        self.rails = {}
        for s in (-1, 1):
            x = CX + s * RX
            q = geo.boolean_diff(geo.temp_object(bx((x - RT / 2, YR + 3, Z0), (x + RT / 2, YH - 3, Z1), 3, 3), "rail"), [pocket(x, YR + 3, HK)])
            obs = [O(f"RAIL{s}", [(q, 0)], ["walnut_y"])]
            xi = x - s * RT / 2
            a, b = sorted((xi, xi - s * 22))
            obs.append(O(f"LEDGE{s}", [(bx((a, YR + 30, LEDGE - 30), (b, YH - 34, LEDGE), 2), 0)], ["birch_y"]))
            sc = []
            for i in range(9):
                p = geo.lathe([(0, 0), (4.2, 0), (4.0, 1.4), (2.4, 2.4), (0, 2.5)], 32)
                geo.transform(p, Matrix.Rotation(math.radians(-90 * s), 4, "Y"))
                sc.append((T._moved(p, (xi - s * 22, YH - 80 - i * 233, LEDGE - 15)), 0))
            obs.append(O(f"LSCREW{s}", sc, ["steelp"], smooth=40))
            obs.append(O(f"RHOOK{s}", hooks(x, YH - 0.2, HK), ["steelp"], smooth=0))
            obs.append(O(f"RSLOT{s}", slots(x, YR, HK), ["steelp"], smooth=0))
            obs.append(O(f"RLEG{s}", [(cyl(x - s * 22, y, 13 if y < -850 else 0, Z0 + 2, 17, 26), 0) for y in (YH - 120, YR + 110)] + [(bx((min(x, x - s * 50) - 4, y - 32, Z0 - 0.5), (max(x, x - s * 50) + 4, y + 32, Z0 + 12), 2), 0) for y in (YH - 120, YR + 110)], ["walnut_z"], smooth=40))
            self.rails[s] = self.group(f"RAIL_G{s}", obs)
        O("BEAM", [(bx((CX - 28, YR + 26, LEDGE - 62), (CX + 28, YH - 6, LEDGE), 3), 0)], ["birch_y"])
        O("BEAMLEG", [(cyl(CX, y, 13 if y < -850 else 0, LEDGE - 60, 16, 22), 0) for y in (-420, -1120, -1820)], ["rubber"])
        # foot
        f = [O("FOOT", [(bx((CX - w / 2, YR - 38, Z0), (CX + w / 2, YR - 3.2, Z1), 5, 4), 0)], ["walnut_x"])]
        f.append(O("FHOOK", hooks(CX - RX, YR - 0.2, HK) + hooks(CX + RX, YR - 0.2, HK), ["steelp"], smooth=0))
        self.foot = self.group("FOOT_G", f)
        # slats: two frames
        self.slat = {}
        for k, x0, x1 in (("sl", CX - BW / 2 + RT + 4, CX - 2), ("sr", CX + 2, CX + BW / 2 - RT - 4)):
            y0, y1 = YR + 28, YH - 39
            fr = [(bx((a, y0, LEDGE), (a + 32, y1, LEDGE + 34), 2), 0) for a in (x0, x1 - 32)]
            fx = [(bx((x0 + 32, a, LEDGE + 1), (x1 - 32, a + 26, LEDGE + 33), 2), 0) for a in (y0, y1 - 26)]
            sl, cap = [], []
            n = 14
            for i in range(n):
                y = y0 + 52 + i * (y1 - y0 - 104) / (n - 1)
                sb, m, rows = bmesh.new(), 24, []
                for j in range(m + 1):
                    u = j / m
                    xx, up = x0 + 12 + (x1 - x0 - 24) * u, 8.0 * math.sin(math.pi * u)          # sprung: a low arch
                    rows.append([sb.verts.new((xx, yy, LEDGE + 37 + zz + up)) for yy, zz in ((y - 34, 1), (y - 33, 0), (y + 33, 0), (y + 34, 1), (y + 34, 8), (y + 33, 9), (y - 33, 9), (y - 34, 8))])
                for a, b in zip(rows, rows[1:]):
                    for c in range(8):
                        sb.faces.new((a[c], a[(c + 1) % 8], b[(c + 1) % 8], b[c]))
                sb.faces.new(rows[0][::-1])
                sb.faces.new(rows[-1])
                bmesh.ops.recalc_face_normals(sb, faces=sb.faces)
                sl.append((sb, 0))
                for a, b in ((x0 + 3, x0 + 40), (x1 - 40, x1 - 3)):
                    cap.append((bx((a, y - 39, LEDGE + 33.5), (b, y + 39, LEDGE + 49.5), 3, 3), 0))
            obs = [O("FR_" + k, fr, ["birch_y"]), O("FX_" + k, fx + sl, ["birch_x"], smooth=40), O("CP_" + k, cap, ["rubber"])]
            self.slat[k] = self.group("SLAT_" + k, obs)
        # mattress: a knitted top and bottom, a grey band, piping
        x0, x1, y0, y1, zb = CX - 786, CX + 786, YR + 24, YH - 45, LEDGE + 55
        r = 85.0

        def outline(g, m=10):
            p = []
            for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
                for i in range(m + 1):
                    a = math.radians(a0 + 90 * i / m)
                    p.append((cx + (r + g) * math.cos(a), cy + (r + g) * math.sin(a)))
            return p
        band = geo.extrude_z(outline(-2.0), zb + 12, zb + 218)
        pipe = [C.tube([(*q, z) for q in (lambda o: o + o[:1])(outline(1.0))], 6, 10) for z in (zb + 14, zb + 216)]
        self.matt = self.group("MATT_G", [O("MATT_T", [(bx((x0 + 7, y0 + 7, zb), (x1 - 7, y1 - 7, zb + 232), 48, 10), 0)] + [(p, 0) for p in pipe], ["tick"], smooth=80), O("MATT_B", [(band, 0)], ["tickg"], smooth=60)])
        self.mtop = zb + 232

    def linen(self):
        H, O, z, w, L = self.H, self.H.ob, self.mtop, BW, 2060.0
        made = []
        o = O("DUVET", [(cloth(w + 20, L - 498, 300, 3, 96, 84), 0)], ["cot"], (CX, -620, z + 16), smooth=80)
        m = o.modifiers.new("t", "SOLIDIFY")
        m.thickness, m.offset = 0.034, 1
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        made.append(o)
        o = O("THROW", [(cloth(w + 70, 460, 300, 8, 90, 34), 0)], ["tealw"], (CX, -1590, z + 84), smooth=80)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.014
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        made.append(o)
        for i, (x, y, mm, tl, zz, sz) in enumerate(((-400, -215, "cot", 58, 216, 700), (400, -215, "cot", 58, 216, 700), (-360, -345, "oatw", 56, 186, 560), (360, -345, "oatw", 56, 186, 560), (0, -450, "coralw", 56, 156, 430))):
            made.append(H.put(f"PILLOW{i}", [(pillow(sz, 430 if i < 4 else 300, 170, i + 9, 48), 0)], [mm], at(CX + x, y, z + zz) @ Euler((math.radians(tl), 0, 0)).to_matrix().to_4x4(), 80))
        self.made = made

    def lights(self):
        self.box = [studio.area("Metal", p, t, 0.35, 1, (1.0, 0.96, 0.90), size_y=0.35, collection=self.col) for p, t in (((0.25, -0.75, 0.75), (XR_ * MM, YH * MM, HK * MM)), ((0.15, -1.55, 0.8), (XR_ * MM, YR * MM, HK * MM)))]
        g = bpy.data.objects
        for a, n in zip(self.box, ("RHOOK1", "RSLOT1")):
            a.visible_camera = False
            self.only(a, [g[k] for k in ("RHOOK1", "HSLOT1", "RSLOT1", "FHOOK")], "Metal" + n)
        # the foot corner is in the bed's own shade: a white card beside the lens
        self.card = studio.area("Card", (0.05, -1.75, 0.95), (0.74, -2.15, 0.25), 0.5, 0, (1.0, 0.94, 0.86), size_y=0.5, spread=140, collection=self.col)
        self.card.visible_camera = self.card.visible_glossy = False

    def groups(self):
        return dict(RAIL=(2, 31, [self.rails[1]]), FOOT=(26, 114, [self.foot]), SL=(112, 196, [self.slat["sl"]]), SR=(140, 220, [self.slat["sr"]]), MATT=(190, 288, [self.matt]))

    # -------------------------------------------------- where everything is at frame f
    def pose_parts(self, f):
        L = lambda k: R[k].left(f)                                                              # noqa: E731
        out = []
        for o, y, z in ((self.rails[1], L("rail_in"), L("rail_dn")), (self.foot, L("foot_fly") + L("foot_in"), L("foot_dn")), (self.slat["sl"], L("sl_fly"), L("sl_dn")), (self.slat["sr"], L("sr_fly"), L("sr_dn")), (self.matt, L("mt_fly"), L("mt_dn"))):
            o.location = Vector((0, -y, z)) * MM
            out.append((o, "location"))
        for o in self.made:
            o.hide_render = f < LINEN
            out.append((o, "hide_render"))
        for o, t in ((self.lampR, 365), (self.lampL, 392)):
            o.data.energy = 1e-4 + 14.0 * C.span(f, t, t + 6)
            out.append((o.data, "energy"))
        for a, e in zip(self.box, (1 - C.span(f, 40, 60), C.span(f, 55, 75) * (1 - C.span(f, 120, 140)))):
            a.data.energy = 1e-6 + 1.2 * e
            out.append((a.data, "energy"))
        self.card.data.energy = 1e-6 + 2.0 * C.span(f, 50, 76) * (1 - C.span(f, 118, 140))
        return out + [(self.card.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Two)
