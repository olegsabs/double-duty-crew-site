"""The teenager's room: the desk chair goes onto its gas lift, a plug closes the hook rail, the bag is hung and swings.
python3 teen.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roombase as B
from roombase import MM, C, LV, T, Matrix, Vector, at, bx, cyl, geo, materials, planb, room, rotz, studio
import bmesh
import bpy
from mathutils import Euler, noise

import house
import takes
from house import cloth, pillow
from physics import FPS, G, Run

HERE = os.path.dirname(os.path.abspath(__file__))
TAPER = 30.0                                                  # so much of the piston's cone is in the socket when it wedges
SWING0, SWING_T, SWING_D, SWING_A = 246, 29.9, 34.0, 5.5      # hung at this frame; period and decay in frames; degrees

R = dict(
    seat=Run((3, 0), (8, 1.0), (16, 1.0), (20, 0.5), (27, 0.35), dist=45.0),   # 15 mm free, 30 on the cone, steel wedges on steel
    turn=Run((29, 0), (33, 1.0), (88, 0), dist=40.0),                          # a push of the hand, then only the bearing's friction: an even loss of speed
    plug=Run((150, 0), (154, 1.0), (158, 0.6), (166, 0.6), (169, 0.3), dist=14.0),
    bag_fly=Run((172, 0), (184, 1.0), (198, 1.0), (214, 0), dist=780.0), bag_in=Run((217, 0), (222, 1.0), (229, 1.0), (235, 0), dist=120.0), bag_dn=Run((237, 0), (240, 1.0), (246, 0.45), dist=40.0),
)


def swing(f):
    t = f - SWING0
    return SWING_A * math.exp(-t / SWING_D) * math.sin(math.tau * t / SWING_T) if t > 0 else 0.0


def check_motion():
    for k in ("seat", "plug", "bag_fly", "bag_in", "bag_dn"):
        assert R[k].accel() < 0.45 * G, f"{k} {R[k].accel() / G:.2f}"
    for k in ("seat", "bag_dn"):
        assert (R[k].t1 - R[k].t0) / FPS > (2 * R[k].dist / G) ** 0.5
    # a rigid body 450 high hung 335 above its middle: T = 2 pi sqrt((l^2 + (h^2 + w^2) / 12) / (g l))
    ln = 335.0
    per = math.tau * math.sqrt((ln * ln + (450.0 ** 2 + 330.0 ** 2) / 12) / (G * ln)) * FPS
    assert abs(per - SWING_T) < 1.2, per
    return True


XR = 2050.0
CHX, CHY, CHA = 990.0, -1010.0, 196.0                         # the chair
RZ, RY0, RY1 = 1560.0, -1580.0, -720.0                        # hook rail on the right wall
PEGS = (-1380.0, -1180.0, -980.0, -780.0)
BAG_ON = 140                                                  # carried into the room while neither it nor its shadow is in the picture
BAGY, CAPY = -980.0, -1380.0
PLUGY = -1520.0
FACE = XR - 24.0

K1 = dict(at=room(CHX, CHY, 412), az=-30.0, el=-9.0, w=0.28, lens=90, fstop=18)
K2 = dict(at=room(990, -1010, 560), az=-24.0, el=14.0, w=1.60, lens=50, fstop=11)
K3 = dict(at=room(FACE, PLUGY, RZ + 24), az=17.0, el=6.0, w=0.14, lens=90, fstop=18)
K4 = dict(at=room(1990, -1050, 1380), az=62.0, el=8.0, w=1.35, lens=50, fstop=8)
K9 = dict(at=room(-50, -150, 850), az=-2.0, el=7.5, w=4.60, lens=35, fstop=8)
K8 = dict(K9, w=3.8)


def soft(a, b, c, n=3.4, seed=0, sub=6, wide=0.08, lump=0.012):
    """A stuffed body: a rounded box without a flat in it, wider at the bottom, with a little life in the cloth."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        r = (abs(d.x / a) ** n + abs(d.y / b) ** n + abs(d.z / c) ** n) ** (-1 / n)
        p = d * r
        k = 1 + lump * noise.noise(Vector((p.x * 0.010, p.y * 0.010, p.z * 0.010 + seed))) * 2 + 0.5 * lump * noise.noise(Vector((p.x * 0.03, p.y * 0.03, p.z * 0.022 + seed + 7)))
        v.co = Vector((p.x * (1 - wide * p.z / c) * k, p.y * (1 - wide * p.z / c) * k, p.z * k))
    return bm


def cloth_life(bm, w, h, amp=13.0):
    """Folds pressed into a stuffed canvas body, a seam down each side of its front."""
    bm.normal_update()
    mv = []
    for v in bm.verts:
        x, y, z = v.co
        u, t = x / w, z / h
        d = 0.55 * amp * noise.noise(Vector((x * 0.0075, y * 0.008, z * 0.0085 + 3.1)))                # heavy canvas over books: broad and shallow
        edge = min(1.0, max(0.0, (abs(u) - 0.55) / 0.35))                                          # short puckers where the panel is sewn to the piping, dying out inwards
        d += 0.16 * amp * edge * math.sin(z * 0.115 + 1.6 * noise.noise(Vector((z * 0.02, 7.0, x * 0.01)))) * (0.6 + 0.8 * noise.noise(Vector((z * 0.013, 2.0, u))))
        for a, c, k in ((-0.42, 0.05, 1.0), (0.38, 0.22, 0.8)):                                    # two sags that hang from the handle's ends
            line = u - a * (1 - t) * 0.9 - c * (1 - t) ** 2
            d -= 0.22 * amp * k * math.exp(-(line / 0.10) ** 2) * min(1.0, max(0.0, t + 0.15) * 1.6)
        if y < 0:
            d -= 2.8 * math.exp(-((abs(x) - w * 0.62 - 0.03 * z) / 3.4) ** 2)
        mv.append((v, v.co + v.normal * d))
    for v, p in mv:
        v.co = p
    return bm


