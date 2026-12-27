"""The carbon parts of Raptor.

  plate_bottom  the floor, 2.5 mm: the one plate that runs from nose to tail. The computer, the video transmitter,
                the camera and the turret are all bolted to it
  core          10 mm: a ring round the four stack bolts, as thick as the arms, that no arm swap touches
  arm           10 mm, four of them; each ends just outside the core
  plate_mid     the clamp plate, 2 mm: over the core and the arms' roots, and nowhere else
  plate_top     2 mm

An arm is bent between the floor and the clamp plate, so that is where the carbon is: both are closed in the middle,
wide where the arms leave the core, and cut with their fibres along the arms. Under the computer the floor is a pair of
rails. In plan the frame is an animal's head and neck: jaws that carry the talons and the chin bar, a neck as wide
as the cabin on it, four limbs, and a blunt arrow of a tail under the computer's plugs.
"""

from dataclasses import replace
from functools import lru_cache
from math import hypot

from stinger import frame as F
from stinger import params as P
from stinger.frame import Sheet, _holes, _square
from stinger.outline import (
    XY,
    belt,
    bite,
    chevron,
    circle,
    face,
    lobe,
    mirrored,
    rounded_poly,
    rounded_rect,
    scallop,
    slot,
)

from raptor import sizing

BODY_HALF = 37.0  # the jaws: half the floor's width at the front talons and the chin bar
CORNER = 12.0  # their outer corners
NOSE_Y = 118.0  # the nose is cut square: the turret hangs under it and looks past its edge
NECK = ((40.0, 79.0), 9.0)  # a round bite either side of the floor, behind the jaws
FLANK = 33.0  # half the floor's width along the computer's bay
TAIL_TIP = ((0.0, -143.5), 5.0)  # blunt arrow: it lies under the companion computer's plugs
FILLET = 8.0  # inside corners where a leg meets the body
WAIST = ((44.5, 0.0), 12.0)  # the bite between the front and the rear leg of one side
CLAMP_END = ((0.0, 35.5), 13.0)  # and the clamp plate's own, between its two front (or rear) legs
B_F, B_R = P.B, (P.B[0], -P.B[1])
D_M4 = 4.3
PRONG = (21.0, 135.6)  # tip of the top plate's camera fork: it ends at Y 139, well to the side of the lens
FORK = ((0.0, 108.5), 11.0)
TAIL_NOTCH = ((0.0, -140.5), 9.0)
TRAY_SCREWS = [(22.0, -69.5), (-22.0, -69.5)]  # the companion computer's tray
STRAP_SLOTS = [((sx * 19.5, sy * 32.0), 3.6, 26.0) for sx in (1, -1) for sy in (1, -1)]  # centre, w, l
CAP_TIES = [(5.0, sizing.CAP_Y + 9.1), (5.0, sizing.CAP_Y - 9.1)]  # the capacitor's zip tie


def _leg_bite(half: float, off: float, sy: int):
    """The fillet between a leg's outer edge and the body's straight side at x = `half`: `off` is the leg's
    half-width there."""
    x, (dx, dy) = half + FILLET, P.ARM_DIR
    y = P.S[1] + (off + FILLET + (x - P.S[0]) * dy) / dx
    return bite((x, sy * y), FILLET)


def _legs(sy: int):
    return lobe((P.C[0], sy * P.C[1]), P.LEG_R)


@lru_cache(maxsize=1)
def _floor_outline():
    right = [
        lobe((FLANK - 8.0, P.R[1]), 8.0),
        _leg_bite(FLANK, 10.0, -1),
        _legs(-1),
        bite(*WAIST),
        _legs(1),
        _leg_bite(31.0, 10.0, 1),
        bite(*NECK),
        lobe((BODY_HALF - 8.0, 97.0), 8.0),
        lobe((BODY_HALF - CORNER, NOSE_Y - CORNER), CORNER),
    ]
    return face(belt(mirrored(right, bottom=lobe(*TAIL_TIP))))


def _root_holes() -> list:
    """What goes through the floor and the clamp plate: the stack bolts and the arms' own two."""
    return [
        *_holes("stack", "30.5 stack bolt, through the core", P.quad(P.S)),
        *_holes("arm_inner", "arm bolt M3 + standoff", P.quad(P.B)),
        *_holes("arm_outer", "arm bolt M4 + nyloc", P.quad(P.C), D_M4),
    ]


