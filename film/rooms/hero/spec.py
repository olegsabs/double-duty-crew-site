"""DD-01 media console: single source of truth.

Everything the drawings, the 3D model and the animation use comes from this file.
Units: millimetres. Axes: X = width (left to right, seen from the front), Y = depth
(front is -Y, back is +Y), Z = up. Origin: centre of the footprint on the floor.
No Blender imports here, so the drawing generator can use it too.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import cos, radians, sin, tan

# ---------------------------------------------------------------- main dimensions
T = 18.0                 # carcass and front panel thickness
W = 1600.0               # overall width
D = 420.0                # overall depth
CARCASS_H = 400.0        # carcass height (top surface to underside of bottom panel)
LEG_H = 150.0            # floor to underside of bottom panel
H = LEG_H + CARCASS_H    # 550 overall height

XL, XR = -W / 2, W / 2   # -800 / +800
YF, YB = -D / 2, D / 2   # -210 front / +210 back
Z0 = LEG_H               # 150 underside of bottom panel
Z1 = H                   # 550 top surface

BAY_SIDE = 500.0         # clear width of each door bay
BAY_MID = 528.0          # clear width of the drawer bay
REVEAL = 2.5             # gap around inset fronts
FRONT_GAP = 3.0          # gap between the two drawer fronts

BACK_T = 6.0             # back panel thickness
BACK_INSET = 12.0        # rear face of carcass to rear face of back panel
GROOVE_D = 8.0           # groove depth for the back panel
GROOVE_W = 6.6

DRAWER_T = 15.0          # drawer box material
DRAWER_H = 140.0         # drawer box height
DRAWER_L = 350.0         # drawer box depth = slide length
DRAWER_BOTTOM_T = 6.0
SLIDE_T = 12.7           # side-mount ball bearing slide thickness
SLIDE_H = 45.0

# cam-lock system (15 mm cam, 34 mm drilling distance, 8x30 dowels)
CAM_D = 15.0
CAM_DEPTH = 14.0         # blind hole depth for the cam
CAM_B = 34.0             # panel edge to cam centre
BOLT_HOLE_D = 5.0
BOLT_HOLE_DEPTH = 11.5
EDGE_BORE_D = 8.0        # bore from the panel edge to the cam hole
DOWEL_D = 8.0
DOWEL_L = 30.0
DOWEL_FACE_DEPTH = 11.0  # in the face of the mating panel
DOWEL_EDGE_DEPTH = 20.0  # in the edge of the panel that carries the dowel
CAM_Y = (-160.0, 150.0)  # cam positions along the depth of every carcass joint
DOWEL_Y = (-128.0, 118.0)

# shelf pins (5 mm, 32 mm pitch)
PIN_D = 5.0
PIN_HOLE_DEPTH = 12.0
PIN_ROWS_Y = (-110.0, 150.0)
PIN_Z = tuple(274.5 + 32.0 * i for i in range(5))
SHELF_PIN_Z = 338.5      # the row the shelf sits on
SHELF_Z = (341.0, 359.0)

# hinges (35 mm cup, inset application)
CUP_D = 35.0
CUP_DEPTH = 13.0
CUP_EDGE = 22.5          # door edge to cup centre
HINGE_FROM_END = 80.0    # door top/bottom to hinge centre
HINGE_PLATE_Y = YF + T + 37.0   # -155

# legs
LEG_SPLAY = 8.0          # degrees, outward along the corner diagonal
LEG_PLATE = 70.0
LEG_PLATE_T = 2.5
LEG_BOSS_H = 8.0
LEG_TOP_D = 42.0
LEG_TIP_D = 24.0
LEG_POS = ((-730.0, -150.0), (730.0, -150.0), (-730.0, 150.0), (730.0, 150.0))
FOOT_POS = (0.0, 30.0)

# handles: brass bar pull, 96 mm hole centres
PULL_CC = 96.0
PULL_BAR_D = 10.0
PULL_BAR_L = 140.0
PULL_STANDOFF = 26.0
PULL_POST_D = 8.0


# ---------------------------------------------------------------- data classes
@dataclass
class Hole:
    """A drilled hole. pos is the centre of the hole mouth on the panel surface,
    dirn the unit vector pointing into the material."""
    pos: tuple
    dirn: tuple
    dia: float
    depth: float
    kind: str = ""       # cam / bolt / dowel / edge_bore / pin / cup / pilot / through
    csk: float = 0.0     # countersunk for a screw head of this diameter (0 = not)


@dataclass
class Cut:
    """A box cut (groove, rebate)."""
    lo: tuple
    hi: tuple
    kind: str = "groove"


@dataclass
class Panel:
    key: str             # unique id used everywhere, e.g. TOP
    mark: str            # letter on the drawings
    name: str            # human name
    lo: tuple
    hi: tuple
    mat: str = "walnut"  # walnut / birch / back
    grain: str = "x"     # axis the grain runs along
    group: str = "carcass"
    round: float = 1.2   # edge roundover radius
    explode: tuple = (0.0, 0.0, 0.0)
    holes: list = field(default_factory=list)
    cuts: list = field(default_factory=list)

    @property
    def size(self):
        return tuple(self.hi[i] - self.lo[i] for i in range(3))

    @property
    def centre(self):
        return tuple((self.hi[i] + self.lo[i]) / 2 for i in range(3))

    def cut_size(self):
        """Length along the grain x width x thickness, the order the trade gives them in."""
        along = "xyz".index(self.grain)
        thin = min(range(3), key=lambda i: self.size[i])
        return self.size[along], self.size[3 - along - thin], self.size[thin]


@dataclass
class Part:
    """A hardware instance. pos is the seat point on the host surface, into the unit
    vector pointing into the host, xdir the direction of the part's local +X."""
    kind: str
    key: str
    host: str
    pos: tuple
    into: tuple
    xdir: tuple = (1.0, 0.0, 0.0)
    joint: str = ""
    step: str = ""
    order: int = 0
    params: dict = field(default_factory=dict)


