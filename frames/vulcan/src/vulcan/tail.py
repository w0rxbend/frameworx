"""Vulcan's tail pod: one print behind the pack that carries everything that listens or plugs in, printed
roof down.

  Shape      its lower tier carries on the canopy's flank; its upper tier steps in at the canopy's roof line, so that
             line runs from the nose to the tail as one shadow. Two pylons run on past the tail under the roof's line,
             square beams as deep at their ends as at the tail, one on each side of the video antenna's socket: what
             falls on the tail lands on them first. A spanner on the antenna's own nut fits between them, and swings
             below them. Every edge has the same flat bevel.
  Fixing     two M3 screws come up through the floor plate into its bosses. A lip hooks under the floor's tail edge.
             Its front wall is the pack's rear stop, and its two cheeks hold the canopy's rear edge down.
  Carries    the XT60, facing up behind the pack; the GPS, snapped in flat under the roof; the receiver, taped to the
             right flank; the receiver's two antennas; the video antenna's socket between the pylons. The VTX lies
             below it on the floor plate, in its own tray, under the pod's ribs and ledges.

This module is Vulcan's own: a sibling draws another pod on the same places. Millimetres, same datum as params."""

from functools import lru_cache

from build123d import Part, Plane, Polygon, Pos, Rot, Solid, Vector, Wire, extrude, mirror

from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .shapes import box, cyl, poly, prism, slot

WALL = 1.4
TIER = 0.8  # the upper tier steps in by this much at the canopy's roof line
TIER_END = (-70.0, -87.4)  # the step dies out into the flank between these two: there the tail's straight part begins
FADE = (-50.0, -87.4)  # the canopy's bevel runs on, narrower and narrower, and has died out into the flank there
BEVEL = 3.0  # the 45 degree facet along the pod's own edges: beside the roof, round the pylons and down the tail
Y_FRONT = L.Y_SPLIT - L.Y_SEAM
RAKE = (-93.0, -6.0 / L.Z_POD)  # the tail plane: its y at z 0, and how far it leans back
KNEE = 36.0  # up to this height the tail plane goes all the way across; the pylons' undersides lie level at it
REACH = -118.0  # the pylons' ends
PYLON_IN = 10.5  # half the way between them. The video antenna stands there, with room for a spanner on its own nut
PYLON_CUT = 3.0  # the lower corner of their ends, cut off at 45 degrees
TAIL_EDGE = 1.5  # what is cut off the roof's edge between them
Y_END = -118.5
TAIL_WALL = 1.5

# ---- in front: the pack and the canopy -----------------------------------------------------------------------------
FRONT_WALL = 2.2
CHEEK = (23.3, 3.6)  # they carry the upper tier's edge forward: inner face beside the pack, reach

# ---- below: the floor plate and the VTX tray -----------------------------------------------------------------------
LIP_FRONT = -77.0  # the lip under the floor plate's tail end runs from here to the tail, and
LIP_RUN = -62.0  # its outside runs out into the flank's lower edge up to here
LIP_Z, LIP_ROUND = -2.0, 0.6  # its underside, and the chamfer along it
LIP_IN = 2.5  # from the pod's outside to the lip's inner edge: 0.5 mm of it is under the plate
LIP_UNDER = 0.75  # behind, it reaches this far under the plate
LIP_AHEAD = 0.01  # its rear stays this far inside the tail's: in one plane with it, the kernel drops the whole pod
SIDE_RIBS_Y = (-66.0, -79.0)  # beside the floor plate
LEDGE = (16.0, 5.0)  # over the VTX tray's rear tabs: from this x outward, height

# ---- what it carries -----------------------------------------------------------------------------------------------
WELL = 1.6  # wall round the XT60
WELL_LEDGE = 1.6  # it stands on this
LEAD_HOLE = 13.2  # below it
SHELF_WALL = 1.4  # beside the GPS
SHELF_FIT = 0.1
SHELF_LIP = 0.5  # under its edges
SHELF_Y = (-73.0, -95.4)
SMA_BOSS = 16.0
SMA_BORE = G.SMA_D + 0.25
SMA_FACE = 13.0  # round the nut, from its seat outward: room for a thin 8 mm socket, 12 mm outside
SMA_IN = 1.0  # round the flange inside
SMA_RIM = 2.0  # and this much of a rim stands round the flange on the lower side
SMA_OVER = 2.4  # the boss runs on over that flange by this much: it closes the wall behind the upper edge of SMA_FACE
TUBE = (7.0, -4.5, 11.0)  # round a receiver antenna: diameter, from, to
OUTLETS = ((-9.9, -3.3, 3.3, 9.9), 4.8, 6.0, 24.0)  # centres, width, from z, to z


