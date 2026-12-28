"""Shared models for the service scenes: 65" TV, wall mount, lag bolts, a piece of stud wall, cord cover, soundbar.

Millimetres, X right, Y into the wall (its finished face is y = 0, the room is at y < 0), Z up, origin of the TV
set at the centre of the wall plate. Mesh helpers and wood come from the DD-01 film (geo.py, materials.py).
Every builder returns one object whose mesh is in place at its HOME position; motion only adds an offset.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import geo
import materials

MM = 0.001
STUD_CC = 406.4            # 16 in on centre
STUD_W, STUD_D = 38.0, 89.0
BOARD = 12.7               # 1/2 in drywall
# Sony BRAVIA 8 II 65" (K-65XR80M2) without its stand, sony.com: 1443 x 830 x 34 mm, VESA 300 x 300
TV_W, TV_H = 1443.0, 830.0
VESA_X, VESA_Z = 300.0, 300.0
RAIL_Z = 110.0             # upper / lower rail of the wall plate, from its centre
RAIL_H = 58.0
PLATE_W = 620.0
STEEL = 2.5
LIP = 16.0                 # how far a rail's hook edge stands off the wall
BOLT_X = (-STUD_CC / 2, STUD_CC / 2)
TV_GAP = 34.0              # from wall to the back of the TV


def mat(name):
    made = materials._made
    if name in made:
        return made[name]
    if name == "powder":
        return materials.simple(name, (0.012, 0.012, 0.013), 0.42, bump=0.10, bump_scale=9000.0, spec=0.55)
    if name == "bezel":
        return ghosted(materials.simple(name, (0.055, 0.056, 0.060), 0.30, metallic=1.0, aniso=0.4, tangent_axis="x"))
    if name == "shell":
        return ghosted(materials.simple(name, (0.010, 0.010, 0.011), 0.50, bump=0.12, bump_scale=5000.0), 0.012)
    if name == "white_plastic":
        return materials.simple(name, (0.62, 0.60, 0.57), 0.42)
    if name == "fabric":
        return materials.simple(name, (0.016, 0.016, 0.018), 0.85, bump=0.8, bump_scale=2600.0)
    if name == "pine":
        return materials.wood(name, "zxy", "z", {**materials.BIRCH, "seed": 21.0})
    if name == "paint":
        return paint(name)
    if name == "gypsum":
        return materials.simple(name, (0.10, 0.09, 0.08), 0.95, bump=0.5, bump_scale=1500.0)
    if name == "screen":
        return ghosted(screen(name), 0.02)
    if name in ("vial", "vial_line"):
        c = (0.35, 0.80, 0.05) if name == "vial" else (0.01, 0.01, 0.01)
        return materials.simple(name, c, 0.08 if name == "vial" else 0.5, coat=1.0 if name == "vial" else 0.0)
    if name == "cover":        # it is painted with the wall
        return materials.simple(name, (0.105, 0.091, 0.078), 0.55)
    if name == "alu":
        return materials.simple(name, (0.72, 0.73, 0.75), 0.30, metallic=1.0, aniso=0.5, tangent_axis="x")
    return materials.get(name)


def ghosted(m, keep=0.06):
    """The object's "xray" (0..1) turns this material into smoked glass with drawn edges."""
    t = m.node_tree
    g = materials.G(t)
    out = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    x = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "xray"}).outputs["Fac"]
    edge = g.maprange(g.add("ShaderNodeLayerWeight", Blend=0.25).outputs["Facing"], 0.0, 1.0, keep, keep + 0.10)
    solid = g.math("SUBTRACT", 1.0, g.math("MULTIPLY", x, g.math("SUBTRACT", 1.0, edge)))
    mix = g.add("ShaderNodeMixShader")
    t.links.new(solid, mix.inputs[0])
    t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    t.links.new(src, mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    return m


def paint(name):
    """Painted drywall: a roller's orange peel. The object's own "xray" (0..1) opens it to the studs behind."""
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    n = g.noise(p, 420.0, 3.0, 0.55)
    big = g.noise(p, 1.7, 3.0, 0.5)
    g.set(b, "Base Color", g.mix(big, (0.088, 0.076, 0.065, 1.0), (0.104, 0.090, 0.077, 1.0)))
    g.set(b, "Roughness", 0.62)
    g.set(b, "Specular IOR Level", 0.30)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.35, Distance=0.00025, Height=n).outputs[0])
    t = m.node_tree
    out = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
    x = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "xray"}).outputs["Fac"]
    mix = g.add("ShaderNodeMixShader")
    t.links.new(x, mix.inputs[0])
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    materials._made[name] = m
    return m


