"""Three pieces of wall on a turntable: painted concrete, drywall on wood studs, drywall on steel studs.
From the front they look the same; turned, each shows what it is made of.
python3 walls.py <out> <concrete|wood|steel> <ask|answer> <first:last:step degrees> [size samples]   (README.md says what must stand beside it)

Millimetres; x right, y into the wall (its painted face is y = 0), z up."""
import math
import os
import random
import sys

W = os.environ["DDC_3D"]                      # the folder with hero/, src/ and tex/
sys.path[:0] = [W + "/hero", W + "/src"]
os.environ.setdefault("DD_TEX", W + "/tex")
import bpy
from mathutils import Matrix, Vector

import geo
import materials
import studio
import tvmodel as T

MM, S = 0.001, materials.simple
X, H, BOARD = 180.0, 340.0, 12.7
box = lambda a, b, r=0.6: T._rbox(a, b, r, 2)  # noqa: E731


def concrete():
    """Grey paste with stones of different greys and a few air holes."""
    m, g, b = materials._new("concrete")
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    v = g.add("ShaderNodeTexVoronoi", {"feature": "F1"}, Vector=p, Scale=70.0)
    edge = g.add("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=p, Scale=70.0).outputs["Distance"]
    tone = g.sep(v.outputs["Color"])[0]
    fine = g.noise(p, 260.0, 4.0, 0.6)
    paste = g.mix(fine, (0.20, 0.195, 0.185, 1), (0.33, 0.325, 0.31, 1))
    stone = g.mix(tone, (0.17, 0.16, 0.15, 1), (0.50, 0.47, 0.42, 1))
    mask = g.math("MULTIPLY", g.maprange(edge, 0.10, 0.14, 0.0, 1.0), g.math("GREATER_THAN", tone, 0.42))
    g.set(b, "Base Color", g.mix(mask, paste, stone))
    g.set(b, "Roughness", 0.9)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.5, Distance=0.0008, Height=g.math("ADD", fine, g.math("MULTIPLY", mask, 0.25))).outputs[0])
    materials._made["concrete"] = m


def stuffs():
    concrete()
    m, g, b = materials._new("wallpaint")
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    g.set(b, "Base Color", (0.235, 0.33, 0.30, 1))
    g.set(b, "Roughness", 0.7)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.35, Distance=0.00025, Height=g.noise(p, 420.0, 3.0, 0.55)).outputs[0])
    materials._made["wallpaint"] = m
    S("chalk", (0.74, 0.725, 0.69), 0.95, bump=0.6, bump_scale=1500.0)
    S("card", (0.42, 0.36, 0.28), 0.95)
    S("zinc", (0.62, 0.64, 0.66), 0.34, metallic=1.0, rough_var=0.08)
    S("zinc_hot", (0.74, 0.19, 0.09), 0.36, metallic=0.35)
    S("plinth", (0.035, 0.05, 0.048), 0.5)
    S("rebar", (0.20, 0.13, 0.09), 0.7, metallic=0.6, bump=0.6, bump_scale=700.0)
    S("back", (0.78, 0.735, 0.66), 0.95)


def board(col, name, y, front):
    """Drywall: chalk between two sheets of card; the painted skin on the side that looks into the room."""
    a, b = y + 0.5, y + BOARD - 0.5
    T._obj(name, [(geo.box((-X, a, -H / 2), (X, b, H / 2)), 0)], ["chalk"], col)
    T._obj(name + "_F", [(geo.box((-X, y, -H / 2), (X, a, H / 2)), 0)], ["wallpaint" if front else "card"], col)
    T._obj(name + "_B", [(geo.box((-X, b, -H / 2), (X, y + BOARD, H / 2)), 0)], ["card" if front else "wallpaint"], col)


def plate(col, holes):
    """The end of a TV mount's wall rail, cut where the wall is cut."""
    x0, z = X - 130, 0
    bm = box((x0, -2.6, z - 46), (X, 0, z + 46), 0.8)
    T._obj("RAIL", [(bm, 0), (box((x0, -16, z + 43.4), (X, 0, z + 46), 0.6), 0), (box((x0, -16, z + 43.4), (X, -13.4, z + 58), 0.6), 0)], ["powder"], col)


def anchor(col, x, z, out=16.0, deep=70.0):
    """A wedge anchor: the bolt, its split sleeve at the bottom of the hole, washer and nut."""
    r = 5.0
    b = [(geo.lathe([(0, out), (r - 0.8, out), (r, out - 0.8), (r, -deep + 26), (r * 0.72, -deep + 24), (r * 0.72, -deep + 9), (r * 1.18, -deep), (0, -deep)], 40), 0),
         (geo.lathe([(r * 0.74, -deep + 24), (r * 1.10, -deep + 24), (r * 1.22, -deep + 8), (r * 0.98, -deep + 7), (r * 0.76, -deep + 10)], 40, closed=True), 1),
         (geo.lathe([(r + 0.3, 2.7), (11, 2.7), (11, 4.4), (r + 0.3, 4.4)], 48, closed=True), 1), (geo.cylinder(9.6, 4.4, 12.0, 6), 1)]
    for i in range(9):                          # the thread's rings on the outer end
        b.append((geo.lathe([(r - 0.1, out - 1.5 - i * 1.3), (r + 0.45, out - 2.0 - i * 1.3), (r - 0.1, out - 2.5 - i * 1.3)], 40, closed=True), 0))
    for q, _ in b:
        geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
        T._moved(q, (x, 0, z))
    T._obj("ANCHOR", b, ["steel", "nickel"], col, smooth=40)


