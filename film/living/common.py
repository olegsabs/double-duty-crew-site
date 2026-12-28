"""What the later service scenes share: easing, key tracks, a camera on a track, the plant, the ground and the sky."""
import math
import random

import bpy
from mathutils import Vector

import geo
import materials
from takes import pchip

MM = 0.001


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def span(f, a, b):
    return ease((f - a) / (b - a))


class Track:
    """Keys (frame, x, y, z, rx, ry, rz) in mm and degrees; stops where a value repeats, never overshoots."""

    def __init__(self, keys):
        fs = [float(k[0]) for k in keys]
        self.ch = [pchip(fs, [float(k[i]) for k in keys]) for i in range(1, len(keys[0]))]
        self.a, self.b = fs[0], fs[-1]

    def __call__(self, f):
        f = min(self.b, max(self.a, f))
        return [c(f) for c in self.ch]


def cam_track(keys, shift=-0.17):
    """keys: frame, look-at mm, azimuth (+ from the right), elevation, width there mm, lens[, shift]"""
    return Track([(k[0], *k[1], k[2], k[3], math.log(k[4]), k[5], k[6] if len(k) > 6 else shift) for k in keys])


def aim(cam, track, f):
    x, y, z, az, el, lw, lens, shift = track(f)
    d = math.exp(lw) * lens / 36.0
    a, e = math.radians(az), math.radians(el)
    t = Vector((x, y, z))
    pos = (t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d) * MM
    cam.location = pos
    cam.rotation_euler = (t * MM - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.shift_x = lens, shift


def plant(H, s=1.0, seed=5, name="PLANT"):
    rnd = random.Random(seed)
    m = [(geo.lathe([(0, 0), (130 * s, 0), (175 * s, 330 * s), (160 * s, 330 * s), (150 * s, 290 * s), (0, 290 * s)], 48), 0)]
    for i in range(17):
        a, L, up = i * 2.4 + rnd.random() * 0.4, (620 + 420 * rnd.random()) * s, 0.9 + 0.35 * rnd.random()
        bm, pr = geo.bmesh.new(), []
        for k in range(10):
            u = k / 9
            r, z = L * 0.62 * u ** 1.25, L * up * (u - 0.42 * u ** 3) + 280 * s
            w = 62 * s * math.sin(math.pi * min(1, u * 0.96 + 0.03)) ** 0.8 * (0.35 + 0.65 * min(1, u * 2.2)) + 2
            c, si = math.cos(a), math.sin(a)
            pr.append([bm.verts.new((r * c - si * w * e, r * si + c * w * e, z + abs(e) * w * 0.25)) for e in (-1, 0, 1)])
        for p, q in zip(pr, pr[1:]):
            for e in range(2):
                bm.faces.new([p[e], q[e], q[e + 1], p[e + 1]])
        m.append((bm, 1))
    return H.ob(name, m, ["stone", "leaf"])


def ground(cx, cy, rx, ry):
    """The floor under the model; fades into the sky, so there is no horizon."""
    m, g, b = materials._new("ground")
    x, y, _z = g.sep(g.add("ShaderNodeNewGeometry").outputs["Position"])
    x, y = g.math("DIVIDE", g.math("SUBTRACT", x, cx), rx), g.math("DIVIDE", g.math("SUBTRACT", y, cy), ry)
    d = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", x, x), g.math("MULTIPLY", y, y)))
    g.set(b, "Base Color", (0.30, 0.275, 0.24, 1.0))
    g.set(b, "Roughness", 0.55)
    t = m.node_tree
    out = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
    mix = g.add("ShaderNodeMixShader")
    t.links.new(g.maprange(d, 0.50, 1.0, 0.0, 1.0, smooth=True), mix.inputs[0])
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    return m


def sky(sc):
    """Studio backdrop; the returned node's value takes it from day (0) to dusk (1)."""
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    sc.world = w
    t = w.node_tree
    g = materials.G(t)
    _x, _y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Generated"])
    eve = g.add("ShaderNodeValue")
    eve.outputs[0].default_value = 0.0
    v = g.maprange(z, -0.02, 0.30, 0.0, 1.0, smooth=True)
    day = g.mix(v, (0.44, 0.40, 0.34, 1.0), (0.24, 0.25, 0.25, 1.0))
    dusk = g.mix(v, (0.036, 0.036, 0.042, 1.0), (0.008, 0.018, 0.026, 1.0))
    t.links.new(g.mix(eve.outputs[0], day, dusk), t.nodes["Background"].inputs[0])
    return eve.outputs[0]
