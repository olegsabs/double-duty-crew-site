"""check.py for the other rooms: python3 check_room.py <module> [hit] [tall]
The room class says what moves: GROUPS = {name: (first frame, last frame, [objects])} after build."""
import importlib
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
from mathutils.bvhtree import BVHTree

mod = importlib.import_module(sys.argv[1])
mod.check_motion()
cls = next(v for v in vars(mod).values() if isinstance(v, type) and issubclass(v, mod.B.Base) and v is not mod.B.Base)
S = cls(blur=False, tall="tall" in sys.argv)
sc = S.sc
sc.render.resolution_x, sc.render.resolution_y = (864, 1080) if S.tall else (1920, 1080)
kids = lambda o: [k for k in (o, *o.children_recursive) if k.type == "MESH"]         # noqa: E731
groups = {n: (a, b, sum((kids(o) for o in obs), [])) for n, (a, b, obs) in S.groups().items()}
SKIP = ("TREE", "HALL")
moving = {o for _a, _b, g in groups.values() for o in g}
dg = bpy.context.evaluated_depsgraph_get()


def tree(o):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [list(p.vertices) for p in me.polygons], epsilon=0.0)
    e.to_mesh_clear()
    return t


def box(o):
    c = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]


rest = [o for o in sc.objects if o.type == "MESH" and o not in moving and o.name not in SKIP]
still = {}
for f in range(0, S.END + 1):
    sc.frame_set(f)
    for n, (a, b, g) in groups.items():
        for o in g:
            if getattr(S, "BENDS", ()) and o.name in S.BENDS:
                continue
            if any(abs(v - 1) > 1e-4 for v in o.matrix_world.to_scale()):
                print("SIZE", f, o.name, tuple(o.matrix_world.to_scale()))
        c = [w2c(sc, S.cam, o.matrix_world @ Vector(q)) for o in g if not o.hide_render for q in o.bound_box]
        c = [p for p in c if p.z > 0]
        if c and f < a and max(p.x for p in c) > 0 and min(p.x for p in c) < 1 and max(p.y for p in c) > 0 and min(p.y for p in c) < 1:
            still.setdefault(n, []).append(f)
    q = S.cam.matrix_world.translation.copy()
    for o in (*rest, *moving):
        if o.data.polygons and not o.hide_render:
            r = o.closest_point_on_mesh(o.matrix_world.inverted() @ q, distance=0.09)
            if r[0]:
                d = (o.matrix_world @ r[1] - q).length * 1000
                if o.name != "WALL_TV" or d < 15:
                    print("LENS", f, o.name, round(d))
for n, v in still.items():
    print(f"WAITS IN THE PICTURE {n}: {v[0]}..{v[-1]}, sets off at {groups[n][0]}")
if "hit" in sys.argv:
    fixed = {}
    for n, (a, b, g) in groups.items():
        found = {}
        for f in sorted({*range(a, b + 1, 4), *range(max(a, b - 30), b + 1)}):
            sc.frame_set(f)
            dg.update()
            for o in g:
                lo, hi = box(o)
                t = None
                for k in sc.objects:
                    if k.type != "MESH" or k.hide_render or k in g or k.name in SKIP:
                        continue
                    l2, h2 = box(k)
                    if any(l2[i] > hi[i] or h2[i] < lo[i] for i in range(3)):
                        continue
                    t = t or tree(o)
                    t2 = tree(k) if k in moving else fixed.setdefault(k.name, tree(k))
                    if t.overlap(t2):
                        found.setdefault((o.name, k.name), []).append(f)
        for k, v in found.items():
            print("TOUCH", n, k, f"{v[0]}..{v[-1]} ({len(v)})")
print("done")
