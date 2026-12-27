"""Cargo deck and release: what the load is fastened to.

  cargo_plate  a PETG disc under the belly, on four bolts of its own: it comes off without touching an arm, and
               an arm comes off without touching it. It carries a 15 mm grid of captive M3 nuts (the middle
               four make a 30.5 mm square) and four slots for two straps at right angles. A load is
               bolted to it, strapped to it, or hung from the release.
  cargo_keeper a PETG ring under the deck with four feet that stand on the belly. Each foot is a socket over one of
               those bolts' nylocs, so nobody has to reach a spanner into the gap, and no nut can lift, turn or
               fall out, whichever way up the frame lies.
  cargo_hook   a servo release for a slung load. The load's ring sits between two jaws on a 3 mm
               steel pin; a 9 g servo pulls the pin. The jaws carry the load, the servo only
               moves the pin, so a small servo is enough.

Everything hangs inside the 82 mm circle no propeller reaches, under the centre of thrust.
"""

from math import hypot, pi, radians, sin

from build123d import Axis, Cone, Pos, Vector
from stinger import checks as C
from stinger import equipment as E
from stinger import frame as F
from stinger.accessories.kit import (
    D_M3_FREE,
    D_M3_HEAD,
    M3_NUT_AF,
    Accessory,
    P,
    box,
    cylinder,
    disc,
    hex_pocket,
    hexagon,
    hull,
    poly,
    prism,
    prism_x,
    prism_y,
)
from stinger.joints import NYLOC_H, Joint, seats
from stinger.outline import circle, face, slot

from orb import payload as L
from orb import profiles

PETG = "PETG"
PLATE_R = 48.0
PLATE_T = 4.0
GAP = 2.0  # the plate hangs this far under the belly, clear of the stack bolts' heads
BOSS_D = 12.0
SEAT_Z = -3.9  # the heads of its bolts bear here: PETG from there up to the belly
HEAD_H = 1.65
PITCH = 15.0
NUT_H = 2.4  # a plain M3 nut
NUT_FLOOR = 1.2  # PETG under it
FIT_NUT = 0.1  # room on each side of a nut
TAB = (
    2.6,
    0.3,
    0.15,
)  # a nut clicks in under three of these: width, how far each stands into the pocket, its upright lip
STRAP = (40.0, 24.0, 4.0)  # each strap slot: distance from the centre, length, width
Z_TOP = L.CARGO_Z + PLATE_T
BOLTS = profiles.CARGO_BOLTS
KEEPER_H = 2.0  # the ring, up against the deck
KEEPER_RIM = 1.6  # PETG round a puck
SOCKET = (5.0, NYLOC_H + 0.3)  # a foot's radius round the nut, and the height of its socket
ROOF, FOOT_BORE = 1.4, 6.8  # PETG over the nut; from there a cone opens to this bore up to the deck
PLAY = 0.15  # between the keeper and each plate


def grid() -> list[tuple[float, float]]:
    """Where the captive nuts are."""
    out = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) == 2 and abs(j) == 2:  # the plate's own four bolts are there
                continue
            if hypot(i, j) * PITCH > PLATE_R - 4.0 or (abs(i) == 3 or abs(j) == 3):
                continue
            x, y = i * PITCH, j * PITCH
            if abs(i) == 1 and abs(j) == 1:  # the middle four: a 30.5 mm square, like a flight-controller stack
                x, y = i * P.STACK_PITCH / 2, j * P.STACK_PITCH / 2
            out.append((x, y))
    return out


def _tabs(xy, z: float):
    """Three small wedges at the mouth of a nut's pocket, their undersides on a slope that prints, up to height z."""
    width, reach, lip = TAB
    wall = M3_NUT_AF / 2
    section = poly([(wall - reach, z - lip), (wall + 0.5, z - lip - reach - 0.5), (wall + 0.5, z), (wall - reach, z)])
    one = prism_y(section, -width / 2, width / 2)
    return [one.rotate(Axis.Z, a).translate((*xy, 0.0)) for a in (90.0, 210.0, 330.0)]


def grid_nut(xy, up: float = 0.0):
    """A nut of the grid in its pocket, or `up` mm over its floor."""
    z = L.CARGO_Z + NUT_FLOOR + up
    return prism(hexagon((0.0, 0.0), M3_NUT_AF - 2 * FIT_NUT), z, z + NUT_H).translate((*xy, 0.0))


def loose_nuts(plate) -> list:
    """The nuts of the grid that the plate alone lets go: lifted by 1 to 2.6 mm they meet nothing of it."""
    return [xy for xy in grid() if any(C.overlap(plate, grid_nut(xy, up)) < 0.1 for up in (1.0, 1.8, 2.6))]


