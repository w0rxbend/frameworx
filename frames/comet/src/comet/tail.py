"""Comet's tail pod: one print behind the pack that carries everything that listens or plugs in, printed roof down.

  Shape      the teardrop's other half. Its lower tier carries on the canopy's flank; its upper tier steps in at the
             canopy's roof line, and that step dies out by the end of the level roof round the XT60. From there the
             roof falls, the flanks close in and the underside rises, until the body is a round neck. A rocket nozzle
             grows out of the neck, raked up at 45 degrees: a tube at that angle prints without supports all round.
             Its rim ends as high as the level roof and is cut flat there, so that it stands on the bed beside it.
  Fixing     two M3 screws come up through the floor plate into its bosses. A lip hooks under the floor's tail edge.
             Its front wall is the pack's rear stop, and its two cheeks hold the canopy's rear edge down.
  Carries    the XT60, facing up behind the pack; the receiver, taped to the right flank; the receiver's two antennas,
             out of the falling roof; the video antenna, on a hub that six vanes hold in the nozzle's throat. The
             VTX's warm air leaves round that hub. The VTX lies below on the floor plate, in its own tray, under the
             pod's ribs and ledges. The pod has no place for a GPS.

This module is Comet's own: a sibling draws another pod on the same places. Millimetres, same datum as params."""

from functools import lru_cache
from math import cos, pi, radians, sin

import numpy as np
from build123d import Kind, Part, Plane, Polygon, Pos, Rot, Solid, Vector, Wire, extrude, offset

from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .shapes import box, cyl, poly, prism, slot

WALL = 1.4
TIER = 0.8  # the upper tier steps in by this much at the canopy's roof line
TIER_END = (-52.0, -71.0)  # the step dies out into the flank between these two
FADE = (-50.0, -71.0)  # the canopy's rounded shoulder runs on up to here, and has died out into the flank there
RUNOUT = 0.08  # so much of both stays: a step without any height gives the mesh triangles without any area
STEP = 1.5  # between the loft's sections along the fade: the two edges of its shadow line must not wander
ROUND = 0.3  # its roof edge, against the canopy's: small, so that the front wall holds the pack over its whole width
Y_FRONT = L.Y_SPLIT - L.Y_SEAM

# ---- the tail: sections that turn from upright, at the end of the level roof, to square to the nozzle ---------------
Y_FALL = -71.0  # behind the XT60's pocket the roof falls from here on, at 45 degrees or steeper: that prints roof down
NECK_S = -4.0  # the neck's middle, from the video antenna's seat along the nozzle's axis
NECK_R = 13.0
TOP_WAY = ((-71.0, 52.5), (-75.0, 48.5), (-80.6, 42.8))  # the roof's way to the neck: a Bezier curve's start
LOW_WAY = ((-90.4, -2.0), (-92.4, -1.0), (-97.3, 17.1))  # the underside's way up to it
TAIL = (  # one section a line: how far its upper end has come on the roof's way; where its lower end is, y under the
    # floor plate or how far on the underside's way
    (0.10, -74.6),
    (0.21, -78.6),
    (0.32, -82.6),
    (0.43, -86.6),
    (0.54, -90.4),
    (0.60, 0.10),
    (0.66, 0.20),
    (0.72, 0.31),
    (0.775, 0.43),
    (0.83, 0.55),
    (0.875, 0.67),
    (0.92, 0.78),
    (0.96, 0.89),
    (1.00, 1.00),
)
UPRIGHT = 5  # so many of them stand under the lip: their lower corners stay square, beside the floor plate
BELL = (  # the nozzle: distance from the neck, outside radius
    (2.0, 13.07),
    (4.5, 13.26),
    (7.5, 13.55),
    (10.5, 13.92),
    (13.5, 14.4),
    (16.4, 15.0),
    (16.9, 15.0),
    (17.4, 14.6),
)
BORE = ((-3.0, 11.6), (2.0, 11.6), (6.0, 11.85), (17.5, 12.8))  # inside it: distance, radius. Wider prints badly
HUB_D = 13.4  # what carries the video antenna's socket: as thick as the socket's thread wants
VANES, VANE = 6, 1.6  # how many hold it, and their thickness
GILLS = ((-5.6, 0.0, 5.6), 3.4, 4.0, 14.0)  # slots in the underside behind the VTX: centres, width, from z, to z
AIR = 0.2  # mm from the middle that a lining's points keep
BOTTOM, FLANK, TOP = 3, 6, 3  # the runs of a section that are divided, and into how many

