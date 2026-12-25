"""Checks on the quad as it flies: the frame with every installed printed part, its screws and its gear.

`checks.py` measures the bare frame and `accessories.check()` one printed part at a time. What only shows
when everything is on is here: the joints (`fastening`), and what a crash reaches first. A sibling design
adds its own rows through `design.DRESSED_CHECKS`.
"""

from math import acos, atan2, cos, degrees, hypot, radians, sin

from build123d import Rectangle

from stinger import design, fastening, frame, structure
from stinger import equipment as E
from stinger import params as P
from stinger.checks import EPS, overlap

Row = tuple[str, bool, str]
CORRIDOR = 24.0  # mm either side of the middle: what stands further out does not shield a camera
LENS_BACK = 3.0  # mm: the least a lens stays behind the line from the bumper to the fork
HAND = (24.0, 22.0)  # mm: a finger and a thumb either side of the battery's plug, and room across it


def _side_points(part, y_min: float) -> list[tuple[float, float]]:
    """The points of a part inside the corridor, as (y, z): its vertices there, and where its edges leave it."""
    verts, tris = part.tessellate(0.1, 0.3)
    out = [(v.Y, v.Z) for v in verts if abs(v.X) <= CORRIDOR]
    for tri in tris:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = verts[tri[i]], verts[tri[j]]
            for wall in (CORRIDOR, -CORRIDOR):
                if (a.X - wall) * (b.X - wall) < 0:
                    t = (wall - a.X) / (b.X - a.X)
                    out.append((a.Y + t * (b.Y - a.Y), a.Z + t * (b.Z - a.Z)))
    return [p for p in out if p[0] > y_min]


def front_line(parts) -> list[tuple[float, float]]:
    """The quad's front seen from the side: the points a flat wall can lean on, bottom to top, as (y, z)."""
    y_min = E.CAM_PIVOT[1]
    points = sorted({(round(z, 3), round(y, 3)) for p in parts for y, z in _side_points(p, y_min)})
    hull: list[tuple[float, float]] = []
    for z, y in points:
        while len(hull) >= 2:
            (z0, y0), (z1, y1) = hull[-2], hull[-1]
            if (z1 - z0) * (y - y0) - (y1 - y0) * (z - z0) >= -1e-9:  # the middle one is not in front of the line
                hull.pop()
            else:
                break
        hull.append((z, y))
    return [(y, z) for z, y in hull]


def lens_gap(cam: E.Camera, tilt: float, line: list[tuple[float, float]]) -> float:
    """How far the lens's front rim is behind that line, square to it. Negative: the lens is hit first."""
    a, tip = radians(tilt), cam.body_front + cam.lens_len
    gap = float("inf")
    for h in (-cam.lens_d / 2, 0.0, cam.lens_d / 2):
        y = E.CAM_PIVOT[1] + tip * cos(a) - h * sin(a)
        z = E.CAM_PIVOT[2] + tip * sin(a) + h * cos(a)
        here = -float("inf")
        for (y0, z0), (y1, z1) in zip(line, line[1:], strict=False):
            if z0 <= z <= z1 and z1 > z0:
                here = ((y0 + (y1 - y0) * (z - z0) / (z1 - z0)) - y) * (z1 - z0) / hypot(y1 - y0, z1 - z0)
        if z > line[-1][1]:  # above the fork: only what it stands ahead of counts
            here = line[-1][0] - y
        gap = min(gap, here)
    return gap


def lens_rows(parts) -> list[Row]:
    line = front_line(parts)
    lo, hi = E.CAM_TILT_RANGE
    tilts = [lo + (hi - lo) * k / 6 for k in range(7)]
    rows = []
    fitted = fitted_camera()
    for cam in (E.CAM_MICRO, *(() if fitted in (E.CAM_MICRO, E.CAM_MINI) else (fitted,)), E.CAM_MINI):
        gap, tilt = min((lens_gap(cam, t, line), t) for t in tilts)
        rows.append(
            (
                f"a {cam.width:g} mm camera's lens is not what hits first",
                gap >= LENS_BACK,
                f"{gap:.1f} mm behind the line from bumper to fork at worst ({tilt:g} deg tilt), {LENS_BACK:g} wanted",
            )
        )
    return rows


def fitted_camera() -> E.Camera:
    from stinger import accessories as A

    return next((a.camera for a in A.assembly() if a.camera is not None), E.CAM_MICRO)


def off_axis(cam: E.Camera, points, tilt: float = E.CAM_TILT) -> float:
    """The smallest angle between the lens's axis and a line from the middle of its front glass to any of these
    points, in degrees. A camera whose picture is N degrees across sees whatever lies under N / 2."""
    a, tip = radians(tilt), cam.body_front + cam.lens_len
    axis = (0.0, cos(a), sin(a))
    eye = (0.0, E.CAM_PIVOT[1] + tip * axis[1], E.CAM_PIVOT[2] + tip * axis[2])
    best = 180.0
    for p in points:
        d = tuple(p[i] - eye[i] for i in range(3))
        r = hypot(*d)
        if r > 1e-9:
            best = min(best, degrees(acos(max(-1.0, min(1.0, sum(d[i] * axis[i] for i in range(3)) / r)))))
    return best


def _edge_points(part, step: float = 1.0) -> list[tuple[float, float, float]]:
    out = []
    for e in part.edges():
        n = max(2, int(e.length / step) + 1)
        out += [(v.X, v.Y, v.Z) for v in (e.position_at(k / n) for k in range(n + 1))]
    return out


