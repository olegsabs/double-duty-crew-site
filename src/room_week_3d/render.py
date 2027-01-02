"""The room of the week, number one: an empty living room after a move, and every job of the game as its own layer.
python3 render.py <out> <width> <samples> [names,comma]   (README.md says what must stand beside it)
names: before after = the whole room; empty and the layers of LAYERS = the parts for cut.py.

It stands on the TV room of the home page's plan (room.py)."""
import math
import os
import sys

W = os.environ["DDC_3D"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [W, W + "/hero", W + "/src", os.path.join(HERE, "..", "puzzles_3d")]
os.environ.setdefault("DD_TEX", W + "/tex")
import bpy
from mathutils import Matrix, Vector

import geo
import room as R
import studio
from five import tube
from house import PAL, bx
from room import at, rotz

PAL.update(card=((.43, .28, .15), .9), card2=((.36, .225, .115), .9), tape=((.62, .50, .33), .5), label=((.74, .72, .68), .8))
# In the order they lie on each other.
LAYERS = ("curtain", "tvfloor", "tv", "cords", "cover", "bar", "box", "dresser", "anchor", "art0", "art", "boards", "shelves")
BEFORE = ("tvfloor", "box", "art0", "boards")
AFTER = ("curtain", "tv", "cover", "bar", "dresser", "anchor", "art", "shelves")
C = -150.0                 # the middle of the TV
DX = -1470.0               # the middle of the dresser
lean = lambda x, y, d: at(x, y, 0) @ Matrix.Rotation(math.radians(-d), 4, "X")  # noqa: E731


class Week(R.Living):
    def build(self):
        super().build()
        for k in ("console", "tv", "cover"):       # this room hangs its TV over a bare wall, in steps
            for o in self.items.pop(k):
                bpy.data.objects.remove(o)
        self.items["bar"] = self.items.pop("sound")
        outlet = lambda n: self.ob("OUT" + n, [(bx((-36, -8, 250), (36, 0, 365), 4, 3), 0)], ["snow"], (C + 30, 0, 0))  # noqa: E731

        self.cur = "tv"
        self.ob("TVW", [(bx((-727, -52, -416), (727, -16, 416), 7, 3), 0)], ["black"], (C, 0, 1420))
        self.ob("TVWS", [(geo.box((-715, -54, -402), (715, -52.4, 402)), 0)], ["sea"], (C, 0, 1420))

        self.cur = "tvfloor"                       # leaning on the wall, switched off, its cords on the floor
        M = lean(C - 40, -215, 13)
        self.put("TVF", [(bx((-727, -36, 2), (727, 0, 834), 7, 3), 0)], ["black"], M)
        self.put("TVFS", [(geo.box((-715, -38, 16), (715, -36.4, 820)), 0)], ["off"], M)
        outlet("F")
        for i, (r, m, s) in enumerate(((6, "wire", 0.0), (5, "wire", 1.7), (4, "snow", 3.1))):
            p = [(C + 715 + 20 * i, -120, 230 - 40 * i)]
            for k in range(70):
                t = k / 69
                a = t * (9 + i * 2) + s
                p.append((C + 690 + 230 * math.cos(a) * (.45 + .55 * t) + 130 * t, -470 + 190 * math.sin(a * 1.1) - 30 * i, r + 2 + 7 * i + 6 * math.sin(a * 2.3)))
            self.ob(f"TAN{i}", [(tube(p, r), 0)], [m], smooth=80)

        self.cur = "cords"                         # the TV hangs, and so does everything behind it
        outlet("C")
        for i, (x, sway, low, r, m) in enumerate(((-150, 150, 330, 6, "wire"), (-40, -120, 120, 5, "wire"), (90, 110, 40, 4.5, "snow"), (190, -60, 300, 5.5, "wire"))):
            p = []
            for k in range(50):
                t = k / 49
                x1 = x * (1 - t) ** .8 + 30 * t + sway * math.sin(math.pi * t * 1.6) * (1 - t * .4)
                z = 1030 + (low - 1030) * min(1, t / .78) ** 1.1 if t < .78 else low + (300 - low) * ((t - .78) / .22) ** 1.4
                p.append((C + x1, -16 - 8 * i, max(z, 12)))
            self.ob(f"CRD{i}", [(tube(p, r), 0)], [m], smooth=80)
        self.ob("PLG", [(bx((-24, -50, 262), (24, -8, 352), 8, 3), 0)], ["wire"], (C + 30, 0, 0))

        self.cur = "cover"
        self.ob("COVW", [(bx((-26, -26, 112), (26, 0, 1012), 5, 3), 0)], ["snow"], (C + 30, 0, 0))

        self.cur = "box"                           # the dresser as it comes: two flat boxes
        for n, (w, d, h, z, x, y, a, m) in enumerate(((1180, 560, 190, 0, DX, -420, 3, "card"), (1010, 480, 150, 191, DX + 20, -410, -6, "card2"))):
            B = at(x, y, z) @ rotz(a)
            self.put(f"BOX{n}", [(bx((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 5), 0), (bx((-w / 2 - 1, -38, h - 60), (w / 2 + 1, 38, h + 1.2), 1), 1),
                                 (geo.box((w / 2 - 330, -d / 2 - 1.5, 30), (w / 2 - 90, -d / 2, h - 34)), 2)], [m, "tape", "label"], B)
        self.put("BAGS", [(bx((-70, -50, 0), (70, 50, 26), 12, 4), 0)], ["label"], at(DX - 190, -470, 342) @ rotz(24))

        self.cur = "dresser"
        D = at(DX, -6, 0)
        self.dresser(D, "walnut_x", 1000, 470, 800)
        self.cur = "anchor"
        for k in (-1, 1):
            q = k * 90 - 10
            self.ob(f"ANC{k}", [(bx((-22, -7, 790), (22, 0, 905), 2), 0), (bx((-22, -70, 800), (22, 0, 806), 2), 0)], ["brassy"], (DX + q, 0, 0))

        self.cur = "art"
        self.art("ARTW", at(DX, -2, 1560), 640, 780)
        self.cur = "art0"
        self.art("ARTF", lean(840, -160, 11) @ at(0, 0, 391), 640, 780)
        self.cur = "boards"                        # two shelves still in their places by the wall
        for i, (x, y, a) in enumerate(((1262, -150, 10), (1330, -235, 13))):
            self.put(f"BRD{i}", [(bx((-110, -36, 0), (110, 0, 780), 4, 3), 0)], ["oak"], lean(x, y, a))


def main(out, width, spp, only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc["mood"] = "stage"
    R.daysky()
    R.game()
    R.S("off", (.012, .014, .016), .12)
    s = Week(sc)
    s.lights()
    cd = bpy.data.cameras.new("C")
    c = bpy.data.objects.new("C", cd)
    s.col.objects.link(c)
    sc.camera = c
    p, t, lens = s.cam
    c.location = p
    c.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    c.rotation_euler.x = math.radians(90)          # uprights stay upright
    cd.lens, cd.sensor_width, cd.sensor_fit, cd.clip_start = lens, 36, "HORIZONTAL", .05
    cd.shift_y = (t[2] - p[2]) / (Vector(t[:2]) - Vector(p[:2])).length * lens / 36
    studio.render_setup(sc, res=(width, round(width * .9)), samples=spp, gpu=False, transparent=False)
    sc.cycles.diffuse_bounces = 4
    sc.cycles.adaptive_threshold = .02
    sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = True
    os.makedirs(out, exist_ok=True)

    def shot(name, on, alone=None):
        for k, obs in s.items.items():
            for o in obs:
                o.hide_render = k != alone if alone else not (k in (None, "room") or k in on)
        sc.render.film_transparent = bool(alone)
        sc.cycles.samples = 16 if alone else spp
        sc.render.image_settings.color_mode = "RGBA" if alone else "RGB"
        sc.render.filepath = f"{out}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for n in only or ("empty", *LAYERS):
        if n in ("before", "after", "empty", "loose"):
            shot(n, {"before": BEFORE, "after": AFTER, "empty": (), "loose": ("tv", "cords", "dresser", "anchor", "boards", "art0")}[n])
        else:
            shot(n, (n,))
            shot(n + "-mask", (), alone=n)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), int(a[2]), a[3].split(",") if len(a) > 3 else None)