PANELS: dict[str, Panel] = {}
PARTS: list[Part] = []
_counter: dict[str, int] = {}


def add_panel(p: Panel) -> Panel:
    PANELS[p.key] = p
    return p


def add_part(kind, host, pos, into, xdir=(1.0, 0.0, 0.0), joint="", step="", **params) -> Part:
    _counter[kind] = _counter.get(kind, 0) + 1
    part = Part(kind, f"{kind}_{_counter[kind]:02d}", host, tuple(pos), tuple(into), tuple(xdir),
                joint, step, _counter[kind], params)
    PARTS.append(part)
    return part


def hole(panel, pos, dirn, dia, depth, kind, csk=0.0):
    PANELS[panel].holes.append(Hole(tuple(pos), tuple(dirn), dia, depth, kind, csk))


# ---------------------------------------------------------------- panels
X_SIDE_IN = XR - T                    # 782 inner face of the right side
X_DIV_OUT = X_SIDE_IN - BAY_SIDE      # 282 door-bay face of the right divider
X_DIV_IN = X_DIV_OUT - T              # 264 drawer-bay face of the right divider
Z_IN0 = Z0 + T                        # 168 upper face of the bottom panel
Z_IN1 = Z1 - T                        # 532 underside of the top panel
Y_FRONT_IN = YF + T                   # -192 inner face of the fronts
Y_BACK_F = YB - BACK_INSET - BACK_T   # 192 front face of the back panel
Y_BACK_R = YB - BACK_INSET            # 198

add_panel(Panel("TOP", "A", "Top", (XL, YF, Z_IN1), (XR, YB, Z1), grain="x",
                explode=(0, 0, 430)))
add_panel(Panel("BOTTOM", "B", "Bottom", (-X_SIDE_IN, YF, Z0), (X_SIDE_IN, YB, Z_IN0), grain="x"))
add_panel(Panel("SIDE_L", "C", "Left side", (XL, YF, Z0), (-X_SIDE_IN, YB, Z_IN1), grain="z",
                explode=(-330, 0, 0)))
