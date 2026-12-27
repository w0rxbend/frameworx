"""The studio set: arm covers, body sides, nose panels and camera guards that read as one milled billet.

  arm_studio            a cover for the bare arm, one row of pill slots over the wire tunnel
  side_studio           the body side with an air intake: the skin lifts slowly off the body from the tail
                        and ends just over the nose's own tail, so the mouth is a gap in its shadow
  side_plain_studio     the same body side, closed and evenly crowned
  nose_studio           one skin round the VTX bay and the camera, outside the bolts, with a field of pills
  camera_guard_studio   the front of that skin on its own

One set of rules makes them a family. Every surface is a single lofted skin: its plan is a curve whose
corners are superellipses run through a spline (no visible step from flat to round), and it is bowed by
CROWN over its height. Each surface carries one feature at most, on a shared grid: pills of one size at
one pitch, centred on Z_MID, the middle of the band Z_LOW..Z1 that runs from the nose to the tail. One
CHAMFER runs round every outer edge, and every free end has the same ROUND corners in side view. Behind
the skin a deck along the top edge (it lies on the bed) and the curvature itself do the work of ribs.

Mounting is that of the plain parts: `mount_cover`, `_clips` and `mount_nose`.
"""

from collections.abc import Callable

import numpy as np
from build123d import Edge, Face, Part, Vector, Wire, chamfer, extrude, loft
from stinger.accessories.kit import (
    FIT,
    WALL,
    Accessory,
    Row,
    box,
    disc,
    hull,
    mirror_x,
    poly,
    prism,
    prism_x,
    prism_y,
)

from tigerbeetle import frame as F
from tigerbeetle import model as M
from tigerbeetle.accessories import arm_armor as A
from tigerbeetle.accessories.nose_panel import RING_BORE, X_WALL, mount_nose, nose_checks, nose_joints, used_bolts
from tigerbeetle.accessories.nose_panel import SKIN as LIP
from tigerbeetle.accessories.panel_variants import _clips, _place, _wire_gap, chord
from tigerbeetle.accessories.side_panel import GAP_H, R_OUT, Z0, Z1
from tigerbeetle.measure import overlap

# the shared grid
SKIN = 1.8
DECK = 1.6  # the inward shelf along the top edge
CROWN = 0.5  # how far the skin bows out at mid-height
CHAMFER = 0.6
PILL_W, PILL_L, PITCH = 3.0, 7.6, 6.0
CORNER = 2.6  # superellipse exponent of every corner
Z_LOW = Z0 + GAP_H  # lower edge of the band: the motor wires pass under it
Z_MID = (Z_LOW + Z1) / 2

# body side, in the panel frame: x along the chord from the rear standoff, y inboard
END = 7.6  # the skin wraps round the standoffs this far beyond their centres
BULGE = 8.8  # how far the closed side stands outboard of the chord
BASE, LIFT = 7.6, 5.8  # the intake side: its depth at the tail, and what it gains by the mouth
LIP_REACH = 10.5  # the skin runs on this far ahead of the front ring, over the tail of the nose
INTAKE_MIN = 105.0  # mm2 of open mouth per side
PLAY = 0.5  # moved this far up or down, a body side must already meet the plate there

# nose, in frame coordinates: the outside of the skin at mid-height is straight past the prop disc (a hollow
# would show as a dent), then bends inboard ever more: (y, x) of its start, its slope, where the bend starts
FLANK_START, FLANK_SLOPE, FLANK_BEND = (60.0, 37.98), 0.14, 78.0
X_FRONT, BEND_POWER = 27.1, 2.5  # above 2 the curvature has no step where the bend starts
TAIL = {"nose_panel": (45.5, 61.0), "camera_guard": (79.0, 95.0)}  # y of the rear end, and where its corner ends
Y_FRONT = 122.25
ROUND = 7.5  # the superellipse corners of every free end in side view
PAST = 0.8  # they are drawn round a line this far beyond a wrapped tail, so they cut it at a clear angle
CHIN = (75.0, 112.0)  # the lower edge drops from Z_LOW to Z0 between these, to cover the camera
PILLS_NOSE = 8
LIP_H = 4.0

