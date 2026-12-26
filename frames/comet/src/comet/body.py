"""Comet's canopy: one print from the nose to the tail pod, roots over all four arms, printed roof down.

  Shape      half a teardrop, the head of the comet: an upright flank that rolls into the roof, and a round nose that
             comes to a blunt point half way up, because its roof falls and its underside rises ahead of the floor
             plate, along an arc and round into the flanks. The lens looks out of a wide visor with a raised halo
             round it. The arms' roots grow out of the flanks and end at the seam, flush with the shrouds.
  Fixing     two M3 screws come up through the floor plate into bosses in the nose, next to the camera. The tail pod
             holds the rear edge down; ribs beside the plates' ears and ledges on top of them keep it from shifting.
             The lid drops through the opening in the roof.
  Camera     hangs between two cheeks under the roof, its lens behind an opening that no part reaches into. A key
             reaches its two screws through ports in the flanks.

This module is Comet's own: a sibling draws another body on the same places. Millimetres, same datum as params."""

from functools import cache, lru_cache
from math import acos, asin, atan2, cos, hypot, pi, radians, sin, tan

import numpy as np
from build123d import (
    Axis,
    Cone,
    Cylinder,
    Kind,
    Part,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    Solid,
    Vector,
    Wire,
    extrude,
    mirror,
    offset,
)

from . import arm_module as M
from . import bay as B
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .hardware import SIZES
from .shapes import box, cyl, poly, prism

UP = (0.0, 0.0, 1.0)

# ---- the skin ------------------------------------------------------------------------------------------------------
ROOF = B.ROOF_T
EDGE = (4.6, 13.8, 3.0)  # the roof's edge: width, height, exponent. 45 degrees at the roof, and rolls into the flank
EDGE_STEPS, KEEL_STEPS = 8, 7
FOOT = 0.8  # chamfer along the lower edge
Y_BROW = 59.6  # the roof is flat up to here
SLOPE = (  # y, how steeply the roof falls there: never less than 45 degrees, or it would not print
    (59.6, 1.0),
    (68.0, 1.0),
    (76.0, 1.05),
    (82.0, 1.15),
    (85.0, 1.4),
    (86.6, 2.2),
)
Y_NOSE = 86.6
SNOUT = (0.8, 0.6, 2.1)  # its roof's edge at the tip: width of the half width, height of the whole, exponent
# the nose's underside: ahead of the floor plate it rises, first at the flanks and last in the middle, so that its lower
# edge is an arc round the plate's front corners, and it rolls up into the flanks as an ellipse does
Y_KEEL, Y_CHIN = 70.6, 72.2  # up to here its foot is the FOOT chamfer, and from here on nothing of that is left
KEEL = (1.02, 76.8)  # the middle rises this steeply, 45 degrees or it would not print, from this y on
CHIN = (6.3, 0.35, 2.1)  # the roll's height, the most of the whole height it may take, and its exponent across: 2 is an
# ellipse, more is flatter in the middle
Y_LINING = 84.0  # inside of the nose's front wall
Y_OPEN = 0.35  # the lining is open to the floor plate up to so far behind the arc from which it rises
AIR = 0.2  # mm from the middle that a lining's points keep, but the last
STEP, STEP_NOSE = 4.0, 1.75  # between the loft's sections
FAIRING = 8.5  # radius of the hollow between a flank and an arm's root, by the USB window
BITE = 0.08  # how far the ends of these hollows dive under the faces they join
FAIRING_NOSE = (  # the same at the nose, by height: it ends short of the seam, passes the key's port well clear of its
    (0.0, 4.8),  # rim, and has run out where the root's own corner does
    (13.0, 4.8),
    (27.5, 0.7),
    (34.8, 0.3),
)

# ---- on the carbon -------------------------------------------------------------------------------------------------
ROOT_END = 2.0  # the roots' walls start this much further in than the room between them
RIB_U = (57.0, 64.5)  # crush ribs beside each ear, and
RIB_W = 2.0
LEDGE_U = (56.0, 65.5)  # a ledge on top of the clamp plate along the same stretch
LEDGE = 1.0  # its reach over the plate
SIDE_RIBS_Y = (-11.0, 11.0)  # beside the floor plate, where a hand holds the frame