add_panel(Panel("SIDE_R", "D", "Right side", (X_SIDE_IN, YF, Z0), (XR, YB, Z_IN1), grain="z",
                explode=(330, 0, 0)))
add_panel(Panel("DIV_L", "E", "Left divider", (-X_DIV_OUT, YF, Z_IN0), (-X_DIV_IN, Y_BACK_F, Z_IN1),
                grain="z", explode=(0, 0, 215)))
add_panel(Panel("DIV_R", "F", "Right divider", (X_DIV_IN, YF, Z_IN0), (X_DIV_OUT, Y_BACK_F, Z_IN1),
                grain="z", explode=(0, 0, 215)))
add_panel(Panel("BACK", "G", "Back panel",
                (-X_SIDE_IN - GROOVE_D + 1, Y_BACK_F, Z_IN0 - GROOVE_D + 1),
                (X_SIDE_IN + GROOVE_D - 1, Y_BACK_R, Z_IN1 + GROOVE_D - 1),
                mat="back", grain="x", round=0.5, explode=(0, 70, 470)))

# inset fronts
DOOR_W = BAY_SIDE - 2 * REVEAL        # 495
FRONT_Z0 = Z_IN0 + REVEAL             # 170.5
FRONT_Z1 = Z_IN1 - REVEAL             # 529.5
DRAWER_FRONT_H = (FRONT_Z1 - FRONT_Z0 - FRONT_GAP) / 2   # 178
add_panel(Panel("DOOR_L", "H", "Left door", (-X_SIDE_IN + REVEAL, YF, FRONT_Z0),
                (-X_DIV_OUT - REVEAL, Y_FRONT_IN, FRONT_Z1), grain="x", group="front",
                round=1.5, explode=(0, -620, 0)))
add_panel(Panel("DOOR_R", "J", "Right door", (X_DIV_OUT + REVEAL, YF, FRONT_Z0),
                (X_SIDE_IN - REVEAL, Y_FRONT_IN, FRONT_Z1), grain="x", group="front",
                round=1.5, explode=(0, -620, 0)))
add_panel(Panel("FRONT_LO", "K", "Lower drawer front", (-X_DIV_IN + REVEAL, YF, FRONT_Z0),
                (X_DIV_IN - REVEAL, Y_FRONT_IN, FRONT_Z0 + DRAWER_FRONT_H), grain="x",
                group="drawer_lo", round=1.5, explode=(0, -440, 0)))
add_panel(Panel("FRONT_HI", "L", "Upper drawer front",
                (-X_DIV_IN + REVEAL, YF, FRONT_Z1 - DRAWER_FRONT_H),
                (X_DIV_IN - REVEAL, Y_FRONT_IN, FRONT_Z1), grain="x",
                group="drawer_hi", round=1.5, explode=(0, -540, 0)))

# adjustable shelves in the door bays
# 497 long: between the collars of the pins there are 497.6
SHELF_Y = (Y_FRONT_IN + 22.0, Y_BACK_F - 2.0)   # -170 .. 190
add_panel(Panel("SHELF_L", "M", "Left shelf", (-X_SIDE_IN + 1.5, SHELF_Y[0], SHELF_Z[0]),
                (-X_DIV_OUT - 1.5, SHELF_Y[1], SHELF_Z[1]), grain="x", group="shelf",
                explode=(0, -300, 0)))
add_panel(Panel("SHELF_R", "N", "Right shelf", (X_DIV_OUT + 1.5, SHELF_Y[0], SHELF_Z[0]),
                (X_SIDE_IN - 1.5, SHELF_Y[1], SHELF_Z[1]), grain="x", group="shelf",
                explode=(0, -300, 0)))