def rim(a, c, n=3.4, wide=0.08, y=0.0, m=120, part=(0.0, 1.0)):
    """The outline of that body seen from the front, for a zip or a piping."""
    out = []
    for i in range(m + 1):
        t = math.tau * (part[0] + (part[1] - part[0]) * i / m)
        d = (math.sin(t), math.cos(t))
        r = (abs(d[0] / a) ** n + abs(d[1] / c) ** n) ** (-1 / n)
        x, z = d[0] * r, d[1] * r
        out.append((x * (1 - wide * z / c), y, z))
    return out


def picture(name, file, w, h):
    """What a screen shows; the object's "on" lights it. Off, it is a dark semi-matt panel."""
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    x, _y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    t = g.add("ShaderNodeTexImage", {"image": bpy.data.images.load(os.path.join(HERE, file))}, Vector=g.comb(g.math("ADD", g.math("DIVIDE", x, w * MM), 0.5), g.math("ADD", g.math("DIVIDE", z, h * MM), 0.5), 0.0)).outputs["Color"]
    g.set(b, "Base Color", (0.004, 0.004, 0.005, 1))
    g.set(b, "Roughness", 0.27)
    g.set(b, "Specular IOR Level", 0.30)
    g.set(b, "Emission Color", t)
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, 1.3))
    materials._made[name] = m


def above_cap(keys):
    """On its way to the plug the lens comes in high and looks at the rail early: the cap stays below, not in its face."""
    keys[-3].update(f=110, at=room(1420, -1120, 860), w=1.55)
    keys[-2].update(f=130, at=room(FACE - 60, PLUGY + 40, RZ + 70), el=19.0, w=0.62)
    return keys