# ---- the camera ----------------------------------------------------------------------------------------------------
EYE = (34.0, 30.0)  # the visor, an ellipse: across, and square to that
EYE_POINTS = 48  # it is drawn with this many corners
HALO = (2.0, 0.9)  # the raised band round it: width, height over the skin
EYE_TILT = 31.4  # degrees up: half way between the camera's lowest and highest tilt
EYE_AT = (0.0, 70.2, 31.0)
CHEEK = (11.5, 1.7)  # inner face, thickness
CHEEK_Y = (-7.0, 4.2)  # behind and ahead of the pivot
CHEEK_LOW = 3.8  # below the pivot
PAD = (6.0, 0.04)  # raised round each screw: diameter, air to the camera
BLIND = (13.0, 17.2, 1.2)  # walls on from the cheeks to the skin, so that the opening does not show the bay: from
# the cheek's face, then beside the opening, and their thickness
BLIND_LOW = (12.0, 26.0)  # their lower edge: height at the pivot, rise in degrees to the nose
SCREEN = (46.0, 1.0, 35.2)  # over the camera, ahead of the stop's barbs: y, thickness, lower edge. The coax leaves the
# camera's back behind it
PORT_D = 4.2
PORT_S = 8.5  # the port starts this far from the screw: only the flank is cut

# ---- the flanks ----------------------------------------------------------------------------------------------------
USB_HOLE = (15.4, 8.9, 4.44)
VENTS_Y = (-11.0, 11.0)
VENT = (2.6, 25.5, 33.5)  # width, from, to
GROOVES = ((5.2, 12.0, -12.0), (9.4, 12.0, -7.0), (13.6, 12.0, -2.0), (17.8, 12.0, 3.0))  # the comet's trail, and the
# grip: height, from y, to y
GROOVE = 0.6  # their depth
GROOVE_FLAT = 0.2  # across their bottom: ends that ran out in a point gave the mesh triangles without any area
SLOT_SKIN = 0.4  # over the front row of the stop's slots and beside them on the cheeks: cut out for a long pack


