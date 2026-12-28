"""Studio: render settings, backdrop, lights, cameras."""
from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

SAND = (0.922, 0.888, 0.823)     # #f6f2ea in linear light


def render_setup(scene, res=(1920, 1080), samples=128, gpu=True, transparent=True, pct=100):
    scene.render.engine = "CYCLES"
    cy = scene.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    cy.max_bounces = 8
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 6
    cy.transmission_bounces = 4
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.filter_width = 1.5
    if gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == kind]
                if devs:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    cy.device = "GPU"
                    break
            except Exception:
                continue
    r = scene.render
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = pct
    crop = os.environ.get("DD_CROP")              # look development: "x0,y0,x1,y1" as shares, y from the bottom
    r.use_border = r.use_crop_to_border = bool(crop)
    if crop:
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = (float(v) for v in crop.split(","))
    r.film_transparent = transparent
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "IMAGE"             # a take with its shutter in the compositor leaves it on layers
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if transparent else "RGB"
    r.image_settings.color_depth = "8"
    vs = scene.view_settings
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = vt
            break
        except Exception:
            continue
    mood = MOODS.get(scene.get("mood", ""), {})
    for look in (os.environ.get("DD_LOOK") or mood.get("look", "AgX - Medium High Contrast"),
                 "AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            vs.look = look
            break
        except Exception:
            continue
    vs.exposure = float(os.environ.get("DD_EV") or mood.get("exposure", 0.0))
    vs.gamma = 1.0
    scene.display_settings.display_device = "sRGB"


def world(scene, color=SAND, strength=0.35):
    w = bpy.data.worlds.new("Studio")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1.0)
    bg.inputs[1].default_value = strength
    scene.world = w
    return w