# ---- in front: the pack and the canopy -----------------------------------------------------------------------------
FRONT_WALL = 2.2
CHEEK = (23.3, 3.6)  # they carry the upper tier's edge forward: inner face beside the pack, reach

# ---- below: the floor plate and the VTX tray -----------------------------------------------------------------------
LIP_FRONT = -77.0  # the lip under the floor plate's tail end runs from here to the tail, and
LIP_RUN = (-53.0, -72.0)  # its outside grows out of the flank's lower edge between these two
LIP_Z, LIP_ROUND = -2.0, 0.6  # its underside, and the chamfer along it
LIP_IN = 2.5  # from the pod's outside to the lip's inner edge: 0.5 mm of it is under the plate
LIP_UNDER = 0.75  # behind, it reaches this far under the plate
SIDE_RIBS_Y = (-66.0, -79.0)  # beside the floor plate
LEDGE = (16.0, 5.0)  # over the VTX tray's rear tabs: from this x outward, height
RIB_AFT = (8.5, -13.5)  # the bosses' second rib, in plan: the rear arm's root cuts the one that runs straight out

# ---- what it carries -----------------------------------------------------------------------------------------------
WELL = 1.6  # wall round the XT60
WELL_LEDGE = 1.6  # it stands on this
LEAD_HOLE = 13.2  # below it
SMA_BORE = G.SMA_D + 0.25
TUBE = (7.0, -4.5, 11.0)  # round a receiver antenna: diameter, from, to


def _smooth(y: float, near: float, far: float) -> float:
    """1 as far back as `near`, nearly 0 from `far` on: it leaves and arrives without a corner."""
    k = max(0.0, min(1.0, (y - far) / (near - far)))
    return max(RUNOUT, k * k * (3.0 - 2.0 * k))


def _fade(y: float) -> float:
    """It narrows in a nearly straight line, so that both edges of the shadow line run straight to where they meet."""
    return max(RUNOUT, min(1.0, (y - FADE[1]) / (FADE[0] - FADE[1])) ** 1.15) if y > FADE[1] else RUNOUT


def _tier(y: float) -> float:
    return TIER * _smooth(y, *TIER_END)


def _upper(y: float) -> float:
    """Half the upper tier's width at y."""
    return C.half_width(y) - BODY.EDGE[0] * _fade(y) - _tier(y)


def _edge(half: float, top: float, k: float) -> list:
    w, h, p = BODY.EDGE
    return BODY.edge(half, top, w * k, h * k, p)


# ---- the outside, as rings of points -------------------------------------------------------------------------------
def _between(a, b, n: int) -> list:
    """The points that divide a run into n, without its ends."""
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n)]


def _profile(y: float) -> list[tuple[float, float]]:
    """The right half of the upright section at y, from the middle of its underside to the middle of its roof."""
    half = C.half_width(y)
    t = max(0.0, min(1.0, (LIP_RUN[0] - y) / (LIP_RUN[0] - LIP_RUN[1])))
    t = t * t * (3.0 - 2.0 * t)  # it comes down beside the floor plate without a corner at either end
    low, cut = LIP_Z * t, BODY.FOOT + (LIP_ROUND - BODY.FOOT) * t
    foot, flank = (half - cut, low), (half, low + cut)
    shoulder = _edge(half, L.Z_ROOF, _fade(y))
    edge = _edge(_upper(y), L.Z_POD, ROUND)
    ring = [(0.0, low), *_between((0.0, low), foot, BOTTOM), foot, flank]
    ring += [*_between(flank, shoulder[0], FLANK), *shoulder, (_upper(y), L.Z_ROOF + _tier(y)), *edge]
    return [*ring, *_between(edge[-1], (0.0, L.Z_POD), TOP), (0.0, L.Z_POD)]


