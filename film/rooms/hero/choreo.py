"""DD-01 choreography: who moves when, how far and how.

Pure Python (no Blender), 24 frames per second, distances in millimetres.

Every part has a home (the assembled console) and one or more Moves that bring it home.
A Move is the cabinetmaker's gesture: fly to the hole, wait a breath, press in.

    flight   soft start, long soft arrival, stops `gap` short of home
    wait     aligned and still
    press    profile "press":  starts slowly, ends at speed, dead stop (wood does not bounce)
             profile "thread": turns while it goes, travel = turns x pitch, slows as torque rises
             profile "soft":   eases out (only things with a damper: drawers, doors)
             profile "lock":   no travel, only the cam's rotation

Panels move along a vector in the console's axes. Hardware moves along its own insertion
axis (local +Z = out of the hole) and may spin around it.

plan() is the order of assembly, step by step: the drawing sheets are made from it.
plan(film=True) is the film: it opens on one joint, the front right corner of the base, told
slowly and in close-up (act_one), and only then lets the rest of the kit follow.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import cos, pi, radians, sin, sqrt

import profiles
import spec

FPS = 24
HOVER = 420.0            # the body floats this high until the legs are on
CAM_LOCK_DEG = profiles.CAM_TURN    # how far a cam turns from open to locked (not measured on a real fitting)


@dataclass
class Move:
    t0: float                    # first frame of the flight
    D: float                     # start distance, mm
    gap: float                   # distance at the wait, mm
    fly: float
    wait: float
    press: float
    axis: tuple = (0.0, 0.0, 1.0)   # unit vector: console axes for panels, local Z for hardware
    profile: str = "press"
    turns: float = 0.0           # full turns made during the press (positive = clockwise, tightening)
    step: int = 0                # assembly step this move belongs to, 1..len(STEPS)
    leave: bool = False          # the same gesture played backwards: out of the seat, a breath, away

    @property
    def t1(self):
        return self.t0 + self.fly + self.wait + self.press

    def dist(self, f):
        """Distance from home at frame f."""
        if self.leave:
            f = self.t0 + self.t1 - f
        f = f - self.t0
        if f <= 0:
            return self.D
        if f < self.fly:
            u = f / self.fly
            return self.gap + (self.D - self.gap) * (1 - u ** 1.5) ** 4
        f -= self.fly
        if f < self.wait:
            return self.gap
        if self.press <= 0:
            return 0.0
        u = (f - self.wait) / self.press
        if u >= 1:
            return 0.0
        return self.gap * (1 - self.progress(u))

    def progress(self, u):
        if self.profile == "thread":
            return (1 - cos(pi * u ** 0.85)) / 2          # ease in, longer ease out
        if self.profile == "soft":
            return 1 - (1 - u) ** 2.6
        if self.profile == "lock":
            return (1 - cos(pi * u)) / 2
        if self.profile == "pull":                         # the panel a turning cam draws home
            return 1 - profiles.cam_gap(profiles.CAM_TURN * (1 - cos(pi * u)) / 2) / profiles.PULL
        if self.profile == "ease":
            return u * u * (3 - 2 * u)
        return u ** 1.6                                    # ends at speed

    def spin(self, f):
        """Remaining rotation in radians (0 at home). Positive = still has to turn clockwise."""
        if not self.turns or self.leave:
            return 0.0
        f = f - self.t0 - self.fly - self.wait
        if f <= 0:
            return 2 * pi * self.turns
        if f >= self.press:
            return 0.0
        return 2 * pi * self.turns * (1 - self.progress(f / self.press))


@dataclass
class Swing:
    """A door on its hinges. It stands `angle` degrees open (positive = anticlockwise seen from
    above) about a vertical line through `pivot` (mm from the panel's centre), and from t0 it
    swings shut in n frames: slowly off the mark, quickly through the middle, softly home."""
    t0: float
    n: float
    angle: float
    pivot: tuple
    step: int = 0

    @property
    def t1(self):
        return self.t0 + self.n

    def theta(self, f):
        """Radians still open at frame f."""
        u = (f - self.t0) / self.n
        if u <= 0:
            return radians(self.angle)
        if u >= 1:
            return 0.0
        return radians(self.angle) * (1 - u ** 1.5) ** 2.4

    def offset(self, f):
        """What the turn does to the panel's centre: the pivot line stays where it is."""
        t = self.theta(f)
        px, py = self.pivot[0], self.pivot[1]
        return px - (px * cos(t) - py * sin(t)), py - (px * sin(t) + py * cos(t)), 0.0


@dataclass
class Track:
    name: str
    kind: str                    # panel / hardware kind / root
    moves: list = field(default_factory=list)
    shown: tuple | None = None   # (first, last) frame the object is rendered at all; None = always
    swings: list = field(default_factory=list)

    def offset(self, f):
        x = y = z = 0.0
        for m in self.moves:
            d = m.dist(f)
            x += m.axis[0] * d
            y += m.axis[1] * d
            z += m.axis[2] * d
        for s in self.swings:
            o = s.offset(f)
            x, y, z = x + o[0], y + o[1], z + o[2]
        return x, y, z

    def spin(self, f):
        return sum(m.spin(f) for m in self.moves) + sum(s.theta(f) for s in self.swings)

    @property
    def span(self):
        both = list(self.moves) + list(self.swings)
        if not both:
            return 0.0, 0.0
        return min(m.t0 for m in both), max(m.t1 for m in both)


class _Steps(list):
    """A list of moves that stamps each new move with the step being planned."""

    def __init__(self, now):
        super().__init__()
        self._now = now

    def append(self, m):
        m.step = self._now["step"]
        super().append(m)


def _Tagged(name, kind, now):
    tr = Track(name, kind)
    tr.moves = _Steps(now)
    return tr


def _unit(v):
    n = sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v), n


