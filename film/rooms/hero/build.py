"""Build the DD-01 console in Blender from spec.py.

Result: an Empty "DD01" with every panel as a child, and every piece of hardware as a child
of the panel it is fixed to. All objects sit at identity (location 0, rotation 0) when the
console is assembled: the assembled placement lives in matrix_parent_inverse. So the animation
only ever writes "how far away from home is this part", which keeps every curve readable:

    panel.location        = offset from the assembled position, in the console's own axes
    hardware.location.z   = distance out of its hole or seat, along the insertion axis
    hardware.rotation.z   = spin around that axis (a screw being driven, a cam being locked)
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import choreo
import geo
import hardware
import materials
import spec
from geo import MM

ROOT = "DD01"


# ---------------------------------------------------------------- panels
WRAPPED = ("TOP", "SIDE_L", "SIDE_R")     # one leaf of veneer folded over the carcass


def panel_material(p):
    thin = min(range(3), key=lambda i: p.size[i])
    if p.mat == "walnut":
        if thin == 1:
            return "walnut_front"
        if p.key not in WRAPPED:
            return ("walnut_in_z", "", "walnut_in_x")[thin]
        side = "walnut_side_l" if p.lo[0] + p.size[0] / 2 < 0 else "walnut_side_r"
        return (side, "", "walnut_x")[thin]
    if p.mat == "back":
        return "walnut_back"
    return ("birch_x", "birch_y", "birch_z")[thin]


def _hole_cutter(h, centre):
    r = h.dia / 2
    c = 0.0 if h.kind in ("pilot",) else min(0.15, r * 0.05)     # a drill leaves a crisp edge, barely broken
    seg = 20 if r < 2 else 28 if r < 3 else 36 if r < 5 else 56 if r < 10 else 72 if r < 20 else 112
    prof = [(0, -0.8), (r + c, -0.8)]
    if h.csk:                                       # a 45 degree seat for a flat head, a hair wider than the head
        rs = h.csk / 2 + 0.05
        prof = [(0, -0.8), (rs, -0.8), (rs, 0.3), (r, 0.3 + rs - r)]
    elif c > 0:
        prof += [(r + c, 0.0), (r, c)]
    prof += [(r, h.depth), (0, h.depth)]
    bm = geo.lathe(prof, segments=seg)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(h.dirn).normalized()).to_matrix().to_4x4()
    pos = Vector(h.pos) - Vector(centre)
    geo.transform(bm, Matrix.Translation(pos) @ rot)
    geo.set_mat(bm, 1)
    return geo.temp_object(bm, "hole")


def build_panel(p, collection):
    size = p.size
    bm = geo.rounded_box(size, radius=p.round, segments=3)
    geo.set_mat(bm, 0)
    cutters = [_hole_cutter(h, p.centre) for h in p.holes]
    for c in p.cuts:
        b = geo.box([c.lo[i] - p.centre[i] for i in range(3)], [c.hi[i] - p.centre[i] for i in range(3)])
        geo.set_mat(b, 1)
        cutters.append(geo.temp_object(b, "cut"))
    if cutters:
        target = geo.temp_object(bm, "panel")
        bm = geo.boolean_diff(target, cutters, slots=2)
    me = geo.finish(bm, p.key, smooth_angle=38)
    me.materials.append(materials.get(panel_material(p)))
    me.materials.append(materials.get("core"))
    ob = bpy.data.objects.new(p.key, me)
    collection.objects.link(ob)
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 100
    c = Vector(p.centre) * MM
    ob["grain_offset"] = (c.x, c.y, c.z)
    # how the board is built, for the wood its holes lay bare (materials.bored)
    thin = min(range(3), key=lambda i: size[i])
    ob["thin"] = tuple(float(i == thin) for i in range(3))
    birch = p.mat not in ("walnut", "back")
    ob["board"] = (size[thin] * 0.5 * MM, 0.0 if birch else materials.CORE_SKIN, 1.0 if birch else materials.CORE_GAIN)
    ob["mark"] = p.mark
    ob["group"] = p.group
    ob["kind"] = "panel"
    return ob


# ---------------------------------------------------------------- hardware
def _mesh_for(part):
    k, pr = part.kind, part.params
    if k == "screw":
        return hardware.get("screw", size=pr["size"], head=pr["head"])
    if k == "mscrew":
        return hardware.get("mscrew", length=float(pr.get("length", 25.0)))
    if k == "hinge":
        return hardware.get("hinge", reach=float(pr["plate_y"] - spec.Y_FRONT_IN))
    if k == "leg_plate":
        local = geo.orient(part.into, part.xdir).inverted() @ Vector(pr["axis"])
        return hardware.get("leg_plate", axis=tuple(round(v, 5) for v in local))
    return hardware.get(k)


def _attach(ob, parent, world):
    """Parent ob so that it sits at `world` (metres) with identity loc/rot/scale."""
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted() @ world
    ob.location = (0, 0, 0)
    ob.rotation_euler = (0, 0, 0)


def _seat(part):
    pos = Vector(part.pos) - Vector(part.into) * float(part.params.get("lift", 0.0))
    m = geo.orient(part.into, part.xdir)
    if part.kind in ("cam", "cap"):
        # home is the locked cam: the open position (mouth to the bolt) is CAM_LOCK_DEG back
        m = m @ Matrix.Rotation(-math.radians(choreo.CAM_LOCK_DEG), 4, "Z")
    m.translation = pos * MM
    return m


def _new_hw(name, mesh_mats, collection, part, kind=None):
    me, mats = mesh_mats
    if not me.materials:
        for mn in mats:
            me.materials.append(materials.get(mn))
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    ob["kind"] = kind or part.kind
    ob["step"] = part.step
    ob["joint"] = part.joint
    ob["order"] = part.order
    return ob


# film frames over which metal begins to mirror the face of the base: the blade of the first joint leaves the
# picture (282) and its cap comes in (280) and down (290)
BASE_UNSEEN = (278, 290)


def build(scene=None, tools=()):
    """tools: choreo.Tool records (driver blades). They are built like hardware and live in the
    hardware collection, so a lamp made for the metal lights them too; ob["kind"] tells them apart."""
    scene = scene or bpy.context.scene
    col_root = geo.collection(ROOT, scene.collection)
    col_pan = geo.collection("DD01 Panels", col_root)
    col_hw = geo.collection("DD01 Hardware", col_root)

    root = bpy.data.objects.new(ROOT, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.2
    col_root.objects.link(root)

    panels = {}
    for key, p in spec.PANELS.items():
        ob = build_panel(p, col_pan)
        panels[key] = ob
    bpy.context.view_layer.update()
    for key, ob in panels.items():
        _attach(ob, root, Matrix.Translation(Vector(spec.PANELS[key].centre) * MM))
    bpy.context.view_layer.update()

    hw = {}
    for part in spec.PARTS:
        host = panels[part.host]
        world = _seat(part)
        if part.kind == "slide":
            sname = "L" if part.params["side"] < 0 else "R"
            box_side = panels[f"BOXSIDE_{sname}_{part.params['drawer'].upper()}"]
            for member, parent in (("outer", host), ("mid", host), ("inner", box_side)):
                ob = _new_hw(f"{part.key}_{member}", hardware.get(f"slide_{member}"), col_hw, part,
                             kind=f"slide_{member}")
                ob["drawer"] = part.params["drawer"]
                ob.visible_glossy = False
                _attach(ob, parent, world)
                hw[ob.name] = ob
            continue
        ob = _new_hw(part.key, _mesh_for(part), col_hw, part)
        if part.kind == "screw":
            ob["size"] = part.params["size"]
        if part.kind in ("bolt", "hinge_plate", "pull", "pin") or (part.kind == "screw" and part.step == "hinge"):
            # A bright bolt standing square on a lacquered face mirrors in it as a pale smear that
            # reads as dirt. The lacquer keeps its sheen and its contact shadow; it loses that image.
            # The same for the hinge plates, their screws, the shelf pins, the pulls and the drawer slides (above).
            ob.visible_glossy = False
        _attach(ob, host, world)
        hw[ob.name] = ob
        if part.params.get("runner"):
            # the screws that hold the drawer member to its box would mirror alone: the slide does not
            ob.visible_glossy = False
    for t in tools:
        m = geo.orient(t.into, t.xdir)
        if t.like in ("cam", "cap"):
            m = m @ Matrix.Rotation(-math.radians(choreo.CAM_LOCK_DEG), 4, "Z")
        m.translation = Vector(t.pos) * MM
        me, mats = hardware.get(t.kind)
        if not me.materials:
            for mn in mats:
                me.materials.append(materials.get(mn))
        ob = bpy.data.objects.new(t.key, me)
        col_hw.objects.link(ob)
        ob["kind"] = t.kind
        ob["tool"] = True
        _attach(ob, panels[t.host], m)
        hw[ob.name] = ob
    if tools:
        # The film opens on a driver blade standing on the base, and black steel in the middle of walnut mirrors
        # walnut and nothing else: it turns into brown bakelite. So no metal shows the face of the base while the
        # blade works. The cap that comes next is brass because it mirrors that very face: the image comes back
        # while the blade leaves the picture and the cap comes down, and the second take finds it there.
        a, b = BASE_UNSEEN
        slot = panels["BOTTOM"].data.materials
        slot[0] = materials.out_of_mirror(slot[0], f"1 - min(max((frame - {a}) / {b - a}, 0), 1)")
    bpy.context.view_layer.update()
    return root, panels, hw


def stats():
    tris = 0
    for me in bpy.data.meshes:
        me.calc_loop_triangles()
        users = sum(1 for o in bpy.data.objects if o.data == me)
        tris += len(me.loop_triangles) * users
    return dict(objects=len(bpy.data.objects), meshes=len(bpy.data.meshes), triangles=tris)
