"""Mirage's canopy: one print from the nose to the tail pod, roots over all four arms, printed roof down.

  Shape      the fore part of a double-ended ship. Smooth flanks roll into a flat roof; ahead of the pack the roof
             falls like a bridge's front, and from there a bow runs on: a foredeck with a blunt ridge, over
             a stem that rakes back to the floor plate. The flanks carry a row of round ports in place of grooves. The
             arms' roots grow out of them and end at the seam, flush with the shrouds.
  Fixing     two M3 screws come up through the floor plate into bosses in the nose, next to the camera. The tail pod
             holds the rear edge down; ribs beside the plates' ears and ledges on top of them keep it from shifting.
             The lid drops through the opening in the roof.
  Camera     hangs between two cheeks under the roof, its lens behind an opening that no part reaches into. A key
             reaches its two screws through ports in the flanks.

This module is Mirage's own: a sibling draws another body on the same places. Millimetres, same datum as params."""

from functools import cache, lru_cache
from math import atan2, cos, degrees, hypot, pi, radians, sin, tan

import numpy as np
from build123d import (
    Axis,
    Cylinder,
    Kind,
    Part,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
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
EDGE = (5.0, 13.0, 2.3)  # the roof's edge: width, height, exponent. 45 degrees at the roof, and rolls into the flank
EDGE_FULL = 16.0  # where the flank is lower than this, its edge is drawn in proportion
FOOT = 0.8  # chamfer along the lower edge
Y_BROW = 62.0  # the roof is flat up to here
FALL = (1.0, 0.049)  # past the brow it falls by a * d + b * d^2, d mm on: 45 degrees or steeper to print
BOW = (98.0, 11.0, 0.42)  # and from where it meets the bow's ridge, it follows that line: a point and its fall per mm
RIDGE = (62.0, 77.0, 0.78)  # both sides fall off from the ridge by this much per mm: none, all of it from here on
KEEL = (1.0, 0.2)  # half the width of the flat along the ridge, and no more than this share of the bow's half width
STEM = (85.6, 1.0)  # the underside rises from here on, by this much per mm
Y_NOSE = 98.4
Y_ROUND = 94.0  # from here on the bow closes in fast, so the loft takes smaller steps
Y_OPEN = 84.8  # the lining is open to the floor plate up to here, just past its end
Y_LINING = 93.4  # and ends here: the bow's point is solid
FRONT_WALL = 0.85  # of L.WALL: at least this much stands square to the steep front, where the camera wants the room
Y_TURN = (72.5, 78.5)  # here the front turns into the foredeck
STEP, STEP_NOSE, STEP_TURN = 4.0, 1.75, 0.75  # between the loft's sections
FAIRING = 8.0  # radius of the hollow between a flank and an arm's root, by the USB window
FAIRING_NOSE = (  # the same at the nose, by height: it ends short of the seam, passes the key's port well clear of its
    (0.0, 3.4),  # rim, and has run out where the root's own corner does
    (13.0, 3.4),
    (27.5, 0.7),
    (36.5, 0.3),
)
RELIEF_TOP = 28.0  # by the USB window the corners' inside is cut back up to here, short of the flank's edge

# ---- on the carbon -------------------------------------------------------------------------------------------------
ROOT_END = 2.0  # the roots' walls start this much further in than the room between them
RIB_U = (57.0, 64.5)  # crush ribs beside each ear, and
RIB_W = 2.0
LEDGE_U = (56.0, 65.5)  # a ledge on top of the clamp plate along the same stretch
LEDGE = 1.0  # its reach over the plate
SIDE_RIBS_Y = (-11.0, 11.0)  # beside the floor plate, where a hand holds the frame

# ---- the camera ----------------------------------------------------------------------------------------------------
EYE = (27.0, 6.0)  # the opening: side, corner radius
EYE_SILL = ((7.0, 13.5), (12.4, 5.0), (13.2, KEEL[0]))  # its lower edge: depth below the middle, half the width there.
# Its corners are cut, and from there on it is level where it meets the front: the side view falls past it without
# rising again
EYE_TILT = 31.4  # degrees up: half way between the camera's lowest and highest tilt
EYE_AT = (0.0, 68.5, 31.2)
CHEEK = (11.5, 1.7)  # inner face, thickness
CHEEK_Y = (-7.0, 4.2)  # behind and ahead of the pivot
CHEEK_LOW = 3.8  # below the pivot
PAD = (6.0, 0.04)  # raised round each screw: diameter, air to the camera
BLIND = (13.0, 13.5, 1.0)  # walls on from the cheeks to the skin, so that the opening does not show the bay: from
# the cheek's face, then beside the opening, and their thickness
BLIND_LOW = (12.0, 26.0)  # their lower edge: height at the pivot, rise in degrees to the nose
SCREEN = (46.0, 1.0, 35.2)  # over the camera, ahead of the stop's barbs: y, thickness, lower edge. The coax leaves the
# camera's back behind it
PORT_D = 4.2
PORT_S = 8.5  # the port starts this far from the screw: only the flank is cut

# ---- the flanks ----------------------------------------------------------------------------------------------------
USB_HOLE = (15.0, 8.5, 3.0)
VENTS_Y = (-11.0, 11.0)
VENT = (2.6, 25.5, 33.5)  # width, from, to
PORTS = (7.0, 4, 4.6, 19.6)  # the round ports beside the ESC: pitch, number, diameter, height
SLOT_SKIN = 0.4  # over the front row of the stop's slots and beside them on the cheeks: cut out for a long pack


def _smooth(t: float) -> float:
    """From 0 to 1 while t does, without a corner at either end."""
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def roof(y: float) -> float:
    """The height of the canopy's middle line, before its ridge is blunted."""
    d = max(0.0, y - Y_BROW)
    end, low, fall = BOW
    return max(L.Z_ROOF - FALL[0] * d - FALL[1] * d * d, low + fall * (end - y)) if y > Y_BROW else L.Z_ROOF


def _ridge(y: float) -> float:
    """How steeply the roof falls to both sides of that line."""
    y0, y1, side = RIDGE
    return side * _smooth((y - y0) / (y1 - y0))


def _edge(half: float, top: float, k: float = 1.0, steps: int = 6) -> list:
    w, h, p = EDGE[0] * k, EDGE[1] * k, EDGE[2]
    return [(half - w * (i / steps) ** p, top - h + h * i / steps) for i in range(steps + 1)]


def _keel(half: float) -> float:
    """Half the width of the flat along the middle: the ridge is blunt, so the opening's sill runs level across it."""
    return min(KEEL[0], KEEL[1] * half)


def _deck(x: float, y: float) -> float:
    """The height of the canopy's top at x, inside its rolled edges."""
    return roof(y) - _ridge(y) * max(x, _keel(C.half_width(y)))


def _under(x: float, y: float, inset: float) -> float:
    """How far the lining lies below that: more under the steep foredeck than under the roof, and under the front as
    far as a ball of FRONT_WALL * inset has to stay below it, so that the wall does not thin out as the top falls."""
    ball, side = FRONT_WALL * inset, _ridge(y)
    steps = [ball * sin(pi * i / 32) for i in range(-16, 17)] if inset else []
    lean = hypot(1.0, side)
    rolled = [_deck(x, y) - _deck(x, y + d) + lean * max(0.0, ball * ball - d * d) ** 0.5 for d in steps]
    return max([(1.1 + 0.3 * side) * inset, *rolled])


def outline(y: float, inset: float = 0.0, foot: float = 0.0) -> list:
    """The right half of the body's section at y, from its foot to its middle; `inset` draws its lining."""
    half, under = C.half_width(y) - inset, _under(0.0, y, inset)
    k = min(1.0, (_deck(half, y) - under - foot) / EDGE_FULL)
    corner = [(half, foot), (half, foot + FOOT)] if inset else [(half - FOOT, foot), (half, foot + FOOT)]
    if half < 2 * FOOT:
        corner = [(half * 0.6, foot), (half, foot + FOOT)]
    k = min(k, 0.6 * half / EDGE[0])
    x = half - EDGE[0] * k  # here the edge begins to roll
    middle = [(e, _deck(0.0, y) - under) for e in (_keel(half), 0.0)]
    return [*corner, *_edge(half, _deck(x, y) - _under(x, y, inset), k), *middle]


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    right = outline(y, inset, foot)
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _stations(y0: float, y1: float, step: float) -> list[float]:
    n = max(1, round((y1 - y0) / step))
    return [y0 + (y1 - y0) * i / n for i in range(n + 1)]


def _nose_stations() -> list[float]:
    """Closer together where the front turns into the foredeck, and at the bow's point."""
    runs = [(Y_BROW, STEP_NOSE), (Y_TURN[0], STEP_TURN), (Y_TURN[1], STEP_NOSE), (Y_ROUND, STEP_TURN), (Y_NOSE, 0.0)]
    out = [Y_BROW]
    for (y0, step), (y1, _next) in zip(runs, runs[1:], strict=False):
        out += _stations(y0, y1, step)[1:]
    return out


def under_stem(rise: float = 0.0) -> Part:
    """Everything below the raked stem, or below a plane `rise` over it from Y_OPEN on."""
    y0, y1 = (Y_OPEN if rise else STEM[0] - 10.0), Y_NOSE + 5.0
    side = [(y0, -20.0), (y1, -20.0), *((y, STEM[1] * (y - STEM[0]) + rise) for y in (y1, y0))]
    return extrude(Plane.YZ * poly(side), amount=60.0, both=True)


def _loft(ys, inset: float = 0.0, foot: float = 0.0) -> Solid:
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
    for y in [*_stations(aft, Y_BROW, STEP), *_nose_stations()[1:]]:  # the loft's own sections
        low = outline(y)[:-1]
        if low[-1][1] > z:  # over the bow the flank is lower than that
            at.append((y, _level(low, z)))
    out = []
    for (y0, x0), (y1, x1) in zip(at, at[1:], strict=False):
        out += [(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8) for i in range(8)]
    return sorted((p for p in out if p[1] * sy > 0.0), key=lambda p: p[1] * sy)


def _nearest(line: np.ndarray, c: np.ndarray) -> np.ndarray:
    """The point of an outline that is nearest to c."""
    a, ab = line[:-1], np.diff(line, axis=0)
    t = np.clip(((c - a) * ab).sum(axis=1) / (ab * ab).sum(axis=1), 0.0, 1.0)
    on = a + t[:, None] * ab
    return on[int(np.hypot(*(on - c).T).argmin())]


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
        near = _nearest(flank, c)
        out = c[0] > np.interp(c[1], *flank[flank[:, 1].argsort()].T[::-1])
        centres.append((float(np.hypot(*(near - c))) * (1 if out else -1), c, np.array([x, y]), near))
    for a, b in zip(centres, centres[1:], strict=False):  # outward: the first place clear of the flank
        if a[0] < r <= b[0]:
            t = (r - a[0]) / (b[0] - a[0])
            c, p, q = (m + t * (n - m) for m, n in zip(a[1:], b[1:], strict=True))
            a0, a1 = (atan2(*(e - c)[::-1]) for e in (p, q))
            turn = (a1 - a0 + pi) % (2 * pi) - pi
            arc = [c + r * np.array([cos(a0 + turn * k / 5), sin(a0 + turn * k / 5)]) for k in range(6)]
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


def _relief() -> list[Part]:
    """Inside the four corners by the USB windows: the hollow outside fills them, so as much comes off within, and the
    wall is as thick there as beside them."""
    half = (pi / 2 - atan2(*reversed(P.arm_dir("front_right")))) / 2  # of the turn from the flank to the root
    r = FAIRING + L.WALL
    deep, wide = r * (1.0 / cos(half) - 1.0), r * sin(half)
    x, v = C.half_width(0.0) - L.WALL, _root_side(0.0) - M.ROOT_SKIN
    dx, dy = P.arm_dir("front_right")
    y = (x - v * dy) / dx * dy - v * dx  # there the lining meets the room in the root
    cut = Pos(x, y) * Rot(0, 0, -degrees(half)) * box(deep - 4.0, -wide - 1.0, -1.0, deep, wide + 1.0, RELIEF_TOP)
    return [cut, mirror(cut, Plane.YZ), mirror(cut, Plane.XZ), mirror(mirror(cut, Plane.YZ), Plane.XZ)]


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
    side, r = EYE
    plane = Plane(origin=EYE_AT, x_dir=(1, 0, 0), z_dir=(0, cos(a), sin(a)))
    # printed roof down the sill is a bridge, so it is short, and the corners lead to it. In this plane y points down
    sill = [(side / 2, 0.0), *((x, y) for y, x in EYE_SILL), *((-x, y) for y, x in EYE_SILL[::-1]), (-side / 2, 0.0)]
    face = (RectangleRounded(side, side, r) & Pos(0, -side / 2) * Rectangle(2 * side, side)) + Polygon(
        *sill, align=None
    )
    hole = extrude(plane * face, amount=30.0, both=True)
    return hole + hole.translate((0.0, -2.5, 1.0))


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
    inside = _loft([y0 - 2.0, *_stations(y0, Y_BROW, STEP), *_nose_stations()[1:]], 0.6, -0.5)
    end = 90.0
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
    out += [box(-60.0, y - w / 2, z0, 60.0, y + w / 2, z1) for y in VENTS_Y]
    pitch, n, d, z = PORTS
    out += [Pos(0.0, pitch * (i - (n - 1) / 2), z) * Cylinder(d / 2, 120.0, rotation=(0, 90, 0)) for i in range(n)]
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
    keep = box(-60.0, L.Y_SPLIT, -5.0, 60.0, 110.0, 60.0) + rear[0] + rear[1]
    aft = L.Y_SPLIT - 14.0  # the rear roots start on the flank behind the seam
    nose = _nose_stations()
    return ((_loft(_stations(aft, Y_BROW, STEP) + nose[1:]) & keep) - under_stem()) + [*_roots()[0], *_fairings()]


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
    lining = _loft(
        [aft - 1.0, *_stations(aft, Y_BROW, STEP), *(y for y in nose[1:] if y < Y_LINING - 0.5), Y_LINING], L.WALL, -1.0
    )
    lining = lining - under_stem(L.WALL * hypot(1.0, STEM[1]))
    # in one go: the kernel looks at the whole skin every time
    out = out - [lining, *_roots()[1], *_relief(), *carbon_room()]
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
