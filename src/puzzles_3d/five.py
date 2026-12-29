"""The living room with five mistakes, and the same room put right.
python3 five.py <out> <width> <samples> [names,comma]   names: wrong right tv cord mir rod   (README.md says what must stand beside it)

It stands on the room of the home page's plan (room.py). One scene holds both states of every mistake; a picture turns
some on and the others off, so the patches of cut.py fit over the first picture without a seam."""
import math
import os
import sys

W = os.environ["DDC_3D"]
sys.path[:0] = [W, W + "/hero", W + "/src"]
os.environ.setdefault("DD_TEX", W + "/tex")
import bpy
from mathutils import Matrix, Vector

import geo
import materials
import room as R
import studio
from common import plant
from house import bx, cyl
from room import at, rotz

MM, TV, C = 0.001, (727.0, 416.0), -1000.0       # half of a 65 inch screen; the middle of the TV wall
DOOR = (560.0, 2560.0, 2150.0)                  # the sliding door in the back wall
Z_HIGH, Z_OK = 1730.0, 1067.0                   # the middle of the screen: too high, and 42 inches from the floor
ROD = (440.0, 2680.0, 2330.0)
SAG = 105.0


def tube(points, r, n=20):
    """A round bar along points, its ends closed."""
    import bmesh
    bm, rings, P = bmesh.new(), [], [Vector(p) for p in points]
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = d.cross(Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))).normalized()
        c = d.cross(s)
        rings.append([bm.verts.new(p + (s * math.cos(a) + c * math.sin(a)) * r) for a in (math.tau * k / n for k in range(n))])
    for p, q in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new([p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]])
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return bm


