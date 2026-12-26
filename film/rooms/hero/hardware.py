"""Hardware meshes for the DD-01 console.

Convention for every part: local -Z points INTO the host panel, the seat point (where the
part meets the host surface) is the origin, and whatever stays outside the host is at +Z.
Each generator returns (mesh, [material names]).
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import geo
import profiles
import spec
from geo import MM, TAU

_cache: dict = {}


def get(kind, **params):
    key = (kind, tuple(sorted((k, str(v)) for k, v in params.items())))
    if key not in _cache:
        mesh, mats = globals()[f"make_{kind}"](**params)
        mesh.name = "hw_" + kind + ("_" + "_".join(str(v) for _, v in sorted(params.items())) if params else "")
        _cache[key] = (mesh, mats)
    return _cache[key]


# ---------------------------------------------------------------- dowel 8 x 30
def make_dowel(length=profiles.DOWEL["length"], inside=profiles.DOWEL["inside"]):
    n, flutes, R, ch = 96, 12, profiles.DOWEL["radius"], profiles.DOWEL["chamfer"]
    bm = bmesh.new()
    z0, z1 = -inside, length - inside
    stations = [(z0, R - ch * 0.8, 0.0), (z0 + ch, R, 1.0), (z1 - ch, R, 1.0), (z1, R - ch * 0.8, 0.0)]
    rings = []
    for z, r, fl in stations:
        ring = []
        for i in range(n):
            a = TAU * i / n
            g = max(0.0, math.cos(flutes * a)) ** 2
            rr = r - 0.32 * g * fl
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    f0 = bm.faces.new(list(reversed(rings[0])))
    f1 = bm.faces.new(rings[-1])
    f0.material_index = 1
    f1.material_index = 1
    return geo.finish(bm, "dowel", smooth_angle=50), ["beech", "beech_end"]


# ---------------------------------------------------------------- cam bolt
def make_bolt():
    body = geo.lathe(profiles.BOLT, segments=96)
    target = geo.temp_object(body, "bolt_body")
    body = geo.boolean_diff(target, geo.pozi_cutters(profiles.BOLT[-1][1], **profiles.BOLT_RECESS))
    th = profiles.BOLT_THREAD
    skin = geo.thread(th["core"], th["crest"], th["pitch"], 0.0, th["length"], n_theta=48, k=10, flank=0.26,
                      taper_len=2.2, tip_frac=0.72)
    core = geo.lathe([(0, 0.2), (2.17, 0.2), (2.17, -8.8), (1.56, -11.0), (0, -11.25)], segments=48)
    bm = geo.join([body, skin, core])
    return geo.finish(bm, "bolt", smooth_angle=40), ["steel"]


# ---------------------------------------------------------------- cam lock 15 mm
def _recess(z):
    """Half length and half width of one arm of the cam's driver recess at height z."""
    r, d, w = profiles.CAM["recess"]
    k = (z - (-profiles.CAM["top"] - d)) / (d + 0.4)
    return r * (0.45 + 0.55 * k), w * (0.28 + 0.22 * k)


def make_cam():
    """The drum. Mesh axes: +Z out of the bore, the mouth looks along +X (at the bolt while the
    cam is open). The faces a casting core leaves (chamber, jaws, slot, recess) carry material 1.

    Inside, above and below the slot, are the two jaws. Their hollow is the space the ball needs
    on its way from where the panel stops by hand to the cam's own axis (profiles.cam_track), so
    as the drum turns the jaws stay on the ball and draw the bolt in."""
    C = profiles.CAM
    R, zt, za = C["radius"], -C["top"], -C["axis"]
    zb = zt - C["height"]
    half = C["slot"] / 2
    c0, c1 = -C["cavity"][0], -C["cavity"][1]            # chamber ceiling and floor
    body = geo.lathe([(0, zb), (R - 0.35, zb), (R, zb + 0.35), (R, zt - 0.4), (R - 0.4, zt), (0, zt)],
                     segments=128)
    target = geo.temp_object(geo.set_mat(body, 0), "cam_body")
    cut = [geo.cylinder(C["cavity_r"], za - half - 0.01, za + half + 0.01, segments=96)]    # the waist
    hs = [half + 0.2 * i for i in range(5)]
    tracks = [profiles.cam_track(profiles.ball_section(h), 240) for h in hs]
    cut.append(geo.loft_polar([(t, za + h) for t, h in zip(tracks, hs)] + [(tracks[-1], c0)]))
    cut.append(geo.loft_polar([(tracks[-1], c1)] + [(t, za - h) for t, h in reversed(list(zip(tracks, hs)))]))
    # the mouth: a round port the ball comes in through
    lay = Matrix.Translation((0, 0, za)) @ Matrix.Rotation(math.radians(90), 4, "Y")       # Z -> X, on the bolt's axis
    cut.append(geo.transform(geo.cylinder(C["port_r"], 0.6, R + 1.5, segments=64), lay))
    # the slot the neck sweeps, from the mouth round to just past where it stands when locked
    end = profiles.CAM_TURN + 5.0
    cut.append(geo.arc_slab(C["cavity_r"] - 0.5, R + 1.0, za - half, za + half, 0.0, end, segments=64))
    cut.append(geo.transform(geo.cylinder(half, C["cavity_r"] - 0.5, R + 1.0, segments=32),
                             Matrix.Rotation(math.radians(end), 4, "Z") @ lay))
    cutters = [geo.temp_object(geo.set_mat(bm, 1), "cam_cut") for bm in cut]
    # driver recess with its Pozidriv hairlines, and the arrow that shows where the mouth is
    r, d, w = C["recess"]
    cutters += geo.pozi_cutters(zt, radius=r, depth=d, wing=w, mat=1)
    arrow = geo.extrude_z([(4.3, -1.0), (6.3, 0.0), (4.3, 1.0)], zt - 0.3, zt + 0.3)
    cutters.append(geo.temp_object(geo.set_mat(arrow, 1), "arrow"))
    bm = geo.boolean_diff(target, cutters, slots=2)
    return geo.finish(bm, "cam", smooth_angle=40), ["zinc_face", "zinc_cast"]