def nyloc(xy, up: float = 0.0):
    """One of the plate's own nylocs on the belly, or `up` mm over it."""
    return prism(hexagon((0.0, 0.0), M3_NUT_AF - 2 * FIT_NUT), P.Z_ARM + up, P.Z_ARM + up + NYLOC_H).translate(
        (*xy, 0.0)
    )


def _plate():
    part = prism(face(circle((0.0, 0.0), 2 * PLATE_R)), L.CARGO_Z, Z_TOP)
    for xy in BOLTS:
        part += cylinder(*xy, Z_TOP - 0.01, 0.0, BOSS_D)
    for xy in BOLTS:
        part -= cylinder(*xy, L.CARGO_Z - 1, 1, D_M3_FREE)
        part -= cylinder(*xy, L.CARGO_Z - 1, SEAT_Z, D_M3_HEAD)
    for xy in grid():
        part -= cylinder(*xy, L.CARGO_Z - 1, Z_TOP + 1, D_M3_FREE)
        part -= hex_pocket(xy, L.CARGO_Z + NUT_FLOOR, Z_TOP + 1, M3_NUT_AF)
        part += _tabs(xy, Z_TOP)
    r, length, w = STRAP
    h = (length - w) / 2
    for s in (1, -1):
        part -= prism(face(slot((s * r, -h), (s * r, h), w)), L.CARGO_Z - 1, Z_TOP + 1)
        part -= prism(face(slot((-h, s * r), (h, s * r), w)), L.CARGO_Z - 1, Z_TOP + 1)
    return part


# --- release ---------------------------------------------------------------------------------------
FLANGE_T = 4.0
FLANGE = (-21.0, 36.0, -31.0, 8.0)  # x0, x1, y0, y1
MOUNTS = [(-15.0, 0.0), (30.0, 0.0)]  # two nuts of the plate's grid
SERVO_X = 22.0  # the shaft's station; the case runs back from there towards the jaws
SERVO_Z = L.CARGO_Z - FLANGE_T - L.SERVO_BODY[1] / 2 - 0.6
EAR_Y = -(L.HORN_S[0] + L.HORN_S[1]) / 2 + L.SERVO_EAR_S  # puts the horn in the plane of the pin
WALL_T = 3.0
PIN_Z = SERVO_Z - L.HORN_R  # the horn hangs straight down at rest, its link hole level with the pin
PIN_D = 3.0
JAW = (2.0, 5.0, 7.0)  # each jaw: inner face, outer face (distance from the middle), half-width along Y
SWING = 35.0  # degrees the servo turns either side of straight down
ENGAGED = 3.0  # how far the pin sits in the far jaw


def _servo():
    return L.servo_upright().rotate(Axis.X, -90.0).translate(Vector(SERVO_X, EAR_Y, SERVO_Z))


def _hook():
    x0, x1, y0, y1 = FLANGE
    top = L.CARGO_Z
    part = prism(poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 3.0), top - FLANGE_T, top)
    inner, outer, half = JAW
    jaw = poly([(-half, PIN_Z), (half, PIN_Z), (half, top - FLANGE_T + 0.01), (-half, top - FLANGE_T + 0.01)]) + disc(
        (0.0, PIN_Z), 2 * half
    )
    for s in (1, -1):
        part += prism_x(jaw, min(s * inner, s * outer), max(s * inner, s * outer))
    part -= prism_x(disc((0.0, PIN_Z), PIN_D + 0.3), -outer - 1, outer + 1)
    # the servo hangs between two legs of a wall; its ears screw onto them
    l, w, _h = L.SERVO_BODY
    sx1 = SERVO_X + L.SERVO_SHAFT_BACK + 0.2
    sx0 = sx1 - l - 0.4
    bottom = SERVO_Z - w / 2
    xc = SERVO_X + L.SERVO_SHAFT_BACK - l / 2
    span = L.SERVO_EARS[0] / 2 + 1.8
    wall = poly(
        [
            (xc - span, bottom),
            (xc + span, bottom),
            (xc + span, top - FLANGE_T + 0.01),
            (xc - span, top - FLANGE_T + 0.01),
        ]
    )
    wall -= poly([(sx0, bottom - 5), (sx1, bottom - 5), (sx1, top - FLANGE_T + 0.02), (sx0, top - FLANGE_T + 0.02)])
    part += prism_y(wall, EAR_Y - WALL_T, EAR_Y)
    for s in (1, -1):
        part -= prism_y(disc((xc + s * L.SERVO_HOLES / 2, SERVO_Z), 1.7), EAR_Y - WALL_T - 1, EAR_Y + 1)
    for xy in MOUNTS:
        part -= cylinder(*xy, top - FLANGE_T - 1, top + 1, D_M3_FREE)
        part -= cylinder(*xy, top - FLANGE_T - 1, top - FLANGE_T + 1.6, D_M3_HEAD)
    return part