# The assembly steps, in order. The film's beats and the drawing sheets both use these.
STEPS = ("fasteners", "body", "back", "top", "legs", "shelves", "drawers", "doors", "touchdown")


# ---------------------------------------------------------------- the exploded pose
# panel key -> list of (vector mm, tag). Tags let one panel arrive in two stages.
EXPLODE = {
    "TOP": [((0, 0, 430), "top")],
    "SIDE_L": [((-330, 0, 0), "sides")],
    "SIDE_R": [((330, 0, 0), "sides")],
    "DIV_L": [((0, 0, 215), "divs")],
    "DIV_R": [((0, 0, 215), "divs")],
    "BACK": [((0, 360, 0), "back_y"), ((0, 0, 400), "back_z")],
    "DOOR_L": [((0, -800, 0), "doors")],
    "DOOR_R": [((0, -800, 0), "doors")],
    "SHELF_L": [((0, -300, 0), "shelves")],
    "SHELF_R": [((0, -300, 0), "shelves")],
    "FRONT_LO": [((0, -70, 0), "fronts"), ((0, -590, 0), "drawer_lo")],
    "FRONT_HI": [((0, -70, 0), "fronts"), ((0, -730, 0), "drawer_hi")],
}
for _dk, _dy in (("LO", -590), ("HI", -730)):
    for _k in ("BOXSIDE_L", "BOXSIDE_R", "BOXFRONT", "BOXBACK", "BOXBOTTOM"):
        EXPLODE[f"{_k}_{_dk}"] = [((0, _dy, 0), f"drawer_{_dk.lower()}")]

# hardware kind -> (start distance, gap at the wait, fly, wait, press, profile)
SEAT = {
    "dowel": (70, 22, 18, 4, 7, "press"),
    "bolt": (85, 12, 18, 4, 20, "thread"),
    "cam": (55, 15, 16, 3, 6, "press"),
    "cap": (70, 4, 14, 3, 4, "press"),
    "pin": (50, 9.5, 14, 3, 6, "press"),
    "grommet": (60, 8, 16, 3, 6, "press"),
    "hinge": (70, 13, 18, 4, 8, "press"),
    "hinge_plate": (55, 12, 16, 5, 5, "press"),
    "slide_outer": (60, 3, 20, 4, 5, "press"),
    "slide_mid": (60, 3, 20, 4, 5, "press"),
    "pull": (80, 3, 18, 4, 5, "press"),
    "leg_plate": (90, 3, 20, 4, 6, "press"),
    "leg": (200, 3.75, 30, 5, 40, "thread"),
    "screw_3.5x13": (100, 14, 14, 3, 24, "thread"),
    "screw_4x16": (140, 17, 16, 3, 24, "thread"),
    "mscrew": (70, 26, 16, 3, 36, "thread"),
}
PITCH = {"bolt": profiles.BOLT_THREAD["pitch"], "leg": 1.25, "screw_3.5x13": 1.6, "screw_4x16": 1.8, "mscrew": 0.7}


def _seat_key(part):
    if part.kind == "screw":
        return f"screw_{part.params['size']}"
    return part.kind


def hw_move(part, t0, kind=None):
    k = kind or _seat_key(part)
    D, gap, fly, wait, press, prof = SEAT[k]
    if k == "mscrew":
        gap = float(part.params.get("length", 25.0)) + 1.0
        D = gap + 45
    turns = gap / PITCH[k] if prof == "thread" else 0.0
    return Move(t0, D, gap, fly, wait, press, (0, 0, 1), prof, turns)


# ---------------------------------------------------------------- tools
@dataclass
class Tool:
    """A driver blade that serves one fastener. Not a part of the piece: it is in no parts list."""
    key: str
    kind: str                    # "bit"
    host: str                    # the panel it travels with
    pos: tuple                   # mm, where its origin is while it stands in the seated fastener
    into: tuple
    xdir: tuple
    like: str                    # kind of the fastener it serves (its seat is turned the same way)


HERO_JOINT = "BOTTOM-SIDE_R"     # the joint the film is built around
STANDBY = 180.0                  # mm: the right side waits this far out while its two bolts are driven
Z = (0.0, 0.0, 1.0)


def seat_axes(into, xdir):
    """Local x, y, z of a seat in the console's axes (the same rule as geo.orient)."""
    n = sqrt(sum(c * c for c in into))
    z = tuple(-c / n for c in into)
    d = sum(a * b for a, b in zip(xdir, z))
    x = tuple(a - b * d for a, b in zip(xdir, z))
    if sqrt(sum(c * c for c in x)) < 1e-6:
        x = (1.0, 0.0, 0.0) if abs(z[0]) < 0.9 else (0.0, 1.0, 0.0)
        d = sum(a * b for a, b in zip(x, z))
        x = tuple(a - b * d for a, b in zip(x, z))
    n = sqrt(sum(c * c for c in x))
    x = tuple(c / n for c in x)
    y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0])
    return x, y, z


def to_local(v, axes):
    """A vector given in the console's axes, in the axes of a seat."""
    return tuple(sum(a * b for a, b in zip(v, ax)) for ax in axes)


def cam_local(v, part):
    """A vector given in the console's axes, in the axes of a cam or of its cap. Their home is
    the locked cam, so their seat stands CAM_LOCK_DEG back from the seat's own axes (build._seat)."""
    a, b, c = to_local(v, seat_axes(part.into, part.xdir))
    t = radians(CAM_LOCK_DEG)
    return (a * cos(t) - b * sin(t), a * sin(t) + b * cos(t), c)


def hero_parts():
    """{kind: [the one in front, its twin at the back]} for the hero joint."""
    out = {}
    for p in spec.PARTS:
        if p.joint.startswith(HERO_JOINT) and p.step == "base":
            out.setdefault(p.kind, []).append(p)
    return {k: sorted(v, key=lambda p: p.pos[1]) for k, v in out.items()}


