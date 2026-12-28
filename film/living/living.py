"""The living room film: one wall of a sunlit room gets its television and two shelves, the console closes, the evening comes.
python3 living.py <out> <frames a:b:step | commas> [w h spp] [gpu] [redo] [jpg] [noblur] [tall]

Millimetres; x right, y into the wall (its face is y = 240), z up, floor 0; the console stands in the middle.
The console is the home film's (build.py, spec.py), the television and its plate are the service scenes' (tvmodel.py).
Where everything is at a frame comes from physics.py alone; it is written into Blender as keys, so the shutter sees it move."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DD = os.environ.get("DD_SRC") or os.path.join(HERE, "..", "src")
os.environ.setdefault("DD_SRC", DD)
os.environ.setdefault("TV_SRC", HERE)
os.environ.setdefault("HOME_SRC", HERE)
os.environ.setdefault("DD_TEX", os.path.join(DD, "..", "tex"))
sys.path[:0] = [HERE, DD]
import bpy
import bmesh  # after bpy: it lives inside it
from mathutils import Euler, Matrix, Vector

import tvmodel as T  # first: corner.py puts the home film's folder ahead, and its television has the old bolt pitch
import build
import corner as C
import geo
import house
import materials
import planb
import sceneb
import spec
import studio
import takes
from common import plant
from house import bx, cyl, pillow
from physics import LAG_TRAVEL, R

MM = 0.001
END = 425
WY, PZ = planb.WALL_Y, planb.PLATE_Z
XL, XR, YB, HT = -2400.0, 2400.0, -5500.0, 2650.0
WIN = (-1700.0, -500.0, 900.0, 2400.0)                    # in the left wall: y0 y1 z0 z1
SUN = Vector((0.92, 0.38, -0.10)).normalized()
SX, SW, SD, ST = 1450.0, 760.0, 220.0, 38.0               # shelves
SZ = dict(LO=1265.0, HI=1680.0)                           # their tops
RODS = (1200.0, 1700.0)
ROD_OUT, BORE = 140.0, 150.0
WALL = (0.52, 0.475, 0.41)
house.PAL.update(paper=((0.74, 0.70, 0.62), 0.9), cover1=((0.055, 0.105, 0.10), 0.75), cover2=((0.40, 0.33, 0.24), 0.8), cover3=((0.33, 0.085, 0.045), 0.75),
                 cable=((0.02, 0.02, 0.02), 0.6), ceilw=((0.66, 0.63, 0.58), 0.9))


# ------------------------------------------------------------------ camera
def room(x, y, z):
    return ("WORLD", (x, y, z))


K1 = dict(at=room(175, 222, 1139), az=-80.0, el=5.0, w=0.16, lens=90, fstop=18)
K2 = dict(at=room(230, 150, 1290), az=-57.0, el=9.0, w=2.50, lens=35, fstop=11)       # the whole television on its way: its back and brackets, its edge, then its face
K4 = dict(at=room(150, 219, 1396), az=-90.0, el=1.5, w=0.35, lens=70, fstop=18)       # down the slit: the hooks go over the rail
KM = dict(at=room(930, 236, 1500), az=-60.0, el=13.0, w=0.95, lens=50, fstop=11)       # straight out past the edge of the screen to the sunlit wall and its rods
K5 = dict(at=room(1450, 140, 1450), az=-38.0, el=28.0, w=1.60, lens=35, fstop=8)
K7 = dict(at=room(230, -50, 930), az=-15.0, el=10.0, w=4.15, lens=35, fstop=8)
K9 = dict(at=room(150, 0, 900), az=-12.0, el=9.0, w=4.80, lens=35, fstop=8)
TAKE = dict(glide=True, keys=[dict(K1, f=0)] + planb._move(48, K1, 84, K2, 1) + planb._move(106, dict(K2, w=2.44), 136, K4, 1)
            + planb._move(160, K4, 179, KM, 0)[:1] + [dict(KM, f=179)] + [dict(K5, f=207)] + planb._move(284, K5, 326, K7, 2) + planb._move(370, K7, 414, K9, 1) + [dict(K9, w=4.76, f=END)])
PATH = takes.Path(TAKE, {})
# The upright picture (864 x 1080) is taken from the very same places: only the lens is longer, so its width is this
# share of the wide picture's. 0.45 would be a plain crop; the room at the end needs more of the wall and gets it.
TALL = takes.pchip([0, 48, 84, 106, 136, 160, 207, 284, 326, 370, END], [0.50, 0.50, 0.58, 0.58, 0.47, 0.47, 0.62, 0.62, 0.97, 0.97, 0.88])


# ------------------------------------------------------------------ stuffs
def plaster(name, col):
    m, g, b = materials._new(name)
    k = C.roller(g, b)
    g.set(b, "Base Color", g.mix(k, (*[c * 0.95 for c in col], 1), (*[c * 1.04 for c in col], 1)))
    g.set(b, "Roughness", 0.8)
    g.set(b, "Specular IOR Level", 0.3)
    materials._made[name] = m


def woven(name, a, c, scale=900.0, depth=0.0010, sheen=0.35):
    """Yarn: two threads of slightly different colour crossing, a soft nap on top."""
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    x, y, z = g.sep(p)
    w1 = g.math("SINE", g.math("MULTIPLY", g.math("ADD", x, z), scale * 1.7))
    w2 = g.math("SINE", g.math("MULTIPLY", g.math("ADD", y, g.math("MULTIPLY", z, 0.6)), scale * 1.7))
    wv = g.maprange(g.math("MULTIPLY", w1, w2), -1.0, 1.0, 0.0, 1.0)
    n = g.noise(p, scale * 0.5, 4.0, 0.65)
    big = g.noise(p, 9.0, 3.0, 0.55)
    h = g.math("ADD", g.math("MULTIPLY", wv, 0.5), n)
    g.set(b, "Base Color", g.mix(g.math("ADD", g.math("MULTIPLY", n, 0.6), g.math("MULTIPLY", big, 0.4)), (*a, 1), (*c, 1)))
    g.set(b, "Roughness", 1.0)
    g.set(b, "Sheen Weight", sheen)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.7, Distance=depth, Height=h).outputs[0])
    materials._made[name] = m


def linen_shade(name):
    """Linen that lets the bulb through; its weave shows when it is lit."""
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    x, y, z = g.sep(p)
    ang = g.math("ARCTAN2", y, x)
    th = g.noise(g.comb(g.math("MULTIPLY", ang, 60.0), g.math("MULTIPLY", z, 9.0), 0.0), 1.0, 3.0, 0.6)
    tv = g.noise(g.comb(g.math("MULTIPLY", ang, 3.0), g.math("MULTIPLY", z, 420.0), 4.0), 1.0, 3.0, 0.6)
    k = g.math("MULTIPLY", g.math("ADD", th, tv), 0.5)
    col = g.mix(k, (0.60, 0.53, 0.43, 1), (0.74, 0.68, 0.57, 1))
    g.set(b, "Base Color", col)
    g.set(b, "Roughness", 0.95)
    t = m.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    mix = g.add("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.45
    tr = g.add("ShaderNodeBsdfTranslucent")
    t.links.new(col, tr.inputs[0])
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(tr.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    materials._made[name] = m


def speckled(name):
    """Thrown stoneware: iron specks, throwing rings, a dry glaze."""
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    _x, _y, z = g.sep(p)
    sp = g.maprange(g.noise(p, 420.0, 2.0, 0.5), 0.70, 0.76, 0.0, 0.75)
    cloud = g.noise(p, 14.0, 3.0, 0.6)
    ring = g.math("SINE", g.math("ADD", g.math("MULTIPLY", z, 900.0), g.math("MULTIPLY", cloud, 5.0)))
    g.set(b, "Base Color", g.mix(sp, g.mix(cloud, (0.36, 0.32, 0.265, 1), (0.50, 0.455, 0.385, 1)), (0.07, 0.045, 0.03, 1)))
    g.set(b, "Roughness", g.maprange(cloud, 0.3, 0.7, 0.55, 0.8))
    h = g.math("ADD", g.math("MULTIPLY", ring, 0.5), g.noise(p, 700.0, 3.0, 0.6))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.35, Distance=0.0005, Height=h).outputs[0])
    materials._made[name] = m


def pages(name):
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    n = g.noise(g.comb(g.math("MULTIPLY", x, 4.0), g.math("MULTIPLY", y, 4.0), g.math("MULTIPLY", z, 2600.0)), 1.0, 2.0, 0.6)
    g.set(b, "Base Color", g.mix(n, (0.42, 0.37, 0.29, 1), (0.74, 0.69, 0.59, 1)))
    g.set(b, "Roughness", 0.95)
    materials._made[name] = m


def hall(name):
    """The lit hall seen through the back door: soft, brighter in the middle, no hard thing in it."""
    m, g, b = materials._new(name)
    x, _y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    k = g.maprange(z, 0.0, 1.9, 0.35, 1.0, smooth=True)
    g.set(b, "Base Color", (0.0, 0.0, 0.0, 1))
    g.set(b, "Emission Color", (1.0, 0.90, 0.76, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", g.math("MULTIPLY", on, k), 1.7))
    materials._made[name] = m


def book(w, d, h, cov):
    """Lying flat, spine to the front (-y): two boards, a rounded spine, a block of pages set back."""
    t = 2.6
    sp = []
    for k in range(9):
        a = math.pi * k / 8
        sp.append((-d / 2 - 5 * math.sin(a), h / 2 - h / 2 * math.cos(a)))
    spine = geo.prism([(y, z) for y, z in sp] + [(-d / 2 + 2.5, h), (-d / 2 + 2.5, 0)], -w / 2, w / 2)
    return [(bx((-w / 2, -d / 2, 0), (w / 2, d / 2, t), 0.8, 2), cov), (bx((-w / 2, -d / 2, h - t), (w / 2, d / 2, h), 0.8, 2), cov), (spine, cov),
            (bx((-w / 2 + 3.5, -d / 2 + 2, t - 0.1), (w / 2 - 3.5, d / 2 - 4, h - t + 0.1), 0.6, 1), "pages")]


assert T.__file__.startswith(HERE), T.__file__


class Living(house.House):
    """Only the helpers of House (ob, lamp); the room is its own."""

    def shell(self):
        O = self.ob
        plaster("plaster", WALL)
        C.brushed("trim", (0.66, 0.635, 0.58), 0.34)
        C.leafy("leaf")
        for n in materials._made["leaf"].node_tree.nodes:                                     # leaves are half matt; a hard sheen is plastic
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.52
                n.inputs["Specular IOR Level"].default_value = 0.35
        woven("wool", (0.20, 0.165, 0.125), (0.33, 0.28, 0.215), 150.0, 0.0060, 0.2)
        woven("chair", (0.020, 0.050, 0.046), (0.038, 0.082, 0.074), 1100.0)
        woven("linenc", (0.52, 0.46, 0.36), (0.66, 0.60, 0.49), 1300.0)
        linen_shade("lshade")
        pages("pages")
        hall("hall")
        materials.simple("brassy", (0.66, 0.44, 0.19), 0.30, metallic=1.0, bump=0.3, bump_scale=900.0, rough_var=0.05)
        materials.simple("rodsteel", (0.60, 0.60, 0.60), 0.24, metallic=1.0, aniso=0.5, tangent_axis="z")
        materials.simple("stone", (0.42, 0.385, 0.33), 0.75, bump=0.5, bump_scale=700.0, rough_var=0.06)
        w = 130.0
        O("WALL_TV", [(geo.box((XL - w, WY, 0), (XR + w, WY + w, HT)), 0)], ["plaster"])
        y0, y1, z0, z1 = WIN
        O("WALL_L", [(geo.box(*q), 0) for q in (((XL - w, YB, 0), (XL, y0, HT)), ((XL - w, y1, 0), (XL, WY, HT)), ((XL - w, y0, 0), (XL, y1, z0)), ((XL - w, y0, z1), (XL, y1, HT)))], ["plaster"], smooth=0)
        O("WALL_R", [(geo.box((XR, YB, 0), (XR + w, WY, HT)), 0)], ["plaster"])
        dx0, dx1, dh = -1900.0, -1000.0, 2050.0
        O("WALL_B", [(geo.box(*q), 0) for q in (((XL, YB - w, 0), (dx0, YB, HT)), ((dx1, YB - w, 0), (XR, YB, HT)), ((dx0, YB - w, dh), (dx1, YB, HT)))], ["plaster"], smooth=0)
        h = O("HALL", [(geo.box((dx0 - 500, YB - 700, 0), (dx1 + 500, YB - 690, HT)), 0)], ["hall"])
        h["on"] = 1.0
        self.hall = h
        O("CEIL", [(geo.box((XL - w, YB - w, HT), (XR + w, WY + w, HT + 100)), 0)], ["ceilw"])
        O("FLOOR_G", [(geo.box((XL - w, YB - 800, -20), (XR + w, WY + w, 0)), 0)], ["planks"])
        sk = [(bx((XL, WY - 15, 0), (XR, WY, 120), 2), 0), (bx((XL, WY - 11, 112), (XR, WY, 140), 5, 3), 0), (bx((XL, WY - 26, 0), (XR, WY - 10, 18), 7, 3), 0)]
        for x0, x1 in ((XL, XL + 15), (XR - 15, XR)):
            sk.append((bx((x0, YB, 0), (x1, WY - 15.5, 136), 4, 3), 0))
        O("SKIRT", sk, ["trim"])
        # the window: jambs, twelve panes, a stool; the sun comes in through it and through nothing else
        b, fr = [], 52.0
        xa, xb = XL - 95, XL - 45
        for a in ((y0, z0, y1, z0 + fr), (y0, z1 - fr, y1, z1)):
            b.append((bx((xa, a[0], a[1]), (xb, a[2], a[3]), 3), 0))
        for a in ((y0, y0 + fr), (y1 - fr, y1)):
            b.append((bx((xa + 1, a[0], z0 + fr - 2), (xb - 1, a[1], z1 - fr + 2), 3), 0))
        for i in (1, 2):
            y = y0 + (y1 - y0) * i / 3
            b.append((bx((xa + 8, y - 11, z0 + fr - 3), (xb - 8, y + 11, z1 - fr + 3), 3), 0))
        for i in (1, 2, 3):
            z = z0 + (z1 - z0) * i / 4
            b.append((bx((xa + 11, y0 + fr - 3, z - 11), (xb - 11, y1 - fr + 3, z + 11), 3), 0))
        cs = 85.0
        b += [(bx((XL, y0 - cs, z0 - 20), (XL + 18, y0, z1 + cs), 4), 0), (bx((XL, y1, z0 - 20), (XL + 18, y1 + cs, z1 + cs), 4), 0), (bx((XL + 0.5, y0 - 2, z1), (XL + 17, y1 + 2, z1 + cs - 1), 4), 0),
              (bx((XL - 40, y0 - cs - 20, z0 - 34), (XL + 60, y1 + cs + 20, z0 - 4), 7, 3), 0)]
        O("WINDOW", b, ["trim"])
        for i, y in enumerate((y0 - 260, y1 + 200)):
            o = O(f"CURTAIN{i}", [(house.curtain(420, 2420, 8, 40), 0)], ["linenc"], smooth=80)
            o.matrix_world = Matrix.Translation(Vector((XL + 110, y, 2450)) * MM) @ Matrix.Rotation(math.radians(90), 4, "Z")
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        O("CURTROD", [(C.tube([(XL + 110, y0 - 520, 2465), (XL + 110, y1 + 470, 2465)], 12), 0)], ["brassy"])
        # a tree outside: leaves between the sun and the window
        rnd, m = random.Random(11), []
        bm = bmesh.new()
        blobs = [(rnd.uniform(y0 - 100, y1 + 100), rnd.uniform(z0, z1), rnd.uniform(130, 330)) for _ in range(9)]
        for _ in range(1500):
            by, bz, r = blobs[rnd.randrange(len(blobs))]
            p = Vector((XL, by + rnd.gauss(0, r * 0.55), bz + rnd.gauss(0, r * 0.5))) - SUN * rnd.uniform(1500, 3000)
            L, W = rnd.uniform(45, 85), rnd.uniform(14, 26)
            mt = Matrix.Translation(p) @ Euler([rnd.uniform(0, 6.28) for _ in range(3)]).to_matrix().to_4x4()
            bm.faces.new([bm.verts.new(mt @ Vector(q)) for q in ((-L, 0, 0), (-L * 0.3, -W, 4), (L * 0.4, -W * 0.8, 4), (L, 0, 0), (L * 0.4, W * 0.8, 4), (-L * 0.3, W, 4))])
        c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        T._moved(bm, -c)
        self.tree = O("TREE", [(bm, 0)], ["leaf"], c, smooth=60)
        self.tree.modifiers.clear()


class Scene:
    def __init__(self, gpu=False, blur=True, tall=False):
        self.tall = tall
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = sc = bpy.context.scene
        sc["mood"] = "stage"
        sc.render.fps = 24
        self.root, self.panels, self.hw = build.build(sc, tools=())
        self.H = Living(sc)
        self.col = self.H.col
        self.on_wall()
        self.shelves()
        self.clients()
        self.lights()
        cd = bpy.data.cameras.new("CAM")
        cd.clip_start = 0.01
        self.cam = bpy.data.objects.new("CAM", cd)
        self.col.objects.link(self.cam)
        sc.camera = self.cam
        cd.dof.use_dof = True
        cd.sensor_fit = "HORIZONTAL"
        studio.render_setup(sc, gpu=gpu, transparent=False)
        cy = sc.cycles
        cy.transparent_max_bounces, cy.diffuse_bounces, cy.max_bounces = 12, 5, 9
        cy.sample_clamp_indirect = 6.0
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = float(os.environ.get("DD_EV") or 0.45)
        sc.render.use_motion_blur, sc.render.motion_blur_shutter = blur, 0.5
        sc.render.use_persistent_data = True
        sc.frame_start, sc.frame_end = 0, END
        self.bake()

    # -------------------------------------------------- things
    def on_wall(self):
        col, sc = self.col, self.sc
        origin = Vector((0.0, WY, PZ)) * MM
        self.anchor = a = bpy.data.objects.new("ANCHOR", None)
        col.objects.link(a)
        a.location = origin
        bpy.context.view_layer.update()
        T.plate(col).parent = a
        sceneb._close_up(T.mat("powder"))
        turn = Matrix.Rotation(math.radians(90), 4, "X")
        self.lag = {}
        for name, x, z in planb.LAGS:
            pair = T.lag(name, x, z, col)
            home = Matrix.Translation(origin + Vector((x, -T.STEEL - 1.8, z)) * MM) @ turn
            for ob in pair:
                build._attach(ob, a, home)
            pair[1].data.materials.clear()
            pair[1].data.materials.append(materials.get("zinc_face"))
            self.lag[name] = pair
            # grade marks: three raised lines on the head, as on the real bolt; they also show the eye that it turns
            mk = []
            for k in range(3):
                q = geo.box((2.2, -0.35, 5.7), (5.0, 0.35, 6.0))
                geo.transform(q, Matrix.Rotation(math.radians(120 * k + 14), 4, "Z"))
                mk.append((q, 0))
            m = self.H.ob(name + "_MARK", mk, ["steel"])
            m.modifiers.clear()
            m.parent = pair[0]
            m.matrix_parent_inverse = Matrix.Identity(4)
            m.matrix_basis = Matrix.Identity(4)
        tv = T.tv(col)
        build._attach(tv["root"], a, Matrix.Translation(origin))
        self.tv, self.glass = tv["root"], tv["glass"]
        self.glass["on"] = 0.0
        for n in T.mat("screen").node_tree.nodes:                                              # a semi-matt panel: the room in it is soft, never a second window
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.27
                n.inputs["Specular IOR Level"].default_value = 0.30
        self.steel = [bpy.data.objects["PLATE"], tv["brackets"], *[o for p in self.lag.values() for o in p]]

    def shelves(self):
        O = self.H.ob
        self.shelf = {}
        for n, z in SZ.items():
            bm = geo.rounded_box((SW, SD, ST), radius=1.6, segments=3)
            cut = []
            for x in RODS:
                c = geo.cylinder(6.25, 0, BORE + 2, 40)
                geo.transform(c, Matrix.Rotation(math.radians(90), 4, "X"))                     # from the back edge towards the room
                cut.append(geo.temp_object(T._moved(c, (x - SX, SD / 2 + 2, 0)), "bore"))
            bm = geo.boolean_diff(geo.temp_object(bm, "shelf"), cut)
            o = O("SHELF_" + n, [(bm, 0)], ["walnut_x"], (SX, WY - SD / 2, z - ST / 2))
            o["grain_offset"] = (0.3 if n == "LO" else 1.1, 0.0, 0.0)
            self.shelf[n] = o
            rods = []
            for x in RODS:
                r = geo.lathe([(0, -30), (6, -30), (6, ROD_OUT - 1.2), (4.8, ROD_OUT), (0, ROD_OUT)], 48)
                f = geo.lathe([(6, 0), (13, 0), (13, 1.6), (12.4, 2.2), (6, 2.2)], 48, closed=True)
                for q in (r, f):
                    geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                    rods.append((T._moved(q, (x, WY, z - ST / 2)), 0))
            ob = O("RODS_" + n, rods, ["rodsteel"])
            self.steel.append(ob)
        v = sceneb._vase(self.col)
        v.matrix_world = Matrix.Translation(Vector((1640, 130, SZ["LO"])) * MM) @ Matrix.Rotation(0.7, 4, "Z")
        self.vase = v
        speckled("speck")
        v.data.materials.clear()
        v.data.materials.append(materials._made["speck"])
        z, bk = 0.0, []
        mats = ["cover1", "cover2", "cover3", "pages"]
        for i, (w, d, h, a) in enumerate(((244, 172, 27, 0), (232, 164, 21, 3), (212, 150, 24, -4))):
            for q, m in book(w, d, h, f"cover{i + 1}"):
                geo.transform(q, Matrix.Rotation(math.radians(a), 4, "Z"))
                bk.append((T._moved(q, (0, 0, z)), mats.index(m)))
            z += h
        self.books = O("BOOKS", bk, mats, (1255, 128, SZ["HI"]))
        self.books.matrix_world = self.books.matrix_world @ Matrix.Rotation(math.radians(8), 4, "Z")

    def clients(self):
        """What was in the room before anybody came: a lamp, a plant, a rug, an armchair."""
        O = self.H.ob
        lx, ly = -1290.0, -60.0
        O("LAMP", [(geo.lathe([(0, 0), (138, 0), (140, 3), (140, 14), (134, 20), (20, 24), (0, 24)], 96), 0), (cyl(0, 0, 20, 1420, 8, n=32), 0), (geo.lathe([(0, 1400), (17, 1400), (17, 1450), (0, 1450)], 32), 0)], ["brassy"], (lx, ly, 0), smooth=40)
        sh = O("SHADE", [(geo.lathe([(176, 1290), (205, 1290), (205, 1291.5), (177.5, 1291.5)], 128, closed=True) if False else geo.lathe([(205, 1270), (180, 1550), (178.5, 1550), (203.5, 1270)], 128, closed=True), 0)], ["lshade"], (lx, ly, 0), smooth=60)
        O("SHADERIM", [(geo.lathe([(203, 1268), (206.5, 1268), (206.5, 1273), (203, 1273)], 128, closed=True), 0), (geo.lathe([(178, 1547), (181.5, 1547), (181.5, 1552), (178, 1552)], 128, closed=True), 0)], ["linenc"], (lx, ly, 0), smooth=40)
        self.shade = sh
        self.bulb = self.H.lamp((lx, ly, 1430), 0.0, 32, (1.0, 0.60, 0.30))
        p = plant(self.H, 1.0, 8)
        p.matrix_world = Matrix.Translation(Vector((-1930, -270, 0)) * MM)
        p.modifiers.new("soft", "SUBSURF").render_levels = 2
        rug = O("RUG", [(bx((-1250, -850, 0.5), (1250, 850, 13), 6, 3), 0)] + [(C.tube([(s * 1248, y, 6), (s * 1275, y + 3 * math.sin(y), 3), (s * 1296, y + 5 * math.sin(y * 2), 2)], 2.4, 6), 0) for s in (-1, 1) for y in range(-840, 845, 11)], ["wool"], (100, -1250, 0))
        self.rug = rug
        M = Matrix.Translation(Vector((1720, -1500, 13)) * MM) @ Matrix.Rotation(math.radians(-128), 4, "Z")
        back = bx((-370, -85, 0), (370, 85, 500), 78, 8)
        geo.transform(back, Matrix.Rotation(math.radians(-11), 4, "X"))
        ch = [(bx((-300, -385, 300), (300, 250, 450), 62, 8), 0), (bx((-372, -360, 175), (372, 380, 312), 40, 6), 0), (T._moved(back, (0, 292, 320)), 0)]
        ch += [(bx((k * 345 - 58, -350, 250), (k * 345 + 58, 372, 590), 54, 8), 0) for k in (-1, 1)]
        O("CHAIR", ch, ["chair"], smooth=70).matrix_world = M
        O("CHAIR_L", [(cyl(a * 300, b * 300, 0, 182, 12, 18), 0) for a in (-1, 1) for b in (-1, 1)], ["walnut_z"]).matrix_world = M
        O("CUSHION", [(pillow(430, 300, 150, 4, 40), 0)], ["linenc"], smooth=80).matrix_world = M @ Matrix.Translation(Vector((20, 110, 600)) * MM) @ Euler((math.radians(66), 0, math.radians(5))).to_matrix().to_4x4()

    def lights(self):
        col = self.col
        ld = bpy.data.lights.new("Sun", "SUN")
        ld.angle = math.radians(0.9)
        self.sun = bpy.data.objects.new("Sun", ld)
        col.objects.link(self.sun)
        self.sun.rotation_euler = SUN.to_track_quat("-Z", "Y").to_euler()
        y0, y1, z0, z1 = WIN
        self.win = studio.area("Win", ((XL - 20) * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM), (0, -1.0, 1.0), (z1 - z0) * MM, 1, (0.72, 0.86, 1.0), size_y=(y1 - y0) * MM, spread=165, collection=col)
        self.win.visible_camera = self.win.visible_glossy = False
        # a big soft return from the bright end of the room behind the lens
        self.back = studio.area("Return", (0.6, -5.2, 2.0), (0.2, 0.0, 1.0), 3.6, 1, (1.0, 0.93, 0.84), size_y=1.6, spread=150, collection=col)
        self.back.visible_camera = self.back.visible_glossy = False
        # two soft boxes only steel sees, so that hooks, rail and rods keep an edge in the television's shadow
        coll = bpy.data.collections.new("Steel")
        for o in self.steel:
            coll.objects.link(o)
        self.box = []
        for p, t, w, h, e in (((2.2, -1.1, 2.5), (0.2, 0.24, 1.3), 0.8, 0.5, 9.0), ((-1.4, -1.6, 2.0), (0.3, 0.24, 1.3), 0.7, 0.6, 9.0)):
            a = studio.area("Metal", p, t, w, e, (1.0, 0.96, 0.90), size_y=h, collection=col)
            a.visible_camera = False
            a.light_linking.receiver_collection = coll
            self.box.append(a)
        # one more looks down the slit behind the television while it is hung: the hooks and the rail get a lit side
        self.slit = studio.area("Slit", (1.45, 0.216, 1.50), (0.15, 0.225, 1.40), 0.05, 0, (1.0, 0.95, 0.88), size_y=0.16, spread=120, collection=col)
        self.slit.visible_camera = False
        deep = bpy.data.collections.new("Slit")
        for o in (*self.steel, bpy.data.objects["FRAME"], bpy.data.objects["WALL_TV"]):
            deep.objects.link(o)
        self.slit.light_linking.receiver_collection = deep
        # and the wall beside them is lifted out of black, as a white card held next to the lens would do
        self.card = studio.area("Card", (1.75, -0.35, 1.55), (0.62, 0.24, 1.40), 0.5, 0, (1.0, 0.93, 0.84), size_y=0.5, spread=140, collection=col)
        self.card.visible_camera = self.card.visible_glossy = False
        only = bpy.data.collections.new("Card")
        only.objects.link(bpy.data.objects["WALL_TV"])
        self.card.light_linking.receiver_collection = only
        w = bpy.data.worlds.new("Sky")
        w.use_nodes = True
        self.sc.world = w
        self.bg = w.node_tree.nodes["Background"]

    # -------------------------------------------------- where everything is at frame f
    @staticmethod
    def off(name, f):
        """Offset from home in mm (and turns in degrees) of a moving part."""
        if name.startswith("LAG"):
            return LAG_TRAVEL * (1 - R[name].share(f)), R[name].left(f)
        if name == "TV":
            return Vector((0, -R["tv_fly"].left(f) - R["tv_in"].left(f), R["tv_hook"].left(f)))
        if name in ("LO", "HI"):
            k = name.lower()
            return Vector((0, -R[k + "_fly"].left(f) - R[k + "_in"].left(f), 0))
        if name in ("vase", "books"):
            return Vector((0, -R[name + "_fly"].left(f), R[name + "_down"].left(f)))
        raise KeyError(name)

    @staticmethod
    def dusk(f):
        e = lambda a, b: C.span(f, a, b)                                                       # noqa: E731
        return dict(sun=1 - e(364, 404), sky=1 - 0.70 * e(366, 408), lamp=e(379, 385), tv=e(397, 409), hall=1 - 0.66 * e(366, 396), warm=e(364, 400))

    def pose(self, f):
        """Writes the pose; returns the (object, data path) pairs that change over the film."""
        out = []
        for n in ("LAG4", "LAG2"):
            way, deg = self.off(n, f)
            for i, o in enumerate(self.lag[n]):
                o.location = (0, 0, way * MM)
                o.rotation_euler = (0, 0, math.radians(deg) if i == 0 else 0)                 # seen from the room it turns clockwise: a right-hand thread
                out += [(o, "location"), (o, "rotation_euler")]
        self.tv.location = self.off("TV", f) * MM
        out.append((self.tv, "location"))
        for n, o in self.shelf.items():
            o.location = (Vector((SX, WY - SD / 2, SZ[n] - ST / 2)) + self.off(n, f)) * MM
            out.append((o, "location"))
        self.vase.location = (Vector((1640, 130, SZ["LO"])) + self.off("vase", f)) * MM
        self.books.location = (Vector((1255, 128, SZ["HI"])) + self.off("books", f)) * MM
        for o in (self.vase, self.books):                                                      # they wait out of the picture; before that the lens passes over the place
            o.hide_render = f < 172
        out += [(o, p) for o in (self.vase, self.books) for p in ("location", "hide_render")]
        d = R["drawer"].left(f)
        for k, o in self.panels.items():
            if spec.PANELS[k].group == "drawer_hi":
                o.location = (0, -d * MM, 0)
                out.append((o, "location"))
        for n, o in self.hw.items():                                                           # the middle member of a slide goes half the way
            if n.endswith("_mid") and o.get("drawer") == "hi":
                o.location = o.matrix_parent_inverse.to_3x3().inverted() @ Vector((0, -d / 2 * MM, 0))
                out.append((o, "location"))
        p = spec.PANELS["DOOR_L"]
        t, px, py = -math.radians(R["door"].left(f)), -p.size[0] / 2, -p.size[1] / 2
        o = self.panels["DOOR_L"]
        o.location = Vector((px - (px * math.cos(t) - py * math.sin(t)), py - (px * math.sin(t) + py * math.cos(t)), 0)) * MM
        o.rotation_euler = (0, 0, t)
        out += [(o, "location"), (o, "rotation_euler")]
        self.tree.location = self.tree_home + Vector((0, 0.020 * f / END, 0.004 * math.sin(f / 60)))
        out.append((self.tree, "location"))
        # light
        q = self.dusk(f)
        s = self.sun.data
        s.energy, s.color = 1e-4 + 7.5 * q["sun"] ** 1.3, Vector((1.0, 0.76, 0.50)).lerp(Vector((1.0, 0.45, 0.22)), q["warm"])
        self.win.data.energy = 58.0 * q["sky"]
        self.back.data.energy = 42.0 * (0.03 + 0.97 * q["hall"])
        self.bulb.data.energy = 1e-4 + 62.0 * q["lamp"]
        for a in self.box:
            a.data.energy = 9.0 * (0.12 + 0.88 * q["sky"])
        self.slit.data.energy = 1e-6 + 0.26 * C.span(f, 118, 138) * (1 - C.span(f, 159, 167))
        self.card.data.energy = 1e-6 + 2.2 * C.span(f, 118, 138) * (1 - C.span(f, 159, 178))
        self.glass["on"], self.hall["on"] = 0.62 * float(q["tv"]), float(q["hall"])
        a, b = Vector((0.55, 0.74, 1.0)), Vector((0.10, 0.20, 0.55))
        self.bg.inputs[0].default_value = (*a.lerp(b, 1 - (q["sky"] - 0.30) / 0.70), 1)
        self.bg.inputs[1].default_value = 1.4 * q["sky"]
        out += [(s, "energy"), (s, "color"), (self.win.data, "energy"), (self.back.data, "energy"), (self.bulb.data, "energy"), *[(a_.data, "energy") for a_ in (*self.box, self.slit, self.card)],
                (self.glass, '["on"]'), (self.hall, '["on"]'), (self.bg.inputs[0], "default_value"), (self.bg.inputs[1], "default_value")]
        # camera
        c = PATH.at(f)
        pos, tgt = Vector(c["pos"]), Vector(c["target"])
        self.cam.location = pos
        self.cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler("XYZ", self.cam.rotation_euler)
        cd = self.cam.data
        k = TALL(f) if self.tall else 1.0
        cd.lens, cd.dof.focus_distance, cd.dof.aperture_fstop = c["lens"] / k, c["focus"], c["fstop"] / k      # the same opening in millimetres: the same blur
        out += [(self.cam, "location"), (self.cam, "rotation_euler"), (cd, "lens"), (cd.dof, "focus_distance"), (cd.dof, "aperture_fstop")]
        return out

    def bake(self):
        self.tree = self.H.tree
        self.hall = self.H.hall
        self.tree_home = self.tree.location.copy()
        for f in range(0, END + 1):
            for idb, path in self.pose(f):
                idb.keyframe_insert(path, frame=f)
        for act in bpy.data.actions:
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:
                                k.interpolation = "LINEAR"


def frames(s):
    if ":" in s:
        a, b, c = (int(v) for v in s.split(":"))
        return list(range(a, b, c))
    return [int(v) for v in s.split(",")]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out, fr = argv[:2]
    w, h, spp = (int(v) for v in argv[2:5]) if len(argv) > 4 and argv[2].isdigit() else (960, 540, 32)
    S = Scene(gpu="gpu" in argv, blur="noblur" not in argv, tall="tall" in argv)
    sc = S.sc
    if "blend" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out) + ".blend")
        return
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, spp
    if "grey" in argv:                                    # movement only
        m = bpy.data.materials.new("clay")
        sc.view_layers[0].material_override = m
    ext, tail = (".jpg", b"\xff\xd9") if "jpg" in argv else (".png", b"IEND\xaeB`\x82")
    if ext == ".jpg":
        sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 97
    os.makedirs(out, exist_ok=True)
    import time
    for f in frames(fr):
        p = os.path.join(out, f"{f:04d}{ext}")
        if "redo" not in argv and os.path.exists(p) and open(p, "rb").read().endswith(tail):
            continue
        t = time.time()
        sc.frame_set(f)
        part = p[:-4] + ".part" + ext
        sc.render.filepath = part
        bpy.ops.render.render(write_still=True)
        os.replace(part, p)
        print(f"[living] f{f} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