def view_angles() -> dict[str, float]:
    """Where the quad itself comes into the picture of the camera that is fitted, at the nominal tilt."""
    cam = fitted_camera()
    discs = [E.cylinder(*xy, *P.PROP_Z, P.PROP_D) for name, xy in P.MOTORS.items() if "front" in name]
    return {
        "fork": off_axis(cam, _edge_points(frame.parts()["plate_top"])),
        "props": off_axis(cam, [p for disc in discs for p in _edge_points(disc)]),
    }


def view_rows() -> list[Row]:
    cam, seen = fitted_camera(), view_angles()
    return [
        (
            "the camera fork keeps out of the middle of the picture",
            seen["fork"] >= design.FORK_ANGLE,
            f"prong tips {seen['fork']:.1f} deg off the axis of a {cam.width:g} mm camera at {E.CAM_TILT:g} deg tilt "
            f"(props {seen['props']:.1f}), {design.FORK_ANGLE:g} wanted: a lens that sees more than "
            f"{2 * seen['fork']:.0f} deg across has them in the picture",
        )
    ]


def prong_loads() -> dict[str, float]:
    """The load at one prong's tip that brings the carbon to its allowable bending stress, in newtons: the prong
    as a cantilever of the top plate from the head of the front standoff's screw, its width measured section by
    section. A static estimate of the carbon alone, not a crash test."""
    f = frame.SHEETS["plate_top"]().face()
    box = f.bounding_box()
    tip, root, t = box.max.Y, P.F[1] + 3.0, P.T_TOP
    up = side = float("inf")
    y = root
    while y < tip - 4.0:
        strip = 0.2
        w = (f & (E.Pos(50.0, y, 0.0) * Rectangle(100.0, strip))).area / strip
        up = min(up, structure.MATERIAL.strength * w * t**2 / 6 / (tip - y))
        side = min(side, structure.MATERIAL.strength * t * w**2 / 6 / (tip - y))
        y += 0.5
    return {"up": up, "side": side, "length": tip - root}


def prong_rows() -> list[Row]:
    r = prong_loads()
    return [
        (
            "a prong of the camera fork carries a tip load",
            r["up"] >= design.PRONG_LOAD,
            f"{r['up']:.0f} N up or down, {r['side']:.0f} N sideways at {structure.MATERIAL.strength:g} MPa, "
            f"{r['length']:.0f} mm ahead of the screw; {design.PRONG_LOAD:g} N wanted (beam estimate, static)",
        )
    ]


def hand_box():
    """Where the fingers go: round the battery's plug, from the end the lead leaves by."""
    h = E.XT60[2]
    return E.along_plug(E.box(-HAND[0] / 2, -HAND[1] / 2, 2 * h - E.HAND_L, HAND[0] / 2, HAND[1] / 2, 2 * h))


def hand_rows(solids: dict | None = None) -> list[Row]:
    """Nothing of the quad, carbon, printed or carried, is where the hand holds the battery's plug."""
    from stinger import accessories as A

    if not any("xt60" in a.holds for a in A.assembly()):
        return []
    if solids is None:
        gear = {n: p for n, (p, _c, _o) in E.build().items() if n not in ("xt60", "power_lead")}
        solids = {**frame.parts(), **fastening.placed(A.assembly()), **gear}
    hand = hand_box()
    hits = {n: round(v, 1) for n, p in solids.items() if (v := overlap(p, hand)) > EPS}
    text = f"{HAND[0]:g} x {HAND[1]:g} x {E.HAND_L:g} mm"
    if hits:
        return [("room for a hand round the battery's plug", False, f"in the {text} box: {hits} mm3")]
    gap, who = min((hand.distance_to(p), n) for n, p in solids.items())
    return [("room for a hand round the battery's plug", True, f"{text} clear, {gap:.1f} mm more to {who}")]


def sky_mask(gps: tuple[float, float]) -> float:
    """Degrees of sky the battery hides from a GPS whose antenna is at (y, z), seen along the frame."""
    top = E.battery().bounding_box().max.Z
    y0, y1 = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2, E.BATTERY_Y + E.BATTERY_SIZE[1] / 2
    away = y0 - gps[0] if gps[0] < y0 else gps[0] - y1
    return max(0.0, degrees(atan2(top - gps[1], away))) if away > 0 else 90.0


def gps() -> tuple[float, float] | None:
    from stinger import accessories as A

    return next((a.gps for a in A.assembly() if a.gps), None)


def gps_rows() -> list[Row]:
    here = gps()
    if here is None:
        return []
    mask = sky_mask(here)
    return [
        (
            "the GPS sees over the battery",
            mask <= design.GPS_MASK_LIMIT,
            f"the pack hides {mask:.0f} deg of sky, {design.GPS_MASK_LIMIT:g} allowed",
        )
    ]


def checks() -> list[Row]:
    from stinger import accessories as A

    solids = {**frame.parts(), **fastening.placed(A.assembly())}
    parts = [p for n, p in solids.items() if not n.startswith(design.FRAGILE)]
    rows = lens_rows(parts) + view_rows() + prong_rows() + gps_rows() + hand_rows() + fastening.checks()
    for more in design.DRESSED_CHECKS:
        rows += more()
    return rows
