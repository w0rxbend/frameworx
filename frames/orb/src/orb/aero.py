"""The aerodynamic figures the layout was chosen by. Plain geometry and momentum theory:
they compare layouts and size a battery, they do not replace a flight test.

  blockage()      share of a propeller's working area that has an arm or a finger of the deck under it
  hull_clearance  gap between a blade tip and the widest point of the shell
  frontal_area()  what the body, and the body with its load, show to the air in forward flight: seen from the nose
  hover_power()   ideal and expected electrical power to hover at a given all-up mass
"""

from math import pi, sqrt

from build123d import Axis, Vector
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.outline import circle, face

from orb import payload, profiles, sizing

AIR = 1.225  # kg / m3
HUB_D = 40.0  # the middle of a propeller makes no thrust: what is under it does not count
FIGURE_OF_MERIT = 0.60  # a 7 inch propeller at hover
DRIVE_EFFICIENCY = 0.80  # motor and ESC


def disc_area() -> float:
    """Working area of one propeller, mm2."""
    return pi * (P.PROP_D**2 - HUB_D**2) / 4


def blockage() -> float:
    """Share of one propeller's working area with carbon under it."""
    motor = P.MOTORS["front_right"]
    annulus = face(circle(motor, P.PROP_D)) - face(circle(motor, HUB_D))
    arm = F.SHEETS["arm"]().outline.rotate(Axis.Z, P.ARM_ANGLE).translate(Vector(P.S[0], P.S[1], 0.0))
    under = (arm + profiles._base()) & annulus
    return sum(f.area for f in under.faces()) / disc_area()


def hull_clearance() -> float:
    from orb.accessories import shell

    return sizing.MOTOR_R - P.PROP_D / 2 - shell.R_MAX


def frontal_area() -> dict[str, float]:
    """Silhouette from the nose in cm2: the shell, the arms' roots under it, the top plate and the battery; and the
    same with the load the legs are made for. The legs, the motors, the free arms and the perch are left out. From the
    side the pack shows its length instead of its width, so that view is larger."""
    from orb.accessories import shell

    outer = shell._outer()
    hull = sum((a[0] + b[0]) * (b[1] - a[1]) for a, b in zip(outer, outer[1:], strict=False))  # both sides
    root = 2 * profiles.RB * (P.Z_MID - P.Z_BOTTOM)  # taken as closed: the belly, the arms and the cargo plate's nuts
    top = 2 * profiles.RT * P.T_TOP
    battery = E.BATTERY_SIZE[0] * (E.BATTERY_SIZE[2] + E.PAD_T)
    body = root + hull + top + battery
    load = payload.CRATE[0] * payload.CRATE[2]
    return {
        "root": root / 100,
        "hull": hull / 100,
        "top": top / 100,
        "battery": battery / 100,
        "total": body / 100,
        "load": load / 100,
        "with load": (body + load) / 100,
    }


def hover_power(mass_kg: float) -> tuple[float, float]:
    """(ideal, expected electrical) watts to hover: momentum theory over the four discs."""
    thrust = mass_kg * 9.81
    area = 4 * pi * (P.PROP_D / 2000) ** 2
    ideal = thrust**1.5 / sqrt(2 * AIR * area)
    return ideal, ideal / FIGURE_OF_MERIT / DRIVE_EFFICIENCY


def drag(speed: float, what: str = "total", cd: float = 0.8) -> float:
    """Newtons on the body at `speed` m/s, or on the body "with load", as a blunt barrel (Cd about 0.8)."""
    return 0.5 * AIR * speed**2 * frontal_area()[what] / 1e4 * cd


def report() -> dict:
    return {
        "blockage_percent": round(100 * blockage(), 2),
        "hull_clearance_mm": round(hull_clearance(), 2),
        "rotor_free_radius_mm": round(sizing.MOTOR_R - P.PROP_D / 2, 1),
        "frontal_area_cm2": {k: round(v, 1) for k, v in frontal_area().items()},
        "drag_n_at_15_m_s": round(drag(15.0), 2),
        "drag_with_load_n_at_15_m_s": round(drag(15.0, "with load"), 2),
        "hover_w": {f"{m:g} kg": [round(v) for v in hover_power(m)] for m in (1.5, 2.0, 2.5)},
    }


if __name__ == "__main__":
    import json

    print(json.dumps(report(), indent=1))
