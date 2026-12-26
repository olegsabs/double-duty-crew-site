"""The vanity corner: a tall mirror goes down onto its French cleat, the last bulb is screwed in, at dusk all seventeen light.
python3 beauty.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math

import roombase as B
from roombase import MM, C, LV, T, Matrix, Vector, at, bx, cyl, geo, materials, planb, room, rotz, studio
import bmesh
import bpy
from mathutils import Euler

import house
from house import pillow
from physics import FPS, G, LAG_TURNS, Run, bolt

E26_PITCH = 25.4 / 7                       # Edison screw, 26 mm: seven threads to the inch
BULB_TURNS = LAG_TURNS                     # 2.25 left to drive when the camera comes
BULB_WAY = BULB_TURNS * E26_PITCH          # 8.16 mm

R = dict(
    # about 18 kg, two people: in to the wall, a wait, down until the bevels meet, then the wedge pulls it home
    mir_in=Run((2, 0), (10, 1.0), (18, 0.9), (26, 0), dist=82.0),
    mir_low=Run((30, 0), (33, 1.0), (38, 0.3), dist=12.0),
    mir_slide=Run((40, 0), (44, 1.0), (50, 0.35), dist=18.0),                  # this much down AND this much in: a 45 degree bevel
    BULB=bolt(181),
)


def check_motion():
    for k in ("mir_in", "mir_low", "mir_slide"):
        assert R[k].accel() < 0.2 * G, k
    for k, d in (("mir_low", 12.0), ("mir_slide", 18.0)):
        assert (R[k].t1 - R[k].t0) / FPS > (2 * d / G) ** 0.5, f"{k}: faster than falling"
        assert R[k].hit() < 45
    assert R["BULB"].peak() <= 25.0
    return True


MX, MZ, MW, MH = -1130.0, 480.0, 700.0, 1600.0            # the tall mirror: middle, foot, size
GAP = 18.0                                                 # it stands this far off the wall: the thickness of the cleats
CLX0, CLX1, CLZ, CLH = -1400.0, -860.0, 1890.0, 70.0       # wall cleat: ends, top edge, height
VX, VY, VH = 330.0, -20.0, 760.0
FACE = -80.0                                               # front of the vanity mirror's board
BX, BZ = VX - 407.0, VH + 30 + 60 + 2 * 128.0              # the bulb that is screwed in

K1 = dict(at=room(-860, -30, 1880), az=-89.6, el=4.0, w=0.21, lens=90, fstop=18)
K2 = dict(at=room(-1130, -40, 1250), az=-28.0, el=4.0, w=3.05, lens=40, fstop=8)
K3 = dict(at=room(BX, -112, BZ), az=80.0, el=6.0, w=0.16, lens=90, fstop=18)
K9 = dict(at=room(-300, -150, 1050), az=-4.0, el=6.0, w=4.30, lens=35, fstop=8)
K8 = dict(K9, w=3.6)


def edison(r0, r1, z0, z1, n=64, step=0.3):
    """The rolled brass thread of an E26 cap, right-handed, round its axis z."""
    bm, rows = bmesh.new(), []
    m = int((z1 - z0) / step)
    for j in range(m + 1):
        z = z0 + (z1 - z0) * j / m
        fade = min(1.0, (z - z0) / 2.5, (z1 - z) / 2.0)
        rows.append([bm.verts.new(((r0 + (r1 - r0) * fade * (0.5 + 0.5 * math.cos(math.tau * (z / E26_PITCH - i / n)))) * math.cos(math.tau * i / n),
                                   (r0 + (r1 - r0) * fade * (0.5 + 0.5 * math.cos(math.tau * (z / E26_PITCH - i / n)))) * math.sin(math.tau * i / n), z)) for i in range(n)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(rows[0])))
    return bm


def opal(name):
    """Opal glass: white in daylight, with a clear skin; the object's "on" lights it from inside."""
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    g.set(b, "Base Color", (0.80, 0.78, 0.74, 1))
    g.set(b, "Roughness", 0.45)
    g.set(b, "Coat Weight", 1.0)
    g.set(b, "Coat Roughness", 0.04)
    g.set(b, "Emission Color", (1.0, 0.60, 0.28, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, 18.0))
    materials._made[name] = m


