"""The replaceable end of each leg, and the part of the quad meant to break.

A spigot goes up into the shin's socket and one M2 screw across the shin holds it. Under the shin's end the
foot narrows to a square neck, then widens to the body the TPU tip is pulled over. A hard sideways landing
snaps the neck, and so does a straight one that hard, because the neck stands a little inboard of the sole: the
unibody stays whole, and a new foot goes in with one screw.

Printed lying on its side, so its lines run along the leg and the neck breaks across them, not between layers.
"""

from math import sqrt

from build123d import Cylinder, Pos

from coral import geometry as GEO
from coral import params as P
from coral.accessories.base import Accessory, place


def _neck() -> list:
    """The neck's outline (along, across) about the leg's axis: it stands inboard of it by NECK_IN."""
    a, b = P.NECK[0] / 2, P.NECK[1] / 2
    return [(x - P.NECK_IN, y) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]


def local():
    """One foot in the arm's frame."""
    lap = 0.2  # the pieces overlap by this, so they fuse
    z_body = P.Z_SPLIT - P.NECK_L
    part = GEO.leg_prism(GEO.octagon_points(*P.SPIGOT), P.Z_SPLIT + P.SPIGOT_L, P.Z_SPLIT)
    part += GEO.leg_prism(_neck(), P.Z_SPLIT + lap, z_body - lap)
    part += GEO.leg_prism(GEO.octagon_points(*P.FOOT_BODY), z_body, P.Z_FOOT)
    return part - Pos(GEO.shin_r(P.Z_PIN), 0, P.Z_PIN) * Cylinder(P.D_PILOT_M2 / 2, 20.0, rotation=(90, 0, 0))


def build() -> list[Accessory]:
    one = local()
    parts = [place(one, q) for q in P.QUADS]
    return [
        Accessory(
            "leg_foot",
            "Replaceable foot",
            parts[0],
            bed=(-1 / sqrt(2), 1 / sqrt(2), 0),
            qty=4,
            instances=tuple(parts[1:]),
            material="PA-CF",
            color="pacf",
            bridges=8.0,
            hardware=f"4x M2x{P.PIN_L:g} self-tapping",
            notes=f"PA-CF, 4 pcs and spares; prints on its side, solid; into the shin, one M2x{P.PIN_L:g} across it",
        )
    ]