# arm cover, in the arm's own frame
PILLS_ARM = 9
ARM_CORNER, ARM_ROUND = 5.5, 3.2  # the superellipse corners of its roof: along the arm, across it
ARM_SHOULDER = 1.3  # its sides lean in this much towards the top

Curve = np.ndarray  # n x 2 points


def _quarter(n: int = 13) -> tuple[np.ndarray, np.ndarray]:
    """A unit superellipse corner from (0, 0) to (1, 1): it leaves along the second axis, lands along the first."""
    t = np.linspace(0, np.pi / 2, n)
    return 1 - np.cos(t) ** (2 / CORNER), np.sin(t) ** (2 / CORNER)


def _inset(c: Curve, d: float) -> Curve:
    """The curve moved d to its left. Every curve here runs with the part on its left."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return c + d * np.c_[-t[:, 1], t[:, 0]]


def _region(c: Curve, close: list) -> Wire:
    pts = [Vector(float(x), float(y)) for x, y in c]
    corners = [pts[-1], *(Vector(*p) for p in close), pts[0]]
    lines = [Edge.make_line(a, b) for a, b in zip(corners, corners[1:], strict=False)]
    return Wire([Edge.make_spline(pts), *lines])


def _crowned(outline: Callable[[float], Wire], bow, depth: float = 0.0) -> Part:
    """Loft over the height through `outline(inset)`; `bow` lists (z, how far the skin stands back there).
    A depth gives the inside of the skin."""
    return Part() + loft([Face(outline(depth + d)).translate((0, 0, z)) for z, d in bow])


def _bow(z0: float, z1: float) -> tuple:
    return (z0, CROWN), ((z0 + z1) / 2, 0.0), (z1, CROWN)


def _edge_line(part: Part) -> Part:
    """The one highlight: a constant chamfer round the outer surface (the largest curved face)."""
    skin = max((f for f in part.faces() if f.geom_type.name != "PLANE"), key=lambda f: f.area)
    return Part() + chamfer(list(skin.edges()), CHAMFER)


def _pill(x: float, y: float) -> Face:
    """The set's one opening, long along the second axis of the plane it is drawn in."""
    d = (PILL_L - PILL_W) / 2
    return hull([((x, y - d), PILL_W / 2), ((x, y + d), PILL_W / 2)])


def _row(centre: float, n: int) -> list[float]:
    return [centre + (k - (n - 1) / 2) * PITCH for k in range(n)]


# --- body side ------------------------------------------------------------------------------
def _closed_curve(length: float) -> Curve:
    u, v = _quarter()
    half = length / 2 + END
    left = np.c_[-END + half * u, -BULGE * v]
    right = np.c_[length + END - half * u, -BULGE * v][::-1]
    return np.r_[left, right[1:]]


def _lifted_curve(length: float) -> Curve:
    """Round the rear standoff, then a slow S out to the mouth; from there the lip runs on along the chord."""
    u, v = _quarter()
    x1 = length + R_OUT + LIP_REACH
    x = np.r_[-END + 24.0 * u, np.linspace(24.0 - END, x1, 15)[1:]]
    y = np.r_[BASE * v, np.full(14, BASE)]
    s = np.clip(x / length, 0, 1)
    return np.c_[x, -y - LIFT * s * s * (3 - 2 * s)]


def _run_on(c: Curve) -> Curve:
    """The curve with one more step past its end, so a hollow drawn from it leaves no skin across an open end."""
    return np.r_[c, [2 * c[-1] - c[-2]]]


