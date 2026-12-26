"""Fastback's tail pod: one print behind the pack that carries everything that listens or plugs in, printed
roof down.

  Shape      a boat-tailed fastback with a wing. The lower tier carries on the canopy's flank and the upper one steps
             in at the canopy's roof line. The roof is level only round the XT60. Behind it one spine falls in a long
             curve to the tail, and to both sides of it the roof slopes down to the haunches. The tail is cut off
             square, over an underside that rises behind the floor plate like a diffuser. Two fins stand up from the
             haunches in one line with the flanks and carry a wing over the tail, as high as the roof in front.
  Fixing     two M3 screws come up through the floor plate into its bosses. A lip hooks under the floor's tail edge.
             Its front wall is the pack's rear stop, and its two cheeks hold the canopy's rear edge down.
  Carries    the XT60, facing up behind the pack; the receiver, taped to the right flank; the receiver's two antennas,
             which leave through the sloping roof; the video antenna's socket in the tail, under the wing. The VTX lies
             below it on the floor plate, in its own tray, under the pod's ribs and ledges. It has no place for a GPS.
  Printing   roof down: the level roof and the wing lie on the bed. Spine, haunches and fins grow from there, never
             flatter than 41 degrees but along the spine itself, which is a blunt edge.

This module is Fastback's own: a sibling draws another pod on the same places. Millimetres, same datum as params."""

from functools import lru_cache
from math import hypot

from build123d import Kind, Part, Plane, Polygon, Pos, Rot, Solid, Vector, Wire, extrude, mirror, offset

from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .shapes import box, cyl, poly, prism, slot

WALL = 1.4
WALL_FOOT = 0.15
TIER = 0.8  # the upper tier steps in by this much at the canopy's roof line
STEP = 1.5  # between the loft's sections
Y_FRONT = L.Y_SPLIT - L.Y_SEAM
# the roof's level part is an arrow, its point rounded into the spine's blunt edge: y where its two sides would meet,
# their slope, how wide the rounding is, half the width of the spine's edge
FLAT = (-73.6, 1.1, 4.2, 0.25)
Y_FLAT = -50.0  # from here forward it is as wide as the pack's wall
Y_FALL = -74.0  # the spine begins to fall here,
FALL = (0.27, 0.0045)  # by a * d + b * d^2, d mm further back
SIDE = 0.9  # the roof falls to both sides of it by this much per mm: 42 degrees, the flattest that prints
TAIL = (-105.0, -0.06)  # the tail plane: its y at z 0, and how far it leans back
CORNER = 2.5  # its upright edges are cut off by this much
RISE = (-88.0, 0.92)  # the underside rises from the lip's level here, by this much per mm: it prints roof down
Y_END = -109.0
BOTTOM = 1.4  # the wall under it
TAIL_WALL = 1.5

# ---- the wing ------------------------------------------------------------------------------------------------------
WING = [  # y, z of its section: level on top, for the bed, and thickest a third of the way back
    (-103.6, L.Z_POD),
    (-103.0, L.Z_POD - 1.2),
    (-104.4, L.Z_POD - 2.8),
    (-108.0, L.Z_POD - 3.4),
    (-117.6, L.Z_POD - 1.5),
    (-117.6, L.Z_POD),
]
WING_HALF = (20.0, 2.0)  # half its span, and what is cut off the corners of its ends
FIN = [(-88.4, 20.0), (-103.8, L.Z_POD - 1.6), (-115.6, L.Z_POD - 1.6), (-100.4, 20.0)]  # y, z of a fin from the side:
# its rear edge comes down on the haunch ahead of the tail's cut-off corner, so the whole foot stands on the pod
FIN_WALL = 2.0  # inward from the flank, whose face it carries on upward

# ---- in front: the pack and the canopy -----------------------------------------------------------------------------
FRONT_WALL = 2.2
CHEEK = (23.3, 3.6)  # they carry the upper tier's edge forward: inner face beside the pack, reach

