"""The motor as its makers draw it, and whether it goes on the pad.

The four screws of a motor stand on a circle, and the figure makers print is that circle's DIAMETER. A data sheet's
"16 x 16" is the 16 mm diameter written twice, once for each pair of opposite holes; it is not the side of a square,
whose corners would stand 11.3 mm from the axis instead of 8. iFlight prints both on one page: "16*16-phi3mm" in the
table and "phi16, 4-M3" in the drawing. T-Motor draws its two 16s between opposite holes.

`MOTORS` holds what was read from fourteen makers' drawings on 2026-12-27. Circles and most foot heights are printed on
them; reach, recess and the heights of bell and windings were measured on the drawings to about 0.3 mm. No motor was
measured by hand. The checks put each motor a design names (`design.MOTORS`) on the pad. They never ask `params` where
the holes should be, so a pad drilled for anything but the maker's circle fails.
"""

from functools import lru_cache
from math import cos, radians, sin

from stinger import design
from stinger import equipment as E
from stinger import frame as F
from stinger import hardware as H
from stinger import params as P
from stinger.motor_data import Motor, named

Row = tuple[str, bool, str]
EPS = 1e-3
SCREW_D = 3.0  # M3 on every motor listed
REACH = (2.0, 4.0)  # mm of screw past the mount face. No maker prints a limit; the thread is as deep as the foot
WINDINGS_GAP = 1.0  # mm: the least between a screw's end and the windings behind the foot, where a drawing shows them
TURNING = (7.5, 1.0)  # the largest ring that turns in a foot's recess, about flush with the mount face, and room below
SLEEVE = (8.0, 3.9, 7.0, 22.0)  # the leads: width, top above the mount face, from this radius out to that
GUARD = (15.0, 6.5, 15.5)  # the two arms some feet carry beside the leads: width over both, height, reach
GAP = 0.5  # mm: the least round the foot, and round and under the turning bell
FOOT_ON = 0.95  # share of each threaded lobe of the foot that must lie on carbon


def fitted() -> tuple[Motor, ...]:
    return named(design.MOTORS)


def screw_spots(m: Motor) -> list[tuple[float, float]]:
    """Its four holes in arm coordinates: 45 degrees off the arm, so that the leads leave along it."""
    r = m.circle_d / 2
    return [(P.ARM_LEN + r * cos(a), r * sin(a)) for a in (radians(45 + 90 * k) for k in range(4))]


def _slot(spot, d: float, z0: float, z1: float):
    """The room the pad's own hole takes there: the slot runs along the radius."""
    x, y = spot
    r = ((x - P.ARM_LEN) ** 2 + y**2) ** 0.5
    ux, uy, h = (x - P.ARM_LEN) / r, y / r, P.MOTOR_SLOT / 2
    out = E.cylinder(x, y, z0, z1, d)
    for s in (-1, 1) if h > 0 else ():
        out = out + E.cylinder(x + s * h * ux, y + s * h * uy, z0, z1, d)
    return out


def _share(part, probe) -> float:
    return H.overlap(part, probe) / probe.volume


def redrilled(radius: float):
    """The arm with its four motor holes plugged and drilled again this far from the axis: a pad to test against."""
    pad, t = F.SHEETS["arm"]().solid(), P.T_ARM
    spots = [(P.ARM_LEN + a * radius * 0.5**0.5, b * radius * 0.5**0.5) for a in (1, -1) for b in (1, -1)]
    for x, y in F.motor_bolts((P.ARM_LEN, 0.0)):
        pad = pad + E.cylinder(x, y, 0.0, t, P.D_M3 + P.MOTOR_SLOT + 0.4)
    for spot in spots:
        pad = pad - _slot(spot, P.D_M3, -1.0, t + 1.0)
    return pad


def pad_rows(arm=None) -> list[Row]:
    """The bare arm, lying in its own coordinates, under every motor the design names."""
    arm, t = arm or F.SHEETS["arm"]().solid(), P.T_ARM
    motors = fitted()
    blocked, seats, feet, recess = {}, [], [], []
    for m in motors:
        spots = screw_spots(m)
        cut = sum(H.overlap(arm, E.cylinder(*s, -1.0, t + 1.0, SCREW_D)) for s in spots)
        if cut > EPS:
            blocked[m.name] = round(cut, 1)
        head = H.SIZES["M3"].heads["button"][0]
        lobe = 2 * (m.foot_r - m.circle_d / 2)
        for s in spots:
            seats.append(_share(arm, E.cylinder(*s, 0.0, 0.4, head) - _slot(s, P.D_M3 + 0.02, -1.0, 1.0)))
            feet.append(_share(arm, E.cylinder(*s, t - 0.4, t, lobe) - _slot(s, P.D_M3 + 0.02, t - 1.0, t + 1.0)))
        recess.append(m.recess_d)
    circles = " and ".join(f"{d:g}" for d in sorted({m.circle_d for m in motors}))
    who = ", ".join(design.MOTORS)
    c = (P.ARM_LEN, 0.0)
    turning = H.overlap(arm, E.cylinder(*c, t - TURNING[1], t, TURNING[0]))
    rest = H.overlap(arm, E.cylinder(*c, t - 0.4, t, min(recess)) - E.cylinder(*c, t - 1.0, t + 1.0, P.MOTOR_BORE_D))
    return [
        (
            f"a {who} motor's four screws pass the pad on the maker's {circles} mm circle",
            bool(motors) and not blocked,
            f"carbon in the way, mm3: {blocked}"
            if blocked
            else f"{len(motors)} drawings, holes {motors[0].circle_d / 2:g} mm from the axis, all open",
        ),
        ("the whole ring under a motor screw's head is carbon", min(seats) >= 0.999, f"{100 * min(seats):.1f} %"),
        (
            "each threaded lobe of a motor's foot lies on the pad",
            min(feet) >= FOOT_ON,
            f"{100 * min(feet):.0f} % of the worst, reach up to {max(m.foot_r for m in motors):g} mm",
        ),
        (
            "the bore clears the shaft's turning end and stays inside the foot's recess",
            turning < EPS and P.MOTOR_BORE_D <= min(recess) and rest > EPS,
            f"{P.MOTOR_BORE_D:g} mm bore; up to {TURNING[0]:g} mm turns, the smallest recess is {min(recess):g} mm",
        ),
    ]