def _band(x0: float, x1: float, z0: float, chin: Curve | None = None) -> Face:
    """Side view (length, height) of a skin from x0 to x1 and z0 to Z1, all four corners alike.
    A chin is a curve in the lower edge; the front end goes down to where it leads."""
    u, v = (ROUND * q for q in _quarter())
    z_end = z0 if chin is None else float(chin[-1, 1])
    along, up = (1, 0), (0, 1)
    curves = [  # anticlockwise from the lower rear corner, each with the directions it starts and ends in
        (np.c_[x0 + u, z0 + ROUND - v], (0, -1), along),
        (np.c_[x1 - u, z_end + ROUND - v][::-1], along, up),
        (np.c_[x1 - u, Z1 - ROUND + v], up, (-1, 0)),
        (np.c_[x0 + u, Z1 - ROUND + v][::-1], (-1, 0), (0, -1)),
    ]
    if chin is not None:
        curves.insert(1, (chin, along, along))
    pts = [[Vector(float(a), float(b)) for a, b in c] for c, *_ in curves]
    edges = []
    for k, (p, (_c, t0, t1)) in enumerate(zip(pts, curves, strict=True)):
        edges += [Edge.make_spline(p, tangents=[t0, t1]), Edge.make_line(p[-1], pts[(k + 1) % len(pts)][0])]
    return Face(Wire(edges))


def _body_side(intake: bool) -> Part:
    _a, _ang, length = chord()
    c = _lifted_curve(length) if intake else _closed_curve(length)
    x1, bow = float(c[-1, 0]), _bow(Z_LOW, Z1)
    way = _run_on(c) if intake else c
    shell = _crowned(lambda d: _region(_inset(way, d), [(way[-1, 0], 0.0)] if intake else []), bow)
    shell = _edge_line(shell & prism_y(_band(-END - PAST, x1 if intake else x1 + PAST, Z_LOW), -40, 10))
    # hollow it from below up to the deck, between the two standoffs
    inside = _crowned(lambda d: _region(_inset(way, d), [(way[-1, 0], 9.0), (-END, 9.0)]), bow, SKIN)
    room = box(0.0, -40, Z_LOW - 1, x1 + 2 if intake else length, 10, Z1 - DECK)
    if intake:  # ahead of the front ring only the lip goes on: the deck tapers out before the lip's corners begin
        y_lip = float(c[-1, 1]) + SKIN
        ahead = [(length + 3.0, 1), (x1 - ROUND, y_lip), (x1 - ROUND, -40), (x1 + 2, -40), (x1 + 2, 1)]
        room += prism(poly(ahead), Z_LOW - 1, Z1 + 1)
    body = shell - (inside & room)
    if intake:  # a sill as thick as the deck closes the mouth's frame and ties the skin's lower edge to the ring
        body += box(length - R_OUT, -40, Z_LOW, length + R_OUT, 0, Z_LOW + DECK) & shell
    ends = prism(disc((0, 0), 2 * R_OUT) + disc((length, 0), 2 * R_OUT), Z_LOW, Z1)
    body += ends & box(-20, -20, Z_LOW, length + 20, 0, Z1) & shell
    # the rings stand on the camera plate and reach the top plate: only they keep the part from sliding
    return _clips(body).clean()


def _play(part: Part) -> Row:
    """Held between the two plates: moved a little either way, the part already meets one."""
    plates = F.parts()
    low = overlap(part.translate((0, 0, -PLAY)), plates["plate_camera"])
    high = overlap(part.translate((0, 0, PLAY)), plates["plate_top"])
    return ("cannot slide on its standoffs", min(low, high) > 1.0, f"meets both plates within {PLAY:g} mm")