def _smooth(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


@cache
def _falls() -> tuple:
    """SLOPE integrated: y, and how far the roof has fallen there."""
    ys = np.linspace(SLOPE[0][0], SLOPE[-1][0], 1009)
    s = np.interp(ys, *zip(*SLOPE, strict=True))
    return ys, np.concatenate([[0.0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(ys))])


def roof(y: float) -> float:
    return L.Z_ROOF - float(np.interp(y, *_falls()))


def keel(y: float) -> float:
    """The height of the middle of the nose's underside; below zero it has not begun to rise yet."""
    return KEEL[0] * (y - KEEL[1])


def _roll(y: float) -> tuple[float, float]:
    """(height of the flank's foot, the angle on the ellipse where the underside leaves the floor's level): beside the
    floor plate they make a corner that is FOOT wide and high, and ahead of it that corner opens to the full roll."""
    low = keel(y)
    high = min(CHIN[0], CHIN[1] * (roof(y) - max(0.0, low)))
    corner = asin((1.0 - FOOT / C.half_width(y)) ** (CHIN[2] / 2.0))
    leaves = acos(1.0 - min(1.0, max(0.0, -low / high)))
    return max(FOOT, low + high), min(corner, max(radians(8.0), leaves))


def _chin(y: float) -> list[tuple[float, float]]:
    """The right half of the underside's section, from the end of its level middle to the foot of the flank."""
    half, low, n = C.half_width(y), max(0.0, keel(y)), KEEL_STEPS - 1
    high, a0 = _roll(y)
    x0 = half * sin(a0) ** (2.0 / CHIN[2])
    k = _smooth((y - Y_KEEL) / (Y_CHIN - Y_KEEL))  # the corner beside the floor plate is a plain chamfer
    out = []
    for i in range(n + 1):
        a = a0 + (pi / 2 - a0) * i / n
        x, z = half * sin(a) ** (2.0 / CHIN[2]), low + (high - low) * (1.0 - cos(a) / cos(a0))
        out.append((x + (1.0 - k) * (x0 + (half - x0) * i / n - x), z + (1.0 - k) * (low + (high - low) * i / n - z)))
    return out


def outline(y: float) -> list[tuple[float, float]]:
    """The right half of the section at y, from its foot to the middle of its roof."""
    half, top, low = C.half_width(y), roof(y), max(0.0, keel(y))
    nose = _smooth((y - Y_BROW) / (Y_NOSE - Y_BROW))
    tip = (SNOUT[0] * half, SNOUT[1] * (top - low), SNOUT[2])
    w, h, p = (a + nose * (b - a) for a, b in zip(EDGE, tip, strict=True))
    h = min(h, 0.62 * (top - low))
    return [*_chin(y), *edge(half, top, w, h, p), (0.0, top)]


def edge(half: float, top: float, w: float, h: float, p: float, steps: int = EDGE_STEPS) -> list:
    """From the flank into a roof."""
    return [(half - w * (i / steps) ** p, top - h + h * i / steps) for i in range(steps + 1)]


def lining(section, y: float, wall: float, slanted: bool) -> list[tuple[float, float]]:
    """The outline section(y) moved in by `wall`, square to itself. A level roof is a tenth thicker. With `slanted` it
    is square to the skin along the body as well, where that closes in towards an end."""
    ring = section(y)
    at = np.array([(-ring[0][0], ring[0][1]), *ring, (-ring[-2][0], ring[-2][1])])  # with its neighbours beyond x 0
    run = np.diff(at, axis=0)
    size = np.hypot(*run.T)
    for i in range(1, len(size)):  # two points in one: the run before it goes on
        run[i] = run[i] if size[i] > 1e-6 else run[i - 1]
    n = np.stack([run[:, 1], -run[:, 0]], axis=1) / np.hypot(*run.T)[:, None]
    a, b = n[:-1], n[1:]
    move = (a + b) / (1.0 + (a * b).sum(axis=1))[:, None]  # so that both runs move by one
    if slanted:
        e = 0.2
        along = (np.array(section(y + e)) - np.array(section(y - e))) / (2 * e)
        move = move * np.sqrt(1.0 + (along * (a + b) / np.hypot(*(a + b).T)[:, None]).sum(axis=1) ** 2)[:, None]
    move[:, 1] *= np.where(move[:, 1] > 0.0, 1.1, 1.0)
    inner = at[1:-1] - wall * move
    x, z = np.maximum(inner[:, 0], AIR), inner[:, 1]
    x[-1] = 0.0
    for i in range(1, len(z) - 1):  # where the skin's round is tighter than its wall the points would pass each other
        z[i] = max(z[i], z[i - 1] + AIR / 4)
    for i in range(len(z) - 2, -1, -1):
        z[i] = min(z[i], z[i + 1] - (AIR / 4 if i < len(z) - 2 else 0.0))
    return [(float(a), float(b)) for a, b in zip(x, z, strict=True)]


def ring(right, y: float) -> Wire:
    """A closed section from its right half, whose last point lies on the centre line."""
    whole = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in whole], close=True)


def _section(y: float, inset: float = 0.0, foot: float | None = None) -> Wire:
    """The body at y; `inset` draws its lining, open downward as far as `foot`."""
    if not inset:
        return ring(outline(y), y)
    right = lining(outline, y, inset, y > Y_BROW)
    if foot is not None:
        n = KEEL_STEPS
        x, z = right[n]
        right[:n] = [(x, foot + (min(z, 4.0) - foot) * i / n) for i in range(n)]
    return ring(right, y)


def _stations(y0: float, y1: float, step: float) -> list[float]:
    n = max(1, round((y1 - y0) / step))
    return [y0 + (y1 - y0) * i / n for i in range(n + 1)]


def _nose_stations() -> list[float]:
    rise = _stations(Y_KEEL, KEEL[1], 0.6)[1:] + _stations(KEEL[1], Y_NOSE, 0.8)[1:]
    return _stations(Y_BROW, Y_KEEL, STEP_NOSE) + rise