# drawer boxes
BOX_X = X_DIV_IN - SLIDE_T - 0.3      # 251 outer half-width of the drawer box
BOX_Y0 = Y_FRONT_IN                   # -192
BOX_Y1 = BOX_Y0 + DRAWER_L            # 158
# both boxes stand 9.5 mm above the lower edge of their front, so the two drawers are drilled alike
DRAWER_Z = {"lo": Z_IN0 + 12.0, "hi": FRONT_Z1 - DRAWER_FRONT_H + 9.5}    # 180 / 361
SLIDE_Y = (BOX_Y0 + BOX_Y1) / 2 + 2.0      # -15 middle of the drawer runner, 2 mm behind the middle of the box
SLIDE_WEB = 11.6                           # divider to the near face of the drawer member's web (hardware.make_slide_inner)
SLIDE_BOX_SLOTS = (-120.0, 0.0, 70.0)      # its three screw slots, from the runner's middle to the rear. Not further
                                           # back: the release lever lies over the web from +90 to +136
_marks = {"lo": ("P", "Q", "R", "S", "U"), "hi": ("P", "Q", "R", "S", "U")}
for dk, zb in DRAWER_Z.items():
    g = f"drawer_{dk}"
    ex = (0, -440, 0) if dk == "lo" else (0, -540, 0)
    up = dk.upper()
    add_panel(Panel(f"BOXSIDE_L_{up}", "P", "Drawer side", (-BOX_X, BOX_Y0, zb),
                    (-BOX_X + DRAWER_T, BOX_Y1, zb + DRAWER_H), mat="birch", grain="y", group=g,
                    round=0.8, explode=ex))
    add_panel(Panel(f"BOXSIDE_R_{up}", "P", "Drawer side", (BOX_X - DRAWER_T, BOX_Y0, zb),
                    (BOX_X, BOX_Y1, zb + DRAWER_H), mat="birch", grain="y", group=g,
                    round=0.8, explode=ex))
    add_panel(Panel(f"BOXFRONT_{up}", "Q", "Drawer sub-front", (-BOX_X + DRAWER_T, BOX_Y0, zb),
                    (BOX_X - DRAWER_T, BOX_Y0 + DRAWER_T, zb + DRAWER_H), mat="birch", grain="x",
                    group=g, round=0.8, explode=ex))
    add_panel(Panel(f"BOXBACK_{up}", "R", "Drawer back", (-BOX_X + DRAWER_T, BOX_Y1 - DRAWER_T, zb + 14.0),
                    (BOX_X - DRAWER_T, BOX_Y1, zb + DRAWER_H), mat="birch", grain="x", group=g,
                    round=0.8, explode=ex))
    add_panel(Panel(f"BOXBOTTOM_{up}", "S", "Drawer bottom",
                    (-BOX_X + DRAWER_T - 7.0, BOX_Y0 + DRAWER_T - 7.0, zb + 8.0),
                    (BOX_X - DRAWER_T + 7.0, BOX_Y1, zb + 8.0 + DRAWER_BOTTOM_T), mat="birch",
                    grain="x", group=g, round=0.4, explode=ex))

# grooves for the back panel
_gy0 = (Y_BACK_F + Y_BACK_R) / 2 - GROOVE_W / 2
_gy1 = (Y_BACK_F + Y_BACK_R) / 2 + GROOVE_W / 2
PANELS["SIDE_L"].cuts.append(Cut((-X_SIDE_IN - GROOVE_D, _gy0, Z0 - 1), (-X_SIDE_IN + 1, _gy1, Z_IN1 + 1)))
PANELS["SIDE_R"].cuts.append(Cut((X_SIDE_IN - 1, _gy0, Z0 - 1), (X_SIDE_IN + GROOVE_D, _gy1, Z_IN1 + 1)))
PANELS["BOTTOM"].cuts.append(Cut((-X_SIDE_IN - 1, _gy0, Z_IN0 - GROOVE_D), (X_SIDE_IN + 1, _gy1, Z_IN0 + 1)))
PANELS["TOP"].cuts.append(Cut((-X_SIDE_IN - GROOVE_D, _gy0, Z_IN1 - 1), (X_SIDE_IN + GROOVE_D, _gy1, Z_IN1 + GROOVE_D)))
# grooves for the drawer bottoms
for dk, zb in DRAWER_Z.items():
    up = dk.upper()
    gz0, gz1 = zb + 8.0 - 0.3, zb + 8.0 + DRAWER_BOTTOM_T + 0.3
    PANELS[f"BOXSIDE_L_{up}"].cuts.append(Cut((-BOX_X + DRAWER_T - 7.3, BOX_Y0 + DRAWER_T - 7.3, gz0),
                                              (-BOX_X + DRAWER_T + 1, BOX_Y1 + 1, gz1)))
    PANELS[f"BOXSIDE_R_{up}"].cuts.append(Cut((BOX_X - DRAWER_T - 1, BOX_Y0 + DRAWER_T - 7.3, gz0),
                                              (BOX_X - DRAWER_T + 7.3, BOX_Y1 + 1, gz1)))
    PANELS[f"BOXFRONT_{up}"].cuts.append(Cut((-BOX_X + DRAWER_T - 1, BOX_Y0 + DRAWER_T - 7.3, gz0),
                                             (BOX_X - DRAWER_T + 1, BOX_Y0 + DRAWER_T + 1, gz1)))


