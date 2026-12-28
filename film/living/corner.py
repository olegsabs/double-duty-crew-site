"""Small repairs, the film: a hole, a sagging door and a tired bath joint in one corner of a home, put right one by one.
python3 scene.py <out> <frames a:b:step | commas | @plan.json> [w h spp] [gpu] [redo] [jpg]"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DD = os.environ.get("DD_SRC") or os.path.join(HERE, "..", "..", "dd")
TV = os.environ.get("TV_SRC") or os.path.join(HERE, "..")
HOME = os.environ.get("HOME_SRC") or os.path.join(HERE, "..", "home")
os.environ.setdefault("DD_TEX", os.path.join(DD, "..", "tex"))
sys.path[:0] = [DD, HERE, TV]
sys.path.append(HOME)
import bpy
from mathutils import Euler, Matrix, Vector

import geo
import house
import materials
import studio
import tvmodel as T
from common import MM, Track, aim, cam_track, ground, plant, sky, span
from house import House, bx, cyl

END = 540
B = dict(detail=(0, 76), precise=(76, 166), hidden=(166, 238), two=(238, 320), numbers=(320, 396), price=(396, 456), done=(456, 540))
XL, XR, DP, HT, WT = -5600.0, 1700.0, 2300.0, 3700.0, 120.0      # no wall ends inside the picture: a room, not a set
HX, HZ = -1050.0, 1180.0                        # the hole
DX0, DX1, DH = -400.0, 450.0, 2090.0            # the door opening
TX0, TY0, TZ = 940.0, -1900.0, 560.0            # the bath: its left side, near end, rim
WALL = (0.40, 0.355, 0.295)
house.PAL.update(chalk=((0.62, 0.60, 0.56), 0.95), mud1=((0.50, 0.485, 0.45), 0.9), mud2=((0.58, 0.565, 0.53), 0.9), mud3=((0.66, 0.65, 0.62), 0.9),
                 torn=((0.33, 0.24, 0.15), 0.95), gyp=((0.60, 0.58, 0.54), 0.95), dark=((0.012, 0.011, 0.010), 0.9), enamel=((0.70, 0.69, 0.66), 0.12), grit=((0.10, 0.045, 0.025), 1.0),
                 foam=((0.03, 0.10, 0.10), 0.8), nap=((0.60, 0.53, 0.42), 1.0), rubber=((0.02, 0.02, 0.022), 0.5), bead=((0.78, 0.77, 0.74), 0.25), grime=((0.07, 0.055, 0.035), 0.9),
                 tubew=((0.70, 0.70, 0.68), 0.4), red=((0.45, 0.06, 0.025), 0.4), towel=((0.52, 0.10, 0.045), 1.0), towel2=((0.70, 0.64, 0.54), 1.0), wick=((0.02, 0.02, 0.02), 0.9), wax=((0.78, 0.72, 0.62), 0.45), pot=((0.55, 0.50, 0.43), 0.55))

CAM = cam_track([
    (0, (HX, 0, HZ), -30, 4, 520, 70),
    (60, (HX, 0, HZ), -22, 5, 470, 70),
    (110, (HX, 0, HZ), 18, 7, 620, 70),
    (160, (HX, 0, HZ), 26, 6, 660, 70),
    (200, (HX + 20, 0, HZ - 20), 6, 3, 1250, 60),
    (232, (HX + 60, 0, HZ), -4, 3, 1500, 60),
    (262, (0, 0, 1960), -12, -5, 1150, 55),
    (302, (-20, 0, 1950), -5, -4, 1080, 55),
    (346, (1640, -330, 590), -38, 32, 900, 50),
    (386, (1640, -1250, 590), -42, 30, 1000, 50),
    (418, (150, -200, 1080), -14, 5, 2900, 45),
    (450, (250, -100, 1060), -8, 4, 2400, 45),
    (520, (-60, -900, 1120), -7, 7, 6100, 50, -0.13),
    (540, (-60, -900, 1120), -5, 7, 6000, 50, -0.13)])


def tiles(name):
    """Hand-made glazed tiles: each has its own tone and tilts its own way, the glaze is wavy, the grout is matt."""
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    s = 0.10
    u, v = g.math("DIVIDE", y, s), g.math("DIVIDE", z, s)
    cell = g.comb(g.math("FLOOR", u), g.math("FLOOR", v), 0.0)
    wn = g.add("ShaderNodeTexWhiteNoise", {"noise_dimensions": "2D"}, Vector=cell)
    n = wn.outputs["Value"]
    r1, r2, _r3 = g.sep(wn.outputs["Color"])
    fu, fv = g.math("SUBTRACT", g.math("FRACT", u), 0.5), g.math("SUBTRACT", g.math("FRACT", v), 0.5)
    e = g.math("MAXIMUM", g.math("ABSOLUTE", fu), g.math("ABSOLUTE", fv))
    gr = g.maprange(e, 0.478, 0.488, 0.0, 1.0)
    cloud = g.noise(g.comb(g.math("MULTIPLY", y, 1.0), z, g.math("MULTIPLY", n, 7.0)), 28.0, 3.0, 0.6)
    glaze = g.mix(n, (0.018, 0.085, 0.082, 1), (0.065, 0.20, 0.185, 1))
    g.set(b, "Base Color", g.mix(gr, g.mix(g.maprange(cloud, 0.35, 0.75, 0.0, 0.55), glaze, (0.13, 0.29, 0.26, 1)), (0.42, 0.40, 0.36, 1)))
    g.set(b, "Roughness", g.mix(gr, (0.07, 0.07, 0.07, 1), (0.9, 0.9, 0.9, 1)))
    tilt = g.math("ADD", g.math("MULTIPLY", fu, g.math("SUBTRACT", r1, 0.5)), g.math("MULTIPLY", fv, g.math("SUBTRACT", r2, 0.5)))
    wave = g.math("MULTIPLY", g.noise(g.comb(y, z, 0.0), 22.0, 2.0, 0.5), 0.30)
    h = g.math("SUBTRACT", g.math("ADD", tilt, wave), g.maprange(e, 0.45, 0.49, 0.0, 0.8))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.6, Distance=0.0022, Height=h).outputs[0])
    materials._made[name] = m


def roller(g, b):
    """What a roller leaves on a wall: a fine nap, the same under the old paint and the new."""
    x, y, z = g.sep(g.add("ShaderNodeNewGeometry").outputs["Position"])
    at = g.comb(x, y, z)
    n = g.math("ADD", g.noise(at, 420.0, 3.0, 0.55), g.math("MULTIPLY", g.noise(at, 55.0, 2.0, 0.5), 0.5))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.45, Distance=0.00035, Height=n).outputs[0])
    return g.maprange(g.noise(at, 1.7, 3.0, 0.55), 0.3, 0.7, 0.0, 1.0)


def wall(name):
    m, g, b = materials._new(name)
    k = roller(g, b)
    g.set(b, "Base Color", g.mix(k, (*[c * 0.95 for c in WALL], 1), (*[c * 1.04 for c in WALL], 1)))
    g.set(b, "Roughness", 0.75)
    materials._made[name] = m


def wet(name):
    """The wall's own paint: darker and shinier while wet, the wall itself once the object's "dry" is 1."""
    m, g, b = materials._new(name)
    k = roller(g, b)
    d = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "dry"}).outputs["Fac"]
    done = g.mix(k, (*[c * 0.95 for c in WALL], 1), (*[c * 1.04 for c in WALL], 1))
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    lay = g.maprange(g.noise(g.comb(g.math("MULTIPLY", x, 26.0), 0.0, g.math("MULTIPLY", z, 2.2)), 1.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)      # thicker and thinner as the roller lays it
    g.set(b, "Base Color", g.mix(d, g.mix(lay, (*[c * 0.66 for c in WALL], 1), (*[c * 0.80 for c in WALL], 1)), done))
    g.set(b, "Roughness", g.maprange(d, 0.0, 1.0, 0.28, 0.75))
    def ragged(k, a, b, amp):
        return g.math("MULTIPLY", g.math("SUBTRACT", g.noise(g.comb(g.math("MULTIPLY", x, a), k, g.math("MULTIPLY", z, b)), 1.0, 5.0, 0.7), 0.5), amp)
    nap = g.noise(g.comb(x, 0.0, z), 330.0, 3.0, 0.7)
    side = g.math("ADD", g.math("ABSOLUTE", x), ragged(1.0, 60.0, 16.0, 0.044))
    top = g.math("ADD", z, ragged(2.0, 22.0, 5.0, 0.085))
    foot = g.math("ADD", z, ragged(3.0, 26.0, 5.0, 0.070))
    full = g.math("MULTIPLY", g.maprange(side, 0.158, 0.186, 1.0, 0.0), g.math("MULTIPLY", g.maprange(top, -0.050, -0.014, 1.0, 0.0), g.maprange(foot, -0.452, -0.425, 0.0, 1.0)))
    spot = g.maprange(g.math("SUBTRACT", full, g.maprange(nap, 0.30, 0.70, 0.0, 1.0)), -0.06, 0.06, 0.0, 1.0)
    g.set(b, "Alpha", g.math("MULTIPLY", spot, g.maprange(d, 0.25, 1.0, 1.0, 0.0)))      # it dries into the whole wall behind it, outline and all; dry at its sides: the nap touches only the high spots
    materials._made[name] = m


def brushed(name, col, rough):
    """Satin paint laid on with a brush: faint strokes along Z."""
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    n = g.noise(g.comb(g.math("MULTIPLY", x, 260.0), g.math("MULTIPLY", y, 260.0), g.math("MULTIPLY", z, 5.0)), 1.0, 3.0, 0.55)
    g.set(b, "Base Color", (*col, 1))
    g.set(b, "Roughness", g.maprange(n, 0.3, 0.7, rough - 0.05, rough + 0.06))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.35, Distance=0.0002, Height=n).outputs[0])
    materials._made[name] = m


def filler(name, col, seed, edge):
    """Joint compound off a wide knife: long flat strokes across, small ridges, thin enough at the rim for the wall to show through."""
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    warp = g.noise(g.comb(x, z, seed), 9.0, 2.0, 0.5)
    band = g.noise(g.comb(g.math("MULTIPLY", x, 5.0), g.math("ADD", g.math("MULTIPLY", z, 95.0), g.math("MULTIPLY", warp, 2.0)), seed), 1.0, 3.0, 0.6)
    grain = g.noise(g.comb(x, z, seed), 900.0, 2.0, 0.6)
    g.set(b, "Base Color", g.mix(g.maprange(band, 0.3, 0.7, 0.0, 1.0), (*[c * 0.90 for c in col], 1), (*[min(1, c * 1.05) for c in col], 1)))
    g.set(b, "Roughness", g.maprange(band, 0.3, 0.7, 0.62, 0.88))
    h = g.math("ADD", band, g.math("MULTIPLY", grain, 0.08))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.55, Distance=0.0011, Height=h).outputs[0])
    r = g.math("SQRT", g.math("ADD", g.math("POWER", g.math("DIVIDE", x, edge * 1.12), 2.0), g.math("POWER", g.math("DIVIDE", z, edge), 2.0)))
    ragged = g.math("ADD", r, g.math("MULTIPLY", g.math("SUBTRACT", g.noise(g.comb(g.math("MULTIPLY", x, 0.35), z, seed), 70.0, 4.0, 0.65), 0.5), 0.42))
    g.set(b, "Alpha", g.maprange(ragged, 0.86, 0.97, 1.0, 0.0, smooth=True))
    materials._made[name] = m


def gypsum(name):
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    n = g.noise(p, 260.0, 4.0, 0.7)
    g.set(b, "Base Color", g.mix(n, (0.44, 0.42, 0.38, 1), (0.74, 0.72, 0.68, 1)))
    g.set(b, "Roughness", 0.97)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=1.0, Distance=0.0016, Height=n).outputs[0])
    materials._made[name] = m


def paper(name):
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    n = g.noise(g.comb(g.math("MULTIPLY", x, 60.0), y, g.math("MULTIPLY", z, 420.0)), 1.0, 4.0, 0.7)
    g.set(b, "Base Color", g.mix(n, (0.22, 0.155, 0.095, 1), (0.46, 0.35, 0.235, 1)))
    g.set(b, "Roughness", 0.95)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.8, Distance=0.0008, Height=n).outputs[0])
    materials._made[name] = m


def sheet(bm):
    """Only the face to the lens: nothing behind it shows where its rim is see-through."""
    bm.normal_update()
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > -0.5], context="FACES")
    return bm


def broken(seed, ri, ro, y0, y1, lift, n=360, m=7, rough=1.0):
    """A torn ring round the hole, wall plane XZ: ri, ro its inner and outer radius, y0 at the hole, y1 at the rim, lift: flaps standing off."""
    rnd = random.Random(seed)
    ph = [(k, rnd.uniform(0, 6.28), rnd.uniform(0.4, 1) / k ** 0.75) for k in (2, 3, 4, 7, 11, 17, 26, 41, 60)]

    def wob(t, s):
        return sum(a * math.sin(k * t + f * s) for k, f, a in ph)
    bm, rings = geo.bmesh.new(), []
    for j in range(m + 1):
        u, ring = j / m, []
        for i in range(n):
            t = math.tau * i / n
            a, b = ri * (1 + 0.10 * rough * wob(t, 1.0)), ro * (1 + 0.17 * rough * wob(t, 1.7))
            r = a + (max(b, a + 1.5) - a) * u
            f = max(0.0, wob(t, 2.3)) * lift * math.sin(math.pi * min(1, u * 1.1)) ** 1.5
            ring.append(bm.verts.new((r * 1.06 * math.cos(t), y0 + (y1 - y0) * u ** 0.7 - f, r * math.sin(t))))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]])
    return bm


def blade():
    """Seen flat: wide at the edge, drawn in to the handle."""
    p = [(-76, 0), (76, 0), (76, -58), (70, -74), (40, -92), (26, -100), (-26, -100), (-40, -92), (-70, -74), (-76, -58)]
    bm = geo.extrude_z(p, -0.6, 0.6)
    geo.transform(bm, Matrix.Rotation(math.radians(90), 4, "X"))
    return bm


def ground_steel(name):
    """Neutral steel ground lengthwise, handle to edge: fine lines, a broad soft streak of light across it."""
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    line = g.noise(g.comb(g.math("MULTIPLY", x, 1500.0), 0.0, g.math("MULTIPLY", z, 9.0)), 1.0, 4.0, 0.65)
    glow = g.math("ADD", g.maprange(g.math("ABSOLUTE", g.math("ADD", x, g.math("MULTIPLY", z, 0.35))), 0.0, 0.045, 1.0, 0.0, smooth=True), g.math("MULTIPLY", line, 0.5))
    g.set(b, "Base Color", g.mix(g.maprange(glow, 0.1, 1.3, 0.0, 1.0), (0.36, 0.345, 0.33, 1), (0.92, 0.90, 0.87, 1)))
    g.set(b, "Metallic", 0.82)
    g.set(b, "Roughness", g.maprange(line, 0.3, 0.7, 0.26, 0.42))
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.35, Distance=0.00008, Height=line).outputs[0])
    materials._made[name] = m


def leafy(name):
    m, g, b = materials._new(name)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    n = g.noise(p, 5.0, 2.0, 0.5)
    g.set(b, "Base Color", g.mix(g.maprange(n, 0.3, 0.7, 0.0, 1.0), (0.012, 0.050, 0.016, 1), (0.055, 0.125, 0.030, 1)))
    g.set(b, "Roughness", 0.33)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.4, Distance=0.002, Height=g.noise(p, 60.0, 2.0, 0.5)).outputs[0])
    materials._made[name] = m


def cloth(name, col, stripe):
    """Terry: a deep nap; a woven stripe near the ends (the object's Z, low down)."""
    m, g, b = materials._new(name)
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Object"])
    st = g.math("MULTIPLY", g.math("GREATER_THAN", z, stripe[0]), g.math("LESS_THAN", z, stripe[1]))
    n = g.noise(g.comb(x, y, z), 520.0, 3.0, 0.7)
    g.set(b, "Base Color", g.mix(st, g.mix(n, (*[c * 0.7 for c in col], 1), (*[min(1, c * 1.15) for c in col], 1)), (0.68, 0.61, 0.50, 1)))
    g.set(b, "Roughness", 1.0)
    g.set(b, "Sheen Weight", 0.4)
    g.set(b, "Normal", g.add("ShaderNodeBump", Strength=0.9, Distance=0.0016, Height=n).outputs[0])
    materials._made[name] = m


def lit(name, col, power):
    m, g, b = materials._new(name)
    on = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "on"}).outputs["Fac"]
    g.set(b, "Base Color", (0.80, 0.77, 0.70, 1))
    g.set(b, "Roughness", 0.25)
    g.set(b, "Emission Color", (*col, 1))
    g.set(b, "Emission Strength", g.math("MULTIPLY", on, power))
    materials._made[name] = m


