"""Blizzard's tail pod: one print behind the pack that carries everything that listens or plugs in, printed
roof down.

  Shape      an orbiter's tail. The canopy's round shoulder runs on along the pod and sweeps up to the rear, and out of
             it, without an edge, grows a fin: hollow flanks, a level top that stands higher than on any other frame of
             the line, and a tip that overhangs the tail. Under the tip, parallel to it, leans the video antenna. The
             receiver's two antennas rise from the fin's flanks. In plan the pod closes like a drop.
  Fixing     two M3 screws come up through the floor plate into its bosses. A lip hooks under the floor's tail edge.
             Its front wall is the pack's rear stop, and its two cheeks hold the canopy's rear edge down.
  Carries    the XT60, facing up behind the pack; the GPS, snapped in flat inside the fin's foot; the receiver, taped to
             the right flank; the receiver's two antennas; the video antenna's socket in the tail. The VTX lies below
             it on the floor plate, in its own tray, under the pod's ribs and ledges.

This module is Blizzard's own: a sibling draws another pod on the same places. Millimetres, same datum as params."""

from bisect import bisect_right
from functools import lru_cache
from math import cos, radians, tan

import numpy as np
from build123d import (
    Kind,
    Part,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    Rot,
    Solid,
    Vector,
    Wire,
    extrude,
    mirror,
    offset,
)

from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .shapes import box, cyl, poly, prism, slot

WALL = 1.4
Y_FRONT = L.Y_SPLIT - L.Y_SEAM
SHOULDER = (  # y, height of the shoulder, where the flank's round ends and the fin's hollow begins at 45 degrees
    (-54.0, L.Z_ROOF),  # level with the canopy's roof until it has passed the arms' roots
    (-60.0, 43.1),
    (-70.0, 45.1),
    (-82.0, 49.3),
    (-94.0, 54.0),
    (-104.0, 57.2),
    (-113.0, 59.2),
)
ROUND = ((-52.0, BODY.EDGE[0]), (-95.0, 3.0), (-113.0, 0.8))  # y, width of that round. It is three times as high
TOP = (  # y, half the width of the fin's level top
    (-48.0, 11.6),
    (-60.0, 11.6),
    (-72.0, 11.0),
    (-86.0, 9.4),
    (-98.0, 6.8),
    (-107.0, 3.9),
    (-110.2, 2.5),
    (-113.0, 0.6),
)
HOLLOW = (2.4, 8)  # the fin's flank: its exponent at most, and steps. It never leans more than 45 degrees
STEP = 2.0  # between the loft's sections
RAKE = (-93.4, -6.0 / 52.5)  # the tail plane: its y at z 0, and how far it leans back
OVERHANG = 43.4  # up to this height. From here the fin's underside rises aft, parallel to the video antenna
TIP = (2.8, 5.6)  # over this last length the top sinks by this much: 45 degrees at the level top, so that it prints,
# and upright at the very end
TIP_SHOULDER = 0.6  # of that the shoulder sinks too, and
TIP_FILLS = 9.0  # over this last length the flanks' hollow fills up: flanks and top close in one round tip
TIP_AT = (0.0, 0.12, 0.35, 0.7, 1.15, 1.7, 2.25, 2.8)  # the loft's sections along it, from the end
Y_END = L.HALF[0][0]
Y_LINING = -110.0  # behind it the tip is solid
CORNER = 4.0  # the tail's two upright edges are rounded off, about as if by this radius
TAIL_WALL = 1.4

# ---- in front: the pack and the canopy -----------------------------------------------------------------------------
FRONT_WALL = 2.2
CHEEK = (23.3, 2.6)  # they hold the canopy's rear edge down: inner face beside the pack, reach

