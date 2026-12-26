"""Badger's tail pod: one print behind the pack that carries everything that listens or plugs in, printed
roof down.

  Shape      its lower tier carries on the canopy's flank with its belt; its upper tier steps in at the canopy's roof
             line, so both lines run from the nose to the tail. The tail is as upright as the bumper in front, its
             underside rises like the bumper's, and its outlets repeat the grille. The roof runs on past the tail as
             a rally car's wing: a hood over the video antenna's socket, open below, on two gussets. It covers
             the socket from above, not from the sides: the gussets leave the tail above most of it. It is the tail's
             signature from the side.
  Fixing     two M3 screws come up through the floor plate into its bosses. A lip hooks under the floor's tail edge.
             Its front wall is the pack's rear stop, and its two cheeks hold the canopy's rear edge down.
  Carries    the XT60, facing up behind the pack; the GPS, snapped in flat under the roof; the receiver, taped to the
             right flank; the receiver's two antennas; the video antenna's socket in the tail. The VTX lies below it
             on the floor plate, in its own tray, under the pod's ribs and ledges.

This module is Badger's own: a sibling draws another pod on the same places. Millimetres, same datum as params."""

from functools import lru_cache

from build123d import Kind, Part, Plane, Polygon, Pos, Rot, Solid, Vector, Wire, extrude, mirror, offset

from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .shapes import box, cyl, poly, prism, slot

WALL = 1.4
TIER = 0.8  # the upper tier steps in by this much at the canopy's roof line
TIER_END = (-70.0, -91.0)  # the step dies out into the flank between these two, ahead of the tail's cut corners
FADE = (-50.0, -86.0)  # the canopy's rounded shoulder runs on up to here, and has died out into the flank there
STEP = 1.5  # between the loft's sections along the fade: the two edges of its shadow line must not wander
CORNER = 3.2  # the tail's upright edges are cut off by this much
TAIL_EDGE = 1.3  # and the hood's upper edge by this much
ROUND = 0.3  # its roof edge, against the canopy's: small, so that both antenna bores lie in the flat of the roof
Y_FRONT = L.Y_SPLIT - L.Y_SEAM
TAIL = (-97.0, 5.8)  # the tail plane's y, and the height where it turns in under the tail at 45 degrees
Y_END = -98.0
TAIL_WALL = 1.5
HOOD = (-110.0, 36.8, 49.8)  # the hood's end, where its gussets leave the tail, and the lower edge of its end
HOOD_WALL = (1.6, 1.6, 1.6)  # its gussets, its roof, its end
HOOD_TAPER = 0.2  # it narrows by this much a side per mm, as the body does ahead of it

# ---- in front: the pack and the canopy -----------------------------------------------------------------------------
FRONT_WALL = 2.0
CHEEK = (23.3, 3.6)  # they carry the upper tier's edge forward: inner face beside the pack, reach

# ---- below: the floor plate and the VTX tray -----------------------------------------------------------------------
LIP_FRONT = -77.0  # the lip under the floor plate's tail end runs from here to the tail, and
LIP_RUN = -62.0  # its outside runs out into the flank's lower edge up to here
LIP_Z, LIP_ROUND = -2.0, 0.6  # its underside, and the chamfer along it
LIP_IN = 2.5  # from the pod's outside to the lip's inner edge: 0.5 mm of it is under the plate
LIP_UNDER = 0.75  # behind, it reaches this far under the plate
SIDE_RIBS_Y = (-66.0, -79.0)  # beside the floor plate
LEDGE = (16.0, 5.0)  # over the VTX tray's rear tabs: from this x outward, height

# ---- what it carries -----------------------------------------------------------------------------------------------
WELL = 1.2  # wall round the XT60
WELL_WINDOW = (5.0, 2.0, 12.0)  # through its two short sides, for the glue: width, from, to, over its ledge. It
# ends in a point, so that it prints
WELL_LEDGE = 1.6  # it stands on this
LEAD_HOLE = 13.2  # below it
SHELF_WALL = 1.2  # beside the GPS
SHELF_FIT = 0.1
SHELF_LIP = 0.5  # under its edges
SHELF_ROOF = 1.2  # over the GPS, between the pads that press on it
SHELF_Y = (-73.0, -95.4)
SMA_BOSS = 16.0
SMA_BORE = G.SMA_D + 0.25
SMA_FACE = 13.0  # round the nut, from its seat outward: room for a thin 8 mm socket, 12 mm outside
SMA_IN = 1.0  # round the flange inside
SMA_RIM = 2.0  # and this much of a rim stands round the flange on the lower side
SMA_OVER = 2.4  # the boss runs on over that flange by this much: it closes the wall behind the upper edge of SMA_FACE
TUBE = (7.0, -4.5, 11.0)  # round a receiver antenna: diameter, from, to
OUTLETS = ((-11.2, -5.6, 0.0, 5.6, 11.2), 3.8, 7.5, 24.0)  # centres, width, from z, to z


