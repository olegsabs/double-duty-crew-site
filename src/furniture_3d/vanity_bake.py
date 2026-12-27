"""The live model of the vanity desk: bakes the room's light into textures and writes the parts.
python3 vanity_bake.py <out> [scale] [groups]

"case" is all that never moves, baked shut; "inside" the cabinets' insides and the moving parts, baked open; "front" the
moving parts baked shut; "glow" what the mirror's light alone adds to the case (it shares the case's unwrapping)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vanity_scene as vanity
import bpy
import numpy as np
from mathutils import Matrix

RANGE = 2.0
OUT = sys.argv[1]
K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
S = vanity.Vanity(blur=False)
sc, D = bpy.context.scene, bpy.data
sc.frame_set(0)
SKY = S.bg.inputs[1].default_value
GONE = ("TREE", "HALL")                                  # light helpers: not part of the model


def pick(*names):
    return [o for o in D.objects if o.type == "MESH" and any(o.name == n or (n.endswith("*") and o.name.startswith(n[:-1])) for n in names)]


GROUPS = dict(                                           # objects, size, samples, state, size of the light's picture
    floor=(pick("FLOOR_G", "RUG"), 2048, 96, "shut", 2),
    shell=(pick("WALL_*", "CEIL", "SKIRT", "DOORTRIM", "WINDOW", "CURTAIN*", "CURTROD", "HALL_W", "HALL_F", "HALL_C", "HALL_SK"), 2048, 96, "shut", 2),
    things=(pick("CHEST*", "ART", "LAMP*", "PLANT", "HALL_CHEST*", "HALL_ART", "HALL_LAMP*"), 1024, 128, "shut", 1),
    case=(pick("CASE*"), 2048, 128, "shut", 2),
    inside=(pick("INNER*", "MOVE_*"), 2048, 128, "open", 1),
    front=(pick("MOVE_*"), 2048, 128, "shut", 1),
)
KEEP = {"FLOOR_G": lambda n: n.z > 0.9, "WALL_TV": lambda n: n.y < -0.9, "WALL_R": lambda n: n.x < -0.9, "CEIL": lambda n: n.z < -0.9, "WALL_L": lambda n: n.x > -0.5, "WALL_B": lambda n: n.y > -0.5, "HALL_F": lambda n: n.z > 0.9, "HALL_C": lambda n: n.z < -0.9}


def pose(state):
    for k, obs in S.leaf.items():
        for o in obs:
            if k in "LR":
                o.rotation_euler = (0, 0, np.radians((-1 if k == "L" else 1) * vanity.SWING) if state == "open" else 0)
            else:
                o.location.y = o["home"] - (vanity.PULL[k] * vanity.DEEP * 0.001 if state == "open" else 0)
    S.strip["on"] = 0.0
    bpy.context.view_layer.update()


for o in list(D.objects):                                # the keys would put the doors back
    o.animation_data_clear()
    if o.type == "MESH" and o.name.split(".")[0] in ("LAMP", "HALL_LAMP", "LAMP_RIM", "HALL_LAMP_RIM", "LAMP_SH", "HALL_LAMP_SH"):
        o.modifiers.new("d", "DECIMATE").ratio = 0.12 if o.name in ("LAMP", "HALL_LAMP") else 0.4
bpy.ops.object.select_all(action="DESELECT")
allm = [o for o in D.objects if o.type == "MESH" and o.name not in GONE]
for o in allm:
    o.select_set(True)
bpy.context.view_layer.objects.active = allm[0]
bpy.ops.object.make_single_user(object=True, obdata=True)
bpy.ops.object.convert(target="MESH")
import bmesh
for o in allm:
    if o.name in KEEP:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not KEEP[o.name](f.normal)], context="FACES")
        bm.to_mesh(o.data)
        bm.free()

sc.cycles.use_denoising = False
sc.render.bake.margin = 6
sc.render.bake.use_clear = True
for g, (obs, size, spp, state, less) in GROUPS.items():
    size = int(size * K)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
        uv = o.data.uv_layers.new(name=g)
        o.data.uv_layers.active = uv
        uv.active_render = True
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0, scale_to_bounds=False, correct_aspect=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=8 / size, margin_method="FRACTION", rotate=True, rotate_method="CARDINAL", shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    if only and g not in only:
        continue
    pose(state)
    split = g != "things"                                # light and colour apart: the light is smooth, so its noise can be wiped off
    for part, n_spp, kind, passes in ([("_light", spp, "DIFFUSE", {"DIRECT", "INDIRECT"}), ("_col", 4, "DIFFUSE", {"COLOR"}), ("_mask", 1, "DIFFUSE", {"COLOR"})] + ([("_glow", spp, "DIFFUSE", {"DIRECT", "INDIRECT"})] if g == "case" else []) if split
                                      else [("", spp, "COMBINED", {"DIRECT", "INDIRECT", "DIFFUSE", "GLOSSY", "TRANSMISSION", "EMIT"})]):
        px = size // less if part in ("_light", "_mask", "_glow") else size    # smooth light has no fine drawing: half the size, a quarter of the time
        img = D.images.new(g + part, px, px, float_buffer=True, is_data=True)
        for m in D.materials:
            if m.node_tree:
                n = m.node_tree.nodes.get("BAKE") or m.node_tree.nodes.new("ShaderNodeTexImage")
                n.name, n.image = "BAKE", img
                m.node_tree.nodes.active = n
        sc.render.bake.margin = 0 if part == "_mask" else 6
        sc.cycles.samples = n_spp if K == 1 else max(8, int(n_spp * K))
        if part == "_glow":                              # the mirror's light alone
            for o in D.objects:
                if o.type == "LIGHT":
                    o.hide_render = True
            S.bg.inputs[1].default_value, S.H.hall["on"], S.strip["on"] = 0.0, 0.0, 1.0
            S.H.hall.hide_render = True
            bpy.context.view_layer.update()
        bpy.ops.object.bake(type=kind, pass_filter=passes)
        if part == "_glow":
            for o in D.objects:
                if o.type == "LIGHT":
                    o.hide_render = False
            S.H.hall.hide_render, S.H.hall["on"], S.strip["on"] = False, 1.0, 0.0
            S.bg.inputs[1].default_value = SKY
        a = np.empty(px * px * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        np.save(os.path.join(OUT, g + part + ".npy"), a.reshape(px, px, 4)[::-1, :, :3].astype(np.float16))
        print("[bake]", g + part, px, len(obs), flush=True)
pose("shut")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT, "baked.blend")))
