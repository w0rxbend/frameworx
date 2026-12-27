"""A motor as its makers draw it, put on the frame's pad.

The four screws of a motor stand on a circle, and the figure makers print is that circle's DIAMETER. A data sheet's
"16 x 16" is the 16 mm diameter written twice, once for each pair of opposite holes; it is not the side of a square,
whose corners would stand 11.3 mm from the axis instead of 8. iFlight prints both on one page: "16*16-phi3mm" in the
table and "phi16, 4-M3" in the drawing. T-Motor draws its two 16s between opposite holes.

The leads leave midway between two holes. So with the leads along the arm, the holes stand at 45 degrees to it.

Nothing here asks the frame's parameters where its holes are: a pad drilled for anything but the makers' circles fails.
What carries a screw's head is measured against a plain round hole, so the carbon that a slot takes away counts as gone.
This file is the same in the standalone frames; `motors.py` holds what is the frame's own.
"""

from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, radians, sin

from build123d import Align, Axis, Box, Cylinder, Part, Pos, SkipClean

Row = tuple[str, bool, str]
EPS = 1e-3
GAP = 0.5  # mm: the least round the foot, round and under the turning bell, and below a screw's head
HEAD_GAP = 0.2  # mm: the least round a screw's head or its washer, which do not turn once they are tight
PLAIN = 0.44  # mm a plain hole may be wider than its screw: ISO 273's medium hole (0.4 for M2 and M3) and its mesh
FOOT_ON = 0.95  # share of each threaded lobe of the foot that must lie on the pad
SLOT_ON = 0.75  # share of a washer's ring, and of a lobe, that must be left where one slot serves two circles.
# Only the shortest slot from one circle to the other may take any of it
WINDINGS_GAP = 1.0  # mm: the least between a screw's end and the windings behind the foot, where a drawing shows them
NEAR = 30.0  # mm round a motor's axis that is looked at, or as far as its leads lie on the arm
KEY = 45.0  # mm: how far below a screw's head the driver has to come straight up


@dataclass(frozen=True)
class Motor:
    name: str
    size: str  # the class a frame names
    bell_d: float
    circle_d: float  # DIAMETER of the circle the four screws stand on: opposite holes are this far apart
    foot_t: float  # height of the threaded foot: all the thread there is
    foot_r: float  # farthest point of its four lobes from the axis
    recess_d: float  # inside this the foot does not touch the pad
    bell_z: float  # lower edge of the bell above the mount face
    windings: float | None = None  # where the windings begin, if the drawing shows them


@dataclass(frozen=True)
class Class_:
    """What all the motors of one screw size share."""

    screw_d: float
    reach: tuple[float, float]  # mm of screw past the mount face. No maker prints a limit
    turning: tuple[float, float]  # the room for the shaft's end: diameter, below the mount face
    sleeve: tuple[float, float, float]  # the leads: width, top above the mount face, from this radius outward
    guard: tuple[float, float, float]  # the two arms some feet carry beside the leads: width over both, height, reach


M3 = Class_(3.0, (2.0, 4.0), (7.5, 1.0), (8.0, 3.9, 7.0), (15.0, 6.5, 15.5))
# no drawing gives the leads of the small motors: as wide as between the guard's two arms, under the bell's edge
M2 = Class_(2.0, (2.0, 3.0), (4.2, 1.6), (8.0, 3.4, 6.0), (10.4, 4.6, 10.9))


@dataclass(frozen=True)
class Mount:
    """How the frame holds a motor: its pads, the hole it drills, the screw it calls for."""

    motors: tuple[Motor, ...]
    kind: Class_
    centres: dict  # quadrant -> (x, y) of the motor's axis
    out: dict  # quadrant -> unit vector along the arm, away from the body
    z_face: float  # the mount face
    t_pad: float  # what lies under it, down to the pad's own underside
    hole_d: float
    bore_d: float
    wall: float  # the least the frame keeps round a hole
    z_seat: float  # the head, or its washer, bears up against this
    washer: tuple[float, float]  # outside diameter and thickness, or (head's diameter, 0) without one
    head: tuple[float, float]  # diameter, height
    screw: float  # its length under the head
    driver_d: float
    leads_to: float  # how far from the axis the leads lie on the arm before they turn off


