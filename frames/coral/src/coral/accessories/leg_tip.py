"""A soft sock on each foot: the only thing that touches the ground.

TPU, pulled over the body of the replaceable foot (0.1 mm round it: a slip fit, a drop of CA holds it). It
stops short of the neck above, which has to be free to break. Printed sole down: the sole is flat, its edge
a 45 deg chamfer, the inside opens upward.
"""

from build123d import Pos, SlotOverall, loft

from coral import geometry as GEO
from coral import params as P
from coral.accessories.base import Accessory, place

H = 4.8  # up the foot from its end; stops below the neck
OUTER = (13.2, 9.8)  # along, across: 1.3 mm of wall at the foot's corners
FIT = 0.1
CHAMFER = 1.0


def _slot(z: float, shrink: float = 0.0, z_at: float | None = None):
    """The outside at height z, `shrink` in all round, centred where the leg's axis is at z_at (default z)."""
    x = GEO.shin_r(z if z_at is None else z_at)
    return Pos(x, 0, z) * SlotOverall(OUTER[0] - 2 * shrink, OUTER[1] - 2 * shrink)


def build() -> list[Accessory]:
    z0, z1 = P.Z_GROUND, P.Z_FOOT + H
    sole = _slot(z0, CHAMFER, z0)
    edge = _slot(z0 + CHAMFER, 0.0, z0)  # straight above the sole, so the chamfer is 45 deg all round
    outer = loft([sole, edge, _slot(z1)], ruled=True)
    length, width, c = P.FOOT_BODY
    inner = GEO.leg_prism(GEO.octagon_points(length + 2 * FIT, width + 2 * FIT, c), P.Z_FOOT, z1 + 0.5)
    local = outer - inner
    parts = [place(local, q) for q in P.QUADS]
    return [
        Accessory(
            "leg_tip",
            "Soft foot tip",
            parts[0],
            qty=4,
            instances=tuple(parts[1:]),
            notes="TPU 95A, 4 pcs; pull it over the foot, a drop of CA; prints sole down",
        )
    ]