def tools():
    """One blade for each bolt and each cam of the hero joint."""
    out = []
    H = hero_parts()
    reach = profiles.BALL_AT + profiles.HEAD_FLAT - profiles.BIT["in_bolt"] + profiles.BIT["tip"]
    for p in H["bolt"]:
        pos = tuple(p.pos[i] - p.into[i] * reach for i in range(3))
        out.append(Tool("bit_" + p.key.split("_")[1] + "a", "bit", p.host, pos, p.into, p.xdir, "bolt"))
    for p in H["cam"]:
        out.append(Tool("bit_" + p.key.split("_")[1] + "b", "bit", p.host, p.pos, p.into, p.xdir, "cam"))
    return out


# ---------------------------------------------------------------- act one: the first joint
# Frames. One story, told once in close-up; the twin at the back of the same edge echoes it.
A1 = dict(
    echo=4,                      # the twin runs this many frames behind
    bolt=(-14, 70.0, 24, 16, 58),        # t0, start distance, fly, wait at the hole, turning in
    bit_in=(0, 40.0, 5.0, 16, 3, 5),     # the blade finds the cross: t0, from, pause at, fly, wait, plunge
    # A blade leaves the way it came, along its own axis, and as slowly as its arrival was quick:
    # out of the cross, a breath, away. It used to be whisked off sideways in five frames, a tenth
    # of the picture a frame: on the dark stage nobody saw it, on sand it was a black dart.
    # The first blade has to be gone by the time the side sets off (dock), for the base comes up its
    # axis: it is no longer rendered once it has left the picture.
    # (the tip crosses the left edge of the picture at 33.5 mm, f107; the base would touch its far end at f111.)
    bit_out=(2, 6.0, 6, 0, 46.0, 18, 108),   # after the seat: beat, out of the cross mm, frames, breath, away to mm, frames, last frame rendered
    dowel=6, cam=24,             # they go into the base early, out of the first frame
    dock=(106, 46, 7, 22),       # the side: t0, fly, wait with the ball at the mouth of the bore, press
    bit2_in=(172, 150.0, 6.0, 18, 4, 5),      # after the side is home (f181), not into the camera's swing
    lock=(199, 48),              # both cams turn together: start, frames
    bit2_out=(4, 7.0, 8, 3, 70.0, 26),       # beat, out of the cam mm, frames, breath, away to mm, frames
    cap=(274, 70.0, 4.0, 22, 5, 5),
    cap_aside=60.0,              # the cap waits this far to the side of the cam, out of the blade's way
    hold=20,
)


def act_one(track, now):
    """The hero joint. Fills the tracks and returns (last frame, keys it has dealt with, beats)."""
    H = hero_parts()
    T = {t.key: t for t in tools()}
    e = A1["echo"]
    beats = {}
    gap = 12.0
    turns = gap / PITCH["bolt"]
    t_lock, n_lock = A1["lock"]

    now["step"] = 1
    for i, p in enumerate(H["dowel"]):
        track(p.key, "dowel").moves.append(hw_move(p, A1["dowel"] + i * e))
    for i, p in enumerate(H["cam"]):
        track(p.key, "cam").moves.append(hw_move(p, A1["cam"] + i * e))

    # the bolt waits at its hole, the blade finds its cross, they turn in together
    t0, D, fly, wait, press = A1["bolt"]
    for i, p in enumerate(H["bolt"]):
        m = Move(t0 + i * e, D, gap, fly, wait, press, Z, "thread", turns)
        track(p.key, "bolt").moves.append(m)
        tool = T["bit_" + p.key.split("_")[1] + "a"]
        tb = track(tool.key, "bit")
        tb.moves.append(Move(m.t0, gap, gap, fly, wait, press, Z, "thread", turns))      # rides the bolt
        b0, bD, bgap, bfly, bwait, bpress = A1["bit_in"]
        tb.moves.append(Move(b0 + i * e, bD, bgap, bfly, bwait, bpress, Z, "press"))
        beat, back, n_back, breath, away, n_away, gone = A1["bit_out"]
        tb.moves.append(Move(m.t1 + beat, away, back, n_away, breath, n_back, Z, "ease", leave=True))
        tb.shown = (0, gone + i * e)
        beats.setdefault("bolt", (m.t0 + fly + wait, m.t1))

    # the side comes over, stops with the ball at the mouth of the bore, goes on, and stops a
    # hair short: the last 1.3 mm belong to the cam
    now["step"] = 2
    d0, dfly, dwait, dpress = A1["dock"]
    at_mouth = profiles.BALL_AT + profiles.HEAD_FLAT + 2.0 - profiles.PULL
    side = track("SIDE_R", "panel")
    dock = Move(d0, STANDBY - profiles.PULL, at_mouth, dfly, dwait, dpress, (1.0, 0.0, 0.0), "ease")
    side.moves.append(dock)
    side.moves.append(Move(0, profiles.PULL, profiles.PULL, 0, t_lock, n_lock, (1.0, 0.0, 0.0), "pull"))
    beats["dock"] = (d0, dock.t1)

    # the blade stands in the cam, turns it half a turn, the joint closes
    for i, p in enumerate(H["cam"]):
        m = Move(t_lock, 0, 0, 0, 0, n_lock, Z, "lock", CAM_LOCK_DEG / 360.0)
        track(p.key, "cam").moves.append(m)
        tool = T["bit_" + p.key.split("_")[1] + "b"]
        tb = track(tool.key, "bit")
        tb.moves.append(Move(t_lock, 0, 0, 0, 0, n_lock, Z, "lock", CAM_LOCK_DEG / 360.0))
        b0, bD, bgap, bfly, bwait, bpress = A1["bit2_in"]
        tb.moves.append(Move(b0 + i * e, bD, bgap, bfly, bwait, bpress, Z, "press"))
        beat, back, n_back, breath, away, n_away = A1["bit2_out"]
        out = Move(m.t1 + beat, away, back, n_away, breath, n_back, Z, "ease", leave=True)
        tb.moves.append(out)
        tb.shown = (b0 + i * e, out.t1)
    beats["lock"] = (t_lock, t_lock + n_lock)

    c0, cD, cgap, cfly, cwait, cpress = A1["cap"]
    end = c0
    for i, p in enumerate(H["cap"]):
        m = Move(c0 + i * e, cD, cgap, cfly, cwait, cpress, Z, "press")
        track(p.key, "cap").moves.append(m)
        # It comes in on a slant from the middle of the base, not down the axis: the blade that
        # turned the cam stood on that axis a moment ago.
        aside = cam_local((-1.0, 0.0, 0.0), p)
        track(p.key, "cap").moves.append(Move(c0 + i * e, A1["cap_aside"], 0.0, cfly, 0, 0, aside, "press"))
        end = max(end, m.t1)
    beats["cap"] = (c0, end)
    end += A1["hold"]
    beats["joint"] = (0, end)
    keys = {p.key for ps in H.values() for p in ps} | {"SIDE_R"}
    return end, keys, beats


