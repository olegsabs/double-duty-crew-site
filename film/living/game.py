"""The picture on the teenager's screen: a flying game over snowy ridges at sundown, rendered, not drawn.
python3 game.py <out.png>     our own picture, no real game in it"""
import math
import sys

import bpy
from mathutils import Vector, noise
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
N, SX, SY = 700, 60.0, 80.0


def height(x, y):
    v = noise.ridged_multi_fractal(Vector((x * 0.075, y * 0.075, 3.7)), 0.95, 2.1, 9, 1.0, 2.0)
    valley = min(1.0, abs(x + 3.0 * math.sin(y * 0.09)) / 9.0)
    return v * 2.6 * (0.22 + 0.78 * valley ** 1.3) - 1.0


me = bpy.data.meshes.new("land")
vs = [(-SX / 2 + SX * i / N, SY * j / N, 0) for j in range(N + 1) for i in range(N + 1)]
vs = [(x, y, height(x, y)) for x, y, _ in vs]
me.from_pydata(vs, [], [(a, a + 1, a + N + 2, a + N + 1) for j in range(N) for a in range(j * (N + 1), j * (N + 1) + N)])
me.shade_smooth()
land = bpy.data.objects.new("land", me)
sc.collection.objects.link(land)


def stuff(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


m, t, b = stuff("rock")
L = t.links.new
geo, sep, pos, sp, nz = (t.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeTexNoise"))
nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.0, 10
L(geo.outputs["Normal"], sep.inputs[0])
L(pos.outputs["Position"], sp.inputs[0])
L(pos.outputs["Position"], nz.inputs["Vector"])


def math_(op, a, c):
    n = t.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, c)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L(v, n.inputs[i])
    return n.outputs[0]


snow = math_("ADD", math_("MULTIPLY", sep.outputs[2], 4.6), math_("ADD", math_("MULTIPLY", sp.outputs[2], 0.38), math_("MULTIPLY", nz.outputs[0], 1.6)))
r = t.nodes.new("ShaderNodeValToRGB")
r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.70, 0.74
r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.055, 0.045, 0.042, 1), (0.80, 0.82, 0.86, 1)
L(math_("DIVIDE", snow, 7.0), r.inputs[0])
L(r.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.8
me.materials.append(m)

m, t, b = stuff("lake")
b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.012, 0.045, 0.060, 1), 0.06
wm = bpy.data.meshes.new("lake")
wm.from_pydata([(-SX, -5, -0.42), (SX, -5, -0.42), (SX, SY, -0.42), (-SX, SY, -0.42)], [], [(0, 1, 2, 3)])
wm.materials.append(m)
sc.collection.objects.link(bpy.data.objects.new("lake", wm))

# haze
m = bpy.data.materials.new("air")
m.use_nodes = True
t = m.node_tree
t.nodes.remove(t.nodes["Principled BSDF"])
v = t.nodes.new("ShaderNodeVolumePrincipled")
v.inputs["Density"].default_value, v.inputs["Color"].default_value, v.inputs["Anisotropy"].default_value = 0.0032, (0.85, 0.88, 1.0, 1), 0.55
t.links.new(v.outputs[0], t.nodes["Material Output"].inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SY / 2, 5))
bpy.context.object.scale = (SX * 2, SY * 1.2, 16)
bpy.context.object.data.materials.append(m)

w = bpy.data.worlds.new("sky")
w.use_nodes = True
sc.world = w
t = w.node_tree
tc, s2, rp = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
t.links.new(tc.outputs["Generated"], s2.inputs[0])
t.links.new(s2.outputs[2], rp.inputs[0])
t.links.new(rp.outputs[0], t.nodes["Background"].inputs[0])
e = rp.color_ramp.elements
e[0].position, e[0].color = 0.0, (1.0, 0.42, 0.16, 1)
e[1].position, e[1].color = 0.55, (0.035, 0.09, 0.26, 1)
q = e.new(0.10)
q.color = (0.86, 0.42, 0.30, 1)
q = e.new(0.24)
q.color = (0.26, 0.26, 0.42, 1)
t.nodes["Background"].inputs[1].default_value = 0.9
ld = bpy.data.lights.new("sun", "SUN")
ld.energy, ld.angle, ld.color = 6.0, math.radians(1.0), (1.0, 0.58, 0.30)
o = bpy.data.objects.new("sun", ld)
o.rotation_euler = Vector((0.72, -0.62, -0.20)).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(o)
cd = bpy.data.cameras.new("c")
cd.lens = 26
cam = bpy.data.objects.new("c", cd)
sc.collection.objects.link(cam)
cam.location = (0.5, 6.0, 3.3)
cam.rotation_euler = (Vector((-0.6, 30, 0.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.rotate_axis("Z", math.radians(7))
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.volume_bounces = 48, True, 1
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.look = "AgX - High Contrast"
sc.view_settings.exposure = 0.0
sc.render.filepath = out
bpy.ops.render.render(write_still=True)

# what a game lays over it: thin marks, no words
im = Image.open(out).convert("RGB")
S = 2
hud = Image.new("L", (1280 * S, 720 * S), 0)
d = ImageDraw.Draw(hud)
ln = lambda *p, wd=2: d.line([v * S for v in p], fill=215, width=wd * S)                       # noqa: E731
cx, cy = 640, 345
d.ellipse([(cx - 20) * S, (cy - 20) * S, (cx + 20) * S, (cy + 20) * S], outline=215, width=2 * S)
ln(cx - 46, cy, cx - 20, cy), ln(cx + 20, cy, cx + 46, cy), ln(cx, cy - 34, cx, cy - 20)
for i in range(-4, 5):
    k = 26 if i % 2 == 0 else 14
    ln(250 - k, cy + i * 34, 250, cy + i * 34), ln(1030, cy + i * 34, 1030 + k, cy + i * 34)
ln(250, cy - 140, 250, cy + 140), ln(1030, cy - 140, 1030, cy + 140)
d.polygon([v * S for v in (258, cy - 22, 272, cy - 30, 272, cy - 14)], fill=230)
d.polygon([v * S for v in (1022, cy + 40, 1008, cy + 32, 1008, cy + 48)], fill=230)
d.ellipse([1090 * S, 540 * S, 1230 * S, 680 * S], outline=200, width=3 * S)
d.polygon([v * S for v in (1160, 596, 1170, 622, 1160, 616, 1150, 622)], fill=230)
hud = hud.resize((1280, 720), Image.LANCZOS)
glow = hud.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.5))
im = Image.composite(Image.new("RGB", im.size, (210, 240, 235)), im, Image.eval(hud, lambda v: v))
im = Image.composite(Image.new("RGB", im.size, (190, 235, 230)), im, glow.point(lambda v: v // 2))
im.save(out)