# ---------------------------------------------------------------- cover cap
def make_cap():
    """A turned brass disc with a cross key underneath that drops into the cam's driver recess."""
    R, h = profiles.CAP["radius"], profiles.CAP["height"]
    c = profiles.CAP["chamfer"]
    # A straight wall, then a cut chamfer with both its corners eased: the wall and the chamfer
    # each give the rim a line of light, and the eased corners keep those lines unbroken.
    e = 0.06
    prof = [(0, 0), (R - 0.12, 0), (R, 0.12)]
    for a0, (cr, cz) in ((0.0, (R - e, h - c)), (45.0, (R - c, h - e))):
        for i in range(5):                                # two small arcs of 45 degrees, the chamfer between
            a = math.radians(a0 + 45.0 * i / 4)
            prof.append((cr + e * math.cos(a), cz + e * math.sin(a)))
    prof.append((0, h))
    head = geo.lathe(prof, segments=160)
    top = -profiles.CAM["top"]
    z_tip = top - profiles.CAM["recess"][1] + 0.9
    (l0, w0), (l1, w1) = _recess(z_tip), _recess(top)
    key = []
    for ang in (0, 90):
        b = geo.frustum((l0 * 0.93, w0 * 0.88), (l1 * 0.93, w1 * 0.88), z_tip, 0.05)
        key.append(geo.transform(b, Matrix.Rotation(math.radians(ang), 4, "Z")))
    bm = geo.join([head, *key])
    return geo.finish(bm, "cap", smooth_angle=40), ["brass_z"]


# ---------------------------------------------------------------- driver bit
def make_bit(length=profiles.BIT["length"]):
    """PZ2 driver blade standing in the cam's recess. Origin on the panel face over the cam's
    axis, +Z up the shank. The tip is the punch shape of the recess, a hair smaller. The blade
    is long on purpose: in a close shot its far end is never in the frame, so it reads as the
    shaft of a driver somebody holds, not as a part that flies by itself."""
    top, (r, d, _w) = -profiles.CAM["top"], profiles.CAM["recess"]
    z_tip = top - d + 0.2
    z_run = top + 3.4                                    # where the flutes run out into the round shank
    (l0, w0), (l1, w1) = _recess(z_tip), _recess(top)
    wings = []
    for ang in (0, 90):
        for b in (geo.frustum((l0 * 0.95, w0 * 0.9), (l1 * 0.95, w1 * 0.9), z_tip, top),
                  geo.frustum((l1 * 0.95, w1 * 0.9), (2.99, w1), top, z_run)):
            wings.append(geo.transform(b, Matrix.Rotation(math.radians(ang), 4, "Z")))
    k_tip = (z_tip - (top - d)) / (d + 0.4)
    cone = lambda k: r * (0.19 + 0.33 * k) * 0.94                                  # noqa: E731
    core = geo.lathe([(0, z_tip - 0.1), (cone(k_tip), z_tip), (cone(d / (d + 0.4)), top), (3.0, z_run),
                      (3.0, 9.0), (0, 9.0)], segments=64)
    # The long edges are broken, 0.22 mm: black steel is seen by the line of light on its edges, and a
    # corner of no width has none.
    shank = geo.cylinder(6.35 / math.sqrt(3), 8.6, length, segments=6)
    long_ = [e for e in shank.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0]
    bmesh.ops.bevel(shank, geom=long_, offset=0.22, offset_type="OFFSET", segments=3, profile=0.5, affect="EDGES",
                    clamp_overlap=True)
    hexa = geo.temp_object(shank, "hex")
    turn = geo.temp_object(geo.lathe([(3.22, 8.5), (4.6, 8.5), (4.6, 9.25), (3.80, 9.25)], segments=48, closed=True),
                           "hex_chamfer")
    hexa = geo.boolean_diff(hexa, [turn])
    ring = geo.lathe([(2.95, 5.55), (3.12, 5.66), (3.12, 6.44), (2.95, 6.55)], segments=64, closed=True)
    bm = geo.join([geo.set_mat(b, 0) for b in (core, hexa, *wings)] + [geo.set_mat(ring, 1)])
    return geo.finish(bm, "bit", smooth_angle=35), ["bit", "brass_z"]


