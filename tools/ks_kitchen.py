"""The kitchen of the pull-out shelves page, drawn in Blender (pip install bpy). Units are inches, the wall is y=0, the room is -y.

    python ks_kitchen.py STATE OUT.png [samples] [percent of full size]

STATE: 0 = closed, 1 or 2 = shelves in every cabinet, 3 to 5 = the pantry alone, b = as it is today. Then ks_cut.py makes the slices.
The camera has no perspective, so slices of different renders meet at the seams."""
import bpy, sys, math, random
from mathutils import Matrix
cfg, out = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 96
pct = int(sys.argv[4]) if len(sys.argv) > 4 else 100
PX, PITCH = 14, math.radians(25)
V0, V1 = -21, 85
MODS = [("n", 15), ("s", 24), ("r", 30), ("w", 36), ("p", 24)]
W = sum(w for _, w in MODS)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
random.seed(4)

def mat(name, col, rough=.5, metal=0, trans=0, bump=None, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    c = [((int(col[i:i+2], 16)/255)**2.2) for i in (1, 3, 5)] + [1]
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Coat Weight"].default_value = coat
    if bump == "wood":
        tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); nz = n.new("ShaderNodeTexNoise"); r = n.new("ShaderNodeValToRGB")
        mp.inputs["Scale"].default_value = (.12, 1.6, 1.6); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 7; nz.inputs["Distortion"].default_value = .6
        r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
        r.color_ramp.elements[0].color = [x*.74 for x in c[:3]] + [1]; r.color_ramp.elements[1].color = [min(1, x*1.1) for x in c[:3]] + [1]
        l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs["Vector"]); l.new(nz.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
    return m

M = dict(paint=mat("paint", "#7f978c", .42), inside=mat("in", "#e2cfae", .55, bump="wood"), birch=mat("birch", "#ecd3a4", .38, bump="wood", coat=.3),
  steel=mat("steel", "#ccd3d8", .3, 1), inox=mat("inox", "#aeb4b7", .36, .45), brass=mat("brass", "#c79a4b", .28, 1), quartz=mat("q", "#efece6", .2, coat=.2), wall=mat("wall", "#eee7db", .8),
  tile=mat("tile", "#f3efe6", .14, coat=.4), grout=mat("grout", "#cfc8bb", .9), dark=mat("dark", "#26292a", .3), glass=mat("glass", "#ffffff", .03, trans=1),
  black=mat("blk", "#1a1b1c", .12), kick=mat("kick", "#4f5f58", .6), copper=mat("cu", "#c2744d", .25, 1), white=mat("w", "#f4f1ea", .25, coat=.3), coral=mat("coral", "#c9583e", .35, coat=.3),
  teal=mat("teal", "#2f6f73", .35, coat=.3), mustard=mat("mus", "#d9a441", .45), cream=mat("cream", "#efe0c0", .5), green=mat("gr", "#5d7f45", .5), pasta=mat("pasta", "#e2b45c", .7),
  bean=mat("bean", "#7a3326", .6), rice=mat("rice", "#f2ead8", .8), coffee=mat("coffee", "#4a2c1d", .7), leaf=mat("leaf", "#4d7a43", .5), board=mat("board", "#a8713f", .5, bump="wood"), oil=mat("oil", "#c7a22c", .05, trans=.7))

def box(x0, x1, y0, y1, z0, z1, m, bev=.06, par=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.object; o.scale = (abs(x1-x0), abs(y1-y0), abs(z1-z0)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(M[m])
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    if par: o.parent = par; o.matrix_parent_inverse = par.matrix_world.inverted()
    return o

def lathe(x, y, z, prof, m, seg=48):
    vs, fs = [], []
    for r, h in prof:
        for i in range(seg):
            a = 2*math.pi*i/seg; vs.append((x+r*math.cos(a), y+r*math.sin(a), z+h))
    for j in range(len(prof)-1):
        for i in range(seg):
            k = (i+1) % seg; fs.append((j*seg+i, j*seg+k, (j+1)*seg+k, (j+1)*seg+i))
    me = bpy.data.meshes.new("l"); me.from_pydata(vs, [], fs); me.materials.append(M[m]); me.update()
    me.shade_smooth()
    o = bpy.data.objects.new("l", me); S.collection.objects.link(o)
    e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(40)
    return o

def tube(pts, r, m):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("t", c); c.materials.append(M[m]); S.collection.objects.link(o); return o

# ---- things in the cabinets: each has a radius and draws itself at x, y, z ----
def can(x, y, z, m="coral", r=1.45, h=4.3):
    lathe(x, y, z, [(0, 0), (r, 0), (r, .3)], "steel"); lathe(x, y, z+.3, [(r*.985, 0), (r*.985, h-.6)], m); lathe(x, y, z+h-.3, [(r, 0), (r, .3), (r*.9, .3), (r*.9, .18), (0, .18)], "steel")
def jar(x, y, z, fill="pasta", r=1.9, h=6.5):
    lathe(x, y, z+.12, [(0, 0), (r*.92, 0), (r*.92, h*.72), (0, h*.74)], fill); lathe(x, y, z, [(0, 0), (r, 0), (r, h), (r*.93, h), (r*.93, .1), (0, .1)], "glass"); lathe(x, y, z+h, [(0, 0), (r*1.03, 0), (r*1.03, .8), (0, .8)], "board")
def bottle(x, y, z, m="oil", h=9):
    lathe(x, y, z, [(0, 0), (1.35, 0), (1.35, h*.6), (.5, h*.78), (.45, h), (0, h)], m); lathe(x, y, z+h, [(0, 0), (.55, 0), (.55, .9), (0, .9)], "dark")
def pot(x, y, z, r=4, h=4.5, m="steel", lid=True):
    lathe(x, y, z, [(0, 0), (r*.96, 0), (r, .3), (r, h), (r+.18, h+.05), (r+.18, h+.2), (r*.95, h+.15), (r*.95, .3), (0, .3)], m)
    for s in (-1, 1): tube([(x+s*r, y-1.1, z+h*.78), (x+s*(r+1), y-.9, z+h*.8), (x+s*(r+1), y+.9, z+h*.8), (x+s*r, y+1.1, z+h*.78)], .2, "steel" if m != "coral" and m != "teal" else m)
    if lid: lathe(x, y, z+h+.2, [(r, 0), (r*.8, .45), (r*.3, .8), (0, .85)], m); lathe(x, y, z+h+1, [(0, 0), (.35, 0), (.3, .5), (.7, .75), (.6, 1.1), (0, 1.15)], "brass" if m in ("coral", "teal") else "dark")
def bowls(x, y, z, r=3.4, n=4, m="white"):
    for i in range(n): lathe(x, y, z+i*.75, [(0, 0), (r*.45, 0), (r*.8, r*.35), (r, r*.75), (r*.96, r*.77), (r*.76, r*.4), (r*.4, .15), (0, .12)], m)
def plates(x, y, z, r=4.6, n=8):
    for i in range(n): lathe(x, y, z+i*.33, [(0, 0), (r*.62, 0), (r, .5), (r, .6), (r*.6, .14), (0, .14)], "white" if i % 3 else "teal")
def carton(x, y, z, m="mustard", w=2.2, d=5.5, h=8):
    box(x-w/2, x+w/2, y-d/2, y+d/2, z, z+h, m, .04); box(x-w/2-.01, x+w/2+.01, y-d/2-.01, y+d/2+.01, z+h*.55, z+h*.8, "cream", 0)
def bin_(x, y, z, m="cream", w=5, d=9, h=4):
    for a in ((x-w/2, x-w/2+.2, y-d/2, y+d/2), (x+w/2-.2, x+w/2, y-d/2, y+d/2), (x-w/2, x+w/2, y-d/2, y-d/2+.2), (x-w/2, x+w/2, y+d/2-.2, y+d/2)): box(*a, z, z+h, m, .05)
    box(x-w/2, x+w/2, y-d/2, y+d/2, z, z+.2, m, 0)
    for i in range(5): lathe(x-w*.22+(i % 2)*w*.44, y-d*.3+i*d*.15, z+h*.35, [(0, 0), (.9, .3), (1.15, 1.1), (.9, 1.9), (0, 2.2)], ("coral", "green", "mustard")[i % 3], 24)

COLS = ["coral", "teal", "mustard", "green", "cream"]
def fill(kind, x0, x1, yf, yb, z, tall):
    """Things on a tray from yf (front, smaller) to yb, clear width x0..x1, up to `tall` high."""
    w, d, cx = x1-x0, yb-yf, (x0+x1)/2
    if kind == "cans":
        nx, ny = int(w//3.3), 5
        for i in range(nx):
            for j in range(ny):
                if j == 4 and tall > 8: continue
                can(x0+w*(i+.5)/nx, yf+2+j*3.3, z, COLS[(i*2+j//2) % 5])
    elif kind == "jars":
        nx = int(w//4.4)
        for i in range(nx):
            for j in range(3): jar(x0+w*(i+.5)/nx, yf+2.6+j*4.8, z, ["pasta", "bean", "rice", "coffee", "green"][(i+j*2) % 5], min(1.9, w/nx/2-.2), 5+1.4*((i+j) % 2) if tall < 9 else 6.5+1.2*((i+j) % 2))
    elif kind == "pots":
        if w > 28: pot(x0+5.6, yf+6, z, 4.2, 4.6, "coral"); pot(cx+.4, yf+5.6, z, 3.7, 4, "steel"); pot(x1-5.4, yf+6, z, 4.1, 3.4, "copper"); bowls(x0+6, yf+15.5, z, 3.4); pot(cx+1, yf+14.5, z, 3.4, 4.4, "steel"); bowls(x1-5.2, yf+15, z, 3.6, 3, "teal")
        elif w > 17: pot(x0+5.5, yf+6, z, 4, 4.4, "coral"); pot(x1-5.2, yf+6, z, 3.6, 3.6, "steel"); bowls(x0+5, yf+15, z, 3.4); pot(x1-5.4, yf+14.6, z, 3.4, 4.2, "copper")
        else: pot(cx, yf+5.6, z, 3.7, 4.2, "coral"); bowls(cx, yf+14.4, z, 3.6)
    elif kind == "plates":
        k = max(1, int(w//10.4))
        for i in range(k): plates(x0+w*(i+.5)/k, yf+5.8, z, min(4.7, w/k/2-.35), 9-i % 2*3); bowls(x0+w*(i+.5)/k, yf+15.3, z, 3.5, 5, "white" if i % 2 else "cream")
    elif kind == "food":
        x, i = x0+1.6, 0
        while x < x1-1.2:
            m = ("mustard", "coral", "teal", "green")[i % 4]
            if i % 3 == 2: bottle(x+.2, yf+2.4, z); bottle(x+.2, yf+5.8, z, "bean", 8); can(x+.2, yf+9.4, z, "green")
            else: carton(x, yf+4.4, z, m, 2.2, 6.4, min(tall-1.5, 7.4+(i % 2)*1.4)); carton(x, yf+12, z, COLS[(i+2) % 5], 2.2, 6.4, min(tall-1.2, 8.8))
            x += 3.1; i += 1
    elif kind == "bins":
        k = max(1, int(w//6.4))
        for i in range(k): bin_(x0+w*(i+.5)/k, yf+6, z, ("cream", "white")[i % 2], w/k-.7, 9.5); jar(x0+w*(i+.5)/k, yf+14.4, z, "rice", 1.8, 6)

def door(x0, x1, y, z0, z1, hinge, ang, knob_z, face="paint"):
    """Shaker door lying in the plane y, hinge 'l' or 'r', opened by ang degrees."""
    e = bpy.data.objects.new("h", None); S.collection.objects.link(e); hx = x0 if hinge == "l" else x1
    e.location = (hx + (0 if not ang else .95 if hinge == "l" else -.95), y, 0); bpy.context.view_layer.update()
    g, r, t = .06, 2.3, .8
    a, b, c, d = x0+g, x1-g, z0+g, z1-g
    off = e.location.x - hx; a += off; b += off
    box(a, b, y-t+.3, y-.0, c, d, face, 0, e)
    for q in ((a, a+r, c, d), (b-r, b, c, d), (a+r, b-r, c, c+r), (a+r, b-r, d-r, d)): box(q[0], q[1], y-t, y-.05, q[2], q[3], face, .07, e)
    if ang: e.rotation_euler = (0, 0, math.radians(-ang if hinge == "l" else ang)); return
    kx = b-1.15 if hinge == "l" else a+1.15
    bpy.context.view_layer.update()
    k = lathe(0, 0, 0, [(0, 0), (.28, 0), (.24, .6), (.62, .85), (.6, 1.15), (0, 1.25)], "brass", 32); k.rotation_euler = (math.pi/2, 0, 0); k.location = (kx, y-t, knob_z)
    k.parent = e; bpy.context.view_layer.update(); k.matrix_parent_inverse = e.matrix_world.inverted()
    e.rotation_euler = (0, 0, math.radians(-ang if hinge == "l" else ang))

def tray(x0, x1, z, pull, kind, depth=21, tall=11):
    """A birch pull-out: the front of the cabinet is y=-24, the tray is pulled out by `pull`."""
    yf = -23.4-pull; yb = yf+depth
    box(x0, x1, yf, yb, z, z+.5, "birch", .04)
    box(x0, x1, yf, yf+.7, z, z+3.1, "birch", .1)
    box(x0, x1, yb-.5, yb, z, z+3.5, "birch", .06)
    for a in (x0, x1-.5): box(a, a+.5, yf+.7, yb-.5, z, z+3.5, "birch", .06)
    for a in (x0-.42, x1+.02): box(a, a+.4, yf+.6, yb, z+.5, z+2, "steel", .03); box(a, a+.4, -23, -2, z+.5, z+2, "steel", .03)
    fill(kind, x0+.6, x1-.6, yf+.9, yb-.6, z+.5, tall)

def mess(x0, x1, z, half):
    """The cabinet as it is today: things in the way of things."""
    w = x1-x0; back = -12 if half else -21.5
    kinds = ["can", "pot", "bottle", "carton", "bowl", "can", "jar", "carton", "can"]
    for i in range(int(w*1.0)):
        k = kinds[(i*2+int(z)) % 9]; x = x0+2+random.random()*(w-4); y = back+1.8+random.random()*(-back-5) if i > w*.3 else back+1.5+random.random()*2
        s = random.choice(COLS)
        if k == "can": can(x, y, z, s)
        elif k == "pot" and i % 2 and w > 18: pot(min(max(x, x0+4.3), x1-4.3), y-1 if not half else -7, z, 3.1, 3.2, "steel")
        elif k == "bottle": bottle(x, y, z, "oil", 8)
        elif k == "carton": carton(min(max(x, x0+3), x1-3), y, z, s, 5, 1.8, 8)
        elif k == "bowl": bowls(min(max(x, x0+3), x1-3), y, z, 2.4, 3)
        else: jar(x, y, z, "bean", 1.6, 5)

def carcass(x0, x1, z0, z1, d):
    for q in ((x0, x0+.7, z0, z1), (x1-.7, x1, z0, z1), (x0, x1, z0, z0+.7), (x0, x1, z1-.7, z1)): box(q[0], q[1], -d, 0, q[2], q[3], "inside", 0)
    box(x0, x1, -.4, 0, z0, z1, "inside", 0)
    # face frame
    for q in ((x0, x0+1.1, z0, z1), (x1-1.1, x1, z0, z1), (x0+1.1, x1-1.1, z0, z0+1), (x0+1.1, x1-1.1, z1-1.2, z1)): box(q[0], q[1], -d-.02, -d+.75, q[2], q[3], "paint", .03)

def doors(x0, x1, y, z0, z1, ang, knob_z, single):
    if single: door(x0, x1, y, z0, z1, "l", ang, knob_z)
    else: m = (x0+x1)/2; door(x0, m, y, z0, z1, "l", ang, knob_z); door(m, x1, y, z0, z1, "r", ang, knob_z)

BASE = {"n": ["food", "cans"], "s": ["plates", "pots"], "w": ["jars", "pots"]}
def base(k, x0, x1, state):
    box(x0, x1, -21, 0, 0, 4, "kick", 0)
    carcass(x0, x1, 4, 34.5, 24)
    op = state != "0"
    doors(x0, x1, -24.05, 4.2, 34.3, 91 if op else 0, 31.3, k == "n")
    a, b = x0+1.9, x1-1.9
    if state == "b":
        box(x0+.7, x1-.7, -13, -.4, 19, 19.7, "inside", .03); mess(x0+1.2, x1-1.2, 4.7, 0); mess(x0+1.2, x1-1.2, 19.7, 1)
    elif state == "1": tray(a, b, 5.2, 18.5, BASE[k][1], tall=14)
    elif state == "2":
        box(x0+.7, x1-.7, -22.5, -.4, 18.6, 19.3, "inside", .03)
        tray(a, b, 5.2, 19.5, BASE[k][1]); tray(a, b, 19.8, 13, BASE[k][0])

PAN = ["pots", "jars", "food", "cans", "bins"]
def pantry(x0, x1, state):
    box(x0, x1, -21, 0, 0, 4, "kick", 0); carcass(x0, x1, 4, 90, 24)
    op = state != "0"
    doors(x0, x1, -24.05, 4.2, 89.8, 91 if op else 0, 42, False)
    if state == "b":
        for z in (21, 38, 55, 72): box(x0+.7, x1-.7, -22, -.4, z-.7, z, "inside", .03); mess(x0+1.2, x1-1.2, z, 0)
        mess(x0+1.2, x1-1.2, 4.7, 0)
    elif op:
        n = int(state); zs = [5.2, 20.5, 35.5, 50.5, 65.5]
        for i, z in enumerate(zs):
            if i: box(x0+.7, x1-.7, -22.5, -.4, z-1.1, z-.4, "inside", .03)
            if i < n: tray(x0+1.9, x1-1.9, z, [19, 16.5, 14, 11.5, 9][i], PAN[i], tall=11)
            else:
                yy = z-.4
                (bowls, plates)[i % 2](x0+7, -12, yy, 3.6); pot(x1-7, -12, yy, 3.8, 4.4, "steel")

def upper(x0, x1, single):
    carcass(x0, x1, 54, 90, 12); doors(x0, x1, -12.05, 54.1, 89.8, 0, 57, single)

def range_(x0, x1):
    box(x0+.1, x1-.1, -24, 0, 1.5, 35.6, "inox", .1); box(x0+.1, x1-.1, -25.4, -1, 35.6, 36.3, "black", .1)
    box(x0+.4, x1-.4, -25.4, -24, 9.5, 29, "inox", .15); box(x0+4, x1-4, -25.5, -25, 14, 25, "black", .1); box(x0+.4, x1-.4, -25.2, -24, 2, 9, "inox", .15)
    box(x0+.1, x1-.1, -25.6, -24, 29.6, 35.5, "inox", .15)
    for z in (27.4, 7.8): tube([(x0+3, -25.2, z), (x0+3, -27, z), (x1-3, -27, z), (x1-3, -25.2, z)], .36, "steel")
    for i in range(5):
        k = lathe(0, 0, 0, [(0, 0), (.95, 0), (.85, 1.1), (0, 1.15)], "dark", 32); k.rotation_euler = (math.pi/2, 0, 0); k.location = (x0+5+i*5, -25.6, 32.5)
    for x, y in ((8, -7), (22, -7), (8, -18.5), (22, -18.5)): lathe(x0+x, y, 36.3, [(3.2, 0), (3.2, .03), (3.5, .03), (3.5, 0)], "steel")
    pot(x0+22, -18, 36.4, 4, 4.4, "teal")
    # hood
    box(x0, x1, -18, 0, 58, 61, "paint", .1); box(x0, x1, -16.5, 0, 61, 90, "paint", .1); box(x0+2, x1-2, -17, -1, 57.9, 58.1, "steel", 0)

def counter(x0, x1): box(x0, x1, -25.4, 0, 34.5, 36, "quartz", .12)
def tiles(x0, x1):
    box(x0, x1, -.15, .1, 36, 58, "grout", 0); z, r = 36.1, 0
    while z < 57:
        x = x0 - (3 if r % 2 else 0)
        while x < x1:
            a, b = max(x, x0)+.05, min(x+6, x1)-.05
            if b-a > .3: o = box(a, b, -.45, 0, z, z+2.85, "tile", .08); o.rotation_euler = (random.uniform(-.012, .012), 0, random.uniform(-.006, .006))
            x += 6
        z += 2.95; r += 1

def st(k):
    if cfg == "b": return "b"
    n = int(cfg)
    return str(n) if k == "p" else str(min(n, 2)) if n < 3 else "0"
box(-60, W+60, 0, 2, 0, 130, "wall", 0)
for i in range(-10, 34): box(i*5.2, i*5.2+5.14, -140, 4, -1, 0, "fl%d" % (i % 3), .03) if M.setdefault("fl%d" % (i % 3), mat("fl", ("#c79f6c", "#bf9562", "#cfa977")[i % 3], .45, bump="wood")) else 0
x = 0
for k, w in MODS:
    if k == "p": pantry(x, x+w, st(k))
    elif k == "r": range_(x, x+w); tiles(x, x+w)
    else: base(k, x, x+w, st(k)); upper(x, x+w, k == "n"); counter(x, x+w); tiles(x, x+w)
    if k == "n": bottle(x+5, -6, 36, "oil", 9); bottle(x+8.6, -5, 36, "green", 7.5); lathe(x+11.6, -9, 36, [(0, 0), (1.1, 0), (1.3, 3), (0, 3)], "white")
    if k == "s": 
        o = box(x+3, x+13, -2.2, -1.2, 36, 49, "board", .3); lathe(x+17, -8, 36, [(0, 0), (2.2, 0), (2.7, 5.5), (2.4, 5.6), (2.1, 1), (0, 1)], "white")
        for i in range(6): a = i*1.05; tube([(x+17, -8, 38), (x+17+math.cos(a)*1.1, -8+math.sin(a)*1.1, 42), (x+17+math.cos(a)*2, -8+math.sin(a)*2, 45.5)], .22, "board" if i % 2 else "steel")
    if k == "w":
        bowls(x+9, -11, 36, 4.6, 1, "cream")
        for i, c in enumerate(("mustard", "mustard", "green", "coral")): lathe(x+7.4+(i % 2)*3, -12.4+(i//2)*2.8, 37.2, [(0, 0), (1, .3), (1.5, 1.4), (1.1, 2.5), (0, 2.8)], c, 28)
        lathe(x+27, -8, 36, [(0, 0), (2.4, 0), (3, 5), (2.7, 5), (2.2, .5), (0, .5)], "coral")
        for i in range(26):
            a = i*2.4; h = 3+random.random()*6; rr = 1+random.random()*3.2
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1, location=(x+27+math.cos(a)*rr, -8+math.sin(a)*rr*.8, 40+h)); o = bpy.context.object; o.scale = (.75, .5, 1.15); o.rotation_euler = (random.random(), random.random(), a); o.data.materials.append(M["leaf"]); o.data.shade_smooth()
    x += w
box(-60, W-24, -12.6, 0, 90.05, 125, "wall", 0); box(W-24, W, -24.6, 0, 90.05, 125, "wall", 0)
box(-60, W+60, -140, 4, -2, -.12, "board", 0)
# light
def area(loc, rot, sx, sy, power, col):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = power; l.color = col
    o = bpy.data.objects.new("a", l); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; S.collection.objects.link(o)
area((-30, -130, 120), (50, 0, -22), 110, 90, 260000, (1, .93, .84))
area((W+40, -150, 60), (74, 0, 22), 120, 90, 90000, (.86, .93, 1))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, .97, .93, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; cam = bpy.data.objects.new("c", c); S.collection.objects.link(cam); S.camera = cam
RX, RY = W*PX, (V1-V0)*PX
c.ortho_scale = max(W, V1-V0); c.clip_end = 2000
cam.rotation_euler = (math.pi/2-PITCH, 0, 0)
vc = (V0+V1)/2; up = (0, math.sin(PITCH), math.cos(PITCH)); back = (0, -math.cos(PITCH), math.sin(PITCH))
cam.location = (W/2, up[1]*vc+back[1]*400, up[2]*vc+back[2]*400)
S.render.engine = "CYCLES"; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.max_bounces = 7; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = RX, RY, pct
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = 0
if cfg in "345": S.render.use_border = True; S.render.border_min_x = (W-24)/W; S.render.border_max_x = 1; S.render.border_min_y = 0; S.render.border_max_y = 1; S.render.use_crop_to_border = True
S.render.filepath = out; S.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