# ---------------------------------------------------------------- act two: the kit closes
# The camera leaves the cap and backs away for the rest of the film. Nothing but the first joint
# exists yet: every other part is rendered only from the frame it sets off, and it sets off from
# well outside the picture, so the first frame of this act is the last frame of the first, and
# nothing ever appears in view: it arrives. A part comes fast, slows into a breath short of its
# seat, waits, and goes home.
#
# First the camera drifts left and looks into the corner: the right side gets its fittings,
# from the cap upwards. Then it swings out to the front right while the rest comes as a wave
# that runs away from the first joint: dividers from above, shelves from the front, the left
# side from the left, the back down its grooves. The top, the legs, the drawers and the doors
# gather around the body and hang there a moment, each on the line it will travel, and close.
# Frames are counted from the end of act one.
FOREVER = 10 ** 6
A2 = dict(
    hold=10,                       # the camera rests on the cap, and the two takes are joined in this rest (join_film.py)
    far_hw=(300.0, 10),            # hardware sets off this much further out, and takes this much longer
    # A cap comes in from the front of the piece, from outside the picture (the camera is close by
    # then, and a brass disc that begins to exist in mid air beside its cam is seen doing it), and
    # covers its last 70 mm along its own axis: cap_from is how far in front it sets off (mm),
    # cap_far[1] how many frames longer than a plain fitting it takes.
    cap_far=(900.0, 20), cap_from=1300.0,
    # The caps under the top go on with the camera right in front of the open bays. They wait for
    # it to climb over the top, whose front edge then hides them, and come from close by:
    # (frames after the last cam has turned, stagger, further out, frames more)
    top_caps=(10, 2, 120.0, 0),
    # The right side is dressed, from the cap upwards: (start, stagger, further out, frames more).
    # The picture is growing all the while, so each group sets off from further away than the last.
    dress=dict(plate_lo=(44, 0, 300, 8), screws_lo=(62, 7, 300, 8), pin_front=(100, 0, 350, 10),
               pin_rear=(166, 0, 750, 18), plate_hi=(156, 0, 600, 16), screws_hi=(172, 7, 600, 16),
               cams=(190, 12, 650, 16), dowels=(204, 18, 700, 18)),   # (start, stagger, further out, frames more)
    plates=172,                    # the leg plates and their screws are on by now, out of sight under the base
    # panel: (start, from how far mm, fly, wait, press, gap). The gap is longer than the bolts stand proud
    # (36.4 mm): the panel stops ABOVE its bolts, and its last travel is 40 to 50 pixels of a 1920 picture.
    div_r=(224, 1100, 62, 8, 12, 40), div_l=(282, 1100, 58, 8, 12, 40), side_l=(376, 900, 54, 8, 12, 40),
    shelf_r=(320, 1300, 60, 5, 10, 14), shelf_l=(444, 1700, 60, 5, 10, 14), back=(416, 1000, 58, 8, 12, 30),
    shelf_drop=(12.0, 6),          # a shelf slides in this far above its pins, then drops on them
    base_bolts=dict(div_r=(204, 4, 650, 16), div_l=(264, 4, 650, 16)), side_l_kit=340,
    # what gathers around the body and waits: (start, from how far, fly), then where it hangs
    top_in=(482, 1300, 84), top_hang=360.0, top=(570, 58, 8, 16, 16),
    # the back and the top wait high over the piece, under the overhead box: (how much higher they
    # come from, above the box; frames they take to come down to where they wait)
    from_above=(2200.0, 100),
    legs=(546, 12, 1500, 56),      # start, stagger, from how far in front, fly; then each turns up into its plate
    drawers_in=(560, 1700, 74), drawer_hang={"lo": 380.0, "hi": 480.0},
    # the drawers wait for the camera: it watches the top close on the side first, then comes down to them
    drawer_lo=(666, 50, 6, 18, 24), drawer_hi=(682, 50, 6, 18, 24),
    doors_in=(600, 1700, 74, 16), door_hang=(420.0, 22.0),                     # ..., stagger; out mm, open degrees
    door_l=(732, 44, 4, 6, 14, 30), door_r=(748, 44, 4, 6, 14, 30),            # start, fly, wait, press, gap, swing
    # the front right leg waits for the door, rises under it in the same picture and turns up into its plate:
    # (frames before the door is shut, fly, wait, press)
    leg_last=(30, 24, 6, 32),
    touchdown=(50, 6, 6, 14.0),    # down, a breath this far (mm) above the floor, down
    end=130,         # the end is the pull back from the foot that has just landed to the whole piece
)
HERO_AT = (750.0, -160.0, 168.0)   # the first joint: the wave starts here
HERE = ("BOTTOM", "SIDE_R")        # the two panels of the first joint are there from the start