def area(name, loc, target, size, power, color=(1.0, 0.97, 0.93), size_y=None, spread=180.0,
         collection=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE" if size_y else "SQUARE"
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.energy = power
    ld.color = color
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def spot(name, loc, target, power, cone=60.0, blend=1.0, radius=0.25, color=(1.0, 0.97, 0.93), collection=None):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = power
    ld.color = color
    ld.spot_size = math.radians(cone)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def unlink_from(light, objects, name="unlit"):
    """Light linking: the light skips these objects (both as light and as a reflection in them)."""
    coll = bpy.data.collections.new(name + "_" + light.name)
    for ob in objects:
        coll.objects.link(ob)
    light.light_linking.receiver_collection = coll
    for co in coll.collection_objects:
        co.light_linking.link_state = "EXCLUDE"
    return coll


def floor(size=30.0, catcher=True, color=SAND, collection=None, mirror=1.0, rough=0.7, rough_var=0.0,
          spec=0.5):
    """The ground. catcher=True: only its shadow is rendered (the page colour goes in later).
    mirror < 1 darkens what finished surfaces see of it: a sunlit sand floor mirrored in satin
    walnut lays a grey veil over the wood, and a photographer would lay black cloth there."""
    me = bpy.data.meshes.new("floor")
    s = size / 2
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("Floor", me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    m = bpy.data.materials.new("floor")
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if mirror != 1.0:
        lp = t.nodes.new("ShaderNodeLightPath")
        mix = t.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*color, 1.0)
        mix.inputs[7].default_value = (*[c * mirror for c in color], 1.0)
        t.links.new(lp.outputs["Is Glossy Ray"], mix.inputs[0])
        t.links.new(mix.outputs[2], b.inputs["Base Color"])
    if rough_var > 0:
        tc = t.nodes.new("ShaderNodeTexCoord")
        nz = t.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.6
        nz.inputs["Detail"].default_value = 6.0
        mr = t.nodes.new("ShaderNodeMapRange")
        mr.inputs[1].default_value, mr.inputs[2].default_value = 0.3, 0.7
        mr.inputs[3].default_value, mr.inputs[4].default_value = rough - rough_var, rough + rough_var
        t.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        t.links.new(nz.outputs[0], mr.inputs[0])
        t.links.new(mr.outputs[0], b.inputs["Roughness"])
    me.materials.append(m)
    ob.is_shadow_catcher = catcher
    return ob


def camera(name, loc, target, lens=70.0, fstop=None, focus=None, sensor=36.0, collection=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.clip_start = 0.005
    cd.clip_end = 200.0
    ob = bpy.data.objects.new(name, cd)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.aperture_blades = 9
        cd.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length
    return ob


def three_point(center=(0, 0, 0.4), scale=1.0, collection=None):
    """Soft product lighting: big overhead key, long side strips, low front fill."""
    cx, cy, cz = center
    s = scale
    lights = [
        area("Key", (cx - 1.6 * s, cy - 1.4 * s, cz + 2.6 * s), center, 2.6 * s, 950 * s * s,
             collection=collection),
        area("Top", (cx + 0.2 * s, cy + 0.3 * s, cz + 3.0 * s), center, 3.2 * s, 520 * s * s,
             collection=collection),
        area("RimR", (cx + 2.9 * s, cy + 1.2 * s, cz + 1.1 * s), center, 0.5 * s, 520 * s * s,
             size_y=2.8 * s, color=(1.0, 0.95, 0.9), collection=collection),
        area("Fill", (cx + 0.9 * s, cy - 3.0 * s, cz + 0.5 * s), center, 2.4 * s, 170 * s * s,
             color=(0.96, 0.98, 1.0), collection=collection),
    ]
    return lights


def rig_hero(center=(0.0, 0.0, 0.35), scale=1.0, gain=1.0, sheen=10.0, collection=None):
    """The film's lighting. A huge overhead softbox, set a little behind the piece, puts a
    soft sheen on the top that fades toward the viewer; a key from the front left gives the
    fronts their colour; a narrow strip from the back right draws the edges; a weak cool fill
    keeps the shadow side open. gain = 1 puts an 18 % grey card on the front at about 0.18."""
    cx, cy, cz = center
    s = scale
    g = gain * s * s
    return {
        "Overhead": area("Overhead", (cx, cy + 1.1 * s, cz + 3.0 * s), (cx, cy + 0.25 * s, cz), 5.0 * s,
                         150 * g, size_y=3.0 * s, color=(1.0, 0.985, 0.96), collection=collection),
        "Key": area("Key", (cx - 2.9 * s, cy - 3.3 * s, cz + 1.9 * s), center, 3.0 * s, 150 * g,
                    size_y=2.2 * s, color=(1.0, 0.96, 0.91), collection=collection),
        "Rim": area("Rim", (cx + 3.4 * s, cy + 2.3 * s, cz + 1.3 * s), center, 0.45 * s, 105 * g,
                    size_y=3.0 * s, color=(1.0, 0.93, 0.84), collection=collection),
        "Fill": area("Fill", (cx + 2.6 * s, cy - 3.2 * s, cz + 0.5 * s), center, 3.0 * s, 9 * g,
                     size_y=1.6 * s, color=(0.92, 0.96, 1.0), collection=collection),
        "Sheen": sheen_card((cx - 2.2 * s, cy + 3.6 * s, cz + 0.62 * s), (cx, cy, cz), 6.0 * s, 1.5 * s,
                            sheen * g, collection=collection),
    }


# ---------------------------------------------------------------- moods
# One film, two rooms. Every light is (position, target, width, height, watts, colour, flags) in
# metres around a piece that stands on the origin with its front toward -Y. Flags: "g" = seen by
# glossy rays only (a reflection card), "d" = diffuse only (light without a hot spot).
WARM, DAY, COOL = (1.0, 0.93, 0.84), (1.0, 0.975, 0.945), (0.90, 0.95, 1.0)
MOODS = {
    # Daylight studio on the page colour. Three faces, three tones: the top carries the sheen of
    # the back box, the front is the key side, the right side falls away and is drawn by the rim.
    "studio": dict(
        world=((0.9, 0.9, 0.9), 0.012), transparent=True,
        floor=dict(catcher=True, mirror=0.22),
        look="AgX - Medium High Contrast", exposure=0.0,
        lights={
            "Key": ((-3.7, -3.3, 2.7), (-0.15, -0.21, 0.32), 1.5, 1.1, 560.0, DAY, ""),
            # the back box lights at full strength and mirrors at half, warm: seen at a low angle
            # a lacquered top is half a mirror, and a white box in it turns walnut into grey laminate
            "Back": ((0.3, 2.3, 3.2), (0.0, -0.05, 0.55), 4.6, 1.8, 270.0, DAY, "d"),
            "BackGloss": ((0.3, 2.3, 3.2), (0.0, -0.05, 0.55), 4.6, 1.8, 135.0, WARM, "g"),
            # These two never reach the floor: three lamps throw three shadows, and a piece with three
            # overlapping edges round it floats. The floor keeps the key's shadow and the soft one from above.
            "Rim": ((3.9, 2.5, 1.35), (0.8, 0.0, 0.4), 0.34, 2.8, 150.0, WARM, "o"),
            "Fill": ((3.4, -3.9, 1.1), (0.0, -0.2, 0.3), 3.2, 2.0, 26.0, COOL, "do"),
            "Sheen": ((-1.6, 4.6, 0.80), (0.0, 0.0, 0.55), 6.5, 0.45, 4.5, WARM, "g"),
        }),
    # Dark stage: a black room and a dark satin floor. The piece stands in a pool of light and is
    # mirrored softly under itself; the lamps that draw the wood never show in the floor.
    "stage": dict(
        world=((0.9, 0.9, 0.9), 0.0), transparent=False,
        floor=dict(catcher=False, color=(0.030, 0.028, 0.026), rough=0.30, spec=0.5),
        look="AgX - Medium High Contrast", exposure=0.0,
        pool=dict(pos=(-0.25, -0.55, 4.6), target=(0.0, -0.10, 0.0), power=520.0, cone=58.0, blend=1.0,
                  radius=0.35, color=WARM),
        lights={
            "Key": ((-3.7, -3.3, 2.7), (-0.15, -0.21, 0.32), 1.8, 1.3, 470.0, WARM, "o"),
            "Back": ((0.3, 2.6, 3.0), (0.0, -0.05, 0.55), 4.6, 1.2, 300.0, DAY, "do"),
            "BackGloss": ((0.3, 2.6, 3.0), (0.0, -0.05, 0.55), 4.6, 1.2, 150.0, WARM, "go"),
            "Rim": ((3.9, 2.5, 1.35), (0.8, 0.0, 0.4), 0.30, 2.8, 160.0, WARM, "o"),
            "Fill": ((3.4, -3.9, 1.1), (0.0, -0.2, 0.3), 3.2, 2.0, 7.0, COOL, "do"),
            "Sheen": ((-1.6, 4.6, 0.80), (0.0, 0.0, 0.55), 6.5, 0.40, 3.5, WARM, "go"),
            # a white card on the floor in front: the fronts and the brass see it, nothing else does
            "Bounce": ((-0.9, -1.55, 0.04), (0.1, -0.21, 0.36), 2.6, 0.7, 14.0, WARM, "go"),
        }),
}


def rig(mood, collection=None, floor_ob=None):
    """Flags: g = seen only in reflections, d = lights but is not reflected, o = objects only
    (the floor neither receives the light nor mirrors the lamp)."""
    out = {}
    for name, (pos, target, w, h, watts, color, flags) in MOODS[mood]["lights"].items():
        ob = area(name, pos, target, w, watts, size_y=h, color=color, collection=collection)
        if "g" in flags:
            ob.visible_diffuse = False
            ob.visible_camera = False
        if "d" in flags:
            ob.visible_glossy = False
        if "o" in flags and floor_ob is not None:
            unlink_from(ob, [floor_ob])
        out[name] = ob
    pool = MOODS[mood].get("pool")
    if pool:
        out["Pool"] = spot("Pool", pool["pos"], pool["target"], pool["power"], collection=collection,
                           **{k: v for k, v in pool.items() if k not in ("pos", "target", "power")})
    return out


def apply_mood(scene, mood, collection=None):
    M = MOODS[mood]
    world(scene, color=M["world"][0], strength=M["world"][1])
    fl = floor(collection=collection, **M["floor"])
    lights = rig(mood, collection=collection, floor_ob=fl)
    scene["mood"] = mood
    return lights


def sheen_card(loc, target, width, height, power, collection=None):
    """A long soft card low behind the piece. It lights nothing: only finished surfaces see it,
    as a reflection. That reflection is the satin sheen that lies on the top at a low angle."""
    ob = area("Sheen", loc, target, width, power, size_y=height, color=(1.0, 0.97, 0.93), collection=collection)
    ob.visible_diffuse = False
    ob.visible_camera = False
    return ob


def grey_card(loc, size=0.12, normal=(0, 0, 1), collection=None):
    me = bpy.data.meshes.new("grey")
    h = size / 2
    me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("GreyCard", me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    m = bpy.data.materials.new("grey18")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.18, 0.18, 0.18, 1.0)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    me.materials.append(m)
    ob.location = loc
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized()).to_euler()
    return ob


def measure(path, box):
    """Mean linear RGB of a rendered EXR inside box = (x0, y0, x1, y1) in 0..1 image coordinates
    (origin bottom left)."""
    import numpy as np
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    x0, y0, x1, y1 = box
    crop = px[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w), :3]
    bpy.data.images.remove(img)
    return crop.reshape(-1, 3).mean(axis=0)


