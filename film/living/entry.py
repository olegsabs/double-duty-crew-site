"""Nothing appears out of the air, nothing vanishes in it: a part that a scene switches on (or off) inside the picture
is carried in from beyond the picture's edge (or out past it).

    python3 entry.py <kind> <last frame>        solves and writes <kind>/entry.json
    entry.wrap(Scene, folder)                   the scene's pose() then adds the ways in and out

The scene keeps its own flight; the way in is added to it and has died out before the part lands."""
import json
import math
import os
import sys

import bpy  # noqa: F401  (gives mathutils outside Blender)
from mathutils import Matrix, Vector


TOOLS = {"KNIFE": 11, "SANDER": 11, "ROLLER": 10, "GUN": 14}
PRE = 8        # frames a short flight starts earlier, so the longer way is not a dart


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def share(f, e):
    """1 where the part is out of sight, 0 where the scene's own flight has it alone."""
    if e["way"] == "in":
        return 1 - ease((f - e["at"] + e["pre"]) / (e["n"] + e["pre"]))
    return ease((f - (e["at"] - e["n"])) / (e["n"] - 1))


def wrap(cls, folder):
    path = os.path.join(folder, "entry.json")
    ways = json.load(open(path)) if os.path.exists(path) else []
    own = cls.pose

    def pose(self, f):
        import bpy
        for n, m in self.__dict__.pop("_shifted", {}).items():          # a frame never depends on the one posed before it
            bpy.data.objects[n].matrix_basis = m
        own(self, f)
        todo, kept = [], {}
        for e in ways:
            if (e["at"] - e["pre"] <= f <= e["at"] + e["n"]) if e["way"] == "in" else (e["at"] - e["n"] <= f <= e["at"]):
                s = share(f, e)
                for n in e["obs"]:
                    kept.setdefault(n, bpy.data.objects[n].matrix_basis.copy())
                if e["way"] == "in" and f < e["at"]:                    # ahead of the scene's own start: it waits there, on its way in
                    for n, m in zip(e["obs"], e["start"]):
                        bpy.data.objects[n].matrix_basis = Matrix(m)
                    for n in e["tree"]:
                        bpy.data.objects[n].hide_render = False
                if s > 1e-6:
                    todo += [(bpy.data.objects[n], Vector(e["off"]) * s) for n in e["obs"]]
        self._shifted = kept
        if todo:
            bpy.context.view_layer.update()
            for ob, v in sorted(todo, key=lambda t: depth(t[0])):
                if ob.parent is None:
                    ob.matrix_world = Matrix.Translation(v) @ ob.matrix_world
                else:                                                   # its parent may move too: only its own share
                    ob.matrix_basis = Matrix.Translation(ob.matrix_parent_inverse.to_3x3().inverted() @ (ob.parent.matrix_world.to_3x3().inverted() @ v)) @ ob.matrix_basis
    cls.pose = pose
    return cls


def depth(ob):
    return 0 if ob.parent is None else 1 + depth(ob.parent)