# ---- below: the floor plate and the VTX tray -----------------------------------------------------------------------
LIP_FRONT = -77.0  # the lip under the floor plate's tail end runs from here to the tail, and
LIP_RUN = -62.0  # its outside runs out into the flank's lower edge up to here
LIP_END = -95.0  # past the tail plane
LIP_Z, LIP_ROUND = -2.0, 0.6  # its underside, and the chamfer along it
LIP_IN = 2.5  # from the pod's outside to the lip's inner edge: 0.5 mm of it is under the plate
LIP_UNDER = 0.75  # behind, it reaches this far under the plate
SIDE_RIBS_Y = (-66.0, -79.0)  # beside the floor plate
LEDGE = (16.0, 5.0)  # over the VTX tray's rear tabs: from this x outward, height

# ---- what it carries -----------------------------------------------------------------------------------------------
WELL = 1.2  # wall round the XT60
WELL_LEDGE = 1.6  # it stands on this
LEAD_HOLE = 13.2  # below it
SHELF_WALL = 1.2  # beside the GPS
SHELF_FIT = 0.1
SHELF_LIP = 0.5  # under its edges
SHELF_Y = (-73.0, -95.4)
SHELF_STOPS = (6.5, 2.1)  # the GPS' stops ahead and behind are upright from this height over its underside. Below, the
# front one is left out and the rear one leans back by this much: the GPS comes in with its front edge tilted down
GPS_WAY = (  # out of the bare pod: back, up, and degrees that its front edge is tilted down, one after another. Nothing
    # is in the way but the two lips, SHELF_LIP - SHELF_FIT on each side
    (-0.2, -1.2, 6.0),
    (0.05, -3.6, 18.0),
    (0.05, -4.8, 21.0),
    (0.5, -5.8, 23.5),
    (6.0, -11.6, 23.5),
    (6.0, -25.0, 23.5),
    (14.0, -45.0, 23.5),
    (14.0, -70.0, 23.5),
)
SMA_BOSS = 16.0
SMA_BORE = G.SMA_D + 0.25
SMA_FACE = 13.0  # round the nut, from its seat outward: room for a thin 8 mm socket, 12 mm outside
SMA_IN = 1.0  # round the flange inside
SMA_RIM = 2.0  # and this much of a rim stands round the flange on the lower side
SMA_OVER = 2.4  # the boss runs on over that flange by this much: it closes the wall behind the upper edge of SMA_FACE
TUBE = (7.0, -4.5, 11.0)  # round a receiver antenna: diameter, from, to
OUTLETS = ((-9.9, -3.3, 3.3, 9.9), 4.8, 6.0, 24.0)  # centres, width, from z, to z; round ends


def _table(points, y: float) -> float:
    """A smooth curve through (y, value), y falling, as the plan's: it never swings past a point."""
    ys, vs = zip(*reversed(points), strict=True)
    y = min(max(y, ys[0]), ys[-1])
    h = [b - a for a, b in zip(ys, ys[1:], strict=False)]
    d = [(b - a) / n for a, b, n in zip(vs, vs[1:], h, strict=False)]
    m = [d[0], *(2 * a * b / (a + b) if a * b > 0 else 0.0 for a, b in zip(d, d[1:], strict=False)), d[-1]]
    i = min(bisect_right(ys, y) - 1, len(h) - 1)
    s = (y - ys[i]) / h[i]
    near, far = (1 - s) ** 2 * ((1 + 2 * s) * vs[i] + s * h[i] * m[i]), s**2 * (3 - 2 * s) * vs[i + 1]
    return near + far - s**2 * (1 - s) * h[i] * m[i + 1]


def crest(y: float) -> float:
    """The height of the fin's top: level, and at the tip rounded down."""
    length, deep = TIP
    return L.Z_POD - deep * (1.0 - min(1.0, max(0.0, (y - Y_END) / length)) ** 0.5)


def shoulder(y: float) -> tuple[float, float]:
    """(half the width, height) of the line between the round and the hollow."""
    return C.half_width(y) - _table(ROUND, y), _table(SHOULDER, y) + TIP_SHOULDER * (crest(y) - L.Z_POD)


