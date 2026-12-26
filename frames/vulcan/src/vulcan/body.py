"""Vulcan's canopy: one print from the nose to the tail pod, roots over all four arms, printed roof down.

  Shape      flat facets only, square to each other or at 45 degrees: an upright flank, one bevel along the roof's
             edge, one plane that falls over the nose to a blunt face. The arms' roots grow out of the flanks behind
             flat gussets and end at the seam, flush with the shrouds. The flanks carry raked gill strakes to grip.
  Fixing     two M3 screws come up through the floor plate into bosses in the nose, next to the camera. The tail pod
             holds the rear edge down; ribs beside the plates' ears and ledges on top of them keep it from shifting.
             The lid drops through the opening in the roof.
  Camera     hangs between two cheeks under the roof, its lens behind an opening that no part reaches into. A key
             reaches its two screws through ports in the flanks.

This module is Vulcan's own: a sibling draws another body on the same places. Millimetres, same datum as params."""

from functools import cache, lru_cache
from math import cos, hypot, radians, sin, tan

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
    Sketch,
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
from .shapes import box, cyl, poly, prism, without_dust

UP = (0.0, 0.0, 1.0)

# ---- the skin ------------------------------------------------------------------------------------------------------
ROOF = B.ROOF_T
EDGE = (5.0, 5.0)  # the roof's edge, one flat facet at 45 degrees: width, height
EDGE_IN = 0.7  # the lining's facet is smaller by this much of the wall, so that the wall is as thick there
FOOT = 0.8  # chamfer along the lower edge
Y_NOSE = 81.5  # the nose's flat face
Y_BROW = 62.0  # the roof is flat up to here, and falls from here in one flat facet
FALL = 1.12  # by this much per mm: 48 degrees. 52 from y 65 would still stay below the camera's picture, but the
# side view would come closer to Badger's
Y_LINING = 79.9  # inside of the nose's front wall
GUSSETS = {  # the flat gussets between a flank and an arm's root, per corner: the way across it in plan, in degrees
    # from +X to +Y, and its distance from the origin that way, by height: straight between these points
    "window": (-14.0, ((0.0, 32.092), (0.8, 32.892), (L.Z_ROOF - EDGE[1], 32.892), (L.Z_ROOF, 29.203))),
    "nose": (78.0, ((0.0, 60.7), (0.8, 61.5), (20.0, 61.5), (35.3, 50.4))),
}

# ---- on the carbon -------------------------------------------------------------------------------------------------
ROOT_END = 2.0  # the roots' walls start this much further in than the room between them
RIB_U = (57.0, 64.5)  # crush ribs beside each ear, and
RIB_W = 2.0
LEDGE_U = (56.0, 65.5)  # a ledge on top of the clamp plate along the same stretch
LEDGE = 1.0  # its reach over the plate
TOUCH = 0.04  # mm that the floor plate's room stays off the lining, more on the slanting flanks: see carbon_room
SIDE_RIBS_Y = (-11.0, 11.0)  # beside the floor plate, where a hand holds the frame

# ---- the camera ----------------------------------------------------------------------------------------------------
EYE = (27.0, 4.0)  # the opening: side, what its upper corners are cut by
EYE_SILL = (10.5, 5.5, 17.0)  # its lower corners are cut: from this far below the middle, to half this sill, this deep
EYE_TILT = 31.4  # degrees up: half way between the camera's lowest and highest tilt
EYE_AT = (0.0, 68.5, 31.2)
CHEEK = (11.5, 1.7)  # inner face, thickness
CHEEK_Y = (-7.0, 4.2)  # behind and ahead of the pivot
CHEEK_LOW = 3.8  # below the pivot
PAD = (6.0, 0.04)  # raised round each screw: diameter, air to the camera
BLIND = (13.0, 13.5, 1.2)  # walls on from the cheeks to the skin, so that the opening does not show the bay: from
# the cheek's face, then beside the opening, and their thickness
BLIND_LOW = (12.0, 26.0)  # their lower edge: height at the pivot, rise in degrees to the nose
SCREEN = (46.0, 1.0, 35.2)  # over the camera, ahead of the stop's barbs: y, thickness, lower edge. The coax leaves the
# camera's back behind it
PORT_D = 4.2
PORT_S = 8.5  # the port starts this far from the screw: only the flank is cut

# ---- the flanks ----------------------------------------------------------------------------------------------------
USB_HOLE = (15.0, 8.5, 2.0)
VENTS_Y = (-11.0, 11.0)
VENT = (2.6, 25.5, 33.5)  # width, from, to
STRAKES = (5.0, 20.5, 5.0, 0.55)  # the gill strakes, rising aft at 45 degrees: from, to z, pitch along the flank, depth
SLOT_SKIN = 0.4  # over the front row of the stop's slots and beside them on the cheeks: cut out for a long pack
GRIP_Y = 12.0  # half the strakes' panel: the gussets of the arms' roots start beyond it