def thread_row(joint) -> Row:
    """How far the motor screws go into the motor."""
    past = joint.length - joint.grip
    motors = fitted()
    foot = [m.foot_t for m in motors]
    windings = min((m.windings for m in motors if m.windings), default=None)
    ok = REACH[0] <= past <= REACH[1] and past >= min(foot)
    text = f"M3 x {joint.length:g} reaches {past:.1f} mm past the mount face, {REACH[1]:g} at most; "
    text += f"the threaded foot is {min(foot):g} to {max(foot):g} mm"
    if windings is not None:
        ok = ok and past <= windings - WINDINGS_GAP
        text += f", the nearest windings drawn stand at {windings:g}"
    return ("the motor screws fill the thread and stay out of the windings", ok, text)


def _placed(part, quad: str):
    """From arm coordinates, Z 0 on the mount face, to its place on the frame."""
    from build123d import Axis, Plane, Vector

    out = part.rotate(Axis.Z, P.ARM_ANGLE).translate(Vector(P.S[0], P.S[1], P.Z_ARM + P.T_ARM))
    if "left" in quad:
        out = out.mirror(Plane.YZ)
    if "rear" in quad:
        out = out.mirror(Plane.XZ)
    return out


@lru_cache(maxsize=1)
def envelope() -> dict:
    """What nothing else may enter, in arm coordinates, Z 0 on the mount face: the largest of each over the motors."""
    motors = fitted()
    c, eps = (P.ARM_LEN, 0.0), 0.01
    low = min(m.bell_z for m in motors)
    width, top, r0, r1 = SLEEVE
    leads = E.box(c[0] - r1, -width / 2, eps, c[0] - r0, width / 2, top)
    leads = leads + E.box(c[0] - GUARD[2], -GUARD[0] / 2, eps, c[0], GUARD[0] / 2, GUARD[1])
    return {
        "foot": E.cylinder(*c, eps, low, 2 * (max(m.foot_r for m in motors) + GAP)),
        "bell": E.cylinder(*c, low - GAP, E.MOTOR_H, max(m.bell_d for m in motors) + 2 * GAP),
        "leads": leads,
    }


def room_rows(world: dict, near: float = 0.5) -> list[Row]:
    """The foot, the turning bell and the way out for the leads, on all four arms, against everything fitted."""
    boxes = {n: p.bounding_box() for n, p in world.items() if not n.startswith(("motor_", "prop_"))}
    hits: dict[str, dict[str, float]] = {}
    for quad in P.MOTORS:
        for what, local in envelope().items():
            probe = _placed(local, quad)
            b = probe.bounding_box()
            for n, a in boxes.items():
                if any(getattr(a.min, k) > getattr(b.max, k) + near for k in "XYZ"):
                    continue
                if any(getattr(b.min, k) > getattr(a.max, k) + near for k in "XYZ"):
                    continue
                if (v := H.overlap(world[n], probe)) > EPS:
                    hits.setdefault(what, {})[n] = round(v, 2)
    motors = fitted()
    foot, bell = max(m.foot_r for m in motors), max(m.bell_d for m in motors)
    text = {
        "foot": f"{2 * foot:g} mm across its lobes, {GAP:g} mm all round",
        "bell": f"{bell:g} mm, from {min(m.bell_z for m in motors):g} mm over the pad, {GAP:g} mm all round",
        "leads": f"{SLEEVE[0]:g} x {SLEEVE[1]:g} mm along the arm, {GUARD[0]:g} mm wide beside the foot",
    }
    title = {
        "foot": "nothing is in the way of a motor's foot",
        "bell": "nothing touches a motor's turning bell",
        "leads": "a motor's leads have a way out between two screws",
    }
    return [(title[k], k not in hits, f"cuts into {hits[k]} mm3" if k in hits else text[k]) for k in title]


def checks(world: dict, joints) -> list[Row]:
    """The rows for the dressed quad. The bare arm's rows are among the frame checks."""
    joint = next(j for j in joints if j.name == "motor")
    return [thread_row(joint), *room_rows(world)]
