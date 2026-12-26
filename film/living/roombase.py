"""What the other rooms' films share with the living room's: walls, a real window with the sun in it, the lit hall behind
the lens, daylight that ends, the camera, the keys, the command line.

Millimetres; x right, y into the wall (its face is y = 0 here), z up. A room is a class made from Base: it gives its
sizes, builds its things in build(), and says in pose_parts(f) where each moving one is."""
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import living as LV                       # sets the search paths and the shared stuffs
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

import corner as C
import geo
import house
import materials
import planb
import studio
import takes
import tvmodel as T
from house import bx, cyl

MM = 0.001
room = LV.room
rotz = lambda d: Matrix.Rotation(math.radians(d), 4, "Z")                    # noqa: E731
at = lambda *p: Matrix.Translation(Vector(p) * MM)                           # noqa: E731


def opal(name):
    """Opal glass: white in daylight, with a clear skin; the object's "on" lights it from inside."""
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    g.set(b, "Base Color", (0.80, 0.78, 0.74, 1))
    g.set(b, "Roughness", 0.45)
    g.set(b, "Coat Weight", 1.0)
    g.set(b, "Coat Roughness", 0.04)
    g.set(b, "Emission Color", (1.0, 0.60, 0.28, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, 18.0))
    materials._made[name] = m


def text(s, size):
    """Printed letters as a flat mesh in x, y (millimetres), middle at 0."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = s, size, "CENTER", "CENTER"
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.objects.remove(o)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=2)
    return bm


def over(keys, up):
    """The same camera move, its middle keys lifted: the lens goes over things, not through them."""
    for k in keys[1:-1]:
        x, y, z = k["at"][1]
        k["at"] = room(x, y, z + up)
    return keys


def framed(H, name, M, w, h, ix, iy, frame="oak", seed=0.0):
    """A picture: a frame, a mat with a window, the painting set back. ix, iy: the window's share of the size."""
    d, f = 30.0, 22.0
    fr = [(bx(a, b, 2.5), 0) for a, b in (((-w / 2, -d, h / 2 - f), (w / 2, 0, h / 2)), ((-w / 2, -d, -h / 2), (w / 2, 0, -h / 2 + f)), ((-w / 2, -d + 0.4, -h / 2 + f - 1), (-w / 2 + f, 0, h / 2 - f + 1)), ((w / 2 - f, -d + 0.4, -h / 2 + f - 1), (w / 2, 0, h / 2 - f + 1)))]
    iw, ih = w * ix / 2, h * iy / 2
    mat = [(geo.box(a, b), 1) for a, b in (((-w / 2 + 4, -18, ih), (w / 2 - 4, -14, h / 2 - 4)), ((-w / 2 + 4, -18, -h / 2 + 4), (w / 2 - 4, -14, -ih)), ((-w / 2 + 4, -18, -ih), (-iw, -14, ih)), ((iw, -18, -ih), (w / 2 - 4, -14, ih)))]
    o = H.put(name, fr + mat + [(geo.box((-iw - 3, -14, -ih - 3), (iw + 3, -11, ih + 3)), 2)], [frame, "paper", "art"], M)
    o["seed"] = seed                      # another number, another painting
    return o


def clay_foot():
    """A thrown clay foot: the same waist and belly, but one curve, not a chain of cones."""
    P = [(62, 4), (78, 40), (84, 88), (74, 132), (46, 166), (22, 186), (14, 200), (14, 236)]
    r, z = (takes.pchip(list(range(len(P))), [p[i] for p in P]) for i in (0, 1))
    n = 12 * (len(P) - 1)
    return geo.lathe([(0, 0), (58, 0), (60.6, 1.2)] + [(float(r(i / 12)), float(z(i / 12))) for i in range(n + 1)] + [(0, 236)], 160)


def table_lamp(H, name, x, y, z, body):
    """A clay foot and a linen shade; returns the bulb (its power is the room's to set)."""
    H.ob(name, [(clay_foot(), 0), (cyl(0, 0, 230, 262, 9), 1)], [body, "brassy"], (x, y, z), smooth=60)
    H.ob(name + "_SH", [(geo.lathe([(150, 236), (116, 420), (114.6, 420), (148.6, 236)], 128, closed=True), 0)], ["lshade"], (x, y, z), smooth=60)
    H.ob(name + "_RIM", [(geo.lathe([(148, 234.5), (151.3, 234.5), (151.3, 238.5), (148, 238.5)], 128, closed=True), 0), (geo.lathe([(114, 417.5), (117.3, 417.5), (117.3, 421.5), (114, 421.5)], 128, closed=True), 0)], ["linenc"], (x, y, z), smooth=40)
    return H.lamp((x, y, z + 320), 0.0, 28, (1.0, 0.60, 0.30))