def roof(y: float) -> float:
    return L.Z_ROOF - FALL * max(0.0, y - Y_BROW)


def _edge(half: float, top: float, k: float = 1.0) -> list:
    """The facet along a roof's edge, from the flank to the roof; k 1 is the canopy's."""
    return [(half, top - EDGE[1] * k), (half - EDGE[0] * k, top)]


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    """The body at y; `inset` draws its lining, open downward."""
    half, top = C.half_width(y) - inset, roof(y) - 1.1 * inset
    k = 1.0 - EDGE_IN * inset / EDGE[0]
    corner = [(half, foot), (half, foot + FOOT)] if inset else [(half - FOOT, foot), (half, foot + FOOT)]
    right = [*corner, *_edge(half, top, k), (0.0, top)]
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _stations(y0: float, y1: float, step: float) -> list[float]:
    n = max(1, round((y1 - y0) / step))
    return [y0 + (y1 - y0) * i / n for i in range(n + 1)]


def knots(y0: float, y1: float, *more: float) -> list[float]:
    """The body is made of flat facets, so its loft needs a section only where the plan has a corner."""
    return sorted({y0, y1, *(y for y in (*(p[0] for p in L.HALF), *more) if y0 < y < y1)})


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


def _flank(y: float) -> list[tuple[float, float]]:
    """(x, z) of the right flank's section at y, from its foot to beyond the roof's edge."""
    side, top = C.half_width(y), roof(y)
    return [(side - FOOT, 0.0), (side, FOOT), *_edge(side, top), (side - EDGE[0] - 1.0, top + 1.0)]


def _crossing(line, n: tuple[float, float], d: float) -> tuple[float, float]:
    """Where a line in plan first gets d far along n."""
    far = [x * n[0] + y * n[1] for x, y in line]
    for (p, a), (q, b) in zip(zip(line, far, strict=True), list(zip(line, far, strict=True))[1:], strict=False):
        if a < d <= b:
            t = (d - a) / (b - a)
            return p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
    raise ValueError(f"no corner to fill at {d:g}")


def _gusset(corner: str, z: float) -> list[tuple[float, float]]:
    """In plan at height z: what fills the corner between the right flank and the front arm's root. Its outer side is
    straight, and runs a hair into both of them."""
    turn, by_height = GUSSETS[corner]
    n, d = (cos(radians(turn)), sin(radians(turn))), _between(by_height, z)
    across, start = (1, 1) if corner == "nose" else (-1, -1)  # the root's side; which way the flank runs to the corner
    ax, ay = P.arm_dir("front_right")
    # both from the corner outward: the root's side, and the flank with its bevel and its foot
    root = [(u * ax - across * v * ay, u * ay + across * v * ax) for u, v in _root_edge(z)]
    half = lambda y: _level(_flank(y), z)  # noqa: E731
    ys = [40.5 + 0.5 * i for i in range(41)] if start > 0 else [18.0 - 0.5 * i for i in range(37)]
    flank = [(half(y), y) for y in ys]
    p, q = _crossing(flank, n, d), _crossing(root, n, d)
    size = hypot(q[0] - p[0], q[1] - p[1])
    ex, ey = (q[0] - p[0]) / size * 0.1, (q[1] - p[1]) / size * 0.1
    p, q = (p[0] - ex, p[1] - ey), (q[0] + ex, q[1] + ey)
    deep = ((p[0] + q[0]) / 2 - n[0] * 8.0, (p[1] + q[1]) / 2 - n[1] * 8.0)  # past the corner itself
    return [p, q, deep] if start < 0 else [q, p, deep]


def _between(points, z: float) -> float:
    """The value at height z, straight between the points [(height, value)]."""
    return float(np.interp(z, *zip(*points, strict=True)))


def _fairings() -> list[Part]:
    """The gussets between the flanks and the arms' roots: an upright facet, and one that leans until it dies out or
    meets the roof. Each lies in one plane; there is a section every few millimetres because the root's side is
    curved. Behind the rear roots the tail pod begins, with its own seam."""
    out = []
    for corner, (_turn, points) in GUSSETS.items():
        z0, z1 = points[-2][0], points[-1][0]
        low = _stations(points[1][0], z0, 4.0)
        rings = []
        for z in (0.0, *low, *_stations(z0, z1 - 0.05, 1.0)[1:]):
            rings.append(Wire.make_polygon([Vector(x, y, z) for x, y in _gusset(corner, z)], close=True))
        solid = Solid.loft(rings, ruled=True)
        out += [solid, mirror(solid, Plane.YZ)]
        if corner == "window":  # the same behind the window
            out += [mirror(s, Plane.XZ) for s in out[-2:]]
    return out