def _way(points, t: float) -> np.ndarray:
    a, b, c, d = np.array(points)
    s = 1.0 - t
    return s**3 * a + 3 * s * s * t * b + 3 * s * t * t * c + t**3 * d


def _rake() -> tuple[np.ndarray, np.ndarray]:
    """(along the nozzle, across it) in (y, z): out of the tail and up, forward and up."""
    _x, y, z = P.sma_dir()
    return np.array([y, z]), np.array([z, -y])


@lru_cache(maxsize=1)
def _rings() -> np.ndarray:
    """The outside of the pod from its front face to the nozzle's lip: rings of points (x, y, z), right half only."""
    front = [np.array([(x, y, z) for x, z in _profile(y)]) for y in reversed(BODY._stations(Y_FALL, Y_FRONT, STEP))]
    _axis, up = _rake()
    neck = _on_axis(NECK_S)
    x, z = np.array(_profile(Y_FALL)).T
    across, high = x / C.half_width(Y_FALL), (z - z[0]) / (z[-1] - z[0])  # the last upright section, in a unit square
    # what RUNOUT has left of the step ends in the first of these sections: along the falling roof it would fold up
    step = int(np.argmax(z > L.Z_ROOF + _tier(Y_FALL) + 0.01))  # the first point over it
    across[BOTTOM + 1 : step] = 1.0
    across[step:] /= across[step]
    angle = np.arctan2(2.0 * high - 1.0, across)
    even = np.linspace(-pi / 2, pi / 2, len(x))
    tops, lows = [*TOP_WAY, neck + NECK_R * up], [*LOW_WAY, neck - NECK_R * up]
    rise = lambda t: float(t * t * (3.0 - 2.0 * t))  # noqa: E731
    tail = []
    for i, (s, low) in enumerate(TAIL, 1):
        a = _way(lows, low) if low >= 0.0 else np.array([low, LIP_Z])
        b = _way(tops, s)
        round_top, round_low = rise(i / len(TAIL)), rise(max(0.0, (i - UPRIGHT) / (len(TAIL) - UPRIGHT)))
        v = np.clip((high - 0.1) / 0.8, 0.0, 1.0)
        k = round_low + (round_top - round_low) * v * v * (3.0 - 2.0 * v)  # 0 square, 1 round
        turn = angle + k * (even - angle)
        h = (1.0 - k) * high + k * (np.sin(turn) + 1.0) / 2.0
        at = a + (b - a) * h[:, None]
        square = across * np.array([C.half_width(y) for y in at[:, 0]])
        wide = (1.0 - round_low) * C.half_width((a[0] + b[0]) / 2.0) + round_low * NECK_R
        tail.append(np.column_stack([(1.0 - k) * square + k * wide * np.cos(turn), at]))
    bell = [_circle(s, r, even) for s, r in BELL]
    return np.array([*front, *tail, *bell])


def _on_axis(s: float) -> np.ndarray:
    """(y, z), s mm out from the video antenna's seat."""
    return np.array(L.SMA_SEAT[1:]) + s * _rake()[0]


def _circle(s: float, r: float, angles) -> np.ndarray:
    _axis, up = _rake()
    at = _on_axis(NECK_S + s) + r * np.sin(angles)[:, None] * up
    return np.column_stack([r * np.cos(angles), at])


