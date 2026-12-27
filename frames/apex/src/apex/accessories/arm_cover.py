"""Arm cover: a TPU channel over each arm, from the plates' edge to the motor. The leads leave the motor on top of
the arm, between two of its screws, and run inside to the port at the body's foot. Lips under the arm's edges hold
it on, and nothing of it hangs below the arm. At the body end the leads climb the press plate's edge, so the channel
is as much deeper as that plate is thick."""

from build123d import Kind, offset

from apex.accessories.base import Accessory, P, prism
from apex.geometry import strip
from apex.motorfit import M3

WALL, ROOF, LIP = 1.4, 1.4, 0.9
CHANNEL = P.T_PRESS + M3.sleeve[1] + 0.2  # the sleeve round the three leads, on top of the press plate's step
U0 = P.U_CLAMP + P.W_CLAMP / 2 + 2.0  # the ends grow by the wall: up to the press plate ...
U1 = P.U_MOTOR - M3.guard[2] - 0.5 - WALL - 0.25  # ... and just short of the two arms some feet carry by the leads


def _one(q: str):
    arm, long = strip(q, U0, U1), strip(q, U0 - 5, U1 + 5)
    part = prism(offset(arm, WALL + 0.25, kind=Kind.INTERSECTION), P.Z_ARM - 1.0, P.Z_PRESS + CHANNEL + ROOF)
    # the arm's own room, open at both ends, so it slides on along the arm
    part -= prism(offset(long, 0.25, kind=Kind.INTERSECTION), P.Z_ARM - 0.01, P.Z_PRESS + 0.01)
    part -= prism(offset(long, -1.0, kind=Kind.INTERSECTION), P.Z_PRESS - 0.01, P.Z_PRESS + CHANNEL)
    part -= prism(offset(long, -LIP, kind=Kind.INTERSECTION), P.Z_ARM - 1.1, P.Z_ARM + 0.01)
    return part


def build() -> list[Accessory]:
    parts = [_one(q) for q in P.QUADS]
    wide = P.W_MIN - 2.0
    return [
        Accessory(
            "arm_cover",
            "Arm cover (wire channel)",
            parts[0],
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(parts[1:]),
            color="shell",
            bridges=80.0,
            overhang=120.0,
            checks=[
                (
                    "wire channel",
                    CHANNEL >= P.T_PRESS + M3.sleeve[1] and wide >= M3.sleeve[0],
                    f"{CHANNEL:g} mm deep, {wide:g} mm wide or more",
                )
            ],
            notes=(
                "Prints on its roof; its 0.9 mm lips print as short bridges. Lay the leads along the arm and spread "
                "it over them from above, before the body goes on."
            ),
        )
    ]
