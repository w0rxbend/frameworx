"""What lies inside an Armor Line body and on its lid. Shared: relative imports, no frame's data.

  The tray      a flat print on the clamp plate, under the boards. Its hexagons keep the stack's nuts and the four
                posts from turning, and it cradles the capacitor. The boards' own grommets hold it down.
  The VTX tray  TPU on the floor plate. The tail pod's ribs and ledges hold it down, so it needs no screw.
  The saddle    a TPU pad glued to the deck: the pair is the lid. Its edge fills the canopy's roof opening.
  The stop      the pack's front end stop, a hollow TPU wedge whose blades snap into the canopy's roof. Two prints
                and two rows of slots give four lengths of pack; a shim adds a fifth.

Besides these: `column`, the boss that every screw from below goes into, in the canopy's nose and in the tail pod.
Places come from layout.py, the arms' directions from params.py. Millimetres, same datum as those two."""

from functools import lru_cache
from math import copysign, hypot

from build123d import Cone, Cylinder, Kind, Part, Plane, Polygon, Pos, Solid, Vector, Wire, extrude, offset

from . import arm_module as M
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .hardware import SIZES, hexagon
from .shapes import MIN_Z, box, cyl, poly, prism, rect, slot, soften, whole

UP = (0.0, 0.0, 1.0)
FIT = M.FIT  # between a print and the carbon or steel that locates it

# ---- the boss that a screw from below goes into --------------------------------------------------------------------
BOSS_D = 8.0
INSERT = SIZES["M3"].inserts["5.7"]  # bore, length, wall
BOSS_H = L.Z_ARM + 10.5  # its straight part ends here; a 45 degree cap runs on into its rib
BORE_TOP = L.Z_ARM + INSERT[1] + 1.0  # the tip of an M3 x 8 stays short of it
RIB_T, RIB_RUN = 2.4, 15.0

# ---- the tray ------------------------------------------------------------------------------------------------------
TRAY_T = 1.4
HEX = 5.7  # across flats, for a 5.5 mm nut or post
RING_D, SOCKET_D = 8.4, 9.4
SOCKET_TOP = L.Z_FLOOR + 6.0
CAP_WRAP = 0.2  # round the capacitor
CAP_WEB = 5.9  # half the length of the web its tie passes under
TIE = (2.5, 1.1)  # a small cable tie: width, thickness
TIE_ROOM = 0.4  # round it

# ---- the VTX tray --------------------------------------------------------------------------------------------------
VTX_T = 1.7
VTX_WALL = 1.5
VTX_WALL_TOP = L.Z_ARM + 7.0
VTX_TIES = (-16.5, 14.5)  # from the module's centre, along Y: clear of the pod's rib
EAR_X = 27.4  # the front ears reach this far out, under the pod's ribs
EAR_AIR = 0.3  # between them and an arm
EAR_TOP = L.Z_ARM + 3.0  # underside of the pod's ribs
TOUCH = 0.03  # between the tray's two fingers and the arms' edges: TPU may lie close
EAR_PRESS = 0.1  # TPU squeezed between the pod and the floor plate
TAB = (17.6, -80.6, -76.6)  # the rear tabs: reach in X, and Y
TAB_TOP = L.Z_ARM + VTX_T  # the pod's ledges come down to here

# ---- the saddle ----------------------------------------------------------------------------------------------------
ROOF_GAP = 0.5  # the canopy's roof opening is this much larger than the deck
EDGE_PRESS = 0.05  # and the saddle's edge this much larger than the opening: it seals and does not rattle
LIP = (23.1, 1.6, 12.0)  # beside the pack: inner face, thickness, height
WELL_D = 6.4  # over a deck screw's head

# ---- the front stop ------------------------------------------------------------------------------------------------
STOP_W = 45.0  # as wide as the packs
STOP_END = 1.2  # its ends are closed by this much: the hollow does not show
STOP_CUT = 1.6  # and their front corners are cut off
STOP_H = 12.5
STOP_L = 7.1  # its foot, front to back; it always covers the blades
STOP_FACE = {"stop": -6.4, "stop_long": 1.4}  # the face the pack rests on, from the blades' plane
STOP_WALL, STOP_FRONT, STOP_FOOT = 3.0, 1.7, L.Z_PACK - L.Z_ROOF - 0.02
BLADE = (10.0, 1.9)  # across, along
BARB = (0.5, 1.3)  # under the roof, on both faces: reach, height
ROOF_T = 1.1 * L.WALL  # the canopy's roof, as the linings in body.py leave it
SHIM = 10.2  # what the shim takes off the stop's length: a 75 mm pack