def cyl(x, y, z0, z1, d) -> Part:
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def common(a, b) -> float:
    """mm3 that two solids share. Without build123d's clean step, which spoils some of the printed bodies."""
    A, B = a.bounding_box(), b.bounding_box()
    if any(getattr(A.max, k) < getattr(B.min, k) or getattr(B.max, k) < getattr(A.min, k) for k in "XYZ"):
        return 0.0
    with SkipClean():
        r = a & b
    return float(r.volume) if r is not None else 0.0


def cut(a, b):
    with SkipClean():
        return a - b


def share(part, probe) -> float:
    return common(part, probe) / probe.volume


def near(part, xy, far: float = NEAR):
    """What a part has round one motor: every later cut is then a small one. None if it has nothing there."""
    x, y = xy
    b = part.bounding_box()
    if b.min.X > x + far or b.max.X < x - far or b.min.Y > y + far or b.max.Y < y - far:
        return None
    with SkipClean():
        r = part & Pos(x, y, 0) * Box(2 * far, 2 * far, 400.0)
    return r if r is not None and r.volume > 1e-6 else None


def spots(mt: Mount, quad: str, radius: float, angle: float = 45.0) -> list[tuple[float, float]]:
    """Four points this far from a motor's axis, the first `angle` degrees off the arm."""
    (x, y), (ux, uy) = mt.centres[quad], mt.out[quad]
    turns = [radians(angle + 90 * k) for k in range(4)]
    return [(x + radius * (ux * cos(a) - uy * sin(a)), y + radius * (uy * cos(a) + ux * sin(a))) for a in turns]


def circles(mt: Mount) -> list[float]:
    return sorted({m.circle_d for m in mt.motors})


def hole(mt: Mount, quad: str, spot, z0: float, z1: float, grow: float = 0.0, ends=None):
    """The least room the makers' circles ask for at a spot: a round hole for one circle, for two a slot along the
    radius from the first to the last. A frame that takes more than this out of its pad is seen to. `ends` draws any
    other slot, from the axis."""
    (x, y), (cx, cy) = spot, mt.centres[quad]
    d = mt.hole_d + 2 * grow
    r0, r1 = ends or (circles(mt)[0] / 2, circles(mt)[-1] / 2)
    if r1 - r0 < EPS:
        return cyl(x, y, z0, z1, d)
    r = hypot(x - cx, y - cy)
    ux, uy = (x - cx) / r, (y - cy) / r
    mid, turn = (r0 + r1) / 2, degrees(atan2(uy, ux))
    out = Pos(cx + mid * ux, cy + mid * uy, (z0 + z1) / 2) * Box(r1 - r0, d, z1 - z0).rotate(Axis.Z, turn)
    for at in (r0, r1):
        out = out + cyl(cx + at * ux, cy + at * uy, z0, z1, d)
    return out


def plain(mt: Mount, spot):
    """A plain round hole for the screw at a spot: what a washer or a foot is expected to lose, and no more."""
    return cyl(*spot, -99, 99, mt.kind.screw_d + PLAIN)


def redrilled(pad, mt: Mount, quad: str, r0: float, r1: float | None = None, angle: float = 45.0):
    """The pad with its motor holes plugged and four drilled again this far from the axis: something to test with.
    With r1 they are slots, from r0 to r1."""
    c, z0, z1 = mt.centres[quad], mt.z_face - mt.t_pad, mt.z_face
    r1 = r1 or r0
    out = pad + cut(cyl(*c, z0, z1, 2 * r1 + mt.hole_d + 1.0), cyl(*c, z0 - 1, z1 + 1, mt.bore_d))
    for s in spots(mt, quad, r0, angle):
        out = cut(out, hole(mt, quad, s, z0 - 1, z1 + 1, ends=(r0, r1)))
    return out