def _mouth(part: Part) -> tuple[float, float]:
    """(open mouth outboard of the front ring, open way inboard to the stack), mm2, measured on the part."""
    _a, _ang, length = chord()
    x, t = length, 0.2  # the narrowest place: beside the front standoff
    inner = _inset(_lifted_curve(length), SKIN)
    y_in = float(np.interp(x, inner[:, 0], inner[:, 1]))
    slit = _place(box(x - t, y_in, Z_LOW, x, -R_OUT, Z1)) - part
    way = _place(box(R_OUT + 1, -(R_OUT - SKIN) - t, Z_LOW, length - R_OUT - 1, -(R_OUT - SKIN), Z1)) - part
    return tuple(max(p.solids(), key=lambda s: s.volume).volume / t for p in (slit, way))


def _approach(side: Part, nose: Part) -> float:
    """mm2 between the intake's lip and the tail of the nose, where the air comes in: the least gap by the
    height. Neither the deck nor the sill reaches this far forward."""
    layer = box(0, 0, Z_MID - 0.1, 60, 60, Z_MID + 0.1)
    return (side & layer).distance_to(nose & layer) * (Z1 - Z_LOW)


# --- nose -----------------------------------------------------------------------------------
def _flank(y):
    """The nose's outside at mid-height: x at y."""
    (y0, x0), end = FLANK_START, Y_FRONT - FLANK_BEND
    drop = x0 - FLANK_SLOPE * (Y_FRONT - y0) - X_FRONT
    return x0 - FLANK_SLOPE * (y - y0) - drop * (np.clip(y - FLANK_BEND, 0, None) / end) ** BEND_POWER


def _nose_curve(kind: str) -> Curve:
    """The skin's outside from its rear corner to just past its front end, as (x, y)."""
    y0, y1 = TAIL[kind]
    u, v = _quarter()
    y = y0 + (y1 - y0) * u
    x = X_WALL + (_flank(y) - X_WALL) * v  # it lands on the flank's own slope
    front = np.linspace(y1, Y_FRONT + 2.0, 14)[1:]
    return np.r_[np.c_[x, y], np.c_[_flank(front), front]]


def _bends(kind: str) -> int:
    """How often the nose's outline changes between convex and hollow."""
    e = Edge.make_spline([Vector(float(x), float(y)) for x, y in _nose_curve(kind)])
    d = np.diff([(v.X, v.Y) for v in (e.position_at(t) for t in np.linspace(0, 1, 200))], axis=0)
    turn = np.diff(np.unwrap(np.arctan2(d[:, 1], d[:, 0])))
    turn = turn[np.abs(turn) > 1e-3]  # below this it is a straight line
    return int((np.diff(np.sign(turn)) != 0).sum())


def _nose_profile(kind: str) -> Face:
    """Side view (y, z): the band, level with the body side, then its chin under the camera."""
    y0 = TAIL[kind][0] - PAST
    if kind == "camera_guard":
        return _band(y0, Y_FRONT, Z0)
    s = np.linspace(0, 1, 9)
    return _band(y0, Y_FRONT, Z_LOW, np.c_[CHIN[0] + (CHIN[1] - CHIN[0]) * s, Z_LOW - GAP_H * s * s * (3 - 2 * s)])


def _nose(kind: str) -> Part:
    c = _nose_curve(kind)
    bow = _bow(Z0, Z1)
    outer = _crowned(lambda d: _region(_inset(c, d), [(X_WALL, float(c[-1, 1]))]), bow)
    outer = _edge_line(outer & prism_x(_nose_profile(kind), 0, 60))
    way = _run_on(c)
    inside = _crowned(lambda d: _region(_inset(way, d), [(5.0, way[-1, 1]), (5.0, c[0, 1] + SKIN)]), bow, SKIN)
    s = F.standoffs()["standoff_front_right"]
    post = prism(disc(s[:2], RING_BORE + 2 * LIP) & poly([(s[0], 0), (90, 0), (90, 200), (s[0], 200)]), Z0, Z1)
    part = outer - (inside & (box(0, 0, Z0 - 1, 60, 200, Z1 - DECK) + box(0, s[1] + 4, Z0 - 1, 60, 200, Z1 + 1)))
    part += post & outer
    if kind == "nose_panel":
        for y in _row((TAIL[kind][0] + Y_FRONT) / 2, PILLS_NOSE):
            part -= prism_x(_pill(y, Z_MID), X_WALL + LIP + 1, 60)
    # the deck's inner edge turns down where the tabs join it; it starts inside the skin's end, as one piece with it
    y0 = TAIL[kind][0]
    lip = box(X_WALL, y0, Z1 - LIP_H, X_WALL + LIP, s[1] - 5.0, Z1)
    part += (lip + box(X_WALL, y0, Z1 - LIP_H, X_WALL + LIP + 1.0, y0 + 10.0, Z1)) & outer
    return mount_nose(part, kind)


