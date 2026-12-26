"""The five site rooms as a film: an empty room, its things land one after another, then day turns to evening.
Blender -b --python rooms_film.py -- <room> <wide|tall> <out dir> <a:b[:step] | f,f,...> <w> <h> <spp> <gpu|cpu> [wall r,g,b]
Frames 0-287 (24 a second): 0-15 empty, 16-201 things land, 204-264 evening falls, then still. JPEG 97, resumes, a frame appears only when whole."""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H]
import bpy
from mathutils import Vector
import room as RM
import studio

ORDER = dict(two=['curtain', 'night2', 'bed', 'art', 'night', 'dresser'], beauty=['curtain', 'mirror', 'chair', 'table', 'vanity', 'art'],
             teen=['curtain', 'bed', 'shelf', 'desk', 'tv', 'hooks'], living=['curtain', 'cover', 'console', 'sound', 'tv', 'shelves'],
             nursery=['curtain', 'crib', 'shelf', 'dresser', 'anchor', 'art'])
UNIT = {('teen', 'hooks'), ('nursery', 'anchor'), ('nursery', 'art')}                     # these travel whole
SPLIT = {'CR', 'KX', 'SH', 'DR', 'CN', 'DK', 'VAN', 'HEAD'}                              # furniture that comes in parts
STACK = {('teen', 'shelf'), ('nursery', 'shelf'), ('living', 'shelves')}              # layer on layer: nothing may overtake the board under or over it
END = dict(two=-.06, beauty=.10, teen=.95, living=-.15, nursery=-.45)                   # where the upright picture comes to rest, m
A0, A1, FALL, DROP = 16, 196, 30, 3.3
E0, E1 = 204, 264


def ease(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 4


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def bottom(o):
    if o.type != 'MESH':
        return o.matrix_world.translation.z + 0.001
    return min((o.matrix_world @ Vector(c)).z for c in o.bound_box)


def middle(o):
    return (o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)).x if o.type == 'MESH' else o.matrix_world.translation.x


def split(o):
    """One mesh -> one object for each loose part, all with the same origin, so the wood grain stays where it was."""
    for x in bpy.context.view_layer.objects:
        x.select_set(False)
    before = set(bpy.data.objects)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.mesh.separate(type='LOOSE')
    return [o] + [x for x in bpy.data.objects if x not in before]


def lamps(R, name):
    """Three rooms had no lamp of their own: without one their evening is only dark."""
    if name == 'nursery':
        R.cur = 'shelf'
        R.lampset(290, -160, 820, .8)
    elif name == 'teen':
        R.cur = 'desk'
        R.lampset(1560, -230, 745, .9, 'mustard')
    elif name == 'living':
        R.cur = 'console'
        x, y = -1560, -420
        R.ob('FLP', [(RM.geo.lathe([(0, 0), (150, 0), (150, 14), (12, 22), (12, 1330), (0, 1330)], 56), 0)], ['brassy'], (x, y, 0), 50)
        o = R.ob('FLS', [(RM.geo.lathe([(215, 0), (165, 270), (162, 270), (212, 0)], 64, True), 0)], ['shade'], (x, y, 1270))
        o['on'] = .55
        R.glow((x, y, 1400), 9., 60)


def layer(o):
    """The height that decides who lands first. Cloth hangs lower than what it lies on, and a plant's leaves come together."""
    n = o.name
    if n.startswith('DUVET'):
        return .33                              # over the mattress (.30), under the throw
    if n.startswith('THROW'):
        return .36
    if n.startswith('BT') and n[2:3].isdigit() or n.startswith('BR') and n[2:3].isdigit():
        return .84                              # bottles and brushes after the vanity's top
    if n.startswith(('LF', 'SLF')):
        return 1.62 if n.startswith('LF') else 1.75
    return bottom(o)