def _keeper():
    """A ring under the deck round the four pucks, and a foot down to the belly over each nyloc. The deck stops it
    above and the belly below; the nut is shut in between the belly and the roof of its foot."""
    z1 = P.Z_MID - PLAY
    z0, foot = z1 - KEEPER_H, P.Z_ARM + PLAY
    arm = box(-P.S[0], -2.2, z0, P.S[0], 2.2, z1)
    part = None
    for k in range(4):
        x, y = profiles.quarter([(0.0, P.S[0] + 2.4)], k)[0]
        bar = arm.rotate(Axis.Z, 90.0 * k).translate((x, y, 0.0))
        part = bar if part is None else part + bar
    for puck, bolt in zip(P.quad(P.S), BOLTS, strict=True):
        part += prism(hull([(puck, profiles.PUCK_D / 2 + KEEPER_RIM), (bolt, SOCKET[0])]), z0, z1)
        part += cylinder(*bolt, foot, z1, 2 * SOCKET[0])
    for puck, bolt in zip(P.quad(P.S), BOLTS, strict=True):
        part -= cylinder(*puck, foot - 1, z1 + 1, profiles.PUCK_D + 0.3)
        part -= cylinder(*bolt, foot, z1 + 1, D_M3_FREE)
        part -= prism(hexagon((0.0, 0.0), M3_NUT_AF), foot - 1, P.Z_ARM + SOCKET[1]).translate((*bolt, 0.0))
        z, r0, r1 = P.Z_ARM + SOCKET[1] + ROOF, D_M3_FREE / 2, FOOT_BORE / 2
        funnel = Pos(*bolt, z) * Cone(r0, r1, r1 - r0, align=E.MIN_Z)
        part -= funnel + cylinder(*bolt, z + r1 - r0, z1 + 1, FOOT_BORE)
    return part


def plate_joint() -> Joint:
    return Joint(
        "cargo_plate",
        seats(BOLTS, SEAT_Z),
        P.Z_ARM - SEAT_Z,
        "nut",
        first=("cargo_plate",),
        where="cargo plate, from below, nut on the belly in its keeper",
    )


def hook_joint() -> Joint:
    seat = L.CARGO_Z - FLANGE_T + 1.6
    return Joint(
        "cargo_hook",
        seats(MOUNTS, seat),
        L.CARGO_Z + NUT_FLOOR - seat,
        "plain_nut",
        first=("cargo_hook", "cargo_plate"),
        size="M3 plain",
        where="cargo release into two of the cargo plate's nuts",
    )


def held_rows(keeper) -> list:
    """The frame may lie on its back while the plate goes on: neither the keeper nor a nut in it may move."""
    deck, belly = F.parts()["plate_mid"], F.parts()["plate_bottom"]
    ways = {"up": (deck, 1.0), "down": (belly, -1.0)}
    free = [w for w, (plate, by) in ways.items() if C.overlap(keeper.translate((0.0, 0.0, by)), plate) < 1.0]
    out = [xy for xy in BOLTS if C.overlap(keeper, nyloc(xy, 1.0)) < 1.0 or C.overlap(keeper, nyloc(xy)) > C.EPS]
    return [
        (
            "the keeper stands between the belly and the deck",
            not free,
            f"free to go {free}" if free else f"pushed 1 mm up or down it meets a plate; {2 * PLAY:g} mm of play",
        ),
        (
            "no nut leaves its socket, whichever way up the frame lies",
            not out,
            f"loose at {out}" if out else "each nyloc, lifted 1 mm off the belly, meets the roof of its foot",
        ),
    ]


