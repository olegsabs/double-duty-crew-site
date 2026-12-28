"""Procedural materials for the DD-01 film. No image textures: everything is object-space,
so the grain is glued to each part while it flies and runs through the solid like real wood."""
from __future__ import annotations

import os

import bpy

import spec

_made: dict = {}


class G:
    """Tiny node-graph builder."""

    def __init__(self, tree):
        self.t = tree
        self.x = 0

    def add(self, kind, attrs=None, **inputs):
        n = self.t.nodes.new(kind)
        self.x += 180
        n.location = (self.x, 0)
        for k, v in (attrs or {}).items():
            setattr(n, k, v)
        for k, v in inputs.items():
            self.set(n, k, v)
        return n

    def set(self, node, key, value):
        sock = self._in(node, key)
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, sock)
        elif isinstance(value, bpy.types.Node):
            self.t.links.new(value.outputs[0], sock)
        else:
            sock.default_value = value

    @staticmethod
    def _in(node, key):
        if isinstance(key, int):
            return node.inputs[key]
        if key.startswith("i") and key[1:].isdigit():
            return node.inputs[int(key[1:])]
        name = key.replace("_", " ")
        for s in node.inputs:
            if s.name == name or s.identifier == key:
                return s
        raise KeyError(f"{node.bl_idname}: no input {key!r} in {[s.name for s in node.inputs]}")

    # shorthands -------------------------------------------------
    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.add("ShaderNodeMath", {"operation": op, "use_clamp": clamp})
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.set(n, i, v)
        return n.outputs[0]

    def vmath(self, op, a, b=None, scale=None):
        n = self.add("ShaderNodeVectorMath", {"operation": op})
        self.set(n, 0, a)
        if b is not None:
            self.set(n, 1, b)
        if scale is not None:
            self.set(n, "Scale", scale)
        return n.outputs[1] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs[0]

    def sep(self, v):
        return self.add("ShaderNodeSeparateXYZ", i0=v).outputs

    def comb(self, x=0.0, y=0.0, z=0.0):
        return self.add("ShaderNodeCombineXYZ", i0=x, i1=y, i2=z).outputs[0]

    def noise(self, vec, scale, detail=2.0, rough=0.5, dims="3D"):
        n = self.add("ShaderNodeTexNoise", {"noise_dimensions": dims})
        self.set(n, "Vector", vec)
        self.set(n, "Scale", scale)
        self.set(n, "Detail", detail)
        self.set(n, "Roughness", rough)
        return n.outputs[0]

    def ramp(self, fac, stops, interp="LINEAR"):
        n = self.add("ShaderNodeValToRGB")
        n.color_ramp.interpolation = interp
        els = n.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (pos, col) in zip(els, stops):
            e.position = pos
            e.color = (*col, 1.0) if len(col) == 3 else col
        self.set(n, 0, fac)
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.add("ShaderNodeMix", {"data_type": "RGBA"})
        self.set(n, 0, fac)
        self.set(n, 6, a)
        self.set(n, 7, b)
        return n.outputs[2]

    def mul(self, col, val):
        """Colour times a scalar or another colour."""
        n = self.add("ShaderNodeMix", {"data_type": "RGBA", "blend_type": "MULTIPLY"})
        self.set(n, 0, 1.0)
        self.set(n, 6, col)
        self.set(n, 7, (val, val, val, 1.0) if isinstance(val, (int, float)) else val)
        return n.outputs[2]

    def mixf(self, fac, a, b):
        n = self.add("ShaderNodeMix", {"data_type": "FLOAT"})
        self.set(n, 0, fac)
        self.set(n, 2, a)
        self.set(n, 3, b)
        return n.outputs[0]

    def maprange(self, v, a, b, c=0.0, d=1.0, smooth=False):
        n = self.add("ShaderNodeMapRange", {"interpolation_type": "SMOOTHSTEP" if smooth else "LINEAR"})
        self.set(n, 0, v)
        self.set(n, 1, a)
        self.set(n, 2, b)
        self.set(n, 3, c)
        self.set(n, 4, d)
        return n.outputs[0]


# X-ray: with DD_XRAY=1 every wooden material can fade to a ghost of itself. An object's own
# "xray" property (0..1, animated) says how far: at 1 the wood is GHOST[0] opaque where it faces
# the lens and GHOST[1] where it turns away, so panels read as smoked glass with drawn edges and
# the metal inside them stands in the light. At 0 the material is exactly what it is without the flag.
XRAY = os.environ.get("DD_XRAY") == "1"
GHOST = (0.05, 0.42)


def _new(name, ghost=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    g = G(t)
    out = g.add("ShaderNodeOutputMaterial")
    bsdf = g.add("ShaderNodeBsdfPrincipled")
    if ghost and XRAY:
        x = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "xray"}).outputs["Fac"]
        facing = g.add("ShaderNodeLayerWeight", Blend=0.3).outputs["Facing"]
        keep = g.maprange(facing, 0.0, 1.0, GHOST[0], GHOST[1])
        solid = g.math("SUBTRACT", 1.0, g.math("MULTIPLY", x, g.math("SUBTRACT", 1.0, keep)), clamp=True)
        mix = g.add("ShaderNodeMixShader")
        t.links.new(solid, mix.inputs[0])
        t.links.new(g.add("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        t.links.new(bsdf.outputs[0], mix.inputs[2])
        t.links.new(mix.outputs[0], out.inputs[0])
    else:
        t.links.new(bsdf.outputs[0], out.inputs[0])
    return m, g, bsdf


def _obj_coords(g, perm="xyz", use_offset=True):
    """Object-space position in metres, plus the per-object 'grain_offset' property so that
    neighbouring fronts share one continuous sheet of veneer. perm reorders the axes into
    (along grain, across the face, through the thickness)."""
    tc = g.add("ShaderNodeTexCoord")
    p = tc.outputs["Object"]
    if use_offset:
        at = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "grain_offset"})
        p = g.vmath("ADD", p, at.outputs["Vector"])
    s = g.sep(p)
    idx = {"x": 0, "y": 1, "z": 2}
    return g.comb(s[idx[perm[0]]], s[idx[perm[1]]], s[idx[perm[2]]]), tc