def _smooth(y: float, near: float, far: float) -> float:
    """1 as far back as `near`, near 0 from `far` on: it leaves and arrives without a corner."""
    k = max(0.0, min(1.0, (y - far) / (near - far)))
    return max(0.02, k * k * (3.0 - 2.0 * k))


def _fade(y: float) -> float:
    return _smooth(y, *FADE)


def _tier(y: float) -> float:
    return TIER * _smooth(y, *TIER_END)


def _half(y: float) -> float:
    """Half the body's width, and behind the outline's last point the hood's."""
    end = L.HALF[0][0]
    return C.half_width(max(y, end)) - HOOD_TAPER * max(0.0, end - y)


def _upper(y: float) -> float:
    """Half the upper tier's width at y."""
    return _half(y) - BODY.BELT[1] - BODY.EDGE[0] * _fade(y) - _tier(y)


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    low, top = BODY.flank(_half(y), foot, inset), L.Z_POD - 1.1 * inset
    shoulder = BODY._edge(low[-1][0], L.Z_ROOF - 1.1 * inset, _fade(y))
    base = _upper(y) - inset
    step = [(base, L.Z_ROOF + _tier(y) - inset)]
    right = [*low, *shoulder, *step, *BODY._edge(base, top, ROUND), (0.0, top)]
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _loft(ys, inset: float = 0.0, foot: float = 0.0) -> Solid:
    return Solid.loft([_section(y, inset, foot) for y in ys], ruled=True)


def behind(ahead: float = 0.0, hood: bool = False) -> Part:
    """Everything aft of the tail and under its rising end, or of both moved `ahead` square to themselves; with
    `hood` the room above the gussets' lower edge is left standing as far back as the hood's end."""
    y, z = TAIL[0] + ahead, TAIL[1] + (2**0.5 - 1.0) * ahead
    end, low, high = HOOD
    aft = [(y, low), (end, high), (end, 80)] if hood else [(y, 80)]
    return _across_yz([(y + z + 10, -10), (y, z), *aft, (-160, 80), (-160, -10)], 240.0)


def corners(cut: float, hood: bool = False) -> list[Part]:
    """What is cut off the tail's two upright edges; with `hood` only below its gussets, and off the hood's own."""
    end, low, high = HOOD
    rise = (high - low) / (TAIL[0] - end)
    over = _across_yz([(TAIL[0] + 40.0, low - 40.0 * rise), (TAIL[0] + 40.0, 80.0), (-140.0, 80.0), (end, high)], 240.0)
    out = [_corner(s, cut, TAIL[0]) for s in (1, -1)]
    if hood:
        out = [part - over for part in out] + [_corner(s, cut, end) for s in (1, -1)]
    return out


def _corner(s: int, cut: float, y: float) -> Part:
    x = _half(y)
    ring = [(s * (x - cut - 20.0), y - 20.0), (s * (x + 20.0), y + cut + 20.0), (s * (x + 20.0), y - 20.0)]
    return prism(poly(ring), -10.0, 60.0)


def _hood_room() -> Part:
    """The hood's inside, open below: between its gussets, under its roof, from the tail to its end."""
    side, roof, back = HOOD_WALL
    y0, y1, c = TAIL[0], HOOD[0] + back, CORNER - 0.6 * side
    right = [(_upper(y0) - side, y0), (_upper(y1 + c) - side, y1 + c), (_upper(y1) - side - c, y1)]
    return prism(poly([*right, *((-x, y) for x, y in reversed(right))]), 0.0, L.Z_POD - roof)


def antenna_way(i: int, s0: float, s1: float, d: float) -> Part:
    at, v = L.RX_ANTENNAS[i]
    n = sum(c * c for c in v) ** 0.5
    return G.along(at, tuple(c / n for c in v), s0, s1, d)


def _across(y0: float, y1: float, points) -> Part:
    """A profile in (x, z) between two y."""
    area = sum(a * d - b * c for (a, b), (c, d) in zip(points, [*points[1:], points[0]], strict=True))
    plane = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * Polygon(*(points if area > 0 else points[::-1]), align=None), amount=y1 - y0)


def _outline(inset: float, y0: float, y1: float) -> list:
    """The body's plan between two y, `inset` inside its flanks."""
    ys = [y0 + (y1 - y0) * i / 4 for i in range(5)]
    side = [(C.half_width(y) - inset, y) for y in ys]
    return side + [(-x, y) for x, y in reversed(side)]