def text(s, size):
    """Printed letters as a flat mesh in x, y (millimetres), middle at 0."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = s, size, "CENTER", "CENTER"
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.objects.remove(o)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=2)
    return bm


class Beauty(B.Base):
    NAME = "beauty"
    XL, XR = -2050.0, 1950.0
    WALL = (0.60, 0.50, 0.45)
    SUN = Vector((0.977, 0.210, -0.060)).normalized()     # past both mirrors (a sunlit mirror would throw a patch), along the wall onto the picture
    SUNLIGHT, WINLIGHT = 13.0, 46.0
    END = 389
    SUNSET = (308, 350)
    KEYS = ([dict(K1, f=0)] + planb._move(52, K1, 108, K2, 2) + planb._move(130, K2, 178, K3, 1) + planb._move(228, K3, 292, K8, 2) + [dict(K9, f=364), dict(K9, w=4.27, f=END)])
    TALL = ([0, 52, 108, 130, 178, 228, 292, END], [0.50, 0.50, 0.62, 0.62, 0.50, 0.50, 0.86, 0.86])

    # -------------------------------------------------- things
    def build(self):
        H, O = self.H, self.H.ob
        LV.woven("rugoat", (0.34, 0.285, 0.215), (0.50, 0.43, 0.335), 150.0, 0.0060, 0.2)
        LV.woven("rose", (0.36, 0.165, 0.135), (0.50, 0.265, 0.215), 900.0)
        LV.woven("sage", (0.135, 0.185, 0.145), (0.225, 0.29, 0.235), 1000.0)
        LV.speckled("speck")
        opal("opal")
        materials.simple("lacq", (0.62, 0.575, 0.52), 0.30, bump=0.25, bump_scale=60.0, rough_var=0.05)
        materials.simple("silver", (0.88, 0.89, 0.89), 0.015, metallic=1.0)
        materials.simple("mdf", (0.30, 0.205, 0.125), 0.85, bump=0.5, bump_scale=900.0)
        materials.simple("felt", (0.10, 0.095, 0.09), 1.0, bump=1.0, bump_scale=1500.0)
        materials.simple("capbrass", (0.72, 0.52, 0.25), 0.24, metallic=1.0, bump=0.2, bump_scale=700.0, rough_var=0.06)
        materials.simple("ink", (0.07, 0.07, 0.08), 0.6)
        materials.simple("dark", (0.02, 0.018, 0.016), 0.5)
        materials.simple("screwz", (0.62, 0.60, 0.55), 0.28, metallic=1.0)
        materials.simple("bristle", (0.09, 0.055, 0.035), 0.9, bump=1.0, bump_scale=2500.0)
        self.mirror()
        self.vanity()
        H.put("RUG", [(bx((-1350, -850, 0.5), (1350, 850, 13), 6, 3), 0)] + [(C.tube([(s * 1348, y, 6), (s * 1375, y + 3 * math.sin(y), 3), (s * 1396, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-840, 845, 11)], ["rugoat"], at(-250, -1700, 0))
        # pouf
        x, y = 330.0, -830.0
        O("POUF", [(geo.lathe([(0, 152), (196, 152), (214, 160), (224, 178), (229, 262), (227, 380), (216, 412), (196, 430), (120, 443), (0, 446)], 96), 0)], ["rose"], (x, y, 13), smooth=80)
        O("PIPING", [(geo.lathe([(224 + 5 * math.cos(math.tau * i / 10), 402 + 5 * math.sin(math.tau * i / 10)) for i in range(10)], 96, closed=True), 0)], ["rose"], (x, y, 13), smooth=80)
        O("POUF_B", [(geo.lathe([(0, 0), (196, 0), (202, 4), (202, 150), (0, 150)], 96), 0)], ["brassy"], (x, y, 13))
        # side table with a cup and a book
        x, y, r, h = -560.0, -1420.0, 215.0, 520.0
        O("TABLE", [(geo.lathe([(0, 0), (148, 0), (150, 2), (150, 9), (146, 12), (18, 17), (14, 22), (14, h - 28), (22, h - 24), (r, h - 22), (r + 4, h - 18), (r + 4, h - 2), (r, h), (0, h)], 128), 0)], ["brassy"], (x, y, 13), smooth=40)
        O("TABLE_T", [(geo.lathe([(0, h), (r - 8, h), (r - 8, h + 4), (r - 10, h + 6), (0, h + 6)], 128), 0)], ["walnut_x"], (x, y, 13), smooth=40)
        O("CUP", [(geo.lathe([(0, 0), (27, 0), (34, 6), (41, 50), (42, 78), (39.5, 78), (38.5, 50), (30, 10), (0, 8)], 64), 0)], ["speck"], (x + 62, y - 44, 13 + h + 6), smooth=60)
        house.PAL["coverb"] = ((0.40, 0.17, 0.12), 0.75)
        bk = LV.book(190, 132, 24, "coverb")
        H.put("BOOK", [(q, ["coverb", "pages"].index(m)) for q, m in bk], ["coverb", "pages"], at(x - 66, y + 36, 13 + h + 6) @ rotz(24))
        # armchair
        M = at(-1130, -1620, 13) @ rotz(38)
        bk = bx((-370, -85, 0), (370, 85, 510), 78, 8)
        geo.transform(bk, Matrix.Rotation(math.radians(-10), 4, "X"))
        ch = [(bx((-290, -390, 300), (290, 240, 455), 66, 8), 0), (bx((-378, -360, 172), (378, 388, 315), 42, 6), 0), (T._moved(bk, (0, 298, 328)), 0)]
        ch += [(bx((k * 345 - 62, -350, 250), (k * 345 + 62, 378, 598), 58, 8), 0) for k in (-1, 1)]
        H.put("CHAIR", ch, ["sage"], M, 70)
        H.put("CHAIR_L", [(cyl(a * 300, b * 300, 0, 182, 12, 18), 0) for a in (-1, 1) for b in (-1, 1)], ["walnut_z"], M)
        H.put("CUSHION", [(pillow(430, 300, 150, 4, 40), 0)], ["linenc"], M @ at(20, 118, 602) @ Euler((math.radians(66), 0, math.radians(5))).to_matrix().to_4x4(), 80)
        # a picture: oak frame, a mat with a bevelled window, paint on paper
        w, h, d, f = 560.0, 760.0, 30.0, 22.0
        fr = [(bx(a, b, 2.5), 0) for a, b in (((-w / 2, -d, h / 2 - f), (w / 2, 0, h / 2)), ((-w / 2, -d, -h / 2), (w / 2, 0, -h / 2 + f)), ((-w / 2, -d + 0.4, -h / 2 + f - 1), (-w / 2 + f, 0, h / 2 - f + 1)), ((w / 2 - f, -d + 0.4, -h / 2 + f - 1), (w / 2, 0, h / 2 - f + 1)))]
        iw, ih = w * 0.72 / 2, h * 0.76 / 2
        mat = [(geo.box(a, b), 1) for a, b in (((-w / 2 + 4, -18, ih), (w / 2 - 4, -14, h / 2 - 4)), ((-w / 2 + 4, -18, -h / 2 + 4), (w / 2 - 4, -14, -ih)), ((-w / 2 + 4, -18, -ih), (-iw, -14, ih)), ((iw, -18, -ih), (w / 2 - 4, -14, ih)))]
        H.put("ART", fr + mat + [(geo.box((-iw - 3, -14, -ih - 3), (iw + 3, -11, ih + 3)), 2)], ["oak", "paper", "art"], at(1430, -2, 1500))

    def mirror(self):
        O = self.H.ob
        zt = CLZ
        # the wall's half: its top edge is cut at 45 degrees, high side to the room
        O("CLEAT_W", [(geo.prism([(0, zt - GAP), (-GAP, zt), (-GAP, zt - CLH), (0, zt - CLH)], CLX0, CLX1), 0)], ["oak"], smooth=0)
        sc = []
        for x in (CLX0 + 60, (CLX0 + CLX1) / 2, CLX1 - 60):
            q = geo.lathe([(0, 0), (4.6, 0), (4.6, 0.7), (2.4, 3.0), (0, 3.0)], 40)
            geo.transform(q, Matrix.Rotation(math.radians(-90), 4, "X"))
            sc.append((T._moved(q, (x, -GAP - 0.6, zt - 42)), 0))
        O("CLEAT_S", sc, ["screwz"])
        zc, r = MZ + MH - MW / 2, MW / 2

        def arch(rr, foot, y0, y1):
            p = [(rr * math.cos(math.pi * i / 72), zc + rr * math.sin(math.pi * i / 72)) for i in range(73)] + [(-rr, foot), (rr, foot)]
            bm = geo.extrude_z(p, y0, y1)
            geo.transform(bm, Matrix.Rotation(math.radians(90), 4, "X"))                    # z 0..n goes towards the room
            return T._moved(bm, (MX, 0, 0))

        def ring(r0, f0, r1, f1, prof):
            """A frame swept round the arch; prof = (share outwards 0..1, y)."""
            path = lambda rr, ft: [(rr, ft)] + [(rr, ft + (zc - ft) * i / 6) for i in range(1, 6)] + [(rr * math.cos(math.pi * i / 72), zc + rr * math.sin(math.pi * i / 72)) for i in range(73)] + [(-rr, zc - (zc - ft) * i / 6) for i in range(1, 7)]   # noqa: E731
            bm = bmesh.new()
            rows = []
            for s, y in prof:
                rows.append([bm.verts.new((MX + x, y, z)) for x, z in path(r0 + (r1 - r0) * s, f0 + (f1 - f0) * s)])
            n, k = len(rows[0]), len(rows)
            for a in range(k):
                p, q = rows[a], rows[(a + 1) % k]
                for i in range(n):
                    bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            return bm
        y0, y1 = -GAP - 0.4, -GAP - 32.0                                                       # the frame's back and front
        fr = ring(r - 14, MZ + 14, r, MZ, [(0, y0), (0.94, y0), (1, y0 - 1), (1, y1 + 1.5), (0.9, y1), (0.1, y1), (0, y1 + 1.5)])
        self.mir = O("MIRROR", [(fr, 0)], ["brassy"], smooth=40)
        back = O("MIR_BACK", [(arch(r - 13.8, MZ + 13.8, GAP + 0.8, GAP + 6.8), 0)], ["mdf"], smooth=0)
        glass = O("MIR_GLASS", [(arch(r - 13.9, MZ + 13.9, GAP + 7.0, GAP + 11.0), 0)], ["silver"], smooth=0)
        zt2 = zt + 52
        cl = O("CLEAT_M", [(geo.prism([(-0.25, zt - GAP + 0.4), (-GAP - 0.7, zt + 0.7 + 0.15), (-GAP - 0.7, zt2), (-0.25, zt2)], CLX0 + 6, CLX1 - 1), 0)], ["walnut_x"], smooth=0)
        cl["grain_offset"] = (0.7, 0.0, 0.0)
        bm = []
        for x in (MX - 280, MX + 280):
            q = geo.lathe([(0, 0.2), (11, 0.2), (12, 1.2), (12, GAP + 1), (0, GAP + 1)], 40)
            geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
            bm.append((T._moved(q, (x, 0, MZ + 60)), 0))
        bump = O("BUMPERS", bm, ["felt"])
        for o in (back, glass, cl, bump):
            m = o.matrix_world.copy()
            o.parent = self.mir
            o.matrix_world = m
        self.cleats = [cl, back, bpy.data.objects["CLEAT_W"], bpy.data.objects["CLEAT_S"], self.mir]

    def vanity(self):
        H, O = self.H, self.H.ob
        w, d, h, x, y = 1180.0, 440.0, VH, VX, VY
        b = [(bx((-w / 2, -d, h - 26), (w / 2, 0, h), 7, 4), 0)]
        for k in (-1, 1):
            c = k * (w / 2 - 165)
            b.append((bx((c - 155, -d + 14, h - 430), (c + 155, -10, h - 27), 4), 0))
            for j in range(3):
                z = h - 424 + j * 132
                b.append((bx((c - 151, -d - 3, z), (c + 151, -d + 15, z + 128), 2.5, 3), 0))
                q = geo.lathe([(0, 0), (6, 0), (5, 8), (6, 13), (11, 17), (12, 21), (10, 25), (0, 26)], 40)
                geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                b.append((T._moved(q, (c, -d - 3, z + 64)), 1))
        b.append((bx((-w / 2 + 319, -d + 30, h - 120), (w / 2 - 319, -d + 46, h - 27), 3), 0))
        O("VANITY", b, ["lacq", "brassy"], (x, y, 0))
        pts = [(a * (w / 2 - 40), -d / 2 + c * (d / 2 - 45)) for a in (-1, 1) for c in (-1, 1)] + [(a * (w / 2 - 290), -d / 2 + c * (d / 2 - 45)) for a in (-1, 1) for c in (-1, 1)]
        O("VAN_LEGS", [(cyl(px, py, 0, h - 429, 10, 15), 0) for px, py in pts], ["brassy"], (x, y, 0))
        # its mirror: a lacquered board with a glass let in, seventeen sockets
        mw, mh, z = 900.0, 760.0, h + 30
        pts = [(k * (mw / 2 - 43), z + 60 + i * (mh - 120) / 5) for k in (-1, 1) for i in range(6)] + [(-(mw / 2 - 43) + j * (mw - 86) / 6, z + mh - 43) for j in range(1, 6)]
        board = bx((x - mw / 2, FACE, z), (x + mw / 2, -40, z + mh), 14, 5)
        cut = geo.cylinder(15.5, -1, 36, 48)
        geo.transform(cut, Matrix.Rotation(math.radians(-90), 4, "X"))
        i0 = min(range(17), key=lambda i: abs(x + pts[i][0] - BX) + abs(pts[i][1] - BZ))
        px, pz = pts[i0]
        assert abs(x + px - BX) < 1 and abs(pz - BZ) < 1, (x + px, pz)
        board = geo.boolean_diff(geo.temp_object(board, "board"), [geo.temp_object(T._moved(cut, (BX, FACE, BZ)), "hole")])
        O("VAN_BOARD", [(board, 0)], ["lacq"], smooth=40)
        g0 = (-mw / 2 + 88, z + 88, mw / 2 - 88, z + mh - 88)
        O("VAN_GLASS", [(bx((x + g0[0], FACE - 3, g0[1]), (x + g0[2], FACE + 2, g0[3]), 1.6, 2), 0)], ["silver"], smooth=0)
        O("VAN_FOOT", [(bx((x - 230, y - 150, h), (x + 230, y - 16, h + 14), 5), 0), (bx((x - 60, y - 55, h + 6), (x + 60, y - 28, z + 60), 4), 0)], ["lacq"])
        out = Matrix.Rotation(math.radians(90), 4, "X")                                        # a bulb's axis: z comes out of the board
        sock, back = [], []
        for bxx, bz in pts:
            q = geo.lathe([(13.7, -26), (15.2, -26), (15.2, 0), (20.5, 0), (20.5, 2.0), (19.4, 3.0), (17.0, 3.4), (16.6, 10.5), (15.8, 11.5), (14.4, 11.5), (13.9, 10.8)], 72, closed=True)
            sock.append((T._moved(geo.transform(q, out) or q, (x + bxx, FACE, bz)), 0))
        O("SOCKETS", sock, ["capbrass"], smooth=40)
        self.bulbs = []
        for i, (bxx, bz) in enumerate(pts):
            # seated: the cap is in the socket up to its shoulder, 12 mm in front of the board
            cap = edison(12.35, 13.15, -13.0, 9.6)
            sh = geo.lathe([(12.4, 9.4), (13.3, 9.8), (13.5, 11.0), (13.5, 14.6), (13.0, 15.0), (12.4, 15.0)], 72, closed=True)
            tip = geo.lathe([(0, -17.5), (4, -17.0), (5, -15.5), (12.2, -13.0), (0, -12.9)], 48)
            gl = geo.lathe([(12.6, 14.4), (13.4, 17), (14.6, 20)] + [(25.0 * math.sin(a), 44.0 - 25.0 * math.cos(a)) for a in (math.radians(38 + 142 * j / 40) for j in range(41))], 96)
            ps = [(cap, 0), (sh, 0), (tip, 1)]
            o = O(f"CAP{i}", ps, ["capbrass", "dark"], smooth=60)
            q = O(f"BULB{i}", [(gl, 0)], ["opal"], smooth=80)
            q["on"] = 0.0
            q.parent = o
            o.matrix_world = Matrix.Translation(Vector((x + bxx, FACE, bz)) * MM) @ out @ rotz(0 if i == i0 else i * 47)
            self.bulbs.append(q)
            if i == i0:
                self.bulb, self.bulb_home, self.bulb_rot = o, o.location.copy(), o.rotation_euler.copy()
                t = text("DDC  40 W  120 V  E26", 5.2)                                          # the maker's print goes round the glass, so the eye sees it turn
                rr = 25.06
                for v in t.verts:
                    a, e = v.co.x / 22.0, math.radians(-20) + v.co.y / rr
                    v.co = Vector((rr * math.cos(e) * math.cos(a), rr * math.cos(e) * math.sin(a), 44.0 + rr * math.sin(e)))
                p = O("PRINT", [(t, 0)], ["ink"], smooth=80)
                p.modifiers.clear()
                p.parent = o
                p.matrix_world = o.matrix_world
                self.print = p
        # on the top
        for i, (px, r, hh, mm) in enumerate(((-470, 24, 95, "glass"), (-410, 18, 130, "brassy"), (-352, 28, 60, "rosec"), (420, 34, 82, "speck"), (490, 17, 120, "glass"))):
            if mm == "rosec":
                materials.simple("rosec", (0.46, 0.21, 0.17), 0.35, bump=0.2, bump_scale=300.0)
            O(f"POT{i}", [(geo.lathe([(0, 0), (r - 2, 0), (r, 2), (r, hh * 0.66), (r * 0.9, hh * 0.72), (r * 0.46, hh * 0.78), (r * 0.46, hh - 1.5), (r * 0.42, hh), (0, hh)] if mm != "speck" else [(0, 0), (r - 3, 0), (r, 4), (r, hh), (r - 3, hh), (r - 4, 8), (0, 7)], 64), 0)], [mm], (x + px, y - 230, h), smooth=45)
        for i in range(5):
            m = [(geo.cylinder(3.0, 6, 118, 16, 4.0), 0), (geo.cylinder(4.4, 116, 134, 16, 4.8), 1), (geo.lathe([(4.6, 133), (8.5, 146), (9.0, 156), (6, 168), (0, 172)], 32), 2)]
            for q, _ in m:
                geo.transform(q, Euler((math.radians(7 * (i - 2)), math.radians(8 * ((i * 2) % 5 - 2)), 0)).to_matrix().to_4x4())
            O(f"BRUSH{i}", m, ["walnut_z", "brassy", "bristle"], (x + 420, y - 230, h + 4), smooth=50)

    def lights(self):
        # the slot behind the mirror while it is hung: the two bevels get an edge each, the wall behind them a little air
        self.slit = studio.area("Slit", (-0.30, -0.030, 2.10), (-0.95, -0.02, 1.88), 0.06, 0, (1.0, 0.95, 0.88), size_y=0.16, spread=120, collection=self.col)
        self.slit.visible_camera = self.slit.visible_glossy = False
        self.only(self.slit, self.cleats + [bpy.data.objects["WALL_TV"]], "Slit")
        self.box = studio.area("Metal", (-0.75, -0.75, 1.55), (BX * MM, -0.11, BZ * MM), 0.35, 0, (1.0, 0.96, 0.90), size_y=0.5, collection=self.col)
        self.box.visible_camera = False
        self.only(self.box, [self.bulb, bpy.data.objects["SOCKETS"]], "Metal")

    def groups(self):
        return dict(MIRROR=(2, 50, [self.mir]), BULB=(181, 225, [self.bulb]))

    # -------------------------------------------------- where everything is at frame f
    @staticmethod
    def off(f):
        s = R["mir_slide"].left(f)
        return Vector((0, -R["mir_in"].left(f) - s, R["mir_low"].left(f) + s))

    def pose_parts(self, f):
        self.mir.location = self.off(f) * MM
        s = R["BULB"].share(f)
        self.bulb.location = self.bulb_home + Vector((0, -BULB_WAY * (1 - s), 0)) * MM
        self.bulb.rotation_mode = "QUATERNION"
        # seen from the room it turns clockwise: its z axis points at the viewer, so the angle still to go is positive
        self.bulb.rotation_quaternion = (Matrix.Rotation(math.radians(90), 4, "X") @ rotz(BULB_TURNS * 360.0 * (1 - s) + 20.0)).to_quaternion()
        if f:
            q0 = self._q
            if q0.dot(self.bulb.rotation_quaternion) < 0:
                self.bulb.rotation_quaternion.negate()
        self._q = self.bulb.rotation_quaternion.copy()
        on = C.span(f, 352, 358)
        out = [(self.mir, "location"), (self.bulb, "location"), (self.bulb, "rotation_quaternion")]
        for b in self.bulbs:
            b["on"] = float(on)
            out.append((b, '["on"]'))
        self.slit.data.energy = 1e-6 + 0.5 * (1 - C.span(f, 52, 66))
        self.box.data.energy = 1e-6 + 2.0 * C.span(f, 150, 176) * (1 - C.span(f, 230, 252))
        return out + [(self.slit.data, "energy"), (self.box.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Beauty)
