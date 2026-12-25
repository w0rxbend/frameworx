"""Chin bar: a TPU bumper round the nose edge of the floor, ahead of the vision camera.

The turret's lens looks past the nose, so without this it is the first thing a wall meets. The bar
stands in front of the carbon nose and leans on it: a hit goes into the floor's edge, not into the
turret. Its two ears go under the nose standoffs, between the floor and the front talons, on the
talons' own bolts. It stays above the camera's view.
"""

from stinger.accessories.kit import D_M3_FREE, FIT, Accessory, P, box, cylinder, face, poly, prism
from stinger.outline import rounded_poly

from raptor import profiles, sizing
from raptor.accessories.talon import CHIN_T, THICK

TOP = P.Z_DECK - 0.5
FRONT_T = 5.7  # ahead of the carbon
SIDE_T = 3.0
EAR_IN = 23.5  # inner edge of the ears: outside the turret's servo wall
BACK_Y = sizing.NOSE[1] + THICK / 2 + 0.3  # the band starts ahead of the talons' lips
TONGUE = (24.5, 114.7 + 2.0, -0.2)  # the turret bracket's tongue passes here: X from, Y from, Z up to
OVERLAP = 10.0  # how far along Y the ears reach back


def _outline(grow: float, front: float):
    """The floor's nose, grown sideways by `grow` and forward by `front`."""
    x, y = profiles.BODY_HALF + grow, profiles.NOSE_Y + front
    return face(rounded_poly([(-x, 60.0), (x, 60.0), (x, y), (-x, y)], profiles.CORNER + min(grow, front)))


def bar():
    band = _outline(FIT + SIDE_T, FIT + FRONT_T) - _outline(FIT, FIT)
    band -= poly([(-99, 0), (99, 0), (99, BACK_Y), (-99, BACK_Y)])
    part = prism(band, -CHIN_T, TOP)
    x1 = profiles.BODY_HALF + FIT + SIDE_T
    y0 = sizing.NOSE[1] - THICK / 2
    for sx in (1, -1):
        a, b = sorted((sx * EAR_IN, sx * (profiles.BODY_HALF - 0.3)))
        part += box(a, y0, -CHIN_T, b, BACK_Y + 0.01, 0.0)
        a, b = sorted((sx * EAR_IN, sx * x1))
        part += box(a, BACK_Y, -CHIN_T, b, BACK_Y + 2.4, 0.0) & prism(_outline(FIT + SIDE_T, 0.0), -9, 9)
        part -= cylinder(sx * sizing.NOSE[0], sizing.NOSE[1], -9, 9, D_M3_FREE)
    x, y, z = TONGUE
    part -= box(x, y, -9, 35.6, profiles.NOSE_Y + 0.1, z + 0.2 + FIT)
    return part


def build() -> list[Accessory]:
    part = bar()
    return [
        Accessory(
            "chin_bar",
            "Chin bar",
            part,
            color="accent",
            ceilings=20.0,
            hardware="held by the front talons' two bolts",
            notes=(
                "Print it flat, ears down. Hook it round the nose of the floor, then bolt the front talons on: "
                "their flanges hold its ears against the carbon."
            ),
        )
    ]