def solve(kind, last):
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(here, kind)
    sys.path[:0] = [folder, here]
    target = os.path.join(folder, "entry.json")
    if os.path.exists(target):
        os.remove(target)
    import scene as S
    s = S.Scene()
    sc = s.sc
    cam = sc.camera

    def on(o):
        return not o.hide_render and o.visible_camera

    def tree(o):
        return [k for k in (o, *o.children_recursive) if k.type in ("MESH", "CURVE") and on(k)]

    def corners(o):
        return [k.matrix_world @ Vector(c) for k in tree(o) for c in k.bound_box]

    def lens():
        q = cam.matrix_world
        t = 18.0 / cam.data.lens                                         # half the width at distance 1
        return q.translation.copy(), q.to_3x3() @ Vector((1, 0, 0)), q.to_3x3() @ Vector((0, 1, 0)), q.to_3x3() @ Vector((0, 0, -1)), t

    def rect(P, L):
        """The part's box on the picture, -1..1 across, -9/16..9/16 up; None when it reaches behind the lens."""
        o, r, u, d, t = L
        xs, ys = [], []
        for p in P:
            z = (p - o).dot(d)
            if z < 0.15:
                return None
            xs.append((p - o).dot(r) / z / t)
            ys.append((p - o).dot(u) / z / t)
        return min(xs), max(xs), min(ys), max(ys)

    def share_seen(b):
        w = max(0, min(1, b[1]) - max(-1, b[0]))
        h = max(0, min(.5625, b[3]) - max(-.5625, b[2]))
        return w * h / (2 * 1.125) * 100

    def pose(f):
        s.pose(f)
        bpy.context.view_layer.update()

    pool = [o for o in sc.objects if o.type in ("MESH", "CURVE")]
    was, flips, places = {}, [], {}
    for f in range(last + 1):
        pose(f)
        for o in pool:
            v = on(o)
            places.setdefault(o.name, []).append(o.matrix_world.translation.copy() if v else None)
            if o.name in was and was[o.name] != v:
                flips.append((f if v else f, "in" if v else "out", o.name))
            was[o.name] = v
    ways, last_way = [], {}
    seen = {}
    for f, way, n in flips:
        o = bpy.data.objects[n]
        if o.parent and (f, way, o.parent.name) in {(a, b, c) for a, b, c in flips}:
            continue                                                     # it goes with its parent
        seen.setdefault((f, way), []).append(o)
    for (f, way), obs in sorted(seen.items(), key=lambda t: t[0][0]):
        at = f if way == "in" else f - 1
        pose(max(0, f - PRE))
        ahead = lens()
        pose(at)
        here_ = lens()
        groups, moves = {}, {}
        for o in obs:
            q = places[o.name]                                           # what flies as one thing (glass and its frame) stays one
            z = min(last, f + 6) if way == "in" else max(0, f - 7)
            d = q[z] - q[at] if q[z] is not None else None
            k = next((k for k, v in moves.items() if d is not None and v is not None and (v - d).length < 0.012), o.name)
            moves.setdefault(k, d)
            groups.setdefault(k, []).append(o)
        for g in groups.values():
            P = [p for o in g for p in corners(o)]
            sizes = [abs(v) for o in g for v in o.matrix_world.to_scale()]
            b = rect(P, here_) if P else None
            if b is None or share_seen(b) < 0.02 or min(sizes) < 0.2:    # out of sight, or it grows / is drawn: no flight
                continue
            names = [o.name for o in g]
            way_places = places[names[0]]
            if way == "in":                                              # how long the scene itself moves it
                j = f
                while j < last and way_places[j + 1] is not None and (way_places[j + 1] - way_places[j]).length > 2e-4:
                    j += 1
                run = j - f
            else:
                j = f - 1
                while j > 0 and way_places[j - 1] is not None and (way_places[j] - way_places[j - 1]).length > 2e-4:
                    j -= 1
                run = f - 1 - j
            if run == 0:                                                 # it is switched under a cover (the patch under the paint)
                continue
            n = max(5, min(24, round(run * 0.8)))
            n = TOOLS.get(names[0], n)                                   # a tool works on after it has come
            pre = PRE if way == "in" and run < 22 and f > PRE else 0
            L = ahead if pre else here_
            own = set(k.name for o in g for k in (o, *o.children_recursive))
            hidden = []
            for k in pool:
                if (k.name in own or not on(k)) and not k.hide_viewport:
                    k.hide_viewport = True
                    hidden.append(k)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            best = None
            eye, r, u, d, t = L
            kin = "".join(c for c in names[0].split(".")[0] if not c.isdigit()).rstrip("-_")
            mid = sum(P, Vector()) / len(P)
            box = [Vector((x, y, z)) for x in (min(p.x for p in P), max(p.x for p in P)) for y in (min(p.y for p in P), max(p.y for p in P)) for z in (min(p.z for p in P), max(p.z for p in P))] + [mid]
            for i in range(16):
                a = i * math.tau / 16
                for near in (0.0, 0.35, 0.8, 1.6, 3.0, 6.0):
                    e = (r * math.cos(a) + u * math.sin(a) - d * near).normalized()
                    step = 0.05 * (mid - eye).dot(d) * t
                    for m in range(2, 100, 2):
                        q = rect([p + e * step * m for p in box], L)
                        if q is None:
                            break
                        if q[0] > 1.04 or q[1] < -1.04 or q[2] > .60 or q[3] < -.60:
                            v = e * step * m
                            hits = sum(sc.ray_cast(dg, p, v.normalized(), distance=v.length)[0] for p in box)
                            travel = math.hypot((q[0] + q[1] - b[0] - b[1]) / 2, (q[2] + q[3] - b[2] - b[3]) / 2)
                            grown = (q[1] - q[0]) / max(1e-6, b[1] - b[0])
                            cost = travel + 3 * hits + 0.5 * max(0, grown - 1.5) + (0.35 if math.cos(a) < -0.5 else 0) + (0.3 if math.sin(a) < -0.5 else 0) - (0.45 if last_way.get(kin) == (i, near) else 0)
                            if best is None or cost < best[0]:
                                best = (cost, v, hits, travel, (i, near))
                            break
            for k in hidden:
                k.hide_viewport = False
            if best is None:
                print(kind, f, way, names, "NO WAY", flush=True)
                continue
            last_way[kin] = best[4]
            ways.append(dict(obs=names, way=way, at=f, n=n, pre=pre, start=[[list(r_) for r_ in o.matrix_basis] for o in g] if pre else [],
                             tree=[k.name for o in g for k in tree(o)] if pre else [], off=[round(v, 4) for v in best[1]]))
            print(kind, f, way, names[0], f"run {run} n {n} hits {best[2]} travel {best[3]:.2f} off", [round(v, 2) for v in best[1]], flush=True)
    json.dump(ways, open(target, "w"), indent=0)
    print(kind, "ways", len(ways), flush=True)


if __name__ == "__main__":
    kind, last = sys.argv[1], int(sys.argv[2])
    sys.argv = sys.argv[:1]
    solve(kind, last)