def _inset(rings: np.ndarray, wall: float) -> np.ndarray:
    """The rings moved in by `wall`, each in its own plane, so that the skin between is `wall` thick."""
    out = []
    flip = np.array([-1.0, 1.0, 1.0])
    for k, ring in enumerate(rings):
        high = ring[-1] - ring[0]
        high = high / np.linalg.norm(high)  # up along the ring's plane
        whole = np.vstack([ring[1] * flip, ring, ring[-2] * flip])
        run = np.diff(whole, axis=0)
        run = run / np.linalg.norm(run, axis=1)[:, None]
        side = np.column_stack([run @ high, -run[:, :1] * high[1:]])  # square to each run, in the ring's plane: outward
        a, b = side[:-1], side[1:]
        both = a + b
        move = both / (1.0 + (a * b).sum(axis=1))[:, None]  # so that both runs move by one
        # the ring lies askew to the skin where the body closes in: there it has to move further, by its steeper side
        lean = np.ones(len(ring))
        for near in (rings[i] for i in (k - 1, k + 1) if 0 <= i < len(rings)):
            skin = np.cross(run[:-1] + run[1:], near - ring)
            cosine = np.abs((skin * both).sum(axis=1)) / np.linalg.norm(skin, axis=1) / np.linalg.norm(both, axis=1)
            lean = np.minimum(lean, cosine)
        inner = ring - wall * move / np.maximum(lean, 0.3)[:, None]
        x, h = np.maximum(inner[:, 0], AIR), (inner - ring[0]) @ high
        x[0] = x[-1] = 0.0
        # where the skin's round is tighter than its wall the points would pass each other: floor and roof rule
        middle = BOTTOM + 1 + FLANK // 2
        for i in range(1, middle + 1):
            h[i] = max(h[i], h[i - 1] + AIR / 8)
        for i in range(len(h) - 2, middle, -1):
            h[i] = min(h[i], h[i + 1] - AIR / 8)
        out.append(np.column_stack([x, (ring[0] + h[:, None] * high)[:, 1:]]))
    return np.array(out)


def _solid(rings) -> Solid:
    wires = []
    for ring in rings:
        left = ring[-2:0:-1] * np.array([-1.0, 1.0, 1.0])
        wires.append(Wire.make_polygon([Vector(*map(float, p)) for p in (*ring, *left)], close=True))
    return Solid.loft(wires, ruled=True)


@lru_cache(maxsize=1)
def _skin() -> Part:
    """The pod as a full block. The nozzle's rim is cut flat in the plane of the level roof: printed roof down it
    stands on the bed there, and nothing of it starts in mid-air."""
    return Part() + _solid(_rings()) - box(-20.0, -115.0, L.Z_POD, 20.0, Y_FALL - 6.0, L.Z_POD + 10.0)


def _bore(ahead: float = 0.0) -> Solid:
    """The nozzle's inside, from the neck out; it starts `ahead` further in."""
    even = np.linspace(-pi / 2, pi / 2, _rings().shape[1])
    (s0, r0), *more = BORE
    return _solid([_circle(s, r, even) for s, r in ((s0 - ahead, r0), *more)])


def _lining(wall: float) -> Solid:
    """The body's inside, `wall` from its outside, up to the neck."""
    n = len(_rings()) - len(BELL)
    rings = _inset(_rings(), wall)[:n]
    return _solid([rings[0] + np.array([0.0, 1.0, 0.0]), *rings])


def antenna_way(i: int, s0: float, s1: float, d: float) -> Part:
    at, v = L.RX_ANTENNAS[i]
    n = sum(c * c for c in v) ** 0.5
    return G.along(at, tuple(c / n for c in v), s0, s1, d)


def _across(y0: float, y1: float, points) -> Part:
    """A profile in (x, z) between two y."""
    area = sum(a * d - b * c for (a, b), (c, d) in zip(points, [*points[1:], points[0]], strict=True))
    plane = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * Polygon(*(points if area > 0 else points[::-1]), align=None), amount=y1 - y0)


def _cheeks() -> Part:
    """They cup the pack's corners, and hold the canopy's rear edge down."""
    x0, reach = CHEEK
    edge = _edge(_upper(Y_FRONT), L.Z_POD, ROUND)
    low = L.Z_ROOF + B.FIT
    ring = [(x0, low), (edge[0][0], low), *edge, (x0, edge[-1][1])]
    y0, y1 = Y_FRONT - 0.5, Y_FRONT + reach
    out = _across(y0, y1, ring) + _across(y0, y1, [(-x, z) for x, z in ring])
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))  # printed roof down they start at 45 degrees
    top = [(Y_FRONT, L.Z_POD), (y1 + 1.0, L.Z_POD - reach - 1.0), (y1 + 1.0, L.Z_POD + 1.0), (Y_FRONT, L.Z_POD + 1.0)]
    return out - extrude(side * Polygon(*top, align=None), amount=60.0, both=True)