def grown(face: Sketch, by: float) -> Sketch:
    """A plate's outline, `by` larger all round, its runs drawn on until they meet. Joined by arcs it is the same shape,
    with an arc of a millionth of a millimetre at every joint of two tangent runs, and they end up in the prints."""
    return offset(without_dust(face), by, kind=Kind.INTERSECTION)


def carbon_room(grow: float = L.GAP) -> list[Part]:
    """What the printed skins stay out of: the plates, grown all round, and the lid's way up through the roof."""
    out = []
    for plate in (C.floor(), C.clamp(), *(C.arm(q) for q in P.QUADS)):
        z = plate.z
        # the floor's rim follows the lining at just this distance: a hair less, or the two faces touch and leave dust
        wide = grow - TOUCH if plate.name == "floor" else grow
        out.append(prism(grown(plate.face, wide), z - grow, z + plate.thickness + grow))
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
        room = grown(plate.face, B.FIT)
        plates.append(prism(room, plate.z - B.FIT, plate.z + plate.thickness + B.FIT))
    return part + [rib - plates for rib in ribs]


def _across(u0: float, u1: float, points) -> Part:
    """A profile in (v, z) from u0 to u1 along +X."""
    plane = Plane(origin=(u0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    area = sum(a * d - b * c for (a, b), (c, d) in zip(points, [*points[1:], points[0]], strict=True))
    return extrude(plane * Polygon(*(points if area > 0 else points[::-1]), align=None), amount=u1 - u0)


def _add(a, b):
    return b if a is None else a + b


def _octagon(w: float, h: float, cut: float) -> Sketch:
    """A rectangle round the origin with its corners cut at 45 degrees, as every opening here has them."""
    a, b = w / 2, h / 2
    right = [(a - cut, -b), (a, cut - b), (a, b - cut), (a - cut, b)]
    return poly([*right, *((-x, y) for x, y in reversed(right))])


# ---- openings ------------------------------------------------------------------------------------------------------
def eye() -> Part:
    a = radians(EYE_TILT)
    side, r = EYE
    plane = Plane(origin=EYE_AT, x_dir=(1, 0, 0), z_dir=(0, cos(a), sin(a)))
    a0, b1, b0 = EYE_SILL  # printed roof down the sill is a bridge, so it is short, and the corners lead to it
    sill = [(side / 2, 0.0), (side / 2, a0), (b1, b0), (-b1, b0), (-side / 2, a0), (-side / 2, 0.0)]  # y is down
    face = (_octagon(side, side, r) & Pos(0, -side / 2) * Rectangle(2 * side, side)) + Polygon(*sill, align=None)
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
    inside = _loft(knots(y0 - 2.0, Y_NOSE, Y_BROW), 0.6, -0.5)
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
    side = Plane(origin=(0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * _octagon(w, h, r)
    for s in L.USB_SIDES:
        out.append(extrude(side, amount=s * 60.0))
    w, z0, z1 = VENT
    out += [box(-60.0, y - w / 2, z0, 60.0, y + w / 2, z1) for y in VENTS_Y]
    return out + _strakes()


def _strakes() -> list[Part]:
    z0, z1, pitch, deep = STRAKES
    x, middle = C.half_width(0.0), (z0 + z1) / 2
    cut = Polygon((x - deep, 0.0), (x + 1.1, -deep - 1.1), (x + 1.1, deep + 1.1), align=None)
    panel = box(x - 2.0, -GRIP_Y, z0, x + 2.0, GRIP_Y, z1)
    n = int((GRIP_Y + (z1 - z0) / 2) / pitch)
    out = []
    for i in range(-n, n + 1):
        plane = Plane(origin=(0.0, pitch * i, middle), x_dir=(1, 0, 0), z_dir=(0, -(0.5**0.5), 0.5**0.5))
        groove = extrude(plane * cut, amount=60.0, both=True) & panel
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
    body = (_loft(knots(aft, Y_NOSE, Y_BROW)) & keep) + _roots()[0]
    return body + _fairings()  # not in one go with the roots: the kernel then loses one of them without a word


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
    out = outside()
    lining = _loft(knots(aft - 1.0, Y_LINING, Y_BROW), L.WALL, -1.0)
    out = out - [lining, *_roots()[1], *carbon_room()]  # in one go: the kernel looks at the whole skin every time
    # on the carbon: the nose's bosses, the ribs and ledges at the ears
    inside = _loft(knots(-20.0, Y_NOSE, Y_BROW), 0.4, -0.5)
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
