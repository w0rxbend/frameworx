"""A soft ring round each motor collar: the first thing that touches a wall or a gate post.

TPU, a C round the collar's outside, open where the arm joins the pad; it stays on by its own grip
(0.1 mm under the collar's size on a 0.4 nozzle comes out a slip fit; a drop of CA holds it for good).
"""

from swan import geometry as GEO
from swan import params as P
from swan.accessories.base import Accessory, disc, prism

R_IN = P.PAD_R + 0.1
R_OUT = P.PAD_R + 2.0
H = P.Z_COLLAR


def build() -> list[Accessory]:
    q = "front_right"
    m = P.MOTORS[q]
    ring = disc(m, 2 * R_OUT) - disc(m, 2 * R_IN)
    arm = GEO.offset(GEO.plan() - disc(m, 2 * P.PAD_R), 0.4, kind=GEO.Kind.ARC)
    face = GEO.open_(ring - arm, 0.6)
    part = prism(face, 0.0, H)
    others = []
    for sx, sy in ((-1, 1), (1, -1), (-1, -1)):
        p = part
        if sx < 0:
            p = p.mirror(GEO.Plane.YZ)
        if sy < 0:
            p = p.mirror(GEO.Plane.XZ)
        others.append(p)
    return [
        Accessory(
            "motor_bumper",
            "Motor bumper",
            part,
            qty=4,
            instances=tuple(others),
            notes="TPU 95A, 4 off; stretch over the motor collar, a drop of CA if needed",
        )
    ]