def act_two(T, tracks, track, parts, lock, now, beats):
    """Everything after the first joint. T: the frame act one ends on."""
    def away(p):                   # the wave: nearest the first joint goes first
        return sqrt(sum((p.pos[i] - HERO_AT[i]) ** 2 for i in range(3)))

    def appear(name, kind, t):
        tr = track(name, kind)
        if tr.shown is None or t < tr.shown[0]:
            tr.shown = (t, FOREVER)

    def there(host):
        """The frame from which a panel is in the film."""
        if host in HERE:
            return T
        tr = tracks.get(host)
        if tr is None or tr.shown is None:
            raise ValueError(f"{host} is used before it is brought in")
        return tr.shown[0]

    def swarm(group, t0, stagger, order=away, far=None):
        """Hardware comes in one after another, each from far out along its own axis and never
        before the panel it belongs to. Returns the frame the last one is home."""
        extra, more = A2["far_hw"] if far is None else far
        end = t0
        for i, p in enumerate(sorted(group, key=order)):
            m = hw_move(p, max(t0 + i * stagger, there(p.host) + 2))
            m.D += extra
            m.fly += more
            track(p.key, p.kind).moves.append(m)
            appear(p.key, p.kind, m.t0)
            end = max(end, m.t1)
        return end

    def bring(key, name, vec, profile="press"):
        """A panel comes from far out along vec, slows into its gap, waits, and goes home. What
        it carries (dowels, cams, pins, slides, hinge plates) comes with it, already fitted."""
        t0, D, fly, wait, press, gap = A2[name]
        axis, _n = _unit(vec)
        m = Move(T + t0, D, gap, fly, wait, press, axis, profile)
        track(key, "panel").moves.append(m)
        appear(key, "panel", m.t0)
        beats[name] = (m.t0, m.t1)
        return m

    def gather(key, t0, D, fly, vec):
        """A panel comes from far out to the place where it will hang."""
        axis, _n = _unit(vec)
        track(key, "panel").moves.append(Move(t0, D, 0.0, fly, 0, 0, axis, "press"))
        appear(key, "panel", t0)

    def lower(key):
        """A panel that waits high over the piece stands under the overhead box: from the frame
        it exists its shadow lies on the floor below (the top took a quarter off the floor in
        one frame). So it starts above the box, where it shades nothing, and comes down to its
        place slowly, out of the picture, while the eye is elsewhere: the floor darkens over
        seconds, as it would under a panel on a crane."""
        extra, frames = A2["from_above"]
        tr = track(key, "panel")
        t0 = min(m.t0 for m in tr.moves)
        tr.moves.append(Move(t0 - frames, extra, 0.0, frames, 0, 0, up, "press"))
        appear(key, "panel", t0 - frames)

    def close(joint, home):
        """The panel is home: its cams turn, and the caps cover them."""
        end = lock(parts("cam", joint=joint), home + 4, 2, order=away)
        # A cap covers its last 70 mm along its own axis, as the first one does in close-up. The way
        # to there is from the front, through the open face of the body: along its own axis from
        # 970 mm out it went straight through the right side and through the left shelf.
        group = parts("cap", joint=joint)
        more = A2["cap_far"][1]
        swarm(group, end - 2, 3, far=(0.0, more))
        for p in group:
            m = track(p.key, "cap").moves[-1]
            track(p.key, "cap").moves.append(
                Move(m.t0, A2["cap_from"], 0.0, m.fly, 0, 0, cam_local((0.0, -1.0, 0.0), p), "press"))
        return home + 4, end

    D = A2["dress"]
    beats["rest"] = (T, T + A2["hold"])

    # --- the right side gets its fittings, from the cap upwards --------------------------------
    side = lambda **kw: parts(host="SIDE_R", **kw)             # noqa: E731
    lo = lambda p: p.pos[2] < 340                              # noqa: E731

    def dress(name, group):
        t0, stagger, far, more = D[name]
        return swarm(group, T + t0, stagger, far=(far, more))

    now["step"] = 8
    dress("plate_lo", [p for p in side(kind="hinge_plate") if lo(p)])
    dress("screws_lo", [p for p in side(kind="screw", step="hinge") if lo(p)])
    dress("plate_hi", [p for p in side(kind="hinge_plate") if not lo(p)])
    dress("screws_hi", [p for p in side(kind="screw", step="hinge") if not lo(p)])
    now["step"] = 6
    dress("pin_front", [p for p in side(kind="pin") if p.pos[1] < 0])
    dress("pin_rear", [p for p in side(kind="pin") if p.pos[1] > 0])
    now["step"] = 4
    dress("cams", side(kind="cam", step="top"))
    e = dress("dowels", side(kind="dowel", step="top"))
    beats["dress"] = (T + D["plate_lo"][0], e)
    now["step"] = 5
    for p in parts("leg_plate") + parts("screw", step="legs"):
        appear(p.key, p.kind, T + A2["plates"])

    # --- the body: right divider, its shelf, left divider, left side, its shelf, the back --------
    now["step"] = 2
    up, left, front = (0.0, 0.0, 1.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)
    for key, name in (("DIV_R", "div_r"), ("DIV_L", "div_l")):
        t0, stagger, far, more = A2["base_bolts"][name]
        swarm(parts("bolt", joint=f"BOTTOM-{key}"), T + t0, stagger, far=(far, more))
        m = bring(key, name, up)
        close(f"BOTTOM-{key}", m.t1)
    swarm(parts(joint="BOTTOM-SIDE_L", host="BOTTOM", where=lambda p: p.kind in ("dowel", "cam")),
          T + A2["side_l_kit"], 3, order=lambda p: ({"cam": 0, "dowel": 1}[p.kind], away(p)))
    m = bring("SIDE_L", "side_l", left)
    beats["lock_base"] = close("BOTTOM-SIDE_L", m.t1)

    now["step"] = 6
    drop, n_drop = A2["shelf_drop"]
    for key, name in (("SHELF_R", "shelf_r"), ("SHELF_L", "shelf_l")):
        m = bring(key, name, front, "soft")
        track(key, "panel").moves.append(Move(m.t1, drop, drop, 0, 0, n_drop, up, "press"))
    now["step"] = 3
    m = bring("BACK", "back", up)
    lower("BACK")

    # --- the top comes down from far above, hangs, and closes the body -----------------------------
    now["step"] = 4
    t0, far, fly = A2["top_in"]
    gather("TOP", T + t0, far, fly, up)
    lower("TOP")
    t0, fly, wait, press, gap = A2["top"]
    m = Move(T + t0, A2["top_hang"], gap, fly, wait, press, up, "press")
    track("TOP", "panel").moves.append(m)
    beats["top"] = (m.t0, m.t1)
    l2 = lock(parts("cam", step="top"), m.t1 + 4, 2, order=away)
    beats["lock_top"] = (m.t1 + 4, l2)
    t0, stagger, far, more = A2["top_caps"]
    beats["caps"] = (l2 + t0, swarm(parts("cap", step="top"), l2 + t0, stagger, far=(far, more)))
    # The two cable grommets go into the back now, from inside, while the top hides them. Right after
    # the back they were two loose dark rings floating in front of the open body; and they cannot come
    # with the back, whose way down would take them through the rear edge of the right shelf.
    now["step"] = 3
    swarm(parts("grommet"), l2 + t0, 4, far=(far, more))
    now["step"] = 4

    # --- legs: each slides in over the floor from the front, rises, and turns up into its plate ------
    now["step"] = 5
    t0, stagger, far, fly = A2["legs"]
    lg = T + t0
    for i, p in enumerate(sorted(parts("leg"), key=away)):
        t = T + t0 + i * stagger
        tr = track(p.key, p.kind)
        tr.moves.append(Move(t, far, 0.0, fly, 0, 0, to_local(front, seat_axes(p.into, p.xdir)), "press"))
        m = hw_move(p, t + fly - 12)
        tr.moves.append(m)
        appear(p.key, p.kind, t)
        lg = max(lg, m.t1)
    beats["legs"] = (T + t0, lg)

    # --- drawers, complete with fronts and pulls: they gather in front, hang, and run in ------------
    now["step"] = 7
    g0, far, gfly = A2["drawers_in"]
    end = T
    for i, dk in enumerate(("lo", "hi")):
        t0, fly, wait, press, gap = A2[f"drawer_{dk}"]
        for k in ("FRONT", "BOXSIDE_L", "BOXSIDE_R", "BOXFRONT", "BOXBACK", "BOXBOTTOM"):
            key = f"{k}_{dk.upper()}"
            gather(key, T + g0 + i * 10, far, gfly, front)
            m = Move(T + t0, A2["drawer_hang"][dk], gap, fly, wait, press, front, "soft")
            track(key, "panel").moves.append(m)
            end = max(end, m.t1)
    beats["drawers"] = (T + A2["drawer_lo"][0], end)

    # --- doors: they gather a little open, go in on their hinges, a click, and swing shut ------------
    now["step"] = 8
    g0, far, gfly, stagger = A2["doors_in"]
    out, open_deg = A2["door_hang"]
    for i, (key, name, sign) in enumerate((("DOOR_L", "door_l", -1.0), ("DOOR_R", "door_r", 1.0))):
        t0, fly, wait, press, gap, n = A2[name]
        gather(key, T + g0 + i * stagger, far, gfly, front)
        m = Move(T + t0, out, gap, fly, wait, press, front, "press")
        tr = track(key, "panel")
        tr.moves.append(m)
        p = spec.PANELS[key]
        pivot = (sign * p.size[0] / 2, -p.size[1] / 2, 0.0)        # the front edge on the hinge side
        sw = Swing(m.t1 + 4, n, sign * open_deg, pivot)
        sw.step = now["step"]
        tr.swings.append(sw)
        end = max(end, sw.t1)
    beats["doors"] = (T + A2["door_l"][0], end)

    # --- the last leg: front right, under the door that has just shut ---------------------------------
    before, fly, wait, press = A2["leg_last"]
    last = tracks[min(parts("leg"), key=away).key]
    slide, rise = last.moves
    rise.fly, rise.wait, rise.press = fly, wait, press
    rise.t0 = end - before
    slide.t0 = rise.t0 + 12 - slide.fly
    last.shown = (slide.t0, FOREVER)
    end = rise.t1 - 4
    beats["leg_last"] = (rise.t0 + fly, rise.t1)

    # --- whatever a panel carries and nobody brought comes with the panel ---------------------------
    for p in spec.PARTS:
        names = [f"{p.key}_{m}" for m in ("outer", "mid", "inner")] if p.kind == "slide" else [p.key]
        for name in names:
            tr = tracks.get(name)
            if tr is not None and tr.shown is not None:
                continue
            host = p.host
            if name.endswith("_inner"):
                host = f"BOXSIDE_{'L' if p.params['side'] < 0 else 'R'}_{p.params['drawer'].upper()}"
            if host in HERE:
                if tr is not None and tr.moves:        # the first joint's own parts: act one brought them
                    continue
                raise ValueError(f"{name} on {host} has no way in")
            # a cam nobody flew in is turned all the same: it rides its panel like the rest, and
            # must not hang in the dark where the panel will set off from, mirrored in the lacquer
            appear(name, f"slide_{name.rsplit('_', 1)[1]}" if p.kind == "slide" else p.kind, there(host))

    # --- touchdown -------------------------------------------------------------------------------
    now["step"] = 9
    td0 = end + 6
    fly, wait, press, gap = A2["touchdown"]
    m = Move(td0, HOVER, gap, fly, wait, press, (0, 0, 1), "press")
    track("DD01", "root").moves.append(m)
    beats["touchdown"] = (td0, m.t1)
    beats["end"] = (m.t1, m.t1 + A2["end"])


