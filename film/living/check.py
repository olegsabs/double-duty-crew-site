"""Before any render: nothing goes through anything, nothing changes size, nothing hangs still in the picture away from home."""
import sys
import bpy
import living as L
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TALL = "tall" in sys.argv
S = L.Scene(blur=False, tall=TALL)
sc = S.sc
sc.render.resolution_x, sc.render.resolution_y = (864, 1080) if TALL else (1920, 1080)
O = bpy.data.objects
kids = lambda o: [k for k in (o, *o.children_recursive) if k.type == "MESH"]
drawer = [o for k, o in S.panels.items() if L.spec.PANELS[k].group == "drawer_hi"]
groups = dict(TV=kids(S.tv), LO=[S.shelf["LO"]], HI=[S.shelf["HI"]], VASE=[S.vase], BOOKS=[S.books], DOOR=kids(S.panels["DOOR_L"]), DRAWER=sum((kids(o) for o in drawer), []),
              LAG4=list(S.lag["LAG4"]), LAG2=list(S.lag["LAG2"]))
NM = dict(TV=('tv_fly', 'tv_hook'), LO=('lo_fly', 'lo_in'), HI=('hi_fly', 'hi_in'), VASE=('vase_fly', 'vase_down'), BOOKS=('books_fly', 'books_down'), DOOR=('door',) * 2, DRAWER=('drawer',) * 2, LAG4=('LAG4',) * 2, LAG2=('LAG2',) * 2)
span = {k: (int(L.R[a].t0), int(L.R[b].t1)) for k, (a, b) in NM.items()}
moving = {o for g in groups.values() for o in g}
house = [o for o in sc.objects if o.type == "MESH" and o not in moving and o.name not in ("TREE", "HALL", "HAND")]
dg = bpy.context.evaluated_depsgraph_get()


def tree(obs):
    vs, ps, own = [], [], []
    for o in obs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        n = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]
        ps += [[n + i for i in p.vertices] for p in me.polygons]
        own += [o.name] * len(me.polygons)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps, epsilon=0.0), own


def size(o):
    return tuple(round(v, 5) for v in o.matrix_world.to_scale())


ok = True
rest = {}
seen, first = {}, {}
prev = {}
for f in range(0, L.END + 1):
    sc.frame_set(f)
    dg.update()
    for n, g in groups.items():
        for o in g:
            if any(abs(v - 1) > 1e-4 for v in size(o)):
                ok = False
                print("SIZE", f, o.name, size(o))
        c = [w2c(sc, S.cam, o.matrix_world @ Vector(b)) for o in g for b in o.bound_box]
        inside = not g[0].hide_render and any(p.z > 0 for p in c) and max(p.x for p in c if p.z > 0) > 0 and min(p.x for p in c if p.z > 0) < 1 and max(p.y for p in c if p.z > 0) > 0 and min(p.y for p in c if p.z > 0) < 1
        a, b = span[n]
        if inside and n not in first:
            first[n] = f
            if f < a and n not in ("DOOR", "DRAWER", "LAG4", "LAG2"):
                print(f"HANGS {n}: in the picture (by its box) at {f}, sets off at {a}")
print("first frame in the picture, by box:", first)
if "hit" in sys.argv:
    for n, g in groups.items():
        a, b = span[n]
        found = {}
        for f in sorted({*range(a, b + 1, 4), *range(max(a, b - 24), b + 1, 2)}):
            sc.frame_set(f)
            dg.update()
            t, own = tree(g)
            lo = [min((o.matrix_world @ Vector(c))[i] for o in g for c in o.bound_box) - 0.005 for i in range(3)]
            hi = [max((o.matrix_world @ Vector(c))[i] for o in g for c in o.bound_box) + 0.005 for i in range(3)]
            near = [o for o in sc.objects if o.type == "MESH" and o not in g and o.name not in ("TREE", "HALL") and all(
                min((o.matrix_world @ Vector(c))[i] for c in o.bound_box) < hi[i] and max((o.matrix_world @ Vector(c))[i] for c in o.bound_box) > lo[i] for i in range(3))]
            for o in near:
                t2, own2 = tree([o])
                k = t.overlap(t2)
                if k:
                    found.setdefault((own[k[0][0]], o.name), []).append(f)
        for k, v in found.items():
            print("TOUCH", n, k, f"{v[0]}..{v[-1]} ({len(v)})")
p = None
worst = 1e9
for f in range(0, L.END + 1):
    sc.frame_set(f)
    q = S.cam.matrix_world.translation.copy()
    hit = [(o.name, round((o.matrix_world @ r[1] - q).length * 1000)) for o in house + list(moving) if o.data.polygons for r in [o.closest_point_on_mesh(o.matrix_world.inverted() @ q, distance=0.09)] if r[0]]
    hit = [h for h in hit if h[0] != 'WALL_TV' or h[1] < 15]
    if hit:
        print("LENS", f, hit)
