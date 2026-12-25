"""Talons: four landing legs, one under each corner of the body.

The quad stands 45 mm off the ground, so the turret never touches it: it hangs lowest, 39.4 mm down,
on its way to looking straight down. Each leg hangs on one bolt, the one that already holds a
corner standoff, and a lip up the side of the floor stops it turning. The profile is the
same through the whole 12 mm: it prints lying on its side with nothing overhanging.
"""

from functools import lru_cache
from math import cos, radians, sin

from stinger.accessories.kit import D_M3_FREE, D_M3_HEAD, FIT, Accessory, P, cylinder, mirror_x, poly, prism_y
from stinger.joints import Joint, seats

from raptor import payload, profiles, sizing

HEIGHT = 45.0
THICK = 12.0
FLANGE_T = 4.0
UNDER_HEAD = 2.0
CHIN_T = 2.0  # the chin bar's ears lie between the front talons and the floor
LIP_T, LIP_H = 2.4, 6.0
INNER_X = profiles.BODY_HALF - 0.8  # the leg starts here: outside the servo, under the edge of the floor
# the claw below the flange, as (distance outboard of INNER_X, z): outer edge top to bottom, then inner edge back up
OUTER = [(9.3, -12.0), (13.3, -28.0), (15.3, -40.0), (15.3, -HEIGHT)]
INNER = [(9.3, -HEIGHT), (6.3, -38.0), (2.3, -28.0), (0.0, -14.0), (0.0, -FLANGE_T)]


def _leg(bolt, drop: float = 0.0):
    """`drop`: how far under the floor the flange starts."""
    xb, yb = bolt
    xe = profiles.BODY_HALF + FIT
    points = [
        (xb - 6.5, -drop),
        (xb - 6.5, -drop - FLANGE_T),
        *[(INNER_X + dx, z) for dx, z in reversed(INNER)],
        *[(INNER_X + dx, z) for dx, z in reversed(OUTER)],
        (xe + LIP_T, -2.0),
        (xe + LIP_T, LIP_H),
        (xe, LIP_H),
        (xe, -drop),
    ]
    profile = poly(points, 1.0)
    # the corner the floor's edge sits in stays sharp
    profile -= poly([(xe - 2.0, -drop), (xe, -drop), (xe, 2.0 - drop), (xe - 2.0, 2.0 - drop)])
    part = prism_y(profile, yb - THICK / 2, yb + THICK / 2)
    part -= cylinder(xb, yb, -drop - FLANGE_T - 1, 1, D_M3_FREE)
    part -= cylinder(xb, yb, -drop - FLANGE_T - 1, -drop - UNDER_HEAD, D_M3_HEAD)
    return part


def joint(tag: str, points, drop: float) -> Joint:
    under = UNDER_HEAD + drop
    return Joint(
        f"talon_{tag}",
        seats(points, -under),
        under + P.Z_DECK - P.Z_BOTTOM,
        "standoff",
        into="standoff_",
        first=(f"talon_{tag}", "chin_bar") if drop else (f"talon_{tag}",),
        replaces=("nose_standoff" if tag == "front" else "rear_standoff",),
        covered_by=("battery", "servo", "cv_camera", "turret_cradle", "turret_spacer"),
        where=f"{'nose' if tag == 'front' else 'tail'} standoffs, from below through the {tag} talons"
        + (" and the chin bar, before the turret's servo goes in" if drop else ""),
    )


@lru_cache(maxsize=1)
def turret_reach() -> tuple[float, float]:
    """(lowest Z the cradle and its camera get to anywhere in their travel, the tilt they do it at)."""
    from raptor.accessories import turret

    lo, hi = payload.TILT_RANGE
    moving = (turret.cradle_local(), payload.cv_camera_local())
    points = [v for part in moving for v in part.tessellate(0.05, 0.1)[0]]
    out = []
    for k in range(int(hi - lo) + 1):
        a = radians(lo + k)
        out.append((payload.TILT_Z + min(v.Y * sin(a) + v.Z * cos(a) for v in points), lo + k))
    return min(out)


def build() -> list[Accessory]:
    reach, at = turret_reach()
    out = []
    for tag, bolt, drop in (("front", sizing.NOSE, CHIN_T), ("rear", P.R, 0.0)):
        right = _leg(bolt, drop)
        foot = profiles.BODY_HALF - 0.8 + (OUTER[-1][0] + INNER[0][0]) / 2
        own = [
            (
                "keeps the turret off the ground",
                -HEIGHT <= reach - 5.0,
                f"feet Z {-HEIGHT:.0f}, turret down to Z {reach:.1f} (at {at:.0f} deg)",
            ),
            ("TPU under the screw head", UNDER_HEAD >= 1.5, f"{UNDER_HEAD:.1f} mm"),
            (
                "stance",
                foot > profiles.BODY_HALF,
                f"feet {2 * foot:.0f} mm apart across, {sizing.NOSE[1] - P.R[1]:.0f} mm along",
            ),
        ]
        out.append(
            Accessory(
                f"talon_{tag}",
                f"Talon ({tag} leg)",
                right,
                bed=(0, 1, 0),
                qty=2,
                checks=own,
                instances=(mirror_x(right),),
                color="accent",
                ceilings=6.0,
                overhang=12.0,
                joints=(joint(tag, P.pair(bolt), drop),),
                notes=(
                    "Print it lying on its side, 4 perimeters, 40 % infill or more: it is a spring. The left and the "
                    "right leg are the same print. The lip goes up the outside of the floor; the bolt's head sinks "
                    "into the flange."
                ),
            )
        )
    return out