class Five(R.Room):
    XL, XR = -2950.0, 2850.0
    wall = "wall4"
    win = (-2300.0, -1000.0, 650.0, 2250.0)

    def on(self, *names):
        """Everything put after this belongs to these pictures only."""
        self.cur = names or None

    def shell(self):
        super().shell()
        for n in ("BACK", "SKIRT"):
            o = bpy.data.objects[n]
            self.items[self.cur].remove(o)
            bpy.data.objects.remove(o)
        a, b, h = DOOR
        X0, X1, HT, D = self.XL, self.XR, self.HT, self.D
        self.ob("BACK", [(geo.box((X0 - 130, 0, -20), (a, 170, HT)), 0), (geo.box((b, 0, -20), (X1 + 130, 170, HT)), 0), (geo.box((a, 0, h), (b, 170, HT)), 0)], [self.wall], smooth=0)
        self.ob("SKIRT", [(bx((X0, -16, 0), (a - 50, 0, 110), 3), 0), (bx((b + 50, -16, 0), (X1, 0, 110), 3), 0), (bx((X0, -D, 0), (X0 + 16, 0, 110), 3), 0), (bx((X1 - 16, -D, 0), (X1, 0, 110), 3), 0)], ["snow"])
        f, m = 52.0, (a + b) / 2                 # two leaves of glass in dark frames
        leaf = lambda x0, x1, y: [(bx((x0, y, 20), (x0 + f, y + 45, h), 3), 0), (bx((x1 - f, y, 20), (x1, y + 45, h), 3), 0), (bx((x0 + f, y, 20), (x1 - f, y + 45, 20 + f), 3), 0), (bx((x0 + f, y, h - f), (x1 - f, y + 45, h), 3), 0)]  # noqa: E731
        self.ob("DOOR", leaf(a, m + 30, 60) + leaf(m - 30, b, 112) + [(bx((a, 40, 0), (b, 165, 20), 2), 0), (cyl(m - 60, 40, 960, 1160, 9), 0)], ["black"])
        self.ob("PANES", [(geo.box((a + f, 82, 70), (m - 20, 86, h - f)), 0), (geo.box((m + 20, 134, 70), (b - f, 138, h - f)), 0)], ["glass"])
        self.ob("BALCONY", [(geo.box((a - 1600, 170, -40), (b + 1600, 1700, -5)), 0)], ["stone"])
        rail = [(bx((a - 1600, 1600, 1040), (b + 1600, 1650, 1085), 6), 0)] + [(cyl(x, 1625, -5, 1045, 8), 0) for x in range(int(a) - 1600, int(b) + 1600, 118)]
        self.ob("RAIL", rail, ["snow"])
        self.ob("SEA", [(geo.box((-7000, 9000, -5000), (13000, 9010, 7000)), 0)], ["outdoors"])

    def build(self):
        c = C
        self.ob("RUG", [(bx((-1500, -900, 0), (1500, 900, 14), 6), 0)], ["oat"], (c + 100, -2050, 1))
        self.armchair(at(1500, -1750, 0) @ rotz(-52), "boucle")
        self.ob("CTT", [(geo.lathe([(0, 372), (400, 372), (408, 382), (408, 398), (400, 408), (0, 408)], 96), 0)], ["walnut_x"], (c - 100, -2150, 14), 50)
        self.ob("CTB", [(geo.lathe([(0, 0), (210, 0), (216, 8), (140, 40), (140, 340), (216, 366), (210, 372), (0, 372)], 96), 0)], ["walnut_x"], (c - 100, -2150, 14), 50)
        self.put("CTK", [(bx((-150, -105, 0), (150, 105, 30), 3), 0), (bx((-125, -90, 30), (120, 88, 54), 3), 1)], ["coral", "paper"], at(c - 190, -2160, 422) @ rotz(18))
        p = plant(self, 1.0, 7, "PLANT")
        p.location = (0.36, -0.36, 0)
        w, d, h = 1640.0, 420.0, 450.0           # the console
        b = [(bx((-w / 2, -d, 110), (w / 2, 0, h), 9, 3), 0)]
        for k in range(4):
            x0 = -w / 2 + 14 + k * (w - 28) / 4
            b.append((bx((x0 + 3, -d - 16, 126), (x0 + (w - 28) / 4 - 3, -d + 4, h - 16), 5), 0))
        self.ob("CN", b, ["walnut_x"], (c, -6, 0))
        self.legs("CNL", [(c + i * (w / 2 - 90), -6 - d / 2 + e * (d / 2 - 60)) for i in (-1, 1) for e in (-1, 1)], 0, 112, 13, 18, "brassy")
        self.ob("CNV", [(geo.lathe([(0, 0), (40, 0), (66, 44), (68, 84), (40, 130), (28, 146), (34, 160), (27, 160), (20, 146), (0, 130)], 56), 0)], ["clay"], (c - 690, -210, h), 50)
        self.put("CNB", [(bx((-120, -90, 0), (120, 90, 26), 3), 0), (bx((-100, -82, 26), (104, 80, 48), 3), 1)], ["teal", "paper"], at(c + 640, -210, h) @ rotz(-9))
        for z, tag in ((Z_HIGH, "tv0"), (Z_OK, "tv1")):
            self.on(tag)
            self.ob("TV" + tag, [(bx((-TV[0], -52, -TV[1]), (TV[0], -16, TV[1]), 7, 3), 0)], ["black"], (c, 0, z))
            self.ob("TVS" + tag, [(geo.box((-TV[0] + 12, -54, -TV[1] + 14), (TV[0] - 12, -52.4, TV[1] - 14)), 0)], ["sea"], (c, 0, z))
        ox, oz = c + 960, 300                    # the outlet beside the console
        self.on()
        self.ob("OUTL", [(bx((-36, -8, -58), (36, 0, 58), 4, 3), 0)], ["snow"], (ox, 0, oz))
        for z, tag in ((Z_HIGH, "tv0"), (Z_OK, "tv1")):
            top = z - TV[1] + 30
            self.on(tag + "cord0")               # three cables hang down the wall, each its own way
            for i, (dx, sag, r, m) in enumerate(((420, 250, 5.5, "wire"), (500, 120, 4.5, "wire"), (560, 400, 3.5, "snow"))):
                n, p = 40, []
                for k in range(n + 1):
                    t = k / n
                    x = c + dx + (960 - dx) * t ** 2.2 + 26 * math.sin(t * 7 + i * 2)
                    zz = top + (oz - top) * t - sag * 0.55 * math.sin(math.pi * t) * t
                    p.append((x, -13 - 7 * i, max(zz, 40)))
                self.ob(f"CORD{tag}{i}", [(tube(p, r), 0)], [m], smooth=80)
            self.ob("PLUG" + tag, [(bx((-22, -52, -22), (22, -8, 22), 6, 3), 0)], ["wire"], (ox, 0, oz - 4))
            self.on(tag + "cord1")               # a painted cover down to the console
            self.ob("COVER" + tag, [(bx((-26, -24, 300), (26, 0, top), 5, 3), 0)], ["snow"], (c + 260, 0, 0))
        # the tall cabinet: leaning off the wall, and straight with two brackets
        cw, ch, cd, x = 860.0, 2060.0, 340.0, self.XL + 470
        for tag in ("cab0", "cab1"):
            self.on(tag)
            M = at(x, -16, 0) if tag == "cab1" else at(x, -16 - cd, 0) @ Matrix.Rotation(math.radians(4.6), 4, "X") @ at(0, cd, 0)
            b = [(bx((-cw / 2, -cd, 0), (-cw / 2 + 24, 0, ch), 3), 0), (bx((cw / 2 - 24, -cd, 0), (cw / 2, 0, ch), 3), 0), (geo.box((-cw / 2 + 10, -7, 40), (cw / 2 - 10, -1, ch - 10)), 0)]
            zs = [40, 700, 1040, 1380, 1720, ch - 24]
            b += [(bx((-cw / 2 + 22, -cd + 3, z), (cw / 2 - 22, -4, z + 24), 2), 0) for z in zs]
            b += [(bx((s * 206 - 200, -cd - 18, 52), (s * 206 + 200, -cd + 2, 706), 4), 0) for s in (-1, 1)]
            b += [(cyl(s * 34, -cd - 34, 330, 460, 6), 1) for s in (-1, 1)]
            self.put("CAB" + tag, b, ["oak", "brassy"], M)
            import random
            r, by = random.Random(5), {}
            for z, a, e in ((724, -.95, .2), (1064, -.2, .95), (1404, -.95, .45), (1744, -.6, .7)):
                q, lim = a * (cw / 2 - 26), e * (cw / 2 - 26)
                while q < lim:
                    t, hh = r.uniform(20, 46), r.uniform(190, 285)
                    by.setdefault(r.choice(["coral", "paper", "teal", "mustard", "clay", "navy", "oat"]), []).append((bx((q, -cd + 60 + r.uniform(0, 30), z), (q + t - 1.5, -40, z + hh), 2), 0))
                    q += t
            for k, l in by.items():
                self.put(f"BK{tag}{k}", l, [k], M)
            self.put("CV" + tag, [(geo.lathe([(0, 0), (48, 0), (76, 50), (80, 110), (42, 170), (30, 196), (36, 214), (28, 214), (22, 196), (0, 170)], 48), 0)], ["paper"], M @ at(260, -170, 724), 50)
            if tag == "cab1":
                for s in (-1, 1):
                    self.ob(f"BRK{s}", [(bx((-20, -90, 0), (20, 0, 5), 1), 0), (bx((-20, -5, 0), (20, 0, 80), 1), 0)], ["brassy"], (x + s * 300, -1, ch + 1))
        # the heavy mirror: askew on one nail, and level on a hidden cleat
        mx, mw, mh = 165.0, 520.0, 860.0
        for tag in ("mir0", "mir1"):
            self.on(tag)
            M = at(mx, 0, 1960) @ Matrix.Rotation(math.radians(-8), 4, "Y") @ at(0, 0, -mh / 2 - 130) if tag == "mir0" else at(mx, 0, 1530)
            fr = 46
            b = [(bx((-mw / 2, -48, -mh / 2), (-mw / 2 + fr, -4, mh / 2), 6), 0), (bx((mw / 2 - fr, -48, -mh / 2), (mw / 2, -4, mh / 2), 6), 0),
                 (bx((-mw / 2 + 1, -47, mh / 2 - fr), (mw / 2 - 1, -5, mh / 2), 6), 0), (bx((-mw / 2 + 1, -47, -mh / 2), (mw / 2 - 1, -5, -mh / 2 + fr), 6), 0),
                 (geo.box((-mw / 2 + 20, -26, -mh / 2 + 20), (mw / 2 - 20, -20, mh / 2 - 20)), 1)]
            self.put("MIR" + tag, b, ["brassy", "mirror"], M)
            if tag == "mir0":
                top = [M.to_3x3() @ Vector((s * 190, 0, mh / 2 - 10)) + M.translation / MM for s in (-1, 1)]
                for i, q in enumerate(top):
                    self.ob(f"WIREM{i}", [(tube([(q.x, -8, q.z), (mx, -14, 1962)], 2.6), 0)], ["wire"], smooth=80)
                n = geo.cylinder(5, 0, 46, 20)
                geo.transform(n, Matrix.Rotation(math.radians(72), 4, "X"))
                self.ob("NAIL", [(n, 0)], ["wire"], (mx, 0, 1956))
        # the rod over the sliding door
        a, e, z = ROD
        for tag in ("rod0", "rod1"):
            self.on(tag)
            y, sag = -95.0, SAG if tag == "rod0" else 0.0
            low = lambda x: z - sag * math.sin(math.pi * min(1, max(0, (x - a) / (e - a)))) ** 1.3  # noqa: E731
            p = [(a + (e - a) * i / 60, y, low(a + (e - a) * i / 60)) for i in range(61)]
            b = [(tube(p, 13), 0)] + [(bx((q - 9, y - 8, z - 10), (q + 9, 0, z + 10), 2), 0) for q in (a + 60, e - 60)]
            if tag == "rod1":
                b += [(bx(((a + e) / 2 - 9, y - 8, z - 24), ((a + e) / 2 + 9, 0, z - 10), 2), 0), (bx(((a + e) / 2 - 16, -6, z - 50), ((a + e) / 2 + 16, 0, z + 40), 2), 0)]
            b += [(R.T._moved(geo.lathe([(0, -26), (18, -18), (26, 0), (18, 18), (0, 26)], 24), (q, y, z)), 0) for q in (a - 14, e + 14)]
            self.ob("ROD" + tag, b, ["brassy"], smooth=60)
            for i, q in enumerate((a + 330, e - 330) if tag == "rod1" else (a + 380, e - 400)):
                o = self.put(f"CURT{tag}{i}", [(R.curtain(430, 2290, 9, 40), 0)], ["snow"], at(q, y, low(q) - 6) @ Matrix.Rotation(math.radians((low(q + 200) - low(q - 200)) / 400 * -57), 4, "Y"), 80)
                o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        self.on()