def _way_in():
    """The opening within the lip, in plan: the way in for the floor plate and the VTX."""
    rear = L.FLOOR_Y[0] + LIP_UNDER
    ys = [rear + (LIP_FRONT - rear) * i / 4 for i in range(5)]
    ahead = [LIP_FRONT + (Y_FRONT + 1.0 - LIP_FRONT) * i / 12 for i in range(13)]
    side = [(C.half_width(y) - LIP_IN, y) for y in ys] + [(C.half_width(y) - WALL, y) for y in ahead]
    return poly(side + [(-x, y) for x, y in reversed(side)])


def _hatch() -> list[Part]:
    """What is open below. At the tail end the lip stays, FIT below the plate's edges on both sides and behind."""
    plate = offset(C.floor_outline(), L.GAP, kind=Kind.ARC)
    return [prism(_way_in(), -5.0, 3.0), prism(plate, -B.FIT, L.Z_ARM + L.GAP)]


def _heel() -> Part:
    """Behind the floor plate the lip grows out of the tail at 45 degrees."""
    y, w = L.FLOOR_Y[0] - L.GAP, C.half_width(L.FLOOR_Y[0]) - 0.4
    wedge = [(y, -1.0), (y, L.GAP), (y - 8.0, L.GAP + 8.0), (y - 8.0, -1.0)]
    return _across_yz(wedge, 2 * w)


def _well() -> tuple[Part, Part]:
    """(walls, hole) of the XT60's pocket: open at the roof, a ledge under the socket, the leads' way out below."""
    w, d, h = G.XT60
    y, top, low = L.XT60_Y, L.Z_POD, L.Z_POD - G.XT60[2]
    walls = box(-w / 2 - WELL, y - d / 2 - WELL, low - WELL_LEDGE, w / 2 + WELL, y + d / 2 + WELL, top - 0.2)
    hole = box(-w / 2, y - d / 2, low, w / 2, y + d / 2, top + 2.0)
    return walls, hole + box(-LEAD_HOLE / 2, y - d / 2, low - 5.0, LEAD_HOLE / 2, y + d / 2, top)


def _across_yz(points, width: float) -> Part:
    """A profile in (y, z), `width` across the frame."""
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(side * Polygon(*points, align=None), amount=width / 2, both=True)


def _hub() -> Part:
    """The video antenna's socket stands on this, on the nozzle's axis. Printed roof down it starts from the vane at
    the top, which widens into it at 45 degrees; the others are short bridges."""
    s0, s1 = L.SMA_WALL
    axis, _up = _rake()
    face = Plane(origin=(0.0, *map(float, _on_axis(s0))), x_dir=(1, 0, 0), z_dir=(0.0, *map(float, axis)))
    k = 1.0 if face.y_dir.Z > 0 else -1.0  # its own y runs up the face
    r = HUB_D / 2
    rim = [(r * cos(radians(a)), r * sin(radians(a))) for a in range(135, 406, 9)]  # round, with a point at the top
    shape = poly([*rim, (0.0, r * 2**0.5)])
    reach = (BORE[1][1] + NECK_R) / 2
    for i in range(VANES):
        a = pi / 2 + 2 * pi * i / VANES
        dx, dy = cos(a), sin(a)
        n = (-dy * VANE / 2, dx * VANE / 2)
        corners = ((r - 2.0, 1), (reach, 1), (reach, -1), (r - 2.0, -1))
        ends = [(q * dx + e * n[0], q * dy + e * n[1]) for q, e in corners]
        shape = shape + poly(ends)
    shape = shape if k > 0 else shape.mirror(Plane.XZ)
    return extrude(face * shape, amount=s1 - s0)


def _receiver_pad() -> Part:
    """A flat for the receiver's tape on the inside of the flank."""
    x, y, z = L.RX_POS
    t, length, h = L.RX_SIZE
    pad = box(t / 2, -length / 2 - 0.5, z - 0.5, t / 2 + 4.0, length / 2 + 0.5, z + h + 0.5)
    return Pos(x, y, 0) * Rot(0, 0, L.RX_TURN) * pad


def _root_rooms(gap: float = 0.45, top: float = L.Z_ROOF + B.FIT) -> list[Part]:
    """The canopy's two rear roots, `gap` larger."""
    w = BODY._root_side(0.0) + gap
    return [Rot(0, 0, C.axis(q)) * box(20.0, -w, -5.0, 90.0, w, top) for q in ("rear_right", "rear_left")]


