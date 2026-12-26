"""Eagle's canopy: one print from the beak to the tail pod, roots over all four arms, printed roof down.

  Shape      slab sides: from a chine low on the flank one flat facet leans in to the roof. Ahead of the camera the
             roof's edges run on straight while the flanks below them close in, and end as two hooked brows beside the
             lens' view: that hook stands clear of the front motors from the side. Between the brows a trough falls away
             under the lens to a long beak. The arms' roots grow out of the flanks and end at the seam, flush with the
             shrouds.
  Fixing     two M3 screws come up through the floor plate into bosses in the nose, next to the camera. The tail pod
             holds the rear edge down; ribs beside the plates' ears and ledges on top of them keep it from shifting.
             The lid drops through the opening in the roof.
  Camera     hangs between two cheeks under the roof, its lens behind an opening cut to its own view: no part reaches
             into the picture at any tilt. A key reaches its two screws through ports in the flanks.

This module is Eagle's own: a sibling draws another body on the same places. Millimetres, same datum as params."""

from functools import cache, lru_cache
from math import atan2, cos, hypot, pi, radians, sin, tan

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
from .service import FOV
from .shapes import box, cyl, poly, prism, without_dust

UP = (0.0, 0.0, 1.0)

# ---- the skin ------------------------------------------------------------------------------------------------------
ROOF = B.ROOF_T
EDGE = (4.0, 24.0, 1.0)  # the slab side: how far it leans in, from how far below the roof, and straight all the way
FOOT = 0.8  # chamfer along the lower edge
BROW_X = 28.0  # the roof is never narrower than this on each side: ahead of y 53 its edges run straight to the brows
Y_FINE = 62.0  # from here on the nose is lofted in finer steps
Y_ROUND = 91.0  # and from here on, where it closes in fast, in the finest
Y_NOSE = 94.0
HOOK = ((80.5, L.Z_ROOF), (76.0, 34.0))  # y, z of a brow's tip, and how far back the front edge runs under it. From
# there the edge falls down the beak to its tip: at 45 degrees or steeper, or it would not print
CHIN = 8.6  # height of that edge at the beak's tip
TROUGH = (73.0, 93.8, 5.0)  # between the brows, under the lens: starts at this y; its floor lies at this less y, but no
# lower than this. Its sides rise at 45 degrees and meet the front edge just inside the flank: see _rim
TROUGH_FLOOR = (5.0, 1.0)  # half the floor's width where it starts, a bridge in the print, and its growth per mm ahead
PAST = 0.15  # the lining reaches past the trough's upper edge: no wall stands under it. At 0.1 the kernel loses the cut
BROW = 1.9  # wall of a brow, and the width of the beak's edge, which
BROW_TIP = (87.0, 7.5)  # widens from here on, so that the trough runs out in a point just behind the beak's tip
VISOR = ((18.2, 73.0), (26.4, 80.5), 1.9)  # the roof runs out to the brows' tips just beside the picture: x, y of its
# edge from here to here, and its thickness
TROUGH_WALL = 2.3  # measured upright, 1.6 square to its slopes
Y_LINING = 91.0  # inside of the beak's front wall
STEP, STEP_NOSE = 4.0, 1.5  # between the loft's sections
FAIRING = 7.0  # radius of the hollow between a flank and an arm's root, by the USB window
FAIRING_NOSE = (  # the same at the nose, by height: it ends short of the seam, passes the key's port well clear of its
    (0.0, 4.8),  # rim, and has run out where the root's own corner does
    (13.0, 4.8),
    (27.5, 0.7),
    (36.5, 0.3),
)

# ---- on the carbon -------------------------------------------------------------------------------------------------
ROOT_END = 2.0  # the roots' walls start this much further in than the room between them
RIB_U = (57.0, 64.5)  # crush ribs beside each ear, and
RIB_W = 2.0
LEDGE_U = (56.0, 65.5)  # a ledge on top of the clamp plate along the same stretch
LEDGE = 1.0  # its reach over the plate
TOUCH = 0.02  # mm that the floor plate's room stays off the lining: see carbon_room
SIDE_RIBS_Y = (-6.0, 11.0)  # beside the floor plate, where a hand holds the frame, clear of the arms' roots