def _mouth() -> Part:
    """What is open below between the floor plate and the arc from which the underside rises."""
    y1 = KEEL[1] - Y_OPEN
    ys = [y1 - (y1 - Y_KEEL + 0.5) * (i / 16) ** 2 for i in range(17)]  # evenly spread along the arc
    side = []
    for y in ys:
        arc = C.half_width(y) * sin(_roll(y + Y_OPEN)[1]) ** (2.0 / CHIN[2])
        side.append((min(arc, C.half_width(y) - L.WALL), y))
    return prism(poly([*side, *((-x, y) for x, y in reversed(side))]), -1.0, 1.25 * L.WALL)


def _loft(ys, inset: float = 0.0, foot: float | None = None) -> Solid:
    return Solid.loft([_section(y, inset, foot) for y in ys], ruled=True)


# ---- the arms' roots -----------------------------------------------------------------------------------------------
def _root_side(u: float) -> float:
    return C.W_CLAMP / 2 + L.GAP + M.ROOT_SKIN


def _roots() -> tuple[list, list]:
    """(outsides, insides) of the four roots, up to the seam."""
    us = [u for u, _z, _a in M.FLOW if u <= M.U_SEAM]
    outer = M.tunnel(us, _root_side) + M.tongue()
    room = [us[0] + ROOT_END, *us[1:], M.U_SEAM + 2.0]  # the walls start before the room does
    inner = M.tunnel(room, lambda u: _root_side(u) - M.ROOT_SKIN, M.ROOT_SKIN, -1.0)
    low, high = (box(-90, -90, -5, 90, 90, z) for z in (L.Z_ROOF - ROOF, L.Z_ROOF))
    return [M.turned(outer, q) & high for q in P.QUADS], [M.turned(inner, q) & low for q in P.QUADS]


def _level(points, z: float) -> float:
    """x of an outline [(x, z)] that rises, at height z."""
    for (x0, z0), (x1, z1) in zip(points, points[1:], strict=False):
        if z0 <= z <= z1 and z1 > z0:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    raise ValueError(f"nothing at height {z:g}")


@lru_cache
def _root_edge(z: float) -> list[tuple[float, float]]:
    """(u, half the root's width) at height z, from inside the body to the seam, on the loft as it is drawn."""
    out = []
    for i in range(201):
        u = M.FLOW[0][0] + (M.U_SEAM - 0.2 - M.FLOW[0][0]) * i / 200
        if M.roof(u)[0] > z:
            out.append((u, _level(_root_ring(u), z)))
    return out


@cache
def _root_ring(u: float) -> list[tuple[float, float]]:
    """(half the width, height) of the root's section at u, from its foot to its roof."""
    ring = M._corners(M.section(u, _root_side(u)))
    return [(y, z) for z, y in sorted({(round(p.Z, 6), round(p.Y, 6)) for p in ring if p.Y > 0.0})]


@lru_cache
def _flank_edge(z: float, sy: int) -> list[tuple[float, float]]:
    """(x, y) of the right flank at height z, from the USB window to the nose or to the tail."""
    aft = L.Y_SPLIT - 14.0
    at = []
    for y in [*_stations(aft, Y_BROW, STEP), *(y for y in _nose_stations()[1:6] if roof(y) > z + 1.0)]:
        low = outline(y)[:-1]
        at.append((y, _level([*low, (low[-1][0] - 1.0, low[-1][1] + 1.0)], z)))
    out = []
    for (y0, x0), (y1, x1) in zip(at, at[1:], strict=False):
        out += [(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8) for i in range(8)]
    return sorted((p for p in out if p[1] * sy > 0.0), key=lambda p: p[1] * sy)


