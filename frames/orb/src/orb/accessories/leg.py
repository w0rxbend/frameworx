"""Legs: four TPU struts, one under each finger of the base.

They lift the base 60 mm off the ground, so a 45 mm load bolted under it lands on the legs
and not on itself. Each hangs on the two outer bolts of an arm, which come down from the deck.
Neither bolt squeezes the leg: below the base each runs through an aluminium sleeve as long as
the leg's roof is thick, then a wide washer, then a nyloc. The washer clamps on the sleeve and
only its rim holds the leg up. Washers and nylocs slide into the leg from the side. A leg stands entirely under its arm,
so it adds nothing to what the propeller above it has to blow past.
"""

from build123d import Axis
from stinger.accessories.kit import D_M3_FREE, Accessory, P, box, cylinder, poly, prism_y
from stinger.joints import (
    DOWN,
    TRAPPED_BORE,
    TRAPPED_WEB,
    WASHER_OD,
    WASHER_T,
    Joint,
    seats,
    sleeve_and_washer,
)

from orb import payload, profiles, sizing

WIDTH = 2 * sizing.LEG_R  # as wide as the finger above it
HEIGHT = -payload.FEET_Z
NUT = (5.7, 4.3)  # nyloc: across flats, height of its slot
WASHER = (WASHER_OD + 0.4, WASHER_T + 0.4)  # width and height of the slot above it, for the washer
ROOF = TRAPPED_WEB  # TPU between a washer and the base: the sleeve is as long
BOLTS = (sizing.LEG_BOLT_U, sizing.ARM_BOLT_U[1])
S_R = (P.S[0] ** 2 + P.S[1] ** 2) ** 0.5  # the stack bolt is this far out along the diagonal
# side view along the diagonal, as (distance from the centre, z)
OUTLINE = [
    (82.0, 0.0),
    (82.0, -10.5),
    (90.0, -12.5),
    (97.0, -30.0),
    (105.0, -HEIGHT),
    (114.0, -HEIGHT),
    (114.0, -HEIGHT + 6.0),
    (111.5, -30.0),
    (109.4, -9.0),
    (108.6, 0.0),
]


def _leg():
    """The leg under the +X axis; `build` turns it onto a diagonal."""
    part = prism_y(poly(OUTLINE, 1.0), -WIDTH / 2, WIDTH / 2)
    af, h = NUT
    ww, wh = WASHER
    for u in BOLTS:
        r = S_R + u
        part -= cylinder(r, 0.0, -ROOF - wh - h - 2.0, 1.0, D_M3_FREE)
        part -= cylinder(r, 0.0, -ROOF - 0.1, 1.0, TRAPPED_BORE)
        part -= box(r - ww / 2, -ww / 2, -ROOF - wh, r + ww / 2, WIDTH / 2 + 1, -ROOF)
        part -= box(r - af / 2, -af / 2, -ROOF - wh - h, r + af / 2, WIDTH / 2 + 1, -ROOF)
    return part


def joint() -> Joint:
    floor = P.Z_DECK - P.Z_BOTTOM
    return Joint(
        "leg",
        seats([*P.quad(profiles.LEG_BOLT), *P.quad(P.C)], P.Z_DECK),
        floor + TRAPPED_WEB + WASHER_T,
        "nut",
        axis=DOWN,
        arm=True,
        last=("leg_sleeve", "leg_washer"),
        bushes=sleeve_and_washer("leg", floor, TRAPPED_WEB, washer_first=False),
        traps="leg",
        replaces=("arm_outer",),
        where="outer arm bolts, from the deck down into the legs",
    )


def build() -> list[Accessory]:
    legs = [_leg().rotate(Axis.Z, 45.0 + 90.0 * k) for k in range(4)]
    load = payload.CARGO_Z - payload.CRATE[2]
    wall = min(S_R + BOLTS[0] - WASHER[0] / 2 - OUTLINE[0][0], OUTLINE[-1][0] - S_R - BOLTS[1] - WASHER[0] / 2)
    web = BOLTS[1] - BOLTS[0] - WASHER[0]
    foot = (OUTLINE[4][0] + OUTLINE[5][0]) / 2
    own = [
        (
            "a 45 mm load lands on the legs, not on itself",
            payload.FEET_Z <= load - 5.0,
            f"feet Z {payload.FEET_Z:g}, load to Z {load:g}",
        ),
        (
            "stands under its arm",
            WIDTH <= 2 * P.arm_half_width(BOLTS[0]),
            f"{WIDTH:g} mm wide under a {2 * P.arm_half_width(BOLTS[0]):.1f} mm arm",
        ),
        ("wall round the washers' slots", min(wall, web) >= 1.6, f"{min(wall, web):.1f} mm at the thinnest"),
        ("stance", foot > sizing.BODY_R, f"feet on a {2 * foot:.0f} mm circle, {foot * 2**0.5:.0f} mm apart"),
    ]
    return [
        Accessory(
            "leg",
            "Landing leg",
            legs[0],
            bed=(2**-0.5, -(2**-0.5), 0.0),
            qty=4,
            checks=own,
            instances=tuple(legs[1:]),
            ceilings=10.0,
            overhang=24.0,
            joints=(joint(),),
            notes=(
                "Print it lying on the side without the nut slots, 4 perimeters, 40 % infill or more. Drop a sleeve "
                "into each hole of the roof, slide a washer and under it a nyloc in from the side, then run the arm "
                "bolts down into them from the deck. The bolts must clamp on the sleeves: without them the TPU creeps "
                "and the arm works loose."
            ),
        )
    ]