def moulded(x0, x1, z0, z1, prof, cap=True):
    """A rectangle in XZ stepped inwards by prof = [(inset, y)...]: a panel's moulding, one closed face in the middle."""
    bm = geo.bmesh.new()
    rings = [[bm.verts.new(c) for c in ((x0 + i, y, z0 + i), (x1 - i, y, z0 + i), (x1 - i, y, z1 - i), (x0 + i, y, z1 - i))] for i, y in prof]
    for p, q in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new([p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]])
    if cap:
        bm.faces.new(rings[-1])
    return bm


def tube(pts, r, n=24):
    """A round bar along pts (mm), its ends closed."""
    bm, rings, P = geo.bmesh.new(), [], [Vector(p) for p in pts]
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = d.cross(Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))).normalized()
        c = d.cross(s)
        rings.append([bm.verts.new(p + (s * math.cos(a) + c * math.sin(a)) * r) for a in (math.tau * k / n for k in range(n))])
    for p, q in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new([p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]])
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return bm


def drape(path, y0, y1, amp, seed, n=70, th=9.0):
    """A thick towel over an edge: path is its section in XZ, folds grow with the way down from the edge."""
    P, L = [Vector((x, 0, z)) for x, z in path], [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    m = 90
    bm, both = geo.bmesh.new(), []
    top = max(p.z for p in P)
    for side in (0, 1):
        g = []
        for i in range(m + 1):
            s = L[-1] * i / m
            k = max(j for j in range(len(L) - 1) if L[j] <= s + 1e-6)
            u = (s - L[k]) / (L[k + 1] - L[k])
            p = P[k].lerp(P[k + 1], u)
            d = (P[min(k + 1 + (u > 0.5), len(P) - 1)] - P[max(k - (u < 0.5), 0)]).normalized()
            nor = Vector((d.z, 0, -d.x))
            low = min(1.0, max(0.0, (top - p.z) / 260.0))
            row = []
            for j in range(n + 1):
                v = j / n
                w = math.sin(v * 15 + ph[0]) * 0.6 + math.sin(v * 27 + ph[1] + low) * 0.3 + math.sin(v * 7 + ph[2]) * 0.5
                edge = 1 - 0.75 * max(0.0, abs(v - 0.5) * 2 - 0.94) / 0.06
                q = p + nor * (amp * low * (w + 1.2) + side * th * edge)
                row.append(bm.verts.new((q.x, y0 + (y1 - y0) * (v + 0.018 * low * math.sin(ph[3] + s / 90)), q.z)))
            g.append(row)
        both.append(g)
    A, B = both
    for i in range(m):
        for j in range(n):
            bm.faces.new([A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]])
            bm.faces.new([B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]])
        for j in (0, n):
            q = [A[i][j], A[i + 1][j], B[i + 1][j], B[i][j]]
            bm.faces.new(q if j == 0 else q[::-1])
    for i in (0, m):
        for j in range(n):
            q = [A[i][j], B[i][j], B[i][j + 1], A[i][j + 1]]
            bm.faces.new(q if i == 0 else q[::-1])
    return bm


