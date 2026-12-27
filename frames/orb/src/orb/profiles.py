"""The carbon parts of Orb.

  plate_bottom  the belly, 4 mm: a cross under the arms' roots and nothing else. The cargo plate is bolted to it
  arm           12 mm, four of them; each ends 30 mm short of the stack
  puck          12 mm: four rings round the stack bolts, as thick as the arms (or M3 spacers of that length)
  plate_mid     the deck, 2.5 mm: a disc of 150 mm with a finger over each arm. Every board stands on it
  plate_top     1.5 mm: a disc of 120 mm with a fork for the camera and two ears for the perch

An arm is bent between the belly and the deck, so that is where the carbon is: both are closed in the middle, both have
their fibres along the arms, and the gap between them holds only what the bolts need. Everything is a circle, a piece
of one, or a straight line between two.
"""

from dataclasses import replace
from functools import lru_cache
from math import cos, hypot, radians, sin, sqrt

from stinger import frame as F
from stinger import params as P
from stinger.frame import Sheet, _holes, _square
from stinger.outline import XY, belt, bite, circle, face, lobe, mirrored, rounded_poly, scallop, slot

from orb import sizing

D_M4 = 4.3
RB, RT = sizing.BODY_R, sizing.TOP_R
FINGER_FILLET = 8.0  # where a finger meets the deck
WAIST = (35.3, 14.6)  # the bites between the belly's four legs: distance out along each axis, radius
CARGO_BOLTS = P.quad(P.on_arm(sizing.CARGO_U))
PEG_D = 5.0  # the hole for a leg's peg
PRONG = ((20.7, 90.8), 4.0)  # the top plate's two prongs guard the lens from either side: they end at Y 94.8
SWEEP = (1.5, 3.5)  # the edge bows in this much between an ear and the perch, and between an ear and a prong's tip
FORK = ((0.0, 57.5), 12.6)  # a 22 mm camera tilts up between them
TAIL_NOTCH = ((0.0, -67.0), 8.0)  # the battery lead comes up here
CAP_AT = (30.8, 44.0)  # the capacitor, right of the front bay
CAP_TIES = ((21.9, 51.4), (39.7, 51.4))  # its zip tie
TRAY_SCREWS = [(12.0, -48.5), (-12.0, -48.5)]
STRAP_SLOTS = [((sx * 27.0, sy * 22.0), 3.6, 26.0) for sx in (1, -1) for sy in (1, -1)]  # centre, w, l
PILLS = [(sx * 9.5, y) for y in (-28.5, -9.5, 9.5, 28.5) for sx in (1, -1)]
PILL = (16.5, 11.0)  # length, width
GILLS = ((35.5, 25.0), (43.0, 24.0), (50.5, 17.0))  # station X, half-length: over each side bay
GILL_W = 5.0
PORTS = (36.5, 35.0, 9.6)  # four round ports: out along X and Y, diameter


def pill(center: XY, length: float = PILL[0], width: float = PILL[1]):
    """A slot lying along Y."""
    x, y = center
    return slot((x, y - (length - width) / 2), (x, y + (length - width) / 2), width)


def quarter(points: list[XY], k: int) -> list[XY]:
    """The points turned k quarter turns counter-clockwise."""
    for _ in range(k % 4):
        points = [(-y, x) for x, y in points]
    return points


def _base(inset: float = 0.0):
    """Outline of the deck: the disc and its four fingers."""
    f, lam = FINGER_FILLET, P.LEG_R + FINGER_FILLET
    rho = sqrt((RB + f + 0.01) ** 2 - lam**2)  # 0.01 mm short of touching the disc: the belt needs a tangent
    rc = hypot(*P.C)
    nodes = []
    for k in range(4):
        a = radians(45 + 90 * k)
        ux, uy = cos(a), sin(a)

        def at(r: float, side: float, ux=ux, uy=uy) -> XY:
            return r * ux - side * uy, r * uy + side * ux

        nodes += [
            bite(at(rho, -lam), f + inset),
            lobe(at(rc, 0.0), P.LEG_R - inset),
            bite(at(rho, lam), f + inset),
            lobe((0.0, 0.0), RB - inset),
        ]
    return face(belt(nodes))


def _root_holes() -> list:
    """What goes through the belly and the deck: the stack bolts and the arms' own two."""
    return [
        *_holes("stack", "30.5 stack bolt, through a puck", P.quad(P.S)),
        *_holes("arm_inner", "arm bolt M3 + standoff", P.quad(P.B)),
        *_holes("arm_outer", "arm bolt M4 + nyloc; landing leg", P.quad(P.C), D_M4),
    ]


