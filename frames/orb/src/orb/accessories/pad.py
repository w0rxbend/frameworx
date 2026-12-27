"""Battery pad: a TPU mat with four pegs that drop into the top plate's slots."""

from stinger import equipment as E
from stinger.accessories.kit import Accessory, P, cylinder, face, poly, prism

from orb import profiles

PAD_T = E.PAD_T
PEG_D, PEG_H = 8.6, 1.8  # the plate's slots are 9 mm wide
PEGS = [c for c in profiles.PILLS if abs(c[1]) < 20.0]
HEAD_D = 7.0  # holes over the two camera standoffs' screws: heads sit in them, a key reaches them
HEAD_H = 1.65
Z0 = P.Z_ROOF


def build() -> list[Accessory]:
    w, l = E.BATTERY_SIZE[0], E.BATTERY_SIZE[1]
    y0, y1 = E.BATTERY_Y - l / 2, min(E.BATTERY_Y + l / 2, E.CAM_PIVOT[1] - 0.5)  # it stops behind the camera's axis
    pad = prism(poly([(-w / 2, y0), (w / 2, y0), (w / 2, y1), (-w / 2, y1)], 6.0), Z0, Z0 + PAD_T)
    for c in profiles.PILLS:
        if c not in PEGS:
            pad -= prism(face(profiles.pill(c)), Z0 - 1, Z0 + PAD_T + 1)
    x0, y_fork = profiles.FORK[1], profiles.FORK[0][1] - profiles.FORK[1]
    pad -= prism(poly([(-x0, y_fork), (x0, y_fork), (x0, y1 + 9.0), (-x0, y1 + 9.0)], 4.0), Z0 - 1, Z0 + PAD_T + 1)
    for xy in P.pair(P.F):
        pad -= cylinder(*xy, Z0 - 1, Z0 + PAD_T + 1, HEAD_D)
    for xy in PEGS:
        pad += cylinder(*xy, Z0 - PEG_H, Z0 + 0.01, PEG_D)
    clear = min(abs(x) - sw / 2 for (x, _y), sw, _l in profiles.STRAP_SLOTS) - w / 2
    own = [
        ("no strap slot is under the pack", clear > 0.0, f"straps go down {clear:.1f} mm beside it"),
        ("the pack clears the screw heads under it", PAD_T - HEAD_H >= 0.5, f"{PAD_T - HEAD_H:.2f} mm"),
        ("pegs sit in the plate's slots", len(PEGS) == 4, f"{len(PEGS)} pegs"),
    ]
    return [
        Accessory(
            "battery_pad",
            "Battery pad",
            pad,
            bed=(0, 0, 1),
            holds=("battery",),
            checks=own,
            notes=(
                "Print it top side down; the four pegs drop into the plate's slots. "
                "The straps go through the four slots beside it."
            ),
        )
    ]