PICS = dict(wrong="tv0 tv0cord0 cab0 mir0 rod0", right="tv1 tv1cord1 cab1 mir1 rod1", tv="tv1 tv1cord0 cab0 mir0 rod0", cord="tv0 tv0cord1 cab0 mir0 rod0",
            mir="tv0 tv0cord0 cab0 mir1 rod0", rod="tv0 tv0cord0 cab0 mir0 rod1")


def outdoors():
    """Sky over the ocean, far behind the glass."""
    m, g, b = materials._new("outdoors")
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    sky = g.mix(g.maprange(z, 0.9, 4.5, 0.0, 1.0), (0.98, 0.93, 0.84, 1), (0.50, 0.70, 0.86, 1))
    sea = g.mix(g.maprange(z, -2.0, 0.9, 0.0, 1.0), (0.05, 0.27, 0.29, 1), (0.22, 0.47, 0.50, 1))
    g.set(b, "Base Color", (0, 0, 0, 1))
    g.set(b, "Emission Color", g.mix(g.math("GREATER_THAN", z, 0.9), sea, sky))
    g.set(b, "Emission Strength", 1.7)
    materials._made["outdoors"] = m


def main(out, width, spp, only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc["mood"] = "stage"
    R.daysky()
    R.game()
    outdoors()
    s = Five(sc)
    s.lights()
    s.area.data.energy = 70
    d = studio.area("Door", (1.56, 0.6, 1.2), (0.6, -2.4, 0.6), 1.9, 60, (0.95, 0.98, 1.0), size_y=2.0, spread=150, collection=s.col)
    d.visible_camera = d.visible_glossy = False
    cd = bpy.data.cameras.new("C")
    cam = bpy.data.objects.new("C", cd)
    s.col.objects.link(cam)
    sc.camera = cam
    cam.location = (-0.05, -6.1, 1.42)
    cam.rotation_euler = (math.radians(90), 0, 0)   # level: every upright stays upright
    cd.sensor_width, cd.lens, cd.shift_y, cd.clip_start = 36, 36 * 6.1 / 5.75, -0.032, 0.05
    studio.render_setup(sc, res=(width, round(width * 9 / 16)), samples=spp, gpu=False, transparent=False)
    sc.cycles.transparent_max_bounces = 12
    sc.render.use_persistent_data = True
    os.makedirs(out, exist_ok=True)
    for name in only or PICS:
        on = PICS[name].split()
        for k, obs in s.items.items():
            for o in obs:
                o.hide_render = bool(k) and k != "room" and not set(k) & set(on)
        sc.render.filepath = f"{out}/five-{name}.png"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), int(a[2]), a[3].split(",") if len(a) > 3 else None)