# ---------------------------------------------------------------- the schedule
def plan(film=False):
    """Returns {object name: Track} and the named beats. film=False: the order of assembly, as
    the drawings tell it. film=True: the film, which opens on the hero joint."""
    tracks: dict[str, Track] = {}
    beats: dict[str, tuple] = {}

    now = {"step": 1}
    done: set = set()            # parts and panels act one has already brought home

    def track(name, kind):
        if name not in tracks:
            tracks[name] = _Tagged(name, kind, now)
        return tracks[name]

    def parts(kind=None, host=None, joint=None, step=None, where=None):
        out = [p for p in spec.PARTS
               if p.key not in done
               and (kind is None or p.kind == kind) and (host is None or p.host == host or p.host in host)
               and (joint is None or p.joint.startswith(joint)) and (step is None or p.step == step)
               and (where is None or where(p))]
        return sorted(out, key=lambda p: (round(p.pos[0]), round(p.pos[1]), round(p.pos[2])))

    def ripple(group, t0, stagger, kind=None, order=None):
        """Schedule a group of hardware one after another. Returns the frame the last one is home."""
        if order:
            group = sorted(group, key=order)
        end = t0
        for i, p in enumerate(group):
            m = hw_move(p, t0 + i * stagger, kind)
            track(p.key, p.kind).moves.append(m)
            end = max(end, m.t1)
        return end

    def panel(key, tag, t0, fly, wait, press, gap, profile="press"):
        for vec, tg in EXPLODE[key]:
            if tg != tag:
                continue
            axis, D = _unit(vec)
            m = Move(t0, D, min(gap, D * 0.5), fly, wait, press, axis, profile)
            track(key, "panel").moves.append(m)
            return m.t1
        raise KeyError((key, tag))

    def group_panels(tag, t0, fly, wait, press, gap, profile="press", stagger=0, keys=None):
        end = t0
        ks = keys or [k for k, lst in EXPLODE.items() if any(tg == tag for _, tg in lst)]
        for i, k in enumerate([k for k in ks if k not in done]):
            end = max(end, panel(k, tag, t0 + i * stagger, fly, wait, press, gap, profile))
        return end

    front_first = lambda p: (p.pos[1], abs(p.pos[0]))            # noqa: E731
    left_right = lambda p: (p.pos[0], p.pos[1])                  # noqa: E731

    def lock(group, t0, stagger, order=left_right):
        end = t0
        for i, p in enumerate(sorted(group, key=order)):
            m = Move(t0 + i * stagger, 0, 0, 0, 0, 16, (0, 0, 1), "lock", CAM_LOCK_DEG / 360.0)
            track(p.key, "cam").moves.append(m)
            end = max(end, m.t1)
        return end

    # --- The film: the first joint in close-up, then the kit closes around it ----------
    if film:
        t, keys, b = act_one(track, now)
        beats.update(b)
        done |= keys
        act_two(t, tracks, track, parts, lock, now, beats)
        return tracks, beats

    t = 24
    beats["hold"] = (0, t)

    # --- 1. Fasteners find their panels ---------------------------------------------
    a = ripple(parts("dowel", step="base"), t, 3, order=left_right)
    b = ripple(parts("dowel", step="top"), t + 14, 3, order=left_right)
    c = ripple(parts("bolt", step="base"), t + 26, 3, order=left_right)
    d = ripple(parts("bolt", step="top"), t + 40, 3, order=left_right)
    e = ripple(parts("cam"), t + 58, 2, order=left_right)
    g = ripple(parts("grommet"), t + 70, 6)
    beats["fasteners"] = (t, max(a, b, c, d, e, g))
    t = max(a, b, c, d, e, g)

    # --- 2. Sides close onto the base, dividers come down ----------------------------
    now["step"] = 2
    s_end = group_panels("sides", t - 10, 44, 6, 14, 16)
    d_end = group_panels("divs", t + 22, 44, 6, 14, 16, stagger=8)
    beats["body"] = (t - 10, max(s_end, d_end))
    t = max(s_end, d_end)

    l1 = lock(parts("cam", step="base"), t + 4, 2)
    beats["lock_base"] = (t + 4, l1)

    # --- 3. Back panel: forward, then down its grooves --------------------------------
    now["step"] = 3
    by = panel("BACK", "back_y", l1 - 30, 36, 0, 8, 12, "soft")
    bz = panel("BACK", "back_z", by + 2, 46, 6, 14, 14)
    beats["back"] = (l1 - 30, bz)

    # --- 4. Top lands on eight dowels and eight bolts, cams lock ----------------------
    now["step"] = 4
    tp = panel("TOP", "top", bz - 26, 58, 8, 16, 16)
    beats["top"] = (bz - 26, tp)
    l2 = lock(parts("cam", step="top"), tp + 4, 2)
    beats["lock_top"] = (tp + 4, l2)

    # --- 5. Caps ------------------------------------------------------------------------
    cp = ripple(parts("cap"), l2 - 8, 2, order=left_right)
    beats["caps"] = (l2 - 8, cp)

    # --- 6. Legs: plate, four clocked screws, the leg turns home ----------------------
    now["step"] = 5
    t = cp - 16
    pl = ripple(parts("leg_plate"), t, 6, order=left_right)
    sc = ripple(parts("screw", step="legs"), pl - 14, 2, order=left_right)
    lg = ripple(parts("leg"), sc - 30, 8, order=left_right)
    beats["legs"] = (t, lg)

    # --- 7. Shelves ---------------------------------------------------------------------
    now["step"] = 6
    pn = ripple(parts("pin"), lg - 44, 3, order=left_right)
    sh = group_panels("shelves", pn - 8, 40, 5, 10, 12, stagger=6)
    beats["shelves"] = (lg - 44, sh)

    # --- 8. Slides and drawers -------------------------------------------------------------
    now["step"] = 7
    t = sh - 30
    slides = parts("slide")
    end = t
    for i, p in enumerate(sorted(slides, key=left_right)):
        for member in ("outer", "mid"):
            m = hw_move(p, t + i * 5, f"slide_{member}")
            track(f"{p.key}_{member}", f"slide_{member}").moves.append(m)
            end = max(end, m.t1)
    ss = ripple(parts("screw", step="slide"), end - 12, 2, order=left_right)
    # fronts onto their boxes, pulls and machine screws
    fr = group_panels("fronts", t, 30, 4, 8, 8, stagger=8)
    pu = ripple(parts("pull", host=("FRONT_LO", "FRONT_HI")), fr - 4, 6)
    ms = ripple(parts("mscrew", host=("BOXFRONT_LO", "BOXFRONT_HI")), fr, 3)
    t = max(ss, pu, ms)
    lo = group_panels("drawer_lo", t - 20, 50, 6, 18, 24, "soft")
    hi = group_panels("drawer_hi", t - 4, 50, 6, 18, 24, "soft")
    beats["drawers"] = (sh - 30, max(lo, hi))

    # --- 9. Hinges, doors, pulls -------------------------------------------------------
    now["step"] = 8
    t = max(lo, hi) - 70
    hp = ripple(parts("hinge_plate"), t, 4, order=left_right)
    hs = ripple(parts("screw", step="hinge", where=lambda p: p.host.startswith("SIDE")), hp - 10, 2,
                order=left_right)
    hc = ripple(parts("hinge"), t + 8, 4, order=left_right)
    hcs = ripple(parts("screw", step="hinge", where=lambda p: p.host.startswith("DOOR")), hc - 8, 2,
                 order=left_right)
    dp = ripple(parts("pull", host=("DOOR_L", "DOOR_R")), t + 20, 8)
    dm = ripple(parts("mscrew", host=("DOOR_L", "DOOR_R")), dp - 6, 3)
    t = max(hs, hcs, dm, max(lo, hi) - 30)
    dr = group_panels("doors", t - 12, 54, 6, 16, 20, "soft", stagger=10)
    beats["doors"] = (max(lo, hi) - 70, dr)

    # --- 10. Touchdown --------------------------------------------------------------------
    now["step"] = 9
    td0 = dr + 10
    root = track("DD01", "root")
    root.moves.append(Move(td0, HOVER, 0.0, 62, 0, 0, (0, 0, 1), "soft"))
    beats["touchdown"] = (td0, td0 + 62)
    beats["end"] = (td0 + 62, td0 + 62 + 72)
    return tracks, beats


