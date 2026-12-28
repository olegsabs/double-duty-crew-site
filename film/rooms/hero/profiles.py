"""Turned profiles, key sizes and the kinematics of the fasteners, in millimetres.

One file feeds the 3D meshes (hardware.py), the motion (choreo.py) and the section drawings
(sheets.py), so the cut-away on the drawing sheet is the same shape the film shows, and the
panel in the film closes exactly as far as the cam drawn here pulls it.
"""
from math import asin, cos, pi, radians, sin, sqrt

# ---------------------------------------------------------------- cam bolt
# The head is a ball Ø7 whose centre lies 34 mm from the seat (= spec.CAM_B): with the joint
# closed it sits on the cam's axis. The neck Ø4.2 is what the cam's slot lets through. The
# collar (Ø7.8) and the ball both pass down the Ø8 bore in the edge of the other panel.
BALL_R = 3.5
BALL_AT = 34.0
NECK_R = 2.1
HEAD_FLAT = 2.4           # the ball is cut flat this far past its centre; the flat takes the driver recess


def _ball(n=18):
    """The head from the neck round to the flat: (radius, distance from the seat)."""
    a0 = asin((NECK_R + 0.2) / BALL_R)
    a1 = pi - asin(sqrt(BALL_R ** 2 - (HEAD_FLAT - 0.1) ** 2) / BALL_R)
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((BALL_R * sin(a), BALL_AT - BALL_R * cos(a)))
    return pts


BOLT = ([(0, 0), (3.9, 0), (3.9, 0.9), (3.6, 1.3), (3.0, 1.3), (3.0, 24.8), (2.85, 25.2), (NECK_R, 26.2),
         (NECK_R, 31.0), (NECK_R + 0.06, 31.17)]
        + _ball()
        + [(sqrt(BALL_R ** 2 - HEAD_FLAT ** 2) - 0.1, BALL_AT + HEAD_FLAT), (0, BALL_AT + HEAD_FLAT)])
BOLT_THREAD = dict(core=2.2, crest=3.15, pitch=3.0, length=11.0)     # coarse, like every screw-in cam bolt
BOLT_RECESS = dict(radius=2.1, depth=1.9, wing=1.05)                  # driver recess in the flat of the head

# ---------------------------------------------------------------- cam lock, 15 mm system
# A drum that stands on the floor of its 14 mm bore, so its face lies 0.5 mm under the panel's.
# All depths are measured from the panel face. axis: where the bolt runs. cavity: the chamber the
# ball lives in. slot: height of the cut that lets the neck through as the drum turns.
CAM = dict(radius=7.45, height=13.5, top=0.5, axis=9.0, cavity_r=5.3, cavity=(5.4, 12.6), slot=4.6,
           port_r=3.75, recess=(3.0, 3.2, 1.5))          # driver recess: radius, depth, wing width

# Driver blade (a tool, not a part of the piece). tip: how far its point reaches below its own
# origin when it stands in the cam: the origin is on the panel face.
BIT = dict(length=90.0, tip=CAM["top"] + CAM["recess"][1] - 0.2, in_bolt=1.5)

# Cover cap over the cam
CAP = dict(radius=8.5, height=1.65, plug=2.8, chamfer=0.38)       # chamfer: 45 degrees, cut bright

# Beech dowel
DOWEL = dict(length=30.0, inside=19.5, radius=4.0, chamfer=1.1)

# Hinge mounting plate, cruciform, for a clip-on arm. A cross stamped from sheet steel: the wings
# (across the plate) take the two screws in slots, so the door can still be set up or down; the
# tongue (along the plate, front to back) carries the die-cast body the arm snaps onto.
HINGE_PLATE = dict(t=2.0, wing=(13.0, 50.0), slot=(4.4, 7.6), pitch=32.0,
                   tongue=(-15.5, 21.5, 12.5),             # from, to (towards the front), width
                   body=(-14.5, 20.5, 11.5, 6.6))          # from, to, width, top above the panel

# ---------------------------------------------------------------- how the cam closes the joint
PULL = 1.3                 # mm: the panel is pushed on by hand until this is left, the cam closes the rest
CAM_TURN = 180.0           # degrees from open (mouth to the bolt) to locked, clockwise seen from the driver
CAM_GRIP = (32.0, 150.0)   # the jaws meet the ball at the first angle and have the joint shut at the second
FIT = 0.05                 # clearance between jaw and ball


def cam_gap(theta):
    """Gap left in the joint, mm, when the cam has been turned theta degrees from open.
    Slow to start, quickest at the end, then a dead stop: wood does not bounce."""
    a, b = CAM_GRIP
    if theta <= a:
        return PULL
    if theta >= b:
        return 0.0
    return PULL * (1.0 - ((theta - a) / (b - a)) ** 1.6)


_tracks: dict = {}


def cam_track(R, n=360):
    """Inner outline of the cam's jaws at a height where the ball's section has radius R:
    n polar radii from the cam's axis. The angle runs from the mouth in the direction the bolt
    travels round the cam as the cam is turned.

    Seen from the cam, the ball's centre moves along a spiral: at cam angle t it is cam_gap(t)
    from the axis, at angle t. The outline is the envelope of the ball in all those places, so
    the jaw touches the ball through the whole pull and is never inside it."""
    key = (round(R, 4), n)
    if key not in _tracks:
        steps = int(CAM_TURN * 4)
        path = []
        for k in range(steps + 1):
            t = CAM_TURN * k / steps
            path.append((radians(t), cam_gap(t)))
        out = []
        for i in range(n):
            phi = 2 * pi * i / n
            best = 0.0
            for t, g in path:
                d = phi - t
                rho = g * cos(d) + sqrt(R * R - (g * sin(d)) ** 2)
                if rho > best:
                    best = rho
            out.append(best + FIT)
        _tracks[key] = out
    return _tracks[key]


def ball_section(dz):
    """Radius of the ball's section dz above or below the bolt's axis."""
    return sqrt(max(0.0, BALL_R ** 2 - dz ** 2))