# ---- below: the floor plate and the VTX tray -----------------------------------------------------------------------
LIP_FRONT = -77.0  # the lip under the floor plate's tail end runs from here to the tail, and
LIP_REAR = -98.0  # and its rear end lies behind the rising underside
LIP_RUN = -62.0  # its outside runs out into the flank's lower edge up to here
LIP_Z, LIP_ROUND = -2.0, 0.6  # its underside, and the chamfer along it
LIP_IN = 2.5  # from the pod's outside to the lip's inner edge: 0.5 mm of it is under the plate
LIP_UNDER = 0.75  # behind, it reaches this far under the plate
SIDE_RIBS_Y = (-66.0, -79.0)  # beside the floor plate
LEDGE = (16.0, 5.0)  # over the VTX tray's rear tabs: from this x outward, height

# ---- what it carries -----------------------------------------------------------------------------------------------
WELL = 1.4  # wall round the XT60
WELL_LEDGE = 1.6  # it stands on this
LEAD_HOLE = 13.2  # below it
SMA_BOSS = 16.0
SMA_BORE = G.SMA_D + 0.25
SMA_FACE = 13.0  # round the nut, from its seat outward: room for a thin 8 mm socket, 12 mm outside
SMA_IN = 1.0  # round the flange inside
SMA_RIM = 2.0  # and this much of a rim stands round the flange on the lower side
SMA_OVER = 2.4  # the boss runs on over that flange by this much: it closes the wall behind the upper edge of SMA_FACE
TUBE = (6.0, -5.5, 11.0)  # round a receiver antenna: diameter, from, to
OUTLETS = ((-10.5, -3.5, 3.5, 10.5), 4.6, -91.5, -101.5)  # centres, width, from y, to y: in the rising underside, out
# of the rain, with the walls between them standing like a diffuser's


def _upper(y: float) -> float:
    """Half the upper tier's width at y."""
    return C.half_width(y) - BODY.EDGE[0] - TIER


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    """The two tiers, before `above` cuts the falling roof."""
    half = C.half_width(y) - inset
    # the wall is a little thicker beside the floor plate, so that no light shows between the two
    foot_in = [(half - WALL_FOOT, foot), (half - WALL_FOOT, 3.0), (half, 3.6)]
    corner = foot_in if inset else [(half - BODY.FOOT, foot), (half, foot + BODY.FOOT), (half, 3.6)]
    base = _upper(y) - inset
    step = [(base, L.Z_ROOF + TIER - inset)]
    right = [*corner, *BODY._edge(half, L.Z_ROOF - 1.1 * inset), *step, (base, L.Z_POD + 2.0), (0.0, L.Z_POD + 2.0)]
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _loft(ys, inset: float = 0.0, foot: float = 0.0) -> Solid:
    return Solid.loft([_section(y, inset, foot) for y in ys], ruled=True)


def spine(y: float) -> float:
    """The height of the pod's roof in the middle."""
    d = max(0.0, Y_FALL - y)
    return L.Z_POD - FALL[0] * d - FALL[1] * d * d


def flat(y: float) -> float:
    """Half the width of the level strip in the middle of the roof."""
    point, slope, wide, edge = FLAT
    u = slope * (min(y, Y_FLAT) - point)
    return edge + (u + hypot(u, wide)) / 2


def above(deep: float = 0.0) -> Solid:
    """Everything above the falling roof, or above a roof that lies `deep` square below it."""
    down = deep * hypot(1.0, SIDE, FALL[0])
    rings = []
    for y in (Y_END - 1.0, *(y for y in _stations() if y <= Y_FLAT), Y_FRONT + 3.0):
        top = min(1.1 * deep, down)  # under the level strip the wall is as thick as under any level roof
        x = max(0.05, flat(y) - (down - top) / SIDE)
        z = spine(y) - down + SIDE * (flat(y) - x)
        right = [(x, z), (x + 60.0, z - 60.0 * SIDE), (x + 60.0, 90.0)]
        ring = [*right, *((-a, b) for a, b in reversed(right))]
        rings.append(Wire.make_polygon([Vector(a, y, b) for a, b in ring], close=True))
    return Solid.loft(rings, ruled=True)