# ---- the camera ----------------------------------------------------------------------------------------------------
EYE = (13.5, 10.0)  # half the opening's width and height at the lens; ahead of it the opening widens with the view
EYE_TILTS = (20.0, 28.0, 36.0, 45.0)  # degrees: the view at each of these is cut free
EYE_AIR = 0.7  # round the view
EYE_FROM, EYE_TO = -4.0, 40.0  # along the lens' axis, from its pupil
PUPIL = G.CAMERA[1] + G.CAMERA[4] - 1.5  # from the pivot to the lens' pupil
CHEEK = (11.5, 1.7)  # inner face, thickness
CHEEK_Y = (-7.0, 4.2)  # behind and ahead of the pivot
CHEEK_LOW = 3.8  # below the pivot
PAD = (6.0, 0.04)  # raised round each screw: diameter, air to the camera
BLIND = (13.0, 13.5, 1.4)  # walls on from the cheeks to the skin, so that the opening does not show the bay: from
# the cheek's face, then beside the opening, and their thickness
BLIND_LOW = (12.0, 26.0)  # their lower edge: height at the pivot, rise in degrees to the nose
JAMB = (1.3, 24.0)  # what closes the gap between those walls and the brows: thickness, lower edge
SCREEN = (46.0, 1.0, 35.2)  # over the camera, ahead of the stop's barbs: y, thickness, lower edge. The coax leaves the
# camera's back behind it
PORT_D = 4.2
PORT_S = 8.5  # the port starts this far from the screw: only the flank is cut

# ---- the flanks ----------------------------------------------------------------------------------------------------
USB_HOLE = (15.0, 8.5, 3.0)
VENTS_Y = (-11.0, 11.0)
VENT = (2.6, 25.5, 33.5)  # width, from, to
GROOVES = (5.0, 3.0, 5, 0.55)  # lowest, pitch, number, depth
SLOT_SKIN = 0.4  # over the front row of the stop's slots and beside them on the cheeks: cut out for a long pack
GRIP_Y = 12.0  # half the grip's length: the hollows of the arms' roots start beyond it


def crest(y: float) -> float:
    """Height of the front edge at y, from under the brow on."""
    y0, z0 = HOOK[1]
    left = Y_NOSE - min(max(y, y0), Y_NOSE)
    return CHIN + left + (z0 - CHIN - Y_NOSE + y0) * (left / (Y_NOSE - y0)) ** 3


def _lean(y: float) -> float:
    """How far the flank leans in from its chine to the roof; ahead of the camera it leans out to the brows."""
    return min(EDGE[0], C.half_width(y) - BROW_X)


def _chine(y: float) -> float:
    """Height of the chine, where the flank begins to lean. Under the beak's edge it falls with it and meets it at the
    tip: the flare the edge has there runs out evenly, without a fold where the two lines would cross."""
    level, y0 = L.Z_ROOF - EDGE[1], HOOK[1][0]
    if y <= y0:
        return level
    flare = -_lean(y0) * (crest(y0) - level) / EDGE[1] * (max(0.0, Y_NOSE - y) / (Y_NOSE - y0)) ** 1.5
    slope = (-_lean(y) - flare) / (L.Z_ROOF - crest(y))
    return crest(y) - flare / slope


def _flank(y: float, z: float) -> float:
    """Half the canopy's width at y and at height z."""
    low = _chine(y)
    return C.half_width(y) - _lean(y) * max(0.0, z - low) / (L.Z_ROOF - low)


def _side(y: float, inset: float = 0.0, steps: int = 6) -> list:
    """The flank's facet at y, from the chine to the roof."""
    half, low = C.half_width(y), _chine(y)
    zs = [low + (L.Z_ROOF - low) * i / steps for i in range(steps + 1)]
    return [(half - _lean(y) * i / steps - inset, z - 1.1 * inset) for i, z in enumerate(zs)]


def _rim(y: float) -> float:
    """Width of the front edge at y, from the trough's side to the flank."""
    y0, wide = BROW_TIP
    return BROW + (wide - BROW) * max(0.0, y - y0) / (Y_NOSE - y0)


def _edge(half: float, top: float, k: float = 1.0, steps: int = 6) -> list:
    w, h, p = EDGE[0] * k, EDGE[1] * k, EDGE[2]
    return [(half - w * (i / steps) ** p, top - h + h * i / steps) for i in range(steps + 1)]