def _tangent(g, axis):
    v = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    n = g.add("ShaderNodeVectorTransform", {"vector_type": "VECTOR", "convert_from": "OBJECT",
                                            "convert_to": "WORLD"})
    n.inputs["Vector"].default_value = v
    return n.outputs["Vector"]


# ---------------------------------------------------------------- wood
# Colours are linear. Lengths are metres.
WALNUT = dict(
    dark=(0.028, 0.0118, 0.0060), mid=(0.092, 0.0425, 0.0190), light=(0.196, 0.101, 0.046),
    ring_w=0.0026, leaf_w=0.22, pith=0.150, cone=0.032, wander=0.016, warp=0.0030, ring_var=1.4,
    line=0.12, band=0.34, grad=0.0, streak=0.36, zone=0.24, fibre=0.15, pore=1.0, rough=(0.34, 0.48),
    coat=0.20, seed=0.0,
)
BEECH = dict(
    dark=(0.42, 0.25, 0.12), mid=(0.58, 0.38, 0.20), light=(0.70, 0.50, 0.29),
    ring_w=0.0016, leaf_w=50.0, pith=0.0, cone=0.0, wander=0.0, warp=0.0006, ring_var=0.6,
    line=0.22, grad=0.10, streak=0.20, fibre=0.20, pore=0.35, rough=(0.55, 0.70), coat=0.0, seed=3.0,
)
BIRCH = dict(
    dark=(0.290, 0.198, 0.103), mid=(0.422, 0.310, 0.184), light=(0.504, 0.394, 0.253),
    # the year lines stay faint and straight: a sheet lying flat cuts them at a grazing angle, and any wander
    # turns them into broad zigzags that read as water stains. The figure is fibre and pore.
    ring_w=0.0042, leaf_w=0.30, pith=0.22, cone=0.02, wander=0.02, warp=0.0012, ring_var=1.5,
    line=0.12, band=0.06, grad=0.10, streak=0.42, fibre=0.42, pore=0.40, rough=(0.42, 0.55), coat=0.10, seed=7.0,
)


