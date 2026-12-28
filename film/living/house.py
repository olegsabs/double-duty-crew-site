"""Scroll scene "Setup Day": a two-storey home cut open like a doll's house. Millimetres, X right, Y away from the lens
(back walls at y = 0, the cut at y = -DEPTH), Z up, ground floor at z = 0. Every moving thing is a Part: it has a home,
a way in (offset, turn, squeeze) and a time window."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

import build
import geo
import materials
import tvmodel as T

MM = 0.001
DEPTH = 3500.0
XL, XM, XR = -4700.0, 500.0, 4700.0        # ground floor: living | dining
XB = 300.0                                  # upstairs: bedroom | terrace
H0, SLAB, H1 = 2700.0, 260.0, 2700.0
Z1 = H0 + SLAB                              # upper floor
ZR = Z1 + H1
W = 130.0                                   # walls

S = materials.simple
PAL = dict(
    plaster=((0.56, 0.52, 0.46), 0.75), plaster_d=((0.13, 0.19, 0.18), 0.75), cut=((0.022, 0.024, 0.024), 0.8),
    ceil=((0.62, 0.59, 0.54), 0.8), outside=((0.50, 0.47, 0.42), 0.8), linen=((0.62, 0.57, 0.49), 0.95),
    boucle=((0.55, 0.51, 0.44), 0.95), teal=((0.025, 0.105, 0.10), 0.95), coral=((0.52, 0.10, 0.045), 0.95),
    rugc=((0.34, 0.29, 0.23), 1.0), white=((0.72, 0.70, 0.66), 0.9), black=((0.014, 0.014, 0.015), 0.42),
    card=((0.36, 0.23, 0.12), 0.9), tape=((0.50, 0.38, 0.22), 0.35), runner=((0.16, 0.24, 0.25), 0.8),
    leaf=((0.035, 0.10, 0.03), 0.6), clay=((0.40, 0.17, 0.09), 0.8), stone=((0.42, 0.40, 0.37), 0.6),
    deck=((0.20, 0.12, 0.07), 0.6), petal=((0.80, 0.66, 0.60), 0.8), water=((0.03, 0.10, 0.11), 0.2))


def mat(k):
    if k in materials._made:
        return materials._made[k]
    if k in PAL:
        c, r = PAL[k]
        soft = k in ("linen", "boucle", "teal", "coral", "rugc", "white")
        return S(k, c, r, bump=1.0 if soft else 0.0, bump_scale=700.0 if k in ("boucle", "rugc") else 1500.0)
    if k == "brassy":
        return S(k, (0.60, 0.40, 0.17), 0.28, metallic=1.0)
    if k == "mirror":
        return S(k, (0.85, 0.86, 0.86), 0.02, metallic=1.0)
    if k == "oak":
        return materials.wood(k, "xyz", "x", {**materials.BIRCH, "seed": 5.0})
    if k == "planks":
        return planks(k)
    if k in ("walnut_x", "walnut_z", "walnut_y"):
        a = k[-1]
        return materials.wood(k, {"x": "xyz", "z": "zxy", "y": "yxz"}[a], a, {**materials.WALNUT, "seed": 9.0})
    if k == "glass":
        return glass(k)
    if k in ("shade", "sky", "art"):
        return glow(k)
    return T.mat(k)


def planks(name):
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    row = g.math("FLOOR", g.math("DIVIDE", y, 0.19))
    u = g.math("ADD", g.math("DIVIDE", x, 1.9), g.math("MULTIPLY", row, 0.37))
    idx = g.math("FLOOR", u)
    tone = g.add("ShaderNodeTexWhiteNoise", {"noise_dimensions": "2D"}, Vector=g.comb(row, idx, 0.0)).outputs["Value"]
    grain = g.noise(g.comb(g.math("MULTIPLY", x, 1.6), g.math("MULTIPLY", y, 26.0), g.math("MULTIPLY", tone, 9.0)), 3.0, 5.0, 0.6)
    c = g.mix(tone, (0.27, 0.175, 0.10, 1.0), (0.36, 0.245, 0.15, 1.0))
    c = g.mix(g.math("MULTIPLY", grain, 0.5), c, (0.17, 0.10, 0.055, 1.0))
    ey = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("DIVIDE", y, 0.19)), 0.5))
    ex = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", u), 0.5))
    seam = g.math("MAXIMUM", g.maprange(ey, 0.490, 0.497, 0.0, 1.0), g.maprange(ex, 0.4985, 0.4995, 0.0, 1.0))
    g.set(b, "Base Color", g.mix(seam, c, (0.05, 0.03, 0.02, 1.0)))
    g.set(b, "Roughness", g.maprange(grain, 0.2, 0.8, 0.32, 0.48))
    materials._made[name] = m
    return m


def glass(name):
    """Thin pane: see-through with a sheen, no refraction to pay for."""
    m, g, b = materials._new(name)
    t = m.node_tree
    out = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
    mix = g.add("ShaderNodeMixShader")
    t.links.new(g.maprange(g.add("ShaderNodeLayerWeight", Blend=0.3).outputs["Fresnel"], 0.0, 1.0, 0.04, 0.6), mix.inputs[0])
    t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    t.links.new(g.add("ShaderNodeBsdfGlossy", Roughness=0.03).outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    materials._made[name] = m
    return m


def glow(name):
    """shade: a lit lampshade; sky: what a window shows; art: a painted picture. The object's "on" drives the first two."""
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    if name == "shade":
        g.set(b, "Base Color", (0.70, 0.62, 0.50, 1.0))
        g.set(b, "Roughness", 0.9)
        g.set(b, "Emission Color", (1.0, 0.56, 0.24, 1.0))
        g.set(b, "Emission Strength", g.math("MULTIPLY", on, 4.0))
    elif name == "sky":                                      # on: 0 morning, 1 dusk
        v = g.maprange(z, -1.1, 1.1, 0.0, 1.0)
        day = g.mix(v, (0.95, 0.88, 0.76, 1.0), (0.55, 0.74, 0.88, 1.0))
        eve = g.mix(v, (0.90, 0.30, 0.12, 1.0), (0.05, 0.08, 0.20, 1.0))
        g.set(b, "Base Color", (0, 0, 0, 1))
        g.set(b, "Emission Color", g.mix(on, day, eve))
        g.set(b, "Emission Strength", g.math("SUBTRACT", 2.6, g.math("MULTIPLY", on, 1.9)))
    else:
        seed = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "seed"}).outputs["Fac"]    # none: 0
        n = g.noise(g.comb(g.math("MULTIPLY", x, 1.6), g.math("MULTIPLY", z, 2.6), g.math("ADD", seed, 2.2)), 1.3, 2.0, 0.4)
        c = g.mix(g.math("GREATER_THAN", n, 0.56), (0.62, 0.55, 0.44, 1.0), (0.03, 0.12, 0.115, 1.0))
        c = g.mix(g.math("GREATER_THAN", n, 0.65), c, (0.56, 0.13, 0.06, 1.0))
        c = g.mix(g.math("LESS_THAN", n, 0.38), c, (0.20, 0.11, 0.06, 1.0))
        g.set(b, "Base Color", c)
        g.set(b, "Roughness", 0.85)
    materials._made[name] = m
    return m