def window_light(name, at, to, power, col, col_scene):
    """Sun through a window with twelve panes and a tree outside: one lamp, the window is drawn in its own shader."""
    o = studio.spot(name, at, to, power, cone=60, blend=0.0, radius=0.012, color=col, collection=col_scene)
    ld = o.data
    ld.use_nodes = True
    g = materials.G(ld.node_tree)
    em = next(n for n in ld.node_tree.nodes if n.type == "EMISSION")
    x, y, z = g.sep(g.add("ShaderNodeTexCoord").outputs["Normal"])
    z = g.math("ABSOLUTE", z)
    u, v = g.math("DIVIDE", x, z), g.math("DIVIDE", y, z)
    W2, H2, nx, nz = 0.17, 0.30, 3, 4

    def inside(k, half, soft=0.012):
        return g.maprange(g.math("ABSOLUTE", k), half - soft, half + soft, 1.0, 0.0, smooth=True)

    def panes(k, half, n):
        f = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("MULTIPLY", g.math("ADD", g.math("DIVIDE", k, 2 * half), 0.5), n)), 0.5))
        return g.maprange(f, 0.43, 0.47, 1.0, 0.0, smooth=True)
    m = g.math("MULTIPLY", g.math("MULTIPLY", inside(u, W2), inside(v, H2)), g.math("MULTIPLY", panes(u, W2, nx), panes(v, H2, nz)))
    tree = g.maprange(g.noise(g.comb(u, g.math("MULTIPLY", v, 1.4), 3.0), 11.0, 3.0, 0.6), 0.42, 0.60, 0.25, 1.0, smooth=True)
    ld.node_tree.links.new(g.math("MULTIPLY", m, tree), em.inputs["Strength"])
    return o