# ---------------------------------------------------------------- shelf pin
def make_pin():
    bm = geo.lathe([(0, -8.0), (1.9, -8.0), (2.5, -7.3), (2.5, 0), (3.75, 0), (3.75, 1.2), (2.5, 1.2),
                    (2.5, 8.2), (2.0, 9.0), (0, 9.0)], segments=40)
    return geo.finish(bm, "pin", smooth_angle=40), ["nickel"]


# ---------------------------------------------------------------- wood screws
SCREWS = {
    "3.5x13": dict(d=3.5, length=13.0, pitch=1.6, thread=13.0),
    "4x16": dict(d=4.0, length=16.0, pitch=1.8, thread=13.7),
    "4x40": dict(d=4.0, length=40.0, pitch=1.8, thread=26.0),
}


def make_screw(size="3.5x13", head="pan"):
    p = SCREWS[size]
    d, length, pitch, tl = p["d"], p["length"], p["pitch"], p["thread"]
    core = d * 0.31
    if head == "pan":
        hr, hh = d, d * 0.72
        body = geo.lathe([(0, 0), (hr, 0), (hr, hh * 0.22), (hr * 0.9, hh * 0.72), (hr * 0.62, hh),
                          (0, hh)], segments=48)
        z_under, z_top = 0.0, hh
        rec = dict(radius=min(2.1, hr * 0.62), depth=hh * 0.78, wing=1.05)
    else:
        hr = d
        cone = hr - d / 2
        body = geo.lathe([(0, -0.3 - cone), (d / 2, -0.3 - cone), (hr, -0.3), (hr, 0), (0, 0)],
                         segments=48)
        z_under, z_top = -0.3 - cone, 0.0
        rec = dict(radius=min(2.2, hr * 0.6), depth=2.0, wing=1.1)
    target = geo.temp_object(body, "screw_head")
    body = geo.boolean_diff(target, geo.pozi_cutters(z_top, **rec))
    z_tip = z_under - length if head == "pan" else -length
    t_len = min(tl, z_under - z_tip)
    skin = geo.thread(core, d / 2, pitch, z_tip + t_len, t_len, n_theta=28, k=10, flank=0.2,
                      taper_len=d * 1.5, tip_frac=0.06)
    prof = [(0, z_under + 0.1), (d / 2 - 0.25 if t_len < (z_under - z_tip) - 0.5 else core - 0.03, z_under + 0.1)]
    if t_len < (z_under - z_tip) - 0.5:       # plain shank above the thread
        prof += [(d / 2 - 0.25, z_tip + t_len + 1.0), (core - 0.03, z_tip + t_len)]
    prof += [(core - 0.03, z_tip + d * 1.5), (core * 0.06, z_tip + 0.05), (0, z_tip)]
    shank = geo.lathe(prof, segments=28)
    bm = geo.join([body, skin, shank])
    return geo.finish(bm, "screw", smooth_angle=40), ["steel"]


def make_mscrew(length=25.0):
    hr, hh = 4.0, 3.0
    body = geo.lathe([(0, 0), (hr, 0), (hr, hh * 0.25), (hr * 0.9, hh * 0.72), (hr * 0.6, hh), (0, hh)],
                     segments=48)
    target = geo.temp_object(body, "m_head")
    body = geo.boolean_diff(target, geo.pozi_cutters(hh, radius=2.2, depth=2.1, wing=1.1))
    skin = geo.thread(1.62, 2.0, 0.7, 0.0, length, n_theta=24, k=6, flank=0.5, runout_turns=1.0)
    core = geo.lathe([(0, 0.1), (1.6, 0.1), (1.6, -length + 0.5), (1.2, -length), (0, -length)], segments=24)
    bm = geo.join([body, skin, core])
    return geo.finish(bm, "mscrew", smooth_angle=40), ["steel"]