def screen(name):
    """Glass over a panel. "on" (0..1, the object's property) lights a picture drawn here from noise:
    a low sun over water, nobody's photograph."""
    m, g, b = materials._new(name)
    g.set(b, "Base Color", (0.0035, 0.0035, 0.004, 1.0))
    g.set(b, "Roughness", 0.10)
    g.set(b, "Specular IOR Level", 0.5)
    x, _y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    u = g.math("DIVIDE", x, TV_W * MM / 2)
    v = g.math("DIVIDE", z, TV_H * MM / 2)                                  # -1 .. 1
    H = -0.12                                                              # the horizon
    up = g.maprange(v, H, 1.0, 0.0, 1.0)
    sky = g.mix(g.maprange(up, 0.0, 0.42, 0.0, 1.0, smooth=True), (1.00, 0.36, 0.09, 1.0), (0.26, 0.10, 0.17, 1.0))
    sky = g.mix(g.maprange(up, 0.35, 1.0, 0.0, 1.0, smooth=True), sky, (0.018, 0.035, 0.105, 1.0))
    cl = g.noise(g.comb(g.math("MULTIPLY", u, 1.5), g.math("MULTIPLY", v, 7.5), 3.1), 1.6, 7.0, 0.6)
    sky = g.mix(g.math("MULTIPLY", g.maprange(cl, 0.50, 0.72, 0.0, 1.0, smooth=True), 0.55), sky, (0.95, 0.30, 0.14, 1.0))
    sx = g.math("MULTIPLY", g.math("SUBTRACT", u, 0.22), 1.745)
    sy = g.math("SUBTRACT", v, H + 0.13)
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", sx, sx), g.math("MULTIPLY", sy, sy)))
    sky = g.mix(g.math("MULTIPLY", g.math("EXPONENT", g.math("MULTIPLY", r, -4.2)), 0.8), sky, (1.0, 0.62, 0.26, 1.0))
    sky = g.mix(g.maprange(r, 0.088, 0.096, 1.0, 0.0, smooth=True), sky, (1.0, 0.90, 0.66, 1.0))
    dn = g.maprange(v, -1.0, H, 1.0, 0.0)                                  # 0 at the horizon, 1 at the lower edge
    fr = g.math("DIVIDE", 16.0, g.math("ADD", dn, 0.07))
    wv = g.noise(g.comb(g.math("MULTIPLY", u, g.math("DIVIDE", 2.6, g.math("ADD", dn, 0.12))), fr, 0.0), 1.0, 4.0, 0.55)
    sea = g.mix(g.maprange(dn, 0.0, 0.8, 0.0, 1.0, smooth=True), (0.40, 0.13, 0.08, 1.0), (0.010, 0.022, 0.050, 1.0))
    path = g.math("EXPONENT", g.math("MULTIPLY", g.math("ABSOLUTE", sx), g.math("DIVIDE", -4.5, g.math("ADD", 0.45, dn))))
    glit = g.math("MULTIPLY", g.maprange(wv, 0.50, 0.62, 0.0, 1.0, smooth=True), path)
    sea = g.mix(glit, sea, (1.0, 0.62, 0.28, 1.0))
    pic = g.mix(g.math("GREATER_THAN", v, H), sea, sky)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    pic = g.add("ShaderNodeHueSaturation", Saturation=0.62, Color=pic).outputs[0]      # an evening, not a poster
    g.set(b, "Emission Color", pic)
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, 1.5))
    materials._made[name] = m
    return m