def flank(y: float) -> list[tuple[float, float]]:
    """The fin's hollow flank at y, from the shoulder to its top."""
    x, z = shoulder(y)
    top = min(_table(TOP, y), x - 0.3)
    rise, run = crest(y) - z, x - top
    p, n = min(HOLLOW[0], rise / run), HOLLOW[1]
    p = 1.0 + (p - 1.0) * BODY._smooth((y - Y_END) / TIP_FILLS)
    return [(top + run * (1.0 - i / n) ** p, z + rise * i / n) for i in range(n + 1)]


def outline(y: float) -> list[tuple[float, float]]:
    """The right half of the pod's section at y, from its foot to the middle of its top."""
    half, w = C.half_width(y), _table(ROUND, y)
    foot = [(half - BODY.FOOT, 0.0), (half, BODY.FOOT)]
    return [*foot, *BODY.edge(half, shoulder(y)[1], w, 3.0 * w, 3.0), *flank(y)[1:], (0.0, crest(y))]


def _section(y: float, inset: float = 0.0, foot: float | None = None) -> Wire:
    """The pod at y; `inset` draws its lining, open downward as far as `foot`."""
    if not inset:
        return BODY.ring(outline(y), y)
    right = BODY.lining(outline, min(max(y, Y_END + 0.3), Y_FRONT), inset, y < L.FLOOR_Y[0] - 2.0)
    if foot is not None:
        right[:2] = [(right[2][0], foot), (right[2][0], 4.0)]
    return BODY.ring(right, y)


def _loft(ys, inset: float = 0.0, foot: float | None = None) -> Solid:
    return Solid.loft([_section(y, inset, foot) for y in ys], ruled=True)


def tail_y(z: float) -> float:
    return RAKE[0] + RAKE[1] * z


def behind(ahead: float = 0.0) -> Part:
    """Everything aft of the raked tail plane and under the fin's overhang, or of both moved `ahead` into the pod."""
    a = radians(P.SMA_RAKE_DEG)
    y, z = tail_y(OVERHANG) + ahead, OVERHANG + ahead * (1.0 / cos(a) - tan(a))
    rise = 60.0 * (1.05 if ahead else tan(a))  # inside it is as steep as printing asks
    side = [(tail_y(-10.0) + ahead, -10.0), (y, z), (y - 60.0, z + rise), (-180.0, 0.0), (-180.0, -10.0)]
    return _across_yz(side, 120.0)


def corners(ahead: float = 0.0) -> list[Part]:
    """What rounds the edges between the tail plane and the flanks, up to the fin's underside; with `ahead` for the
    lining, that much inside."""
    a = radians(P.SMA_RAKE_DEG)
    y, z = tail_y(OVERHANG) + ahead, OVERHANG + ahead * (1.0 / cos(a) - tan(a))
    near, far = (y + 30.0, z - 30.0 * tan(a)), (y - 10.0, z + 10.0 * tan(a))
    under = _across_yz([near, far, (far[0], -20.0), (near[0], -20.0)], 90.0)
    out = []
    for s in (1, -1):
        rings = []
        for h in (-10.0, 50.0):
            end = tail_y(h)
            side = lambda d, end=end: C.half_width(end + d)  # noqa: E731
            arc = [(side(0.0) - CORNER, 0.0), (side(1.2) - 1.2, 1.2), (side(CORNER), CORNER)]
            ring = [(x - ahead, end + d + ahead) for x, d in arc]
            wide = ring[-1][0] + 20.0
            ring = [(ring[0][0], end - 20.0), *ring, (wide, ring[-1][1]), (wide, end - 20.0)]
            rings.append(Wire.make_polygon([Vector(s * p, q, h) for p, q in ring], close=True))
        out.append(Solid.loft(rings, ruled=True) & under)
    return out


def antenna_way(i: int, s0: float, s1: float, d: float) -> Part:
    at, v = L.RX_ANTENNAS[i]
    n = sum(c * c for c in v) ** 0.5
    return G.along(at, tuple(c / n for c in v), s0, s1, d)