# ---------------------------------------------------------------- brass bar pull
def make_pull(length=140.0, cc=96.0, bar_d=10.0, standoff=26.0, post_d=8.0):
    r, h = bar_d / 2, length / 2
    bar = geo.lathe([(0, -h), (r - 0.9, -h), (r, -h + 0.9), (r, h - 0.9), (r - 0.9, h), (0, h)],
                    segments=48)
    geo.transform(bar, Matrix.Rotation(math.radians(90), 4, "Y"))
    bmesh.ops.translate(bar, vec=(0, 0, standoff), verts=bar.verts)
    parts = [bar]
    pr = post_d / 2
    for x in (-cc / 2, cc / 2):
        post = geo.lathe([(0, 0), (pr + 0.9, 0), (pr + 0.9, 1.0), (pr, 1.9), (pr, standoff), (0, standoff)],
                         segments=40)
        bmesh.ops.translate(post, vec=(x, 0, 0), verts=post.verts)
        parts.append(post)
    bm = geo.join(parts)
    return geo.finish(bm, "pull", smooth_angle=40), ["brass"]


# ---------------------------------------------------------------- leg plate, leg, foot
def _plate(size, t, corner=8.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(size, size, t), verts=bm.verts)
    vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > t * 0.5]
    bmesh.ops.bevel(bm, geom=vertical, offset=corner, offset_type="OFFSET", segments=6, profile=0.5,
                    affect="EDGES")
    rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6
           and len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.0]
    bmesh.ops.bevel(bm, geom=rim, offset=0.35, offset_type="OFFSET", segments=2, profile=0.5,
                    affect="EDGES")
    bmesh.ops.translate(bm, vec=(0, 0, t / 2), verts=bm.verts)
    return bm


def make_leg_plate(axis=(0.0, 0.0, 1.0), size=70.0, t=2.5, boss_h=8.0):
    plate = geo.temp_object(_plate(size, t), "plate")
    cutters = []
    for ox, oy in ((-27, -27), (27, -27), (-27, 27), (27, 27)):
        c = geo.join([geo.cylinder(2.3, -1.0, t + 1.0, segments=24),
                      geo.cylinder(2.3, t - 1.9, t + 0.4, segments=24, radius2=4.6)])
        bmesh.ops.translate(c, vec=(ox, oy, 0), verts=c.verts)
        cutters.append(geo.temp_object(c, "csk"))
    bm = geo.boolean_diff(plate, cutters)
    boss = geo.lathe([(3.4, 0.2), (11.0, 0.2), (11.0, t + boss_h - 1.2), (9.8, t + boss_h),
                      (3.4, t + boss_h)], segments=48, closed=True)
    a = Vector(axis).normalized()
    geo.transform(boss, Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4())
    bm = geo.join([bm, boss])
    return geo.finish(bm, "leg_plate", smooth_angle=40), ["black_steel"]


def make_leg(length=141.0, seat=8.0, top_d=42.0, tip_d=24.0):
    """Leg along +Z: seat (top face) at z = seat, tip at z = seat + length."""
    z0, z1 = seat, seat + length
    rt, rb = top_d / 2, tip_d / 2
    fer = 30.0                                     # brass ferrule height
    zf = z1 - fer - 3.0
    prof = [(0, z0), (rt - 1.2, z0), (rt, z0 + 1.2)]
    n = 10
    for i in range(1, n + 1):
        u = i / n
        r = rt + (rb + 0.25 - rt) * (u ** 0.88)
        prof.append((r, z0 + 1.2 + (zf - z0 - 1.2) * u))
    prof += [(0, zf)]
    wood = geo.set_mat(geo.lathe(prof, segments=64), 0)
    ferrule = geo.set_mat(geo.lathe([(0, zf - 0.2), (rb + 0.85, zf - 0.2), (rb + 0.95, zf + 0.5),
                                     (rb + 0.1, z1 - 3.4), (rb - 0.4, z1 - 3.0), (0, z1 - 3.0)],
                                    segments=64), 1)
    glide = geo.set_mat(geo.lathe([(0, z1 - 3.1), (rb - 1.2, z1 - 3.1), (rb - 1.2, z1 - 1.9),
                                   (rb - 2.4, z1 - 1.5), (0, z1 - 1.5)], segments=48), 2)
    # The leg stands 8 degrees off plumb: its foot is cut level with the floor, not square to the leg,
    # and the glide ends on the floor. Local +Y points to the middle of the piece on all four legs.
    lean = math.tan(math.radians(spec.LEG_SPLAY))
    for part_ in (ferrule, glide):
        for v in part_.verts:
            if v.co.z > z1 - 4.0:
                v.co.z += 1.5 - v.co.y * lean
    skin = geo.set_mat(geo.thread(3.25, 4.0, 1.25, seat + 0.5, 10.0, n_theta=28, k=8, flank=0.5,
                                  runout_turns=0.8), 3)
    core = geo.set_mat(geo.lathe([(0, seat + 0.6), (3.22, seat + 0.6), (3.22, seat - 8.8),
                                  (2.6, seat - 9.5), (0, seat - 9.5)], segments=28), 3)
    bm = geo.join([wood, ferrule, glide, skin, core])
    return geo.finish(bm, "leg", smooth_angle=40), ["walnut_leg", "brass_z", "black_plastic", "steel"]