def flat_faces(ob):
    """Big faces keep their own normal: without this the first bevel strip bends them, and every reflection with them."""
    m = ob.modifiers.new("faces", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight = True, 100


def _obj(name, bms, mats, col, smooth=35.0, offset=(0, 0, 0)):
    """bms: [(bmesh, material index)] in world millimetres."""
    for bm, i in bms:
        geo.set_mat(bm, i)
    bm = geo.join([b for b, _ in bms])
    o = Vector(offset)
    bmesh.ops.translate(bm, vec=-o, verts=bm.verts)
    me = geo.finish(bm, name, smooth_angle=smooth)
    for k in mats:
        me.materials.append(mat(k))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    flat_faces(ob)
    ob["home"] = tuple(o * MM)
    ob.location = o * MM
    return ob


def _moved(bm, v):
    bmesh.ops.translate(bm, vec=v, verts=bm.verts)
    return bm


def _rbox(lo, hi, r=1.0, seg=3):
    size = [hi[i] - lo[i] for i in range(3)]
    return _moved(geo.rounded_box(size, r, seg), [(hi[i] + lo[i]) / 2 for i in range(3)])


def wall(col, w=5200.0, z0=-1215.0, z1=1500.0):
    out = {}
    studs = []
    n = int(w / 2 / STUD_CC)
    for i in range(-n, n + 2):
        x = (i - 0.5) * STUD_CC
        ob = _obj(f"STUD{i}", [(_rbox((x - STUD_W / 2, BOARD, z0), (x + STUD_W / 2, BOARD + STUD_D, z1), 1.5), 0)],
                  ["pine"], col, offset=(x, BOARD + STUD_D / 2, 0))
        ob["grain_offset"] = (0.31 * i, 0.0, 0.17 * i)
        studs.append(ob)
    out["studs"] = studs
    out["board"] = _obj("BOARD", [(geo.box((-w / 2, 0, z0), (w / 2, BOARD, z1)), 0)], ["paint"], col)
    # what stands behind the studs: the back of the next room's board, so the opened wall is not a hole
    out["behind"] = _obj("BEHIND", [(geo.box((-w / 2, BOARD + STUD_D, z0), (w / 2, 2 * BOARD + STUD_D, z1)), 0)],
                         ["gypsum"], col)
    return out


def _slots(xs, z, half=9.0, r=4.6, y0=-30.0, y1=5.0):
    """Cutters for horizontal slots through a plate that lies in the XZ plane."""
    out = []
    for x in xs:
        a = geo.join([geo.cylinder(r, 0, y1 - y0, segments=24), _moved(geo.cylinder(r, 0, y1 - y0, segments=24), (2 * half, 0, 0)),
                      geo.box((0, -r, 0), (2 * half, r, y1 - y0))])
        for bm in (a,):
            _moved(bm, (-half, 0, 0))
            geo.transform(bm, Matrix.Rotation(math.radians(90), 4, "X"))    # local z -> -y
            _moved(bm, (x, y1, z))
        out.append(a)
    return out


def _cut(bm, cutters):
    # one cutter at a time and each slot as its three plain solids would be slow: slots are cut as closed prisms
    return geo.boolean_diff(geo.temp_object(bm), [geo.temp_object(c) for c in cutters])


def _slot_prism(x, z, half=9.0, r=4.6, y0=-30.0, y1=5.0, n=14):
    pts = [(x + half + r * math.cos(a), z + r * math.sin(a)) for a in [math.radians(-90 + 180 * i / n) for i in range(n + 1)]]
    pts += [(x - half + r * math.cos(a), z + r * math.sin(a)) for a in [math.radians(90 + 180 * i / n) for i in range(n + 1)]]
    bm = geo.extrude_z(pts, 0, y1 - y0)
    geo.transform(bm, Matrix.Rotation(math.radians(90), 4, "X"))
    return _moved(bm, (0, y1, 0))


def plate(col):
    """Two rails with a folded hook edge along the top, held by two uprights; slots every 60 mm."""
    parts = []
    for s in (1, -1):
        z = s * RAIL_Z
        web = _rbox((-PLATE_W / 2, -STEEL, z - RAIL_H / 2), (PLATE_W / 2, 0, z + RAIL_H / 2), 0.6, 2)
        xs = [(-4.5 + i) * 60.0 for i in range(10)]
        web = _cut(web, [_slot_prism(x, z - 4) for x in xs])
        t = z + RAIL_H / 2
        # the edge: out from the wall, then up, as one bent sheet
        prof = [(0, t - STEEL), (0, t), (-LIP + STEEL, t), (-LIP + STEEL, t + 11), (-LIP + STEEL * 0.6, t + 12), (-LIP + STEEL * 0.4, t + 12),
                (-LIP, t + 11), (-LIP, t - STEEL + 1.6), (-LIP + 1.6, t - STEEL)]
        edge = geo.prism(prof, -PLATE_W / 2, PLATE_W / 2)
        parts += [(web, 0), (edge, 0)]
    for x in (-90.0, 90.0):
        parts.append((_rbox((x - 17, -2 * STEEL, -RAIL_Z - 14), (x + 17, -STEEL, RAIL_Z + 14), 0.6, 2), 0))
        for z in (-RAIL_Z, RAIL_Z):
            for dx in (-9, 9):
                rv = geo.lathe([(0, 0), (4, 0), (3.6, 1.2), (2.4, 2.0), (0, 2.3)], segments=24)
                geo.transform(rv, Matrix.Rotation(math.radians(90), 4, "X"))
                parts.append((_moved(rv, (x + dx, -2 * STEEL, z)), 1))
    return _obj("PLATE", parts, ["powder", "nickel"], col)


def lag(name, x, z, col, d=8.0, length=76.0):
    """Hex lag bolt 5/16 x 3 with its washer, driven along +Y. Local Z is the axis, so it can spin."""
    hexr = 12.7 / 2 / math.cos(math.radians(30))
    head = geo.cylinder(hexr, 0, 5.4, segments=6)
    top = geo.lathe([(0, 5.3), (hexr * 0.80, 5.3), (hexr * 0.74, 5.75), (0, 5.8)], segments=36)
    core = d * 0.36
    tl = length * 0.72
    skin = geo.thread(core, d / 2, 25.4 / 9, -length + tl, tl, n_theta=30, k=10, flank=0.2, taper_len=d * 1.4, tip_frac=0.06)
    shank = geo.lathe([(0, 0.1), (d / 2 - 0.15, 0.1), (d / 2 - 0.15, -length + tl + 1), (core - 0.03, -length + tl),
                       (core - 0.03, -length + d * 1.4), (core * 0.06, -length + 0.05), (0, -length)], segments=30)
    w = geo.lathe([(d / 2 + 0.3, -1.8), (10.6, -1.8), (11.0, -1.4), (11.0, -0.4), (10.6, 0), (d / 2 + 0.3, 0)], segments=56, closed=True)
    bm = geo.join([head, top, skin, shank])
    me = geo.finish(bm, name, smooth_angle=40)
    me.materials.append(mat("steel"))
    wm = geo.finish(w, name + "w", smooth_angle=40)
    wm.materials.append(mat("nickel"))
    rot = Matrix.Rotation(math.radians(90), 4, "X")                        # local +Z -> -Y: the head looks into the room
    out = []
    for n, mesh in ((name, me), (name + "_W", wm)):
        ob = bpy.data.objects.new(n, mesh)
        col.objects.link(ob)
        ob.rotation_mode = "XYZ"
        ob.matrix_world = Matrix.Translation(Vector((x, -STEEL - 1.8, z)) * MM) @ rot
        ob["home"] = tuple(Vector((x, -STEEL - 1.8, z)) * MM)
        out.append(ob)
    return out


def tv(col):
    """Everything that hangs: glass, frame, rear shell, two hooked brackets with their screws. One parent."""
    root = bpy.data.objects.new("TV", None)
    col.objects.link(root)
    w, h = TV_W / 2, TV_H / 2
    zc = 12.0                                                              # screen centre above the plate's
    back = -TV_GAP
    out = {"root": root}
    glass = _obj("GLASS", [(_rbox((-w + 1.6, back - 33.4, zc - h + 1.6), (w - 1.6, back - 30, zc + h - 1.6), 0.8, 2), 0)],
                 ["screen"], col, offset=(0, back - 32, zc))
    parts = []
    # a thin metal band round the glass: four mitred bars read as one from here
    b0, b1 = back - 34.0, back - 13
    for lo, hi in (((-w, b0, zc + h - 1.5), (w, b1, zc + h)), ((-w, b0, zc - h), (w, b1, zc - h + 1.5)),
                   ((-w, b0, zc - h), (-w + 1.5, b1, zc + h)), ((w - 1.5, b0, zc - h), (w, b1, zc + h))):
        parts.append((_rbox(lo, hi, 0.45, 2), 0))
    parts.append((_rbox((-w + 1.2, back - 30.2, zc - h + 1.2), (w - 1.2, back - 14, zc + h - 1.2), 2.0), 1))
    parts.append((_rbox((-w + 210, back - 15, zc - h + 26), (w - 210, back, zc + h * 0.42), 8.0, 4), 1))
    frame = _obj("FRAME", parts, ["bezel", "shell"], col)
    br = []
    for x in (-VESA_X / 2, VESA_X / 2):
        rail = _rbox((x - 15, back, -215), (x + 15, back + STEEL, 175), 0.6, 2)
        flanges = [_rbox((x + s * 15 - (STEEL if s > 0 else 0), back, -215), (x + s * 15 + (0 if s > 0 else STEEL), back + 14, 175), 0.5, 2) for s in (-1, 1)]
        for bm in [rail, *flanges]:
            br.append((bm, 0))
        for sgn, z in ((1, RAIL_Z), (-1, -RAIL_Z)):
            t = z + RAIL_H / 2
            # hook: comes off the flange, over the edge of the rail, down behind it
            prof = [(back + 6, t + 3), (back + 6, t + 26), (-LIP + 7.5, t + 26), (-LIP + 9.5, t + 24), (-LIP + 9.5, t + 2.5), (-LIP + 7, t + 0.6),
                    (-LIP + 4.2, t + 2.5), (-LIP + 4.2, t + 12.6), (-LIP - 0.8, t + 12.6), (-LIP - 0.8, t + 3)]
            for s in (-1, 1):
                x0 = x + s * 15 - (0 if s > 0 else STEEL) + s * 0.05      # riveted to the outside of the flange
                br.append((geo.prism(prof, x0, x0 + STEEL), 0))
        for z in (-VESA_Z / 2, VESA_Z / 2):
            sc = geo.lathe([(0, 0), (6.5, 0), (6.5, 1.4), (5.6, 3.4), (3.2, 4.4), (0, 4.6)], segments=40)
            geo.transform(sc, Matrix.Rotation(math.radians(-90), 4, "X"))
            br.append((_moved(sc, (x, back + STEEL, z)), 1))
    brackets = _obj("BRACKETS", br, ["zinc", "steel"], col)
    for ob in (glass, frame, brackets):
        ob.parent = root
    out.update(glass=glass, frame=frame, brackets=brackets)
    return out


def level(col):
    """A 9 inch torpedo level that lies on the upper rail while the plate is set."""
    z = RAIL_Z + RAIL_H / 2 + 12.0
    L, H, D = 230.0, 40.0, 16.0
    body = _rbox((-L / 2, -LIP - D / 2 + 1, z), (L / 2, -LIP + D / 2 + 1, z + H), 2.0)
    y = -LIP - D / 2 + 1
    win = _slot_prism(0, z + H * 0.56, half=20, r=9, y0=y - 5, y1=y + 9)
    holes = [_slot_prism(s * 74, z + H * 0.5, half=13, r=8, y0=y - 5, y1=y + 40) for s in (-1, 1)]
    body = _cut(body, [win, *holes])
    vial = geo.lathe([(0, -26), (6.0, -26), (6.0, 26), (0, 26)], segments=40)
    geo.transform(vial, Matrix.Rotation(math.radians(90), 4, "Y"))
    _moved(vial, (0, y + 7.5, z + H * 0.56))
    lines = []
    for s in (-1, 1):
        r = geo.lathe([(5.9, -0.5), (6.15, -0.5), (6.15, 0.5), (5.9, 0.5)], segments=40, closed=True)
        geo.transform(r, Matrix.Rotation(math.radians(90), 4, "Y"))
        lines.append((_moved(r, (s * 9, y + 7.5, z + H * 0.56)), 2))
    bub = geo.lathe([(0, -7.5), (2.2, -6.6), (3.0, -4), (3.0, 4), (2.2, 6.6), (0, 7.5)], segments=24)
    geo.transform(bub, Matrix.Rotation(math.radians(90), 4, "Y"))
    _moved(bub, (0, y + 3.4, z + H * 0.56 + 2.0))
    return _obj("LEVEL", [(body, 0), (vial, 1), *lines, (bub, 3)], ["alu", "vial", "vial_line", "white_plastic"], col)


def extras(col, floor_z):
    zc = 12.0
    bot = zc - TV_H / 2
    out = {}
    out["bar"] = _obj("SOUNDBAR", [(_rbox((-480, -112, bot - 118), (480, -22, bot - 60), 14.0, 5), 0),
                                   (_rbox((-60, -24, bot - 104), (60, 0, bot - 74), 1.0), 1)], ["fabric", "powder"], col)
    top = floor_z + 550.0
    out["cover"] = _obj("COVER", [(_rbox((-23, -13, top - 60), (23, 0, bot + 60), 5.0, 4), 0)], ["cover"], col)
    return out