def _smooth(y: float, near: float, far: float) -> float:
    """1 as far back as `near`, near 0 from `far` on, and straight between them: the facets stay flat."""
    return max(0.02, min(1.0, (y - far) / (near - far)))


def _fade(y: float) -> float:
    return _smooth(y, *FADE)


def _tier(y: float) -> float:
    return TIER * _smooth(y, *TIER_END)


def _upper(y: float) -> float:
    """Half the upper tier's width at y."""
    return C.half_width(y) - BODY.EDGE[0] * _fade(y) - _tier(y)


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    half, top = C.half_width(y) - inset, L.Z_POD - 1.1 * inset
    corner = [(half, foot), (half, foot + BODY.FOOT)] if inset else [(half - BODY.FOOT, foot), (half, foot + BODY.FOOT)]
    shoulder = BODY._edge(half, L.Z_ROOF - 1.1 * inset, _fade(y) * (1.0 - BODY.EDGE_IN * inset / BODY.EDGE[0]))
    base = _upper(y) - inset
    step = [(base, L.Z_ROOF + _tier(y) - inset)]
    right = [
        *corner,
        *shoulder,
        *step,
        *BODY._edge(base, top, (BEVEL - BODY.EDGE_IN * inset) / BODY.EDGE[0]),
        (0.0, top),
    ]
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _loft(ys, inset: float = 0.0, foot: float = 0.0) -> Solid:
    return Solid.loft([_section(y, inset, foot) for y in ys], ruled=True)


def tail_y(z: float) -> float:
    return RAKE[0] + RAKE[1] * z


def _rear(ahead: float = 0.0) -> list[tuple[float, float]]:
    """(y, z) of the pod's rear edge seen from the side, upward: the tail plane, the pylons' undersides, their ends.
    With `ahead`, the same line that much inside the pod."""
    low, tip = KNEE + ahead, REACH + ahead  # their undersides lie level: printed roof down, those faces look up
    cut = PYLON_CUT - (2.0 - 2**0.5) * ahead
    return [(tail_y(-10.0) + ahead, -10.0), (tail_y(low) + ahead, low), (tip + cut, low), (tip, low + cut), (tip, 80.0)]


def _aft_of(line) -> Part:
    return _across_yz([*line, (-160.0, line[-1][1]), (-160.0, line[0][1])], 120.0)


def between(ahead: float = 0.0) -> Part:
    """Everything between the two pylons aft of the raked tail plane, or of a plane `ahead` of it."""
    x = PYLON_IN + ahead
    return _aft_of([(tail_y(z) + ahead, z) for z in (-10.0, 80.0)]) & box(-x, -200.0, -20.0, x, 0.0, 90.0)


def behind(ahead: float = 0.0) -> list[Part]:
    """Everything aft of the pod: round its pylons, and between them."""
    return [_aft_of(_rear(ahead)), between(ahead)]


def pylon_floors() -> list[Part]:
    """What closes the hollow pylons below, inside: two slopes at 45 degrees that meet in the middle. Printed roof down
    a level floor would be a ceiling over nothing."""
    x0, x1 = PYLON_IN + TAIL_WALL, C.half_width(Y_END) - WALL
    middle, low = (x0 + x1) / 2, KNEE + TAIL_WALL
    ring = [(middle, low), (x1 + 0.5, low + x1 + 0.5 - middle), (x1 + 0.5, 0.0), (x0 - 0.5, 0.0)]
    ring.append((x0 - 0.5, low + middle - x0 + 0.5))
    y = tail_y(low) + TAIL_WALL
    return [_across(-160.0, y, [(s * x, z) for x, z in ring]) for s in (1, -1)]


def corners(cut: float, ahead: float = 0.0) -> list[Part]:
    """What is cut off the upright edges of the tail and the pylons."""
    out = []
    for s in (1, -1):
        rings = []
        for y, z in _rear(ahead):
            x = C.half_width(max(y, Y_END)) - ahead
            ring = [(x - cut - 20.0, y - 20.0), (x + 20.0, y + cut + 20.0), (x + 20.0, y - 20.0)]
            rings.append(Wire.make_polygon([Vector(s * a, b, z) for a, b in ring], close=True))
        out.append(Solid.loft(rings, ruled=True))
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


def _outline(inset: float, y0: float, y1: float) -> list:
    """The body's plan between two y, `inset` inside its flanks."""
    side = [(C.half_width(y) - inset, y) for y in BODY.knots(y0, y1)]
    return side + [(-x, y) for x, y in reversed(side)]


