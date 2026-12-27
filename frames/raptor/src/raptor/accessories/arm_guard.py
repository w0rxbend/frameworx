"""Arm guard: a TPU cap round the motor end of an arm, cut to the pad's four lobes.

A floor under the motor pad, a wall that follows its edge and a small lip over the tip of each lobe, outside the
motor's foot and under its bell. The lobes key it, so it cannot turn. The motor screws do not clamp it: their heads
sit in clearance holes in the floor, straight on the carbon.
"""

from math import hypot

from stinger import frame as F
from stinger import motors
from stinger.accessories import arm_guard as engine
from stinger.accessories.kit import FIT, WALL, Accessory, P, belt, box, cylinder, disc, face, prism

from raptor import profiles, sizing

WALL_T = 2.0
FLOOR_T = 1.6
LIP_T = 1.2
FOOT_R = max(m.foot_r for m in motors.fitted())  # how far the foot of a 28xx motor reaches
GAP = 0.5  # between it and the lips
REACH = profiles.SCREW_XY + engine.HEAD_HOLE / 2 + WALL  # from the arm's tip back to this far behind the motor's
# centre: past the inner lobes' screws, with a wall
LIP = sizing.PAD_R + FIT - (FOOT_R + GAP)  # how far each lip reaches in over its lobe


def _local():
    c = (P.ARM_LEN, 0.0)
    outer, inner = (face(belt(profiles.pad_nodes(FIT + t))) for t in (WALL_T, 0.0))
    top = P.T_ARM + FIT
    part = prism(outer, -FLOOR_T, top + LIP_T) - prism(inner, 0.0, top)
    part -= prism(disc(c, 2 * (FOOT_R + GAP)), P.T_ARM - 0.1, top + LIP_T + 1)
    part -= prism(face(belt(profiles.pad_nodes(FIT - LIP))), top - 0.01, top + LIP_T + 1)
    part -= box(0.0, -40.0, 0.0, c[0] - profiles.SCREW_XY, 40.0, top + LIP_T + 1)  # open towards the arm
    part &= box(c[0] - REACH, -40.0, -FLOOR_T - 1, c[0] + 40.0, 40.0, top + LIP_T + 1)
    part -= cylinder(*c, -FLOOR_T - 1, 1, engine.VENT)
    for xy in F.motor_bolts(c):
        part -= cylinder(*xy, -FLOOR_T - 1, 1, engine.HEAD_HOLE)
    return part


def build() -> list[Accessory]:
    local = _local()
    placed = {name: engine._place(local, name) for name in P.MOTORS}
    corner = [e.center() for e in local.edges() if e.center().Z > P.T_ARM + FIT + 0.05]
    gap = min(hypot(p.X - P.ARM_LEN, p.Y) for p in corner) - FOOT_R
    under = min(m.bell_z for m in motors.fitted()) - FIT - LIP_T
    own = [
        (f"lips clear a {2 * FOOT_R:g} mm motor foot", gap >= GAP - 0.01, f"{gap:.2f} mm radial gap"),
        ("lips stay under the turning bell", under >= 1.0, f"{under:.1f} mm between the two"),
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