def make_foot(height=150.0):
    plate = geo.set_mat(_plate(44.0, 2.0, corner=5.0), 0)
    nut = geo.set_mat(geo.cylinder(6.6, 2.0, 8.0, segments=6), 1)
    skin = geo.set_mat(geo.thread(3.25, 4.0, 1.25, height - 14.0, height - 22.0, n_theta=24, k=6,
                                  flank=0.5), 1)
    geo.transform(skin, Matrix.Scale(-1, 4, (0, 0, 1)) @ Matrix.Translation((0, 0, 0)))
    bmesh.ops.reverse_faces(skin, faces=skin.faces)
    bmesh.ops.translate(skin, vec=(0, 0, height - 6.0), verts=skin.verts)
    core = geo.set_mat(geo.cylinder(3.22, 2.0, height - 12.0, segments=24), 1)
    base = geo.set_mat(geo.lathe([(0, height - 14.0), (8.5, height - 14.0), (9.0, height - 9.0),
                                  (19.0, height - 6.5), (20.0, height - 5.5), (20.0, height - 1.0),
                                  (19.0, height), (0, height)], segments=64), 2)
    bm = geo.join([plate, nut, skin, core, base])
    return geo.finish(bm, "foot", smooth_angle=40), ["black_steel", "steel", "black_plastic"]


# ---------------------------------------------------------------- hinge and plate
def make_hinge(reach=37.0):
    """35 mm cup hinge for an inset door. Origin: cup centre on the inner face of the door. Local +X points to
    the cabinet side the door hangs on, +Z into the cabinet.

    Three things make it a hinge to the eye: the cup with its two screw wings, the link that folds into the cup, and the
    arm, a channel pressed from sheet, open to the cabinet side, cranked as an inset door needs it."""
    cup = geo.lathe([(15.9, 0.0), (17.5, 0.0), (17.5, -11.0), (16.6, -11.9), (0, -11.9), (0, -10.8),
                     (15.9, -10.8)], segments=64, closed=True)          # closed: a hollow cup, not a drum with a lid
    flange = geo.rounded_box((14.0, 62.0, 1.3), radius=0.5, segments=2)
    bmesh.ops.translate(flange, vec=(-9.0, 0, 0.65), verts=flange.verts)
    holes = []
    for y in (-22.5, 22.5):                          # the screws of the cup, where the door is drilled for them
        c = geo.cylinder(1.9, -1.0, 3.0, segments=32)
        bmesh.ops.translate(c, vec=(-9.5, y, 0), verts=c.verts)
        holes.append(geo.temp_object(c, "hinge_hole"))
    holes.append(geo.temp_object(geo.cylinder(17.0, -1.0, 3.0, segments=64), "hinge_mouth"))      # the cup stays open
    flange = geo.boolean_diff(geo.temp_object(flange, "hinge_flange"), holes)
    # the ring stands a hair (0.15) above the flange: ending in one plane they made black crescents on the drawing
    ring = geo.lathe([(15.9, 0.0), (20.0, 0.0), (20.0, 1.15), (19.4, 1.45), (15.9, 1.45)], segments=64,
                     closed=True)

    def flank(points, half):
        """A shape drawn from the side, as (x, z) points, as thick as 2 * half along Y."""
        return geo.transform(geo.extrude_z(points, -half, half), Matrix.Rotation(math.radians(90), 4, "X"))

    end, half, sheet = reach + 24.0, 8.5, 1.3
    arm = flank([(19.0, end), (12.2, end), (11.0, end - 1.2), (11.0, 29.0), (10.2, 26.5), (7.4, 20.0), (6.6, 17.5),
                 (6.6, 3.0), (7.4, -0.6), (9.0, -2.4), (12.2, -2.4), (13.7, -0.6), (14.2, 3.0), (14.2, 13.0),
                 (15.0, 16.0), (18.2, 22.0), (19.0, 25.0)], half)
    inside = flank([(30.0, end + 5.0), (12.3, end + 5.0), (12.3, 28.7), (11.45, 26.0), (8.65, 19.5), (7.9, 17.2),
                    (7.9, -8.0), (30.0, -8.0)], half - sheet)
    # the slot the depth screw runs in, through the back of the channel
    z_side, z_depth = reach - 3.5, reach + 13.0
    slot = geo.extrude_z([(6.0 * s + 2.6 * math.cos(math.radians(d)), 2.6 * math.sin(math.radians(d)))
                          for s, span in ((1.0, range(-90, 91, 15)), (-1.0, range(90, 271, 15))) for d in span], -4.0, 4.0)
    geo.transform(slot, Matrix.Translation((11.6, 0, z_depth)) @ Matrix.Rotation(math.radians(90), 4, "Y"))
    arm = geo.boolean_diff(geo.temp_object(arm, "hinge_arm"),
                           [geo.temp_object(inside, "hinge_inside"), geo.temp_object(slot, "hinge_slot")])
    for z in (26.0, 18.0):                           # wide where it clasps the plate, narrow where it enters the cup
        bmesh.ops.bisect_plane(arm, geom=arm.verts[:] + arm.edges[:] + arm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for v in arm.verts:
        v.co.y *= 1.0 - 0.24 * min(1.0, max(0.0, (26.0 - v.co.z) / 8.0))
    link_ = flank([(-9.6, -8.6), (-8.4, -9.8), (3.0, -6.0), (9.0, -1.8), (10.6, 3.6), (9.4, 4.2), (8.0, -0.6),
                   (2.2, -4.6), (-8.9, -7.4)], 4.6)
    parts = [cup, flange, ring, arm, link_]
    for x, z, r, y in ((10.4, 5.0, 1.7, 7.0), (-8.6, -8.4, 1.5, 7.4)):       # the two pins it turns on
        pin = geo.cylinder(r, -y, y, segments=24)
        geo.transform(pin, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(90), 4, "X"))
        parts.append(pin)
    lever = geo.rounded_box((3.4, 11.0, 7.0), radius=0.9, segments=2)          # it lets the arm go from the plate
    bmesh.ops.translate(lever, vec=(14.4, 0, end - 1.6), verts=lever.verts)
    parts.append(lever)
    for z, r in ((z_side, 2.9), (z_depth, 3.9)):     # the screws that set the door sideways and in and out
        s = geo.lathe([(0, -0.4), (r, -0.4), (r, 0.9), (r - 0.6, 1.4), (0, 1.4)], segments=32)
        s = geo.boolean_diff(geo.temp_object(s, "hinge_screw"),
                             geo.pozi_cutters(1.4, radius=r * 0.62, depth=1.0, wing=r * 0.3, ticks=False))
        geo.transform(s, Matrix.Translation((11.0, 0, z)) @ Matrix.Rotation(math.radians(-90), 4, "Y"))
        parts.append(s)
    return geo.finish(geo.join(parts), "hinge", smooth_angle=40), ["nickel"]


