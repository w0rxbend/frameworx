"""Landing legs: four TPU legs under the motors, so the quad stands on them and not on its battery.

landing_leg  a TPU flange under the motor pad and a hollow raked leg beyond it, in line with the arm.
leg_clamp    a rigid plate under the flange, round the leg's root. Four posts on it pass through the
             flange to the pad, so the motor screws clamp plate, posts and pad solid, and the TPU between
             is only pinched. The screws key the leg against turning. In line with the arm the leg stands
             between two of the screws, as the leads do on the other side.
"""

from math import atan2, cos, degrees, pi, radians, sin, tan

from build123d import Axis, Circle, Plane, loft, make_hull

from swan import gear as G
from swan import geometry as GEO
from swan import params as P
from swan.accessories.base import Accessory, cyl, disc, prism

Z_GROUND = -(G.PAD_T + G.BATTERY[2]) - P.PACK_CLEAR
R_PLATE = 10.6  # round the motor screws
BORE = 4.0  # to see the shaft's end and let the rain out: nothing of a motor reaches below the pad
POST_D = 4.8  # the clamp's posts, round the screws
SQUEEZE = 0.1  # the posts are this much shorter than the flange is thick
FIT = 0.2
RIM = 1.8  # clamp plate round the leg's root


def leg_x(z: float) -> float:
    """The leg's middle at height z, beyond the motor's centre along the arm."""
    return P.LEG_OUT - (z + P.T_FLANGE) * tan(radians(P.LEG_RAKE))


def _holes() -> list[tuple[float, float]]:
    h = P.MOTOR_CIRCLE_D / 2 / 2**0.5
    return [(sx * h, sy * h) for sx in (1, -1) for sy in (1, -1)]


def _hull(d_leg: float):
    return make_hull((disc((0, 0), 2 * R_PLATE) + disc((P.LEG_OUT, 0), d_leg)).edges())


def _cone(z0: float, z1: float, shrink: float):
    """The leg between two heights, `shrink` in from its outside all round."""
    length = -P.T_FLANGE - Z_GROUND

    def section(z):
        d = P.LEG_D[0] + (P.LEG_D[1] - P.LEG_D[0]) * (-P.T_FLANGE - z) / length
        return Plane(origin=(leg_x(z), 0, z)) * Circle(d / 2 - shrink)

    return loft([section(z0), section(z1)])


def leg_local():
    """The leg under a motor at the origin, the arm coming in from -X."""
    part = prism(_hull(P.LEG_D[0]), -P.T_FLANGE, 0.0) + _cone(-P.T_FLANGE + 0.5, Z_GROUND, 0.0)
    part -= _cone(1.0, Z_GROUND + P.LEG_SOLE, P.LEG_WALL)
    part -= cyl(0, 0, -P.T_FLANGE - 1, 1, BORE)
    for xy in _holes():
        part -= cyl(*xy, -P.T_FLANGE - 1, 1, POST_D + 2 * FIT)
    return part


def clamp_local():
    z1 = -P.T_FLANGE
    part = prism(_hull(P.LEG_D[0] + 2 * (FIT + RIM)), z1 - P.T_CLAMP, z1)
    part -= cyl(P.LEG_OUT + P.T_CLAMP / 2 * tan(radians(P.LEG_RAKE)), 0, z1 - P.T_CLAMP - 1, z1 + 1, P.LEG_D[0] + 0.8)
    part -= cyl(0, 0, z1 - P.T_CLAMP - 1, z1 + 1, BORE)
    for xy in _holes():
        part += cyl(*xy, z1 - P.T_CLAMP, -SQUEEZE, POST_D)
        part -= cyl(*xy, z1 - P.T_CLAMP - 1, 1, P.D_M2)
    return part


def placed(local) -> list:
    out = []
    for q in P.QUADS:
        dx, dy = GEO.arm_axes(q)[1]
        out.append(local.rotate(Axis.Z, degrees(atan2(dy, dx))).translate((*P.MOTORS[q], 0)))
    return out


def foot_xy(q: str) -> tuple[float, float]:
    (mx, my), (dx, dy), u = P.MOTORS[q], GEO.arm_axes(q)[1], leg_x(Z_GROUND)
    return (mx + u * dx, my + u * dy)


E_TPU = 40.0  # MPa, TPU 95A at small strain (data-sheet class value, not measured)
AUW = 0.40  # kg, everything on board: an assumption for this check


def buckling_load() -> float:
    """Euler load of one leg along its axis, N: clamped at the flange, free at the foot, at its thin end."""
    d = P.LEG_D[1]
    i = pi / 64 * (d**4 - (d - 2 * P.LEG_WALL) ** 4)
    length = (-P.T_FLANGE - Z_GROUND) / cos(radians(P.LEG_RAKE))
    return pi**2 * E_TPU * i / (4 * length**2)


def static_sag() -> float:
    """mm the feet spread outward under the parked quad's weight, bending alone."""
    d = P.LEG_D[1]
    i = pi / 64 * (d**4 - (d - 2 * P.LEG_WALL) ** 4)
    length = (-P.T_FLANGE - Z_GROUND) / cos(radians(P.LEG_RAKE))
    return AUW * 9.81 / 4 * sin(radians(P.LEG_RAKE)) * length**3 / (3 * E_TPU * i)


def build() -> list[Accessory]:
    legs, clamps = placed(leg_local()), placed(clamp_local())
    share = AUW * 9.81 / 4
    return [
        Accessory(
            "landing_leg",
            "Landing leg",
            legs[0],
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(legs[1:]),
            bridges=45.0,
            overhang=10.0,
            notes="TPU 95A, 4 off; prints upside down on its flange, foot in the air; 3 walls, no infill needed",
            checks=[
                (
                    "stands under the quad",
                    buckling_load() >= 4 * share,
                    f"buckles at {buckling_load():.0f} N against {share:.1f} N parked ({AUW:g} kg assumed)",
                )
            ],
        ),
        Accessory(
            "leg_clamp",
            "Leg clamp plate",
            clamps[0],
            qty=4,
            instances=tuple(clamps[1:]),
            material="PA-CF or PETG-CF",
            color="pacf",
            hardware=f"16x M2x{P.MOTOR_SCREW:g} motor screws",
            notes="Rigid on purpose: the motor screws bear on it. Slide it up over the leg, posts up.",
        ),
    ]