# ---------------------------------------------------------------- the words beside the film
# The page that scrolls the film shows a text card beside each beat. When a card stands is written here,
# next to the timing it hangs on, as a distance from the beats themselves, never as a frame number: change
# a beat and its card moves with it. tools/scroll_frames.py writes the ranges into every set's meta.json,
# and the page reads them from the set it shows (the names are the page's data-card).
# card: ((beat, 0 = its start or 1 = its end, frames after that), the same for the last frame of the card)
CARDS = dict(
    bolt=(("bolt", 0, -26), ("bolt", 1, 14)),                    # from the film's first frame
    dock=(("dock", 0, -2), ("dock", 1, 5)),
    cam=(("lock", 0, -7), ("lock", 1, 15)),
    cap=(("cap", 0, -6), ("rest", 1, 0)),
    hinges=(("dress", 0, 2), ("div_r", 0, 12)),
    divider=(("div_r", 0, 22), ("div_r", 1, 6)),
    divider2=(("shelf_r", 0, 0), ("shelf_r", 1, 10)),
    carcass=(("back", 0, -4), ("shelf_l", 1, 13)),
    top=(("top", 0, -10), ("lock_top", 1, 0)),
    drawers=(("caps", 0, -4), ("drawers", 1, 2)),
    doors=(("drawers", 1, 10), ("doors", 1, 2)),
    legs=(("leg_last", 0, 14), ("touchdown", 1, 14)),
    done=(("end", 0, 38), ("end", 1, 4)),                        # past the film's last frame: it stays
)