def blob(r, th, seed, n=72, jag=0.05, stretch=1.0):
    """A flat patch on the wall (XZ), its near face at y = -th."""
    rnd = random.Random(seed)
    ph = [(k, rnd.uniform(0, 6.28), rnd.uniform(0.3, 1) / k ** 0.5) for k in (2, 3, 5, 9, 14)]
    p = []
    for i in range(n):
        t = math.tau * i / n
        q = r * (1 + jag * sum(a * math.sin(k * t + f) for k, f, a in ph))
        p.append((q * stretch * math.cos(t), q * math.sin(t)))
    bm = geo.extrude_z(p, 0, th)
    geo.transform(bm, Matrix.Rotation(math.radians(90), 4, "X"))
    return bm


class Corner(House):
    def shell(self):
        O = self.ob
        tiles("zellige")
        wall("plaster")
        wet("wet")
        brushed("doorp", (0.016, 0.068, 0.062), 0.30)
        brushed("trim", (0.66, 0.635, 0.58), 0.34)
        leafy("leaf")
        for i, r in enumerate((92, 124, 160)):
            filler(f"mud{i + 1}", ((0.52, 0.50, 0.46), (0.60, 0.585, 0.545), (0.67, 0.655, 0.62))[i], 3.0 + 5 * i, r * MM)
        ground_steel("knifesteel")
        materials.simple("ferrule", (0.62, 0.60, 0.57), 0.24, metallic=1.0)
        materials.simple("edge", (0.95, 0.94, 0.92), 0.18, metallic=0.6)
        materials.simple("foam", (0.028, 0.105, 0.100), 0.95, bump=6.0, bump_scale=420.0)
        materials.simple("grit", (0.12, 0.052, 0.030), 1.0, bump=8.0, bump_scale=900.0)
        materials.simple("nap", (0.62, 0.56, 0.46), 1.0, bump=9.0, bump_scale=380.0)
        gypsum("gyp")
        gypsum("chalk")
        paper("torn")
        materials.simple("brassy", (0.66, 0.44, 0.19), 0.30, metallic=1.0, bump=0.5, bump_scale=900.0, rough_var=0.05)
        cloth("terry", (0.50, 0.115, 0.050), (TZ * MM - 0.285, TZ * MM - 0.255))
        cloth("terry2", (0.66, 0.60, 0.49), (9, 9.1))
        lit("opal", (1.0, 0.66, 0.36), 5.0)
        cut = O("HOLECUT", [(T._moved(blob(47, 400, 3, jag=0.11), (0, 200, 0)), 0)], ["gyp"], (HX, 0, HZ), smooth=0)
        cut.modifiers.clear()
        cut.hide_render = cut.hide_viewport = True
        w = O("BACK_HOLE", [(geo.box((XL, 0, 0), (DX0 - 200, 12.7, HT)), 0)], ["plaster", "gyp"])
        w.modifiers.clear()
        md = w.modifiers.new("hole", "BOOLEAN")
        md.object, md.operation, md.solver = cut, "DIFFERENCE", "EXACT"
        self.hole = md
        O("CAVITY", [(geo.box((XL, 100, 0), (DX0 - 200, WT, HT)), 0)], ["dark"])
        O("STUDS", [(bx((HX + k - 19, 12.7, 0), (HX + k + 19, 100, HT), 1), 0) for k in (-250, 156)], ["pine"])
        O("BACK_REST", [(geo.box(*q), 0) for q in (((DX0 - 200, 0, 0), (DX0, WT, HT)), ((DX1, 0, 0), (XR, WT, HT)), ((DX0, 0, DH), (DX1, WT, HT)))], ["plaster"])
        O("WALL_R", [(geo.box((XR, -3100, 0), (XR + WT, WT, HT)), 0)], ["zellige"])
        O("FLOOR_G", [(geo.box((XL - 600, -7500, -20), (XR + 900, 1500, 0)), 0)], ["planks"])
        O("NEXT", [(geo.box((-1500, 1500, 0), (1500, 1600, HT)), 0)], ["white"])          # the room behind the door
        c = 70
        O("CASING", [(bx((DX0 - c, -16, 0), (DX0, 0, DH), 3), 0), (bx((DX1, -16, 0), (DX1 + c, 0, DH), 3), 0), (bx((DX0 - c, -16, DH), (DX1 + c, 0, DH + c + 20), 3), 0),
                     (bx((DX0 - c - 14, -25, 0), (DX0 - c + 6, 0, DH), 5, 3), 0), (bx((DX1 + c - 6, -25, 0), (DX1 + c + 14, 0, DH), 5, 3), 0),
                     (bx((DX0 - c - 14, -27, DH - 3), (DX1 + c + 14, 0, DH + 12), 5, 3), 0), (bx((DX0 - c - 26, -44, DH + c + 20), (DX1 + c + 26, 0, DH + c + 42), 7, 3), 0), (bx((DX0 - c - 16, -30, DH + c + 6), (DX1 + c + 16, 0, DH + c + 24), 6, 3), 0),
                     (geo.box((DX0 - 1, -14, 0), (DX0 + 1, WT, DH)), 0), (geo.box((DX1 - 1, -14, 0), (DX1 + 1, WT, DH)), 0), (geo.box((DX0, -14, DH - 1), (DX1, WT, DH + 1)), 0)], ["trim"])
        sk = []
        for x0, x1 in ((XL, DX0 - c - 14), (DX1 + c + 14, TX0 - 4)):
            sk += [(bx((x0, -15, 0), (x1, 0, 120), 2), 0), (bx((x0, -11, 112), (x1, 0, 140), 5, 3), 0), (bx((x0, -26, 0), (x1, -10, 18), 7, 3), 0)]
        O("SKIRT", sk, ["trim"])