def _across(y0: float, y1: float, points) -> Part:
    """A profile in (x, z) between two y."""
    area = sum(a * d - b * c for (a, b), (c, d) in zip(points, [*points[1:], points[0]], strict=True))
    plane = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * Polygon(*(points if area > 0 else points[::-1]), align=None), amount=y1 - y0)


def _skin_x(y: float) -> float:
    """Half the pod's width at y as its loft has it, straight from one section to the next."""
    ys = _stations()
    return float(np.interp(y, ys, [C.half_width(q) for q in ys]))


def _between(y0: float, y1: float) -> list[float]:
    """From y0 to y1 by the loft's own sections: what grows on its skin has the same edges, and no sliver between."""
    return [y0, *(y for y in _stations() if y0 + 0.05 < y < y1 - 0.05), y1]


def _outline(inset: float, y0: float, y1: float) -> list:
    """The body's plan between two y, `inset` inside its flanks."""
    side = [(_skin_x(y) - inset, y) for y in _between(y0, y1)]
    return side + [(-x, y) for x, y in reversed(side)]


def _cheeks() -> Part:
    """They cup the pack's corners, and hold the canopy's rear edge down."""
    x0, reach = CHEEK
    low = L.Z_ROOF + B.FIT
    xs, zs = zip(*flank(Y_FRONT), strict=True)
    top = float(np.interp(-x0, [-x for x in xs], zs))
    ring = [(x0, low), *((float(np.interp(z, zs, xs)), z) for z in (low, *zs) if low <= z < top - 0.1), (x0, top)]
    y0, y1 = Y_FRONT - 0.5, Y_FRONT + reach
    out = _across(y0, y1, ring) + _across(y0, y1, [(-x, z) for x, z in ring])
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))  # printed roof down they start at 45 degrees
    cut = [(Y_FRONT, top), (y1 + 1.0, top - reach - 1.0), (y1 + 1.0, L.Z_POD), (Y_FRONT, L.Z_POD)]
    return out - extrude(side * Polygon(*cut, align=None), amount=60.0, both=True)


def _lip() -> Part:
    """A band under the pod's tail end that hooks FIT below the floor plate's edges, on both sides and behind."""
    y1, z0 = LIP_FRONT, LIP_Z
    y0 = LIP_END
    out = prism(poly(_outline(0.0, y0, y1)), z0 + LIP_ROUND, BODY.FOOT)
    rings = [[Vector(x, y, z) for x, y in _outline(d, y0, y1)] for d, z in ((0.0, z0 + LIP_ROUND), (LIP_ROUND, z0))]
    out = out + Solid.loft([Wire.make_polygon(r, close=True) for r in rings], ruled=True)
    tail = L.FLOOR_Y[0]
    out = out - prism(poly(_outline(LIP_IN, tail + LIP_UNDER, y1 + 1.0)), z0 - 1.0, 2.0)
    out = out - prism(offset(C.floor_outline(), L.GAP, kind=Kind.ARC), -B.FIT, 2.0)
    # behind the plate the lip grows out of the tail wall at 45 degrees; its front ends are cut at 45
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    y, w = tail - L.GAP, C.half_width(tail) - 0.4
    wedge = [(y, -0.2), (y, L.GAP), (y - 8.0, L.GAP + 8.0), (y - 8.0, -0.2)]
    out = out + (extrude(side * Polygon(*wedge, align=None), amount=w, both=True) & _loft([-100.0, y], 0.4))
    cut = [(y1 - 3.0, z0 - 1.0), (y1 + 3.0, z0 - 1.0), (y1 + 3.0, 2.0), (y1 + 0.0, 2.0)]
    out = out - extrude(side * Polygon(*cut, align=None), amount=60.0, both=True)
    for part in _lip_run():
        out = out + part
    return out