# ---------------------------------------------------------------- cam-lock joints
def cam_joint(jid, bolt_panel, bolt_pos, bolt_into, cam_panel, cam_pos, cam_into, cam_mouth,
              bore_from, bore_dir, step):
    """One cam + bolt + cover cap. The bolt screws into bolt_panel, the cam sits in cam_panel."""
    hole(bolt_panel, bolt_pos, bolt_into, BOLT_HOLE_D, BOLT_HOLE_DEPTH, "bolt")
    hole(cam_panel, cam_pos, cam_into, CAM_D, CAM_DEPTH, "cam")
    hole(cam_panel, bore_from, bore_dir, EDGE_BORE_D, CAM_B + 1.0, "edge_bore")
    add_part("bolt", bolt_panel, bolt_pos, bolt_into, joint=jid, step=step)
    add_part("cam", cam_panel, cam_pos, cam_into, xdir=cam_mouth, joint=jid, step=step)
    add_part("cap", cam_panel, cam_pos, cam_into, xdir=cam_mouth, joint=jid, step=step)


def dowel_joint(jid, edge_panel, pos, into_edge, face_panel, step):
    """One 8x30 dowel: 20 mm in the edge of edge_panel, 10 mm in the face of face_panel."""
    hole(edge_panel, pos, into_edge, DOWEL_D, DOWEL_EDGE_DEPTH, "dowel")
    hole(face_panel, pos, tuple(-c for c in into_edge), DOWEL_D, DOWEL_FACE_DEPTH, "dowel")
    add_part("dowel", edge_panel, pos, into_edge, joint=jid, step=step)