def _cheeks() -> Part:
    """They cup the pack's corners, and hold the canopy's rear edge down."""
    x0, reach = CHEEK
    edge = BODY._edge(_upper(Y_FRONT), L.Z_POD, ROUND)
    low = L.Z_ROOF + B.FIT
    ring = [(x0, low), (edge[0][0], low), *edge, (x0, edge[-1][1])]
    y0, y1 = Y_FRONT - 0.5, Y_FRONT + reach
    out = _across(y0, y1, ring) + _across(y0, y1, [(-x, z) for x, z in ring])
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))  # printed roof down they start at 45 degrees
    top = [(Y_FRONT, L.Z_POD), (y1 + 1.0, L.Z_POD - reach - 1.0), (y1 + 1.0, L.Z_POD + 1.0), (Y_FRONT, L.Z_POD + 1.0)]
    return out - extrude(side * Polygon(*top, align=None), amount=60.0, both=True)


def _lip() -> Part:
    """A band under the pod's tail end that hooks FIT below the floor plate's edges, on both sides and behind."""
    y1, z0 = LIP_FRONT, LIP_Z
    y0 = Y_END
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
    out = out + (extrude(side * Polygon(*wedge, align=None), amount=w, both=True) & _loft([y0, y], 0.4, -0.5))
    cut = [(y1 - 3.0, z0 - 1.0), (y1 + 3.0, z0 - 1.0), (y1 + 3.0, 2.0), (y1 + 0.0, 2.0)]
    out = out - extrude(side * Polygon(*cut, align=None), amount=60.0, both=True)
    for part in _lip_run():
        out = out + part
    return out


def _lip_run() -> list[Part]:
    """The lip's outside, from nothing at LIP_RUN to its full depth: beside the floor plate, never under it."""
    rings = []
    y0, y1 = LIP_FRONT - 3.5, LIP_RUN
    for i in range(9):
        y = y0 + (y1 - y0) * i / 8
        t = min(1.0, (LIP_RUN - y) / (LIP_RUN - LIP_FRONT))
        deep, cut = LIP_Z * t, BODY.FOOT + (LIP_ROUND - BODY.FOOT) * t
        x, z = C.half_width(y), BODY.FOOT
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
    wide, z0, z1 = WELL_WINDOW
    r, z0, z1 = wide / 2, low + z0, low + z1
    walls = walls - _across_yz([(y, z0), (y + r, z0 + r), (y + r, z1), (y - r, z1), (y - r, z0 + r)], 40.0)
    return walls, hole + box(-LEAD_HOLE / 2, y - d / 2, low - 5.0, LEAD_HOLE / 2, y + d / 2, top)


def _shelf() -> tuple[Part, Part]:
    """(walls, relief) of the GPS' place: it is pushed up from below past two 45 degree lips."""
    x, y, z = L.GPS_POS
    w, length, h = G.GPS
    a, top = w / 2 + SHELF_FIT, L.Z_POD - 1.0
    rear = y - length / 2 - SHELF_FIT
    front = y + length / 2 + SHELF_FIT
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
        out = out + box(x0, rear - 4.0, z - 1.0, x1, rear, top)  # behind it
        x0, x1 = sorted((x + s * 4.0, x + s * 8.0))
        out = out + box(x0, y - 6.0, z + h + SHELF_FIT, x1, y + 6.0, top)  # over it
    out = out + box(x - 5.0, front, z, x + 5.0, front + 1.0, top)  # ahead of it: a pad on the XT60's well
    relief = box(x - a, rear, z, x + a, front, z + h + SHELF_FIT)
    pads = [box(x + s * 6.0 - 2.0, y - 6.0, z, x + s * 6.0 + 2.0, y + 6.0, top + 1.0) for s in (1, -1)]
    relief = relief + (box(x - a, rear, z + h, x + a, front, L.Z_POD - SHELF_ROOF) - pads)
    return out, relief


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
    pad = box(t / 2, -length / 2 - 0.5, z + 3.5, t / 2 + 4.0, length / 2 + 0.5, z + h + 0.5)
    return Pos(x, y, 0) * Rot(0, 0, L.RX_TURN) * pad


def _stations() -> list[float]:
    return [HOOD[0] - 1.0, L.HALF[0][0], Y_END, -95.0, *BODY._stations(TIER_END[1] - 1.0, Y_FRONT, STEP)]


def _roof_edge() -> Part:
    """What is cut off the upper edge of the hood's end."""
    y, z = HOOD[0], L.Z_POD
    return _across_yz([(y + TAIL_EDGE + 1.0, z + 1.0), (y - 5.0, z + 1.0), (y - 5.0, z - TAIL_EDGE - 5.0)], 120.0)