# --- arm ------------------------------------------------------------------------------------
def _arm_edge(half, corner: float) -> Curve:
    """One side of the arm cover: a calm line that clears the traced arm by a full wall everywhere."""
    x, h = (np.array(v) for v in zip(*half, strict=True))
    fit = np.polynomial.Polynomial.fit(x, h, 3)
    grow = float((h - fit(x)).max()) + WALL + 0.02
    u, v = _quarter(9)
    x0, x1 = A.U0 + 0.05, A.U1 - 0.05  # just inside the ends of the room carved for the arm
    xs = np.r_[x0 + ARM_CORNER * u, np.linspace(x0 + ARM_CORNER, x1 - ARM_CORNER, 14)[1:-1]]
    xs = np.r_[xs, (x1 - ARM_CORNER * u)[::-1]]
    cut = np.r_[corner * (1 - v), np.zeros(12), corner * (1 - v)[::-1]]
    return np.c_[xs, -(fit(xs) + grow - cut)]


def _arm(half) -> Part:
    def section(z: float, corner: float, lean: float, inset: float = 0.0) -> Face:
        c = _inset(_arm_edge(half, corner) + [0, lean], inset)
        low = [Vector(float(x), float(y)) for x, y in c]
        high = [Vector(p.X, -p.Y) for p in reversed(low)]
        ends = Edge.make_line(low[-1], high[0]), Edge.make_line(high[-1], low[0])
        return Face(Wire([Edge.make_spline(low), ends[0], Edge.make_spline(high), ends[1]])).translate((0, 0, z))

    # upright and square-ended beside the arm, where the wall has to stay whole; the roof draws in to its
    # rounded corners above it, slowly at first
    room, top = M.T_ARM + FIT, A.cover_top()
    edge = top - CHAMFER
    levels = [(room + (edge - room) * s, s**1.4) for s in (0.0, 0.25, 0.5, 0.75, 1.0)]
    body = extrude(section(-A.HOOK_T, 0.0, 0.0), amount=A.HOOK_T + room, dir=(0, 0, 1))
    body += loft([section(z, ARM_ROUND * s, ARM_SHOULDER * s) for z, s in levels])
    # the chamfer is lofted too: its inner line is the outer one moved in square to itself
    body += loft([section(z, ARM_ROUND, ARM_SHOULDER, d) for z, d in ((edge, 0.0), (top, CHAMFER))], ruled=True)
    part = A.mount_cover(body, half)
    part &= box(A.U0 + 0.06, -40, -20, A.U1 - 0.06, 40, top + 1)  # one clean cut: the hooks end flush with the cover
    for x in _row((A.U0 + A.U1) / 2, PILLS_ARM):
        part -= prism(_pill(x, 0.0), M.T_ARM + 1, top + 1)
    return part.clean()


def _bare_wall(part: Part, half) -> float:
    """mm3 missing from a full wall round the arm, over the whole length and height of the arm."""
    wall = prism(A.plan(half, WALL) - A.plan(half), 0, M.T_ARM)
    return (wall & box(A.U0 + 0.06, -40, -1, A.U1 - 0.06, 40, 40)).volume - overlap(wall, part)