def bx(lo, hi, r=6.0, seg=2):
    return T._rbox(lo, hi, r, seg)


def cyl(x, y, z0, z1, r, r2=None, n=32):
    return T._moved(geo.cylinder(r, z0, z1, n, r2), (x, y, 0))


def pillow(w, d, h, seed=0, n=18, p=3.2):
    """A cushion lying flat, centred: puffed between its seams, with a few soft creases."""
    bm = bmesh.new()
    top, bot = {}, {}
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            k = max(0.0, (1 - abs(u) ** p) * (1 - abs(v) ** p)) ** 0.5
            pinch = 1 - 0.05 * (abs(u) ** 2) * (1 - v * v) - 0.0
            c = noise.noise(Vector((u * 1.6, v * 1.6, seed * 3.1))) * 0.16 * k
            x, y = u * w / 2 * (1 - 0.05 * (1 - v * v) * abs(u) ** 6), v * d / 2 * (1 - 0.05 * (1 - u * u) * abs(v) ** 6) * pinch
            top[i, j] = bm.verts.new((x, y, h / 2 * (k + c)))
            edge = i in (0, n) or j in (0, n)
            bot[i, j] = top[i, j] if edge else bm.verts.new((x, y, -h / 2 * (k * 0.8)))
    for i in range(n):
        for j in range(n):
            for t, rev in ((top, False), (bot, True)):
                q = [t[i, j], t[i + 1, j], t[i + 1, j + 1], t[i, j + 1]]
                bm.faces.new(q[::-1] if rev else q)
    return bm