def _outline(inside, n=192, far=80.0):
    """Polar radii, for geo.loft_polar, of a flat shape that surrounds the axis and can be seen
    whole from it: inside(x, y) says whether a point belongs to the shape."""
    out = []
    for i in range(n):
        c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
        lo, hi = 0.0, far
        for _ in range(36):
            mid = (lo + hi) / 2
            if inside(mid * c, mid * s):
                lo = mid
            else:
                hi = mid
        out.append(lo)
    return out


def _slot_d(x, y, half_w, half_l):
    """Distance to the edge of a slot with round ends, long way along Y (negative inside)."""
    return math.hypot(x, max(abs(y) - (half_l - half_w), 0.0)) - half_w


def _pad_d(x, y, hx, hy, r):
    """Distance to the edge of a rectangle with rounded corners (negative inside)."""
    qx, qy = abs(x) - (hx - r), abs(y) - (hy - r)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def make_hinge_plate():
    """Cruciform mounting plate, the kind a clip-on hinge arm snaps onto. Origin on the cabinet
    side, local +X to the front, the two screws along Y.

    Two parts, as on the real thing. A cross stamped from sheet steel: the wings carry the screws
    in slots, the tongue runs front to back. On the tongue, a die-cast body: the ramp the arm
    rides up, the rails its claws hold, the notch its latch drops into, and the screw that sets
    the door in and out."""
    P = profiles.HINGE_PLATE
    t = P["t"]
    ww, wl = P["wing"]
    x0, x1, tw = P["tongue"]
    b0, b1, bw, top = P["body"]
    cx, cb = (x0 + x1) / 2, (b0 + b1) / 2

    def cross(d):
        return lambda x, y: min(_slot_d(x, y, ww / 2, wl / 2),
                                _pad_d(x - cx, y, (x1 - x0) / 2, tw / 2, 2.2)) < -d

    # the stamping: the punch leaves the upper edge rolled over, the lower one square
    base = geo.loft_polar([(_outline(cross(0.0)), 0.0), (_outline(cross(0.0)), t - 0.45),
                           (_outline(cross(0.13)), t - 0.14), (_outline(cross(0.42)), t)])
    sw, sl = P["slot"]
    slots = []
    for y in (-P["pitch"] / 2, P["pitch"] / 2):
        def hole(d):
            return _outline(lambda x, yy: _slot_d(x, yy, sw / 2, sl / 2) < d, n=64, far=12.0)
        cut = geo.loft_polar([(hole(0.0), -0.5), (hole(0.0), t - 0.3), (hole(0.3), t), (hole(0.3), t + 0.6)])
        bmesh.ops.translate(cut, vec=(0, y, 0), verts=cut.verts)
        slots.append(geo.temp_object(geo.set_mat(cut, 0), "plate_slot"))
    base = geo.boolean_diff(geo.temp_object(geo.set_mat(base, 0), "plate_base"), slots, slots=3)

    # the body: cast with draft, every outer edge rounded by the die
    def pad(d):
        return _outline(lambda x, y: _pad_d(x - cb, y, (b1 - b0) / 2, bw / 2, 1.6) < -d)

    body = geo.loft_polar([(pad(0.0), t - 0.05), (pad(0.22), top - 1.1), (pad(0.42), top - 0.4), (pad(0.95), top)])
    cuts = []
    # the ramp at the front
    slope = math.atan2(3.0, 8.5)
    cuts.append(geo.transform(geo.box((-2.0, -bw, 0.0), (14.0, bw, 6.0)),
                              Matrix.Translation((b1 - 8.5, 0.0, top + 0.01)) @ Matrix.Rotation(slope, 4, "Y")))
    # the latch notch across the back
    cuts.append(geo.box((b0 + 3.4, -bw, top - 2.2), (b0 + 5.8, bw, top + 1.0)))
    # the rails along both flanks
    for sy in (-1.0, 1.0):
        y_in = sy * (bw / 2 - 1.15)
        cuts.append(geo.box((b0 + 8.0, min(y_in, sy * bw), t + 1.3), (b1 - 6.0, max(y_in, sy * bw), t + 2.5)))
    # the pocket of the adjusting screw
    sx = cb + 1.5
    pocket = geo.cylinder(3.7, top - 1.3, top + 1.0, segments=48)
    bmesh.ops.translate(pocket, vec=(sx, 0, 0), verts=pocket.verts)
    cuts.append(pocket)
    body = geo.boolean_diff(geo.temp_object(geo.set_mat(body, 1), "plate_body"),
                            [geo.temp_object(geo.set_mat(c, 1), "plate_cut") for c in cuts], slots=3)

    # the adjusting screw, its head just under the top of the body
    zs = top - 0.25
    head = geo.lathe([(0, top - 1.35), (3.25, top - 1.35), (3.25, zs - 0.35), (2.9, zs), (0, zs)], segments=64)
    head = geo.boolean_diff(geo.temp_object(geo.set_mat(head, 2), "plate_screw"),
                            geo.pozi_cutters(zs, radius=2.0, depth=1.5, wing=0.95, mat=2), slots=3)
    bmesh.ops.translate(head, vec=(sx, 0, 0), verts=head.verts)
    # the rivet that holds the body on the tongue
    rivet = geo.lathe([(0, top - 2.25), (1.7, top - 2.25), (1.7, top - 1.95), (1.25, top - 1.6), (0, top - 1.5)],
                      segments=32)
    bmesh.ops.translate(rivet, vec=(b0 + 4.6, 0, 0), verts=rivet.verts)
    bm = geo.join([base, body, head, geo.set_mat(rivet, 2)])
    return geo.finish(bm, "hinge_plate", smooth_angle=40), ["nickel_sheet", "zinc", "steel"]


