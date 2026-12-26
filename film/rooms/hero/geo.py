"""Mesh helpers. Everything is built in millimetres and scaled to metres at the end."""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

MM = 0.001
TAU = math.tau


# ---------------------------------------------------------------- object plumbing
def link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def finish(bm, name, smooth_angle=35.0, scale=MM):
    """bmesh (mm) -> Mesh (m), smooth shaded with sharp edges above smooth_angle."""
    if scale != 1.0:
        bmesh.ops.scale(bm, vec=(scale, scale, scale), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shade(bm, smooth_angle)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def shade(bm, smooth_angle=35.0):
    lim = math.radians(smooth_angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < lim
        else:
            e.smooth = False


def temp_object(bm, name="tmp"):
    """Unscaled helper object for boolean work (mesh stays in mm)."""
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    return ob


_slot_mats: list = []


def _placeholders(n):
    while len(_slot_mats) < n:
        _slot_mats.append(bpy.data.materials.new(f"_slot{len(_slot_mats)}"))
    return _slot_mats[:n]


def boolean_diff(target, cutters, solver="EXACT", slots=0):
    """Subtract cutter objects from target (all unscaled, identity transforms).
    Returns a new bmesh with the result; removes the helper objects.
    slots > 0 gives every mesh that many placeholder material slots, so the material index
    of the cutter faces survives into the result (walls of a hole get their own material)."""
    if slots:
        for ob in [target, *cutters]:
            if not ob.data.materials:
                for m in _placeholders(slots):
                    ob.data.materials.append(m)
    for i, c in enumerate(cutters):
        m = target.modifiers.new(f"b{i}", "BOOLEAN")
        m.operation = "DIFFERENCE"
        m.object = c
        m.solver = solver
        try:
            m.material_mode = "INDEX"
        except Exception:
            pass
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = target.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    for ob in [target, *cutters]:
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data.users == 0:
            bpy.data.meshes.remove(data)
    return bm


def set_mat(bm, index):
    for f in bm.faces:
        f.material_index = index
    return bm


def join(bms):
    """Merge several bmeshes into the first one (keeps material indices)."""
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("j")
        b.to_mesh(me)
        b.free()
        out.from_mesh(me)
        bpy.data.meshes.remove(me)
    return out


def transform(bm, matrix):
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    return bm


# ---------------------------------------------------------------- primitives
def rounded_box(size, radius=1.0, segments=3):
    """Box centred at the origin with rounded edges."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    r = min(radius, min(size) * 0.45)
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, offset_type="OFFSET",
                        segments=segments, profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def box(lo, hi):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    size = [hi[i] - lo[i] for i in range(3)]
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.translate(bm, vec=[(hi[i] + lo[i]) / 2 for i in range(3)], verts=bm.verts)
    return bm


def cylinder(radius, z0, z1, segments=48, radius2=None):
    """Closed cylinder (or cone frustum) along Z."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius, radius2=radius if radius2 is None else radius2,
                          depth=abs(z1 - z0))
    bmesh.ops.translate(bm, vec=(0, 0, (z0 + z1) / 2), verts=bm.verts)
    return bm


def lathe(profile, segments=48, closed=False):
    """Revolve a list of (r, z) points around Z. Points with r == 0 become poles.
    The profile is used as given: add your own chamfer points. closed=True joins the
    last point back to the first (a tube or ring cross-section)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-9:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(TAU * i / segments),
                                        r * math.sin(TAU * i / segments), z))
                          for i in range(segments)])
    pairs = list(zip(rings[:-1], rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(segments):
            j = (i + 1) % segments
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    if not closed:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def prism(points, x0, x1):
    """Extrude a closed 2D polygon given as (y, z) points along X from x0 to x1."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in points]
    b = [bm.verts.new((x1, y, z)) for y, z in points]
    n = len(points)
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def arc_slab(r0, r1, z0, z1, a0, a1, segments=24):
    """Closed annular sector between radii r0..r1, heights z0..z1, angles a0..a1 (degrees)."""
    bm = bmesh.new()
    cols = []
    for i in range(segments + 1):
        a = math.radians(a0 + (a1 - a0) * i / segments)
        c, s = math.cos(a), math.sin(a)
        cols.append([bm.verts.new((r0 * c, r0 * s, z0)), bm.verts.new((r1 * c, r1 * s, z0)),
                     bm.verts.new((r1 * c, r1 * s, z1)), bm.verts.new((r0 * c, r0 * s, z1))])
    for a, b in zip(cols[:-1], cols[1:]):
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(cols[0])
    bm.faces.new(list(reversed(cols[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def frustum(half_bottom, half_top, z0, z1):
    """Rectangular frustum: (hx, hy) at z0 and at z1."""
    bm = bmesh.new()
    v = []
    for (hx, hy), z in ((half_bottom, z0), (half_top, z1)):
        v += [bm.verts.new((-hx, -hy, z)), bm.verts.new((hx, -hy, z)),
              bm.verts.new((hx, hy, z)), bm.verts.new((-hx, hy, z))]
    bm.faces.new(v[0:4][::-1])
    bm.faces.new(v[4:8])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((v[i], v[j], v[4 + j], v[4 + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def pozi_cutters(z_top, radius=2.3, depth=2.6, wing=1.2, ticks=True, mat=None):
    """Cutter objects for a Pozidriv style cross recess opening at z_top (pointing down -Z).
    ticks: the four hairlines between the arms that tell a Pozidriv from a Phillips: short,
    shallow, each starting off the centre. mat: material index for the cut faces."""
    cutters = []
    for ang in (0.0, 90.0):
        bm = frustum((radius * 0.45, wing * 0.28), (radius, wing * 0.5), z_top - depth, z_top + 0.4)
        transform(bm, Matrix.Rotation(math.radians(ang), 4, "Z"))
        cutters.append(bm)
    # the punch that forms the recess is a cone with four wings: the cone is its centre
    cutters.append(cylinder(radius * 0.19, z_top - depth * 0.985, z_top + 0.4, segments=32, radius2=radius * 0.52))
    if ticks:
        w, d = 0.062 * radius, 0.035 * radius
        for ang in (45.0, 135.0, 225.0, 315.0):
            bm = prism([(-w, z_top + 0.2), (w, z_top + 0.2), (w * 0.25, z_top - d), (-w * 0.25, z_top - d)],
                       radius * 0.50, radius * 0.97)
            transform(bm, Matrix.Rotation(math.radians(ang), 4, "Z"))
            cutters.append(bm)
    out = []
    for i, bm in enumerate(cutters):
        if mat is not None:
            set_mat(bm, mat)
        out.append(temp_object(bm, "pz" if i < 3 else "pzt"))
    return out


def loft_polar(rings):
    """Closed solid through stacked outlines. rings: [(radii, z), ...] from the bottom up; every
    outline is a list of polar radii at evenly spaced angles from +X, all the same length.
    Both ends are closed with a fan from the axis, so each outline must surround the axis."""
    bm = bmesh.new()
    n = len(rings[0][0])
    cs = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n)]
    vs = [[bm.verts.new((r * cs[i][0], r * cs[i][1], z)) for i, r in enumerate(radii)] for radii, z in rings]
    for a, b in zip(vs[:-1], vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring, z, down in ((vs[0], rings[0][1], True), (vs[-1], rings[-1][1], False)):
        c = bm.verts.new((0.0, 0.0, z))
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((c, ring[j], ring[i]) if down else (c, ring[i], ring[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def extrude_z(points, z0, z1):
    """Extrude a closed 2D polygon given as (x, y) points along Z from z0 to z1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in points]
    b = [bm.verts.new((x, y, z1)) for x, y in points]
    n = len(points)
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def thread(core_r, crest_r, pitch, z_top, length, n_theta=32, k=10, flank=0.3,
           taper_len=0.0, tip_frac=0.25, runout_turns=0.75):
    """Helical thread surface from z_top down to z_top - length.

    The grid follows the helix, so the crest is a clean continuous edge. Returns a bmesh
    holding the thread skin only; the caller adds a slightly thinner solid core under it.
    """
    bm = bmesh.new()
    z_tip = z_top - length
    turns = length / pitch + 1.0
    n_i = int(math.ceil(turns * n_theta))
    depth = crest_r - core_r

    def vert(i, kk):
        s = i / n_theta
        z = z_tip - pitch + pitch * (s + kk / k)
        u = kk / k
        h = max(0.0, 1.0 - abs(u - 0.5) / flank)
        # fade the thread in and out at both ends
        zc = min(max(z, z_tip), z_top)
        fade = min(1.0, (zc - z_tip) / (pitch * runout_turns), (z_top - zc) / (pitch * runout_turns))
        fade = max(0.0, fade)
        fade = fade * fade * (3 - 2 * fade)
        r = core_r + depth * h * fade
        if taper_len > 0 and zc < z_tip + taper_len:
            f = tip_frac + (1 - tip_frac) * (zc - z_tip) / taper_len
            r *= f
        a = TAU * s
        return bm.verts.new((r * math.cos(a), r * math.sin(a), zc))

    grid = [[vert(i, kk) for kk in range(k)] for i in range(n_i + 1)]

    def get(i, kk):
        if kk < k:
            return grid[i][kk] if i <= n_i else None
        return grid[i + n_theta][0] if i + n_theta <= n_i else None

    for i in range(n_i):
        for kk in range(k):
            vs = (get(i, kk), get(i + 1, kk), get(i + 1, kk + 1), get(i, kk + 1))
            if None in vs:
                continue
            try:
                bm.faces.new(vs)
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # make sure normals point outwards (away from the axis)
    flip = [f for f in bm.faces
            if f.normal.x * f.calc_center_median().x + f.normal.y * f.calc_center_median().y < 0]
    if len(flip) > len(bm.faces) / 2:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def orient(into, xdir):
    """Rotation taking local -Z to `into` and local +X to `xdir` (made perpendicular)."""
    z = -Vector(into).normalized()
    x = Vector(xdir)
    x = (x - z * x.dot(z))
    if x.length < 1e-6:
        x = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
        x = (x - z * x.dot(z))
    x.normalize()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed()
    return m.to_4x4()