@lru_cache(maxsize=1)
def belly() -> Sheet:
    out, r = WAIST
    nodes = []
    for k in range(4):
        nodes += [bite(quarter([(out, 0.0)], k)[0], r), lobe(quarter([P.C], k)[0], P.LEG_R)]
    holes = [*_root_holes(), *_holes("cargo", "cargo plate, M3 + nyloc", CARGO_BOLTS)]
    pegs = [circle(p, PEG_D) for p in P.quad(P.on_arm(sizing.LEG_PEG_U))]
    return Sheet("plate_bottom", P.T_BOTTOM, face(belt(nodes)), holes, pegs)


# Between the four arms the deck carries boards, not bending: there it is open. Each opening is listed with its radius
WINDOWS = [
    ([(-12.0, 30.5), (12.0, 30.5), (23.0, 42.5), (-23.0, 42.5)], 3.0),  # under the VTX
    ([(-12.2, 56.8), (12.2, 56.8), (12.2, 69.0), (-12.2, 69.0)], 2.5),  # a 22 mm camera looks up out of this one
    ([(41.0, -21.5), (53.3, -33.0), (53.3, 33.0), (41.0, 21.5)], 3.0),  # the side bays
    ([(-41.0, 21.5), (-53.3, 33.0), (-53.3, -33.0), (-41.0, -21.5)], 3.0),
    ([(-10.0, -30.0), (-24.5, -44.4), (24.5, -44.4), (10.0, -30.0)], 3.0),  # under the companion computer
    ([(-32.0, -52.6), (-22.0, -63.0), (22.0, -63.0), (32.0, -52.6)], 3.0),
]
LATCHES, LATCH_R, LATCH_D = (22.0, 68.0), 70.9, 4.0  # the shell clicks in here: degrees from the X axis, radius, hole
RIM_PORT = (65.2, 22.0, 6.0)  # one slot outboard in each side bay: station, length, width


@lru_cache(maxsize=1)
def deck() -> Sheet:
    side = [(sx * sizing.SIDE_BAY_X, 0.0) for sx in (1, -1)]
    holes = [
        *_root_holes(),
        *_holes("camera_standoff", "standoff; camera mount", P.pair(P.F)),
        *_holes("rear_standoff", "standoff under the perch", P.pair(P.R)),
        *_holes("middle_standoff", "standoff under the pack", P.pair(sizing.MIDDLE)),
        *_holes("vtx_20", "VTX 20 x 20, behind the camera", _square((0, P.VTX_BAY_Y), P.VTX_PITCH_SMALL)),
        *(h for c in side for h in _holes("bay_30p5", "side bay, 30.5 x 30.5: VTX, receiver", _square(c, 30.5))),
        *(h for c in side for h in _holes("bay_20", "side bay, 20 x 20", _square(c, 20.0))),
        *_holes("cap_tie", "zip tie of the capacitor saddle", list(CAP_TIES)),
        *_holes("tray", "companion-computer tray, M3 + nut", TRAY_SCREWS),
    ]
    x, length, width = RIM_PORT
    windows = [rounded_poly(w, r) for w, r in WINDOWS]
    windows += [pill((sx * x, 0.0), length, width) for sx in (1, -1)]
    latches = [sizing.polar(LATCH_R, a) for a in LATCHES]
    windows += [circle(q, LATCH_D) for p in latches for q in P.quad(p)]
    return Sheet("plate_mid", P.T_MID, _base(), holes, windows)


@lru_cache(maxsize=1)
def top_plate() -> Sheet:
    r = P.LOBE_R
    tail, rear, front, prong = lobe(P.R, r), lobe((P.B[0], -P.B[1]), r), lobe(P.B, r), lobe(*PRONG)
    right = [  # each main standoff stands in a small ear; from there the edge sweeps out to the fork and to the perch
        replace(tail, link=scallop(tail, rear, SWEEP[0])),
        rear,
        lobe((0.0, 0.0), RT),
        replace(front, link=scallop(front, prong, SWEEP[1])),
        prong,
    ]
    outline = face(belt(mirrored(right, top=bite(*FORK), bottom=bite(*TAIL_NOTCH))))
    holes = [
        *_holes("camera_standoff", "standoff", P.pair(P.F)),
        *_holes("rear_standoff", "standoff; perch", P.pair(P.R)),
        *_holes("stack_standoff", "standoff", P.quad(P.B)),
        *_holes("middle_standoff", "standoff", P.pair(sizing.MIDDLE)),
    ]
    windows = [pill(c) for c in PILLS]
    windows += [pill(c, l, w) for c, w, l in STRAP_SLOTS]
    windows += [slot((sx * x, -h), (sx * x, h), GILL_W) for x, h in GILLS for sx in (1, -1)]
    windows += [circle(p, PORTS[2]) for p in P.quad(PORTS[:2])]
    return Sheet("plate_top", P.T_TOP, outline, holes, windows)


PUCK_D = 10.0