# ---------------------------------------------------------------- drawer slide (three members)
def _rolled(points, radius=0.55, seg=3):
    """A section drawn with square corners, as roll forming leaves it: every bend gets a radius."""
    out, n = [], len(points)
    for i in range(n):
        a, b, c = Vector(points[i - 1]), Vector(points[i]), Vector(points[(i + 1) % n])
        u, v = (a - b), (c - b)
        lu, lv = u.length, v.length
        u, v = u / lu, v / lv
        half = math.acos(max(-1.0, min(1.0, u.dot(v)))) / 2
        d = min(radius / math.tan(half), 0.45 * lu, 0.45 * lv)
        r = d * math.tan(half)
        centre = b + (u + v).normalized() * (r / math.sin(half))
        p0, p1 = b + u * d - centre, b + v * d - centre
        sweep = math.atan2(p0.x * p1.y - p0.y * p1.x, p0.dot(p1))
        for k in range(seg + 1):
            ang = sweep * k / seg
            out.append((centre.x + p0.x * math.cos(ang) - p0.y * math.sin(ang),
                        centre.y + p0.x * math.sin(ang) + p0.y * math.cos(ang)))
    return out


def _slots_x(xs, half_w, half_l, z0, z1, mat):
    """Cutters: slots with round ends, long way along X, through a web between z0 and z1."""
    radii = _outline(lambda x, y: _slot_d(y, x, half_w, half_l) < 0.0, n=48, far=2 * half_l)
    out = []
    for x in xs:
        cut = geo.loft_polar([(radii, z0), (radii, z1)])
        bmesh.ops.translate(cut, vec=(x, 0, 0), verts=cut.verts)
        out.append(geo.temp_object(geo.set_mat(cut, mat), "slide_slot"))
    return out


def _balls(x, ys, z, d=2.6, mat=1):
    """The first ball of each cage, where the members end and the races can be looked into."""
    out = []
    for y in ys:
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=10, radius=d / 2)
        bmesh.ops.translate(b, vec=(x, y, z), verts=b.verts)
        out.append(geo.set_mat(b, mat))
    return out