for sx, sname in ((-1, "L"), (1, "R")):
    side, div = f"SIDE_{sname}", f"DIV_{sname}"
    x_side_mid = sx * (X_SIDE_IN + T / 2)       # 791
    x_div_mid = sx * (X_DIV_IN + T / 2)         # 273
    out = (float(sx), 0.0, 0.0)                 # pointing away from the centre
    inw = (float(-sx), 0.0, 0.0)

    # TOP on SIDE: bolts in the underside of the top, cams in the inner face of the side
    for y in CAM_Y:
        cam_joint(f"TOP-{side}", "TOP", (x_side_mid, y, Z_IN1), (0, 0, 1),
                  side, (sx * X_SIDE_IN, y, Z_IN1 - CAM_B), out, (0, 0, 1),
                  (x_side_mid, y, Z_IN1), (0, 0, -1), "top")
    for y in DOWEL_Y:
        dowel_joint(f"TOP-{side}", side, (x_side_mid, y, Z_IN1), (0, 0, -1), "TOP", "top")

    # TOP on DIVIDER: cams in the door-bay face of the divider
    for y in CAM_Y:
        cam_joint(f"TOP-{div}", "TOP", (x_div_mid, y, Z_IN1), (0, 0, 1),
                  div, (sx * X_DIV_OUT, y, Z_IN1 - CAM_B), inw, (0, 0, 1),
                  (x_div_mid, y, Z_IN1), (0, 0, -1), "top")
    for y in DOWEL_Y:
        dowel_joint(f"TOP-{div}", div, (x_div_mid, y, Z_IN1), (0, 0, -1), "TOP", "top")

    # DIVIDER on BOTTOM
    for y in CAM_Y:
        cam_joint(f"BOTTOM-{div}", "BOTTOM", (x_div_mid, y, Z_IN0), (0, 0, -1),
                  div, (sx * X_DIV_OUT, y, Z_IN0 + CAM_B), inw, (0, 0, -1),
                  (x_div_mid, y, Z_IN0), (0, 0, 1), "base")
    for y in DOWEL_Y:
        dowel_joint(f"BOTTOM-{div}", div, (x_div_mid, y, Z_IN0), (0, 0, 1), "BOTTOM", "base")

    # BOTTOM between SIDES: bolts in the inner face of the side, cams in the upper face of the bottom
    zc = Z0 + T / 2                              # 159
    for y in CAM_Y:
        cam_joint(f"BOTTOM-{side}", side, (sx * X_SIDE_IN, y, zc), out,
                  "BOTTOM", (sx * (X_SIDE_IN - CAM_B), y, Z_IN0), (0, 0, -1), out,
                  (sx * X_SIDE_IN, y, zc), inw, "base")
    for y in DOWEL_Y:
        dowel_joint(f"BOTTOM-{side}", "BOTTOM", (sx * X_SIDE_IN, y, zc), inw, side, "base")

    # shelf pin holes: 2 rows x 5 in the side and in the door-bay face of the divider
    for y in PIN_ROWS_Y:
        for z in PIN_Z:
            hole(side, (sx * X_SIDE_IN, y, z), out, PIN_D, PIN_HOLE_DEPTH, "pin")
            hole(div, (sx * X_DIV_OUT, y, z), inw, PIN_D, PIN_HOLE_DEPTH, "pin")
        add_part("pin", side, (sx * X_SIDE_IN, y, SHELF_PIN_Z), out, xdir=(0, 0, 1), step="shelf")
        add_part("pin", div, (sx * X_DIV_OUT, y, SHELF_PIN_Z), inw, xdir=(0, 0, 1), step="shelf")

    # hinges: cup in the door, mounting plate on the side
    door = f"DOOR_{sname}"
    x_hinge_edge = sx * (X_SIDE_IN - REVEAL)     # door edge on the hinge side
    x_cup = x_hinge_edge - sx * CUP_EDGE
    for z in (FRONT_Z0 + HINGE_FROM_END, FRONT_Z1 - HINGE_FROM_END):
        hole(door, (x_cup, Y_FRONT_IN, z), (0, -1, 0), CUP_D, CUP_DEPTH, "cup")
        for dz in (-22.5, 22.5):
            hole(door, (x_cup - sx * 9.5, Y_FRONT_IN, z + dz), (0, -1, 0), 2.5, 11.0, "pilot")
            add_part("screw", door, (x_cup - sx * 9.5, Y_FRONT_IN, z + dz), (0, -1, 0),
                     step="hinge", size="3.5x13", head="pan")
        add_part("hinge", door, (x_cup, Y_FRONT_IN, z), (0, -1, 0), xdir=out, step="hinge",
                 plate_y=HINGE_PLATE_Y, side=sx)
        add_part("hinge_plate", side, (sx * X_SIDE_IN, HINGE_PLATE_Y, z), out, xdir=(0, -1, 0),
                 step="hinge")
        for dz in (-16.0, 16.0):
            hole(side, (sx * X_SIDE_IN, HINGE_PLATE_Y, z + dz), out, 2.5, 11.0, "pilot")
            add_part("screw", side, (sx * X_SIDE_IN, HINGE_PLATE_Y, z + dz), out,
                     step="hinge", size="3.5x13", head="pan", lift=2.0)

    # door pull: vertical brass bar near the inner edge of the door
    x_pull = sx * (X_DIV_OUT + REVEAL + 35.0)
    zm = (FRONT_Z0 + FRONT_Z1) / 2
    add_part("pull", door, (x_pull, YF, zm), (0, 1, 0), xdir=(0, 0, 1), step="pull")
    for dz in (-PULL_CC / 2, PULL_CC / 2):
        hole(door, (x_pull, YF, zm + dz), (0, 1, 0), 4.5, T + 2, "through")
        add_part("mscrew", door, (x_pull, Y_FRONT_IN, zm + dz), (0, -1, 0), step="pull")

    # drawer slides on the drawer-bay face of the divider, three screws each
    for dk, zb in DRAWER_Z.items():
        zs = zb + DRAWER_H / 2
        add_part("slide", div, (sx * X_DIV_IN, SLIDE_Y, zs), out,
                 xdir=(0, 1, 0), step="slide", drawer=dk, side=sx)
        for y in (-158.0, -30.0, 130.0):
            hole(div, (sx * X_DIV_IN, y, zs), out, 2.5, 11.0, "pilot")
            add_part("screw", div, (sx * X_DIV_IN, y, zs), out, step="slide", size="3.5x13",
                     head="pan", lift=1.2)