def hall_room(H, cfg):
    """What a mirror sees through the back door: a real hall with a wall, a console, a picture and a lit lamp.
    The glowing panel stays for the light it gives, the mirrors look through it."""
    y0, (dx0, dx1, _), HT = cfg.YB - 130, cfg.DOOR, cfg.HT
    xm, yb, a, b = (dx0 + dx1) / 2, cfg.YB - 1750, dx0 - 1100, dx1 + 1100
    LV.linen_shade("lshade")
    H.hall.visible_glossy = False
    H.ob("HALL_W", [(geo.box((a, yb - 100, 0), (b, yb, HT)), 0), (geo.box((a - 100, yb, 0), (a, y0, HT)), 0), (geo.box((b, yb, 0), (b + 100, y0, HT)), 0)], ["plaster"], smooth=0)
    H.ob("HALL_F", [(geo.box((a, yb, -20), (b, cfg.YB - 800, 0)), 0)], ["planks"])
    H.ob("HALL_C", [(geo.box((a, yb, HT), (b, cfg.YB - 100, HT + 50)), 0)], ["ceilw"])
    H.ob("HALL_SK", [(bx((a, yb, 0), (b, yb + 15, 136), 4), 0)], ["trim"])
    drawers(H, "HALL_CHEST", at(xm, yb + 16, 0) @ rotz(180), 1000, 380, 800, "walnut_x")
    framed(H, "HALL_ART", at(xm + 90, yb + 1, 1560) @ rotz(180), 520, 680, 0.74, 0.78, seed=4.1)
    lamp = table_lamp(H, "HALL_LAMP", xm - 280, yb + 200, 800, "linenc")
    lamp.data.energy = 14.0
    top = studio.area("HallTop", (xm * MM, (yb + 800) * MM, (HT - 60) * MM), (xm * MM, (yb + 500) * MM, 0), 1.2, 16, (1.0, 0.86, 0.68), size_y=0.8, spread=170, collection=cfg.col)
    top.visible_camera = top.visible_glossy = False


def swing(keys, xs):
    """The same camera move, but its middle keys look at these x (millimetres): the picture is never a bare wall."""
    for k, x in zip(keys[1:-1], xs):
        k["at"] = ("WORLD", (x * MM, *k["at"][1][1:]))
    return keys


def drawers(H, name, M, w, d, h, body, foot=140.0, nx=2, ny=2):
    """A chest standing on brass legs: carcass, fronts with a shadow gap, bar pulls."""
    b = [(bx((-w / 2, -d, foot), (w / 2, 0, h), 6, 4), 0)]
    W, Z = (w - 32) / nx, (h - foot - 32) / ny
    for i in range(nx):
        for j in range(ny):
            x0, z0 = -w / 2 + 16 + i * W + 2, foot + 16 + j * Z + 2
            b.append((bx((x0, -d - 14, z0), (x0 + W - 4, -d + 4, z0 + Z - 4), 2.5, 3), 0))
            xm, zm = x0 + W / 2 - 2, z0 + Z / 2 - 2
            r = min(70.0, W * 0.22)
            b.append((C.tube([(xm - r, -d - 36, zm), (xm + r, -d - 36, zm)], 5), 1))
            for s in (-1, 1):
                q = geo.cylinder(4, 0, 26, 24)
                geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
                b.append((T._moved(q, (xm + s * (r - 18), -d - 12, zm)), 1))
    o = H.put(name, b, [body, "brassy"], M)
    H.put(name + "_LEGS", [(cyl(a * (w / 2 - 50), -d / 2 + c * (d / 2 - 50), 0, foot + 3, 10, 16), 0) for a in (-1, 1) for c in (-1, 1)], ["brassy"], M)
    return o