def cards(beats=None):
    """[(card, first frame, last frame)] of the film, in order; two cards never stand at once."""
    beats = beats or plan(film=True)[1]
    out = []
    for name, ends in CARDS.items():
        a, b = (int(round(beats[beat][end] + more)) for beat, end, more in ends)
        if b <= a or (out and a <= out[-1][2]):
            raise ValueError(f"card {name}: frames {a}..{b} do not follow {out[-1] if out else 'the start'}; "
                             "see choreo.CARDS")
        out.append((name, a, b))
    return out


def duration(beats):
    return int(round(max(b[1] for b in beats.values())))


if __name__ == "__main__":
    import sys
    tracks, beats = plan(film="film" in sys.argv)
    for k, (a, b) in beats.items():
        print(f"  {k:10s} {a:6.0f} .. {b:6.0f}   {a / FPS:5.1f}s .. {b / FPS:5.1f}s")
    print("tracks", len(tracks), "frames", duration(beats), f"= {duration(beats) / FPS:.1f} s")
    kinds = {}
    for tr in tracks.values():
        kinds[tr.kind] = kinds.get(tr.kind, 0) + 1
    print(kinds)
    names = {p.key for p in spec.PARTS if p.kind not in ("slide",)} | set(spec.PANELS) | {t.key for t in tools()}
    missing = sorted(n for n in names if n not in tracks and n != "BOTTOM")
    print("not animated:", len(missing), missing[:40])