class Scene:
    def __init__(self, gpu=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = sc = bpy.context.scene
        sc["mood"] = "stage"
        sc.render.fps = 24
        self.H = Corner(sc)
        self.col = self.H.col
        self.wall_things()
        self.door_things()
        self.bath_things()
        self.pl = plant(self.H, 0.9, 5)
        self._lights()
        cd = bpy.data.cameras.new("CAM")
        cd.clip_start = 0.02
        self.cam = bpy.data.objects.new("CAM", cd)
        self.col.objects.link(self.cam)
        sc.camera = self.cam
        studio.render_setup(sc, gpu=gpu, transparent=False)
        sc.cycles.transparent_max_bounces = 16
        sc.cycles.diffuse_bounces = 3
        bpy.context.view_layer.update()

    def wall_things(self):
        O, at = self.H.ob, (HX, 0, HZ)
        rnd = random.Random(2)
        rnd = random.Random(8)
        crumbs = []
        for i in range(60):
            q, r = rnd.uniform(0, math.tau), rnd.uniform(50, 78)
            s = rnd.uniform(0.5, 1.5)
            c = geo.box((-s, -s, -s), (s, s * 0.6, s * 0.8))
            geo.transform(c, Euler((q * 3, q, q * 5)).to_matrix().to_4x4())
            crumbs.append((T._moved(c, (r * math.cos(q), 0.2, r * math.sin(q))), 1))
        # the board's broken core, the brown paper torn back from it, the paint's own ragged rim
        self.torn = O("TORN", [(broken(5, 41, 56, 9.0, -0.5, 0.0, rough=1.1), 1), (broken(9, 51, 66, -0.5, -0.3, 0.55, rough=1.25), 0), *crumbs], ["torn", "chalk"], at, smooth=60)
        g = [(geo.box((-75, -0.5 - 0.3 * (k % 2), -75 + 6 * k - 0.6), (75, -0.2, -75 + 6 * k + 0.6)), 0) for k in range(26)] + [(geo.box((-75 + 6 * k - 0.6, -0.9, -75), (-75 + 6 * k + 0.6, -0.4, 75)), 0) for k in range(26)]
        self.patch = O("PATCH", [(geo.box((-58, -0.2, -58), (58, 0, 58)), 1), *g], ["nap", "nickel"], at)
        self.mud = [O(f"MUD{i}", [(sheet(blob(r, 0.7 * (i + 1) + 1.2, 40 + i, jag=0.015, stretch=1.12)), 0)], [f"mud{i + 1}"], at) for i, r in enumerate((92, 124, 160))]
        self.paint = O("PAINT", [(sheet(geo.box((-190, -1.7, -460), (190, 0, 0))), 0)], ["wet"], (HX, 0, HZ + 235))
        self.paint.visible_shadow = self.paint.visible_diffuse = False                      # a film of paint throws no shade on the wall it dries into
        # tools; each hangs off its working edge, handle down, 0 on the wall
        self.knife = O("KNIFE", [(blade(), 0), (geo.box((-76, -0.75, -1.6), (76, 0.75, 0.05)), 2), (bx((-15, -10, -245), (15, 10, -112), 9, 5), 1), (bx((-19, -9, -128), (19, 9, -100), 4, 4), 3), (bx((-24, -5, -104), (24, 5, -92), 3, 3), 3), *[(tube([(0, -11.2, z), (0, 11.2, z)], 3.6), 0) for z in (-140, -180, -220)]], ["knifesteel", "walnut_z", "edge", "ferrule"])
        self.sand = O("SANDER", [(bx((-58, -40, -36), (58, -5, 36), 9, 3), 0), (bx((-59, -6, -37), (59, 0, 37), 1.5, 1), 1)], ["foam", "grit"])
        r = geo.cylinder(23, -183, 183, 40)
        geo.transform(r, Matrix.Rotation(math.radians(90), 4, "Y"))
        core = geo.cylinder(17, -187, 187, 32)
        geo.transform(core, Matrix.Rotation(math.radians(90), 4, "Y"))
        wire = [(tube([(186, 0, 0), (206, 0, 0), (212, 0, -6), (212, 0, -92), (206, 0, -98), (6, 0, -98), (0, 0, -104), (0, 0, -150)], 4.2), 1), (geo.lathe([(0, -300), (13, -298), (17, -285), (15, -230), (17, -180), (13, -152), (0, -150)], 32), 2)]
        self.roll = O("ROLLER", [(r, 0), (core, 1), *wire], ["nap", "steel", "rubber"])

    def door_things(self):
        O = self.H.ob
        w, h = DX1 - DX0 - 8, DH - 30
        gaps = ((180, 900), (1060, h - 170))
        d = [(bx((0, 6, 0), (130, 46, h), 2.5), 0), (bx((w - 130, 6, 0), (w, 46, h), 2.5), 0)]
        d += [(geo.box((129, 6.15, a), (w - 129, 46, b)), 0) for a, b in ((1.5, 180), (900, 1060), (h - 170, h - 1.5))]
        for z0, z1 in gaps:                                                                # a sunk panel with a raised field
            d.append((moulded(130, w - 130, z0, z1, [(-4, 12), (-1, 4.5), (0, 3.2), (3, 2.2), (7, 2.6), (10, 6.5), (14, 11), (20, 14.5), (24, 15.5), (24, 21), (62, 21), (66, 19.5), (92, 11.5), (94, 10.5)]), 0))
        ros = geo.cylinder(27, 0, 9, 40)
        geo.transform(ros, Matrix.Rotation(math.radians(90), 4, "X"))
        d += [(T._moved(ros, (w - 62, 6, 1000)), 1), (tube([(w - 62, -20, 1000), (w - 62, -34, 1000), (w - 66, -41, 1000), (w - 76, -45, 1000), (w - 120, -46, 1000), (w - 168, -44, 999), (w - 184, -40, 998)], 8.2), 1)]
        q = geo.cylinder(8, 0, 45, 20)
        geo.transform(q, Matrix.Rotation(math.radians(90), 4, "X"))
        d.append((T._moved(q, (w - 62, 6, 1000)), 1))
        zs = (220, 1020, h - 220)
        for z in zs:                                                                         # hinge leaves on the door
            d.append((bx((5, 3.5, z - 50), (44, 6.5, z + 50), 1), 1))
        self.door = O("DOOR", d, ["doorp", "brassy"])
        O("HINGE", [(cyl(DX0 + 2, -9, 14 + z - 50, 14 + z + 50, 6.5, n=20), 0) for z in zs] + [(bx((DX0 - 42, -19, 14 + z - 50), (DX0 - 3, -15.5, 14 + z + 50), 1), 0) for z in zs], ["brassy"])
        self.scr = []
        for i, (x, z) in enumerate(((-30, 32), (-16, 0), (-30, -32))):
            hd = geo.lathe([(0, 0), (6.4, 0), (6.4, 1.0), (3, 4.5), (0, 5)], 28)
            sh = geo.cylinder(2.4, -52, 0, 14)
            th = [(geo.lathe([(2.2, -50 + 3 * k), (3.6, -48.8 + 3 * k), (2.2, -47.6 + 3 * k)], 14), 0) for k in range(15)]
            sl = [(geo.box((-5, -0.8, 3.6), (5, 0.8, 5.1)), 1), (geo.box((-0.8, -5, 3.6), (0.8, 5, 5.1)), 1)]
            o = O(f"SCREW{i}", [(hd, 0), (sh, 0), *th, *sl], ["brassy", "dark"])
            self.scr.append((o, Matrix.Translation(Vector((DX0 + x, -19.5, 14 + zs[2] + z)) * MM) @ Matrix.Rotation(math.radians(90), 4, "X"), 248 + i * 8))

    def bath_things(self):
        O = self.H.ob
        x0, x1, y0, y1 = TX0, XR - 1, TY0, -1
        pf = [(0, 0), (0, -7), (4, -9), (12, -8), (18, -3), (22, 1)]
        side = moulded(-1840, -60, 70, TZ - 70, pf, cap=False)
        geo.transform(side, Matrix.Rotation(math.radians(-90), 4, "Z"))                      # its front (-Y) turned to -X
        for v in side.verts:
            v.co = Vector((v.co.x, v.co.y, v.co.z))
        ys = [v.co.y for v in side.verts]
        geo.transform(side, Matrix.Translation((x0, (y0 + y1) / 2 - (max(ys) + min(ys)) / 2, 0)))
        O("APRON", [(side, 0), (T._moved(moulded(x0 + 60, x1 - 60, 70, TZ - 70, pf, cap=False), (0, y0, 0)), 0)], ["enamel"])
        tub = [O("BATH", [(bx((x0, y0, 0), (x1, y1, TZ - 26), 4), 0)], ["enamel"]), O("BATHRIM", [(bx((x0 - 14, y0 - 14, TZ - 26), (x1, y1, TZ), 11, 4), 0)], ["enamel"])]
        hollow = bx((x0 + 62, y0 + 62, 120), (x1 - 62, y1 - 90, TZ + 300), 90, 8)
        cut = O("BATHCUT", [(hollow, 0)], ["enamel"])
        cut.modifiers.clear()
        cut.hide_render = cut.hide_viewport = True
        for o in tub:
            o.modifiers.clear()
            md = o.modifiers.new("hollow", "BOOLEAN")
            md.object, md.operation, md.solver = cut, "DIFFERENCE", "EXACT"
        arc = [(1320, -36 - 62 + 62 * math.cos(q), TZ + 170 + 62 * math.sin(q)) for q in (math.pi * k / 16 for k in range(17))]
        sp = [(cyl(1320, -36, TZ, TZ + 14, 25), 0), (tube([(1320, -36, TZ), (1320, -36, TZ + 120), *arc, (1320, -160, TZ + 140)], 12), 0), (cyl(1320, -160, TZ + 132, TZ + 146, 14.5), 0)]
        for hx in (1225, 1415):
            sp += [(cyl(hx, -36, TZ, TZ + 12, 24), 0), (cyl(hx, -36, TZ + 10, TZ + 52, 11), 0), (cyl(hx, -36, TZ + 48, TZ + 66, 14), 0), (tube([(hx - 36, -36, TZ + 57), (hx + 36, -36, TZ + 57)], 6), 0), (tube([(hx, -72, TZ + 57), (hx, 0, TZ + 57)], 6), 0)]
        O("TAP", sp, ["brassy"])
        O("OLDJOINT", [(bx((XR - 7, y0 + 4, TZ - 1), (XR, y1, TZ + 5), 1.5, 1), 0)], ["grime"])
        L = y1 - y0 - 30
        prof = [(0, 0), (-13, 0), (-9.5, 3.4), (-4.4, 7.6), (0, 14)]
        self.bead = O("BEAD", [(geo.box((-0.1, -0.1, -0.1), (0.1, 0.1, 0.1)), 0)], ["bead"])
        bm = geo.bmesh.new()
        a, b = [[bm.verts.new((x, y, z)) for x, z in prof] for y in (0, -L)]
        for i in range(4):
            bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]])
        bm.faces.new(b)
        self.bead.data = geo.finish(bm, "BEAD", smooth_angle=60)
        self.bead.data.materials.append(house.mat("bead"))
        self.L = L
        # the gun: nozzle tip at 0, tube back along +Z of its own frame
        self.gun = O("GUN", [(geo.lathe([(0, 0), (2.6, 0), (9, 70), (12, 84), (0, 84)], 32), 0), (geo.cylinder(25, 84, 300, 48), 0), (geo.cylinder(25.4, 120, 262, 48), 2), (geo.cylinder(27, 300, 312, 40), 1),
                             (bx((-27, -4, 82), (-23, 4, 310), 1), 1), (bx((23, -4, 82), (27, 4, 310), 1), 1), (bx((-12, -14, 310), (12, 14, 345), 4), 1), (bx((-9, 8, 318), (9, 120, 344), 6), 1), (geo.cylinder(4, 345, 470, 16), 3)],
                     ["tubew", "red", "foam", "steel"])
        X = TX0 - 14
        self.towel = O("TOWEL", [(drape([(X - 5, TZ - 330), (X - 5, TZ - 12), (X - 1, TZ - 1), (X + 9, TZ + 4), (X + 60, TZ + 4), (X + 74, TZ + 2), (X + 81, TZ - 9), (X + 81, TZ - 170)], -1500, -1110, 7, 4), 0)], ["terry"], smooth=80)
        self.home_things()

    def home_things(self):
        """What makes the room somebody's: a stool with towels and a candle, a mat, a lamp by the door."""
        O = self.H.ob
        sx, sy = 728.0, -250.0
        st = [(cyl(sx, sy, 440, 468, 165, n=72), 0)]
        for k in range(3):
            a = math.tau * k / 3 + 0.5
            st.append((tube([(sx + 100 * math.cos(a), sy + 100 * math.sin(a), 442), (sx + 150 * math.cos(a), sy + 150 * math.sin(a), 0)], 15), 0))
        O("STOOL", st, ["oak"])
        pile = []
        for i, (w, d, h) in enumerate(((210, 170, 44), (202, 164, 40), (194, 158, 38))):
            z = 469 + (0, 44, 84)[i]
            pile += [(bx((sx - 40 - w / 2, sy - d / 2, z), (sx - 40 + w / 2, sy + d / 2, z + h / 2 - 1), 10, 4), i % 2), (bx((sx - 40 - w / 2 + 2, sy - d / 2 + 3, z + h / 2 - 1), (sx - 40 + w / 2 - 2, sy + d / 2, z + h - 1), 10, 4), i % 2)]
        O("PILE", pile, ["terry2", "terry"])
        O("CANDLE", [(geo.lathe([(0, 0), (31, 0), (34, 3), (34, 78), (31, 80), (30, 78), (30, 62), (0, 61)], 48), 0), (cyl(0, 0, 60, 72, 1.2, n=10), 1)], ["pot", "wick"], (sx + 105, sy - 40, 469))
        mat_ = [(bx((250, -1560, 0.5), (800, -720, 13), 6, 3), 0)] + [(bx((250 + 1, y, 1), (799, y + 26, 14.2), 3, 2), 1) for y in (-1500, -1455, -851, -806)]
        mat_ += [(tube([(262 + 9 * k, y, 6), (262 + 9 * k + 2 * math.sin(k * 2.1), y + s * 34, 2.5)], 2.4, 6), 0) for k in range(59) for y, s in ((-1558, -1), (-722, 1))]
        O("MAT", mat_, ["terry2", "teal"])
        lx, lz = 728.0, 1660.0
        plate = geo.cylinder(48, 0, 14, 48)
        geo.transform(plate, Matrix.Rotation(math.radians(90), 4, "X"))
        O("SCONCE", [(T._moved(plate, (lx, 0, lz)), 0), (tube([(lx, -10, lz), (lx, -60, lz), (lx, -92, lz + 6), (lx, -112, lz + 24), (lx, -116, lz + 48)], 7), 0), (cyl(lx, -116, lz + 44, lz + 66, 30, 36), 0)], ["brassy"])
        n = [(78 * math.sin(math.pi * k / 24), 78 - 78 * math.cos(math.pi * k / 24)) for k in range(25)]
        self.globe = O("GLOBE", [(geo.lathe([(0.0 if k in (0, 24) else r, z) for k, (r, z) in enumerate(n)], 64), 0)], ["opal"], (lx, -116, lz + 58))
        self.globe["on"] = 0.0
        self.bulb = self.H.lamp((lx, -116, lz + 136), 0.0, 70, (1.0, 0.66, 0.36))
        self.globe.visible_shadow = False

    def _lights(self):
        A = studio.area
        fl = studio.floor(catcher=False, collection=self.col)
        fl.location.z = -0.171
        fl.data.materials.clear()
        fl.data.materials.append(ground(0, -1.1, 5.4, 4.4))
        self.front = A("Front", (-3.8, -6.5, 4.2), (0, -0.7, 1.1), 3.6, 150, studio.DAY, size_y=3.0, spread=100, collection=self.col)
        self.fill = A("Fill", (4.0, -5.5, 2.6), (0, -0.7, 1.1), 3.2, 40, studio.WARM, size_y=3.0, spread=110, collection=self.col)
        self.top = A("Top", (0, -1.2, 3.1), (0, -1.1, 0), 2.6, 42, (1.0, 0.90, 0.78), size_y=1.6, spread=150, collection=self.col)
        self.sun = window_light("Sun", (-4.6, -5.4, 4.3), (-0.45, 0.0, 1.05), 1.0, (1.0, 0.74, 0.46), self.col)
        self.rake = A("Rake", (HX * MM - 0.80, -0.13, HZ * MM + 0.1), (HX * MM + 0.1, -0.13, HZ * MM + 0.05), 0.10, 1, (1.0, 0.80, 0.56), size_y=0.5, spread=178, collection=self.col)
        back = A("Back", (0.0, 0.8, 2.3), (0, 1.5, 1.0), 1.4, 34, (1.0, 0.86, 0.68), size_y=0.8, spread=170, collection=self.col)
        for o in (self.front, self.fill, self.top, self.rake, back):
            o.visible_camera = o.visible_glossy = False
        self.fill.visible_glossy = self.front.visible_glossy = True                         # brass, glaze and enamel need something to mirror
        sky(self.sc)
        self.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

    # -------------------------------------------------- motion
    def tool(self, ob, f, a, b, pos, tilt=0, turn=0, off=(0, -260, -120), n=12, m=12):
        """In from the lens in n frames, works a..b, out again in m."""
        ob.hide_render = not a - n - 0.01 < f < b + m
        if ob.hide_render:
            return
        k = 1 - span(f, a - n, a) if f < a else span(f, b, b + m)
        x, y, z = (p + o * k for p, o in zip(pos, off))
        ob.matrix_world = Matrix.Translation(Vector((x, y, z)) * MM) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Rotation(math.radians(tilt - 25 * k), 4, "X")

    def pose(self, f):
        at = Vector((HX, 0, HZ)) * MM
        # patch
        k = 1 - span(f, 14, 46)
        self.patch.hide_render = f < 14 or f >= 208
        self.patch.matrix_world = Matrix.Translation(at + Vector((0.10, -0.30, 0.10)) * k) @ Euler((0.7 * k, 0.5 * k, 0.6 * k)).to_matrix().to_4x4()
        self.torn.hide_render = f >= 120
        # three coats, each drawn by one pass of the knife; then sanded down
        flat = span(f, 150, 168)
        for i, (o, a) in enumerate(zip(self.mud, (64, 88, 112))):
            u, R = span(f, a, a + 16), (92, 124, 160)[i] * 1.14
            o.hide_render = u < 0.01 or f >= 208
            d = -1 if i == 1 else 1                                                       # there and back
            h = 0.92 * 76 / (92, 124, 160)[i]                                             # starts inside the blade's height, spreads behind it
            h += (1 - h) * u * u * (3 - 2 * u)
            o.matrix_world = Matrix.Translation(at + Vector((-d * R * MM * (1 - u), 0, 0))) @ Matrix.Diagonal((max(1e-3, u), 1 - 0.6 * flat, h, 1))
        i = 0 if f < 83 else 1 if f < 107 else 2
        a, R = (64, 88, 112)[i], (92, 124, 160)[i] * 1.14
        d = -1 if i == 1 else 1
        u = span(f, a, a + 16)
        self.tool(self.knife, f, a, a + 14, (HX + d * R * (2 * u - 1), -3.2 - 0.7 * i, HZ), tilt=-24, turn=90 - 180 * span(f, 78, 88) + 180 * span(f, 102, 112), off=(d * 60 if f > a else -d * 60, -230 if f < 70 or f > 120 else -70, -40), n=12 if i == 0 else 5, m=12 if i == 2 else 5)
        self.tool(self.sand, f, 148, 168, (HX + 95 * math.sin((f - 148) / 20 * math.tau * 1.5), -3.6, HZ + 90 - 180 * span(f, 148, 168)), off=(120, -260, -160))
        # paint: one stroke down over the patch, dries into the wall
        u = span(f, 184, 208)
        whole = f >= 208                                                                     # behind the wet paint the wall is one piece again: no patch on it for the sun to find
        self.paint.hide_render = u < 0.005 or f >= 236
        self.H.hole.show_render = self.H.hole.show_viewport = not whole
        self.paint.matrix_world = Matrix.Translation(Vector((HX, 0, HZ + 235)) * MM) @ Matrix.Diagonal((1, 1 - 0.85 * span(f, 214, 234), max(1e-3, u), 1))
        self.paint["dry"] = span(f, 210, 234)
        self.paint.update_tag()
        self.tool(self.roll, f, 184, 206, (HX - 0, -27, HZ + 235 - 460 * u), off=(60, -300, 60 if f < 190 else -160))
        self.rake.data.energy = 1e-6 + 2.6 * span(f, 60, 84) * (1 - span(f, 216, 240))
        # the door: sags, comes level, opens while we are at the bath, shuts
        sag = 0.75 * (1 - span(f, 260, 294))
        op = 62 * span(f, 322, 350) * (1 - span(f, 404, 442))
        o = Vector((DX0 + 4, 0, 14)) * MM
        self.door.matrix_world = Matrix.Translation(o) @ Matrix.Rotation(math.radians(op), 4, "Z") @ Matrix.Rotation(math.radians(sag), 4, "Y")
        for ob, home, t in self.scr:
            k = 1 - span(f, t, t + 34)
            ob.hide_render = f < t
            ob.matrix_world = home @ Matrix.Translation((0, 0, 0.17 * k)) @ Matrix.Rotation(-k * 26, 4, "Z")
        # the bead
        u = span(f, 342, 386)
        self.bead.hide_render = u < 0.004
        y = -14 - self.L * u
        self.bead.matrix_world = Matrix.Translation(Vector((XR, -14, TZ)) * MM) @ Matrix.Diagonal((1, max(1e-3, u), 1, 1))
        self.gun.hide_render = not 326 < f < 400
        k = max(1 - span(f, 326, 342), span(f, 386, 400))
        self.gun.matrix_world = Matrix.Translation(Vector((XR - 6 - 240 * k, y - 60 * k, TZ + 6 + 260 * k)) * MM) @ Vector((-0.62, -0.55, 0.62)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        # the sun comes round and the lamp is lit as the lens steps back
        self.sun.data.energy = 1e-6 + 5200 * span(f, 398, 462)
        self.globe["on"] = span(f, 424, 470)
        self.globe.update_tag()
        self.bulb.data.energy = 1e-6 + 9 * span(f, 424, 470)
        # what makes it a home again
        self.pl.hide_render = f < 392                                                         # it stands there when the lens comes back from the bath: nothing flies in, no shadow ahead of its thing
        self.pl.matrix_world = Matrix.Translation(Vector((-1330, -560, 0)) * MM)
        self.towel.hide_render = f < 470                                                      # it lies on the rim all along: outside the picture from 412 to 471, the camera finds it
        aim(self.cam, CAM, f)


import entry  # noqa: E402  (the ways in and out: entry.json, solved by entry.py)

entry.wrap(Scene, os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    import run
    run.main(Scene, "repair")