class Shell(house.House):
    def __init__(self, sc, cfg):
        self.cfg = cfg
        super().__init__(sc)

    def put(self, name, bms, mats, M, smooth=35.0):
        o = self.ob(name, bms, mats, (0, 0, 0), smooth)
        o.matrix_world = M
        return o

    def shell(self):
        O, c = self.ob, self.cfg
        XL, XR, YB, HT, SUN = c.XL, c.XR, c.YB, c.HT, c.SUN
        LV.plaster("plaster", c.WALL)
        C.brushed("trim", (0.66, 0.635, 0.58), 0.34)
        C.leafy("leaf")
        for n in materials._made["leaf"].node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.52
                n.inputs["Specular IOR Level"].default_value = 0.35
        LV.woven("linenc", (0.52, 0.46, 0.36), (0.66, 0.60, 0.49), 1300.0)
        LV.hall("hall")
        LV.pages("pages")
        materials.simple("brassy", (0.66, 0.44, 0.19), 0.30, metallic=1.0, rough_var=0.0)
        w = 130.0
        O("WALL_TV", [(geo.box((XL - w, 0, 0), (XR + w, w, HT)), 0)], ["plaster"])
        y0, y1, z0, z1 = c.WIN
        O("WALL_L", [(geo.box(*q), 0) for q in (((XL - w, YB, 0), (XL, y0, HT)), ((XL - w, y1, 0), (XL, 0, HT)), ((XL - w, y0, 0), (XL, y1, z0)), ((XL - w, y0, z1), (XL, y1, HT)))], ["plaster"], smooth=0)
        O("WALL_R", [(geo.box((XR, YB, 0), (XR + w, 0, HT)), 0)], ["plaster"])
        dx0, dx1, dh = c.DOOR
        O("WALL_B", [(geo.box(*q), 0) for q in (((XL, YB - w, 0), (dx0, YB, HT)), ((dx1, YB - w, 0), (XR, YB, HT)), ((dx0, YB - w, dh), (dx1, YB, HT)))], ["plaster"], smooth=0)
        cs = 85.0
        O("DOORTRIM", [(bx((dx0 - cs, YB, 0), (dx0, YB + 18, dh + cs), 4), 0), (bx((dx1, YB, 0), (dx1 + cs, YB + 18, dh + cs), 4), 0), (bx((dx0 - 1, YB + 0.5, dh), (dx1 + 1, YB + 17, dh + cs - 1), 4), 0)], ["trim"])
        self.hall = O("HALL", [(geo.box((dx0 - 500, YB - 700, 0), (dx1 + 500, YB - 690, HT)), 0)], ["hall"])
        self.hall["on"] = 1.0
        O("CEIL", [(geo.box((XL - w, YB - w, HT), (XR + w, w, HT + 100)), 0)], ["ceilw"])
        O("FLOOR_G", [(geo.box((XL - w, YB - 800, -20), (XR + w, w, 0)), 0)], ["planks"])
        sk = [(bx((XL, -15, 0), (XR, 0, 120), 2), 0), (bx((XL, -11, 112), (XR, 0, 140), 5, 3), 0), (bx((XL, -26, 0), (XR, -10, 18), 7, 3), 0)]
        for x0, x1 in ((XL, XL + 15), (XR - 15, XR)):
            sk.append((bx((x0, YB, 0), (x1, -15.5, 136), 4, 3), 0))
        O("SKIRT", sk, ["trim"])
        b, fr = [], 52.0                                                     # the window: two sashes' worth of small panes, a stool, casing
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
        b += [(bx((XL, y0 - cs, z0 - 20), (XL + 18, y0, z1 + cs), 4), 0), (bx((XL, y1, z0 - 20), (XL + 18, y1 + cs, z1 + cs), 4), 0), (bx((XL + 0.5, y0 - 2, z1), (XL + 17, y1 + 2, z1 + cs - 1), 4), 0),
              (bx((XL - 40, y0 - cs - 20, z0 - 34), (XL + 60, y1 + cs + 20, z0 - 4), 7, 3), 0)]
        O("WINDOW", b, ["trim"])
        for i, y in enumerate((y0 - 180, y1 + 180)):
            o = O(f"CURTAIN{i}", [(house.curtain(340, 2420, 8, 40), 0)], ["linenc"], smooth=80)
            o.matrix_world = at(XL + 110, y, 2450) @ rotz(90)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        O("CURTROD", [(C.tube([(XL + 110, y0 - 420, 2465), (XL + 110, y1 + 420, 2465)], 12), 0)], ["brassy"])
        rnd, bm = random.Random(11), bmesh.new()                             # a tree outside, between the sun and the window
        blobs = [(rnd.uniform(y0 - 100, y1 + 100), rnd.uniform(z0, z1), rnd.uniform(130, 330)) for _ in range(9)]
        for _ in range(1500):
            by, bz, r = blobs[rnd.randrange(len(blobs))]
            p = Vector((XL, by + rnd.gauss(0, r * 0.55), bz + rnd.gauss(0, r * 0.5))) - SUN * rnd.uniform(1500, 3000)
            L, W = rnd.uniform(45, 85), rnd.uniform(14, 26)
            mt = Matrix.Translation(p) @ Euler([rnd.uniform(0, 6.28) for _ in range(3)]).to_matrix().to_4x4()
            bm.faces.new([bm.verts.new(mt @ Vector(q)) for q in ((-L, 0, 0), (-L * 0.3, -W, 4), (L * 0.4, -W * 0.8, 4), (L, 0, 0), (L * 0.4, W * 0.8, 4), (-L * 0.3, W, 4))])
        m = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        T._moved(bm, -m)
        self.tree = O("TREE", [(bm, 0)], ["leaf"], m, smooth=60)
        self.tree.modifiers.clear()


