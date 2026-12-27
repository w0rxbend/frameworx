"""The engine's action-camera mount, all four screws in standoffs: Raptor has a pair under its rear ones too."""

from dataclasses import replace

from stinger.accessories import gopro_mount
from stinger.accessories.kit import Accessory, P, poly, prism

WINDOW = ((-19.5, -10.7), (14.0, 19.5), 6.5)  # through the base either side of the prongs: from X to X, half length


def build() -> list[Accessory]:
    (acc,) = gopro_mount.build()
    front, rear = acc.joints
    rear = replace(
        rear,
        kind="standoff",
        into="standoff_neck",
        replaces=("top_neck",),
        where="action-camera mount, rear, into the standoffs",
    )
    part, y = acc.part, gopro_mount.PIVOT_Y
    for x0, x1 in WINDOW[:2]:
        hole = poly([(x0, y - WINDOW[2]), (x1, y - WINDOW[2]), (x1, y + WINDOW[2]), (x0, y + WINDOW[2])], 1.5)
        part -= prism(hole, P.Z_ROOF - 1.0, P.Z_ROOF + gopro_mount.BASE_T + 1.0)
    notes = "Replaces the top-plate screws of the front and the neck standoffs. The M5 nut presses into the hex pocket."
    return [replace(acc, part=part, joints=(front, rear), notes=notes)]