def column(x: float, y: float, run: tuple[float, float] | None = None) -> tuple[Part, Part]:
    """(boss, rib) on the floor plate at (x, y). The boss' face touches the floor, so the insert in it pulls against
    carbon; the rib grows out of the flank at 45 degrees and carries it when it is printed roof down. The caller
    trims the rib to the inside of its own skin, joins both and drills them with `bores`. `run` is the rib's way in
    plan, straight out unless an arm's root is there."""
    dx, dy = run or (copysign(1.0, x), 0.0)
    n = hypot(dx, dy)
    r = BOSS_D / 2
    boss = cyl(x, y, L.Z_ARM, BOSS_H, BOSS_D) + Pos(x, y, BOSS_H) * Cone(r, 0.4, r - 0.4, align=MIN_Z)
    side = [(0.0, EAR_TOP), (RIB_RUN, EAR_TOP), (RIB_RUN, BOSS_H + 4.5 + RIB_RUN), (0.0, BOSS_H + 4.5)]
    face = Polygon(*side, align=None)
    across = Plane(origin=(x, y, 0.0), x_dir=(dx / n, dy / n, 0.0), z_dir=(dy / n, -dx / n, 0.0))
    return boss, extrude(across * face, amount=RIB_T / 2, both=True)


def bores(points) -> list[Part]:
    return [cyl(x, y, L.Z_ARM - 1.0, BORE_TOP, INSERT[0]) for x, y in points]


# ---- the tray ------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def tray() -> Part:
    z0 = L.Z_FLOOR
    h = L.STACK / 2
    top = L.ESC_FEET[0]
    rings = [cyl(x, y, z0, top, RING_D) for x, y in C.stack_holes()]
    corners = [(h, h), (-h, h), (-h, -h), (h, -h)]
    out = rings[0]
    for r in rings[1:]:
        out = out + r
    for a, b in zip(corners, corners[1:] + corners[:1], strict=True):
        out = out + prism(slot(a, b, 2.4), z0, z0 + TRAY_T)
    posts = [P.on_arm(q, L.U_BOLT) for q in P.QUADS]
    for q, (x, y) in zip(P.QUADS, posts, strict=True):
        sx, sy = P.sign(q)
        out = out + prism(slot((sx * h, sy * h), (x, y), 3.0), z0, z0 + TRAY_T) + cyl(x, y, z0, SOCKET_TOP, SOCKET_D)
    # the capacitor's cradle: the tie lies in a groove round it and passes under the web that is left there
    _x, y, z = L.CAP_POS
    r = G.CAP[0] / 2
    w = tie_room()
    out = (
        out + prism(rect(-9.0, h - 1.2, 9.0, y + 7.2), z0, z0 + TRAY_T) + box(-9.0, y - 7.2, z0, 9.0, y + 7.2, z - 1.0)
    )
    out = out - Pos(0, y, z) * Cylinder(r + CAP_WRAP, 40.0, rotation=(0, 90, 0))
    groove = box(-w, y - 9.0, z0 - 1.0, w, y + 9.0, z) - box(-w, y - CAP_WEB, z0 - 1.0, w, y + CAP_WEB, z)
    out = out - groove - box(-6.5, h + 1.2, z0 - 1.0, 6.5, y - 8.5, z)
    esc_x, esc_y = G.ESC[0] / 2 + 0.3, G.ESC[1] / 2 + 0.3
    out = out - box(-esc_x, -esc_y, L.ESC_Z - 0.2, esc_x, esc_y, 40.0)
    for r in rings:
        out = out + r
    for x, y in C.stack_holes() + posts:
        out = out - hexagon((x, y, z0), UP, -1.0, 40.0, HEX)
    return out


def tie_room() -> float:
    """Half the width of the groove for a tie."""
    return TIE[0] / 2 + TIE_ROOM