def pad_rows(mt: Mount, pads: dict, seats: dict | None = None) -> list[Row]:
    """Every motor on every pad. pads: quadrant -> the part its foot lies on; seats: the part its heads bear on."""
    blocked, ring, feet, walls, turn, rest = {}, [], [], [], [], []
    ring_kept, feet_kept = [], []  # the same without the room the circles ask for: all of that has to be there
    recess = min(m.recess_d for m in mt.motors)
    z0, z1 = mt.z_face - mt.t_pad, mt.z_face
    for q in mt.centres:
        pad = near(pads[q], mt.centres[q])
        seat = near(seats[q], mt.centres[q]) if seats else pad
        for d in circles(mt):
            for s in spots(mt, q, d / 2):
                pin = cyl(*s, mt.z_seat - 1.0, z1 + 1.0, mt.kind.screw_d)
                v = common(pad, pin) + (common(seat, pin) if seats else 0.0)
                if v > EPS:
                    blocked[f"{d:g} mm circle"] = max(blocked.get(f"{d:g} mm circle", 0.0), round(v, 1))
                bearing = cut(cyl(*s, mt.z_seat, mt.z_seat + 0.4, mt.washer[0]), plain(mt, s))
                ring.append(share(seat, bearing))
                ring_kept.append(share(seat, cut(bearing, hole(mt, q, s, -99, 99, 0.12))))
                wide = mt.hole_d + 2 * mt.wall - 0.02
                shell = cut(cyl(*s, z0 + 0.05, z1 - 0.05, wide), hole(mt, q, s, -99, 99, 0.05))
                walls.append(share(pad, shell))
                for reach in sorted({m.foot_r for m in mt.motors if m.circle_d == d}):
                    lobe = cut(cyl(*s, z1 - 0.4, z1, 2 * (reach - d / 2)), plain(mt, s))
                    feet.append(share(pad, lobe))
                    feet_kept.append(share(pad, cut(lobe, hole(mt, q, s, -99, 99, 0.01))))
        turn.append(common(pad, cyl(*mt.centres[q], z1 - mt.kind.turning[1], z1, mt.kind.turning[0])))
        ledge = cut(cyl(*mt.centres[q], z1 - 0.4, z1, recess), cyl(*mt.centres[q], z1 - 1, z1 + 1, mt.bore_d + 0.02))
        rest.append(share(pad, ledge) if recess > mt.bore_d + 0.1 else 0.0)
    who = ", ".join(dict.fromkeys(m.size for m in mt.motors))
    ds = " and ".join(f"{d:g}" for d in circles(mt))
    slotted = len(circles(mt)) > 1
    least = f", {100 * SLOT_ON:g} % at least beside a slot" if slotted else ""
    small, wide = mt.kind.turning[0], max(m.foot_r for m in mt.motors)
    return [
        (
            f"a {who} motor's four screws go through on the maker's {ds} mm circle",
            not blocked,
            f"in the way, mm3: {blocked}"
            if blocked
            else f"{len(mt.motors)} drawings, holes {' and '.join(f'{d / 2:g}' for d in circles(mt))} mm from the axis",
        ),
        (
            f"the {'ring' if slotted else 'whole ring'} under a motor screw's head is carried",
            min(ring_kept) >= 0.995 and min(ring) >= (SLOT_ON if slotted else 0.995),
            f"{100 * min(ring):.1f} % of the worst, {mt.washer[0]:g} mm across, round a plain hole{least}",
        ),
        (
            "each threaded lobe of a motor's foot lies on the pad",
            min(feet_kept) >= FOOT_ON and min(feet) >= (SLOT_ON if slotted else FOOT_ON),
            f"{100 * min(feet):.0f} % of the worst, reach up to {wide:g} mm{least}",
        ),
        (
            f"at least {mt.wall:g} mm of pad stands round each motor hole",
            min(walls) >= 0.995,
            f"{100 * min(walls):.1f} % of the worst ring is there",
        ),
        (
            "the bore clears the shaft's end and stays inside the foot's recess",
            max(turn) < EPS and min(rest) > 0.9,
            f"{mt.bore_d:g} mm bore; {small:g} mm kept free, the smallest recess is {recess:g} mm",
        ),
    ]


