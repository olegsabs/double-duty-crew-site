"""The lit vanity desk of the second furniture review, in the rooms' daylight.
python3 vanity.py <out> <frames> [w h spp] [redo] [jpg] noblur      frame 0: shut, the light on; 1: open; 2: shut, the light off

Sizes are the maker's drawing (51.2 x 15.7 x 52.8 in, mirror 30.3 x 22.4, fronts 4.9 / 6.5 / 15.8 high); the flutes, the
handles, the outlet and the button are read off our own photo of the finished piece."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roombase as B
from roombase import MM, C, LV, Matrix, Vector, at, bx, cyl, drawers, framed, geo, materials, room, rotz, table_lamp
from aria import coated
from common import plant
import bmesh
import bpy

IN = 25.4
W, D, TOTAL = 51.2 * IN, 15.7 * IN, 52.8 * IN
MW, MH = 30.3 * IN, 22.4 * IN
CX, BACK = 60.0, -30.0
TOP = 18.0                                     # the board on top
ZT = TOTAL - MH - 4                            # its upper face
ZC = ZT - TOP                                  # the case under it
PL = ZC - (4.9 + 6.5 + 15.8) * IN              # plinth
POST = 3.1 * IN
FW = 11.0 * IN                                 # a side front
X0, X1 = CX - W / 2, CX + W / 2
YF = BACK - D + 8                              # face of the case
T = 15.0
G = 1.6                                        # half a gap between fronts
SWING = 100.0
PULL = {"D0": 0.62, "D1": 0.42, "D2": 0.70, "D3": 0.62, "D4": 0.42}
DEEP = 11.2 * IN


def prism(pts, z0, z1, bev=0.0, seg=2):
    bm = bmesh.new()
    lo, hi = ([bm.verts.new((x, y, z)) for x, y in pts] for z in (z0, z1))
    n = len(pts)
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev:
        rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=rim, offset=bev, segments=seg, affect="EDGES", profile=0.5)
    return bm


def arc(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def turned(bm, M):
    geo.transform(bm, M)
    return bm


def fluted(w, h, t=18.0, pitch=28.0, deep=3.8):
    """A front with soft vertical waves; its left lower back corner at 0, its face looks to -y."""
    n = max(1, round(w / pitch))
    k = 10
    face = [(w * i / (n * k), -t + deep * (0.5 - 0.5 * math.cos(2 * math.pi * i / k)) ** 0.8) for i in range(n * k + 1)]
    return prism(face + [(w, 0), (0, 0)], 0, h, 0.5, 1)


def ring(w, h, r, t, y):
    """A flat rounded frame in x, z, facing -y."""
    bm = bmesh.new()
    def loop(o):
        a, b, q = w / 2 - o, h / 2 - o, max(1.0, r - o)
        return [p for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for p in arc(sx * (a - q), sz * (b - q), q, a0, a0 + 90, 12)]
    A, C_ = loop(0), loop(t)
    va, vb = [bm.verts.new((x, y, z)) for x, z in A], [bm.verts.new((x, y, z)) for x, z in C_]
    n = len(A)
    for i in range(n):
        bm.faces.new((va[i], va[(i + 1) % n], vb[(i + 1) % n], vb[i]))
    return bm


def glowing(name, col, power):
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    g.set(b, "Base Color", (0.75, 0.75, 0.73, 1))
    g.set(b, "Roughness", 0.5)
    g.set(b, "Emission Color", (*col, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, power))
    materials._made[name] = m


class Vanity(B.Base):
    NAME = "vanity"
    XL, XR, YB, HT = -1950.0, 2050.0, -4600.0, 2600.0
    WIN = (-2500.0, -1100.0, 420.0, 2250.0)
    DOOR = (720.0, 1560.0, 2080.0)
    SUN = Vector((0.80, 0.56, -0.40)).normalized()
    SUNCOLOR, SUNLIGHT = (1.0, 0.88, 0.74), 5.0
    WALL = (0.235, 0.325, 0.315)
    WINLIGHT, BACKLIGHT = 62.0, 36.0
    END = 2
    SUNSET = (1000, 1100)
    CAM = dict(at=room(CX, -220, 690), az=20.0, el=7.0, w=2.35, lens=38, fstop=11)
    KEYS = [dict(CAM, f=0), dict(CAM, f=2)]

    def stuffs(self):
        coated("white", (0.68, 0.675, 0.655), 0.42, orange=0.00005)
        coated("inner", (0.64, 0.635, 0.615), 0.5)
        coated("plastic", (0.80, 0.80, 0.79), 0.3)
        coated("dark", (0.015, 0.015, 0.016), 0.5)
        coated("redsw", (0.35, 0.02, 0.015), 0.35)
        C.brushed("gold", (0.62, 0.40, 0.17), 0.30)
        materials.simple("steelp", (0.58, 0.57, 0.54), 0.28, metallic=1.0, rough_var=0.0)
        materials.simple("silver", (0.93, 0.945, 0.94), 0.0, metallic=1.0, rough_var=0.0)
        glowing("strip", (1.0, 0.90, 0.74), 9.0)
        glowing("bluel", (0.10, 0.18, 1.0), 6.0)
        LV.woven("rugb", (0.30, 0.25, 0.20), (0.46, 0.40, 0.33), 150.0, 0.0060, 0.2)
        LV.linen_shade("lshade")
        materials.simple("clayp", (0.36, 0.15, 0.085), 0.8, bump=0.5, bump_scale=300.0, rough_var=0.06)

    def build(self):
        self.stuffs()
        self.leaf = {}
        self.case()
        self.hutch()
        self.moving()
        self.around()

    def case(self):
        O = self.H.ob
        r = 62.0
        # the top: rounded front corners, a hair over the case
        a, b, f = X0, X1, BACK - D
        O("CASE_TOP", [(prism([(b, BACK), (a, BACK)] + arc(a + r, f + r, r, 180, 270) + arc(b - r, f + r, r, 270, 360), ZC + 0.4, ZT, 1.6, 3), 0)], ["white"])
        e, z = [], ZC
        for s in (-1, 1):
            m = lambda x: CX + s * x                       # noqa: E731  x is measured from the middle outwards
            o, i = W / 2 - 6, W / 2 - 6 - POST + 6 - FW    # outer face, knee side
            q = lambda x0, x1, y0, y1, z0, z1, bv=0.8: bx((min(m(x0), m(x1)), y0, z0), (max(m(x0), m(x1)), y1, z1), bv)   # noqa: E731
            r2 = 56.0
            pts = arc(m(o - r2), YF + r2, r2, 270, 360 if s > 0 else 180)
            post = [(m(o - POST + 6), YF)] + pts + [(m(o), YF + 92), (m(o - POST + 6), YF + 92)]
            e.append(prism(post if s > 0 else post[::-1], 0, z, 0.0))
            wall = o - POST + 6                            # the board between the cabinet and the side niches
            e += [q(wall, wall + T, YF + 92, BACK, 0, z), q(wall + T, o, BACK - T, BACK, 0, z), q(wall + T, o - 0.4, YF + 92, BACK - T, 0, PL), q(wall + T, o - 0.4, YF + 92, BACK - T, z - 6, z)]
            mid = PL + (z - PL) / 2
            e.append(q(wall + T, o - 0.4, YF + 92, BACK - T, mid - T / 2, mid + T / 2))
            e.append(q(i, wall - 0.4, YF + 1.5, YF + 18, 0, PL - G))                   # plinth
            e.append(q(i, i + 8, YF + 18, BACK, 0, z - 0.4))                           # knee side, its outer skin
            O(f"NICHE_RAIL{s}", [(C.tube([(m(o - 9), YF + 90, zz), (m(o - 9), BACK - T + 2, zz)], 3.6, 16), 0) for z0 in (PL, mid + T / 2) for zz in (z0 + 54, z0 + 104)], ["gold"])
            n = [q(i + 8, i + T, YF + 19, BACK - 5, PL, z - 0.8), q(wall - 0.5, wall - 6, YF + 19, BACK - 5, PL, z - 0.8), q(i + T, wall - 6, YF + 19, BACK - 5, PL - 12, PL), q(i + T, wall - 6, BACK - 9, BACK - 5, PL, z - 0.8)]
            dz = PL + 15.8 * IN
            n.append(q(i + T, wall - 6, YF + 19, BACK - 9, dz - 7, dz + 5))
            O(f"INNER{s}", [(k, 0) for k in n], ["inner"])
        i = W / 2 - 6 - POST + 6 - FW
        e.append(bx((CX - i, BACK - 16, 78), (CX + i, BACK, 184), 0.8))                # the rail at the back of the knee room
        O("CASE", [(k, 0) for k in e], ["white"], smooth=40)
        O("INNERM", [(bx((CX - i, YF + 60, ZC - 14), (CX + i, BACK, ZC - 0.5), 0.6), 0)], ["inner"])
        self.knee = i

    def hutch(self):
        O = self.H.ob
        dp, r = 128.0, 42.0
        yb, z0, z1 = BACK, ZT + 0.4, ZT + 4 + MH
        e = []
        for s in (-1, 1):
            x0, x1 = sorted((CX + s * (W / 2 - 1), CX + s * (W / 2 - 1 - T)))
            side = [(yb, z0), (yb, z1)] + [(yb - dp + r - r * math.sin(t), z1 - r + r * math.cos(t)) for t in (math.radians(9 * k) for k in range(11))] + [(yb - dp, z0)]
            bm = prism(side, x0, x1, 1.0, 2)                # drawn in y, z and laid along x
            e.append(turned(bm, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))))
            a, b = sorted((CX + s * (W / 2 - 1 - T), CX + s * MW / 2))
            e.append(bx((a + 0.2, yb - 14, z0), (b - 0.2, yb, z1), 0.6))
            zz = z1
            for h in (5.6, 7.8):
                zz -= h * IN
                q = 30.0
                inn, out = MW / 2 - 36, W / 2 - 1 - T - 0.3
                yf = yb - dp + 6
                pts = [(CX + s * out, yb - 26), (CX + s * inn, yb - 26)] + [(CX + s * (inn + q - q * math.cos(math.radians(9 * k))), yf + q - q * math.sin(math.radians(9 * k))) for k in range(11)] + [(CX + s * out, yf)]
                e.append(prism(pts if s < 0 else pts[::-1], zz - 14, zz, 0.8))
                e.append(bx((min(CX + s * (MW / 2 + 1), CX + s * out), yb - 27, zz - 13.6), (max(CX + s * (MW / 2 + 1), CX + s * out), yb - 13, zz - 0.4), 0.2))
                zz -= 14
        O("CASE_HUTCH", [(k, 0) for k in e], ["white"], smooth=40)
        ym = yb - 20.0
        self.glass_y = ym
        O("MIRROR", [(geo.box((-MW / 2 + 0.5, 0, 0), (MW / 2 - 0.5, 5, MH - 1)), 0)], ["silver"], (CX, ym, ZT + 3), smooth=0)
        O("MBACK", [(geo.box((-MW / 2 + 1, 5.2, 0.5), (MW / 2 - 1, 19, MH - 1.5)), 0)], ["dark"], (CX, ym, ZT + 3), smooth=0)
        self.strip = O("STRIP", [(ring(MW - 74, MH - 74, 36, 19, -0.35), 0)], ["strip"], (CX, ym, ZT + 3 + MH / 2), smooth=0)
        b = [(ring(17, 17, 3, 1.4, -0.4), 0), (ring(9, 9, 4.4, 1.3, -0.4), 0)]
        self.button = O("BUTTON", b, ["bluel"], (CX + 22, ym, ZT + 3 + 106), smooth=0)
        # two outlets, a red switch, two USB sockets
        px, pz, y = X0 + 92, ZT + 88, yb - 14
        p = [(bx((px - 74, y - 5, pz - 21), (px + 74, y + 0.2, pz + 21), 3, 3), 0)]
        for cx in (px - 8, px + 24):
            p.append((bx((cx - 12, y - 5.8, pz - 15), (cx + 12, y - 4.9, pz + 15), 0.4), 0))
            for dz in (0,):
                p += [(geo.box((cx - 6.5, y - 6.0, pz + 1), (cx - 4.5, y - 5.7, pz + 9)), 1), (geo.box((cx + 4, y - 6.0, pz + 2), (cx + 6, y - 5.7, pz + 9)), 1)]
                g = geo.cylinder(2.6, 0, 0.3, 20)
                p.append((turned(g, Matrix.Translation((cx, y - 5.7, pz - 6)) @ Matrix.Rotation(math.radians(90), 4, "X")), 1))
        p += [(bx((px - 50, y - 5.7, pz - 14), (px - 30, y - 4.9, pz + 14), 0.3), 1), (bx((px - 47, y - 8, pz - 11), (px - 33, y - 5, pz + 11), 1.5), 2)]
        p += [(geo.box((px + 46, y - 5.3, pz + dz), (px + 59, y - 4.9, pz + dz + 5)), 1) for dz in (2, -8)]
        O("CASE_OUTLET", p, ["plastic", "dark", "redsw"])

    def handle(self, w, h):
        """A folded brass tab over the front's upper edge."""
        return [(bx((w / 2 - 37, -34, h - 3.2), (w / 2 + 37, -4, h - 0.6), 0.7), 0), (bx((w / 2 - 37, -34.4, h - 11), (w / 2 + 37, -31.8, h - 0.7), 0.7), 0)]

    def moving(self):
        O = self.H.ob
        z2, z1 = ZC - 4.9 * IN, ZC - 11.4 * IN
        xs = (CX - self.knee - FW, CX + self.knee)
        spots = [("D0", xs[0], z2, FW, 4.9), ("D1", xs[0], z1, FW, 6.5), ("D2", CX - self.knee, z2, 2 * self.knee, 4.9), ("D3", xs[1], z2, FW, 4.9), ("D4", xs[1], z1, FW, 6.5)]
        for k, x, z, w, h in spots:
            w, h = w - 2 * G, h * IN - 2 * G
            org = (x + G, YF + 18, z + G)
            dw = 21.7 * IN if k == "D2" else 8.9 * IN
            i, t, dh = (w - dw) / 2, 11.0, 3.3 * IN
            z0 = 14.0
            box = [bx((i, 0.2, z0), (i + t, DEEP, z0 + dh), 0.6), bx((w - i - t, 0.2, z0), (w - i, DEEP, z0 + dh), 0.6), bx((i + t, DEEP - t, z0 + 0.4), (w - i - t, DEEP - 0.4, z0 + dh - 0.4), 0.6), bx((i + t, 0.2, z0 + 0.4), (w - i - t, t, z0 + dh - 0.4), 0.6), geo.box((i + t, t, z0 + 5), (w - i - t, DEEP - t, z0 + 9))]
            o = [O("MOVE_" + k, [(fluted(w, h), 0)] + [(b, 1) for b in box], ["white", "inner"], org, smooth=50), O("HANDLE_" + k, self.handle(w, h), ["gold"], org)]
            sl = [(bx((u, 6, z0 + dh / 2 - 9), (v, DEEP, z0 + dh / 2 + 9), 0.8), 0) for u, v in ((i - 6, i - 0.2), (w - i + 0.2, w - i + 6))]
            o.append(O("SLIDE_" + k, sl, ["steelp"], org))
            self.leaf[k] = o
        for k, s in (("L", -1), ("R", 1)):
            w, h = FW - 2 * G, 15.8 * IN - 2 * G
            px = xs[0] + G if s < 0 else xs[1] + FW - G      # hinged on the outer side
            org = (px, YF + 18, PL + G)
            sh = Matrix.Translation((0 if s < 0 else -w, 0, 0))
            o = [O("MOVE_" + k, [(turned(fluted(w, h), sh), 0)], ["white"], org, smooth=50), O("HANDLE_" + k, [(turned(b, sh), m) for b, m in self.handle(w, h)], ["gold"], org)]
            cups = []
            for z in (h * 0.14, h * 0.86):
                c = geo.cylinder(17, 0, 2, 32)
                cups += [(turned(c, Matrix.Translation((-s * 24, 0.2, z)) @ Matrix.Rotation(math.radians(-90), 4, "X")), 0), (bx((min(-s * 4, -s * 36), 1, z - 7), (max(-s * 4, -s * 36), 9, z + 7), 1.5), 0)]
            o.append(O("SLIDE_" + k, cups, ["steelp"], org))
            self.leaf[k] = o

    def around(self):
        H = self.H
        H.put("RUG", [(bx((-1050, -700, 0.5), (1050, 700, 13), 6, 3), 0)] + [(C.tube([(s * 1048, y, 6), (s * 1075, y + 3 * math.sin(y), 3), (s * 1096, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-690, 695, 11)], ["rugb"], at(CX, -1150, 0))
        M = at(-160, self.YB + 20, 0) @ rotz(180)
        drawers(H, "CHEST", M, 1200.0, 460.0, 800.0, "walnut_x")
        framed(H, "ART", at(-160, self.YB + 2, 1500) @ rotz(180), 980.0, 720.0, 0.78, 0.74, seed=7.3)
        self.lamp = table_lamp(H, "LAMP", -560.0, self.YB + 260, 800.0, "clayp")
        B.hall_room(H, self)
        o = plant(H, 1.0, 5)
        o.location = Vector((1420, -400, 0)) * MM

    def lights(self):
        self.lamp.data.energy = 9.0

    def pose_parts(self, f):
        out = []
        for k, obs in self.leaf.items():
            for o in obs:
                if k in "LR":
                    o.rotation_euler = (0, 0, math.radians((-1 if k == "L" else 1) * SWING * (f == 1)))
                    out.append((o, "rotation_euler"))
                else:
                    if "home" not in o:
                        o["home"] = o.location.y
                    o.location.y = o["home"] - PULL[k] * DEEP * MM * (f == 1)
                    out.append((o, "location"))
        self.strip["on"] = 0.0 if f == 2 else 1.0
        self.button["on"] = 1.0
        return out + [(self.strip, '["on"]')]


if __name__ == "__main__":
    B.main(Vanity)