# ---- the VTX tray --------------------------------------------------------------------------------------------------
def _arm_corner(quad: str, x: float) -> tuple[float, float]:
    """The point TOUCH off an arm's edge that lies `x` from the centre line, on the side the VTX is."""
    dx, dy = P.arm_dir(quad)
    v = (C.W_CLAMP / 2 + TOUCH) * copysign(1.0, -dx)  # towards the centre line
    u = (copysign(x, dx) + v * dy) / dx
    return P.on_arm(quad, u, v)


@lru_cache(maxsize=1)
def vtx_tray() -> Part:
    x0, y0, _z = L.VTX_POS
    assert x0 == 0.0
    w, length, _h = G.VTX
    hx, rear, front = w / 2 + 0.1, y0 - length / 2, y0 + length / 2
    z0, z1 = L.Z_ARM, L.Z_ARM + VTX_T
    side = hx + VTX_WALL
    out = prism(soften(rect(-side, rear - 0.1 - VTX_WALL, side, front - 1.0), 1.5), z0, z1)
    out = out + box(-side, rear - 0.1 - VTX_WALL, z0, side, rear - 0.1, VTX_WALL_TOP)
    bx, by = max(L.POD_SCREWS)
    tx, ty0, ty1 = TAB
    for q in ("rear_right", "rear_left"):
        s = P.sign(q)[0]
        out = out + prism(_bar(s * hx, s * side, rear - 0.1 - VTX_WALL, front - 1.0), z0, VTX_WALL_TOP)
        # a finger forward to the arm's edge: with the ear behind the pod's boss it fixes the tray fore and aft
        cx, cy = _arm_corner(q, side)
        dx, dy = P.arm_dir(q)
        rise = 2.0 * min(1.0, abs(dy / dx))  # along the arm's edge where the arm lies flatter than 45 degrees
        ring = [(cx, cy), (s * (side - 2.0), cy + rise), (s * (side - 4.0), cy + rise)]
        out = out + prism(poly([*ring, (s * (side - 4.0), front - 8.0), (cx, front - 8.0)]), z0, z1)
        # the front ear, under the pod's rib, and round the pod's boss, open to the rear; it stops short of the arm
        ear = min(by + 5.5, _arm_corner(q, EAR_X)[1] - EAR_AIR)
        out = out + prism(_bar(s * (hx + 0.5), s * EAR_X, by - 1.0, ear), z0, z1)
        out = out + prism(_bar(s * (EAR_X - 3.8), s * EAR_X, by - 1.0, by + 2.0), z0, EAR_TOP + EAR_PRESS)
        r = BOSS_D / 2 + FIT
        out = (
            out
            - cyl(s * bx, by, z0 - 1.0, 9.0, 2 * r)
            - prism(_bar(s * (bx - r), s * (bx + r), by - 10.0, by), z0 - 1.0, 9.0)
        )
        out = out + prism(_bar(s * (hx + 0.5), s * tx, ty0, ty1), z0, z1)  # the rear tab, under the pod's ledge
    (_a, a), (_b, b), slot_w = L.FLOOR_SLOTS[0]
    out = out - prism(slot((0.0, a), (0.0, b - 6.0), slot_w + 1.0), z0 - 1.0, 9.0)
    t = tie_room()
    for dy in VTX_TIES:  # the ties lie in the plate's thickness, under the module, and leave below the walls
        out = out - box(-side - 1.0, y0 + dy - t, z0 - 1.0, side + 1.0, y0 + dy + t, z1)
    return out


def _bar(xa: float, xb: float, y0: float, y1: float):
    """A rectangle between two x in either order, so that both sides of the frame can use one line."""
    return rect(min(xa, xb), y0, max(xa, xb), y1)


# ---- the lid's saddle ----------------------------------------------------------------------------------------------
def roof_opening(grow: float = 0.0):
    """The hole in the canopy's roof that the lid fills."""
    return offset(C.deck_outline(), ROOF_GAP + grow, kind=Kind.ARC)