class Base:
    NAME = "room"
    XL, XR, YB, HT = -2000.0, 2000.0, -5200.0, 2700.0
    WIN = (-1900.0, -700.0, 650.0, 2250.0)
    DOOR = (180.0, 1080.0, 2080.0)
    SUN = Vector((0.90, 0.40, -0.17)).normalized()
    SUNCOLOR = (1.0, 0.76, 0.50)
    WALL = (0.52, 0.475, 0.41)
    END, KEYS, TALL = 0, [], ([0, 1], [0.5, 0.5])
    TALL_SIDE = ([0, 1], [0.0, 0.0])       # upright: the picture slid sideways, in shares of its width (+ shows more on the right)
    SUNSET = (0, 40)                       # first and last frame of the sun's going

    def __init__(self, gpu=False, blur=True, tall=False):
        self.tall = tall
        bpy.ops.wm.read_factory_settings(use_empty=True)
        materials._made.clear()
        self.sc = sc = bpy.context.scene
        sc["mood"] = "stage"
        sc.render.fps = 24
        self.path = takes.Path(dict(glide=True, keys=self.KEYS), {})
        self.share, self.side = takes.pchip(*self.TALL), takes.pchip(*self.TALL_SIDE)
        self.H = Shell(sc, self)
        self.col = self.H.col
        self.build()
        self.daylight()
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
        cy.sample_clamp_indirect = 40.0                                       # light through a lampshade counts as indirect: clamped low, the shade goes grey and gets a seam
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = float(os.environ.get("DD_EV") or 0.45)
        sc.render.use_motion_blur, sc.render.motion_blur_shutter = blur, 0.5
        sc.render.use_persistent_data = True
        sc.frame_start, sc.frame_end = 0, self.END
        self.bake()

    # ---- a room gives these
    def build(self):
        raise NotImplementedError

    def lights(self):
        pass

    def pose_parts(self, f):
        """Writes the pose of the moving parts and the room's own lamps; returns their (object, path) pairs."""
        return []

    # ---- light
    def daylight(self):
        col, (y0, y1, z0, z1) = self.col, self.WIN
        ld = bpy.data.lights.new("Sun", "SUN")
        ld.angle = math.radians(0.9)
        self.sun = bpy.data.objects.new("Sun", ld)
        col.objects.link(self.sun)
        self.sun.rotation_euler = self.SUN.to_track_quat("-Z", "Y").to_euler()
        self.win = studio.area("Win", ((self.XL - 20) * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM), (0, -1.0, 1.0), (z1 - z0) * MM, 1, (0.72, 0.86, 1.0), size_y=(y1 - y0) * MM, spread=165, collection=col)
        self.back = studio.area("Return", (0.6, (self.YB + 300) * MM, 2.0), (0.2, 0.0, 1.0), 3.4, 1, (1.0, 0.93, 0.84), size_y=1.6, spread=150, collection=col)
        for a in (self.win, self.back):
            a.visible_camera = a.visible_glossy = False
        w = bpy.data.worlds.new("Sky")
        w.use_nodes = True
        self.sc.world = w
        self.bg = w.node_tree.nodes["Background"]

    def only(self, light, objects, name):
        """The light falls on these things and on nothing else."""
        coll = bpy.data.collections.new(name)
        for o in objects:
            coll.objects.link(o)
        light.light_linking.receiver_collection = coll

    def dusk(self, f):
        a, b = self.SUNSET
        e = lambda p, q: C.span(f, a + (b - a) * p, a + (b - a) * q)          # noqa: E731
        return dict(sun=1 - e(0, 1), sky=1 - 0.70 * e(0.05, 1.10), hall=1 - 0.66 * e(0.05, 0.80), warm=e(0, 0.9))

    WINLIGHT, BACKLIGHT, SUNLIGHT = 58.0, 42.0, 7.5

    def pose(self, f):
        out = self.pose_parts(f)
        H = self.H
        H.tree.location = self.tree_home + Vector((0, 0.020 * f / self.END, 0.004 * math.sin(f / 60)))
        q = self.dusk(f)
        s = self.sun.data
        s.energy, s.color = 1e-4 + self.SUNLIGHT * q["sun"] ** 1.3, Vector(self.SUNCOLOR).lerp(Vector((1.0, 0.45, 0.22)), q["warm"])
        self.win.data.energy = self.WINLIGHT * q["sky"]
        self.back.data.energy = self.BACKLIGHT * (0.03 + 0.97 * q["hall"])
        H.hall["on"] = float(q["hall"])
        a, b = Vector((0.55, 0.74, 1.0)), Vector((0.17, 0.25, 0.46))
        self.bg.inputs[0].default_value = (*a.lerp(b, 1 - (q["sky"] - 0.30) / 0.70), 1)
        self.bg.inputs[1].default_value = 1.4 * q["sky"]
        out += [(H.tree, "location"), (s, "energy"), (s, "color"), (self.win.data, "energy"), (self.back.data, "energy"), (H.hall, '["on"]'), (self.bg.inputs[0], "default_value"), (self.bg.inputs[1], "default_value")]
        c = self.path.at(f)
        pos, tgt = Vector(c["pos"]), Vector(c["target"])
        self.cam.location = pos
        self.cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler("XYZ", self.cam.rotation_euler)
        cd = self.cam.data
        k = self.share(f) if self.tall else 1.0
        cd.lens, cd.dof.focus_distance, cd.dof.aperture_fstop = c["lens"] / k, c["focus"], c["fstop"] / k
        cd.shift_x = float(self.side(f)) if self.tall else 0.0
        out += [(cd, "shift_x"), (self.cam, "location"), (self.cam, "rotation_euler"), (cd, "lens"), (cd.dof, "focus_distance"), (cd.dof, "aperture_fstop")]
        return out

    def bake(self):
        self.tree_home = self.H.tree.location.copy()
        for f in range(0, self.END + 1):
            for idb, path in self.pose(f):
                idb.keyframe_insert(path, frame=f)
        for act in bpy.data.actions:
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:
                                k.interpolation = "LINEAR"