def _lip_run() -> list[Part]:
    """The lip's outside, from nothing at LIP_RUN to its full depth: beside the floor plate, never under it."""
    rings = []
    y0, y1 = LIP_FRONT - 3.5, LIP_RUN
    for y in _between(y0, y1):
        t = min(1.0, (LIP_RUN - y) / (LIP_RUN - LIP_FRONT))
        deep, cut = LIP_Z * t, BODY.FOOT + (LIP_ROUND - BODY.FOOT) * t
        x, z = _skin_x(y), BODY.FOOT
        near = x - WALL
        ring = [(near, z), (near, deep), (x - cut, deep), (x, deep + cut), (x, z + 0.1), (near, z + 0.1)]
        rings.append([Vector(a, y, b) for a, b in ring])
    solid = Solid.loft([Wire.make_polygon(r, close=True) for r in rings], ruled=True)
    return [solid, mirror(solid, Plane.YZ)]


def _well() -> tuple[Part, Part]:
    """(walls, hole) of the XT60's pocket: open at the roof, a ledge under the socket, the leads' way out below."""
    w, d, h = G.XT60
    y, top, low = L.XT60_Y, L.Z_POD, L.Z_POD - G.XT60[2]
    walls = box(-w / 2 - WELL, y - d / 2 - WELL, low - WELL_LEDGE, w / 2 + WELL, y + d / 2 + WELL, top - 0.2)
    hole = box(-w / 2, y - d / 2, low, w / 2, y + d / 2, top + 2.0)
    return walls, hole + box(-LEAD_HOLE / 2, y - d / 2, low - 5.0, LEAD_HOLE / 2, y + d / 2, top)


def _shelf() -> tuple[Part, Part]:
    """(walls, relief) of the GPS' place: it comes up from below by GPS_WAY, past two 45 degree lips."""
    x, y, z = L.GPS_POS
    w, length, h = G.GPS
    a, top = w / 2 + SHELF_FIT, L.Z_POD - 1.0
    rear = y - length / 2 - SHELF_FIT
    front = y + length / 2 + SHELF_FIT
    up, lean = SHELF_STOPS
    out = None
    for s in (1, -1):
        lip = [
            (a, z + 0.0),
            (a - SHELF_LIP, z - SHELF_LIP),
            (a - SHELF_LIP, z - SHELF_LIP - 0.2),
            (a + 0.1, z - 2 * SHELF_LIP - 0.3),
        ]
        side = [(a + SHELF_WALL, top), (a, top), *lip, (a + SHELF_WALL, z - 2 * SHELF_LIP - 0.3)]
        wall = _across(SHELF_Y[1], SHELF_Y[0], [(x + s * p, q) for p, q in side])
        out = wall if out is None else out + wall
        x0, x1 = sorted((x + s * (a - 2.0), x + s * (a + SHELF_WALL)))
        behind_it = box(x0, rear - 4.0, z - 1.0, x1, rear, top)
        out = out + (behind_it - _across_yz([(rear, z + up), (rear - lean, z - 1.0), (rear + 1.0, z - 1.0)], 80.0))
        x0, x1 = sorted((x + s * 4.0, x + s * 8.0))
        x2 = (x0 + x1) / 2
        out = out + box(x2 - 0.6, y - 6.0, z + h + SHELF_FIT, x2 + 0.6, y + 6.0, top)  # over it
    out = out + box(x - 5.0, front, z + up, x + 5.0, front + 1.0, top)  # ahead of it: a pad on the XT60's well
    relief = box(x - a, rear, z, x + a, front, z + h + SHELF_FIT)
    well = L.XT60_Y - G.XT60[1] / 2 - WELL  # up to there the antennas' tubes give way to its front edge
    dip = [(front, z + up), (well, z + up - 1.0), (well, z - 8.0), (front - 3.0, z - 8.0), (front - 3.0, z + up)]
    beside = box(x - a, front - 3.0, z - 8.0, x + a, well + 0.3, z)
    beside = beside - box(x - a + 2.0, front - 4.0, z - 9.0, x + a - 2.0, well + 1.0, z + 1.0)  # the well stays whole
    return out, relief + [_across_yz(dip, 2 * a), beside]