@lru_cache(maxsize=1)
def saddle() -> Part:
    z0, z1 = L.Z_TOP, L.Z_PACK
    out = prism(roof_opening(EDGE_PRESS), z0, z1)
    y0, y1 = min(L.STRAP_Y) - L.STRAP_SLOT[0] / 2, max(L.STRAP_Y) + L.STRAP_SLOT[0] / 2
    x0, t, h = LIP
    strap = L.STRAP_X + G.STRAP_T / 2 + 0.9
    for s in (1, -1):
        out = out - prism(_bar(s * (x0 + t - 0.3), s * strap, y0 - 0.2, y1 + 0.2), z0 - 1.0, z1 + 1.0)
        out = out + prism(_bar(s * x0, s * (x0 + t), y0 + 0.3, y1 - 0.3), z0, z0 + h)
    wx0, wy0, wx1, _wy1 = L.DECK_WINDOW
    out = out - prism(soften(rect(-20.3, 2.0, 20.3, 33.0), 3.0), z0 - 1.0, z1 + 1.0)
    out = out - prism(soften(rect(wx0 + 4.3, wy0 + 5.0, wx1 - 4.3, -5.0), 3.0), z0 - 1.0, z1 + 1.0)
    for q in P.QUADS:
        out = out - cyl(*P.on_arm(q, L.U_BOLT), z0 - 1.0, z1 + 1.0, WELL_D)
    for x, y in C.stack_holes():
        out = out - cyl(x, y, z0 - 1.0, z1 + 1.0, C.D_NUT)
    return out


# ---- the front stop ------------------------------------------------------------------------------------------------
def _along_x(points, width: float) -> Part:
    """A profile in (y, z), `width` across the frame."""
    side = Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(side * Polygon(*points, align=None), amount=width / 2, both=True)


def _closed(ring, x0: float, x1: float) -> Part:
    """A three-sided hollow from x0 to x1. Its far end closes in to the middle of the triangle, more steeply than 45
    degrees, so that it prints standing on the near one."""
    sides = [hypot(b[0] - c[0], b[1] - c[1]) for b, c in ((ring[1], ring[2]), (ring[2], ring[0]), (ring[0], ring[1]))]
    mid = tuple(sum(s * p[i] for s, p in zip(sides, ring, strict=True)) / sum(sides) for i in (0, 1))
    area = abs(
        (ring[1][0] - ring[0][0]) * (ring[2][1] - ring[0][1]) - (ring[2][0] - ring[0][0]) * (ring[1][1] - ring[0][1])
    )
    round_in = area / sum(sides)  # of the circle that touches all three sides
    rings = []
    for x, k in ((x0, 1.0), (x1 - 1.1 * round_in, 1.0), (x1, 0.02)):
        rings.append([Vector(x, mid[0] + k * (y - mid[0]), mid[1] + k * (z - mid[1])) for y, z in ring])
    return Solid.loft([Wire.make_polygon(r, close=True) for r in rings], ruled=True)


@lru_cache(maxsize=2)
def stop_part(name: str = "stop") -> Part:
    """The stop round its blades' plane at y 0, on the canopy's roof. One profile from end to end, so it is printed
    standing on an end, without supports."""
    y0, z0 = STOP_FACE[name], L.Z_ROOF + 0.02
    b = BLADE[1] / 2
    y1, z1 = max(y0 + STOP_L, b + 0.4), z0 + STOP_H
    foot = z0 + STOP_FOOT
    out = _along_x([(y0, z0), (y1, z0), (y1, foot), (y0 + STOP_WALL, z1), (y0, z1)], STOP_W)
    # hollow: the front wall runs parallel to the slope
    ay, az, by, bz = y1, foot, y0 + STOP_WALL, z1
    n = ((bz - az) ** 2 + (by - ay) ** 2) ** 0.5
    dy = STOP_FRONT * n / (bz - az)  # the slope's thickness measured along Y
    slope = (by - ay) / (bz - az)
    inner_y = lambda z: ay - dy + (z - az) * slope  # noqa: E731
    low = foot + 0.7
    top = az + (y0 + STOP_WALL - ay + dy) / slope
    ring = [(y0 + STOP_WALL, low), (inner_y(low), low), (y0 + STOP_WALL, top)]
    out = out - _closed(ring, -STOP_W / 2 + STOP_END, STOP_W / 2 - STOP_END)
    out = out + _along_x([(min(y0, -b - 0.4), z0), (y1, z0), (y1, foot), (min(y0, -b - 0.4), foot)], STOP_W)
    end, c = STOP_W / 2, STOP_CUT
    half_plan = [(end, -30.0), (end, y1 - c), (end - c, y1), (end - c, y1 + 1.0)]
    out = out & prism(poly(whole([(0.0, -30.0), *half_plan, (0.0, y1 + 1.0)])), 0.0, 90.0)
    under = L.Z_ROOF - ROOF_T - 0.04
    reach, h = BARB
    blade = [
        (-b, foot),
        (-b, under),
        (-b - reach, under - 0.3),
        (-b + 0.3, under - h),
        (b - 0.3, under - h),
        (b + reach, under - 0.3),
        (b, under),
        (b, foot),
    ]
    prof = _along_x(blade, 2 * STOP_W)
    half, start = BLADE[0] / 2, L.Z_ROOF - 0.6  # square in the roof's upper part, so that it locates across too
    deep = start - under + h
    front = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    for x in (L.STOP_X, -L.STOP_X):  # each blade starts at 45 degrees from the end that is printed first
        shape = [
            (x - half, foot),
            (x - half, start),
            (x - half + deep, under - h),
            (x + half, under - h),
            (x + half, foot),
        ]
        out = out + (prof & extrude(front * Polygon(*shape, align=None), amount=20.0, both=True))
    return out