class Film:
    def __init__(s, name, fmt):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc = bpy.context.scene
        s.sc['mood'] = 'stage'
        RM.daysky(); RM.bulb(); RM.backs(RM.PAL['wall2'][0]); RM.game(); RM.S('glassy', (.55, .42, .32), .12)
        s.R = RM.ROOMS[name](s.sc)
        lamps(s.R, name)
        for k in ORDER[name]:
            for o in list(s.R.items[k]):
                if o.name in SPLIT or o.name.startswith(('BK', 'NB', 'SBK')) and o.name not in ('BKW', 'BKD') and not o.name[2:3].isdigit() and not o.name.startswith('NB-'):
                    s.R.items[k] += split(o)[1:]
        s.R.lights()
        s.name, s.fmt = name, fmt
        cd = bpy.data.cameras.new('C')
        s.cam = bpy.data.objects.new('C', cd)
        s.R.col.objects.link(s.cam)
        s.sc.camera = s.cam
        cd.sensor_width = cd.sensor_height = 36
        cd.clip_start = .05
        cd.sensor_fit = 'HORIZONTAL' if fmt == 'wide' else 'VERTICAL'
        bpy.context.view_layer.update()
        s.pieces, s.lamps, s.shades = [], [], []
        order = ORDER[name]
        slot = (A1 - A0 - FALL) / len(order)
        for i, k in enumerate(order):
            obs = sorted(s.R.items[k], key=layer)
            low = [0.0 if (name, k) in UNIT else layer(o) for o in obs]
            steps = sorted(set(round(z, 2) for z in low))
            gap = min(3.0, slot * .85 / max(1, len(steps) - 1))
            xs = [middle(o) for o in obs]
            x0, wide = min(xs), max(.4, max(xs) - min(xs))
            for o, z, x in zip(obs, low, xs):
                f0 = A0 + i * slot + gap * steps.index(round(z, 2)) + (0 if (name, k) in UNIT or o.name.startswith(('LF', 'SLF')) else (min(5, .7 * gap) if (name, k) in STACK else 5) * (0 if (name, k) in STACK and o.dimensions.x > .3 else (x - x0) / wide))
                s.pieces.append((o, o.matrix_world.copy(), f0))
        for k, obs in s.R.items.items():
            for o in obs:
                if o.type == 'LIGHT':
                    s.lamps.append((o, o.data.energy))
                elif 'on' in o:
                    s.shades.append(o)
        L = bpy.data.lights
        s.day = {n: (L[n].energy, tuple(L[n].color)) for n in ('Win', 'Front', 'Sun')}
        s.sky = next(n for n in bpy.data.materials['daysky'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']

        # the wall seen in the mirrors: it dims at dusk in the wall colour stills only (the finished films were rendered without it)
        s.behind = []

    def pose(s, f, day=False):
        landed = {}
        for o, m, f0 in s.pieces:
            t = ease((f - f0) / FALL)
            w = m.copy()
            w.translation.z += DROP * (1 - t)
            o.matrix_world = w
            o.hide_render = f < f0
            landed[o.name] = smooth((f - f0 - FALL * .6) / 12)
        e = 0.0 if day else smooth((f - E0) / (E1 - E0))
        for o, p in s.lamps:
            o.data.energy = p * landed.get(o.name, 1) * (.25 + 1.9 * e)
        for o in s.shades:
            o['on'] = landed.get(o.name, 1) * (.12 + .75 * e)
            o.update_tag()
        L = bpy.data.lights
        for n, k, c in (('Win', .16, (.42, .56, 1.)), ('Front', .42, (1., .74, .50)), ('Sun', 0., (1., .50, .24))):
            p, day = s.day[n]
            L[n].energy = p * (1 + (k - 1) * e)
            L[n].color = [a + (b - a) * e for a, b in zip(day, c)]
        s.sky.default_value = 2.2 * (1 - .88 * e)
        for k in s.behind:
            k.default_value = .75 * (1 - .5 * e)
        s.sc.world.node_tree.nodes['Background'].inputs[1].default_value = .25 * (1 - .6 * e)
        p, t, l = s.R.cam
        g = smooth(f / 287)
        cd = s.cam.data
        if s.fmt == 'wide':
            x, y = p[0] + .34 * (g - .5), p[1] + .10 + .38 * g
            tx, h, cd.lens = t[0] + .06 * (g - .5), t[2], l
            half = None
        else:                                    # upright: the height of the wall fills the picture, the lens walks along the room
            a, b = (s.R.XL + 760) * .001, (s.R.XR - 800) * .001
            x = a + (b - a) * smooth((f - A0) / (A1 - A0 + 6))
            x += (END[s.name] - x) * smooth((f - E0) / (E1 - E0 + 20))
            y, tx, h = p[1] + .10, x, 1.24
            cd.lens = 36 * abs(y) / 2.62
        s.cam.location = (x, y, p[2])
        d = Vector((tx, -.55)) - Vector((x, y))
        s.cam.rotation_euler = (math.radians(90), 0, -math.atan2(d.x, d.y))
        cd.shift_y = (h - p[2]) / d.length * cd.lens / 36


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    name, fmt, out, fr, w, h, spp, dev = a[:8]
    if len(a) > 8:
        RM.PAL[RM.ROOMS[name].wall] = (tuple(float(v) for v in a[8].split(',')), .85)
    q = Film(name, fmt)
    if len(a) > 8:
        q.behind = [n.inputs['Emission Strength'] for k in ('back1', 'back2', 'back3') for n in bpy.data.materials[k].node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    sc = q.sc
    studio.render_setup(sc, res=(int(w), int(h)), samples=int(spp), gpu=dev == 'gpu', transparent=False)
    if dev == 'gpu' and sc.cycles.device != 'GPU':
        sys.exit('no GPU: stopped, not rendering on the CPU')
    sc.cycles.diffuse_bounces = 4
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 97
    os.makedirs(out, exist_ok=True)
    if ':' in fr:
        frames = list(range(*(lambda v: (v[0], v[1] + 1, *v[2:]))([int(x) for x in fr.split(':')])))
        frames = frames if frames else list(range(int(fr.split(':')[0]), int(fr.split(':')[1]) - 1, int(fr.split(':')[2])))
    else:
        frames = fr.split(',')                     # 287d = the last picture's camera by day
    for f in frames:
        day, f = str(f).endswith('d'), int(str(f).rstrip('d'))
        end = f'{out}/{f:04d}{"-day" if day else ""}.jpg'
        if os.path.exists(end):
            continue
        q.pose(f, day)
        bpy.context.view_layer.update()
        tmp = f'{out}/.part_{os.getpid()}_{f:04d}.jpg'
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        os.replace(tmp, end)
        print('done', name, fmt, f, flush=True)


if __name__ == '__main__':
    main()
