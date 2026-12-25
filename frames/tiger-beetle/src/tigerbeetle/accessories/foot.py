"""Feet: TPU pucks on the underside of the bottom plate.

Six of them: on the inner root bolt of each arm and on the two tail standoffs. They are the lowest
points of the quad, so it stands on TPU and the bolt heads never meet the ground.

A bolt goes through a foot, but the foot is not in its clamp: an aluminium sleeve as long as the web is
thick runs through it, and a wide washer sits on the sleeve. The bolt pulls head, washer, sleeve and
carbon together, and the washer's rim only keeps the foot from falling off.
"""

from build123d import Axis, Plane, revolve
from stinger.accessories.kit import Accessory, cylinder, poly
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

from tigerbeetle import frame as F
from tigerbeetle import model as M

RADIUS, HEIGHT, CHAMFER = 7.0, 6.0, 0.6
HEAD_Z = -(TRAPPED_WEB + WASHER_T) - 1.65


def _one(xy):
    section = poly(
        [(0.0, 0.0), (RADIUS, 0.0), (RADIUS, -HEIGHT + CHAMFER), (RADIUS - CHAMFER, -HEIGHT), (0.0, -HEIGHT)]
    )
    body = revolve(Plane.XZ * section, Axis.Z, 360).translate((xy[0], xy[1], M.Z_BOTTOM))
    body -= cylinder(*xy, -HEIGHT - 1, 1, TRAPPED_BORE)
    body -= cylinder(*xy, -HEIGHT - 1, -TRAPPED_WEB, TRAPPED_RECESS)
    return body


def spots() -> list[tuple[float, float]]:
    """The inner root bolt of each arm (the one nearer the stack) and the tail standoffs."""
    out = []
    for pl, part in M.arms().values():
        roots = [h for h in part.holes if h.group.startswith("root:")]
        inner = min(roots, key=lambda h: abs(pl.apply([[h.x, h.y]])[0][1]))
        x, y = pl.apply([[inner.x, inner.y]])[0]
        out += [(float(x), float(y)), (-float(x), float(y))]
    s = F.standoffs()["standoff_rear_right"]
    out += [(s[0], s[1]), (-s[0], s[1])]
    return out


def joints() -> tuple[Joint, ...]:
    points, under = spots(), TRAPPED_WEB + WASHER_T
    common = {
        "first": ("foot_washer", "foot_sleeve"),
        "bushes": sleeve_and_washer("foot", 0.0, TRAPPED_WEB),
        "traps": "foot",
    }
    arm = Joint(
        "foot_arm",
        seats(points[:4], M.Z_BOTTOM - under),
        under + M.Z_CAMERA + M.T_PLATE - M.Z_BOTTOM,
        "nut",
        arm=True,
        where="inner root bolt of each arm",
        **common,
    )
    tail = Joint(
        "foot_tail",
        seats(points[4:], M.Z_BOTTOM - under),
        under + M.T_PLATE,
        "standoff",
        into="standoff_rear",
        where="tail standoffs",
        **common,
    )
    return arm, tail


def build() -> list[Accessory]:
    feet = [_one(p) for p in spots()]
    own = [
        (
            "the feet stand lower than the screw heads",
            -HEIGHT < HEAD_Z - 1.0,
            f"feet Z {-HEIGHT:g}, heads Z {HEAD_Z:g}",
        ),
        (
            "wall round the washer",
            RADIUS - CHAMFER - TRAPPED_RECESS / 2 >= 1.6,
            f"{RADIUS - CHAMFER - TRAPPED_RECESS / 2:.1f} mm at the ground, washer OD {WASHER_OD:g}",
        ),
        ("feet", len(feet) == 6, f"{len(feet)}"),
    ]
    return [
        Accessory(
            "foot",
            "Foot",
            feet[0],
            bed=(0, 0, 1),
            qty=len(feet),
            instances=tuple(feet[1:]),
            checks=own,
            color="accent",
            joints=joints(),
            notes=(
                "On the inner root bolt of each arm and on the two tail standoff bolts. Push the sleeve through the "
                "web, lay the washer on it, then run the bolt through both. Never fit a foot without its sleeve: the "
                "arm would be clamped through TPU and work loose."
            ),
        )
    ]