# drawer pulls and the screws holding the fronts to the boxes
for dk, zb in DRAWER_Z.items():
    front = f"FRONT_{dk.upper()}"
    fz = PANELS[front].centre[2]
    add_part("pull", front, (0.0, YF, fz), (0, 1, 0), xdir=(1, 0, 0), step="pull")
    for dx in (-PULL_CC / 2, PULL_CC / 2):
        hole(front, (dx, YF, fz), (0, 1, 0), 4.5, T + 2, "through")
        hole(f"BOXFRONT_{dk.upper()}", (dx, Y_FRONT_IN + DRAWER_T, fz), (0, -1, 0), 4.5, DRAWER_T + 2, "through")
        add_part("mscrew", f"BOXFRONT_{dk.upper()}", (dx, Y_FRONT_IN + DRAWER_T, fz), (0, -1, 0),
                 step="pull", length=40.0)
    # drawer box: two dowels and two screws per corner
    up = dk.upper()
    for sx in (-1, 1):
        sname = "L" if sx < 0 else "R"
        bside = f"BOXSIDE_{sname}_{up}"
        x_face = sx * (BOX_X - DRAWER_T)          # inner face of the box side
        x_out = sx * BOX_X
        for yj, member, z_lo in ((BOX_Y0 + DRAWER_T / 2, f"BOXFRONT_{up}", zb),
                                 (BOX_Y1 - DRAWER_T / 2, f"BOXBACK_{up}", zb + 14.0)):
            for z in (z_lo + 34.0, zb + DRAWER_H - 24.0):
                dowel_joint(f"{bside}-{member}", member, (x_face, yj, z), (float(-sx), 0, 0), bside, "drawer")
            zs_ = (z_lo + zb + DRAWER_H) / 2 + 6.0
            hole(bside, (x_out, yj, zs_), (float(-sx), 0, 0), 4.5, DRAWER_T + 1, "through", csk=8.0)
            hole(member, (x_face, yj, zs_), (float(-sx), 0, 0), 3.0, 40.0 - DRAWER_T, "pilot")
            add_part("screw", bside, (x_out, yj, zs_), (float(-sx), 0, 0), step="drawer",
                     size="4x40", head="csk")

# legs: steel plate, four screws, turned leg with an M8 hanger bolt
_s = sin(radians(LEG_SPLAY))
_c = cos(radians(LEG_SPLAY))
for (lx, ly) in LEG_POS:
    dx = (1 if lx > 0 else -1) * 0.7071
    dy = (1 if ly > 0 else -1) * 0.7071
    axis_down = (dx * _s, dy * _s, -_c)           # leg axis, pointing to the floor
    add_part("leg_plate", "BOTTOM", (lx, ly, Z0), (0, 0, 1), xdir=(1, 0, 0), step="legs",
             axis=axis_down)
    for ox, oy in ((-27, -27), (27, -27), (-27, 27), (27, 27)):
        hole("BOTTOM", (lx + ox, ly + oy, Z0), (0, 0, 1), 2.5, 12.0, "pilot")
        add_part("screw", "BOTTOM", (lx + ox, ly + oy, Z0), (0, 0, 1), step="legs", size="4x16",
                 head="csk", lift=LEG_PLATE_T)
    add_part("leg", "BOTTOM", (lx, ly, Z0 - LEG_PLATE_T), tuple(-a for a in axis_down),
             xdir=(dy, -dx, 0.0), step="legs")