def _section(y: float, inset: float = 0.0, foot: float = 0.0) -> Wire:
    """The body at y; `inset` draws its lining, open downward."""
    half, top = C.half_width(y) - inset, L.Z_ROOF - 1.1 * inset
    corner = [(half, foot), (half, foot + FOOT)] if inset else [(half - FOOT, foot), (half, foot + FOOT)]
    right = [*corner, *_side(y, inset), (0.0, top)]
    ring = [*right, *((-x, z) for x, z in reversed(right[:-1]))]
    return Wire.make_polygon([Vector(x, y, z) for x, z in ring], close=True)


def _stations(y0: float, y1: float, step: float) -> list[float]:
    n = max(1, round((y1 - y0) / step))
    return [y0 + (y1 - y0) * i / n for i in range(n + 1)]


def _nose_stations() -> list[float]:
    knots = (Y_FINE, HOOK[1][0], TROUGH[1] - TROUGH[2], Y_ROUND)  # the front edge bends where the loft has a section
    out = [Y_FINE]
    for y0, y1 in zip(knots, knots[1:], strict=False):
        out += _stations(y0, y1, STEP_NOSE)[1:]
    return out + _stations(Y_ROUND, Y_NOSE, 0.5)[1:]


def _ahead(back: float = 0.0) -> Part:
    """Everything ahead of the front edge, seen from the side, or of that edge moved `back` square to itself."""
    edge = [(y, crest(y)) for y in _nose_stations() if y >= HOOK[1][0]]
    ring = [HOOK[0], *edge, (Y_NOSE + 20.0, CHIN - 20.0), (Y_NOSE + 20.0, 80.0), (HOOK[0][0], 80.0)]
    face = poly(ring)
    if back:
        face = offset(face, back, kind=Kind.INTERSECTION)
    return extrude(Plane.YZ * face, amount=60.0, both=True)


def _visor() -> Part:
    """What the roof keeps on both sides of the camera's picture, out to the brows."""
    (x0, y0), (x1, y1), thick = VISOR
    plan = poly([(x0, y0 - 1.0), (x0, y0), (x1, y1), (60.0, y1), (60.0, y0 - 1.0)])
    slab = prism(plan, L.Z_ROOF - thick, L.Z_ROOF + 1.0)
    return slab + mirror(slab, Plane.YZ)


def trough(deep: float = 0.0) -> Part:
    """What is cut out ahead of the front edge and between the brows, or with `deep` what the lining stays out of: that
    much lower, and a wall wider."""
    start, level, low = TROUGH
    narrow, grow = TROUGH_FLOOR
    under, wide = HOOK[1][0], L.WALL if deep else 0.0
    rings = []
    for y in (start + (PAST if deep else 0.0), *(y for y in _nose_stations() if y >= under), Y_NOSE + 6.0):
        at = min(max(y, under), Y_NOSE)  # behind the hook the floor is as wide as at the hook, or narrower
        z, edge = max(level - y, low), _flank(at, crest(at)) - _rim(at)
        floor = min(edge - crest(at) + max(level - at, low), narrow + grow * (y - start))
        if floor < 0.02:  # near the beak's tip the two sides meet in a crease
            floor, z, edge = 0.02, crest(at) - edge + 0.02, max(edge, 0.3)
        x = edge  # up the slope to the brow's inside, and on along it
        for _ in range(20 if y <= under else 0):
            x = _flank(y, z + x - floor) - BROW
        h = z + x - floor
        slope = _lean(y) / (L.Z_ROOF - _chine(y))
        ring = [(floor, z - deep), (x + wide, h + wide - deep), (x + wide - slope * (60.0 - h), 60.0)]
        ring = [*((-a, b) for a, b in reversed(ring)), *ring]
        rings.append(Wire.make_polygon([Vector(a, y, b) for a, b in ring], close=True))
    between = Part() + Solid.loft(rings, ruled=True)
    return between + _ahead(wide) if deep else between - _visor() + _ahead()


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
    for y in _stations(aft, Y_FINE, STEP):
        side = C.half_width(y)
        low = [(side - FOOT, 0.0), (side, FOOT), *_side(y)]
        low.append((low[-1][0] - 1.0, L.Z_ROOF + 1.0))
        at.append((y, _level(low, z)))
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


