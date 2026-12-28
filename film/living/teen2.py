"""The teenager's room, second film: an empty room becomes this room in one take. The bed is hooked together, its slats
unroll, the mattress tips off its edge; the bookcase is built lying on its face and raised; the desk gets its top and its
drawers; the screen, the chair. The bag on its peg is only the last touch. Same room and things as teen.py.
python3 teen2.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teen as T1
from teen import B, FACE, BAGY, CAPY, CHA, CHX, CHY, G, FPS, MM, C, Matrix, Run, Vector, at, bx, cyl, geo, materials, planb, room  # noqa: F401
import bpy

BX, BW, BL = -1220.0, 1040.0, 2000.0                          # bed: middle, width, rail length
KX, KW, KH, KD = -60.0, 760.0, 1880.0, 300.0                  # bookcase
KY = -28.0                                                    # its back: clear of the skirting, which otherwise shows through it
DX, DW, DD, DH = 1130.0, 1360.0, 620.0, 745.0                 # desk
SL_N, SL_P, SL_Y0 = 15, 130.0, -2050.0                        # slats: how many, pitch, the first (at the foot)
SL_LEN = SL_P * (SL_N - 1)
ROLL_R0, ROLL_H = 62.0, 34.0                                  # the roll: its core, one turn's thickness
OFF = 634                                                     # the evening
SWING0 = 640


def fly(a, b, dist):
    """Carried in: up to speed over a third, an even walk, down to nothing at the end."""
    d = b - a
    return Run((a, 0), (a + d * 0.32, 1.0), (a + d * 0.62, 1.0), (b, 0), dist=dist)


def ease(a, b, dist):
    return Run((a, 0), (a + (b - a) * 0.4, 1.0), (a + (b - a) * 0.65, 1.0), (b, 0.25), dist=dist)


R = dict(
    head=fly(2, 76, 3700),
    rl_fly=fly(50, 104, 2700), rl_in=ease(105, 114, 14), rl_dn=ease(116, 127, 20),
    rr_fly=fly(56, 110, 2700), rr_in=ease(111, 120, 14), rr_dn=ease(122, 133, 20),
    ft_fly=fly(116, 154, 1500), ft_in=ease(155, 163, 14), ft_dn=ease(165, 175, 20),
    sl_fly=fly(148, 180, 1500), sl_dn=ease(181, 189, 130), roll=Run((191, 0), (203, 1.0), (220, 1.0), (234, 0.12), dist=SL_LEN),
    mt_fly=fly(192, 244, 2500), mt_dn=ease(245, 253, 60), mt_tip=Run((255, 0), (273, 1.0), (279, 0.9), dist=90.0),
    case=fly(78, 127, 2400),                                  # slid in behind the camera, so its shade comes on slowly
    side=ease(312, 334, 60), back=fly(317, 368, 2350), up=Run((374, 0), (396, 1.0), (408, 1.0), (430, 0), dist=90.0),
    ch=fly(384, 432, 2300), leg=fly(392, 440, 2300),
    top_fly=fly(428, 480, 2600), top_dn=ease(481, 494, 120),
    dr0=Run((480, 0), (493, 1.0), (508, 1.0), (520, 0.10), dist=1900), dr1=Run((488, 0), (501, 1.0), (516, 1.0), (528, 0.10), dist=1900), dr2=Run((496, 0), (509, 1.0), (524, 1.0), (536, 0.10), dist=1900),
    tv_x=fly(486, 532, 2300), tv_fly=Run((516, 0), (526, 1.0), (534, 1.0), (546, 0), dist=560), tv_dn=ease(547, 554, 14),
    base=fly(520, 564, 1900), seat_fly=fly(530, 574, 1900), seat=Run((576, 0), (581, 1.0), (589, 1.0), (593, 0.5), (600, 0.35), dist=45.0), turn=Run((602, 0), (606, 1.0), (661, 0), dist=40.0),
    bag_fly=Run((590, 0), (602, 1.0), (616, 1.0), (628, 0), dist=780.0), bag_dn=Run((631, 0), (634, 1.0), (640, 0.45), dist=40.0),
)
DRAWERS = ("dr0", "dr1", "dr2")
# Behind the camera a part comes up through the floor before it sets off: switched on in one frame, its shade would blink on the wall.
RISE = 16
RISES = dict(MATT=("mt_fly", 1700), TOP=("top_fly", 1000), TV=("tv_x", 1900), D0=("dr0", 800), D1=("dr1", 800), D2=("dr2", 800), BASE=("base", 800), SEAT=("seat_fly", 1300))


def check_motion():
    """No part is thrown: a big one never above 1.9 m/s or a third of g; what is lowered is let down, not dropped."""
    for k, r in R.items():
        if r.dist and k not in ("mt_tip", "up", "turn"):
            v = max(abs(r.left(f / 4) - r.left(f / 4 + 1)) for f in range(int(r.t0) * 4, int(r.t1) * 4))
            assert r.accel() < 0.45 * G, f"{k} {r.accel() / G:.2f} g"
            assert v < 80, f"{k} {v:.0f} mm a frame"
    for k in ("rl_dn", "rr_dn", "ft_dn", "sl_dn", "mt_dn", "top_dn", "tv_dn", "seat", "bag_dn"):
        assert (R[k].t1 - R[k].t0) / FPS > (2 * R[k].dist / G) ** 0.5, k
    # a slab one metre wide tipping off its edge by itself takes about 0.6 s from a push; the hand slows it, never speeds it
    assert (R["mt_tip"].t1 - R["mt_tip"].t0) / FPS > 0.6
    return True


def rolled(s, c):
    """The slats' strap: a point s along it when c is laid. Returns how far on, how high, and its tilt (radians)."""
    if s <= c:
        return s, 0.0, 0.0
    rr = lambda q: math.sqrt(ROLL_R0 ** 2 + (SL_LEN - q) * ROLL_H / math.pi)             # noqa: E731
    r0, r = rr(c), rr(s)
    phi = (r0 - r) * 2 * math.pi / ROLL_H                                                   # the integral of ds / r
    return c + r * math.sin(phi), r0 - r * math.cos(phi) + 7.0 * min(1.0, phi * 2), phi      # a slat is stiff: its edges lift the roll a little