def aim(az, el, lens, objects, margin=0.08, aspect=16 / 9, sensor=36.0, shift=(0.0, 0.0)):
    """Camera position and target that frame `objects` from azimuth az (degrees, 0 = straight
    from the front, positive = from the right) and elevation el. shift moves the subject in
    the frame by a fraction of the frame width / height (to leave room for a headline)."""
    import math as _m
    a, e = _m.radians(az), _m.radians(el)
    back = Vector((_m.sin(a) * _m.cos(e), -_m.cos(a) * _m.cos(e), _m.sin(e)))     # from target to camera
    right = Vector((_m.cos(a), _m.sin(a), 0.0))
    up = back.cross(right)
    pts = []
    for ob in objects:
        if ob.type == "MESH":
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    us = [p.dot(right) for p in pts]
    vs = [p.dot(up) for p in pts]
    ws = [p.dot(back) for p in pts]
    cu, cv, cw = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2, (max(ws) + min(ws)) / 2
    half_w, half_h = (max(us) - min(us)) / 2, (max(vs) - min(vs)) / 2
    th = _m.atan(sensor / 2 / lens)
    tv = _m.atan(sensor / 2 / aspect / lens)
    d = max(half_w / _m.tan(th), half_h / _m.tan(tv)) * (1 + margin) + (max(ws) - cw)
    fw = 2 * d * _m.tan(th)
    fh = 2 * d * _m.tan(tv)
    target = right * (cu - shift[0] * fw) + up * (cv - shift[1] * fh) + back * cw
    return tuple(target + back * d), tuple(target), d
