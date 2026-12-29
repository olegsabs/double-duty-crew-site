"""An empty wall over an 84 inch sofa, for the frames the page hangs on it.
python3 sofa.py <out.png> <width> <samples>   (README.md says what must stand beside it)

The camera is far away and level, so the wall has one scale: the picture is WIDE millimetres across at the wall,
the sofa stands in its middle, and the floor meets the wall FLOOR millimetres above the lower edge. puzzles.py knows the same numbers."""
import math
import os
import sys

W = os.environ["DDC_3D"]
sys.path[:0] = [W, W + "/hero", W + "/src"]
os.environ.setdefault("DD_TEX", W + "/tex")
import bpy
from mathutils import Euler

import geo
import room as R
import studio
from house import bx, cyl, pillow
from room import at, rotz

WIDE, TALL, FLOOR = 3150.0, 2362.5, 190.0
SOFA = 84 * 25.4
FAR = 60.0      # metres


class Sofa(R.Room):
    XL, XR, D = -2400.0, 2400.0, 4600.0
    wall = "wall"
    win = (-2100.0, -900.0, 650.0, 2250.0)

    def build(self):
        L, y = SOFA, -480.0
        arm, seat = 190.0, (SOFA - 380.0) / 2
        self.put("BASE", [(bx((-L / 2 + 20, -400, 130), (L / 2 - 20, 400, 300), 26, 4), 0)], ["teal"], at(0, y, 0), 60)
        self.put("ARMS", [(bx((s * (L / 2 - arm / 2) - arm / 2, -430, 140), (s * (L / 2 - arm / 2) + arm / 2, 410, 610), 60, 6), 0) for s in (-1, 1)], ["teal"], at(0, y, 0), 60)
        self.put("BACKR", [(bx((-L / 2 + 60, 200, 260), (L / 2 - 60, 430, 800), 70, 6), 0)], ["teal"], at(0, y, 0), 60)
        for i in (-1, 1):
            a = i * seat / 2
            self.put(f"SEAT{i}", [(bx((a - seat / 2 + 3, -420, 290), (a + seat / 2 - 3, 230, 455), 55, 6), 0)], ["teal"], at(0, y, 0), 60)
            b = pillow(seat - 20, 430, 190, 5, 40)
            self.put(f"CUSH{i}", [(b, 0)], ["teal"], at(a, y + 130, 640) @ Euler((math.radians(76), 0, 0)).to_matrix().to_4x4(), 80)
        self.put("P1", [(pillow(440, 420, 150, 4, 30), 0)], ["mustard"], at(-L / 2 + 400, y - 40, 640) @ Euler((math.radians(68), 0, math.radians(-7))).to_matrix().to_4x4(), 80)
        self.put("P2", [(pillow(440, 420, 150, 4, 30), 0)], ["oat"], at(L / 2 - 410, y - 40, 640) @ Euler((math.radians(68), 0, math.radians(6))).to_matrix().to_4x4(), 80)
        self.put("LEGS", [(cyl(i * (L / 2 - 110), j * 330, 0, 132, 18), 0) for i in (-1, 1) for j in (-1, 1)], ["walnut_z"], at(0, y, 0), 50)
        self.sidetable(1345, -330, 190, 500)
        self.lampset(1390, -270, 506, 0.85)
        self.ob("RUG", [(bx((-1350, -1500, 0), (1350, -250, 12), 5), 0)], ["oat"], (0, -350, 1))


def main(out, width, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc["mood"] = "stage"
    R.daysky()
    s = Sofa(sc)
    s.lights()
    cd = bpy.data.cameras.new("C")
    cam = bpy.data.objects.new("C", cd)
    s.col.objects.link(cam)
    sc.camera = cam
    cam.location = (0, -FAR, 1.6)
    cam.rotation_euler = (math.radians(90), 0, 0)
    cd.sensor_width, cd.lens = 36, 36 * FAR / (WIDE * 0.001)
    cd.shift_y = ((TALL / 2 - FLOOR) - 1600) / WIDE
    cd.clip_start, cd.clip_end = 40, 120
    studio.render_setup(sc, res=(width, round(width * TALL / WIDE)), samples=spp, gpu=False, transparent=False)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