def wall(col, kind, answer):
    if kind == "concrete":
        D = 190.0
        bars = [(X + 0.4, 46.0, -105.0), (X + 0.4, 46.0, 105.0), (X + 0.4, 150.0, -105.0), (X + 0.4, 150.0, 105.0)]
        T._obj("BLOCK", [(box((-X, 2.0, -H / 2), (X, D, H / 2), 0.8), 0)], ["concrete"], col)
        T._obj("SKIN", [(geo.box((-X, 0, -H / 2), (X, 1.9, H / 2)), 0)], ["wallpaint"], col)
        for i, (x, y, z) in enumerate(bars):    # the ends of the steel bars in the cut
            q = geo.cylinder(6.5, -0.4, 0.5, 28)
            geo.transform(q, Matrix.Rotation(math.radians(90), 4, "Y"))
            T._obj(f"BAR{i}", [(T._moved(q, (x, y, z)), 0)], ["rebar"], col)
        if answer:
            plate(col, 1)
            anchor(col, X, 0)
        return D
    deep = 88.9 if kind == "wood" else 92.0
    board(col, "FRONT", 0, True)
    board(col, "REAR", BOARD + deep, False)
    for i, x in enumerate((X,)):      # the cut goes through the middle of the first stud
        if kind == "wood":
            a, b = x - 19.05, min(x + 19.05, X)
            o = T._obj(f"STUD{i}", [(box((a, BOARD, -H / 2), (b, BOARD + deep, H / 2), 0.8), 0)], ["pine"], col, offset=(x, BOARD + deep / 2, 0))
            o["grain_offset"] = (0.31 * i, 0.0, 0.17 * i)
        else:                                   # a C of thin sheet, its open side to the cut
            t, w, x = 0.9, 32.0, x - 36.0 if i == 0 else x
            y0, y1 = BOARD, BOARD + deep
            c = [(geo.box((x, y0, -H / 2), (x + t, y1, H / 2)), 0)]
            for ya, yb, lip in ((y0, y0 + t, (y0, y0 + 8)), (y1 - t, y1, (y1 - 8, y1))):
                c += [(geo.box((x, ya, -H / 2), (x + w, yb, H / 2)), 0), (geo.box((x + w - t, lip[0], -H / 2), (x + w, lip[1], H / 2)), 0)]
            T._obj(f"STUD{i}", c, ["zinc_hot" if answer else "zinc"], col, smooth=0)
    if answer and kind == "wood":
        plate(col, 1)
        T.lag("LAG", X, 0, col)
    return deep + 2 * BOARD


def main(out, kind, state, turn, size=900, spp=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials._made.clear()
    random.seed(4)
    sc = bpy.context.scene
    sc["mood"] = "stage"
    col = geo.collection("WALL")
    stuffs()
    D = wall(col, kind, state == "answer")
    T._obj("PLINTH", [(box((-X - 14, -34, -H / 2 - 26), (X + 14, D + 34, -H / 2 - 0.4), 3), 0)], ["plinth"], col)
    pivot = bpy.data.objects.new("PIVOT", None)
    col.objects.link(pivot)
    pivot.location = (0.05, D / 2 * MM, 0)
    bpy.context.view_layer.update()
    for o in list(col.objects):
        if o is not pivot:
            m = o.matrix_world.copy()
            o.parent = pivot
            o.matrix_world = m
    r, z0 = 1.6, (-H / 2 - 26) * MM             # the floor runs up into the backdrop
    prof = [(-4000, 0), (900, 0)] + [(900 + r * 1000 * math.sin(a), r * 1000 * (1 - math.cos(a))) for a in [math.pi / 2 * i / 24 for i in range(1, 25)]] + [(900 + r * 1000, 6000)]
    import bmesh
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for x in (-6000, 6000)] for y, z in prof]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    cyc = T._obj("CYC", [(bm, 0)], ["back"], sc.collection, smooth=60)
    cyc.location.z += z0
    L = lambda *a, **k: studio.area(*a, collection=sc.collection, **k)  # noqa: E731
    L("Key", (1.7, -1.5, 1.7), (0, 0.05, 0), 0.6, 52, (1.0, 0.90, 0.78))
    L("Fill", (-2.1, -1.7, 0.9), (0, 0.05, 0), 1.6, 13, (0.86, 0.94, 1.0))
    L("Top", (0.2, 0.5, 2.4), (0, 0.1, 0), 1.2, 16)
    studio.world(sc, (1.0, 0.95, 0.88), 0.38)
    cam = studio.camera("CAM", (0.0, -2.35, 0.24), (0.0, 0.06, -0.012), lens=136.0)
    sc.camera = cam
    studio.render_setup(sc, res=(size, size), samples=spp, gpu=False, transparent=False)
    sc.view_settings.exposure = 0.35
    sc.render.use_persistent_data = True
    os.makedirs(out, exist_ok=True)
    a, b, step = (int(v) for v in turn.split(":"))
    for i, deg in enumerate(range(a, b + 1, step)):
        p = f"{out}/{kind}-{state}-{i:02d}.png"
        if os.path.exists(p):
            continue
        pivot.rotation_euler.z = -math.radians(deg)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(*a[:4], *(int(v) for v in a[4:6]))