def _sma_boss() -> Part:
    """Round the video antenna's socket. Printed roof down it grows out of the tail wall at 45 degrees, from just
    below the GPS, and it closes the tail behind the whole of the nut's seat."""
    d = P.sma_dir()
    s0, s1 = L.SMA_WALL
    _x, y, z = L.SMA_SEAT
    up = (d[2], -d[1])  # square to the axis, in (y, z): forward and up
    at = lambda s, r: (y + d[1] * s + up[0] * r, z + d[2] * s + up[1] * r)  # noqa: E731
    fill = _across_yz([at(s0, 0.0), at(s0, 16.0), at(s1 + 11.0, 16.0), at(s1 + 11.0, 0.0)], SMA_BOSS)
    ey, ez = at(s0, (G.SMA_NUT[0] + SMA_IN) / 2 + 0.2)
    ez += SMA_OVER
    above = _across_yz([(ey + 20.0, ez - 20.0), (ey + 20.0, ez + 40.0), (ey - 40.0, ez + 40.0)], 60.0)
    return G.along(L.SMA_SEAT, d, s0, s1 + 3.0, SMA_BOSS) + fill - above


def _across_yz(points, width: float) -> Part:
    """A profile in (y, z), `width` across the frame."""
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(side * Polygon(*points, align=None), amount=width / 2, both=True)


def _receiver_pad() -> Part:
    """A flat for the receiver's tape on the inside of the flank."""
    x, y, z = L.RX_POS
    t, length, h = L.RX_SIZE
    pad = box(t / 2, -length / 2 - 0.5, z - 0.5, t / 2 + 4.0, length / 2 + 0.5, z + h + 0.5)
    return Pos(x, y, 0) * Rot(0, 0, L.RX_TURN) * pad


def _stations() -> list[float]:
    start = L.FLOOR_Y[0] - 2.0
    tip = [Y_END + d for d in TIP_AT]
    return [*tip, *BODY._stations(tip[-1], start - 1.5, 1.5)[1:], *BODY._stations(start, Y_FRONT, STEP)]


def _root_rooms(gap: float = 0.45) -> list[Part]:
    """The canopy's two rear roots, `gap` larger."""
    w = BODY._root_side(0.0) + gap
    return [Rot(0, 0, C.axis(q)) * box(20.0, -w, -5.0, 90.0, w, L.Z_ROOF + B.FIT) for q in ("rear_right", "rear_left")]


def _outlet(x: float, w: float, z0: float, z1: float) -> Part:
    plane = Plane(origin=(x, -88.0, (z0 + z1) / 2), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * RectangleRounded(w, z1 - z0, w / 2 - 0.01), amount=22.0)


def _seat() -> Part:
    """The flat round the video antenna's nut, open to the outside."""
    return G.along(L.SMA_SEAT, P.sma_dir(), L.SMA_WALL[1], 20.0, SMA_FACE)


@lru_cache(maxsize=1)
def outside() -> Part:
    """The pod as a full block, with the seat for the antenna's nut cut into it."""
    return _loft(_stations()) + _cheeks() - [behind(), *corners(), *_root_rooms(), _seat()]


def openings() -> list[Part]:
    """Every opening the pod is meant to have: the XT60's mouth, the antennas' bores, the outlets, the gap round the
    canopy's rear roots; and below it the VTX's inlet and the two screws' holes in the floor plate."""
    d = P.sma_dir()
    xs, w, z0, z1 = OUTLETS
    (_x, y0), (_x, y1), inlet = L.FLOOR_SLOTS[0]
    round_roots = [room - inner for room, inner in zip(_root_rooms(), _root_rooms(0.0), strict=True)]
    return [
        _well()[1],
        G.along(L.SMA_SEAT, d, L.SMA_WALL[0], 20.0, SMA_BORE),
        *(antenna_way(i, 0.0, 20.0, G.ANTENNA_D) for i in range(2)),
        *(_outlet(x, w, z0, z1) for x in xs),
        *round_roots,
        prism(slot((0.0, y0), (0.0, y1), inlet), -5.0, L.Z_ARM),
        *(cyl(x, y, -5.0, L.Z_ARM, C.D_M3) for x, y in L.POD_SCREWS),
    ]


