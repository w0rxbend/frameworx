"""Claw: the arm guard for Hornet's pointed arm tip.

Same idea as Stinger's guard (floor, wall, small lip, motor screws bearing on carbon, not on
TPU), drawn round the teardrop pad and built up to a thick bumper at the point.
"""

from build123d import Axis, Plane, Vector
from stinger import frame as F
from stinger import motors
from stinger.accessories.arm_guard import HEAD_HOLE, REACH, VENT
from stinger.accessories.kit import FIT, Accessory, P, box, cylinder, hull, prism

from hornet import profiles

WALL_T = 2.4
TIP_EXTRA = 2.2  # extra TPU at the point: that is where the arm meets the ground first
FLOOR_T = 2.0
LIP = 0.9
LIP_T = 1.1


def _teardrop(grow_pad: float, grow_tip: float):
    c, tip = (P.ARM_LEN, 0.0), (P.ARM_LEN + profiles.TIP_REACH, 0.0)
    return hull([(c, P.MOTOR_PAD_R + grow_pad), (tip, max(profiles.TIP_R + grow_tip, 0.5))])


def _local():
    """The claw in arm coordinates: arm underside at Z = 0, motor centre at (ARM_LEN, 0)."""
    c = (P.ARM_LEN, 0.0)
    top = P.T_ARM + FIT + LIP_T
    shell = prism(_teardrop(FIT + WALL_T, FIT + WALL_T + TIP_EXTRA), -FLOOR_T, top)
    shell -= prism(_teardrop(FIT, FIT), 0.0, P.T_ARM + FIT)  # the arm itself
    shell -= prism(_teardrop(FIT - LIP, FIT - LIP), P.T_ARM, top + 1)  # opening inside the lip
    reach = P.MOTOR_PAD_R + profiles.TIP_REACH + 10
    part = shell & box(c[0] - REACH, -reach, -FLOOR_T - 1, c[0] + reach, reach, top + 1)
    part -= cylinder(*c, -FLOOR_T - 1, 1, VENT)
    for xy in F.motor_bolts(c):
        part -= cylinder(*xy, -FLOOR_T - 1, 1, HEAD_HOLE)
    return part


def _place(part, name: str):
    out = part.rotate(Axis.Z, P.ARM_ANGLE).translate(Vector(P.S[0], P.S[1], P.Z_ARM))
    if "left" in name:
        out = out.mirror(Plane.YZ)
    if "rear" in name:
        out = out.mirror(Plane.XZ)
    return out


def build() -> list[Accessory]:
    local = _local()
    placed = {name: _place(local, name) for name in P.MOTORS}
    drawn, inner, out = motors.fitted(), P.MOTOR_PAD_R + FIT - LIP, P.MOTOR_PAD_R + FIT + WALL_T
    foot, bell = max(m.foot_r for m in drawn), max(m.bell_d for m in drawn) / 2
    own = [
        (f"lip clears a {2 * foot:g} mm motor foot", inner - foot >= 0.5, f"{inner - foot:.2f} mm radial gap"),
        (
            "stands further out than the bell",
            out > bell,
            f"{out:.1f} mm from the motor's axis, a {2 * bell:g} mm bell {bell:.1f}",
        ),
        ("TPU at the point", WALL_T + TIP_EXTRA >= 4.0, f"{WALL_T + TIP_EXTRA:.1f} mm"),
    ]
    return [
        Accessory(
            "claw",
            "Claw (arm guard)",
            placed["front_right"],
            qty=4,
            checks=own,
            ceilings=130.0,
            color="accent",
            instances=tuple(v for k, v in placed.items() if k != "front_right"),
            notes=(
                "Stretch it over the arm tip before the motor goes on: the lip snaps over the pad edge and the "
                "floor keys onto the screw heads. The motor screws stay as in the parts list."
            ),
        )
    ]
