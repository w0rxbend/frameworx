"""Arm guard: a TPU cap round the motor end of an arm, cut to the pad's four lobes.

A floor under the motor pad, a wall that follows its edge and a small lip over the tip of each lobe, outside the
motor's base. The lobes key it, so it cannot turn. The motor screws do not clamp it: their heads sit in clearance
holes in the floor, straight on the carbon.
"""

from math import hypot

from stinger import frame as F
from stinger.accessories import arm_guard as engine
from stinger.accessories.kit import FIT, Accessory, P, belt, box, cylinder, disc, face, prism

from orb import profiles, sizing

WALL_T = 1.6
FLOOR_T = 1.2
LIP_T = 1.1
MOTOR_BASE_D = 34.6  # a 28xx motor
GAP = 0.5  # between its base and the lips
REACH = 14.6  # from the arm's tip back to this far behind the motor's centre: past the inner lobes' screws, with a wall
VENT = 16.8  # as wide as the bore in the pad
LIP = sizing.PAD_R + FIT - (MOTOR_BASE_D / 2 + GAP)  # how far each lip reaches in over its lobe


def _local():
    c = (P.ARM_LEN, 0.0)
    outer, inner = (face(belt(profiles.pad_nodes(FIT + t))) for t in (WALL_T, 0.0))
    top = P.T_ARM + FIT
    part = prism(outer, -FLOOR_T, top + LIP_T) - prism(inner, 0.0, top)
    part -= prism(disc(c, MOTOR_BASE_D + 2 * GAP), P.T_ARM - 0.1, top + LIP_T + 1)
    part -= prism(face(belt(profiles.pad_nodes(FIT - LIP))), top - 0.01, top + LIP_T + 1)
    part -= box(0.0, -40.0, 0.0, c[0] - P.MOTOR_PATTERN / 2, 40.0, top + LIP_T + 1)  # open towards the arm
    part &= box(c[0] - REACH, -40.0, -FLOOR_T - 1, c[0] + 40.0, 40.0, top + LIP_T + 1)
    part -= cylinder(*c, -FLOOR_T - 1, 1, VENT)
    for xy in F.motor_bolts(c):
        part -= cylinder(*xy, -FLOOR_T - 1, 1, engine.HEAD_HOLE)
    return part


def build() -> list[Accessory]:
    local = _local()
    placed = {name: engine._place(local, name) for name in P.MOTORS}
    corner = [e.center() for e in local.edges() if e.center().Z > P.T_ARM + FIT + 0.05]
    gap = min(hypot(p.X - P.ARM_LEN, p.Y) for p in corner) - MOTOR_BASE_D / 2
    own = [
        (f"lips clear a {MOTOR_BASE_D:g} mm motor base", gap >= GAP - 0.01, f"{gap:.2f} mm radial gap"),
        ("a lip holds every lobe it reaches", LIP >= 0.7, f"{LIP:.2f} mm over the pad's edge"),
        (
            "screw heads bear on carbon, not TPU",
            engine.HEAD_HOLE >= 6.5,
            f"{engine.HEAD_HOLE} mm holes round the heads",
        ),
    ]
    return [
        Accessory(
            "arm_guard",
            "Arm guard",
            placed["front_right"],
            qty=4,
            checks=own,
            ceilings=4 * 8.0 * LIP,
            instances=tuple(v for k, v in placed.items() if k != "front_right"),
            notes=(
                "Stretch it over the arm tip before the motor goes on: the lips snap over the lobes of the pad "
                "and the floor keys onto the screw heads. The motor screws stay as in the parts list."
            ),
        )
    ]