@lru_cache(maxsize=1)
def puck() -> Sheet:
    """Round a stack bolt, between the belly and the deck. A 12 mm M3 spacer does the same job."""
    holes = _holes("bolt", "stack bolt", [(0, 0)])
    return Sheet("puck", P.T_ARM, face(circle((0.0, 0.0), PUCK_D)), holes, [], count=4)


PAD_FILLET = 9.0
SCREW_XY = P.MOTOR_CIRCLE_D / 2 * 0.5**0.5  # 6.7: a motor screw is this far along the arm and across it
PAD_BITE = (11.2, 3.0)  # the scoops between the pad's lobes: how far out their centres are, and their radius
ROOT_R = 3.0  # corners of the root's end
ROOT_HOLES = ((50.0, 66.0), 7.0)  # stations and diameter: between the two bolts, inside the sandwich


def _pad_fillet() -> XY:
    """Centre (u, +v) of the fillet that is tangent both to the tapering flank and to the pad's inner lobe."""
    u0, w0, u1, w1 = sizing.EDGE_U, sizing.EDGE_W / 2, P.ARM_NECK_U, sizing.NECK_W / 2
    k = (w1 - w0) / (u1 - u0)  # slope of the flank
    norm = (1 + k * k) ** 0.5
    bolt = P.ARM_LEN - SCREW_XY, SCREW_XY

    def centre(u: float) -> XY:  # fillet centre when it touches the flank at station u
        return u + PAD_FILLET * (-k) / norm, w0 + k * (u - u0) + PAD_FILLET / norm

    lo, hi = u0, P.ARM_LEN - SCREW_XY  # slide along the flank until the fillet just touches the lobe
    for _ in range(60):
        mid = (lo + hi) / 2
        cx, cy = centre(mid)
        # 0.01 mm short of touching: the two arcs are then joined by a common tangent the belt can find
        gap = hypot(cx - bolt[0], cy - bolt[1]) - (sizing.PAD_LOBE + PAD_FILLET + 0.01)
        lo, hi = (mid, hi) if gap > 0 else (lo, mid)
    return centre((lo + hi) / 2)


def pad_nodes(grow: float = 0.0) -> list:
    """The motor pad's edge, a lobe round each screw with a scoop between them, from the lobe at -135 degrees round
    to the one at 135. `grow` moves it outwards: what a part that hugs the pad is cut against."""
    h, (out, r) = SCREW_XY, PAD_BITE
    lobes = [lobe((P.ARM_LEN + a * h, b * h), sizing.PAD_LOBE + grow) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    scoops = [bite((P.ARM_LEN + a * out, b * out), r - grow) for a, b in ((0, -1), (1, 0), (0, 1))]
    return [lobes[0], scoops[0], lobes[1], scoops[1], lobes[2], scoops[2], lobes[3]]


@lru_cache(maxsize=1)
def arm() -> Sheet:
    """The arm in its own coordinates: stack bolt at the origin, motor at (ARM_LEN, 0). It is the same on both sides
    of its axis, so one part fits every corner either way up. Its width follows `sizing.arm_width`."""
    length, hw = P.ARM_LEN, P.arm_half_width
    edge = hw(sizing.EDGE_U)  # the last wide station is one round of this radius, centred on the axis
    (fx, fy), root = _pad_fillet(), hw(sizing.ROOT_U) - ROOT_R
    nodes = [
        lobe((sizing.ROOT_U + ROOT_R, -root), ROOT_R),
        lobe((sizing.EDGE_U, 0.0), edge),
        bite((fx, -fy), PAD_FILLET),  # the taper runs straight into this fillet, and the fillet into the pad
        *pad_nodes(),
        bite((fx, fy), PAD_FILLET),
        lobe((sizing.EDGE_U, 0.0), edge),
        lobe((sizing.ROOT_U + ROOT_R, root), ROOT_R),
    ]
    holes = [
        *_holes("arm_inner", "arm bolt M3 + standoff", [(P.ARM_BOLT_U[0], 0)]),
        *_holes("arm_outer", "arm bolt M4 + nyloc", [(P.ARM_BOLT_U[1], 0)], D_M4),
    ]
    c = (length, 0)
    windows = [*F.motor_slots(c), circle(c, P.MOTOR_BORE_D)]
    windows += [circle((u, 0.0), ROOT_HOLES[1]) for u in ROOT_HOLES[0]]
    return Sheet("arm", P.T_ARM, face(belt(nodes)), holes, windows, count=4)


SHEETS = {"plate_bottom": belly, "plate_mid": deck, "plate_top": top_plate, "arm": arm, "puck": puck}

# name of each puck -> where it goes
PUCKS = {f"puck_{'front' if y > 0 else 'rear'}_{'right' if x > 0 else 'left'}": (x, y) for x, y in P.quad(P.S)}