def _hollow(z: float, sy: int, side: int, r: float) -> list[tuple[float, float]] | None:
    """In plan at height z: what fills the corner between the right flank and the root of the nose's or the tail's
    arm with an arc of radius r. `side` -1: the corner by the USB window; +1: the one by the nose or the tail."""
    along, across = P.arm_dir("front_right" if sy > 0 else "rear_right"), side
    ax, ay = along
    nx, ny = (-ay, ax) if sy > 0 else (ay, -ax)  # across the arm, away from the USB window
    edge = [(u * ax + across * v * nx, u * ay + across * v * ny) for u, v in _root_edge(z)]
    flank = np.array(_flank_edge(z, sy))
    centres = []
    for (x0, y0), (x1, y1) in zip(edge, edge[1:], strict=False):
        d = hypot(x1 - x0, y1 - y0)
        ox, oy = (y1 - y0) / d, -(x1 - x0) / d  # square to the root's edge
        if (ox * nx + oy * ny) * across < 0:
            ox, oy = -ox, -oy
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        c = np.array([x + r * ox, y + r * oy])
        i = int(np.hypot(*(flank - c).T).argmin())
        out = c[0] > np.interp(c[1], *flank[flank[:, 1].argsort()].T[::-1])
        centres.append((float(np.hypot(*(flank[i] - c))) * (1 if out else -1), c, np.array([x, y]), flank[i]))
    for a, b in zip(centres, centres[1:], strict=False):  # outward: the first place clear of the flank
        if a[0] < r <= b[0]:
            t = (r - a[0]) / (b[0] - a[0])
            c, p, q = (m + t * (n - m) for m, n in zip(a[1:], b[1:], strict=True))
            a0, a1 = (atan2(*(e - c)[::-1]) for e in (p, q))
            turn = (a1 - a0 + pi) % (2 * pi) - pi
            # its two ends dive under the faces it joins: ends that only touched left slivers standing on them
            far = [r + BITE, r, r, r, r, r + BITE]
            arc = [c + s * np.array([cos(a0 + turn * k / 5), sin(a0 + turn * k / 5)]) for k, s in enumerate(far)]
            middle = (p + q) / 2
            deep = c + (middle - c) / hypot(*(middle - c)) * (r / cos(turn / 2) + 1.0)  # past the corner itself
            ring = [tuple(map(float, e)) for e in (*arc, deep)]
            return ring if turn < 0 else ring[::-1]
    return None


def _nose_radius(z: float) -> float:
    """FAIRING_NOSE at height z, smooth between its points."""
    for (z0, r0), (z1, r1) in zip(FAIRING_NOSE, FAIRING_NOSE[1:], strict=False):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * t * t * (3.0 - 2.0 * t)
    raise ValueError(f"no hollow at height {z:g}")


def _fairings() -> list[Part]:
    """The hollows between the flanks and the arms' roots, one level on the other: each level's corner is rounded in
    plan, so the hollow leans no more than the two faces it joins and prints as they do."""
    out = []
    low = [0.0, FOOT, FAIRING_NOSE[1][0]]
    levels = {
        -1: [*low, *(float(z) for z in np.linspace(17.0, L.Z_ROOF - 0.05, 8))],
        1: [*low, *_stations(low[-1], FAIRING_NOSE[-1][0], 1.0)[1:]],
    }
    for sy, side in ((1, 1), (1, -1), (-1, -1)):  # behind the rear roots the tail pod begins, with its own seam
        rings = []
        for z in levels[side]:
            plan = _hollow(z, sy, side, FAIRING if side < 0 else _nose_radius(z))
            assert plan, f"no corner to round at height {z:g}"
            rings.append(Wire.make_polygon([Vector(x, y, z) for x, y in plan], close=True))
        solid = Solid.loft(rings, ruled=True)
        out += [solid, mirror(solid, Plane.YZ)]
    return out


def carbon_room(grow: float = L.GAP) -> list[Part]:
    """What the printed skins stay out of: the plates, grown all round, and the lid's way up through the roof."""
    out = []
    for plate in (C.floor(), C.clamp(), *(C.arm(q) for q in P.QUADS)):
        z = plate.z
        out.append(prism(offset(plate.face, grow, kind=Kind.ARC), z - grow, z + plate.thickness + grow))
    out.append(prism(B.roof_opening(), L.Z_DECK - grow, L.Z_POD + 8.0))
    return [*out, *(cyl(*P.on_arm(q, L.U_BOLT), L.Z_FLOOR, L.Z_DECK, 7.0) for q in P.QUADS)]


