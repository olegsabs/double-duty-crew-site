"""How every part of the living room film moves. Pure Python: no Blender, so it can be checked in a second.

A motion is given by its SPEED at a few frames (straight lines between them); the way is the integral, scaled to the
distance. So speed never jumps except where a part meets a hard stop, and that jump is a number written here.
Units: millimetres, degrees, kilograms, frames (24 a second)."""
from bisect import bisect_right

FPS = 24.0
G = 9810.0                      # mm/s2

# 5/16 in lag bolt: 9 threads to the inch. One turn takes it 25.4 / 9 mm into the stud, no more and no less.
LAG_PITCH = 25.4 / 9
LAG_TURNS = 2.25                # what is left to drive when the film opens
LAG_TRAVEL = LAG_TURNS * LAG_PITCH
M10_PITCH = 1.5


class Run:
    """keys: (frame, relative speed). at(f) = share of the way done, 0..1."""

    def __init__(self, *keys, dist=1.0):
        self.f = [float(k[0]) for k in keys]
        self.v = [float(k[1]) for k in keys]
        self.dist = dist
        self.s = [0.0]
        for i in range(len(keys) - 1):
            self.s.append(self.s[-1] + (self.v[i] + self.v[i + 1]) / 2 * (self.f[i + 1] - self.f[i]))
        self.t0, self.t1 = self.f[0], self.f[-1]

    def share(self, f):
        if f <= self.t0:
            return 0.0
        if f >= self.t1:
            return 1.0
        i = bisect_right(self.f, f) - 1
        n, u = self.f[i + 1] - self.f[i], f - self.f[i]
        return (self.s[i] + self.v[i] * u + (self.v[i + 1] - self.v[i]) * u * u / (2 * n)) / self.s[-1]

    def left(self, f):
        """Distance still to go."""
        return self.dist * (1.0 - self.share(f))

    def speed(self, f):
        """mm (or degrees) a frame, just before f."""
        return (self.left(f - 1e-3) - self.left(f)) / 1e-3

    def peak(self):
        return max(self.v) * self.dist / self.s[-1]

    def accel(self):
        """largest change of speed, mm/s2"""
        k = self.dist / self.s[-1] * FPS * FPS
        return max(abs(b - a) / (d - c) * k for a, b, c, d in zip(self.v, self.v[1:], self.f, self.f[1:]))

    def hit(self):
        """speed at the stop, mm/s"""
        return self.v[-1] * self.dist / self.s[-1] * FPS


def bolt(t0):
    """A hand drill on low: it runs at one speed while the thread only cuts wood; when the washer starts to press on
    the plate the torque climbs, the last third of a turn takes as long as the turn before it, and it stops dead."""
    return Run((t0, 0), (t0 + 4, 1.0), (t0 + 31, 1.0), (t0 + 38, 0.42), (t0 + 44, 0.16), dist=LAG_TURNS * 360.0)


R = dict(
    LAG4=bolt(1), LAG2=bolt(3),
    # 65 in television, about 23 kg, two pairs of hands: off, across the room, slower and slower, a wait at arm's length of the wall
    tv_fly=Run((46, 0), (62, 1.0), (80, 1.0), (114, 0), dist=1500.0),
    tv_in=Run((124, 0), (129, 1.0), (137, 0.8), (144, 0), dist=120.0),
    tv_hook=Run((147, 0), (151, 1.0), (156, 0.7), (158, 0.35), dist=18.0),         # let down, not dropped: 18 mm in half a second
    # a walnut shelf, about 4 kg with its bores: a snug fit on the rods, so the push is even and it ends on the wall
    lo_fly=Run((150, 0), (166, 1.0), (182, 1.0), (208, 0), dist=1700.0),
    lo_in=Run((213, 0), (216, 1.0), (226, 0.9), (230, 0.4), dist=150.0),
    hi_fly=Run((166, 0), (182, 1.0), (198, 1.0), (224, 0), dist=1700.0),
    hi_in=Run((229, 0), (232, 1.0), (242, 0.9), (246, 0.4), dist=150.0),
    vase_fly=Run((226, 0), (236, 1.0), (242, 1.0), (259, 0), dist=900.0),
    vase_down=Run((259, 0), (262, 1.0), (267, 0.35), (269, 0.12), dist=50.0),
    books_fly=Run((236, 0), (248, 1.0), (256, 1.0), (273, 0), dist=1150.0),
    books_down=Run((273, 0), (276, 1.0), (281, 0.35), (283, 0.15), dist=50.0),
    # a push of the hand, the slides roll on, the last 45 mm are the damper's: it takes most of the speed away at once, the rest slowly
    drawer=Run((322, 0), (327, 1.0), (337, 0.80), (341, 0.30), (348, 0.14), (354, 0.05), dist=300.0),
    door=Run((336, 0), (343, 1.0), (353, 0.95), (359, 0.32), (368, 0.08), dist=95.0),
)


def table():
    rows = []
    for k, r in R.items():
        unit = "deg" if k in ("LAG4", "LAG2", "door") else "mm"
        rows.append((k, r.t0, r.t1, r.dist, unit, r.peak(), r.accel() / (G if unit == "mm" else 1), r.hit()))
    return rows


def check():
    """The laws the film promises; raises if one is broken."""
    for k in ("LAG4", "LAG2"):
        r = R[k]
        assert r.peak() <= 25.0, f"{k}: {r.peak():.1f} degrees a frame, a hexagon starts to flicker"
        for f in range(int(r.t0), int(r.t1) + 1):                               # turn and way locked
            turns, way = r.left(f) / 360.0, LAG_TRAVEL * (1 - r.share(f))
            assert abs(turns * LAG_PITCH - way) < 1e-9
    for k, r in R.items():
        if k in ("LAG4", "LAG2", "door"):
            continue
        assert r.accel() < 0.62 * G, f"{k}: {r.accel() / G:.2f} g, nobody carries it like that"
        if k.endswith("_fly"):
            assert r.v[-1] == 0
    assert R["tv_fly"].accel() < 0.25 * G and R["tv_hook"].hit() < 40
    for k in ("tv_hook", "vase_down", "books_down"):
        t = (R[k].t1 - R[k].t0) / FPS
        assert t > (2 * R[k].dist / G) ** 0.5, f"{k}: faster than falling"
    return True


if __name__ == "__main__":
    print(f"lag bolt: pitch {LAG_PITCH:.3f} mm, {LAG_TURNS} turns = {LAG_TRAVEL:.2f} mm")
    print(f"{'part':11s} frames     distance      peak/frame   g      at the stop, per second")
    for k, a, b, d, u, p, g, h in table():
        print(f"{k:11s} {a:3.0f}..{b:3.0f}  {d:7.1f} {u:3s}  {p:7.2f}  {g if u == 'mm' else float('nan'):6.2f}  {h:7.1f}")
    print("laws hold:", check())