def wood(name, perm="xyz", grain_axis="x", params=WALNUT, radial=False, ply_axis=None,
         use_offset=True):
    """Sliced-log wood. perm maps object axes to (along grain, across the face, through the
    thickness). The face is a plane cut `pith` metres away from the heart of a slightly
    conical log, which is what gives flat-cut veneer its cathedrals; leaves are book-matched
    every leaf_w. radial=True puts the heart on the grain axis instead (turned legs, dowels)."""
    if name in _made:
        return _made[name]
    P = params
    m, g, bsdf = _new(name, ghost=not radial)
    p, tc = _obj_coords(g, perm, use_offset=use_offset and not radial)
    seed = g.comb(P["seed"] * 1.37, P["seed"] * 0.71 + P.get("pith_y", 0.0), P["seed"] * 2.3 + P.get("pith_z", 0.0))
    p = g.vmath("ADD", p, seed)
    if radial:
        # every turned part is cut from a different place in the board
        rnd_ob = g.add("ShaderNodeObjectInfo").outputs["Random"]
        p = g.vmath("ADD", p, g.comb(g.math("MULTIPLY", rnd_ob, 3.0), g.math("MULTIPLY", rnd_ob, 0.013),
                                     g.math("MULTIPLY", rnd_ob, -0.009)))
    x, y, z = g.sep(p)

    # the fibre direction wanders slowly, so no line is ever dead straight
    wn = g.noise(g.vmath("MULTIPLY", p, g.comb(0.85, 2.6, 2.6)), 1.0, 2.0, 0.5)
    y = g.math("ADD", y, g.math("MULTIPLY", g.math("SUBTRACT", wn, 0.5), P["wander"] * 2.0))
    w2 = g.noise(g.vmath("MULTIPLY", p, g.comb(5.0, 55.0, 55.0)), 1.0, 2.0, 0.5)
    warp = g.math("MULTIPLY", g.math("SUBTRACT", w2, 0.5), P["warp"])

    if radial:
        r = g.math("SQRT", g.math("ADD", g.math("POWER", y, 2.0), g.math("POWER", z, 2.0)))
        leaf_id = 0.0
    else:
        # book-matched veneer leaves: mirror the across coordinate every leaf
        u = g.math("DIVIDE", g.math("ADD", y, P.get("leaf_shift", 0.0)), P["leaf_w"] * 2.0)
        tri = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", u), 0.5))
        yl = g.math("SUBTRACT", g.math("MULTIPLY", tri, P["leaf_w"] * 2.0), P["leaf_w"] * 0.5)
        leaf_id = g.math("FLOOR", g.math("ADD", g.math("MULTIPLY", u, 2.0), 0.5))
        zz = g.math("ADD", z, P["pith"])
        ys = g.math("ADD", yl, P.get("pith_side", 0.0))
        r = g.math("SQRT", g.math("ADD", g.math("POWER", ys, 2.0), g.math("POWER", zz, 2.0)))
    rr = g.math("ADD", g.math("SUBTRACT", r, g.math("MULTIPLY", x, P["cone"])), warp)
    # years differ: some rings are tight, some wide
    var = g.noise(g.comb(g.math("MULTIPLY", rr, 46.0), 0.0, 0.0), 1.0, 1.0, 0.5)
    ringc = g.math("ADD", g.math("DIVIDE", rr, P["ring_w"]),
                   g.math("MULTIPLY", g.math("SUBTRACT", var, 0.5), P["ring_var"] * 2.0))
    ring_id = g.math("FLOOR", ringc)
    s = g.math("FRACT", ringc)
    # late wood: darkens toward the end of the year, then returns softly (no hard step at any zoom)
    line = g.math("MULTIPLY", g.math("POWER", s, 3.0),
                  g.math("SUBTRACT", 1.0, g.maprange(s, 0.80, 1.0, 0.0, 1.0, smooth=True)))
    line = g.math("MULTIPLY", line, 2.6)
    rnd = g.add("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, W=ring_id).outputs[0]
    lrn = g.add("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"},
                W=g.math("ADD", leaf_id, 11.3) if not radial else 4.2).outputs[0]
    streak = g.noise(g.vmath("MULTIPLY", p, g.comb(0.45, 13.0, 13.0)), 1.0, 3.0, 0.55)
    fibre = g.noise(g.vmath("MULTIPLY", p, g.comb(3.5, 420.0, 420.0)), 1.0, 2.0, 0.6)
    zone = g.noise(g.vmath("MULTIPLY", p, g.comb(0.22, 4.2, 4.2)), 1.0, 2.0, 0.5)   # heart to sap, slowly
    mid_s = g.noise(g.vmath("MULTIPLY", p, g.comb(1.1, 58.0, 58.0)), 1.0, 2.0, 0.55)
    # colour bands a few years wide. They live in ring space, so they bend with the figure,
    # and they are what the eye reads from across a room, where single year lines blur away.
    band = g.noise(g.comb(g.math("MULTIPLY", rr, 95.0), g.math("MULTIPLY", x, 0.35), 0.0), 1.0, 2.0, 0.55)
    band2 = g.noise(g.comb(g.math("MULTIPLY", rr, 31.0), g.math("MULTIPLY", x, 0.20), 7.3), 1.0, 1.0, 0.5)

    def term(v, amp, centre=0.5):
        return g.math("MULTIPLY", g.math("SUBTRACT", v, centre), amp)

    tone = g.math("SUBTRACT", 0.60, g.math("MULTIPLY", line, P["line"]))
    for v, amp in ((streak, P["streak"] * 1.6), (zone, P.get("zone", 0.0) * 1.6), (mid_s, P["streak"] * 0.22),
                   (band, P.get("band", 0.0)), (band2, P.get("band", 0.0) * 0.7), (fibre, P["fibre"]),
                   (lrn, 0.07)):
        tone = g.math("ADD", tone, term(v, amp))
    tone = g.math("ADD", tone, 0.0, clamp=True)
    col = g.ramp(tone, [(0.0, P["dark"]), (0.5, P["mid"]), (1.0, P["light"])], "B_SPLINE")

    # pores: dark dashes along the grain, a long sparse family and a short dense one
    po1 = g.noise(g.vmath("MULTIPLY", p, g.comb(60.0, 2400.0, 2400.0)), 1.0, 1.0, 0.5)
    po2 = g.noise(g.vmath("MULTIPLY", p, g.comb(260.0, 5200.0, 5200.0)), 1.0, 0.0, 0.5)
    pore_mask = g.math("MAXIMUM", g.maprange(po1, 0.64, 0.74, 0.0, P["pore"], smooth=True),
                       g.maprange(po2, 0.66, 0.76, 0.0, P["pore"] * 0.8, smooth=True))
    col = g.mix(g.math("MULTIPLY", pore_mask, 0.6), col, (*[c * 0.32 for c in P["dark"]], 1.0))

    if ply_axis is not None:
        # plywood: thin alternating plies show on the edges, the faces keep the veneer
        ax = {"x": 0, "y": 1, "z": 2}[ply_axis]
        raw = g.sep(tc.outputs["Object"])[ax]
        # 1.35 mm plies, and none of them ruled: thickness, tone and line wander, long grain and end
        # grain take turns, and each glue line is a dark hair
        ob_p = tc.outputs["Object"]
        wob = g.noise(g.vmath("MULTIPLY", ob_p, g.comb(*[700.0 if i == ax else 28.0 for i in range(3)])), 1.0, 3.0, 0.6)
        k = g.math("MULTIPLY", g.math("ADD", raw, g.math("MULTIPLY", g.math("SUBTRACT", wob, 0.5), 0.0005)), 1000.0 / 1.35)
        fr = g.math("FRACT", k)
        shade = g.add("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, W=g.math("FLOOR", k)).outputs[0]
        odd = g.math("GREATER_THAN", g.math("FRACT", g.math("MULTIPLY", k, 0.5)), 0.5)
        long_ = g.mix(shade, (*[c * 0.98 for c in P["light"]], 1.0), (*[c * 0.80 for c in P["mid"]], 1.0))
        end_ = g.mix(shade, (*[c * 0.62 for c in P["mid"]], 1.0), (*[c * 0.42 for c in P["mid"]], 1.0))
        speck = g.noise(g.vmath("MULTIPLY", ob_p, g.comb(*[3500.0 if i == ax else 900.0 for i in range(3)])), 1.0, 2.0, 0.6)
        ply_col = g.mul(g.mix(odd, long_, end_), g.math("ADD", 0.72, g.math("MULTIPLY", speck, 0.56)))
        glue = g.math("MAXIMUM", g.maprange(fr, 0.0, 0.07, 1.0, 0.0, smooth=True),
                      g.maprange(fr, 0.93, 1.0, 0.0, 1.0, smooth=True))
        ply_col = g.mix(g.math("MULTIPLY", glue, 0.75), ply_col, (0.045, 0.026, 0.014, 1.0))
        on_face = g.math("GREATER_THAN", g.math("ABSOLUTE", raw), ply_half(ply_axis))
        col = g.mix(on_face, ply_col, col)

    rough = g.maprange(g.math("ADD", fibre, g.math("MULTIPLY", pore_mask, 0.6)), 0.3, 1.1,
                       P["rough"][0], P["rough"][1])
    height = g.math("SUBTRACT", g.math("MULTIPLY", line, 0.12), g.math("MULTIPLY", pore_mask, 1.0))
    bump = g.add("ShaderNodeBump", Strength=0.4 * P.get("relief", 1.0), Distance=0.00010, Height=height)

    g.set(bsdf, "Base Color", col)
    g.set(bsdf, "Roughness", rough)
    g.set(bsdf, "Normal", bump.outputs[0])
    g.set(bsdf, "Specular IOR Level", 0.5)
    g.set(bsdf, "Anisotropic", 0.3)
    g.set(bsdf, "Tangent", _tangent(g, grain_axis))
    g.set(bsdf, "Coat Weight", P["coat"])
    g.set(bsdf, "Coat Roughness", 0.2)
    _made[name] = m
    return m


# ---------------------------------------------------------------- veneer from a scanned sheet
# The sheets are generated flat scans (Nano Banana 3) of walnut veneer, 2986 x 1280 px each.
# The scan carries the figure the eye reads from across the room; pores and fibres stay
# procedural, so a macro of a dowel hole is as sharp as the wide shot.
TEX_DIR = os.environ.get("DD_TEX") or os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "tex")
SHEET = (1.8, 1.8 * 1280.0 / 2986.0)                        # metres covered by one scan
# The top and both sides are cut from ONE leaf, the way a cabinet maker wraps a case: 382 mm up the
# left side, 18 mm of edge, 1600 mm of top, 18 mm of edge, 382 mm down the right side. Every line
# of the figure turns both corners. Along the grain the leaf is laid 2.4 m long.
WRAP = (2.4, SHEET[1])
WRAP_ACROSS = 0.31                                          # where the 420 mm depth sits on the leaf's 772 mm
TONE = (0.205, 0.106, 0.066)                                # linear mean every sheet is brought to: one log, one tone
# Close-up detail: a macro scan of the same wood, 200 mm x 86 mm, reduced to pores, growth lines
# and ray flecks (tools/make_micro.py). It is tiled, and it only exists near the camera.
MICRO = (0.20, 0.20 * 1280.0 / 2986.0)
# Metres from the camera. The film works at 0.4 to 2 m from the wood for most of its length, and there
# the leaf on its own shows its finest line, 0.6 mm, several times a real pore: fat smeared streaks. So
# the macro scan and the smoothed leaf under it hold for the whole working distance.
MICRO_NEAR, MICRO_FAR = 1.2, 3.0                            # the macro scan: full detail .. none
SOFT_NEAR, SOFT_FAR = 0.70, 2.0                             # the smoothed leaf takes over inside this range
VENEER = dict(oil=1.45, sat=1.0, gain=1.0, fibre=0.10, pore=1.0, rough=(0.30, 0.44), coat=0.12,
              coat_rough=0.24, relief=0.5, micro=1.0, micro_relief=0.45)