def build() -> list[Accessory]:
    mid, half, _slack = A.half_widths()
    local = _arm(half)
    placed = A.place_cover(local, mid)
    bare = _bare_wall(local, half)
    out = [
        Accessory(
            "arm_studio",
            "Studio arm cover with a wire tunnel",
            placed["front_right"],
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(placed[q] for q in A.QUADS[1:]),
            in_assembly=False,
            checks=[
                A.one_print(local, mid),
                (
                    "a full wall beside the arm",
                    bare < 0.05,
                    f"{max(bare, 0):.2f} mm3 missing from {WALL:g} mm, end to end",
                ),
            ],
            ceilings=6 * A.HOOK * A.HOOK_LEN + 10.0,  # the hooks: 1.4 mm cantilevers
            color="graphite",
            notes="Lay the motor wires on the arm, then press it down from above until the hooks snap under. "
            "It replaces the wire clip.",
        )
    ]
    intake = _body_side(True)
    mouth, way = _mouth(intake)
    nose = _nose("nose_panel")
    lead = _approach(intake, nose)
    gap = _place(_wire_gap(chord()[2]))
    # bed-side corners: the first 2 mm or so of a superellipse in the skin, printed as short steps off the bed
    for name, title, right, sill, slope, own in (
        (
            "side_studio",
            "Studio body side with an air intake",
            intake,
            68.0,  # the sill under the mouth: a 9 mm wide bridge, 7 mm from the ring to the skin
            10.0,
            [
                ("intake area", mouth >= INTAKE_MIN, f"{mouth:.0f} mm2 of open mouth, facing forward"),
                ("the nose leaves it open", lead >= mouth, f"{lead:.0f} mm2 between the lip and the nose"),
                ("open inboard to the stack", way >= 2 * mouth, f"{way:.0f} mm2 behind the skin"),
            ],
        ),
        ("side_plain_studio", "Studio body side, closed", _body_side(False), 0.0, 13.0, []),
    ):
        v = overlap(right, gap)
        own += [("motor wires pass under it", v < 1e-3, f"{v:.3f} mm3 in the wire gap"), _play(right)]
        for side, part in (("right", right), ("left", mirror_x(right))):
            out.append(
                Accessory(
                    f"{name}_{side}",
                    f"{title}, {side}",
                    part,
                    bed=(0, 0, 1),
                    in_assembly=False,
                    checks=list(own),
                    ceilings=sill,
                    overhang=slope,
                    color="silver",
                    notes="Push it on from outside: both rings open inboard. Swap for the vented side panel.",
                )
            )
    for kind, name, title in (
        ("nose_panel", "nose_studio", "Studio nose side (VTX bay and camera)"),
        ("camera_guard", "camera_guard_studio", "Studio camera guard"),
    ):
        right = nose if kind == "nose_panel" else _nose(kind)
        flips = _bends(kind)
        own = nose_checks(right, kind)
        own.append(("one calm curve", flips <= 1, f"{flips} changes between convex and hollow, tail to front"))
        n = len(used_bolts(kind))
        pills = PILLS_NOSE if kind == "nose_panel" else 0
        for side, part in (("right", right), ("left", mirror_x(right))):
            out.append(
                Accessory(
                    f"{name}_{side}",
                    f"{title}, {side}",
                    part,
                    bed=(0, 0, 1),
                    in_assembly=False,
                    checks=list(own),
                    # the round end of a pill: a few mm2 where the arc is flatter than the limit, 3 mm wide
                    ceilings=pills * 1.0,
                    overhang=pills * 3.5 + 14.0,  # and the bed-side corners at the front and the tail
                    color="silver",
                    joints=nose_joints(f"{name}_{side}", kind),
                    notes="Snap it round the camera mount's sleeve from outside, then bolt the tab"
                    + ("s" if n > 1 else "")
                    + " up under the top plate. Fits only with the printed camera mount in place.",
                )
            )
    return out