def main(cls):
    """python3 <room>.py <out> <frames a:b:step | commas> [w h spp] [gpu] [redo] [jpg] [noblur] [tall] [grey] [blend]"""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out, fr = argv[:2]
    w, h, spp = (int(v) for v in argv[2:5]) if len(argv) > 4 and argv[2].isdigit() else (960, 540, 32)
    t = time.time()
    S = cls(gpu="gpu" in argv, blur="noblur" not in argv, tall="tall" in argv)
    print(f"[{cls.NAME}] built {time.time() - t:.1f}s", flush=True)
    sc = S.sc
    if "blend" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out) + ".blend")
        return
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, spp
    if "grey" in argv:
        sc.view_layers[0].material_override = bpy.data.materials.new("clay")
    ext, tail = (".jpg", b"\xff\xd9") if "jpg" in argv else (".png", b"IEND\xaeB`\x82")
    if ext == ".jpg":
        sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 97
    os.makedirs(out, exist_ok=True)
    for f in LV.frames(fr):
        p = os.path.join(out, f"{f:04d}{ext}")
        if "redo" not in argv and os.path.exists(p) and open(p, "rb").read().endswith(tail):
            continue
        t = time.time()
        sc.frame_set(f)
        part = p[:-4] + ".part" + ext
        sc.render.filepath = part
        bpy.ops.render.render(write_still=True)
        os.replace(part, p)
        print(f"[{cls.NAME}] f{f} {time.time() - t:.1f}s", flush=True)
