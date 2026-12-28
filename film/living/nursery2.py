"""The nursery, second film: an empty room becomes this room in one take. The crib is closed round its two sides and
bolted, its base and mattress come down into it; the dresser gets its drawers; the shelf gets its cross and its bins;
the dresser goes home to the wall and is strapped to it, so a child cannot pull it over. Same room and things as nursery.py.
python3 nursery2.py <out> <frames> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]      see roombase.main"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nursery as N
import teen2 as T2
from nursery import B, C, CX, CW, G, FPS, MM, P, T, X0, X1, YB, YF, ZB, ZT, Matrix, Run, UNC, Vector, bx, geo, planb, room
from teen2 import ease, fly
import bpy

# Behind the camera a part comes up through the floor before it sets off: switched on in one frame, its shade would blink on the wall.
RISE = 16
RISES = dict(SIDEB=("sb_fly", 1200), BASE=("ba_fly", 1300), MATT=("ma_fly", 1400), CUBE=("cu_fly", 1200))
SWAP1, SWAP2 = 578, 663                                        # things put where the camera is not looking
OFF = 738                                                      # the evening


def thread(t0):
    return Run((t0, 0), (t0 + 4, 1.0), (t0 + 42, 1.0), (t0 + 54, 0.06), dist=N.TURNS * 360.0)


R = N.R                                                        # the straps are drawn from this table, so it is changed in place
R.clear()
R.update(
    er_fly=fly(2, 80, 4000), er_dn=ease(81, 91, 20),
    dr_fly=fly(12, 88, 3500), dr_dn=ease(89, 99, 20),
    sb_fly=fly(50, 114, 3300), sb_in=ease(115, 129, 60),
    sf_fly=fly(84, 134, 2300), sf_in=ease(135, 149, 60),
    el_fly=fly(118, 172, 2700), el_dn=ease(173, 183, 20),
    end=Run((192, 0), (198, 1.0), (205, 1.0), (209, 0.4), (220, 0.4), dist=60.0),
    TF_p=N.push(224), TF_t=thread(238), TB_p=N.push(226), TB_t=thread(240), BF_p=N.push(225), BF_t=thread(239), BB_p=N.push(227), BB_t=thread(241),
    ba_fly=fly(298, 348, 2500), ba_dn=ease(350, 378, 730),
    ma_fly=fly(352, 408, 2800), ma_dn=ease(409, 437, 730),
    d0=Run((444, 0), (457, 1.0), (472, 1.0), (484, 0.10), dist=1900), d1=Run((452, 0), (465, 1.0), (480, 1.0), (492, 0.10), dist=2150),
    d2=Run((460, 0), (473, 1.0), (488, 1.0), (500, 0.10), dist=1900), d3=Run((468, 0), (481, 1.0), (496, 1.0), (508, 0.10), dist=1900),
    cu_fly=fly(484, 536, 2600), cu_dn=ease(537, 546, 20),
    c_mid=fly(534, 572, 1700), c_lo=fly(550, 588, 1700), c_up=fly(558, 596, 1700),
    b0=fly(578, 614, 1300), b1=fly(586, 622, 1300),
    dresser=Run((676, 0), (684, 1.0), (694, 1.0), (706, 0), dist=120.0),
    S0=Run((708, 0), (713, 1.0), (720, 1.0), (726, 0.15), dist=1.0), S1=Run((714, 0), (719, 1.0), (726, 1.0), (732, 0.15), dist=1.0),
)


def check_motion():
    """Nothing is thrown, nothing dropped, and each thing waits for the one it needs."""
    for k, r in R.items():
        if k[-2:] in ("_t", "_p") or k in ("S0", "S1"):
            continue
        v = max(abs(r.left(f / 4) - r.left(f / 4 + 1)) for f in range(int(r.t0) * 4, int(r.t1) * 4))
        assert r.accel() < 0.45 * G, f"{k} {r.accel() / G:.2f} g"
        assert v < 80, f"{k} {v:.0f} mm a frame"
        if k.endswith("_dn"):
            assert (r.t1 - r.t0) / FPS > (2 * r.dist / G) ** 0.5, k
    for k in N.JOINT:
        assert R[k + "_t"].peak() <= 36.0 and R[k + "_p"].t0 >= R["end"].t1 and R[k + "_t"].t0 >= R[k + "_p"].t1
    assert R["dresser"].accel() < 0.25 * G
    for a, b in (("er_dn", "sb_in"), ("sb_in", "end"), ("sf_in", "end"), ("el_dn", "end"), ("TB_t", "ba_dn"), ("ba_dn", "ma_dn"), ("dr_dn", "d0"), ("cu_dn", "c_lo"), ("d3", "dresser"), ("dresser", "S0")):
        assert R[a].t1 <= R[b].t0, (a, b)
    for f in range(671, 736):
        for i in (0, 1):
            fr, tail = N.strap_lengths(i, f)
            assert abs(fr + tail - N.FREE - N.TAIL0) < 1e-6
    return True


W0 = dict(N.K9)
KA = dict(at=room(-960, -420, 520), az=17.0, el=17.0, w=3.0, lens=33, fstop=8)
KB = dict(at=room(-900, -380, 640), az=15.0, el=24.0, w=3.0, lens=33, fstop=8)
KD = dict(at=room(1240, -420, 520), az=17.0, el=13.0, w=2.5, lens=35, fstop=8)
KS = dict(at=room(195, -230, 415), az=-10.0, el=12.0, w=1.46, lens=38, fstop=8)


class Nursery2(N.Nursery):
    NAME = "nursery2"
    END = 803
    SUNSET = (OFF, OFF + 42)
    KEYS = ([dict(W0, f=0)] + planb._move(10, W0, 92, KA, 2) + planb._move(146, KA, 192, N.K1a, 1) + planb._move(222, N.K1a, 240, N.K1b, 0)
            + planb._move(290, N.K1b, 340, KB, 1) + planb._move(420, KB, 462, KD, 1) + planb._move(504, KD, 544, KS, 1)
            + B.over(planb._move(620, KS, 672, N.K2, 1), 120) + planb._move(728, N.K2, 778, N.K8, 2) + [dict(W0, f=802), dict(W0, w=4.54, f=END)])
    TALL = ([0, 10, 92, 146, 192, 240, 290, 340, 420, 462, 504, 544, 620, 672, 728, 778, END], [1.08, 1.08, 0.72, 0.72, 0.80, 0.60, 0.60, 0.72, 0.72, 0.62, 0.62, 0.68, 0.68, 0.62, 0.62, 1.04, 1.08])
    TALL_SIDE = ([0, END], [0.0, 0.0])
    grip = T2.Assembly.grip

    def build(self):
        self.g = {}
        super().build()
        g = bpy.data.objects
        self.new_crib()
        self.new_dresser()
        self.new_shelf()
        n = [o.name for o in self.col.objects]
        pick = lambda *p: [g[k] for k in n if any(k == q or (q.endswith("*") and k.startswith(q[:-1])) for q in p)]    # noqa: E731
        self.later = [
            (SWAP1, pick("DLAMP", "SHADE", "SHADERIM", "VASE", "DBOOK*", "BUCKLE*", "WALLPLATE*", "STRAP*")),
            (SWAP2, pick("RUG", "KBOOK*", "BLOCK*", "BLANKET", "NIGHT*", "ART", "BEAR*", "RING*", "BASKET", "BALL*")),
        ]
        first = dict(ENDR="er_fly", SIDEB="sb_fly", SIDEF="sf_fly", BASE="ba_fly", MATT="ma_fly", CUBE="cu_fly", CMID="c_mid", CLO="c_lo", CUP="c_up", BIN0="b0", BIN1="b1", D0="d0", D1="d1", D2="d2", D3="d3")
        self.later += [(int(R[r].t0) - (RISE if k in RISES else 0), self.g[k][1]) for k, r in first.items()]
        self.later += [(int(R["el_fly"].t0), list(self.endp.children)), (int(R["dr_fly"].t0), pick("DRESSER", "DR_LEGS"))]

    def new_crib(self):
        O, g = self.H.ob, bpy.data.objects
        turn = Matrix.Rotation(math.radians(90), 4, "Y")
        for nm, y, s in (("F", YF, 1), ("B", YB, -1)):
            # the ledge the base lies on, and the dowels of the far end
            a, b = sorted((y + s * 14, y + s * 30))
            led = O("LEDGE" + nm, [(bx((X0 + P + 4, a, 262), (X1 - P - 4, b, 281.8), 2), 0)], ["oak_x"])
            dow = []
            for z in (ZT, ZB):
                for dz in (-12.5, 12.5):
                    q = geo.lathe([(0, -12), (4, -12), (4, 12.5), (3, 14), (0, 14)], 24)
                    geo.transform(q, turn)
                    dow.append((T._moved(q, (X1 - P, y, z + dz)), 0))
            d = O("FARDOW" + nm, dow, ["oak_x"], smooth=40)
            o = [g[f"RAIL{lv}{nm}"] for lv in "TB"] + [g[f"NUT{lv}{nm}"] for lv in "TB"] + [g[f"DOWEL{lv}{nm}{i}"] for lv in "TB" for i in (0, 1)] + [g["BARS" + nm], led, d]
            self.cribs += [led, d]
            w = {k: k.matrix_world.copy() for k in o}
            bpy.context.view_layer.update()
            w = {k: k.matrix_world.copy() for k in o}
            self.grip("SIDE" + nm, o)
            for k, m in w.items():
                k.matrix_basis = m                                                             # the handle stands at the origin
        self.grip("ENDR", [g["POST1F"], g["POST1B"], g["ENDRAIL1"], g["ENDBARS1"]])
        self.cribs.remove(g["BASE"])
        g.remove(g["BASE"])
        y0, y1, x0, x1 = YF + 22, YB - 22, X0 + 50, X1 - 50
        n, bw = 13, 62.0
        q = [(bx((x0 + 12 + i * (x1 - x0 - 24 - bw) / (n - 1), y0, 282), (x0 + 12 + i * (x1 - x0 - 24 - bw) / (n - 1) + bw, y1, 290), 1.5), 0) for i in range(n)]
        base = O("BASE", q, ["oak_y"])
        bat = O("BATTENS", [(bx((x0, y, 289.8), (x1, y + 44, 296.5), 1.5), 0) for y in (y0 + 60, (y0 + y1) / 2 - 22, y1 - 104)], ["oak_x"])
        self.cribs += [base, bat]
        self.grip("BASE", [base, bat])
        self.grip("MATT", [g["CRIBMAT"]])

    def new_dresser(self):
        O, g = self.H.ob, bpy.data.objects
        w, d, h, x = 1100.0, 480.0, 820.0, 1300.0
        g.remove(g["DRESSER"])
        at0 = (x, -4, 0)
        zm = 160 + (h - 172) / 2 - 4
        body = [(bx((-w / 2, -d, 140), (-w / 2 + 18, 0, h), 4, 3), 0), (bx((w / 2 - 18, -d, 140), (w / 2, 0, h), 4, 3), 0), (bx((-w / 2 + 2, -d + 0.3, h - 20), (w / 2 - 2, -0.3, h - 0.1), 3, 3), 0),
                (bx((-w / 2 + 17, -d + 1, 140.5), (w / 2 - 17, -1, 157), 2), 0), (bx((-8, -d + 1, 156), (8, -8, h - 19), 1.5), 0), (geo.box((-w / 2 + 17, -9, 156), (w / 2 - 17, -3, h - 19)), 0)]
        body += [(bx((a, -d + 1, zm - 8), (b, -d + 60, zm + 8), 1.5), 0) for a, b in ((-w / 2 + 17, -7), (7, w / 2 - 17))]
        for i in (0, 1):                                                                       # the runners
            for j in (0, 1):
                z = 160 + j * (h - 172) / 2 + 70
                a, b = (-w / 2 + 18, -8) if i == 0 else (8, w / 2 - 18)
                body += [(bx((p, -d + 8, z), (p + 7, -40, z + 26), 1.2), 1) for p in (a - 0.5, b - 6.5)]
        new = [O("DRESSER", body, ["lacq", "boltz"], at0)]
        draw = []
        for i in (0, 1):
            for j in (0, 1):
                x0, z0, hh = -w / 2 + 18 + i * (w / 2 - 14), 160 + j * (h - 172) / 2, (h - 172) / 2 - 8
                q = [(bx((x0, -d - 14, z0), (x0 + w / 2 - 22, -d - 0.4, z0 + hh), 2.5, 3), 0)]
                xm = x0 + w / 4 - 11
                q.append((C.tube([(xm - 70, -d - 36, z0 + hh / 2), (xm + 70, -d - 36, z0 + hh / 2)], 5), 1))
                for s in (-1, 1):
                    p = geo.cylinder(4, 0, 26, 24)
                    geo.transform(p, Matrix.Rotation(math.radians(90), 4, "X"))
                    q.append((T._moved(p, (xm + s * 52, -d - 12, z0 + hh / 2)), 1))
                a, b = (-w / 2 + 27, -17) if i == 0 else (17, w / 2 - 27)
                ya, yb, z1 = -d - 1, -60, z0 + hh - 60
                q += [(bx((a, ya, z0 + 14), (a + 13, yb, z1), 1.5), 2), (bx((b - 13, ya, z0 + 14), (b, yb, z1), 1.5), 2), (geo.box((a + 12, yb - 13, z0 + 15), (b - 12, yb - 1, z1 - 1)), 2), (geo.box((a + 12, ya, z0 + 18), (b - 12, yb - 12, z0 + 26)), 2)]
                draw.append(O(f"DRAWER{len(draw)}", q, ["lacq", "brassy", "oak_y"], at0))
        bpy.context.view_layer.update()
        for o in new + draw:
            m = o.matrix_world.copy()
            o.parent = self.dr
            o.matrix_world = m
        self.draw = draw
        for i, o in enumerate(draw):
            self.g[f"D{i}"] = (o, [o])
            o["loc"] = tuple(o.location)

    def new_shelf(self):
        O, g = self.H.ob, bpy.data.objects
        for k in ("CUBE_S", "CUBE_H", "CUBE_B"):
            g.remove(g[k])
        w, h, d, base = 760.0, 820.0, 300.0, (290, -28, 0)                  # clear of the skirting
        s = O("CUBE_S", [(bx((k * (w / 2) - (22 if k > 0 else 0), -d, 0), (k * (w / 2) + (0 if k > 0 else 22), 0, h), 2.5, 3), 0) for k in (-1, 1)], ["oak_z"], base)
        t = O("CUBE_H", [(bx((-w / 2 + 20, -d + 4, z), (w / 2 - 20, -4, z + 22), 1.5), 0) for z in (40, h - 22.5)], ["oak_x"], base)
        b = O("CUBE_B", [(geo.box((-w / 2 + 10, -6, 40), (w / 2 - 10, -1, h - 10)), 0)], ["oak_z"], base, smooth=0)
        self.grip("CUBE", [s, t, b])
        self.grip("CMID", [O("CUBE_M", [(bx((-w / 2 + 22.3, -d + 4, 410), (w / 2 - 22.3, -7, 432), 1.5), 0)], ["oak_x"], base)])
        self.grip("CLO", [O("CUBE_LO", [(bx((-11, -d + 8, 62.3), (11, -7, 409.7), 1.5), 0)], ["oak_z"], base)])
        self.grip("CUP", [O("CUBE_UP", [(bx((-11, -d + 8, 432.3), (11, -7, h - 22.8), 1.5), 0)], ["oak_z"], base)])
        for i in (0, 1):
            g[f"BIN{i}"].location.y -= 26 * MM
            self.grip(f"BIN{i}", [g[f"BIN{i}"]])

    def lights(self):
        super().lights()

    def groups(self):
        span = dict(ENDR=("er_fly", "er_dn"), SIDEB=("sb_fly", "sb_in"), SIDEF=("sf_fly", "sf_in"), BASE=("ba_fly", "ba_dn"), MATT=("ma_fly", "ma_dn"), CUBE=("cu_fly", "cu_dn"), CMID=("c_mid",), CLO=("c_lo",), CUP=("c_up",), BIN0=("b0",), BIN1=("b1",), D0=("d0",), D1=("d1",), D2=("d2",), D3=("d3",))
        q = {k: (int(R[r[0]].t0), int(R[r[-1]].t1), self.g[k][1]) for k, r in span.items()}
        q["ENDL"] = (int(R["el_fly"].t0), 220, [self.endp])
        q["DRESSER"] = (int(R["dr_fly"].t0), 99, [bpy.data.objects[k] for k in ("DRESSER", "DR_LEGS")])
        return q

    # -------------------------------------------------- where everything is at frame f
    def pose_parts(self, f):
        L = lambda k: R[k].left(f)                                                              # noqa: E731
        out = []

        def put(k, x=0.0, y=0.0, z=0.0):
            e = self.g[k][0]
            if k in RISES:
                r, h = RISES[k]
                z -= h * (1 - C.span(f, R[r].t0 - RISE, R[r].t0))
            e.location = Vector(e["loc"]) + Vector((x, y, z)) * MM
            out.append((e, "location"))
        put("ENDR", 0, -L("er_fly"), L("er_dn"))
        for k in "BF":
            put("SIDE" + k, -L(f"s{k.lower()}_in"), -L(f"s{k.lower()}_fly"))
        self.endp.location = Vector((-L("end"), -L("el_fly"), L("el_dn"))) * MM
        out.append((self.endp, "location"))
        for k, o in self.bolts.items():
            deg = L(k + "_t")
            o.location = (0, 0, (L(k + "_p") + deg / 360.0 * UNC) * MM)
            o.rotation_euler = (0, 0, math.radians(deg + 25))
            out += [(o, "location"), (o, "rotation_euler")]
        put("BASE", 0, -L("ba_fly"), L("ba_dn"))
        put("MATT", 0, -L("ma_fly"), L("ma_dn"))
        self.dr.location = Vector((0, -L("dresser") - L("dr_fly"), L("dr_dn"))) * MM
        out.append((self.dr, "location"))
        for i in range(4):
            put(f"D{i}", 0, -L(f"d{i}"))
        put("CUBE", 0, -L("cu_fly"), L("cu_dn"))
        for k, r in (("CMID", "c_mid"), ("CLO", "c_lo"), ("CUP", "c_up"), ("BIN0", "b0"), ("BIN1", "b1")):
            put(k, 0, -L(r))
        for f0, objs in self.later:
            if f in (0, f0 - 1, f0):
                for o in objs:
                    o.hide_render = f < f0
                    out.append((o, "hide_render"))
        self.lamp.data.energy = 1e-4 + 14.0 * C.span(f, OFF + 34, OFF + 40)
        self.night["on"] = 0.30 * float(C.span(f, OFF + 43, OFF + 49))
        self.box.data.energy = 1e-6 + 1.6 * C.span(f, 176, 196) * (1 - C.span(f, 292, 316))
        self.eve.data.energy = 1e-6 + 7.0 * C.span(f, OFF + 34, OFF + 50)
        return out + [(self.eve.data, "energy"), (self.lamp.data, "energy"), (self.night, '["on"]'), (self.box.data, "energy")]


if __name__ == "__main__":
    check_motion()
    B.main(Nursery2)