W0 = dict(at=room(-50, -150, 850), az=-2.0, el=7.5, w=4.85, lens=35, fstop=8)
KB1 = dict(at=room(-1235, -230, 330), az=-24.0, el=25.0, w=1.66, lens=35, fstop=8)
KB2 = dict(at=room(-1060, -1200, 380), az=-46.0, el=27.0, w=3.25, lens=32, fstop=8)
KC1 = dict(at=room(-60, -1120, 200), az=-26.0, el=40.0, w=2.75, lens=32, fstop=8)
KC2 = dict(at=room(150, -330, 900), az=-14.0, el=11.0, w=3.3, lens=32, fstop=8)
KD1 = dict(at=room(1060, -330, 860), az=-20.0, el=13.0, w=2.55, lens=35, fstop=8)
KE1 = dict(T1.K1, az=-9.0)                                      # nothing but the wall under the desk behind it
KM = dict(at=room(760, -880, 690), az=-14.0, el=10.0, w=2.35, lens=40, fstop=9)
K9 = dict(W0, w=4.85)                                          # the last picture is the first one, furnished
K8 = dict(K9, w=4.45)


class Assembly(T1.Teen):
    NAME = "teen2"
    END = 715
    SUN = Vector((0.90, 0.40, -0.17)).normalized()                 # low through the window, onto the wall that gets the furniture
    SUNSET = (OFF, OFF + 42)
    KEYS = ([dict(W0, f=0)] + planb._move(8, W0, 84, KB1, 2) + planb._move(128, KB1, 172, KB2, 1) + planb._move(270, KB2, 312, KC1, 1)
            + planb._move(368, KC1, 426, KC2, 1) + planb._move(434, KC2, 480, KD1, 1) + planb._move(540, KD1, 574, KE1, 1)
            + planb._move(601, KE1, 642, KM, 1) + planb._move(642, KM, 690, K8, 1)[1:] + [dict(K9, f=714), dict(K9, w=4.84, f=END)])
    TALL = ([0, 8, 84, 128, 172, 270, 312, 368, 426, 434, 480, 540, 574, 601, 642, 690, END], [0.90, 0.90, 0.80, 0.80, 0.80, 0.80, 0.62, 0.62, 0.66, 0.66, 0.66, 0.66, 0.60, 0.60, 0.66, 0.90, 0.90])
    TALL_SIDE = ([0, 642, 690, END], [0.0, 0.0, -0.02, -0.02])

    # ------------------------------------------------ handles
    def grip(self, name, objs, pivot=(0, 0, 0), parent=None):
        """An empty at the pivot; the parts keep their places and follow it."""
        e = bpy.data.objects.new("G_" + name, None)
        self.col.objects.link(e)
        e.location = Vector(pivot) * MM
        e["home"] = tuple(e.location)
        if parent:
            e.parent = parent
            e.location = (Vector(pivot) - Vector(parent["home"]) / MM) * MM
        for o in objs:
            o.parent = e
            o.matrix_parent_inverse = Matrix.Translation(-Vector(pivot) * MM)
        e["loc"] = tuple(e.location)
        self.g[name] = (e, list(objs))
        return e

    def build(self):
        self.g = {}
        super().build()
        H, g = self.H, bpy.data.objects
        materials.simple("bore", (0.012, 0.010, 0.008), 0.9)
        bpy.data.objects.remove(g["RUG"])
        rx, ry = 620, 520
        rug = [(bx((-rx, -ry, 0.5), (rx, ry, 13), 6, 3), 0)] + [(C.tube([(s * (rx - 2), y, 6), (s * (rx + 25), y + 3 * math.sin(y), 3), (s * (rx + 46), y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-ry + 10, ry - 5, 11)]
        H.put("RUG", rug, ["rugo"], at(30, -1930, 0))
        self.new_bed()
        self.new_case()
        self.new_desk()
        n = [o.name for o in self.col.objects]
        pick = lambda *p: [g[k] for k in n if any(k == q or (q.endswith("*") and k.startswith(q[:-1])) for q in p)]    # noqa: E731
        self.grip("TV", pick("TV", "TV_SCREEN"))
        self.grip("BASE", pick("CH_BASE", "CH_COL", "CH_PIN"))
        # what the camera never sees arrive is put there while it looks elsewhere: (frame, things)
        self.later = [
            (300, pick("TVRAIL")),
            (568, pick("RUG", "DUVET", "THROW", "PILLOW*", "KBOOK*", "BOX*", "GLOBE", "POT", "PLANT", "TIP", "KEYS", "MOUSE", "PAD", "SPK*", "DLAMP")),
            (560, pick("RAIL", "RSCREWS", "PLUG", "PLUGS", "PEG*", "ROSE*", "CAP*")),
            (78, [g["K_L"], g["K_H"], g["K_DOW"], g["K_R"]]),
        ]
        first = dict(HEAD="head", RL="rl_fly", RR="rr_fly", FOOT="ft_fly", MATT="mt_fly", K_BACK="back", CHEST="ch", LEGS="leg", TOP="top_fly", D0="dr0", D1="dr1", D2="dr2", TV="tv_x", BASE="base")
        up = lambda k, r: int(R[r].t0) - (RISE if k in RISES else 0)                            # noqa: E731
        self.later += [(up(k, r), self.g[k][1]) for k, r in first.items()]
        self.later += [(148, self.slats + self.tape), (up("SEAT", "seat_fly"), list(self.seat.children)), (int(R["bag_fly"].t0), list(self.hang.children))]

    def new_bed(self):
        O, g = self.H.ob, bpy.data.objects
        for k in ("BED_R", "BED_L"):
            g.remove(g[k])
        h = BW / 2
        plates = []
        for s in (-1, 1):                                                                     # slotted plates let into the headboard
            x = s * (h - 14)
            plates += [(bx((x + a, -96, 170), (x + b, -92.2, 310), 0.8), 0) for a, b in ((-13, -5), (5, 13))] + [(bx((x - 12.5, -95.9, a), (x + 12.5, -92.2, b), 0.6), 0) for a, b in ((170, 184), (228, 252), (296, 310))]
        O("BED_PL", plates, ["zincp"], (BX, -20, 0), smooth=40)
        O("BED_HL", [(cyl(s * (h - 60), -45, 0, 64, 14, 16), 0) for s in (-1, 1)], ["oak_z"], (BX, -20, 0), smooth=40)
        self.grip("HEAD", [g["BED_H"], g["BED_PL"], g["BED_HL"]])
        for s, n in ((-1, "RL"), (1, "RR")):
            x = s * (h - 14)
            rail = [(bx((x - 14, -BL, 150), (x + 14, -4.2, 330), 4, 3), 0), (bx((x - s * 14 - (40 if s > 0 else 0), -BL + 20, 246), (x - s * 14 + (40 if s < 0 else 0), -30, 270), 2.5), 0)]
            legs = [(cyl(x, y, 0, 152, 12, 13), 0) for y in (-90, -BL + 90)]
            hooks = []
            for z in (190, 258):
                hooks += [(bx((x - 2, -20, z), (x + 2, 10, z + 30), 0.6), 0), (bx((x - 2, 4, z - 12), (x + 2, 10, z + 4), 0.6), 0)]
            o = [O(n + "_W", rail, ["oak_y"], (BX, -112, 0)), O(n + "_G", legs, ["oak_z"], (BX, -112, 0), smooth=40), O(n + "_K", hooks, ["zincp"], (BX, -112, 0))]
            self.grip(n, o)
        self.grip("FOOT", [g["BED_F"]])
        # slats and the two straps they are riveted to; every piece is rigid and rides the same curve
        self.slats, self.tape = [], []
        for i in range(SL_N):
            self.slats.append(O(f"SLAT{i}", [(bx((-478, -31, 0), (478, 31, 18), 3, 3), 0)], ["oak_x"], (0, 0, 0)))
            self.slats[-1]["grain_offset"] = (0.37 * i, 0.11 * i, 0.0)
        self.tn = int(SL_LEN / 13)
        for i in range(self.tn):
            self.tape.append(O(f"TAPE{i}", [(geo.box((x - 13, -7, 18.0), (x + 13, 7, 19.2)), 0) for x in (-290, 290)], ["oatw"], (0, 0, 0), smooth=0))
        self.grip("MATT", [g["BED_M"]], (BX - h + 32, 0, 290))

    def new_case(self):
        O, g = self.H.ob, bpy.data.objects
        for k in ("CASE_S", "CASE_H"):
            g.remove(g[k])
        w, d, h, zs = KW / 2, KD, KH, [60 + i * (KH - 82) / 5 for i in range(6)]
        base = (KX, KY, 0)
        O("K_L", [(bx((-w, -d, 0), (-w + 22, 0, h), 2.5, 3), 0)], ["oak_z"], base)
        bores = []
        for z in zs:
            for y in (-240, -60):
                q = geo.cylinder(4.4, 0, 0.35, 24)
                geo.transform(q, Matrix.Rotation(math.radians(-90), 4, "Y"))
                bores.append((B.T._moved(q, (w - 22, y, z + 11)), 1))
        O("K_R", [(bx((w - 22, -d, 0), (w, 0, h), 2.5, 3), 0)] + bores, ["oak_z", "bore"], base)
        O("K_H", [(bx((-w + 22, -d + 4, z), (w - 22.2, -8, z + 22), 1.5), 0) for z in zs], ["oak_x"], base)
        dow = []
        for z in zs:
            for y in (-240, -60):
                q = geo.lathe([(0, -10), (4, -10), (4, 12.5), (3, 14), (0, 14)], 24)
                geo.transform(q, Matrix.Rotation(math.radians(90), 4, "Y"))
                dow.append((B.T._moved(q, (w - 22.2, y, z + 11)), 0))
        O("K_DOW", dow, ["oak_x"], base, smooth=40)
        O("K_B", [(geo.box((-w + 22.4, -7, 40), (w - 22.4, -2, h - 4)), 0)], ["oak_z"], base)
        O("TVRAIL", [(bx((-230, -13, z - 12), (230, 0, z + 12), 2), 0) for z in (-125, 125)] + [(bx((x - 14, -9, -124), (x + 14, 0, 124), 1.5), 0) for x in (-190, 190)], ["powder"], (DX, 0, 1420))
        self.case = self.grip("CASE", [g["K_L"], g["K_H"], g["K_DOW"]], (KX, KY - KD, 0))
        self.grip("K_SIDE", [g["K_R"]], (KX, KY - KD, 0), self.case)
        self.grip("K_BACK", [g["K_B"]], (KX, KY - KD, 0), self.case)
        for o in self.col.objects:                                                             # what stands on the shelves goes with them
            if o.name.startswith(("KBOOK", "BOX", "GLOBE", "POT", "PLANT")):
                o.location.y += (KY + 2) * MM

    def new_desk(self):
        O, g = self.H.ob, bpy.data.objects
        g.remove(g["DESK_CH"])
        d, h, x0, x1 = DD, DH, DW / 2 - 370, DW / 2 - 22
        P = (DX, -16, 0)
        yf = -d + 47.5
        box = [(bx((x0, yf, 60), (x0 + 16, -20, h - 28.5), 2), 0), (bx((x1 - 16, yf, 60), (x1, -20, h - 28.5), 2), 0), (geo.box((x0 + 15, yf + 1, 60.5), (x1 - 15, -21, 66)), 0), (geo.box((x0 + 15, yf + 1, h - 40), (x1 - 15, -21, h - 29)), 0), (geo.box((x0 + 15, -27, 65), (x1 - 15, -21, h - 39)), 0)]
        run = [(bx((a, yf + 6, 68 + i * 214 + 58), (b, -40, 68 + i * 214 + 82), 1.5), 1) for i in range(3) for a, b in ((x0 + 16, x0 + 22), (x1 - 22, x1 - 16))]
        O("CHEST", box + run, ["snow2", "galv"], P)
        O("PLINTH", [(bx((x0 + 10, -d + 60, 0), (x1 - 10, -40, 60), 2), 0)], ["powder"], P)
        g.remove(g["DESK_LEG"])
        O("DESK_LEG", [(bx((-DW / 2 + 30, a, 0), (-DW / 2 + 62, a + 32, h - 28.5), 2.5), 0) for a in (-d + 30, -62)] + [(bx((-DW / 2 + 33, -d + 60, z), (-DW / 2 + 59, -60, z + 32), 2), 0) for z in (h - 72, 90)], ["powder"], P)
        for i in range(3):
            z, m = 68 + i * 214, (x0 + x1) / 2
            q = [(bx((x0 + 2, -d + 26, z), (x1 - 2, -d + 46, z + 210), 2.5, 3), 0), (C.tube([(m - 50, -d + 8, z + 160), (m + 50, -d + 8, z + 160)], 4.5), 1)]
            for s in (-1, 1):
                p = geo.cylinder(3.5, 0, 20, 20)
                geo.transform(p, Matrix.Rotation(math.radians(90), 4, "X"))
                q.append((B.T._moved(p, (m + s * 36, -d + 28, z + 160)), 1))
            a, b, y0, y1 = x0 + 23, x1 - 23, -d + 45, -70
            q += [(bx((a, y0, z + 14), (a + 13, y1, z + 170), 1.5), 2), (bx((b - 13, y0, z + 14), (b, y1, z + 170), 1.5), 2), (geo.box((a + 12, y1 - 13, z + 15), (b - 12, y1 - 1, z + 169)), 2), (geo.box((a + 12, y0, z + 18), (b - 12, y1 - 12, z + 26)), 2)]
            self.grip(f"D{i}", [O(f"DRAWER{i}", q, ["snow2", "brassy", "oak_y"], P)])
        self.grip("CHEST", [g["CHEST"], g["PLINTH"]])
        self.grip("LEGS", [g["DESK_LEG"]])
        self.grip("TOP", [g["DESK"]])

    def groups(self):
        G_ = {}
        span = dict(HEAD=("head",), RL=("rl_fly", "rl_dn"), RR=("rr_fly", "rr_dn"), FOOT=("ft_fly", "ft_dn"), MATT=("mt_fly", "mt_tip"), K_SIDE=("side", "up"), K_BACK=("back", "up"), CASE=("up",), CHEST=("ch",), LEGS=("leg",), TOP=("top_fly", "top_dn"), D0=("dr0",), D1=("dr1",), D2=("dr2",), TV=("tv_x", "tv_dn"), BASE=("base",))
        for k, r in span.items():
            G_[k] = (int(R[r[0]].t0), int(R[r[-1]].t1), self.g[k][1])
        G_["SEAT"] = (int(R["seat_fly"].t0), int(R["turn"].t1), [self.seat])
        G_["BAG"] = (int(R["bag_fly"].t0), self.END, [self.hang])
        G_["SLATS"] = (148, 234, self.slats)
        return G_

    # ------------------------------------------------ where everything is at frame f
    def pose_parts(self, f):
        L = lambda k: R[k].left(f)                                                              # noqa: E731
        out = []

        def sunk(k):
            r, h = RISES.get(k, ("head", 0))
            return -h * (1 - C.span(f, R[r].t0 - RISE, R[r].t0)) if h else 0.0

        def put(k, x=0.0, y=0.0, z=0.0):
            e, z = self.g[k][0], z + sunk(k)
            e.location = Vector(e["loc"]) + Vector((x, y, z)) * MM
            out.append((e, "location"))
            return e
        put("HEAD", 0, -L("head"), 0)
        for k, r in (("RL", "rl"), ("RR", "rr"), ("FOOT", "ft")):
            put(k, 0, -L(r + "_fly") - L(r + "_in"), L(r + "_dn"))
        a = math.radians(L("mt_tip"))
        e = put("MATT", 230.0 * math.sin(a) + 2, -L("mt_fly"), L("mt_dn"))
        e.rotation_euler = (0, -a, 0)
        out.append((e, "rotation_euler"))
        put("CASE", 0, -L("case"))
        self.case.rotation_euler = (math.radians(L("up")), 0, 0)
        out.append((self.case, "rotation_euler"))
        put("K_SIDE", L("side"))
        put("K_BACK", 0, 0, L("back"))
        put("CHEST", 0, -L("ch"))
        put("LEGS", 0, -L("leg"))
        put("TOP", 0, -L("top_fly"), L("top_dn"))
        for i, r in enumerate(DRAWERS):
            put(f"D{i}", 0, -L(r))
        put("TV", -L("tv_x"), -L("tv_fly"), L("tv_dn"))
        put("BASE", 0, -L("base"))
        c = SL_LEN - L("roll")
        if 146 <= f <= 238 or f in (0, self.END):
            for objs, s_of in ((self.slats, lambda i: i * SL_P), (self.tape, lambda i: (i + 0.5) * SL_LEN / self.tn)):
                for i, o in enumerate(objs):
                    on, up, phi = rolled(s_of(i), c)
                    # the wood faces in, the strap is the outside of the roll
                    o.location = Vector((BX, SL_Y0 + on - L("sl_fly"), 270.3 + up + L("sl_dn"))) * MM
                    o.rotation_euler = (phi, 0, 0)
                    out += [(o, "location"), (o, "rotation_euler")]
        self.seat.location = Vector((CHX, CHY - L("seat_fly"), L("seat") + sunk("SEAT"))) * MM
        self.seat.rotation_euler = (0, 0, math.radians(CHA - L("turn")))
        self.plug.location = Vector((FACE, T1.PLUGY, T1.RZ + 24)) * MM
        t = f - SWING0
        sw = T1.SWING_A * math.exp(-t / T1.SWING_D) * math.sin(math.tau * t / T1.SWING_T) if t > 0 else 0.0
        m = self.bag_home @ Matrix.Rotation(math.radians(sw), 4, "Y")
        self.hang.location = m.translation + Vector((-L("bag_fly"), 0, L("bag_dn"))) * MM
        q = m.to_quaternion()
        if f and self._q.dot(q) < 0:
            q.negate()
        self._q = q.copy()
        self.hang.rotation_quaternion = q
        for f0, objs in self.later:
            if f in (0, f0 - 1, f0):
                for o in objs:
                    o.hide_render = f < f0
                    out.append((o, "hide_render"))
        on = C.span(f, 690, 702)
        self.tvs["on"] = float(on)
        self.tvl.data.energy = 1e-6 + 9.0 * on
        self.lampd.data.energy = 1e-4 + 9.0 * C.span(f, 676, 682)
        self.box.data.energy = 1e-6 + 4.0 * C.span(f, 556, 572) * (1 - C.span(f, 604, 626))
        return out + [(self.seat, "location"), (self.seat, "rotation_euler"), (self.plug, "location"), (self.hang, "location"), (self.hang, "rotation_quaternion"), (self.tvs, '["on"]'), (self.tvl.data, "energy"), (self.lampd.data, "energy"), (self.box.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Assembly)