# centre foot removed: four legs carry it, and a fifth peg spoils the silhouette
# add_part("foot", "BOTTOM", (FOOT_POS[0], FOOT_POS[1], Z0), (0, 0, 1), step="legs")

# cable ports in the back panel
for sx in (-1, 1):
    px, pz = sx * (X_DIV_OUT + BAY_SIDE / 2), Z_IN0 + 70.0
    hole("BACK", (px, Y_BACK_F, pz), (0, 1, 0), 60.0, BACK_T + 2, "through")
    add_part("grommet", "BACK", (px, Y_BACK_F, pz), (0, 1, 0), step="back")

# the drawer members of the runners, three screws each into the box sides. They come last, so that
# every other screw keeps its number, and they belong to the box: they ride in with the drawer.
for dk, zb in DRAWER_Z.items():
    for sx, sname in ((-1, "L"), (1, "R")):
        for ds in SLIDE_BOX_SLOTS:
            at = (sx * BOX_X, SLIDE_Y + ds, zb + DRAWER_H / 2)
            hole(f"BOXSIDE_{sname}_{dk.upper()}", at, (float(-sx), 0, 0), 2.5, 11.0, "pilot")
            add_part("screw", f"BOXSIDE_{sname}_{dk.upper()}", at, (float(-sx), 0, 0), step="drawer",
                     size="3.5x13", head="pan", lift=X_DIV_IN - SLIDE_WEB - BOX_X, runner=True)


# ---------------------------------------------------------------- bill of materials
HARDWARE_NAMES = {
    "dowel": "Beech dowel 8 x 30",
    "bolt": "Cam bolt, 34 mm, screw-in",
    "cam": "Cam lock 15 mm, zinc",
    "cap": "Cover cap 17 mm",
    "pin": "Shelf pin 5 mm",
    "hinge": "Cup hinge 35 mm, inset, soft-close",
    "hinge_plate": "Hinge mounting plate",
    "slide": "Ball bearing slide 350 mm",
    "pull": "Brass bar pull, 96 mm centres",
    "mscrew": "Machine screw M4",
    "leg_plate": "Angled leg plate 70 x 70, M8",
    "leg": "Walnut leg 140 mm, brass ferrule, M8",
    "foot": "Centre support foot, adjustable",
    "grommet": "Cable grommet 60 mm",
}


def bom():
    rows = {}
    for p in PARTS:
        if p.kind == "screw":
            name = f"Screw {p.params.get('size')} {'countersunk' if p.params.get('head') == 'csk' else 'pan head'}"
        elif p.kind == "mscrew":
            name = f"Machine screw M4 x {int(p.params.get('length', 25))}"
        else:
            name = HARDWARE_NAMES[p.kind]
        rows[name] = rows.get(name, 0) + 1
    return rows


def cut_list():
    rows = {}
    for p in PANELS.values():
        l, w, t = p.cut_size()
        k = (p.mark, p.name, round(l, 1), round(w, 1), round(t, 1), p.mat)
        rows[k] = rows.get(k, 0) + 1
    return rows


if __name__ == "__main__":
    print(f"DD-01  {W:.0f} x {D:.0f} x {H:.0f} mm")
    for (mark, name, l, w, t, mat), n in sorted(cut_list().items()):
        print(f"  {mark}  {n} x {name:22s} {l:7.1f} x {w:6.1f} x {t:4.1f}  {mat}")
    print("hardware:")
    for name, n in sorted(bom().items()):
        print(f"  {n:3d} x {name}")
    print("panels", len(PANELS), "hardware parts", len(PARTS),
          "holes", sum(len(p.holes) for p in PANELS.values()))