def _cheeks() -> Part:
    """They cup the pack's corners, and hold the canopy's rear edge down."""
    x0, reach = CHEEK
    (x1, z1), (x2, z2) = BODY._edge(_upper(Y_FRONT), L.Z_POD, BEVEL / BODY.EDGE[0])
    low = L.Z_ROOF + B.FIT
    top = [(x0, z1 + x1 - x0)] if x2 < x0 else [(x2, z2), (x0, z2)]  # the facet may end inside the cheek
    ring = [(x0, low), (x1, low), (x1, z1), *top]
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
    out = out - prism(BODY.grown(C.floor_outline(), L.GAP), -B.FIT, 2.0)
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
    pad = box(t / 2, -length / 2 - 0.5, z - 0.5, t / 2 + 4.0, length / 2 + 0.5, z + h + 0.5)
    return Pos(x, y, 0) * Rot(0, 0, L.RX_TURN) * pad


def _stations() -> list[float]:
    return BODY.knots(Y_END, Y_FRONT, *TIER_END, *FADE)


def _roof_edge() -> list[Part]:
    """What is cut off the upper edges: the pylons', and the roof's between them."""
    out = []
    for y, cut, x in ((REACH, BEVEL, 60.0), (tail_y(L.Z_POD), TAIL_EDGE, PYLON_IN)):
        z = L.Z_POD
        out.append(_across_yz([(y + cut + 1.0, z + 1.0), (y - 5.0, z + 1.0), (y - 5.0, z - cut - 5.0)], 2.0 * x))
    return out


def _root_rooms(gap: float = 0.45) -> list[Part]:
    """The canopy's two rear roots, `gap` larger."""
    w = BODY._root_side(0.0) + gap
    return [Rot(0, 0, C.axis(q)) * box(20.0, -w, -5.0, 90.0, w, L.Z_ROOF + B.FIT) for q in ("rear_right", "rear_left")]


def _seat() -> Part:
    """The flat round the video antenna's nut, open to the outside."""
    return G.along(L.SMA_SEAT, P.sma_dir(), L.SMA_WALL[1], 20.0, SMA_FACE)


@lru_cache(maxsize=1)
def outside() -> Part:
    """The pod as a full block, with the seat for the antenna's nut cut into it."""
    return _loft(_stations()) + _cheeks() - [*behind(), *corners(BEVEL), *_roof_edge(), *_root_rooms(), _seat()]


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
        *(box(x - w / 2, -110.0, z0, x + w / 2, -90.0, z1) for x in xs),
        *round_roots,
        prism(slot((0.0, y0), (0.0, y1), inlet), -5.0, L.Z_ARM),
        *(cyl(x, y, -5.0, L.Z_ARM, C.D_M3) for x, y in L.POD_SCREWS),
    ]


@lru_cache(maxsize=1)
def pod() -> Part:
    ys = _stations()
    outer = _loft(ys)
    lining = _loft([*ys, Y_FRONT + 1.0], WALL, -1.0)
    lining = lining - [*behind(TAIL_WALL), *corners(BEVEL - 0.6 * WALL, WALL), *pylon_floors()]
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
    out = out - [relief, well, *behind(), *corners(BEVEL), *_roof_edge()]
    # the nut's seat stands proud of the raked tail, so that the nut bears all the way round. It reaches further in than
    # the seat is thick: where the flange's room cuts through the tail wall below, it closes that slit
    out = out + (G.along(L.SMA_SEAT, d, s0 - SMA_RIM, s1, SMA_FACE) & between(TAIL_WALL / 2))
    cuts = [
        G.along(L.SMA_SEAT, d, s0 - 12.0, 20.0, SMA_BORE),
        _seat(),
        G.along(L.SMA_SEAT, d, s0 - 8.0, s0, G.SMA_NUT[0] + SMA_IN),
        *(antenna_way(i, TUBE[1] - 4.0, 20.0, G.ANTENNA_D) for i in range(2)),
    ]
    xs, w, z0, z1 = OUTLETS
    cuts += [box(x - w / 2, -110.0, z0, x + w / 2, -90.0, z1) for x in xs]
    # round the canopy's rear roots and the carbon
    roots = _root_rooms()
    cuts += roots
    # over the roots nothing is left of the lower tier but a feather's edge
    ys = [Y_FRONT + 6.0, *reversed(BODY._stations(Y_FRONT - 24.0, Y_FRONT, 2.0))]
    upper = [(_upper(y), y) for y in ys]
    upper = prism(poly([*upper, *((-x, y) for x, y in reversed(upper))]), 0.0, 60.0)
    cuts += [room.translate((0.0, 0.0, TIER - B.FIT + 0.01)) - upper for room in roots]
    for plate in (C.floor(), C.clamp()):
        room = BODY.grown(plate.face, L.GAP)
        cuts.append(prism(room, plate.z - L.GAP, plate.z + plate.thickness + L.GAP))
    out = out - cuts
    # on the carbon: the lip, ribs beside the plate, the bosses, and ledges over the VTX tray
    more = [(_lip() - [*behind(), *corners(BEVEL)]).translate((0.0, LIP_AHEAD, 0.0))]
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