def carbon_room(grow: float = L.GAP) -> list[Part]:
    """What the printed skins stay out of: the plates, grown all round, and the lid's way up through the roof."""
    out = []
    for plate in (C.floor(), C.clamp(), *(C.arm(q) for q in P.QUADS)):
        z = plate.z
        # the floor's rim follows the lining at just this distance: a hair less, or the two faces touch and leave dust
        wide = grow - TOUCH if plate.name == "floor" else grow
        out.append(prism(offset(without_dust(plate.face), wide, kind=Kind.ARC), z - grow, z + plate.thickness + grow))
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
@cache
def eye() -> Part:
    """The lens' view at each of EYE_TILTS, a little larger, and a square hole round the lens itself."""
    out = Part()
    wide, high = (tan(radians(a / 2)) for a in FOV)
    for tilt in EYE_TILTS:
        a = radians(tilt)
        _x, y, z = L.CAM_PIVOT
        rings = []
        turns = sorted((e - EYE_AIR) / k for e, k in zip(EYE, (wide, high), strict=True))
        for s in (EYE_FROM, *turns, EYE_TO):
            across, up = (max(e, s * k + EYE_AIR) for e, k in zip(EYE, (wide, high), strict=True))
            plane = Plane(
                origin=(0.0, y + (PUPIL + s) * cos(a), z + (PUPIL + s) * sin(a)),
                x_dir=(1, 0, 0),
                z_dir=(0, cos(a), sin(a)),
            )
            rings.append((plane * Rectangle(2 * across, 2 * up)).faces()[0].outer_wire())
        out += Solid.loft(rings, ruled=True)
    return out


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
    inside = _loft([y0 - 2.0, *_stations(y0, Y_FINE, STEP), *_nose_stations()[1:]], 0.6, -0.5)
    end = 90.0
    back = y0 - 1.2  # they overlap the cheeks: the opening trims both, and a slit between them would show the stop
    side = [(back, low), (y0, low), (end, low + (end - y0) * tan(radians(rise))), (end, 60.0), (back, 60.0)]
    walls = None
    for s in (1, -1):
        plan = [(s * near, y0 - 1.2), (s * (beside + t), y0 - 1.2), (s * (beside + t), end), (s * beside, end)]
        plan += [(s * beside, y0 + 0.4), (s * near, y0)]
        walls = _add(walls, prism(poly(plan), 0.0, 60.0))
    walls = (walls & extrude(Plane.YZ * poly(side), amount=30.0, both=True) & inside) - trough() - eye()
    walls = walls + _jambs(inside)
    y1, thick, z1 = SCREEN
    x = max(CHEEK[0] + CHEEK[1], BLIND[1] + 0.5)  # past the opening's own sides
    return walls + box(-x, y1, z1, x, y1 + thick, L.Z_ROOF - 0.5)


def _jambs(inside) -> Part:
    """From the walls beside the opening out to the skin, just behind the trough: nobody sees past the brows."""
    y1, out = TROUGH[0] + PAST, None
    for s in (1, -1):
        a, b = sorted((s * BLIND[1], s * 40.0))
        out = _add(out, box(a, y1 - JAMB[0], JAMB[1], b, y1, 60.0))
    return (out & inside) - trough() - eye()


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
    z0, pitch, n, deep = GROOVES
    x = C.half_width(0.0)
    for i in range(n):
        z = z0 + pitch * i
        cut = Polygon((x - deep, z), (x + 1.1, z - deep - 1.1), (x + 1.1, z + deep + 1.1), align=None)
        groove = extrude(Plane.XZ * cut, amount=GRIP_Y, both=True)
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
    keep = box(-60.0, L.Y_SPLIT, -5.0, 60.0, 100.0, 60.0) + rear[0] + rear[1]
    aft = L.Y_SPLIT - 14.0  # the rear roots start on the flank behind the seam
    nose = _nose_stations()
    return ((_loft(_stations(aft, Y_FINE, STEP) + nose[1:]) & keep) - trough()) + [*_roots()[0], *_fairings()]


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
        [aft - 1.0, *_stations(aft, Y_FINE, STEP), *(y for y in nose[1:] if y < Y_LINING - 0.5), Y_LINING], L.WALL, -1.0
    ) - trough(TROUGH_WALL)
    out = out - [lining, *_roots()[1], *carbon_room()]  # in one go: the kernel looks at the whole skin every time
    # on the carbon: the nose's bosses, the ribs and ledges at the ears
    inside = _loft(_stations(-20.0, Y_FINE, STEP) + [y for y in nose[1:] if y < TROUGH[0]], 0.4, -0.5)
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