@lru_cache(maxsize=1)
def pod() -> Part:
    ys = _stations()
    outer = _loft(ys)
    lining = _loft([Y_LINING, *(y for y in ys if Y_LINING + 0.5 < y < Y_FRONT - 0.5), Y_FRONT + 1.0], WALL, -1.0)
    lining = lining - [behind(TAIL_WALL), *corners(TAIL_WALL)]
    out = outer - lining
    inside = _loft(ys, 0.4)
    # the pack's rear stop, the cheeks over the canopy's edge, and what it carries. All of it goes on in one step, and
    # all that is cut out is cut in one: the kernel looks at the whole pod every time
    walls, well = _well()
    shelf, relief = _shelf()
    d = P.sma_dir()
    s0, s1 = L.SMA_WALL
    out = out + [
        outer & box(-40.0, Y_FRONT - FRONT_WALL, L.Z_ROOF - 1.6, 40.0, Y_FRONT, L.Z_POD),
        _cheeks(),
        walls,
        shelf & inside,
        _receiver_pad() & inside,
        _sma_boss() & outer,
        *(antenna_way(i, TUBE[1], TUBE[2], TUBE[0]) & outer for i in range(2)),
    ]
    out = out - [relief, well, behind(), *corners()]
    # the nut's seat stands proud of the raked tail, so that the nut bears all the way round. It reaches further in than
    # the seat is thick: where the flange's room cuts through the tail wall below, it closes that slit
    out = out + (G.along(L.SMA_SEAT, d, s0 - SMA_RIM, s1, SMA_FACE) & behind(TAIL_WALL / 2))
    cuts = [
        G.along(L.SMA_SEAT, d, s0 - 12.0, 20.0, SMA_BORE),
        _seat(),
        G.along(L.SMA_SEAT, d, s0 - 8.0, s0, G.SMA_NUT[0] + SMA_IN),
        *(antenna_way(i, TUBE[1] - 4.0, 20.0, G.ANTENNA_D) for i in range(2)),
    ]
    xs, w, z0, z1 = OUTLETS
    cuts += [_outlet(x, w, z0, z1) for x in xs]
    # round the canopy's rear roots and the carbon
    roots = _root_rooms()
    cuts += roots
    for plate in (C.floor(), C.clamp()):
        room = offset(plate.face, L.GAP, kind=Kind.ARC)
        cuts.append(prism(room, plate.z - L.GAP, plate.z + plate.thickness + L.GAP))
    out = out - cuts
    # on the carbon: the lip, ribs beside the plate, the bosses, and ledges over the VTX tray
    more = [_lip() - [behind(), *corners()]]
    for x, y in L.POD_SCREWS:
        boss, rib = B.column(x, y)
        more += [boss, (rib & inside) - roots]
    _reach, t0, t1 = B.TAB
    x0, h = LEDGE
    ribs = []
    for s in (1, -1):
        for y in SIDE_RIBS_Y:
            edge = C.half_width(y) - L.WALL - L.GAP
            rib = [(edge, 0.6), (edge, 3.0), (edge + 2.5, 5.5), (edge + 2.5, 0.0), (edge + 0.6, 0.0)]
            ribs.append(_across(y - 1.0, y + 1.0, [(s * x, z) for x, z in rib]) & outer)
        ledge = [(x0, B.TAB_TOP), (x0, B.TAB_TOP + 0.8), (x0 + 20.0, B.TAB_TOP + 20.8), (x0 + 20.0, B.TAB_TOP)]
        more.append(_across(t0, t1, [(s * x, z) for x, z in ledge]) & inside)
    out = BODY.add_ribs(out + more - B.bores(L.POD_SCREWS), ribs)
    out.label = "tail_pod"
    return out
