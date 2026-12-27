"""Legs: four TPU struts, one under each finger of the belly.

They lift the belly 60 mm off the ground, so a 45 mm load bolted under it lands on the legs and not on itself. Each
hangs on one bolt, the outer one of its arm, which comes down from the deck; a peg in a hole of the belly keeps it from
turning. The bolt does not squeeze the leg: below the belly it runs through an aluminium sleeve as long as the roof of
the leg is thick, then a wide washer, then a nyloc. The washer clamps on the sleeve and only its rim holds the leg up.
Washer and nyloc slide into the leg from the side. A leg stands entirely under the finger of the plates that holds
its arm, so it adds nothing to what the propeller above it has to blow past.
"""

from math import hypot

from build123d import Axis
from stinger.accessories.kit import Accessory, P, box, cylinder, poly, prism_y
from stinger.joints import DOWN, Bush, Joint, seats

from orb import payload, profiles, sizing

WIDTH = 2 * sizing.LEG_R  # as wide as the finger above it
HEIGHT = -payload.FEET_Z
ROOF = 2.4  # TPU between the washer and the belly: the sleeve is as long
SLEEVE = (7.0, 4.3)  # aluminium spacer for an M4: outside, bore
WASHER = (12.0, 1.0)  # DIN 9021 M4
NUT = (7.3, 5.3)  # slot for an M4 nyloc: across flats, height
SLOT = (WASHER[0] + 0.4, WASHER[1] + 0.4)
D_M4_FREE = 4.5
PEG_H = 3.4  # into the 4 mm belly
S_R = hypot(*P.S)  # the stack bolt is this far out along the diagonal
R_BOLT, R_PEG = S_R + P.ARM_BOLT_U[1], S_R + sizing.LEG_PEG_U
# side view along the diagonal, as (distance from the centre, z)
OUTLINE = [
    (R_BOLT + r, z)
    for r, z in (
        (-15.2, 0.0),
        (-15.2, -3.6),
        (-8.2, -13.0),
        (-0.6, -34.0),
        (5.0, -HEIGHT),
        (13.0, -HEIGHT),
        (13.0, -HEIGHT + 5.0),
        (10.0, -30.0),
        (8.6, -10.0),
        (8.2, 0.0),
    )
]
WINDOWS = [  # between the two flanges of the strut
    ([(-4.4, -15.0), (4.9, -15.0), (6.2, -30.0), (2.6, -32.0)], 1.4),
    ([(3.3, -35.4), (6.6, -33.6), (8.4, -44.0), (6.4, -45.4)], 0.9),
]


def _leg():
    """The leg under the +X axis; `build` turns it onto a diagonal."""
    part = prism_y(poly(OUTLINE, 1.0), -WIDTH / 2, WIDTH / 2)
    for corners, r in WINDOWS:
        part -= prism_y(poly([(R_BOLT + a, z) for a, z in corners[::-1]], r), -WIDTH, WIDTH)
    part += cylinder(R_PEG, 0.0, -0.01, PEG_H, profiles.PEG_D - 0.2)
    af, h = NUT
    ww, wh = SLOT
    low = -ROOF - wh - h
    part -= cylinder(R_BOLT, 0.0, P.Z_DECK - joint().length - 1.0, 1.0, D_M4_FREE)
    part -= cylinder(R_BOLT, 0.0, -ROOF - 0.1, 1.0, SLEEVE[0] + 0.2)
    part -= box(R_BOLT - ww / 2, -ww / 2, -ROOF - wh, R_BOLT + ww / 2, WIDTH / 2 + 1, -ROOF)
    part -= box(R_BOLT - af / 2, -af / 2, low, R_BOLT + af / 2, WIDTH / 2 + 1, -ROOF)
    return part


def joint() -> Joint:
    floor = P.Z_DECK - P.Z_BOTTOM
    end = floor + ROOF
    return Joint(
        "leg",
        seats(P.quad(P.C), P.Z_DECK),
        end + WASHER[1],
        "arm_nut",
        axis=DOWN,
        arm=True,
        size="M4",
        last=("leg_sleeve", "leg_washer"),
        bushes=(
            Bush(
                "leg_sleeve",
                floor,
                end,
                *SLEEVE,
                f"aluminium spacer, OD {SLEEVE[0]:g} / ID {SLEEVE[1]:g} x {ROOF:g} mm",
            ),
            Bush("leg_washer", end, end + WASHER[1], WASHER[0], SLEEVE[1], "steel washer, 12 mm x 1 (DIN 9021 M4)"),
        ),
        traps="leg",
        replaces=("arm_outer",),
        where="outer arm bolts, from the deck down into the legs",
    )


def build() -> list[Accessory]:
    legs = [_leg().rotate(Axis.Z, 45.0 + 90.0 * k) for k in range(4)]
    load = payload.CARGO_Z - payload.CRATE[2]
    slot = min(OUTLINE[-1][0] - R_BOLT, R_BOLT - OUTLINE[0][0]) - SLOT[0] / 2
    foot = (OUTLINE[4][0] + OUTLINE[5][0]) / 2
    peg = (R_BOLT - R_PEG, profiles.PEG_D - 0.2)
    own = [
        (
            "a 45 mm load lands on the legs, not on itself",
            payload.FEET_Z <= load - 5.0,
            f"feet Z {payload.FEET_Z:g}, load to Z {load:g}",
        ),
        (
            "stands under its arm's finger",
            WIDTH <= 2 * sizing.LEG_R,
            f"{WIDTH:g} mm wide under a {2 * sizing.LEG_R:g} mm finger",
        ),
        ("wall round the washer's slot", slot >= 1.6, f"{slot:.1f} mm at the thinnest"),
        (
            "a peg keeps it from turning",
            PEG_H < P.T_BOTTOM and peg[0] >= 10.0,
            f"{peg[1]:g} mm, {peg[0]:g} mm from the bolt",
        ),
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
                "Print it lying on the side without the nut slot, 4 perimeters, 40 % infill or more. Drop the sleeve "
                "into the hole of the roof, slide the washer and under it the nyloc in from the side, set the peg into "
                "the belly, then run the arm bolt down into them from the deck. The bolt must clamp on the sleeve: "
                "without it the TPU creeps and the arm works loose."
            ),
        )
    ]