def stop(name: str = "stop", row: int = 0) -> Part:
    return stop_part(name).translate((0.0, L.STOP_Y[row], 0.0))


def stop_length(name: str, row: int) -> float:
    """The longest pack this stop leaves room for."""
    return L.STOP_Y[row] + STOP_FACE[name] - L.PACK_REAR


@lru_cache(maxsize=1)
def shim() -> Part:
    """For a 75 mm pack: a hollow block in front of the stop in its rear row, hooked over its top."""
    y1 = L.STOP_Y[0] + STOP_FACE["stop"] - 0.1
    y0, z0 = y1 - SHIM + 0.1, L.Z_PACK + 0.05
    z1 = L.Z_ROOF + 0.02 + STOP_H
    t = 1.8
    out = _along_x(
        [
            (y0, z0),
            (y1, z0),
            (y1, z1 + 0.1),
            (y1 + STOP_WALL + 0.4, z1 + 0.1),
            (y1 + STOP_WALL + 1.6, z1 - 2.6),
            (y1 + STOP_WALL + 3.0, z1 - 2.6),
            (y1 + STOP_WALL + 1.6, z1 + 1.7),
            (y0, z1 + 1.7),
        ],
        STOP_W - 4.0,
    )
    return out - _along_x([(y0 + t, z0 + t), (y1 - t, z0 + t), (y1 - t, z1 + 1.7 - t), (y0 + t, z1 + 1.7 - t)], STOP_W)


# ---- cable ties ----------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def ties() -> dict[str, Part]:
    """The three cable ties, closed: one round the capacitor and the tray, two round the VTX and its tray."""
    w, t = TIE
    x, y, z = L.CAP_POS
    r = G.CAP[0] / 2 + 0.05
    axis = {"rotation": (0, 90, 0)}
    low = L.Z_FLOOR - 0.05  # under the tray's web, in the clamp plate's window
    outer = Pos(x, y, z) * Cylinder(r + t, w, **axis) + box(x - w / 2, y - r - t, low - t, x + w / 2, y + r + t, z)
    inner = Pos(x, y, z) * Cylinder(r, w + 2, **axis) + box(x - w, y - r, low, x + w, y + r, z)
    out = {"tie_capacitor": outer - inner}
    _x, y0, z0 = L.VTX_POS
    side, top = G.VTX[0] / 2 + 0.1 + VTX_WALL + 0.05, z0 + G.VTX[2] + 0.05
    low = L.Z_ARM + 0.1
    for i, dy in enumerate(VTX_TIES):
        a, b = y0 + dy - w / 2, y0 + dy + w / 2
        ring = box(-side - t, a, low, side + t, b, top + t) - box(-side, a - 1, low + t, side, b + 1, top)
        out[f"tie_vtx_{i}"] = ring
    for name, part in out.items():
        part.label = name
    return out