RIBBON = (89.5, 20.0, 10.0)  # the camera's ribbon and the servo's lead come up here: station, width, length
WINDOW_SBC = (  # air under the companion computer, either side of the bar that carries its tray
    [(-24.0, -65.0), (24.0, -65.0), (24.0, -54.0), (9.0, -44.0), (-9.0, -44.0), (-24.0, -54.0)],
    [(-24.0, -120.5), (24.0, -120.5), (24.0, -74.0), (-24.0, -74.0)],
)
NOSTRIL = [(8.0, 107.0), (27.0, 107.0), (27.0, 113.6), (12.0, 113.6), (8.0, 111.0)]  # one either side of the nose bolt
TAIL_ARROW = [(-15.0, -126.0), (15.0, -126.0), (0.0, -138.0)]


@lru_cache(maxsize=1)
def floor() -> Sheet:
    holes = [
        *_root_holes(),
        *_holes("front_standoff", "35 mm standoff; turret bracket", P.pair(P.F)),
        *_holes("neck_standoff", "35 mm standoff", P.pair(P.A1)),
        *_holes("shoulder_standoff", "35 mm standoff", P.pair(sizing.SHOULDER)),
        *_holes("talon", "front talon + nyloc", P.pair(sizing.TALON_F)),
        *_holes("rear_standoff", "35 mm standoff; rear talon", P.pair(P.R)),
        *_holes("nose_bolt", "third turret-bracket bolt + nyloc", [sizing.NOSE_BOLT]),
        *_holes("vtx_30p5", "analog VTX 30.5 x 30.5", _square((0, P.VTX_BAY_Y), P.VTX_PITCH_LARGE)),
        *_holes("vtx_20", "analog VTX 20 x 20", _square((0, P.VTX_BAY_Y), P.VTX_PITCH_SMALL)),
        *_holes("cap_tie", "zip tie of the capacitor saddle", CAP_TIES),
        *_holes("tray", "companion-computer tray, M3 + nut", TRAY_SCREWS),
    ]
    windows = [
        *(rounded_poly(w, 5.0) for w in WINDOW_SBC),
        rounded_poly(TAIL_ARROW, 3.0),
        rounded_poly(NOSTRIL, 1.5),
        rounded_poly([(-x, y) for x, y in NOSTRIL[::-1]], 1.5),
        rounded_rect((0.0, P.VTX_BAY_Y), 13.0, 24.0, 5.0),
        rounded_rect((0.0, RIBBON[0]), *RIBBON[1:], 4.0),  # camera ribbon and servo lead come up here
    ]
    return Sheet("plate_bottom", P.T_BOTTOM, _floor_outline(), holes, windows)


@lru_cache(maxsize=1)
def clamp() -> Sheet:
    (_x, y), r = CLAMP_END
    right = [_legs(-1), bite(*WAIST), _legs(1)]
    outline = face(belt(mirrored(right, top=bite((0.0, y), r), bottom=bite((0.0, -y), r))))
    return Sheet("plate_mid", P.T_MID, outline, _root_holes(), [])


CORE_R = 6.6  # round a stack bolt; the arms end just outside
CORE_WAIST = 4.4  # its four sides bow in this much
CORE_WINDOW = (29.2, 8.2)  # the ring's opening: side, corner


@lru_cache(maxsize=1)
def core() -> Sheet:
    nodes = [lobe(p, CORE_R) for p in (P.quad(P.S)[k] for k in (2, 0, 1, 3))]
    link = scallop(nodes[0], nodes[1], CORE_WAIST)
    side, corner = CORE_WINDOW
    window = rounded_rect((0.0, 0.0), side, side, corner)
    holes = _holes("stack", "stack bolt", P.quad(P.S))
    return Sheet("core", P.T_ARM, face(belt([replace(n, link=link) for n in nodes])), holes, [window])


