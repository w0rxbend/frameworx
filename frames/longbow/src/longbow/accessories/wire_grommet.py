"""Wire grommet: a TPU eyelet in every slot the motor wires pass: by each motor, where they go down into the
box, and by the ESC, where they come up. The carbon edge would cut their insulation; the grommet snaps in
from above and its lip holds under the skin."""

from longbow.accessories.base import Accessory, P, prism
from longbow.geometry import slot, wire_slots

FLANGE, LIP, WALL = 1.6, 0.6, 1.2


def _one(a, b):
    w = P.WIRE_SLOT[2]
    outer_neck = slot(a, b, w - 0.15)
    inner = slot(a, b, w - 0.15 - 2 * WALL)
    flange = slot(a, b, w + 2 * FLANGE)
    lip = slot(a, b, w + 2 * LIP)
    part = prism(flange - inner, P.Z_DECK, P.Z_DECK + 1.2)
    part += prism(outer_neck - inner, P.Z_UPPER - 0.01, P.Z_DECK + 0.01)
    part += prism(lip - inner, P.Z_UPPER - 1.0, P.Z_UPPER)
    return part


def build() -> list[Accessory]:
    parts = [_one(a, b) for a, b in wire_slots()]
    return [
        Accessory(
            "wire_grommet",
            "Wire grommet",
            parts[0],
            bed=(0, 0, 1),
            qty=len(parts),
            instances=tuple(parts[1:]),
            color="accent",
            bridges=30.0,
            overhang=20.0,
            notes=(
                "Squeeze it into the slot from above until the lip clicks under the skin; then feed the wires through."
            ),
        )
    ]