def tail_y(z: float) -> float:
    return TAIL[0] + TAIL[1] * z


def behind(ahead: float = 0.0) -> Part:
    """Everything aft of the tail plane, or of a plane `ahead` of it."""
    ring = [(tail_y(-10) + ahead, -10), (tail_y(80) + ahead, 80), (-160, 80), (-160, -10)]
    return _across_yz(ring, 120.0)


def corners(cut: float) -> list[Part]:
    """What is cut off the tail's two upright edges."""
    y = tail_y(20.0)
    x = C.half_width(y)
    ring = [(x - cut - 20.0, y - 20.0), (x + 20.0, y + cut + 20.0), (x + 20.0, y - 20.0)]
    return [prism(poly([(s * a, b) for a, b in ring]), -10.0, 60.0) for s in (1, -1)]


def wing() -> Part:
    """The wing and its two fins, which follow the flanks' plan."""
    half, cut = WING_HALF
    ys = [y for y, _z in WING]
    y0, y1 = min(ys), max(ys)
    plan = [(half - cut, y1), (half, y1 - 2 * cut), (half, y0 + cut), (half - cut, y0)]
    blade = _across_yz(WING, 60.0) & prism(poly([*plan, *((-x, y) for x, y in reversed(plan))]), 0.0, 60.0)
    # knots where the flank's loft has its own: fin and flank are one plane there and the kernel makes them one face
    ys = [y for y in _stations() if y < FIN[0][0] + 2 * STEP]
    ys = [*BODY._stations(FIN[2][0] - 1.0, ys[0], STEP)[:-1], *ys]
    out = blade
    for s in (1, -1):
        side = [(s * (C.half_width(y) - d), y) for d, run in ((0.0, ys), (FIN_WALL, ys[::-1])) for y in run]
        out = out + (prism(poly(side), 0.0, 60.0) & _across_yz(FIN, 60.0))
    return out


def under(rise: float = 0.0) -> Part:
    """Everything below the stern's rising underside, or below a plane `rise` over it."""
    y0, k = RISE
    low = lambda y: LIP_Z + k * (y0 - y) + rise  # noqa: E731
    ahead = y0 + (LIP_Z + 20.0 + rise) / k  # it starts well below the lip
    return _across_yz([(ahead, -20.0), (-160.0, low(-160.0)), (-160.0, -20.0)], 120.0)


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
    x1, x2 = _upper(Y_FRONT), flat(Y_FRONT)
    edge = [(x1, L.Z_POD - SIDE * (x1 - x2)), (x2, L.Z_POD)]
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
    y0 = LIP_REAR
    out = prism(poly(_outline(0.0, y0, y1)), z0 + LIP_ROUND, BODY.FOOT)
    rings = [[Vector(x, y, z) for x, y in _outline(d, y0, y1)] for d, z in ((0.0, z0 + LIP_ROUND), (LIP_ROUND, z0))]
    out = out + Solid.loft([Wire.make_polygon(r, close=True) for r in rings], ruled=True)
    tail = L.FLOOR_Y[0]
    out = out - prism(poly(_outline(LIP_IN, tail + LIP_UNDER, y1 + 1.0)), z0 - 1.0, 2.0)
    out = out - prism(offset(C.floor_outline(), L.GAP, kind=Kind.ARC), -B.FIT, 2.0)
    # behind the plate the lip is the beginning of the stern's rising underside; its front ends are cut at 45 degrees
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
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


