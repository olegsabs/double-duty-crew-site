"""The mirrored wardrobe of the first furniture review, in the rooms' daylight.
python3 aria.py <out> <frames> [w h spp] [gpu] [redo] [jpg] noblur      frame 0: shut; 1: side doors open, the middle mirror slid; 2, 3: the left, the right mirror slid

Outer sizes are the maker's (117.3 x 81.1 x 26 in); shelves, drawers, rails, the order of the sliding doors and the
hinge side are read off our own photos of the finished piece."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roombase as B
from roombase import MM, C, LV, Matrix, Vector, at, bx, cyl, drawers, framed, geo, materials, room, rotz, table_lamp
from common import plant
import house
import bpy

IN = 25.4
TW, TH, SW, MW, D = 117.3 * IN, 81.1 * IN, 23.2 * IN, 70.9 * IN, 26 * IN
CX = 60.0                                      # middle of the wardrobe
BACK = -18.0                                   # its back, off the skirting board
T = 16.0                                       # board
FOOT = 32.0
COR = 118.0                                    # cornice
SD = 560.0                                     # side units are shallower: the sliding doors stand proud of them
SH = TH - 34.0
X0 = CX - TW / 2
XA, XB = X0 + SW, X0 + SW + MW                 # the middle unit
DOORW = (MW - 2 * 24) / 3 + 14
SWING = 104.0
STATES = [dict(l=0, r=0, m=(0, 0, 0)), dict(l=1, r=1, m=(0, -1, 0)), dict(l=0, r=0, m=(1, 0, 0)), dict(l=0, r=0, m=(0, 0, -1))]


def coated(name, col, rough, coat=0.0, metallic=0.0, orange=0.0):
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    n = g.noise(p, 900.0, 3.0, 0.6)
    g.set(b, "Base Color", g.mix(n, (*[c * 0.98 for c in col], 1), (*[c * 1.02 for c in col], 1)))
    g.set(b, "Roughness", rough)
    g.set(b, "Metallic", metallic)
    g.set(b, "Coat Weight", coat)
    g.set(b, "Coat Roughness", 0.012)
    if orange:
        g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.25, Distance=orange, Height=n).outputs[0])
    materials._made[name] = m


class Aria(B.Base):
    NAME = "aria"
    XL, XR, YB, HT = -2250.0, 2350.0, -5400.0, 2700.0
    WIN = (-3100.0, -1500.0, 420.0, 2300.0)
    DOOR = (820.0, 1680.0, 2080.0)
    SUN = Vector((0.86, 0.50, -0.36)).normalized()
    SUNCOLOR, SUNLIGHT = (1.0, 0.88, 0.74), 6.0
    WALL = (0.60, 0.56, 0.50)
    WINLIGHT, BACKLIGHT = 85.0, 46.0
    END = 3
    SUNSET = (1000, 1100)
    CAM = dict(at=room(CX - 20, -500, 1075), az=16.0, el=0.0, w=4.30, lens=35, fstop=11)
    KEYS = [dict(CAM, f=0), dict(CAM, f=3)]

    def stuffs(self):
        coated("board", (0.088, 0.088, 0.092), 0.50, orange=0.00012)
        coated("gloss", (0.112, 0.111, 0.113), 0.25, coat=1.0)
        coated("cornice", (0.30, 0.295, 0.285), 0.36, metallic=0.35, orange=0.00006)
        coated("foot", (0.27, 0.26, 0.245), 0.5)
        coated("shadow", (0.012, 0.012, 0.013), 0.7)
        C.brushed("alu", (0.34, 0.34, 0.335), 0.32)
        materials.simple("chrome", (0.78, 0.78, 0.77), 0.09, metallic=1.0, rough_var=0.0)
        materials.simple("steelp", (0.58, 0.57, 0.54), 0.28, metallic=1.0, rough_var=0.0)
        materials.simple("silver", (0.93, 0.945, 0.94), 0.0, metallic=1.0, rough_var=0.0)
        LV.woven("rugb", (0.26, 0.235, 0.20), (0.40, 0.365, 0.31), 150.0, 0.0060, 0.2)
        LV.woven("oatw", (0.40, 0.35, 0.28), (0.56, 0.50, 0.41), 900.0)
        LV.linen_shade("lshade")
        LV.speckled("speck")
        materials.simple("clayp", (0.36, 0.15, 0.085), 0.8, bump=0.5, bump_scale=300.0, rough_var=0.06)

    def build(self):
        self.stuffs()
        self.leaf = {}  # l, r: hinged; 0, 1, 2: sliding
        for s in (-1, 1):
            self.unit(s)
        self.middle()
        self.around()

    # ---- the wardrobe
    def unit(self, s):
        O = self.H.ob
        a = X0 if s < 0 else XB
        k, yf, zt = f"{s}", BACK - SD + 20, SH - COR
        x0, x1 = a + 0.6, a + SW - 0.6
        b = [bx((x0, yf, FOOT), (x0 + T, BACK - 4, zt), 0.8), bx((x1 - T, yf, FOOT), (x1, BACK - 4, zt), 0.8), bx((x0 + T, yf + 0.6, FOOT + 0.6), (x1 - T, BACK - 4.6, FOOT + T), 0.8), bx((x0 + T, yf + 0.6, zt - T), (x1 - T, BACK - 4.6, zt - 0.6), 0.8)]
        b.append(geo.box((x0 + 2, BACK - 4, FOOT + 2), (x1 - 2, BACK, zt - 2)))
        O("CARC" + k, [(q, 0) for q in b], ["board"])
        lo, hi = FOOT + T, zt - T
        O("SHELF" + k, [(bx((x0 + T + 0.5, yf + 26, z - T / 2), (x1 - T - 0.5, BACK - 5, z + T / 2), 0.8), 0) for z in (lo + (hi - lo) * i / 5 for i in range(1, 5))], ["board"])
        O("COR" + k, [(bx((x0 - 1.5 if s < 0 else x0, yf - 40, zt + 0.4), (x1 if s < 0 else x1 + 1.5, BACK, SH), 1.6, 3), 0)], ["cornice"])
        O("FEET" + k, [(bx((x - 35, y - 30, 0), (x + 35, y + 30, FOOT + 0.3), 2), 0) for x in (x0 + 70, x1 - 70) for y in (yf + 45, BACK - 70)], ["foot"])
        # door: its pivot is the outer front edge of the case
        px = x0 + 1 if s < 0 else x1 - 1
        w, h, z0 = SW - 5, zt - FOOT - 8, FOOT + 3
        q = lambda u0, u1, y0, y1, v0, v1, r=0.8: bx((min(-s * u0, -s * u1), y0, v0), (max(-s * u0, -s * u1), y1, v1), r)      # noqa: E731
        parts = [(q(0, w, -20, -4.2, 0, h), 0)]
        n = 5
        for i in range(n):
            z = h * i / n
            parts.append((q(0.4, w - 0.4, -24, -20.2, z + (3 if i else 0.4), h * (i + 1) / n - (3 if i < n - 1 else 0.4), 0.7), 1))
            if i:
                parts.append((q(0.6, w - 0.6, -23.2, -20.1, z - 2.7, z + 2.7, 0.5), 2))
        o = O("SIDEDOOR" + k, parts, ["board", "gloss", "chrome"], (px, yf, z0))
        self.leaf["l" if s < 0 else "r"] = [o]
        hz = [h * t for t in (0.06, 0.28, 0.50, 0.72, 0.94)]
        cups = []
        for z in hz:
            c = geo.cylinder(17, 0, 2.2, 40)
            geo.transform(c, Matrix.Translation((-s * 40, -4.3, z)) @ Matrix.Rotation(math.radians(-90), 4, "X"))
            cups += [(c, 0), (q(12, 52, -2.4, 6, z - 9, z + 9, 2), 0)]
        o = O("CUPS" + k, cups, ["steelp"], (px, yf, z0))
        self.leaf["l" if s < 0 else "r"].append(o)
        inner = x0 + T if s < 0 else x1 - T
        O("PLATES" + k, [(bx((min(inner, inner - s * 11), yf + 14, z0 + z - 9), (max(inner, inner - s * 11), yf + 78, z0 + z + 9), 2), 0) for z in hz], ["steelp"])

    def middle(self):
        O = self.H.ob
        zt, yf = TH - COR, BACK - D + 24
        yin = yf + 104                                       # the boards stop here: the doors run in front of them
        a, b = XA + 0.6, XB - 0.6
        m = [bx((a, yf, FOOT), (a + T, BACK - 4, zt), 0.8), bx((b - T, yf, FOOT), (b, BACK - 4, zt), 0.8), bx((a + T, yf + 2, FOOT + 0.6), (b - T, BACK - 5, FOOT + 40), 0.8), bx((a + T, yf + 2, zt - T), (b - T, BACK - 5, zt - 0.6), 0.8)]
        w = (b - a - 2 * T) / 3
        xs = [a + T + w, a + T + 2 * w]
        lo, hi = FOOT + 40, zt - T
        m += [bx((x - T / 2, yin, lo - 0.3), (x + T / 2, BACK - 5, hi + 0.3), 0.8) for x in xs]
        for i in range(6):                                   # the back: two sheets to a bay, the joint shows
            u = a + T + i * w / 2
            m.append(geo.box((u + 1.2, BACK - 4, lo - 3), (u + w / 2 - 1.2, BACK, hi + 3)))
        O("MCARC", [(q, 0) for q in m], ["board"])
        bay = [(a + T, xs[0] - T / 2), (xs[0] + T / 2, xs[1] - T / 2), (xs[1] + T / 2, b - T)]
        sh = lambda i, z: bx((bay[i][0] + 0.5, yin + 12, z - T / 2), (bay[i][1] - 0.5, BACK - 5.5, z + T / 2), 0.8)             # noqa: E731
        H = hi - lo
        s = [sh(0, lo + H * 0.90), sh(0, lo + H * 0.435), sh(0, lo + H * 0.135), sh(1, lo + H * 0.80)] + [sh(2, lo + H * i / 5) for i in range(1, 5)]
        s += [bx((bay[i][0] + 0.5, BACK - 22, lo + H * z), (bay[i][1] - 0.5, BACK - 6, lo + H * z + 105), 0.8) for i, z in ((0, 0.62), (1, 0.33))]
        O("MSHELF", [(q, 0) for q in s], ["board"])
        z0, z1 = lo + H * 0.135 + T / 2 + 4, lo + H * 0.435 - T / 2 - 16
        dh = (z1 - z0 - 16) / 2
        dr = []
        for i in range(2):
            z = z0 + i * (dh + 16)
            dr += [(bx((bay[0][0] + 3, yin + 14, z), (bay[0][1] - 3, yin + 30, z + dh), 1.2, 3), 0), (geo.box((bay[0][0] + 14, yin + 31, z + 8), (bay[0][1] - 14, BACK - 60, z + dh - 30)), 1)]
        O("DRAWERS", dr, ["board", "shadow"])
        rail = []
        for i, z in ((1, 0.80), (0, 0.90)):
            x, y = bay[i], (yin + BACK) / 2
            zz = lo + H * z - 62
            rail.append((C.tube([(x[0] + 0.5, y, zz), (x[1] - 0.5, y, zz)], 12.5, 32), 0))
            for e, sg in ((x[0], 1), (x[1], -1)):
                c = geo.cylinder(20, 0, 9, 40)
                geo.transform(c, Matrix.Translation((e, y, zz)) @ Matrix.Rotation(math.radians(90 * sg), 4, "Y"))
                rail.append((c, 0))
        O("RAILS", rail, ["chrome"])
        O("MCOR", [(bx((XA - 5, BACK - D, zt + 0.4), (XB + 5, BACK, TH), 1.6, 3), 0)], ["cornice"])
        # aluminium: the upright edges, the tracks
        al = [bx((a - 0.4, yf - 3, FOOT + 0.8), (a + T + 4, yf + 0.0, zt - 0.6), 0.8), bx((b - T - 4, yf - 3, FOOT + 0.8), (b + 0.4, yf + 0.0, zt - 0.6), 0.8)]
        zb = FOOT + 40
        al += [bx((a + T + 0.5, yf - 2, FOOT + 1.4), (b - T - 0.5, yf + 1.4, zb + 1), 0.8), bx((a + T + 0.5, yf + 1.6, zb + 0.4), (b - T - 0.5, yf + 86, zb + 3), 0.5)]
        al += [bx((a + T + 0.5, yf + y, zb + 3.2), (b - T - 0.5, yf + y + 3, zb + 10), 0.6) for y in (4, 25, 46, 67)]
        al += [bx((a + T + 0.5, yf + y, zt - T - 34), (b - T - 0.5, yf + y + 2.4, zt - T - 0.6), 0.6) for y in (1.5, 42, 83)]
        O("TRACKS", [(q, 0) for q in al], ["alu"])
        O("MFEET", [(bx((x - 38, y - 32, 0), (x + 38, y + 32, FOOT + 0.3), 2), 0) for x in (a + 80, (a + b) / 2, b - 80) for y in (yf + 40, BACK - 80)], ["foot"])
        # three mirrors: the middle one runs on the front track, the outer two behind it
        i0, i1 = a + T + 5, b - T - 5
        step = (i1 - i0 - DOORW) / 2
        self.step = step
        dz0, dz1 = zb + 11, zt - T - 8
        for i in range(3):
            y = yf + (8 if i == 1 else 49)
            w, h, f = DOORW, dz1 - dz0, 19.0
            fr = [bx((0, 0, 0), (f, 30, h), 2.0, 3), bx((w - f, 0, 0), (w, 30, h), 2.0, 3), bx((f - 0.2, 1.2, 0.3), (w - f + 0.2, 28, f + 9), 1.5), bx((f - 0.2, 1.2, h - f), (w - f + 0.2, 28, h - 0.3), 1.5)]
            fr += [bx((x, -1.6, 0.6), (x + 3, 0.4, h - 0.6), 0.7) for x in (4.0, f - 7.0, w - f + 4.0, w - 7.0)]
            M = (i0 + i * step, y, dz0)
            self.leaf[i] = [O(f"MFRAME{i}", [(q, 0) for q in fr], ["alu"], M), O(f"MIRROR{i}", [(geo.box((f - 1, 9, f + 7), (w - f + 1, 13, h - f + 2)), 0)], ["silver"], M, smooth=0), O(f"MBACK{i}", [(geo.box((f - 1, 13.2, f + 7), (w - f + 1, 17, h - f + 2)), 0)], ["board"], M, smooth=0)]

    # ---- the room: nothing beside the wardrobe that is not needed
    def around(self):
        H = self.H
        H.put("RUG", [(bx((-1350, -950, 0.5), (1350, 950, 13), 6, 3), 0)] + [(C.tube([(s * 1348, y, 6), (s * 1375, y + 3 * math.sin(y), 3), (s * 1396, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-940, 945, 11)], ["rugb"], at(CX - 100, -2350, 0))
        M = at(-60, self.YB + 20, 0) @ rotz(180)
        drawers(H, "CHEST", M, 1300.0, 460.0, 800.0, "walnut_x")
        framed(H, "ART", at(-60, self.YB + 2, 1500) @ rotz(180), 980.0, 720.0, 0.78, 0.74, seed=7.3)
        self.lamp = table_lamp(H, "LAMP", -500.0, self.YB + 260, 800.0, "clayp")
        B.hall_room(H, self)
        o = plant(H, 1.0, 5)
        o.location = Vector((2020, self.YB + 420, 0)) * MM
        H.put("VASE", [(geo.lathe([(0, 0), (50, 0), (54, 4), (74, 52), (77, 108), (54, 182), (34, 220), (32, 236), (40, 252), (36, 254), (28, 236), (29, 220), (0, 200)], 96), 0)], ["speck"], at(330, self.YB + 250, 800), 60)

    def lights(self):
        self.lamp.data.energy = 9.0

    def pose_parts(self, f):
        s, out = STATES[int(f)], []
        for k, sg in (("l", -1), ("r", 1)):
            for o in self.leaf[k]:
                o.rotation_euler = (0, 0, math.radians(sg * SWING * s[k]))
                out.append((o, "rotation_euler"))
        for i in range(3):
            for o in self.leaf[i]:
                if "home" not in o:
                    o["home"] = o.location.x
                o.location.x = o["home"] + s["m"][i] * self.step * MM
                out.append((o, "location"))
        return out


if __name__ == "__main__":
    B.main(Aria)