@lru_cache(maxsize=1)
def outside() -> Part:
    """The pod as a full block, the nozzle filled up to its lip. Within the lip the floor plate is its underside."""
    return _skin() + _cheeks() - [*_root_rooms(), extrude(_way_in(), amount=5.0).translate((0.0, 0.0, -5.0))]


def _gills() -> list[Part]:
    xs, w, z0, z1 = GILLS
    side = Plane(origin=(0.0, -86.0, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return [extrude(side * slot((x, z0 + w / 2), (x, z1 - w / 2), w), amount=30.0) for x in xs]


def openings() -> list[Part]:
    """Every opening the pod is meant to have: the XT60's mouth, the nozzle, the gills under it, the antennas' bores,
    the gap round the canopy's rear roots; and below it the VTX's inlet and the two screws' holes in the floor plate."""
    (_x, y0), (_x, y1), inlet = L.FLOOR_SLOTS[0]
    high = L.Z_ROOF + TIER + 0.1  # over the roots the lower tier is cut away as far as the shadow line goes
    round_roots = [room - inner for room, inner in zip(_root_rooms(0.45, high), _root_rooms(0.0, high), strict=True)]
    return [
        _well()[1],
        Part() + _bore(),
        *_gills(),
        *(antenna_way(i, 0.0, 20.0, G.ANTENNA_D) for i in range(2)),
        *round_roots,
        prism(slot((0.0, y0), (0.0, y1), inlet), -5.0, L.Z_ARM),
        *(cyl(x, y, -5.0, L.Z_ARM, C.D_M3) for x, y in L.POD_SCREWS),
    ]


@lru_cache(maxsize=1)
def pod() -> Part:
    outer, inside = _skin(), _lining(0.4)
    out = outer - [_lining(WALL), _bore()]
    # the pack's rear stop, the cheeks over the canopy's edge, and what it carries. All of it goes on in one step, and
    # all that is cut out is cut in one: the kernel looks at the whole pod every time
    walls, well = _well()
    out = out + [
        outer & box(-40.0, Y_FRONT - FRONT_WALL, L.Z_ROOF - 1.6, 40.0, Y_FRONT, 60.0),
        _cheeks(),
        walls,
        _receiver_pad() & inside,
        _heel() & inside,
        outer & box(-40.0, -96.0, LIP_Z - 1.0, 40.0, LIP_FRONT, 0.0),  # the lip, up to the floor plate
        _hub(),
        *(antenna_way(i, TUBE[1], TUBE[2], TUBE[0]) & outer for i in range(2)),
    ]
    roots = _root_rooms()
    cuts = [
        well,
        *_hatch(),
        *_gills(),
        G.along(L.SMA_SEAT, P.sma_dir(), L.SMA_WALL[0] - 12.0, 20.0, SMA_BORE),
        *(antenna_way(i, TUBE[1] - 4.0, 20.0, G.ANTENNA_D) for i in range(2)),
        *roots,
    ]
    # over the roots nothing is left of the lower tier but a feather's edge
    ys = [Y_FRONT + 6.0, *reversed(BODY._stations(Y_FRONT - 24.0, Y_FRONT, 2.0))]
    upper = [(_upper(y), y) for y in ys]
    upper = prism(poly([*upper, *((-x, y) for x, y in reversed(upper))]), 0.0, 60.0)
    cuts += [room.translate((0.0, 0.0, TIER - B.FIT + 0.01)) - upper for room in roots]
    clamp = C.clamp()
    room = offset(clamp.face, L.GAP, kind=Kind.ARC)
    cuts.append(prism(room, clamp.z - L.GAP, clamp.z + clamp.thickness + L.GAP))
    out = out - cuts
    # on the carbon: ribs beside the plate, the bosses, and ledges over the VTX tray
    more = []
    for x, y in L.POD_SCREWS:
        boss, rib = B.column(x, y)
        aft = B.column(x, y, (RIB_AFT[0] * (1 if x > 0 else -1), RIB_AFT[1]))[1]
        more += [boss, (rib & inside) - roots, (aft & inside) - roots]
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