def _sma_boss() -> Part:
    """Round the video antenna's socket. Printed roof down it grows out of the
    tail wall at 45 degrees, and it closes the tail behind the whole of the nut's seat."""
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
    return [*BODY._stations(Y_END, Y_FALL, STEP)[:-1], *BODY._stations(Y_FALL, Y_FRONT, STEP)]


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
    body = _loft(_stations()) - [above(), behind(), *corners(CORNER)]
    return body + [_cheeks(), wing()] - [under(), *_root_rooms(), _seat()]


def outlets() -> list[Part]:
    """The VTX's air leaves through the stern's underside."""
    xs, w, y0, y1 = OUTLETS
    y, k = RISE
    low = lambda at: LIP_Z + k * (y - at)  # noqa: E731
    side = [(y0, low(y0) - 3.0), (y0, low(y0) + 3.5), (y1, low(y1) + 3.5), (y1, low(y1) - 3.0)]
    return [_across_yz(side, w).translate((x, 0.0, 0.0)) for x in xs]


def openings() -> list[Part]:
    """Every opening the pod is meant to have: the XT60's mouth, the antennas' bores, the outlets, the gap round the
    canopy's rear roots; and below it the VTX's inlet and the two screws' holes in the floor plate."""
    d = P.sma_dir()
    (_x, y0), (_x, y1), inlet = L.FLOOR_SLOTS[0]
    round_roots = [room - inner for room, inner in zip(_root_rooms(), _root_rooms(0.0), strict=True)]
    return [
        _well()[1],
        G.along(L.SMA_SEAT, d, L.SMA_WALL[0], 20.0, SMA_BORE),
        *(antenna_way(i, 0.0, 20.0, G.ANTENNA_D) for i in range(2)),
        *outlets(),
        *round_roots,
        prism(slot((0.0, y0), (0.0, y1), inlet), -5.0, L.Z_ARM),
        *(cyl(x, y, -5.0, L.Z_ARM, C.D_M3) for x, y in L.POD_SCREWS),
    ]


@lru_cache(maxsize=1)
def pod() -> Part:
    ys = _stations()
    ends = [behind(), *corners(CORNER)]
    outer = _loft(ys) - [above(), *ends]
    lining = _loft([*ys, Y_FRONT + 1.0], WALL, -1.0)
    lining = lining - [above(WALL), behind(TAIL_WALL), *corners(CORNER + 1.4142 * WALL)]
    out = outer - (lining - under(BOTTOM * hypot(1.0, RISE[1])))
    inside = _loft(ys, 0.4, -0.5) - [above(0.4), *ends]
    # the pack's rear stop, the cheeks over the canopy's edge, and what it carries. All of it goes on in one step, and
    # all that is cut out is cut in one: the kernel looks at the whole pod every time
    walls, well = _well()
    d = P.sma_dir()
    s0, s1 = L.SMA_WALL
    out = out + [
        outer & box(-40.0, Y_FRONT - FRONT_WALL, L.Z_ROOF - 1.6, 40.0, Y_FRONT, 60.0),
        _cheeks(),
        walls,
        wing(),
        _receiver_pad() & inside,
        _sma_boss() & outer,
        *(antenna_way(i, TUBE[1], TUBE[2], TUBE[0]) & outer for i in range(2)),
    ]
    out = out - [well, under()]
    # the nut's seat stands proud of the tail plane, so that the nut bears all the way round. It reaches further in than
    # the seat is thick: where the flange's room cuts through the tail wall below, it closes that slit
    out = out + (G.along(L.SMA_SEAT, d, s0 - SMA_RIM, s1, SMA_FACE) & behind(TAIL_WALL / 2))
    cuts = [
        G.along(L.SMA_SEAT, d, s0 - 12.0, 20.0, SMA_BORE),
        _seat(),
        G.along(L.SMA_SEAT, d, s0 - 8.0, s0, G.SMA_NUT[0] + SMA_IN),
        *(antenna_way(i, TUBE[1] - 4.0, 20.0, G.ANTENNA_D) for i in range(2)),
    ]
    cuts += outlets()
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
    more = [_lip() - under()]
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