SLIDE_SCREWS = (-143.0, -15.0, 145.0)      # where the cabinet member is screwed down, from its middle


def make_slide_outer(length=350.0):
    """Cabinet member: a channel rolled from zinc plated strip, open towards the drawer. Lies
    along X, its web on the panel."""
    h = 22.5
    pts = [(-h, 0), (h, 0), (h, 12.7), (h - 3.0, 12.7), (h - 3.0, 11.5), (h - 1.2, 11.5), (h - 1.2, 1.2),
           (-h + 1.2, 1.2), (-h + 1.2, 11.5), (-h + 3.0, 11.5), (-h + 3.0, 12.7), (-h, 12.7)]
    bm = geo.set_mat(geo.prism(_rolled(pts), -length / 2, length / 2), 0)
    return geo.finish(bm, "slide_outer", smooth_angle=40), ["zinc_steel", "steel", "black_plastic"]


def make_slide_mid(length=350.0):
    """Middle member. Its web is slotted where the cabinet member's screws are, so they can be
    driven with the slide in one piece; the front carries the black catch that holds the drawer
    shut, and the first balls of the outer races show at the end."""
    h = 18.6
    pts = [(-h, 2.4), (h, 2.4), (h, 10.6), (h - 2.6, 10.6), (h - 2.6, 9.5), (h - 1.1, 9.5), (h - 1.1, 3.5),
           (-h + 1.1, 3.5), (-h + 1.1, 9.5), (-h + 2.6, 9.5), (-h + 2.6, 10.6), (-h, 10.6)]
    web = geo.temp_object(geo.set_mat(geo.prism(_rolled(pts), -length / 2, length / 2), 0), "slide_mid")
    cuts = _slots_x(SLIDE_SCREWS, 5.2, 13.0, 1.9, 4.0, 0)            # over the screws
    cuts += _slots_x((-79.0, 65.0), 4.0, 20.0, 1.9, 4.0, 0)          # and two to save steel
    bm = geo.boolean_diff(web, cuts, slots=3)
    # narrow and low enough for the drawer member, and the lever under its web, to run over it
    catch = geo.rounded_box((13.0, 22.0, 4.5), radius=1.2, segments=2)
    bmesh.ops.translate(catch, vec=(-length / 2 + 7.5, 0, 3.5 + 2.25), verts=catch.verts)
    race = h + 1.35                                                   # between this member and the outer one
    parts = [bm, geo.set_mat(catch, 2)] + _balls(-length / 2 + 2.6, (-race, race), 6.5)
    for y in (-race, race):                                           # the cage behind the ball
        cage = geo.box((-length / 2 + 5.0, y - 0.5, 4.2), (-length / 2 + 120.0, y + 0.5, 8.8))
        parts.append(geo.set_mat(cage, 2))
    return geo.finish(geo.join(parts), "slide_mid", smooth_angle=40), ["zinc_steel", "steel", "black_plastic"]


def make_slide_inner(length=350.0):
    """Drawer member: the narrow channel screwed to the box side, open towards the cabinet, with
    the black lever that lets the drawer be lifted out. The rear one of its three screw slots
    keeps clear of the lever, or no driver would reach the screw."""
    h = 14.8
    pts = [(-h, 12.7), (h, 12.7), (h, 4.6), (h - 2.4, 4.6), (h - 2.4, 5.7), (h - 1.1, 5.7), (h - 1.1, 11.6),
           (-h + 1.1, 11.6), (-h + 1.1, 5.7), (-h + 2.4, 5.7), (-h + 2.4, 4.6), (-h, 4.6)]
    web = geo.temp_object(geo.set_mat(geo.prism(_rolled(pts), -length / 2, length / 2), 0), "slide_inner")
    bm = geo.boolean_diff(web, _slots_x(spec.SLIDE_BOX_SLOTS, 2.4, 5.0, 11.1, 13.2, 0), slots=3)
    lever = geo.rounded_box((46.0, 9.0, 3.2), radius=1.0, segments=2)
    bmesh.ops.translate(lever, vec=(length / 2 - 62.0, 0, 11.6 - 1.6), verts=lever.verts)
    race = h + 1.35
    parts = [bm, geo.set_mat(lever, 2)] + _balls(-length / 2 + 2.6, (-race, race), 8.2)
    return geo.finish(geo.join(parts), "slide_inner", smooth_angle=40), ["zinc_steel", "steel", "black_plastic"]


# ---------------------------------------------------------------- cable grommet
def make_grommet(hole=60.0, panel=6.0):
    r = hole / 2
    bm = geo.lathe([(r - 4.0, 2.2), (r + 5.0, 2.2), (r + 5.0, 0.6), (r + 4.4, 0.0), (r - 0.2, 0.0),
                    (r - 0.2, -panel - 1.0), (r - 4.0, -panel - 1.0)], segments=72, closed=True)
    return geo.finish(bm, "grommet", smooth_angle=40), ["black_plastic"]