def cloth(w, d, drop, seed=0, nx=40, ny=36, lift=26.0):
    """A blanket over a mattress: flat with soft waves on top, hanging `drop` at both sides and the foot (-y)."""
    bm = bmesh.new()
    g = {}
    W2, L = w + 2 * drop, d + drop
    for i in range(nx + 1):
        for j in range(ny + 1):
            a, b = (i / nx - 0.5) * W2, -j / ny * L
            x, y, z = a, b, 0.0
            r = 45.0
            if abs(a) > w / 2:
                e = abs(a) - w / 2
                x = math.copysign(w / 2 + min(e, r) * 0.7, a)
                z -= max(0.0, e - r * 0.25)
            if -b > d:
                e = -b - d
                y = -d - min(e, r) * 0.7
                z = min(z, -max(0.0, e - r * 0.25))
            n1 = noise.noise(Vector((a * 0.0021, b * 0.0021, seed)))
            n2 = noise.noise(Vector((a * 0.006, b * 0.0035, seed + 5)))
            flat = z > -10
            if flat:
                z += lift * (0.6 * n1 + 0.4 * n2) + lift * 0.5
            else:
                x += (18 * n2 + 14 * math.sin(b * 0.022 + seed)) * (1 if abs(a) > w / 2 else 0) * math.copysign(1, a)
                y += (14 * math.sin(a * 0.024)) * (1 if -b > d else 0)
            g[i, j] = bm.verts.new((x, y, z))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new([g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]])
    return bm


def curtain(w, h, folds=9, amp=42.0, n=8):
    bm = bmesh.new()
    rows = []
    m = folds * n
    for k in range(9):
        z = -h * k / 8
        f = 0.75 + 0.25 * k / 8
        rows.append([bm.verts.new(((i / m - 0.5) * w * (0.97 + 0.05 * k / 8), amp * f * math.sin(math.tau * i / n)
                                   + 6 * math.sin(i * 0.7 + k * 0.4), z)) for i in range(m + 1)])
    for a, b in zip(rows, rows[1:]):
        for i in range(m):
            bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
    return bm


class Part:
    """ob at its home; off/turn/squeeze is where it comes from; t0..t1 its flight; out = (t, t, offset) its way out."""
    all = []

    def __init__(self, ob, t0, t1, off=(0, 0, 900), turn=(0, 0, 0), squeeze=None, out=None, near=0.06, press=8):
        self.ob, self.t0, self.t1 = ob, t0, t1
        self.home = ob.matrix_world.copy() if ob.parent is None else ob.matrix_basis.copy()
        self.off, self.turn, self.squeeze, self.out = Vector(off) * MM, turn, squeeze, out
        self.near, self.press = near, press
        Part.all.append(self)