def _on_the_ears() -> Part:
    """Ribs beside the plates' ears and a ledge on top of them, along +X."""
    lining, near = _root_side(0.0) - M.ROOT_SKIN, C.W_CLAMP / 2
    z0, z1 = L.Z_FLOOR + B.FIT, L.Z_FLOOR + 0.7
    out = None
    for s in (1, -1):
        for u in RIB_U:
            rib = [(lining + 0.6, 0.0), (lining, 0.0), (near, 0.45), (near, z0), (lining + 0.6, z0)]
            out = _add(out, _across(u - RIB_W / 2, u + RIB_W / 2, [(s * v, z) for v, z in rib]))
        reach = C.W_CLAMP / 2 - LEDGE
        ledge = [(reach, z0), (lining + 0.6, z0), (lining + 0.6, z1 + lining + 0.6 - reach), (reach, z1)]
        out = _add(out, _across(*LEDGE_U, [(s * v, z) for v, z in ledge]))
    return out


def add_ribs(part: Part, ribs) -> Part:
    """Joins ribs to a skin, trimmed so that they stop FIT short of the plates: they locate, they do not cut."""
    plates = []
    for plate in (C.floor(), C.clamp(), *(C.arm(q) for q in P.QUADS)):
        room = offset(plate.face, B.FIT, kind=Kind.ARC)
        plates.append(prism(room, plate.z - B.FIT, plate.z + plate.thickness + B.FIT))
    return part + [rib - plates for rib in ribs]