class Teen(B.Base):
    NAME = "teen"
    XL, XR = -2150.0, XR
    WALL = (0.42, 0.47, 0.45)
    SUN = Vector((0.985, 0.075, -0.115)).normalized()
    END = 419
    SUNSET = (334, 374)
    KEYS = ([dict(K1, f=0)] + planb._move(29, K1, 78, K2, 1) + above_cap(planb._move(90, K2, 148, K3, 2)) + planb._move(172, K3, 212, K4, 1) + planb._move(272, K4, 332, K8, 2) + [dict(K9, f=396), dict(K9, w=4.57, f=END)])
    TALL = ([0, 29, 78, 90, 148, 172, 212, 272, 332, END], [0.60, 0.60, 0.66, 0.66, 0.55, 0.55, 0.64, 0.64, 0.90, 0.90])
    TALL_SIDE = ([0, 272, 332, END], [0.0, 0.0, -0.02, -0.02])

    def dusk(self, f):
        q = super().dusk(f)                                                                      # the evening keeps more of the sky and the hall: the bed and the shelves stay readable
        return dict(q, sky=1 - 0.52 * (1 - q["sky"]) / 0.70, hall=1 - 0.40 * (1 - q["hall"]) / 0.66)

    def build(self):
        H = self.H
        LV.woven("rugo", (0.34, 0.285, 0.215), (0.50, 0.43, 0.335), 150.0, 0.0060, 0.2)
        LV.woven("denim", (0.055, 0.095, 0.15), (0.115, 0.175, 0.255), 900.0)
        LV.woven("navyw", (0.022, 0.038, 0.066), (0.048, 0.078, 0.122), 1100.0, 0.0008)
        LV.woven("mustw", (0.37, 0.195, 0.035), (0.54, 0.315, 0.085), 1100.0, 0.0008)
        LV.woven("coralw", (0.40, 0.115, 0.06), (0.56, 0.20, 0.115), 1000.0)
        LV.woven("tealw", (0.020, 0.070, 0.066), (0.045, 0.125, 0.118), 900.0)
        LV.woven("tealc", (0.016, 0.062, 0.058), (0.052, 0.145, 0.135), 700.0, 0.0012, 0.15)
        LV.woven("canvasm", (0.43, 0.235, 0.050), (0.50, 0.280, 0.066), 520.0, 0.0024, 0.10)
        LV.woven("canvasn", (0.028, 0.047, 0.080), (0.046, 0.073, 0.114), 520.0, 0.0024, 0.10)
        materials.simple("thread", (0.42, 0.40, 0.34), 0.8)
        LV.woven("cot", (0.68, 0.655, 0.61), (0.78, 0.755, 0.71), 2600.0, 0.0004, 0.15)
        LV.woven("oatw", (0.38, 0.32, 0.245), (0.54, 0.47, 0.375), 900.0)
        LV.speckled("speck")
        S = materials.simple
        S("chrome", (0.74, 0.74, 0.74), 0.10, metallic=1.0)
        S("nylon", (0.022, 0.022, 0.024), 0.42, bump=0.25, bump_scale=1800.0)
        S("powder", (0.030, 0.030, 0.032), 0.50, bump=0.35, bump_scale=2200.0)
        S("galv", (0.36, 0.37, 0.38), 0.40, metallic=0.6)
        S("tyre", (0.07, 0.07, 0.072), 0.6)
        S("zincp", (0.60, 0.59, 0.56), 0.28, metallic=1.0)
        S("snow2", (0.66, 0.64, 0.60), 0.38, bump=0.2, bump_scale=80.0)
        S("clayp", (0.36, 0.15, 0.085), 0.8, bump=0.5, bump_scale=300.0, rough_var=0.06)
        S("leather", (0.20, 0.085, 0.035), 0.5, bump=0.6, bump_scale=350.0)
        S("grease", (0.35, 0.30, 0.20), 0.15)
        S("globe", (0.05, 0.16, 0.16), 0.35)
        for a, p in (("x", "xyz"), ("y", "yxz"), ("z", "zxy")):
            materials.wood("oak_" + a, p, a, {**materials.BIRCH, "seed": 5.0})
        for k, c in dict(teal=(0.035, 0.13, 0.125), must=(0.50, 0.28, 0.06), coral=(0.50, 0.14, 0.07), oat=(0.56, 0.48, 0.37), navy=(0.035, 0.06, 0.10)).items():
            house.PAL["cv_" + k] = (c, 0.72)
        picture("game", "game.png", 940.0, 530.0)
        self.chair()
        self.rail()
        self.bag()
        self.desk()
        self.bookcase()
        self.bed()
        H.put("RUG", [(bx((-950, -750, 0.5), (950, 750, 13), 6, 3), 0)] + [(C.tube([(s * 948, y, 6), (s * 975, y + 3 * math.sin(y), 3), (s * 996, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-740, 745, 11)], ["rugo"], at(-440, -1750, 0))

    # -------------------------------------------------- things
    def chair(self):
        H = self.H
        M = at(CHX, CHY, 0)
        zp = 425.0                                                                          # the piston's top
        # base: hub, five arms, twin-wheel casters
        base = [(geo.lathe([(26, 62), (40, 62), (43, 68), (41, 118), (36, 134), (31, 140), (26, 140)], 96, closed=True), 0)]
        wheels = []
        for i in range(5):
            a = i * 72 + 17
            arm = bmesh.new()
            rows = []
            for j in range(13):
                u = j / 12
                x, zt, hw, th = 30 + 262 * u, 124 - 40 * u ** 1.4, 25 - 9 * u, 40 - 18 * u
                rows.append([arm.verts.new(p) for p in ((x, -hw, zt - th), (x, -hw, zt - 7), (x, -hw + 7, zt), (x, hw - 7, zt), (x, hw, zt - 7), (x, hw, zt - th))])
            for p, q in zip(rows, rows[1:]):
                for k in range(6):
                    arm.faces.new((p[k], p[(k + 1) % 6], q[(k + 1) % 6], q[k]))
            arm.faces.new(rows[0][::-1])
            arm.faces.new(rows[-1])
            bmesh.ops.recalc_face_normals(arm, faces=arm.faces)
            geo.transform(arm, Matrix.Rotation(math.radians(a), 4, "Z"))
            base.append((arm, 0))
            turn = Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation((276, 0, 0)) @ Matrix.Rotation(math.radians(40 + 63 * i), 4, "Z")
            for s in (-1, 1):
                w = geo.lathe([(0, 0), (22, 0), (25, 2.5), (25, 13), (22, 15.5), (8, 16.5), (0, 16.5)], 64)
                geo.transform(w, turn @ Matrix.Translation((14, s * 5.5, 25)) @ Matrix.Rotation(math.radians(-90 * s), 4, "X"))
                wheels.append((w, 1))
            hood = geo.lathe([(0, -5), (27.5, -5), (27.5, 5), (0, 5)], 64)
            geo.transform(hood, turn @ Matrix.Translation((14, 0, 27)) @ Matrix.Rotation(math.radians(90), 4, "X"))
            stem = geo.cylinder(8, 40, 72, 32)
            geo.transform(stem, turn)
            wheels += [(hood, 0), (stem, 0)]
        H.put("CH_BASE", base + wheels, ["nylon", "tyre"], M, 40)
        H.put("CH_COL", [(geo.lathe([(0, 66), (25, 66), (25, 286), (23.5, 289), (15.5, 289), (0, 289)], 96), 0)], ["powder"], M, 40)
        cone = [(14.0, zp - 40), (13.0, zp - 2.5), (12.2, zp - 0.6), (10.5, zp), (4.2, zp), (4.2, zp - 1.5), (3.6, zp - 1.5), (3.6, zp + 3.5), (2.6, zp + 4.5), (0, zp + 4.5)]
        H.put("CH_PIN", [(geo.lathe([(0, 280), (14.0, 280)] + cone, 128), 0)], ["chrome"], M, 35)
        # seat, back and the plate under them: one piece
        self.seat = bpy.data.objects.new("SEAT_ROOT", None)
        self.col.objects.link(self.seat)
        z0 = zp - TAPER
        sock = geo.lathe([(14.05, z0 - 1), (15.2, z0 - 1.4), (21.0, z0 - 1.4), (22.0, z0), (22.0, z0 + 34), (13.05, z0 + 34), (13.05, z0 + 31)], 96, closed=True)
        ph = z0 + 33
        plate = [(bx((-92, -118, ph), (92, 118, ph + 4), 1.8, 2), 0), (bx((-70, -96, ph - 16), (-66, 96, ph + 2), 1.5, 2), 0), (bx((66, -96, ph - 16), (70, 96, ph + 2), 1.5, 2), 0), (bx((-69, -97, ph - 16), (69, -93, ph + 2), 1.5, 2), 0), (sock, 0)]
        for s in (-1, 1):                                                                   # webs that hold the tube
            plate.append((bx((s * 45 - 24, -2, ph - 15), (s * 45 + 24, 2, ph + 1), 0.8), 0))
            plate.append((bx((-2, s * 56 - 38, ph - 15), (2, s * 56 + 38, ph + 1), 0.8), 0))
        bolts = []
        for a in (-1, 1):
            for c in (-1, 1):
                q = geo.lathe([(0, 0), (11, 0), (11, 1.6), (6.8, 1.6), (6.6, 5.4), (5.9, 6.2), (3.2, 6.2), (3.2, 3.4), (0, 3.4)], 48)
                geo.transform(q, Matrix.Rotation(math.radians(180), 4, "X"))
                bolts.append((T._moved(q, (a * 82, c * 104, ph)), 0))
        knob = geo.lathe([(0, 0), (9, 0), (9, 26), (22, 28), (24, 32), (24, 52), (20, 56), (0, 57)], 64)
        geo.transform(knob, Matrix.Rotation(math.radians(90), 4, "X"))
        lever = [(C.tube([(60, 40, ph - 9), (150, 44, ph - 11), (215, 46, ph - 6)], 4), 0), (bx((205, 34, ph - 11), (262, 58, ph - 2), 3.5, 3), 1)]
        parts = [H.put("CH_PLATE", plate, ["galv"], Matrix(), 40), H.put("CH_BOLTS", bolts, ["zincp"], Matrix(), 40), H.put("CH_KNOB", [(T._moved(knob, (0, -97, ph - 8)), 0)], ["nylon"], Matrix(), 40), H.put("CH_LEVER", lever, ["chrome", "nylon"], Matrix(), 50)]
        parts.append(H.put("CH_SHELL", [(bx((-238, -238, ph + 4), (238, 228, ph + 19), 7, 4), 0)], ["nylon"], Matrix(), 50))
        cush = bx((-245, -245, ph + 17), (245, 235, ph + 92), 34, 8)
        for v in cush.verts:                                                                # dished where one sits, the front edge falls away
            if v.co.z > ph + 60:
                v.co.z -= 9 * math.exp(-((v.co.x / 150) ** 2 + ((v.co.y - 20) / 140) ** 2)) + 12 * max(0.0, (-v.co.y - 150) / 95) ** 2
        parts.append(H.put("CH_SEAT", [(cush, 0)], ["coralw"], Matrix(), 80))
        bar = bmesh.new()                                                                   # the bow that carries the back
        path = [(ph - 6, 60), (ph - 7, 150), (ph - 4, 225), (ph + 14, 272), (ph + 60, 292), (ph + 150, 298), (ph + 330, 312)]
        rows = []
        for i, (z, y) in enumerate(path):
            z2, y2 = path[min(i + 1, len(path) - 1)]
            z1, y1 = path[max(i - 1, 0)]
            t = Vector((y2 - y1, z2 - z1)).normalized()
            nrm = Vector((-t.y, t.x)) * 4
            rows.append([bar.verts.new((x, y + nrm.x * s, z + nrm.y * s)) for x, s in ((-24, -1), (24, -1), (24, 1), (-24, 1))])
        for p, q in zip(rows, rows[1:]):
            for k in range(4):
                bar.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]))
        bar.faces.new(rows[0][::-1])
        bar.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bar, faces=bar.faces)
        o = H.put("CH_BAR", [(bar, 0)], ["powder"], Matrix(), 60)
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = 0.0012, 2
        parts.append(o)
        back = bx((-215, -34, 0), (215, 34, 470), 32, 8)
        for v in back.verts:
            v.co.y += 26 * (v.co.x / 215) ** 2 * -1
        geo.transform(back, Matrix.Rotation(math.radians(-7), 4, "X"))
        parts.append(H.put("CH_BACK", [(T._moved(back, (0, 262, ph + 165)), 0)], ["coralw"], Matrix(), 80))
        for o in parts:
            o.parent = self.seat

    def rail(self):
        H = self.H
        holes, plugs, screws = [], [], []
        for y in (PLUGY, RY1 - 60.0):
            for dz in (-24, 24):
                q = geo.cylinder(5.0, -9, 3, 48)
                geo.transform(q, Matrix.Rotation(math.radians(-90), 4, "Y"))
                holes.append(geo.temp_object(T._moved(q, (FACE, y, RZ + dz)), "h"))
                s = geo.lathe([(0, 0), (4.4, 0), (4.2, 1.4), (2.6, 2.4), (0, 2.6)], 32)
                geo.transform(s, Matrix.Rotation(math.radians(-90), 4, "Y"))
                screws.append((T._moved(s, (FACE + 9, y, RZ + dz)), 0))
                p = geo.lathe([(0, -6), (4.5, -6), (4.93, -5.5), (4.93, -0.5), (4.6, 0), (0, 0)], 64)
                geo.transform(p, Matrix.Rotation(math.radians(-90), 4, "Y"))
                plugs.append(((y, dz), p))
        bd = geo.boolean_diff(geo.temp_object(bx((FACE, RY0, RZ - 48), (XR, RY1, RZ + 48), 5, 4), "rail"), holes)
        H.ob("RAIL", [(bd, 0)], ["oak_y"])
        H.ob("RSCREWS", screws, ["zincp"], smooth=40)
        rest = []
        for (y, dz), p in plugs:
            if y == PLUGY and dz > 0:
                self.plug = H.ob("PLUG", [(p, 0)], ["oak_y"], (FACE, y, RZ + dz))
                self.plug["grain_offset"] = (0.0, 0.3, 0.0)
            else:
                rest.append((T._moved(p, (FACE, y, RZ + dz)), 0))
        H.ob("PLUGS", rest, ["oak_y"])
        for i, y in enumerate(PEGS):
            q = geo.lathe([(0, -6), (10.5, -6), (10.5, 2), (9.5, 6), (9.5, 62), (13, 68), (14, 74), (13, 80), (9, 83), (0, 83.5)], 64)
            geo.transform(q, Matrix.Rotation(math.radians(90 - 16), 4, "X"))                   # out of the rail and a little up
            H.put(f"PEG{i}", [(q, 0)], ["brassy"], at(FACE, y, RZ - 8) @ rotz(-90), 40)
            r = geo.lathe([(9, 0), (17, 0), (17, 2), (15.5, 3.2), (9, 3.2)], 64, closed=True)
            geo.transform(r, Matrix.Rotation(math.radians(90), 4, "X"))
            H.put(f"ROSE{i}", [(r, 0)], ["brassy"], at(FACE, y, RZ - 8) @ rotz(-90), 40)
        self.cap()

    def cap(self):
        """A six-panel cap hung from inside its crown on the first peg: taller in front, seams, a stitched brim."""
        prof = takes.pchip([0, 26, 52, 76, 91, 98, 99], [97, 95.5, 88, 70, 46, 14, 0])

        def skin(rr, a, up=0.0):
            """A point of the crown: rr 0 at the button, 99 at the rim; a = 0 is the front."""
            z = float(prof(rr)) + up
            front = max(0.0, math.cos(a)) ** 2
            sag = 5.0 * noise.noise(Vector((math.sin(a) * 1.9, math.cos(a) * 1.9, z * 0.022 + 4))) * min(1.0, rr / 40)
            seam = -1.6 * math.exp(-((((a / (math.pi / 3)) + 0.5) % 1 - 0.5) * math.pi / 3 * rr / 3.2) ** 2) * min(1.0, rr / 20)
            r = rr * (1 + 0.05 * front * math.sin(math.pi * min(1.0, z / 97))) + sag + seam + up * (rr / 99)
            return Vector((r * math.sin(a), -r * math.cos(a) * 1.06, z * (1 + 0.09 * front * rr / 99)))
        n, radii = 240, [2, 6, 12, 19, 26, 33, 40, 46, 52, 58, 64, 70, 76, 81, 85, 88, 91, 93.5, 95.5, 97, 98, 98.6, 99]
        c = bmesh.new()
        rows = [[c.verts.new(skin(r, math.tau * i / n)) for i in range(n)] for r in radii]
        c.faces.new(rows[0][::-1])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                c.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(c, faces=c.faces)
        eps = [r for r in radii if 5 < r < 99]
        st = []                                                                                  # two rows of thread along every seam
        for k in range(6):
            for s in (-1, 1):
                st.append((C.tube([tuple(skin(r, math.pi / 3 * k + s * 4.2 / max(r, 12), 0.4)) for r in eps], 0.42, 6), 0))
        eye = []
        for k in range(6):
            p = [skin(52 + 4.2 * math.cos(math.tau * i / 20), math.pi / 3 * (k + 0.5) + 4.2 * math.sin(math.tau * i / 20) / 52, 0.6) for i in range(20)]
            eye.append((C.tube([tuple(q) for q in p + p[:1]], 1.2, 8), 0))

        def brim(u, v, up=0.0):
            """u -1..1 across, v 0 at the crown .. 1 at the edge: a curved peak."""
            a = u * math.radians(66)
            ln = 72.0 * math.cos(u * math.pi / 2) ** 0.55 if abs(u) < 1 else 0.0
            p = skin(99, a)
            q = Vector((p.x * 0.985, p.y * 0.985 - ln * v, 1.0))
            q.z += -5.0 * v - 0.0021 * q.x * q.x * (0.35 + 0.65 * v) + up
            return q
        v0, m, rw = bmesh.new(), 64, []
        for j in range(15):
            rw.append([v0.verts.new(brim(2 * i / m - 1, j / 14)) for i in range(m + 1)])
        for a, b in zip(rw, rw[1:]):
            for i in range(m):
                v0.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bmesh.ops.remove_doubles(v0, verts=v0.verts, dist=0.05)
        bmesh.ops.recalc_face_normals(v0, faces=v0.faces)
        rowsb = [(C.tube([tuple(brim(2 * i / m - 1, v, up)) for i in range(2, m - 1)], 0.36, 6), 0) for v in (0.22, 0.40, 0.58, 0.76, 0.93) for up in (2.4,)]
        M = at(FACE - 60, CAPY, RZ - 72) @ rotz(-90) @ Matrix.Rotation(math.radians(58), 4, "X")
        put = self.H.put
        o = put("CAP", [(c, 0)], ["tealc"], M, 70)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0018
        o = put("CAP_BRIM", [(v0, 0)], ["navyw"], M, 70)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0034
        o.modifiers["t"].offset = 0.0
        put("CAP_ST", st + rowsb, ["thread"], M, 70)
        put("CAP_EYE", eye + [(geo.lathe([(0, 94), (8, 95.5), (8.6, 98), (6, 101), (0, 102)], 40), 0)], ["navyw"], M, 70)

    def bag(self):
        """One stiff body for the swing; the empty it hangs from sits on the peg's axis."""
        H = self.H
        self.hang = bpy.data.objects.new("BAG_ROOT", None)
        self.col.objects.link(self.hang)
        # local: x along the wall, y from the wall (minus is the room), z up; 0 is the peg's axis 40 mm out from the rail
        self.bag_home = at(FACE - 40, BAGY, RZ + 4) @ rotz(-90)
        w, d, h = 165.0, 88.0, 225.0
        zc, yc = -335.0, -70.0
        body = cloth_life(soft(w, d, h, 3.6, 1, sub=7), w, h)
        o = [H.put("BAG_B", [(T._moved(body, (0, yc, zc)), 0)], ["canvasm"], Matrix(), 80)]
        pk = cloth_life(soft(128, 40, 100, 3.4, 5, sub=7), 200.0, 100, 4.0)
        o.append(H.put("BAG_P", [(T._moved(pk, (0, yc - 82, zc - 92)), 0)], ["canvasn"], Matrix(), 80))
        z1 = [Vector(p) + Vector((0, yc - 22, zc)) for p in rim(w + 1.5, h + 1.5, 3.6, part=(-0.36, 0.36))]
        z2 = [Vector(p) + Vector((0, yc - 104, zc - 92)) for p in rim(118, 91, 3.4, part=(-0.27, 0.27))]
        seam = [Vector(p) + Vector((0, yc + 34, zc)) for p in rim(w - 0.5, h - 0.5, 3.6)]
        o.append(H.put("BAG_Z", [(C.tube([tuple(p) for p in z1], 3.6, 10), 0), (C.tube([tuple(p) for p in z2], 3.0, 10), 0), (C.tube([tuple(p) for p in seam], 3.2, 10), 0)], ["navyw"], Matrix(), 80))
        pull = [(bx((-4, yc - 28, zc + h - 26), (4, yc - 25, zc + h - 2), 1), 0)]
        q = [(bx((150, yc - 34, zc + 90), (158, yc - 30, zc + 118), 1), 0)]
        o.append(H.put("BAG_PULL", pull + q, ["brassy"], Matrix(), 40))
        o.append(H.put("BAG_TAG", [(bx((-34, yc - 124.5, zc - 66), (34, yc - 119.5, zc - 40), 2, 3), 0)], ["leather"], Matrix(), 40))
        # the loop: 24 mm webbing over the peg, down into the top seam
        loop, rows = bmesh.new(), []
        pts = []
        for i in range(33):
            t = math.pi * i / 32
            pts.append((30 * math.cos(t), 13.8 - 20 + 20 * math.sin(t) ** 0.8))
        pts = [(46, zc + h - 26), (43, zc + h + 8), (37, -40)] + pts + [(-37, -40), (-43, zc + h + 8), (-46, zc + h - 26)]
        for i, (x, z) in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            nx, nz = t.y, -t.x
            if nx * x + nz * (z + 40) < 0:
                nx, nz = -nx, -nz
            rows.append([loop.verts.new((x + nx * k, y, z + nz * k)) for y, k in ((-12, 0), (12, 0), (12, 2.4), (-12, 2.4))])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                loop.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        loop.faces.new(rows[0][::-1])
        loop.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(loop, faces=loop.faces)
        o.append(H.put("BAG_L", [(loop, 0)], ["navyw"], Matrix(), 60))
        # one shoulder strap seen at the side, hanging down behind
        st = [(s * (70 + 95 * math.sin(math.pi * u)), yc + 78 + 6 * math.sin(math.pi * u), zc + h - 50 - 330 * u) for s in (1,) for u in [i / 24 for i in range(25)]]
        for s in (-1, 1):
            bm, rows = bmesh.new(), []
            for x, y, z in st:
                rows.append([bm.verts.new((s * x + a, y + b, z)) for a, b in ((-22, -3), (22, -3), (22, 3), (-22, 3))])
            for a, b in zip(rows, rows[1:]):
                for k in range(4):
                    bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            o.append(H.put(f"BAG_S{s}", [(bm, 0)], ["navyw"], Matrix(), 60))
        for k in o:
            k.parent = self.hang
        self.hang.rotation_mode = "QUATERNION"

    def desk(self):
        H, O = self.H, self.H.ob
        x, y, w, d, h = 1130.0, -16.0, 1360.0, 620.0, 745.0
        O("DESK", [(bx((-w / 2, -d, h - 28), (w / 2, 0, h), 4, 4), 0)], ["oak_x"], (x, y, 0))
        x0, x1 = w / 2 - 370, w / 2 - 22
        ch = [(bx((x0, -d + 44, 60), (x1, -20, h - 28.5), 3), 0)]
        for i in range(3):
            z = 68 + i * 214
            ch.append((bx((x0 + 2, -d + 26, z), (x1 - 2, -d + 46, z + 210), 2.5, 3), 0))
            ch.append((C.tube([((x0 + x1) / 2 - 50, -d + 8, z + 160), ((x0 + x1) / 2 + 50, -d + 8, z + 160)], 4.5), 1))
            for s in (-1, 1):
                q = geo.cylinder(3.5, 0, 20, 20)
                geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                ch.append((T._moved(q, ((x0 + x1) / 2 + s * 36, -d + 28, z + 160)), 1))
        O("DESK_CH", ch, ["snow2", "brassy"], (x, y, 0))
        O("DESK_LEG", [(bx((-w / 2 + 30, a, 0), (-w / 2 + 62, a + 32, h - 28.5), 2.5), 0) for a in (-d + 30, -62)] + [(bx((-w / 2 + 33, -d + 60, h - 72), (-w / 2 + 59, -60, h - 40), 2), 0), (bx((x0 + 10, -d + 60, 0), (x1 - 10, -40, 62), 2), 0)], ["powder"], (x, y, 0))
        kx = x - 120.0
        keys = [(bx((-212, -72, 0), (212, 72, 12), 5, 3), 0)] + [(bx((-204 + i * 27.2, -62 + j * 25, 11), (-180 + i * 27.2, -40 + j * 25, 18), 2, 2), 1) for i in range(15) for j in range(5)]
        O("KEYS", keys, ["powder", "nylon"], (kx, y - 420, h + 3))
        m = soft(29, 52, 17, 2.4, 2, 5, 0.0, 0.0)
        O("MOUSE", [(T._moved(m, (0, 0, 13)), 0)], ["nylon"], (kx + 330, y - 415, h + 3), smooth=80)
        O("PAD", [(bx((-330, -160, 0), (470, 130, 3), 1.2), 0)], ["navyw"], (kx, y - 420, h + 0.2))
        for s in (-1, 1):
            cone = geo.lathe([(0, -9), (12, -7), (34, 0), (38, 2), (41, 1.5), (43, 0), (43, -3), (0, -3)], 64)
            geo.transform(cone, Matrix.Rotation(math.radians(90), 4, "X"))
            tw = geo.lathe([(0, 2), (9, 1), (14, 0), (17, 1.5), (18, 0), (18, -2), (0, -2)], 48)
            geo.transform(tw, Matrix.Rotation(math.radians(90), 4, "X"))
            O(f"SPK{s}", [(bx((-58, -130, 0), (58, 0, 212), 6, 4), 0), (T._moved(cone, (0, -130.5, 70)), 1), (T._moved(tw, (0, -130.5, 160)), 1)], ["oak_z", "nylon"], (x + s * 530, y - 50, h))
        # the lamp: a foot, two arms, a bell
        lx, ly = x - 330.0, y - 250.0
        o = [(geo.lathe([(0, 0), (70, 0), (72, 3), (72, 12), (68, 16), (10, 18), (0, 18)], 96), 0)]
        p0, p1, p2 = Vector((0, 0, 16)), Vector((-60, 20, 230)), Vector((72, -46, 400))
        o += [(C.tube([tuple(p0), tuple(p1)], 5.5, 20), 0), (C.tube([tuple(p1), tuple(p2)], 5.5, 20), 0)]
        for p in (p1, p2):
            q = geo.lathe([(0, -11), (10, -11), (11, -10), (11, 10), (10, 11), (0, 11)], 32)
            geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
            o.append((T._moved(q, p), 1))
        tilt = Matrix.Translation(p2) @ Matrix.Rotation(math.radians(-22), 4, "Y") @ Matrix.Rotation(math.radians(16), 4, "X")
        bell = geo.lathe([(16, 4), (18, 0), (20, -30), (40, -58), (68, -96), (70, -100), (68.5, -100), (38, -60), (18, -32), (16, -2)], 96, closed=True)
        geo.transform(bell, tilt)
        o.append((bell, 2))
        O("DLAMP", o, ["powder", "brassy", "cv_must"], (lx, ly, h), smooth=45)
        self.lampd = H.lamp(tuple(Vector((lx, ly, h)) + tilt @ Vector((0, 0, -66))), 0.0, 16, (1.0, 0.62, 0.32))
        # television above
        O("TV", [(bx((-485, -46, -280), (485, -14, 280), 5, 4), 0), (bx((-150, -15, -100), (150, 0, 100), 3), 0)], ["powder"], (x, 0, 1420))
        self.tvs = O("TV_SCREEN", [(geo.box((-470, -46.9, -265), (470, -45.5, 265)), 0)], ["game"], (x, 0, 1420), smooth=0)
        self.tvs["on"] = 0.0
        self.tvl = studio.area("TVglow", (x * MM, -0.10, 1.42), (x * MM, -2.0, 1.2), 0.94, 0, (0.55, 0.72, 1.0), size_y=0.53, spread=170, collection=self.col)
        self.tvl.visible_camera = self.tvl.visible_glossy = False

    def bookcase(self):
        H, O = self.H, self.H.ob
        x, w, h, d, n = -60.0, 760.0, 1880.0, 300.0, 5
        zs = [60 + i * (h - 82) / n for i in range(n + 1)]
        O("CASE_S", [(bx((k * (w / 2) - (22 if k > 0 else 0), -d, 0), (k * (w / 2) + (0 if k > 0 else 22), 0, h), 2.5, 3), 0) for k in (-1, 1)] + [(geo.box((-w / 2 + 10, -6, 40), (w / 2 - 10, -1, h - 10)), 0)], ["oak_z"], (x, -2, 0))
        O("CASE_H", [(bx((-w / 2 + 20, -d + 4, z), (w / 2 - 20, -4, z + 22), 1.5), 0) for z in zs], ["oak_x"], (x, -2, 0))
        O("TIP", [(bx((x - 15, -60, h - 2 + 22), (x + 15, 0, h + 22.2), 0.8), 0), (bx((x - 15, -2.2, h + 21), (x + 15, 0, h + 72), 0.8), 0)], ["zincp"])
        rnd, k = random.Random(8), 0
        for i, (a, e) in enumerate(((-0.94, 0.02), (-0.06, 0.92), (-0.94, -0.24), (0.02, 0.90))):
            z = zs[i + 1] + 22
            q, lim = a * (w / 2 - 22), e * (w / 2 - 22)
            while q < lim - 20:
                t, hh = rnd.uniform(16, 38), rnd.uniform(185, 262)
                c = ("cv_navy", "cv_coral", "cv_oat", "cv_teal", "cv_must")[rnd.randrange(5)]
                bk = LV.book(hh, 180 + rnd.uniform(-20, 20), t - 1.2, c)
                H.put(f"KBOOK{k}", [(b, [c, "pages"].index(m)) for b, m in bk], [c, "pages"], at(x + q, -140, z + hh / 2) @ Matrix.Rotation(math.radians(90), 4, "Y"))
                q, k = q + t, k + 1
        for s, m in ((-1, "navyw"), (1, "mustw")):
            O(f"BOX{s}", [(bx((s * 172 - 160, -d + 12, 84), (s * 172 + 160, -30, 330), 16, 5), 0), (bx((s * 172 - 32, -d + 7, 262), (s * 172 + 32, -d + 13.5, 278), 2.5), 1)], [m, "leather"], (x, -2, 0), smooth=60)
        # globe, plant
        gx, gz = x + 230.0, zs[1] + 22
        q = bmesh.new()
        bmesh.ops.create_uvsphere(q, u_segments=64, v_segments=40, radius=82)
        ring = [(94 * math.sin(a), 0, 94 * math.cos(a)) for a in [math.pi * i / 32 for i in range(33)]]
        O("GLOBE", [(T._moved(q, (0, 0, 122)), 0), (T._moved(C.tube(ring, 3, 10), (0, 0, 122)), 1), (geo.lathe([(0, 0), (56, 0), (58, 3), (56, 9), (9, 15), (7, 30), (0, 30)], 64), 1)], ["globe", "brassy"], (gx, -150, gz), smooth=60)
        px, pz = x - 190.0, zs[4] + 22
        O("POT", [(geo.lathe([(0, 0), (48, 0), (52, 3), (64, 104), (64, 110), (58, 110), (56, 96), (0, 94)], 64), 0)], ["clayp"], (px, -150, pz), smooth=45)
        bm = bmesh.new()
        for i in range(26):                                                                    # a small trailing plant: heart-shaped leaves on bent stalks
            a, r, up = rnd.uniform(0, math.tau), rnd.uniform(24, 105), rnd.uniform(30, 150)
            c = Vector((math.cos(a) * r, math.sin(a) * r * 0.8, 96 + up - r * 0.35))
            mt = Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rnd.uniform(0.2, 1.0), 4, "Y") @ Matrix.Rotation(rnd.uniform(-0.4, 0.4), 4, "X")
            s = rnd.uniform(24, 40)
            vs = [bm.verts.new(mt @ Vector((x_ * s, y_ * s, z_ * s))) for x_, y_, z_ in ((-0.45, 0, 0.05), (-0.62, 0.38, 0.0), (-0.2, 0.62, -0.03), (0.4, 0.42, -0.06), (1.05, 0, -0.22), (0.4, -0.42, -0.06), (-0.2, -0.62, -0.03), (-0.62, -0.38, 0.0), (0.2, 0, 0.1))]
            for j in range(8):
                bm.faces.new((vs[8], vs[j], vs[(j + 1) % 8]))
            st = C.tube([(0, 0, 90), tuple(c * 0.6 + Vector((0, 0, 48))), tuple(mt @ Vector((-0.45 * s, 0, 0)))], 1.3, 6)
            me = bpy.data.meshes.new("t")
            st.to_mesh(me)
            bm.from_mesh(me)
        O("PLANT", [(bm, 0)], ["leaf"], (px, -150, pz), smooth=70)

    def bed(self):
        H, O = self.H, self.H.ob
        cx, w, L = -1220.0, 1040.0, 2000.0
        O("BED_H", [(bx((-w / 2 - 40, -92, 60), (w / 2 + 40, -2, 1080), 30, 6), 0)] + [(bx((-w / 2 - 32 + i * (w + 64) / 4 + 1, -124, 380), (-w / 2 - 32 + (i + 1) * (w + 64) / 4 - 1, -56, 1072), 27, 6), 0) for i in range(4)], ["denim"], (cx, -20, 0), smooth=60)
        O("BED_R", [(bx((k * (w / 2 - 14) - 14, -L, 150), (k * (w / 2 - 14) + 14, 0, 330), 4, 3), 0) for k in (-1, 1)], ["oak_y"], (cx, -112, 0))
        O("BED_F", [(bx((-w / 2, -34, 150), (w / 2, 0, 330), 4, 3), 0)], ["oak_x"], (cx, -112 - L, 0))
        O("BED_L", [(cyl(a * (w / 2 - 50), y, 0, 152, 17, 26), 0) for a in (-1, 1) for y in (-190, -L - 60)], ["oak_z"], (cx, 0, 0), smooth=40)
        O("BED_M", [(bx((-w / 2 + 32, -L + 10, 290), (w / 2 - 32, -34, 520), 46, 10), 0)], ["cot"], (cx, -112, 0), smooth=80)
        z = 520.0
        o = O("DUVET", [(cloth(w + 20, L - 498, 280, 4, 80, 84), 0)], ["cot"], (cx, -622, z + 16), smooth=80)
        m = o.modifiers.new("t", "SOLIDIFY")
        m.thickness, m.offset = 0.034, 1
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        o = O("THROW", [(cloth(w + 70, 460, 280, 9, 70, 34), 0)], ["mustw"], (cx, -1560, z + 84), smooth=80)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.014
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        for i, (x, y, mm, tl, zz, sz, hh) in enumerate(((0, -215, "cot", 58, 216, 720, 430), (-60, -345, "oatw", 56, 186, 560, 400), (110, -450, "navyw", 56, 156, 430, 300))):
            H.put(f"PILLOW{i}", [(pillow(sz, hh, 170, i + 20, 48), 0)], [mm], at(cx + x, y, z + zz) @ Euler((math.radians(tl), 0, 0)).to_matrix().to_4x4(), 80)

    def lights(self):
        g = bpy.data.objects
        self.box = studio.area("Metal", (1.45, -1.75, 0.12), (CHX * MM, CHY * MM, 0.42), 0.5, 1, (1.0, 0.96, 0.90), size_y=0.4, collection=self.col)
        self.box.visible_camera = False
        self.only(self.box, [g[k] for k in ("CH_PIN", "CH_COL", "CH_PLATE", "CH_BOLTS", "CH_LEVER", "CH_KNOB", "CH_SHELL")], "Metal")

    def groups(self):
        return dict(SEAT=(3, 88, [self.seat]), PLUG=(150, 169, [self.plug]), BAG=(172, 330, [self.hang]))

    # -------------------------------------------------- where everything is at frame f
    def pose_parts(self, f):
        L = lambda k: R[k].left(f)                                                              # noqa: E731
        self.seat.location = Vector((CHX, CHY, L("seat"))) * MM
        self.seat.rotation_euler = (0, 0, math.radians(CHA - L("turn")))
        self.plug.location = Vector((FACE - L("plug"), PLUGY, RZ + 24)) * MM
        m = self.bag_home @ Matrix.Rotation(math.radians(swing(f)), 4, "Y")
        self.hang.location = m.translation + Vector((-L("bag_fly") - L("bag_in"), 0, L("bag_dn"))) * MM
        q = m.to_quaternion()
        if f and self._q.dot(q) < 0:
            q.negate()
        self._q = q.copy()
        self.hang.rotation_quaternion = q
        for o in self.hang.children:
            o.hide_render = f < BAG_ON
        on = C.span(f, 388, 400)
        self.tvs["on"] = float(on)
        self.tvl.data.energy = 1e-6 + 9.0 * on
        self.lampd.data.energy = 1e-4 + 9.0 * C.span(f, 376, 382)
        self.box.data.energy = 1e-6 + 4.0 * (1 - C.span(f, 34, 56))
        return [(o, "hide_render") for o in self.hang.children] + [(self.seat, "location"), (self.seat, "rotation_euler"), (self.plug, "location"), (self.hang, "location"), (self.hang, "rotation_quaternion"), (self.tvs, '["on"]'), (self.tvl.data, "energy"), (self.lampd.data, "energy"), (self.box.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Teen)