class House:
    def __init__(self, sc):
        self.sc = sc
        Part.all.clear()
        self.col = geo.collection("HOME", sc.collection)
        self.lamps, self.skies = [], []
        self.shell()

    # ---- helpers
    def ob(self, name, bms, mats, at=(0, 0, 0), smooth=35.0, local=True):
        """Meshes given round their own origin (local) and stood at `at`."""
        for bm, i in bms:
            geo.set_mat(bm, i)
        me = geo.finish(geo.join([b for b, _ in bms]), name, smooth_angle=smooth)
        for k in mats:
            me.materials.append(mat(k))
        o = bpy.data.objects.new(name, me)
        self.col.objects.link(o)
        o.matrix_world = Matrix.Translation(Vector(at) * MM)
        if smooth <= 50:
            T.flat_faces(o)
        return o

    def lamp(self, at, power, r=60.0, color=(1.0, 0.62, 0.32)):
        ld = bpy.data.lights.new("lamp", "POINT")
        ld.shadow_soft_size, ld.color = r * MM, color
        o = bpy.data.objects.new("lamp", ld)
        self.col.objects.link(o)
        o.location = Vector(at) * MM
        o["w"] = power
        return o

    def window(self, x0, x1, z0, z1, name):
        """A framed pane in a back wall, sky behind it."""
        c = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
        w, h = x1 - x0, z1 - z0
        s = self.ob("SKY_" + name, [(geo.box((-w / 2, 0, -h / 2), (w / 2, 4, h / 2)), 0)], ["sky"], (c[0], W * 0.75, c[2]))
        s["on"] = 0.0
        self.skies.append(s)
        f, bars = 46.0, []
        for lo, hi in (((-w / 2, -14, -h / 2), (w / 2, 60, -h / 2 + f)), ((-w / 2, -14, h / 2 - f), (w / 2, 60, h / 2)),
                       ((-w / 2, -14, -h / 2), (-w / 2 + f, 60, h / 2)), ((w / 2 - f, -14, -h / 2), (w / 2, 60, h / 2)),
                       ((-f / 2, -6, -h / 2), (f / 2, 50, h / 2))):
            bars.append((bx(lo, hi, 3), 0))
        self.ob("FRAME_" + name, bars, ["black"], c)
        ld = bpy.data.lights.new("win", "AREA")
        ld.shape, ld.size, ld.size_y = "RECTANGLE", w * MM, h * MM
        o = bpy.data.objects.new("win", ld)
        self.col.objects.link(o)
        o.location = Vector((c[0], -30, c[2])) * MM
        o.rotation_euler = Vector((0, -1, -0.25)).to_track_quat("-Z", "Z").to_euler()
        o.visible_camera = o.visible_glossy = False
        o["a"] = w * h * 1e-6
        s["light"] = o.name

    # ---- the building
    def shell(self):
        O = self.ob
        y0, y1 = -DEPTH, 0.0
        wins = {0: [(2050, 3750, 0, 2250, "DIN")], 1: [(-4100, -2700, 700, 2250, "BED")]}

        def back(xa, xb, za, h, wl):
            """back wall with openings, as plain blocks"""
            bl, x = [], xa
            for a, b, c, d, _ in wl:
                bl += [((x, 0, za), (a, W, za + h)), ((a, 0, za + d), (b, W, za + h))]
                if c > 0:
                    bl.append(((a, 0, za), (b, W, za + c)))
                x = b
            bl.append(((x, 0, za), (xb, W, za + h)))
            return [(geo.box(*q), 0) for q in bl]
        O("BACK_LIV", back(XL, XM, 0, H0, []), ["plaster"])
        O("BACK_DIN", back(XM, XR, 0, H0, wins[0]), ["plaster_d"])
        O("BACK_BED", back(XL, XB, Z1, H1, wins[1]), ["plaster"])
        self.window(*wins[0][0][:2], wins[0][0][2], wins[0][0][3], "DIN")
        a = wins[1][0]
        self.window(a[0], a[1], Z1 + a[2], Z1 + a[3], "BED")
        # side walls and partitions: plaster inside, a dark clean cut to the lens
        for n, x, za, h, m in (("L0", XL - W, 0, H0, "plaster"), ("M0", XM - W / 2, 0, H0, "plaster"), ("R0", XR, 0, H0, "plaster_d"),
                               ("L1", XL - W, Z1, H1, "plaster"), ("M1", XB, Z1, H1, "plaster")):
            O("WALL_" + n, [(geo.box((x, y0, za), (x + W, y1 + W, za + h)), 0)], [m])
            O("CUT_" + n, [(geo.box((x, y0 - 2, za), (x + W, y0, za + h)), 0)], ["cut"])
        lo, hi = XL - W, XR + W
        for n, xa, xb, z, t in (("G", lo, hi, -SLAB, SLAB - 20), ("U", lo, hi, H0, SLAB - 20), ("ROOF", lo - 260, XB + W + 900, ZR, 240)):
            O("SLAB_" + n, [(bx((xa, y0, z), (xb, W, z + t), 2), 0)], ["ceil"])
            O("CUTS_" + n, [(geo.box((xa, y0 - 3, z), (xb, y0, z + t + (20 if n != "ROOF" else 0))), 0)], ["cut"])
        O("FLOOR_G", [(geo.box((XL, y0, -20), (XR, 0, 0)), 0)], ["planks"])
        O("FLOOR_U", [(geo.box((XL, y0, H0 + SLAB - 20), (XB, 0, Z1)), 0)], ["planks"])
        n = 24
        dk = (XR + W - XB - W) / n
        O("DECK", [(bx((XB + W + i * dk + 3, y0, Z1 - 20), (XB + W + (i + 1) * dk - 3, W, Z1), 2, 1), 0) for i in range(n)], ["deck"])
        # terrace: a glass rail along the back and the right side
        rx = XR + W - 40
        O("RAIL_G", [(geo.box((XB + W + 40, W - 60, Z1 + 60), (rx, W - 48, Z1 + 1020)), 0), (geo.box((rx - 6, y0 + 60, Z1 + 60), (rx + 6, W - 60, Z1 + 1020)), 0)], ["glass"])
        O("RAIL_T", [(bx((XB + W + 20, W - 80, Z1 + 1020), (rx + 20, W - 30, Z1 + 1060), 8), 0), (bx((rx - 25, y0 + 40, Z1 + 1020), (rx + 25, W - 40, Z1 + 1060), 8), 0)], ["black"])
        # skirting
        sk = []
        for xa, xb, z in ((XL, XM - W / 2, 0), (XM + W / 2, 2050, 0), (3750, XR, 0), (XL, XB, Z1)):
            sk.append((bx((xa, -14, z), (xb, 0, z + 90), 3), 0))
        O("SKIRT", sk, ["white"])