def build() -> list[Accessory]:
    plate, hook, servo, keeper = _plate(), _hook(), _servo(), _keeper()
    nuts = grid()
    reach = max(hypot(*xy) for xy in nuts)
    loose = loose_nuts(plate)
    sunk = SEAT_Z - HEAD_H - L.CARGO_Z
    plate_checks = [
        (
            "captive nuts",
            len(nuts) >= 20,
            f"{len(nuts)} M3 nuts on a {PITCH:g} mm grid, a 30.5 mm square in the middle",
        ),
        ("a load lies flat over the screw heads", sunk >= 0.4, f"heads {sunk:.2f} mm inside the plate"),
        ("PETG under every nut", NUT_FLOOR >= 1.2, f"{NUT_FLOOR:.1f} mm"),
        (
            "every nut is held in the plate itself, belly or no belly",
            not loose and all(C.overlap(plate, grid_nut(xy)) < C.EPS for xy in nuts),
            f"let go at {loose}" if loose else f"{len(nuts)} nuts lifted by 1 to 2.6 mm, each meets its three tabs",
        ),
        (
            "the load hangs where no propeller blows",
            reach + 45.0 < L.SHADOW_R * 2**0.5,
            f"rotor-free circle R {L.SHADOW_R:.1f} mm, plate R {PLATE_R:g}",
        ),
        (
            "the plate's bolts are in the grid's gaps",
            all(hypot(x - bx, y - by) > 9.0 for x, y in nuts for bx, by in BOLTS),
            "clear",
        ),
    ]
    turned = C.overlap(keeper, nyloc((0.0, 0.0)).rotate(Axis.Z, 12.0).translate((*BOLTS[0], 0.0)))
    keeper_checks = [
        ("a nut cannot turn in it", turned > 0.2, f"a nut turned 12 deg cuts {turned:.2f} mm3 into the ring"),
        *held_rows(keeper),
    ]
    stroke = 2 * L.HORN_R * sin(radians(SWING))
    need = 2 * JAW[0] + ENGAGED + 1.0
    shared = C.overlap(hook, servo)
    pin = prism_x(disc((0.0, PIN_Z), PIN_D), -JAW[1] - 2, JAW[1] + 2)
    hook_checks = [
        ("servo case hangs between the wall's legs", shared < C.EPS, f"{shared:.3f} mm3 shared with the servo"),
        (
            "pin passes both jaws",
            C.overlap(hook, pin) < C.EPS,
            f"{PIN_D:g} mm pin, {2 * JAW[0]:g} mm slot for the load's ring",
        ),
        ("the servo's stroke pulls the pin clear", stroke >= need, f"stroke {stroke:.1f} mm, needed {need:.1f} mm"),
        ("mounts on two nuts of the cargo plate", all(xy in nuts for xy in MOUNTS), f"at {MOUNTS}"),
        (
            "hangs above the feet",
            PIN_Z - JAW[2] > L.FEET_Z + 15.0,
            f"jaws to Z {PIN_Z - JAW[2]:.1f}, feet Z {L.FEET_Z:g}",
        ),
    ]
    return [
        Accessory(
            "cargo_plate",
            "Cargo plate",
            plate,
            material=PETG,
            color="petg",
            holds=("cargo",),
            checks=plate_checks,
            ceilings=4 * pi / 4 * (D_M3_HEAD**2 - D_M3_FREE**2) + 1.0,  # the shelf each head bears on
            overhang=8.0,
            joints=(plate_joint(),),
            hardware=f"{len(nuts)}x M3 nut in the grid",
            notes=(
                "PETG or ASA, 4 perimeters, 40 % infill. Press an M3 nut into every pocket from above until it clicks "
                "in under the three tabs at its mouth; if one is stiff, pull it in with a screw from below. The "
                "plate's own four bolts hold nothing else. Bolt a load "
                "on from below, or strap it through the four slots."
            ),
        ),
        Accessory(
            "cargo_keeper",
            "Cargo-nut keeper",
            keeper,
            bed=(0, 0, 1),
            material=PETG,
            color="petg",
            checks=keeper_checks,
            notes=(
                "Press an M3 nyloc into each foot, then set it on the belly round the four pucks, feet down, before "
                "the deck goes on. Belly and deck then shut it in with its nuts, and the cargo plate goes on and comes "
                "off with a key from below, whichever way up the frame lies. Print it ring down, feet up, solid."
            ),
        ),
        Accessory(
            "cargo_hook",
            "Cargo release (servo hook)",
            hook,
            bed=(0, 0, 1),
            material=PETG,
            color="petg",
            holds=("cargo",),
            wears={"cargo": servo},  # it takes the bolted load's place: what it carries itself is the servo
            in_assembly=False,
            checks=hook_checks,
            ceilings=8.0,
            overhang=18.0,
            joints=(hook_joint(),),
            needs=("cargo_plate",),
            hardware="9 g servo with its screws, 3 mm x 30 mm steel pin, 1 mm wire link",
            notes=(
                "PETG or ASA, flange on the bed. The servo drops in between the two legs, shaft outwards. Link the "
                "horn's outer hole to the pin with a Z-bend of 1 mm wire. Hang the load's ring between the jaws "
                "and push the pin through; the servo pulls it to let go."
            ),
        ),
    ]
