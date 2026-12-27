"""The soft parts on the deck: the battery mat and the battery lead's grommet."""

from build123d import Kind, offset

from .. import gear as G
from .. import geometry as GEO
from .. import params as P
from .base import Accessory, box, disc, prism

MAT_HOLE = 6.6  # over each deck screw: the head passes, so the deck comes off with the mat on it


def battery_mat() -> object:
    """The grip under the pack, glued to the deck: open over the deck's screws and its air slot, with two
    channels across it so the air under the pack has a way out."""
    bw, bl, _bh = G.BATTERY
    y0, y1 = G.BATTERY_Y - bl / 2 + 2.5, G.BATTERY_Y + bl / 2 - 2
    region = GEO.rect(-bw / 2 - 1, y0, bw / 2 + 1, y1) & GEO.deck_outline()
    length, w = P.STRAP
    for y in P.STRAP_YS:
        for sx in (1, -1):
            region = region - GEO.rect(sx * P.STRAP_X - w / 2 - 0.6, y - length / 2 - 0.6,
                                       sx * P.STRAP_X + w / 2 + 0.6, y + length / 2 + 0.6)  # fmt: skip
    region = region - GEO.slot(*P.AIR, P.AIR_W)
    for xy in P.STANDOFFS:
        region = region - disc(xy, MAT_HOLE)
    mat = prism(region, P.Z_FLAT, P.Z_FLAT + G.PAD_T)
    for y in (-6.0, 6.0):
        mat = mat - box(-60, y - 3.5, P.Z_FLAT + 1.0, 60, y + 3.5, P.Z_FLAT + G.PAD_T + 1)
    return mat


GROMMET = (1.2, 1.5, 1.0)  # its flange's thickness, how far the flange reaches out, how far the lip under the deck


def lead_grommet() -> object:
    t, out, lip = GROMMET
    neck = prism(GEO.lead_slot(-0.1), P.Z_DECK - 0.5, P.Z_FLAT + 0.5)
    part = neck + prism(GEO.lead_slot(out), P.Z_FLAT, P.Z_FLAT + t)
    under = GEO.lead_slot(lip) & offset(GEO.deck_outline(), -2.8, kind=Kind.ARC)  # beside the shell's own lip
    part = part + prism(under, P.Z_DECK - 0.1 - t, P.Z_DECK - 0.1)
    return part - prism(GEO.lead_slot(-1.25), P.Z_DECK - 5, P.Z_FLAT + 5)


def build() -> list[Accessory]:
    return [
        Accessory(
            "battery_pad",
            "Battery mat",
            battery_mat(),
            material="TPU 95A",
            color="soft",
            hardware="contact adhesive",
            notes="glue it to the deck; the deck's four screws stay open through its holes",
        ),
        Accessory(
            "lead_grommet",
            "Battery lead grommet",
            lead_grommet(),
            bed=(0, 0, 1),
            material="TPU 95A",
            color="soft",
            bridges=40.0,  # the lip that snaps under the deck: a 1.1 mm step out
            notes="push it into the deck's tail slot from above, then feed the lead's two wires through",
        ),
    ]