def _across(u0: float, u1: float, points) -> Part:
    """A profile in (v, z) from u0 to u1 along +X."""
    plane = Plane(origin=(u0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    area = sum(a * d - b * c for (a, b), (c, d) in zip(points, [*points[1:], points[0]], strict=True))
    return extrude(plane * Polygon(*(points if area > 0 else points[::-1]), align=None), amount=u1 - u0)


def _add(a, b):
    return b if a is None else a + b


# ---- openings ------------------------------------------------------------------------------------------------------
def eye() -> Part:
    a = radians(EYE_TILT)
    plane = Plane(origin=EYE_AT, x_dir=(1, 0, 0), z_dir=(0, cos(a), sin(a)))
    return extrude(plane * _ellipse(*EYE), amount=30.0, both=True)


def _ellipse(across: float, high: float):
    ts = [2 * pi * i / EYE_POINTS for i in range(EYE_POINTS)]
    return poly([(across / 2 * cos(t), high / 2 * sin(t)) for t in ts])


def _halo() -> Part:
    """The band round the visor. It dies out where the roof is level, because the roof is the first layer."""
    a = radians(EYE_TILT)
    plane = Plane(origin=EYE_AT, x_dir=(1, 0, 0), z_dir=(0, cos(a), sin(a)))
    w, h = HALO
    band = extrude(plane.offset(-6.0) * (_ellipse(EYE[0] + 2 * w, EYE[1] + 2 * w) - _ellipse(*EYE)), amount=40.0)
    skin = _loft([Y_BROW - 4.0, *_nose_stations()], -h)
    return band & skin & box(-60.0, 40.0, 0.0, 60.0, 120.0, L.Z_ROOF - 0.05)


def key_way(side: int, d: float, s0: float, s1: float) -> Part:
    """Along the key's way to a camera screw, from the screw's socket outward and up."""
    a = radians(L.CAM_KEY_TILT)
    (x, y, z), _axis = camera_screw(side)
    ball = (x + side * SIZES["M2"].heads["socket"][1] / 2, y, z)
    return G.along(ball, (side * cos(a), 0.0, sin(a)), s0, s1, d)


def camera_screw(side: int) -> tuple[tuple, tuple]:
    """(seat, axis) of the screw through one cheek."""
    x, y, z = L.CAM_PIVOT
    return (x + side * (CHEEK[0] + CHEEK[1]), y, z), (-float(side), 0.0, 0.0)


def _cheeks() -> Part:
    _x, y, z = L.CAM_PIVOT
    x0, t = CHEEK
    face = G.CAMERA[0] / 2 + PAD[1]
    out = None
    for s in (1, -1):
        a, b = sorted((s * x0, s * (x0 + t)))
        out = _add(out, box(a, y + CHEEK_Y[0], z - CHEEK_LOW, b, y + CHEEK_Y[1], L.Z_ROOF - 0.5))
        out = out + G.along((s * face, y, z), (float(s), 0.0, 0.0), 0.0, x0 - face + 0.1, PAD[0])
    return out + _blinds() - Pos(*L.CAM_PIVOT) * Cylinder(1.15, 40.0, rotation=(0, 90, 0))


def _blinds() -> Part:
    """What closes the view past the camera: a wall on from each cheek to the skin, and a screen over the camera, as
    low as its swing allows. They hang from the roof, so they print with it."""
    _x, y, z = L.CAM_PIVOT
    near, beside, t = BLIND
    y0 = y + CHEEK_Y[1]
    low, rise = BLIND_LOW
    inside = _loft([y0 - 2.0, *_stations(y0, Y_BROW, STEP), *_nose_stations()[1:]], 0.6)
    end = 95.0
    side = [(y0, low), (end, low + (end - y0) * tan(radians(rise))), (end, 60.0), (y0, 60.0)]
    walls = None
    for s in (1, -1):
        plan = [(s * near, y0 - 1.2), (s * (beside + t), y0 - 1.2), (s * (beside + t), end), (s * beside, end)]
        plan += [(s * beside, y0 + 0.4), (s * near, y0)]
        walls = _add(walls, prism(poly(plan), 0.0, 60.0))
    walls = walls & extrude(Plane.YZ * poly(side), amount=30.0, both=True) & inside
    y1, thick, z1 = SCREEN
    x = CHEEK[0] + CHEEK[1]
    return walls + box(-x, y1, z1, x, y1 + thick, L.Z_ROOF - 0.5)


def _stop_room(side: int, row: int, top: float) -> Part:
    """A slot for one of the stop's blades, up to `top`, with the room for its barbs under the roof: at the front row a
    cheek runs across there."""
    w, d = L.STOP_SLOT
    x, y, under = side * L.STOP_X, L.STOP_Y[row], L.Z_ROOF - ROOF
    grip = d / 2 + B.BARB[0] + 0.2
    slot = box(x - w / 2, y - d / 2, under - 1.0, x + w / 2, y + d / 2, top)
    return slot + box(x - w / 2, y - grip, under - 1.6, x + w / 2, y + grip, under)


def _cheek_skin(side: int) -> Part:
    """What is left standing of a cheek beside the front row, so that the camera's window does not show the room."""
    a, b = sorted((side * CHEEK[0], side * (CHEEK[0] + SLOT_SKIN)))
    return box(a, -90.0, 0.0, b, 90.0, L.Z_ROOF)


def _flank_openings() -> list[Part]:
    y, z = L.USB_POS
    w, h, r = USB_HOLE
    out = []
    side = Plane(origin=(0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * RectangleRounded(w, h, r)
    for s in L.USB_SIDES:
        out.append(extrude(side, amount=s * 60.0))
    w, z0, z1 = VENT
    for y in VENTS_Y:
        side = Plane(origin=(0, y, (z0 + z1) / 2), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        out.append(extrude(side * RectangleRounded(w, z1 - z0, w / 2 - 0.01), amount=60.0, both=True))
    x = C.half_width(0.0)
    for z, y1, y0 in GROOVES:
        d, e = GROOVE + 1.1, GROOVE_FLAT / 2
        cut = Polygon((x - GROOVE, z + e), (x - GROOVE, z - e), (x + 1.1, z - e - d), (x + 1.1, z + e + d), align=None)
        y, half = (y0 + y1) / 2, (y1 - y0) / 2 - d - e
        groove = Pos(0, y, 0) * extrude(Plane.XZ * cut, amount=half, both=True)
        for s in (1, -1):  # round ends
            groove += Pos(x - GROOVE + d / 2, y + s * half, z) * Cone(e, e + d, d, rotation=(0, 90, 0))
        out += [groove, mirror(groove, Plane.YZ)]
    return out


# ---- the canopy ----------------------------------------------------------------------------------------------------
@lru_cache(maxsize=2)
def canopy(row: int = 0) -> Part:
    """The canopy as it is printed: a skin SLOT_SKIN thick closes the front row of the stop's slots, because most
    packs never need it, and one as thick stands on each cheek beside them. With `row` 1 both have been cut out for a
    long pack's stop."""
    if row == 0:
        return _canopy()
    out = _canopy()
    for s in (1, -1):
        out = out - _stop_room(s, row, L.Z_ROOF + 1.0)
    out.label = "canopy"
    return out


def _outside() -> Part:
    """The canopy as a full block: the body between the nose and the tail pod, with its four roots."""
    rear = [
        M.turned(box(30.0, -_root_side(0), -5.0, 90.0, _root_side(0), 60.0), q) for q in ("rear_right", "rear_left")
    ]
    keep = box(-60.0, L.Y_SPLIT, -5.0, 60.0, 90.0, 60.0) + rear[0] + rear[1]
    aft = L.Y_SPLIT - 14.0  # the rear roots start on the flank behind the seam
    nose = _nose_stations()
    return (_loft(_stations(aft, Y_BROW, STEP) + nose[1:]) & keep) + [*_roots()[0], *_fairings(), _halo()]


def openings() -> list[Part]:
    """Every opening the canopy is meant to have in its outside, the seam to the tail pod among them."""
    w, d = L.STOP_SLOT
    slots = [
        box(s * L.STOP_X - w / 2, y - d / 2, L.Z_ROOF - 3.0, s * L.STOP_X + w / 2, y + d / 2, L.Z_ROOF + 1.0)
        for s in (1, -1)
        for y in L.STOP_Y
    ]
    lid = prism(B.roof_opening(), L.Z_DECK - L.GAP, L.Z_POD + 8.0)
    seam = box(-60.0, L.Y_SPLIT - L.Y_SEAM, -5.0, 60.0, L.Y_SPLIT + 0.05, 60.0)
    return [lid, seam, eye(), *(key_way(s, PORT_D, PORT_S, 60.0) for s in (1, -1)), *_flank_openings(), *slots]


@lru_cache(maxsize=1)
def outside() -> Part:
    return _outside()


@lru_cache(maxsize=1)
def _canopy() -> Part:
    aft = L.Y_SPLIT - 14.0
    nose = _nose_stations()
    out = outside()
    ys = [aft - 1.0, *_stations(aft, Y_BROW, STEP), *(y for y in nose[1:] if y <= Y_KEEL)]
    room = [_loft(ys, L.WALL, -1.0), _loft([Y_KEEL - 0.5, *_stations(Y_KEEL, Y_LINING, 1.0)], L.WALL), _mouth()]
    out = out - [*room, *_roots()[1], *carbon_room()]  # in one go: the kernel looks at the whole skin every time
    # on the carbon: the nose's bosses, the ribs and ledges at the ears
    inside = _loft(_stations(-20.0, Y_BROW, STEP) + nose[1:], 0.4, -0.5)
    columns = [B.column(x, y) for x, y in L.NOSE_SCREWS]
    out = out + [part for boss, rib in columns for part in (boss, rib & inside)] - B.bores(L.NOSE_SCREWS)
    ribs = [M.turned(_on_the_ears(), q) for q in P.QUADS]
    edge = C.half_width(0.0) - L.WALL
    for s in (1, -1):
        for y in SIDE_RIBS_Y:
            rib = [
                (edge + 0.5, 0.0),
                (edge, 0.0),
                (edge - L.GAP + B.FIT, 0.5),
                (edge - L.GAP + B.FIT, 3.0),
                (edge + 0.5, 3.6),
            ]
            ribs.append(_rib_y(y, [(s * x, z) for x, z in rib]))
    out = add_ribs(out, ribs)
    # the nose: the camera's opening first, then its cheeks
    out = out - eye() + _cheeks()
    cuts = _flank_openings()
    for s in (1, -1):
        cuts += [key_way(s, PORT_D, PORT_S, 60.0), _stop_room(s, 0, L.Z_ROOF + 1.0)]
        cuts.append(_stop_room(s, 1, L.Z_ROOF - SLOT_SKIN) - _cheek_skin(s))
    out = out - cuts
    out.label = "canopy"
    return out


def _rib_y(y: float, points) -> Part:
    """A profile in (x, z), RIB_W long about y."""
    return _across(y - RIB_W / 2, y + RIB_W / 2, [(-x, z) for x, z in points]).rotate(Axis.Z, 90.0)