def thread_row(mt: Mount) -> Row:
    """How far the motor screws go into the motor."""
    past = mt.screw - mt.washer[1] - (mt.z_face - mt.z_seat)
    lo, hi = mt.kind.reach
    foot = [m.foot_t for m in mt.motors]
    windings = min((m.windings for m in mt.motors if m.windings), default=None)
    ok = lo - 1e-6 <= past <= hi + 1e-6 and past >= min(foot) - 1e-6
    text = f"M{mt.kind.screw_d:g}x{mt.screw:g} reaches {past:.1f} mm past the mount face, {hi:g} at most;"
    text += f" the threaded foot is {min(foot):g} to {max(foot):g} mm"
    if windings is not None:
        ok = ok and past <= windings - WINDINGS_GAP + 1e-6
        text += f", the nearest windings drawn stand at {windings:g}"
    return ("the motor screws fill the thread and stay out of the windings", ok, text)


def _along(mt: Mount, quad: str, width: float, r0: float, r1: float, z0: float, z1: float):
    """A block on the arm's axis, from r0 to r1 from the motor's axis towards the body."""
    (x, y), (ux, uy) = mt.centres[quad], mt.out[quad]
    block = Pos(-(r0 + r1) / 2, 0, (z0 + z1) / 2) * Box(r1 - r0, width, z1 - z0)
    return block.rotate(Axis.Z, degrees(atan2(uy, ux))).translate((x, y, 0))


def envelope(mt: Mount, quad: str) -> dict:
    """What nothing else may enter round one motor: the largest of each over the motors."""
    c, z, eps = mt.centres[quad], mt.z_face, 0.01
    low = min(m.bell_z for m in mt.motors)
    width, top, r0 = mt.kind.sleeve
    gw, gh, gr = mt.kind.guard
    leads = _along(mt, quad, width, r0, mt.leads_to, z + eps, z + top)
    leads = leads + _along(mt, quad, gw, 0.0, gr, z + eps, z + gh)
    heads = None
    under = mt.z_seat - mt.washer[1] - mt.head[1]
    for d in circles(mt):
        for s in spots(mt, quad, d / 2):
            one = cyl(*s, under - GAP, mt.z_seat - eps, max(mt.washer[0], mt.head[0]) + 2 * HEAD_GAP)
            one = one + cyl(*s, under - KEY, under, mt.driver_d)
            heads = one if heads is None else heads + one
    return {
        "foot": cyl(*c, z + eps, z + low, 2 * (max(m.foot_r for m in mt.motors) + GAP)),
        "bell": cyl(*c, z + low - GAP, z + 16.0, max(m.bell_d for m in mt.motors) + 2 * GAP),
        "leads": leads,
        "heads": heads,
    }


def room_rows(mt: Mount, world: dict) -> list[Row]:
    """The foot, the turning bell, the leads' way out and the screws' heads with their driver, against every part."""
    hits: dict[str, dict[str, float]] = {}
    for q, c in mt.centres.items():
        probes = envelope(mt, q)
        for n, part in world.items():
            local = near(part, c, max(NEAR, mt.leads_to + 8.0))
            if local is None:
                continue
            for what, probe in probes.items():
                if (v := common(local, probe)) > EPS:
                    hits.setdefault(what, {})[n] = round(v, 2)
    foot, bell = max(m.foot_r for m in mt.motors), max(m.bell_d for m in mt.motors)
    width, top, _r = mt.kind.sleeve
    text = {
        "foot": f"{2 * foot:g} mm across its lobes, {GAP:g} mm all round",
        "bell": f"{bell:g} mm, from {min(m.bell_z for m in mt.motors):g} mm over the pad, {GAP:g} mm all round",
        "leads": f"{width:g} x {top:g} mm along the arm to {mt.leads_to:g} mm from the axis,"
        f" {mt.kind.guard[0]:g} mm wide beside the foot",
        "heads": f"{max(mt.washer[0], mt.head[0]):g} mm heads or washers, {HEAD_GAP:g} mm all round,"
        f" a {mt.driver_d:g} mm key, {KEY:g} mm long",
    }
    title = {
        "foot": "nothing is in the way of a motor's foot",
        "bell": "nothing touches a motor's turning bell",
        "leads": "a motor's leads have a way out between two screws",
        "heads": "the motor screws' heads and the key come up from below",
    }
    return [(title[k], k not in hits, f"cuts into {hits[k]} mm3" if k in hits else text[k]) for k in title]
