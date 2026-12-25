"""Feet: a TPU pad under the tip of each sandwich leg, on the outer arm bolt.

Four of them are the lowest points of the quad: it stands level and the screw heads under the floor
never meet the ground.

The bolt goes through a foot, but the foot is not in its clamp. An aluminium sleeve as long as the web
is thick runs through it, and a wide washer sits on the sleeve: the bolt pulls head, washer, sleeve and
carbon together, metal on metal, and the washer's rim only keeps the foot from falling off.
"""

from build123d import Axis, Plane, revolve

from stinger.accessories.kit import Accessory, P, cylinder, poly
from stinger.joints import (
    TRAPPED_BORE,
    TRAPPED_RECESS,
    TRAPPED_WEB,
    WASHER_OD,
    WASHER_T,
    Joint,
    seats,
    sleeve_and_washer,
)

RADIUS = 7.0
HEIGHT = 6.0  # the screw head ends 4.45 mm under the floor: 1.5 mm of foot is left to wear down
CHAMFER = 0.6
HEAD_Z = -(TRAPPED_WEB + WASHER_T) - 1.65


def _one(xy):
    section = poly(
        [(0.0, 0.0), (RADIUS, 0.0), (RADIUS, -HEIGHT + CHAMFER), (RADIUS - CHAMFER, -HEIGHT), (0.0, -HEIGHT)]
    )
    body = revolve(Plane.XZ * section, Axis.Z, 360).translate((xy[0], xy[1], 0.0))
    body -= cylinder(*xy, -HEIGHT - 1, 1, TRAPPED_BORE)
    body -= cylinder(*xy, -HEIGHT - 1, -TRAPPED_WEB, TRAPPED_RECESS)
    return body


def joint() -> Joint:
    stack = TRAPPED_WEB + WASHER_T
    return Joint(
        "foot",
        seats(P.quad(P.C), -stack),
        stack + P.Z_DECK,
        "nut",
        arm=True,
        first=("foot_washer", "foot_sleeve"),
        bushes=sleeve_and_washer("foot", 0.0, TRAPPED_WEB),
        traps="foot",
        replaces=("arm_outer",),
        where="outer arm bolts, from below through the feet, nut on the deck",
    )


def build() -> list[Accessory]:
    feet = [_one(p) for p in P.quad(P.C)]
    own = [
        (
            "the feet are the lowest point",
            -HEIGHT < min(-2.6, HEAD_Z) - 1.0,
            f"feet Z {-HEIGHT:.1f}, nose shoe Z -2.6, screw heads Z {HEAD_Z:.2f}",
        ),
        (
            "wall round the washer",
            RADIUS - CHAMFER - TRAPPED_RECESS / 2 >= 1.6,
            f"{RADIUS - CHAMFER - TRAPPED_RECESS / 2:.1f} mm at the ground, washer OD {WASHER_OD:g}",
        ),
    ]
    return [
        Accessory(
            "foot",
            "Foot",
            feet[0],
            bed=(0, 0, 1),
            qty=4,
            checks=own,
            instances=tuple(feet[1:]),
            color="accent",
            joints=(joint(),),
            notes=(
                "One under each leg tip. Push the sleeve through the web, lay the washer on it, then run the outer "
                "arm bolt through both. The bolt must clamp metal on carbon: a foot on its bolt without the sleeve "
                "lets the arm work loose."
            ),
        )
    ]