CROWN = [(-13.4, -101.0), (13.4, -101.0), (13.4, -85.0), (6.7, -93.0), (0.0, -83.0), (-6.7, -93.0), (-13.4, -85.0)]
CHEVRON_Y = (78.0, 88.0)
TAIL_CHEVRONS = (-114.0, -125.0)
WAIST_TOP = 3.0  # and this much between the stack's front and rear standoffs
SHOULDER = 1.5  # the sides bow in this much between the stack and the tips of the fork
FEATHER_ROWS = tuple(13.0 * k for k in (-5, *range(-2, 6)))  # raked slots either side of a spine, under the pack; none
# in the middle of the long bay behind the stack, where the plate carries half the pack
FEATHER = ((4.8, -3.8), (12.2, 3.8), 6.6)  # one slot, from its inner end to its outer: offsets, and its width
GILL_ROWS = tuple(-65.0 - 13.0 * k for k in range(5))  # the same slot again, outboard, down the sides of the tail
GILL = ((19.0, -3.8), (26.2, 3.8))


def feather(y: float, sx: int, width: float = FEATHER[2]):
    (x0, d0), (x1, d1), _w = FEATHER
    return slot((sx * x0, y + d0), (sx * x1, y + d1), width)


@lru_cache(maxsize=1)
def top_plate() -> Sheet:
    r = P.LOBE_R
    b_r, b_f, prong = lobe(B_R, r), lobe(B_F, r), lobe(PRONG, 3.0)
    right = [
        lobe(P.R, r),
        replace(b_r, link=scallop(b_r, b_f, WAIST_TOP)),
        replace(b_f, link=scallop(b_f, prong, SHOULDER)),
        prong,
    ]
    outline = face(belt(mirrored(right, top=bite(*FORK), bottom=bite(*TAIL_NOTCH))))
    holes = [
        *_holes("front_standoff", "standoff; action-camera mount front screws", P.pair(P.F)),
        *_holes("stack_standoff", "standoff", P.quad(P.B)),
        *_holes("rear_standoff", "standoff; GPS and antenna crown screws", P.pair(P.R)),
        *_holes("neck_standoff", "standoff; action-camera mount rear screws", P.pair(P.A1)),
        *_holes("shoulder_standoff", "standoff", P.pair(sizing.SHOULDER)),
    ]
    windows = [feather(y, sx) for y in FEATHER_ROWS for sx in (1, -1)]
    (x0, d0), (x1, d1) = GILL
    windows += [slot((sx * x0, y + d0), (sx * x1, y + d1), FEATHER[2]) for y in GILL_ROWS for sx in (1, -1)]
    windows += [slot((x, y - l / 2 + w / 2), (x, y + l / 2 - w / 2), w) for (x, y), w, l in STRAP_SLOTS]
    windows += [chevron((0.0, y), 9.0, 5.0, 4.4) for y in (*CHEVRON_Y, *TAIL_CHEVRONS)]
    windows.append(rounded_poly(CROWN, 1.2))
    return Sheet("plate_top", P.T_TOP, outline, holes, windows)


PAD_FILLET = 9.0
SCREW_XY = P.MOTOR_CIRCLE_D / 2 * 0.5**0.5  # 6.7: a motor screw is this far along the arm and across it
PAD_BITE = (11.2, 3.0)  # the scoops between the pad's lobes: how far out their centres are, and their radius
ROOT_R = 3.0  # corners of the root's end, beside the core
ROOT_HOLES = ((29.0, 43.0, 57.0), 9.0)  # stations and diameter: between the two bolts, inside the sandwich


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
    belly = hw(sizing.EDGE_U)  # the widest station is one round of this radius, centred on the axis
    (fx, fy), root = _pad_fillet(), hw(sizing.ROOT_U) - ROOT_R
    nodes = [
        lobe((sizing.ROOT_U + ROOT_R, -root), ROOT_R),
        lobe((sizing.EDGE_U, 0.0), belly),
        bite((fx, -fy), PAD_FILLET),  # the taper runs straight into this fillet, and the fillet into the pad
        *pad_nodes(),
        bite((fx, fy), PAD_FILLET),
        lobe((sizing.EDGE_U, 0.0), belly),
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


SHEETS = {"plate_bottom": floor, "plate_mid": clamp, "plate_top": top_plate, "arm": arm, "core": core}