for _kv in filter(None, os.environ.get("DD_VENEER", "").split(",")):      # look development: DD_VENEER="coat=0.1,oil=1.4"
    _k, _v = _kv.split("=")
    VENEER[_k.strip()] = float(_v)
_tones = {}


def tex_path(name):
    return os.path.abspath(os.path.join(TEX_DIR, name))


def _image(path, space="sRGB"):
    img = bpy.data.images.get(os.path.basename(path)) or bpy.data.images.load(path)
    img.colorspace_settings.name = space
    return img


def sheet_stats(path, target=TONE):
    """What a cabinet maker reads off a leaf before cutting it.
    tone: per channel gain that brings the scan's mean linear colour to the target, so sheets
          generated on different days still read as leaves of one log.
    quiet: height (0..1 from the bottom) of the calmest band of the leaf, free of streaks, where
          the edge banding strips are cut."""
    if path not in _tones:
        import numpy as np
        img = _image(path)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)[::5, ::7, :3].astype(np.float64)
        if not img.is_float:                                 # byte images come back display encoded
            px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
        mean = px.reshape(-1, 3).mean(axis=0)
        tone = tuple(float(t / max(m, 1e-4)) for t, m in zip(target, mean))
        rows = px.mean(axis=(1, 2))                          # row 0 is the bottom of the image
        n, half = len(rows), max(2, int(len(rows) * 0.035))
        best, quiet = None, 0.5
        for c in range(half + n // 12, n - half - n // 12):
            band = rows[c - half:c + half + 1]
            cost = abs(band.mean() - rows.mean()) + 2.0 * band.std() + 0.6 * (band.max() - band.min())
            if best is None or cost < best:
                best, quiet = cost, c / (n - 1)
        _tones[path] = (tone, float(quiet))
    return _tones[path]


def veneer(name, image, perm="xyz", grain_axis="x", origin=(0.0, 0.0), flip_u=False, flip_v=False,
           sheet=SHEET, params=VENEER, scatter=(0.0, 0.0), band_ends=True):
    """Walnut veneer from a scanned sheet. perm maps object axes to (along the grain, across the
    face, through the thickness). origin shifts the part on the sheet, in metres: the scan's
    lower left corner lies at (-origin) in (along, across). The image is projected straight
    through the thickness, so a line on the face turns the corner and runs across the edge the
    way it does in solid wood.
    scatter moves every object that wears the material to its own place on the sheet, by up to
    that many metres (along, across): parts cut from the same leaf, never the same piece of it.
    Across the grain the sheet repeats mirrored, which is a book-matched joint.
    band_ends: the two short ends are banded too, grain along the edge, like the long ones. Off
    only for the top, whose ends are part of the leaf that wraps down the sides."""
    if name in _made:
        return _made[name]
    P = params
    m, g, bsdf = _new(name, ghost=True)
    p, tc = _obj_coords(g, perm)
    x, y, _z = g.sep(p)
    rnd = g.add("ShaderNodeObjectInfo").outputs["Random"]
    idx = {"x": 0, "y": 1, "z": 2}
    nrm = g.add("ShaderNodeVectorTransform", {"vector_type": "NORMAL", "convert_from": "WORLD",
                                              "convert_to": "OBJECT"})
    g.set(nrm, "Vector", g.add("ShaderNodeNewGeometry").outputs["Normal"])
    n_obj = g.sep(nrm.outputs[0])
    if not band_ends:
        # The ends of the top: the leaf turns down here, so along the grain it goes on by as much as the
        # point lies below the face. Read at the x of the end it was one line of the scan, drawn out
        # over the whole edge into a bar code.
        end = n_obj[idx[perm[0]]]
        down = g.math("SUBTRACT", spec.PANELS["TOP"].hi[2] / 1000.0, _z)
        turned = g.math("ADD", x, g.math("MULTIPLY", g.math("SIGN", end), down))
        x = g.mixf(g.math("GREATER_THAN", g.math("ABSOLUTE", end), 0.7071), x, turned)
    if scatter[0]:
        x = g.math("ADD", x, g.math("MULTIPLY", g.math("SUBTRACT", rnd, 0.5), 2.0 * scatter[0]))
    if scatter[1]:
        y = g.math("ADD", y, g.math("MULTIPLY", g.math("FRACT", g.math("MULTIPLY", rnd, 7.31)), scatter[1]))
    u = g.math("DIVIDE", g.math("ADD", x, origin[0]), sheet[0])
    v = g.math("DIVIDE", g.math("ADD", y, origin[1]), sheet[1])
    if flip_u:
        u = g.math("SUBTRACT", 1.0, u)
    if flip_v:
        v = g.math("SUBTRACT", 1.0, v)
    tone, quiet = sheet_stats(image)

    # long edges are banded with a strip cut from the calm part of the same leaf: the grain runs
    # along the edge, each panel gets its own strip. The switch at 45 degrees on the rounded
    # corner is the glue line of the banding.
    band = g.math("GREATER_THAN", g.math("ABSOLUTE", n_obj[idx[perm[1]]]), 0.7071)
    thick = g.sep(tc.outputs["Object"])[idx[perm[2]]]
    u_b = g.math("ADD", u, g.math("MULTIPLY", rnd, 0.37))
    v_b = g.math("ADD", g.math("ADD", quiet, g.math("DIVIDE", thick, sheet[1])),
                 g.math("MULTIPLY", g.math("SUBTRACT", rnd, 0.5), 0.03))
    u = g.mixf(band, u, u_b)
    v = g.mixf(band, v, v_b)
    ends = 0.0
    if band_ends:
        ends = g.math("GREATER_THAN", g.math("ABSOLUTE", n_obj[idx[perm[0]]]), 0.7071)
        u = g.mixf(ends, u, g.math("DIVIDE", g.math("ADD", y, g.math("MULTIPLY", rnd, 0.53)), sheet[0]))
        v = g.mixf(ends, v, g.math("ADD", v_b, 0.017))
    img = g.add("ShaderNodeTexImage", {"image": _image(image), "interpolation": "Cubic", "extension": "MIRROR"})
    g.set(img, "Vector", g.comb(u, v, 0.0))
    sheet_col = img.outputs["Color"]
    dist = g.add("ShaderNodeCameraData").outputs["View Distance"]
    # Under a macro lens the sheet's finest lines (0.6 mm wide, standing for pores) are ten times
    # too fat. Close to the lens the leaf is read from its smoothed copy, which keeps tone and
    # figure, and the pores come from the macro scan below (tools/soften_sheet.py).
    soft_file = image.rsplit(".", 1)[0] + "_soft.jpg"
    if P.get("micro", 0.0) > 0 and os.path.exists(soft_file):
        simg = g.add("ShaderNodeTexImage", {"image": _image(soft_file), "interpolation": "Cubic",
                                            "extension": "MIRROR"})
        g.set(simg, "Vector", g.comb(u, v, 0.0))
        sheet_col = g.mix(g.maprange(dist, SOFT_NEAR, SOFT_FAR, 1.0, 0.0, smooth=True), sheet_col,
                          simg.outputs["Color"])
    raw = g.mul(sheet_col, (*tone, 1.0))
    lum = g.add("ShaderNodeRGBToBW", Color=raw).outputs[0]
    col = g.add("ShaderNodeGamma", Color=raw, Gamma=P["oil"]).outputs[0]          # oil: deeper and darker
    col = g.add("ShaderNodeHueSaturation", Color=col, Saturation=P["sat"], Value=P["gain"]).outputs[0]

    fibre = g.noise(g.vmath("MULTIPLY", p, g.comb(3.5, 420.0, 420.0)), 1.0, 2.0, 0.6)
    col = g.mul(col, g.math("ADD", 1.0, g.math("MULTIPLY", g.math("SUBTRACT", fibre, 0.5), P["fibre"] * 2.0)))

    # close-up detail from the macro scan; `near` is 1 at the lens and 0 across the room
    micro_file = tex_path("walnut_micro.jpg")
    near, m_lum, pores = 0.0, 1.0, None
    if P.get("micro", 0.0) > 0 and os.path.exists(micro_file):
        near = g.maprange(dist, MICRO_NEAR, MICRO_FAR, 1.0, 0.0, smooth=True)
        xm, ym = x, g.mixf(band, y, thick)
        if band_ends:
            xm, ym = g.mixf(ends, xm, y), g.mixf(ends, ym, thick)
        um = g.math("DIVIDE", g.math("ADD", xm, g.math("MULTIPLY", rnd, 0.137)), MICRO[0])
        vm = g.math("DIVIDE", g.math("ADD", ym, g.math("MULTIPLY", rnd, 0.061)), MICRO[1])
        mimg = g.add("ShaderNodeTexImage", {"image": _image(micro_file, "Non-Color"), "interpolation": "Cubic",
                                            "extension": "MIRROR"})
        g.set(mimg, "Vector", g.comb(um, vm, 0.0))
        det = g.mul(mimg.outputs["Color"], 3.0)                       # stored as ratio / 3
        m_lum = g.math("MINIMUM", g.add("ShaderNodeRGBToBW", Color=det).outputs[0], 1.6)
        col = g.mix(g.math("MULTIPLY", near, P["micro"]), col, g.mul(col, det))
        pores_file = tex_path("walnut_pores.jpg")
        if os.path.exists(pores_file):
            pimg = g.add("ShaderNodeTexImage", {"image": _image(pores_file, "Non-Color"), "interpolation": "Cubic",
                                                "extension": "MIRROR"})
            g.set(pimg, "Vector", g.comb(um, vm, 0.0))
            pores = pimg.outputs["Color"]

    # pores: dark dashes along the grain, a long sparse family and a short dense one. Up close the
    # scan has real ones, so the drawn ones step back.
    po1 = g.noise(g.vmath("MULTIPLY", p, g.comb(60.0, 2400.0, 2400.0)), 1.0, 1.0, 0.5)
    po2 = g.noise(g.vmath("MULTIPLY", p, g.comb(260.0, 5200.0, 5200.0)), 1.0, 0.0, 0.5)
    pore_mask = g.math("MAXIMUM", g.maprange(po1, 0.64, 0.74, 0.0, P["pore"], smooth=True),
                       g.maprange(po2, 0.66, 0.76, 0.0, P["pore"] * 0.8, smooth=True))
    if near != 0.0:
        pore_mask = g.math("MULTIPLY", pore_mask, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", near, 0.9)))
    col = g.mix(g.math("MULTIPLY", pore_mask, 0.6), col, (0.010, 0.0045, 0.0022, 1.0))

    # No face shows end grain: the ends are banded, and where they are not the leaf turns the corner, long
    # grain all the way, with the tone and the gloss of the face it comes from.
    along = g.math("ABSOLUTE", n_obj[idx[perm[0]]])
    rough = g.maprange(g.math("ADD", g.math("ADD", fibre, g.math("MULTIPLY", pore_mask, 0.6)),
                              g.math("MULTIPLY", g.math("SUBTRACT", 0.45, lum), 0.5)),
                       0.3, 1.1, P["rough"][0], P["rough"][1])
    # relief from the procedural layers only: they are continuous around the corners. The scan
    # jumps at the banding's glue line, and a jump in height would glint like a stitch.
    fibre_h = g.math("MULTIPLY", fibre, 0.35 * P["relief"])
    if near != 0.0:
        # a sanded, lacquered face has no fibre relief the lens could find: up close only pores
        fibre_h = g.math("MULTIPLY", fibre_h, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", near, 0.85)))
    height = g.math("SUBTRACT", fibre_h, g.math("MULTIPLY", pore_mask, 1.0))
    if near != 0.0:
        # the scan's pores are pits; no relief across the banding's glue line, where the map jumps
        off_line = g.maprange(g.math("ABSOLUTE", g.math("SUBTRACT", g.math("ABSOLUTE", n_obj[idx[perm[1]]]), 0.7071)),
                              0.0, 0.18, 0.0, 1.0, smooth=True)
        if band_ends:
            off_line = g.math("MULTIPLY", off_line, g.maprange(
                g.math("ABSOLUTE", g.math("SUBTRACT", along, 0.7071)), 0.0, 0.18, 0.0, 1.0, smooth=True))
        if pores is not None:
            # the lacquer sinks into the pores and nowhere else: relief follows the pore map, not
            # the colour of the wood (a dark streak is not a valley)
            pit = g.math("MULTIPLY", pores, -1.2 * P["micro_relief"])
            dull = pores
        else:
            pit = g.math("MULTIPLY", g.math("SUBTRACT", m_lum, 1.0), P["micro_relief"] * 1.4)
            dull = g.math("SUBTRACT", 1.0, m_lum)
        height = g.math("ADD", height, g.math("MULTIPLY", pit, g.math("MULTIPLY", near, off_line)))
        rough = g.math("ADD", rough, g.math("MULTIPLY", dull, g.math("MULTIPLY", near, 0.16)), clamp=True)
    bump = g.add("ShaderNodeBump", Strength=0.4, Distance=0.00010, Height=height)

    g.set(bsdf, "Base Color", col)
    g.set(bsdf, "Roughness", rough)
    g.set(bsdf, "Normal", bump.outputs[0])
    g.set(bsdf, "Specular IOR Level", 0.5)
    g.set(bsdf, "Anisotropic", 0.3)
    along_grain = _tangent(g, grain_axis)
    if not band_ends:
        # and on the turned-down ends the fibres run down with the leaf
        over = g.math("GREATER_THAN", along, 0.7071)
        along_grain = g.vmath("ADD", g.vmath("SCALE", along_grain, scale=g.math("SUBTRACT", 1.0, over)),
                              g.vmath("SCALE", _tangent(g, perm[2]), scale=over))
    g.set(bsdf, "Tangent", along_grain)
    g.set(bsdf, "Coat Weight", P["coat"])
    g.set(bsdf, "Coat Roughness", P["coat_rough"])
    _made[name] = m
    return m


# The inside of a veneered board, from its face inwards, in millimetres: a skin of walnut, a hair of dark
# glue, then plies that take turns, long grain and end grain. Freshly cut core is far paler than the
# oiled face, and at its true tone a lit hole is a beige disc stuck on the walnut: `gain` brings it down
# to the tone a hole has in a photograph, where the lamp never stands at the lens. `deep`: what is left
# of the tone in the middle of the board.
CORE = dict(ply=1.4, light=(0.200, 0.128, 0.074), dark=(0.105, 0.060, 0.034), glue=(0.020, 0.010, 0.006),
            skin=(0.045, 0.019, 0.0095), deep=0.35)
CORE_SKIN = 0.6                                             # mm of walnut on a veneered board
CORE_GAIN = 0.30


def bored(name):
    """What a drill or a saw lays bare: layers, not one brown. Every panel says how it is built
    (build.build_panel): "thin" is the axis through its thickness, "board" = (half that thickness in
    metres, veneer in mm, gain). One material for all of them, whichever way the board lies."""
    if name in _made:
        return _made[name]
    m, g, bsdf = _new(name, ghost=True)
    p = g.add("ShaderNodeTexCoord").outputs["Object"]
    thin = g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT", "attribute_name": "thin"}).outputs["Vector"]
    half, skin, gain = g.sep(g.add("ShaderNodeAttribute", {"attribute_type": "OBJECT",
                                                          "attribute_name": "board"}).outputs["Vector"])
    across = g.vmath("DOT_PRODUCT", p, thin)
    mm = g.math("MULTIPLY", g.math("SUBTRACT", half, g.math("ABSOLUTE", across)), 1000.0)      # from the nearest face
    # no layer is ruled: the glue lines wander by a quarter of a millimetre
    wob = g.noise(p, 160.0, 2.0, 0.5)
    at = g.math("ADD", mm, g.math("MULTIPLY", g.math("SUBTRACT", wob, 0.5), 0.25))
    k = g.math("DIVIDE", g.math("SUBTRACT", at, skin), CORE["ply"])
    fr = g.math("FRACT", k)
    odd = g.math("GREATER_THAN", g.math("FRACT", g.math("MULTIPLY", k, 0.5)), 0.5)
    # torn fibres: short across the board, longer along it
    fib = g.noise(g.vmath("ADD", g.vmath("SCALE", p, scale=650.0),
                          g.vmath("SCALE", thin, scale=g.math("MULTIPLY", across, 3500.0))), 1.0, 3.0, 0.65)
    ply = g.mix(odd, (*CORE["dark"], 1.0), (*CORE["light"], 1.0))
    ply = g.mul(ply, g.math("ADD", 0.45, g.math("MULTIPLY", fib, 1.1)))
    glue = g.math("MAXIMUM", g.maprange(fr, 0.0, 0.10, 1.0, 0.0, smooth=True),
                  g.maprange(fr, 0.90, 1.0, 0.0, 1.0, smooth=True))
    ply = g.mix(g.math("MULTIPLY", glue, 0.8), ply, (*CORE["glue"], 1.0))
    face = g.mul((*CORE["skin"], 1.0), g.math("ADD", 0.6, g.math("MULTIPLY", fib, 0.8)))
    col = g.mix(g.math("GREATER_THAN", at, skin), face, ply)
    col = g.mul(col, g.math("MULTIPLY", gain, g.maprange(mm, 0.3, 7.0, 1.0, CORE["deep"], smooth=True)))
    bump = g.add("ShaderNodeBump", Strength=0.6, Distance=0.00008, Height=fib)
    g.set(bsdf, "Base Color", col)
    g.set(bsdf, "Roughness", 0.9)
    g.set(bsdf, "Specular IOR Level", 0.2)
    g.set(bsdf, "Normal", bump.outputs[0])
    _made[name] = m
    return m


def out_of_mirror(mat, share):
    """A copy of a material that mirror images look straight through: a share of the rays that leave a shining
    thing and land on this surface goes on as if it were not there. share: a driver expression in `frame`,
    1 = no metal shows this surface, 0 = an ordinary surface. A panel's glossy visibility is a switch and
    would jump; this one can fade."""
    m = mat.copy()
    m.name = f"{mat.name} unseen"
    t = m.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    solid = out.inputs["Surface"].links[0].from_socket
    path = t.nodes.new("ShaderNodeLightPath")
    amount = t.nodes.new("ShaderNodeValue")
    both = t.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    clear = t.nodes.new("ShaderNodeBsdfTransparent")
    mix = t.nodes.new("ShaderNodeMixShader")
    t.links.new(path.outputs["Is Glossy Ray"], both.inputs[0])
    t.links.new(amount.outputs[0], both.inputs[1])
    t.links.new(both.outputs[0], mix.inputs[0])
    t.links.new(solid, mix.inputs[1])
    t.links.new(clear.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs["Surface"])
    m.use_transparent_shadow = False               # it shades like any board
    fc = amount.outputs[0].driver_add("default_value")
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = share
    return m


_PLY_HALF = {}


def ply_half(axis):
    return _PLY_HALF.get(axis, 0.0069)       # 15 mm ply: faces start 0.6 mm in


# ---------------------------------------------------------------- simple materials
def simple(name, color, rough, metallic=0.0, bump=0.0, bump_scale=3000.0, aniso=0.0,
           tangent_axis=None, radial_axis=None, coat=0.0, rough_var=0.0, spec=0.5, rings=0.0, ghost=False,
           across=False):
    """rings: strength of the hair-fine concentric grooves a lathe tool leaves round the part's
    own Z axis (with aniso and radial_axis="z" that is a spun finish).
    across: the highlight is drawn out across the grooves, not along them. That is what a turned
    face does: a small lamp lights two opposite fans that point at it and sweep round as the
    lens moves, and the rest of the face stays dark."""
    if name in _made:
        return _made[name]
    m, g, bsdf = _new(name, ghost=ghost)
    tc = g.add("ShaderNodeTexCoord")
    g.set(bsdf, "Base Color", (*color, 1.0))
    g.set(bsdf, "Metallic", metallic)
    g.set(bsdf, "Specular IOR Level", spec)
    r = rough
    if rough_var > 0:
        n = g.noise(tc.outputs["Object"], 900.0, 3.0, 0.6)
        r = g.maprange(n, 0.25, 0.75, rough - rough_var, rough + rough_var)
    g.set(bsdf, "Roughness", r)
    if rings > 0:
        o = g.sep(tc.outputs["Object"])
        rad = g.math("SQRT", g.math("ADD", g.math("POWER", o[0], 2.0), g.math("POWER", o[1], 2.0)))
        n = g.noise(g.comb(g.math("MULTIPLY", rad, 30000.0), g.math("MULTIPLY", o[2], 30000.0), 0.0), 1.0, 2.0, 0.65)
        b = g.add("ShaderNodeBump", Strength=rings, Distance=0.00002, Height=n)
        g.set(bsdf, "Normal", b.outputs[0])
    elif bump > 0:
        n = g.noise(tc.outputs["Object"], bump_scale, 2.0, 0.6)
        b = g.add("ShaderNodeBump", Strength=bump, Distance=0.00006, Height=n)
        g.set(bsdf, "Normal", b.outputs[0])
    if aniso > 0:
        g.set(bsdf, "Anisotropic", aniso)
        if across:
            g.set(bsdf, "Anisotropic Rotation", 0.25)
        if radial_axis is not None:
            t = g.add("ShaderNodeTangent", {"direction_type": "RADIAL", "axis": radial_axis.upper()})
            g.set(bsdf, "Tangent", t.outputs[0])
        elif tangent_axis is not None:
            g.set(bsdf, "Tangent", _tangent(g, tangent_axis))
    if coat > 0:
        g.set(bsdf, "Coat Weight", coat)
        g.set(bsdf, "Coat Roughness", 0.1)
    _made[name] = m
    return m


def get(name):
    """Material by slot name."""
    if name in _made:
        return _made[name]
    A = tex_path("nb3_walnut_quarter_01.jpg")
    # the rift leaf with its honey streaks calmed (tools/calm_sheet.py), else as generated
    C = next((f for f in (tex_path("nb3_walnut_rift_03c.jpg"), tex_path("nb3_walnut_rift_03.jpg"))
              if os.path.exists(f)), A)
    if os.environ.get("DD_WOOD") != "procedural" and os.path.exists(A):
        turn = os.environ.get("DD_WRAP", "right") == "right"      # which side the leaf's cathedral climbs
        # inside panels come from the same flitch but each from its own place, so the bottom is
        # not a twin of the top and the dividers are not twins of the sides
        if name == "walnut_in_x":    # bottom, shelves
            return veneer(name, C, "xyz", "x", origin=(1.2, 0.0), flip_u=not turn, sheet=WRAP,
                          scatter=(0.2, WRAP[1]))
        if name == "walnut_in_z":    # dividers
            return veneer(name, C, "zyx", "z", origin=(0.9, 0.0), flip_u=turn, sheet=WRAP,
                          scatter=(0.3, WRAP[1]))
        if name == "walnut_back":    # 6 mm back: the same leaf, matt, no build of lacquer
            return veneer(name, C, "xzy", "x", origin=(0.9, 0.10), flip_v=True,
                          params={**VENEER, "coat": 0.03, "coat_rough": 0.4, "rough": (0.50, 0.62)})
        if name == "walnut_front":   # one sheet across both doors and both drawer fronts; its one joint hides in the gap
            return veneer(name, A, "xzy", "x", origin=(0.992, -0.0106))
        if name == "walnut_x":       # top: the middle 1600 mm of the wrapped leaf; its ends are the leaf turning down
            return veneer(name, C, "xyz", "x", origin=(1.2, WRAP_ACROSS), flip_u=turn, sheet=WRAP, band_ends=False)
        if name == "walnut_side_l":  # the leaf's first 382 mm, grain upright (left side, left divider)
            return veneer(name, C, "zyx", "z", origin=(-0.15, WRAP_ACROSS), flip_u=turn, sheet=WRAP)
        if name == "walnut_side_r":  # the leaf's last 382 mm (right side, right divider)
            return veneer(name, C, "zyx", "z", origin=(-0.15, WRAP_ACROSS), flip_u=not turn, sheet=WRAP)
    if name in ("walnut_x", "walnut_in_x"):       # grain along X, face normal Z (top, bottom, shelves)
        return wood(name, "xyz", "x", {**WALNUT, "pith": 0.14, "leaf_w": 0.42, "leaf_shift": 0.42,
                                        "cone": 0.050, "wander": 0.010, "warp": 0.0015, "line": 0.15,
                                        "seed": 0.0 if name == "walnut_x" else 3.0})
    if name == "walnut_front":   # grain along X, face normal Y (doors, drawer fronts)
        return wood(name, "xzy", "x", {**WALNUT, "pith": 0.10, "pith_side": 0.30, "leaf_w": 0.80,
                                        "leaf_shift": 0.45, "cone": 0.012, "wander": 0.020, "warp": 0.0020,
                                        "seed": 1.0})
    if name in ("walnut_side_l", "walnut_side_r", "walnut_in_z"):    # grain vertical, thickness along X
        return wood(name, "zyx", "z", {**WALNUT, "pith": 0.05, "pith_side": 0.55, "leaf_w": 0.60,
                                        "cone": 0.010, "wander": 0.012, "ring_var": 1.2,
                                        "seed": 4.0 if name == "walnut_in_z" else 2.0})
    if name == "walnut_back":
        return wood(name, "xzy", "x", {**WALNUT, "seed": 5.0, "leaf_w": 0.80, "pith": 0.05, "pith_side": 0.70,
                                        "cone": 0.006, "wander": 0.010, "ring_var": 1.2, "coat": 0.04,
                                        "rough": (0.5, 0.62), "zone": 0.08, "streak": 0.22})
    if name == "walnut_leg":     # solid wood beside veneer: brought to the leaf's redder brown, its pores filled
        tone = {k: (WALNUT[k][0], WALNUT[k][1] * 0.88, WALNUT[k][2] * 0.98) for k in ("dark", "mid", "light")}
        return wood(name, "zxy", "z", {**WALNUT, **tone, "ring_w": 0.0030, "warp": 0.002, "cone": 0.012, "wander": 0.004,
                                        "seed": 9.0, "pith_y": 0.085, "pith_z": 0.03, "relief": 0.35}, radial=True)
    if name == "birch_x":        # thickness along X (drawer sides)
        return wood(name, "yzx", "y", BIRCH, ply_axis="x")
    if name == "birch_y":        # thickness along Y (drawer front and back)
        return wood(name, "xzy", "x", BIRCH, ply_axis="y")
    if name == "birch_z":        # drawer bottom
        return wood(name, "xyz", "x", {**BIRCH, "seed": 8.0})
    if name == "beech":
        return wood(name, "zxy", "z", {**BEECH, "pith_y": 0.03, "pith_z": 0.012}, radial=True)
    if name == "beech_end":
        return wood(name, "zxy", "z", {**BEECH, "ring_w": 0.0011, "dark": (0.36, 0.21, 0.10),
                                        "pith_y": 0.03, "pith_z": 0.012}, radial=True)
    if name == "core":           # the wood a drill lays bare inside a hole
        return bored(name)
    if name == "steel":          # bright zinc plated, turned: the highlight runs round the axis
        return simple(name, (0.80, 0.82, 0.84), 0.20, metallic=1.0, rough_var=0.0, aniso=0.35, radial_axis="z")
    if name == "zinc":           # die cast
        return simple(name, (0.62, 0.63, 0.65), 0.40, metallic=1.0, bump=0.12, bump_scale=14000.0,
                      rough_var=0.05)
    if name == "zinc_face":      # the cam's turned faces: nickel over zinc, spun
        return simple(name, (0.80, 0.80, 0.785), 0.22, metallic=1.0, aniso=0.9, radial_axis="z", rings=0.4,
                      across=True)
    if name == "zinc_cast":      # what the casting core leaves: matt and finely grained
        return simple(name, (0.44, 0.45, 0.47), 0.50, metallic=1.0, bump=0.25, bump_scale=9000.0, rough_var=0.06)
    if name == "bit":            # tool steel, black oxide: dark, ground along the shank, a clean sheen on every edge
        return simple(name, (0.20, 0.205, 0.215), 0.24, metallic=1.0, bump=0.04, bump_scale=16000.0, aniso=0.4,
                      tangent_axis="z")
    if name == "nickel":
        return simple(name, (0.84, 0.81, 0.76), 0.19, metallic=1.0, rough_var=0.04)
    if name == "zinc_steel":     # drawer slides: bright zinc on rolled strip, a cool white, the sheen runs along it
        return simple(name, (0.78, 0.80, 0.83), 0.25, metallic=1.0, aniso=0.35, tangent_axis="x")
    if name == "nickel_sheet":   # stamped from rolled strip, plated: bright, the sheen runs along the strip
        return simple(name, (0.82, 0.80, 0.76), 0.24, metallic=1.0, aniso=0.4, tangent_axis="y", rough_var=0.03)
    if name == "brass":          # satin, brushed around the bar
        return simple(name, (0.93, 0.74, 0.38), 0.21, metallic=1.0, aniso=0.55, radial_axis="x")
    if name == "brass_z":        # turned: leg tips, cover caps
        return simple(name, (0.86, 0.58, 0.22), 0.20, metallic=1.0, aniso=0.85, radial_axis="z", rings=0.4,
                      across=True)
    if name == "black_steel":
        return simple(name, (0.018, 0.019, 0.021), 0.42, rough_var=0.04, spec=0.5)
    if name == "black_plastic":
        return simple(name, (0.02, 0.02, 0.02), 0.55, bump=0.15, bump_scale=4000.0)
    if name == "cap":
        return simple(name, (0.075, 0.040, 0.022), 0.5, bump=0.2, bump_scale=3500.0)
    raise KeyError(name)