def _root_rooms(gap: float = 0.45) -> list[Part]:
    """The canopy's two rear roots, `gap` larger."""
    w = BODY._root_side(0.0) + gap
    return [Rot(0, 0, C.axis(q)) * box(20.0, -w, -5.0, 90.0, w, L.Z_ROOF + B.FIT) for q in ("rear_right", "rear_left")]


def _seat() -> Part:
    """The flat round the video antenna's nut, open to the outside; it ends under the hood, short of the hood's end."""
    return G.along(L.SMA_SEAT, P.sma_dir(), L.SMA_WALL[1], 12.0, SMA_FACE)


@lru_cache(maxsize=1)
def outside() -> Part:
    """The pod as a full block, with the seat for the antenna's nut cut into it."""
    return (
        _loft(_stations())
        + _cheeks()
        - [
            behind(hood=True),
            _hood_room(),
            *corners(CORNER, hood=True),
            _roof_edge(),
            *_root_rooms(),
            _seat(),
        ]
    )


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
        *(box(x - w / 2, -110.0, z0, x + w / 2, -88.0, z1) for x in xs),
        *round_roots,
        prism(slot((0.0, y0), (0.0, y1), inlet), -5.0, L.Z_ARM),
        *(cyl(x, y, -5.0, L.Z_ARM, C.D_M3) for x, y in L.POD_SCREWS),
    ]


@lru_cache(maxsize=1)
def pod() -> Part:
    ys = _stations()
    outer = _loft(ys)
    lining = _loft([*ys, Y_FRONT + 1.0], WALL, -1.0) - [behind(TAIL_WALL), *corners(CORNER + 1.4142 * WALL)]
    out = outer - lining
    inside = _loft(ys, 0.4, -0.5)
    # the pack's rear stop, the cheeks over the canopy's edge, and what it carries. All of it goes on in one step, and
    # all that is cut out is cut in one: the kernel looks at the whole pod every time
    walls, well = _well()
    shelf, relief = _shelf()
    d = P.sma_dir()
    s0, s1 = L.SMA_WALL
    out = out + [
        outer & box(-40.0, Y_FRONT - FRONT_WALL, L.Z_ROOF - 1.6, 40.0, Y_FRONT, 60.0),
        _cheeks(),
        walls,
        shelf & inside,
        _receiver_pad() & inside,
        _sma_boss() & outer,
        *(antenna_way(i, TUBE[1], TUBE[2], TUBE[0]) & outer for i in range(2)),
    ]
    out = out - [relief, well, behind(hood=True), _hood_room(), *corners(CORNER, hood=True), _roof_edge()]
    # the nut's seat stands proud of the tail, under the hood, so that the nut bears all the way round. It reaches
    # further in than the seat is thick, where the flange's room leaves least of the tail wall below
    out = out + (G.along(L.SMA_SEAT, d, s0 - SMA_RIM, s1, SMA_FACE) & behind(TAIL_WALL / 2))
    cuts = [
        G.along(L.SMA_SEAT, d, s0 - 12.0, 20.0, SMA_BORE),
        _seat(),
        G.along(L.SMA_SEAT, d, s0 - 8.0, s0, G.SMA_NUT[0] + SMA_IN),
        *(antenna_way(i, TUBE[1] - 4.0, 20.0, G.ANTENNA_D) for i in range(2)),
    ]
    xs, w, z0, z1 = OUTLETS
    cuts += [box(x - w / 2, -110.0, z0, x + w / 2, -88.0, z1) for x in xs]
    # round the canopy's rear roots and the carbon
    roots = _root_rooms()
    cuts += roots
    # over the roots nothing is left of the lower tier but a feather's edge
    ys = [Y_FRONT + 6.0, *reversed(BODY._stations(Y_FRONT - 24.0, Y_FRONT, 2.0))]
    upper = [(_upper(y), y) for y in ys]
    upper = prism(poly([*upper, *((-x, y) for x, y in reversed(upper))]), 0.0, 60.0)
    cuts += [room.translate((0.0, 0.0, TIER - B.FIT + 0.01)) - upper for room in roots]
    for plate in (C.floor(), C.clamp()):
        room = offset(plate.face, L.GAP, kind=Kind.ARC)
        cuts.append(prism(room, plate.z - L.GAP, plate.z + plate.thickness + L.GAP))
    out = out - cuts
    # on the carbon: the lip, ribs beside the plate, the bosses, and ledges over the VTX tray
    more = [_lip() - [behind(), *corners(CORNER)]]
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
