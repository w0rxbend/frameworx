"""Li-ion tray: a rigid seat for the 6S1P 21700 block, which is wider than the roof. Fitted instead of battery_pad.

A flat floor carries the whole block. The two middle roof screws come up through the floor and clamp it, their
heads sunk below the block; without that recess the block would stand on them. Lips at both ends and wings along
the sides stop the block sliding, and leave gaps where the straps come out from under it.
"""

from longbow import gear as G
from longbow.accessories.base import D_HEAD, D_M3, Accessory, P, box, cyl, poly, prism
from longbow.checks import overlap
from longbow.geometry import hexagon, slot, soften

FIT = 0.5  # round the block
LIP_T, LIP_H = 2.2, 6.0
RECESS = 1.9  # for a button head, 1.65 mm high
SCREW = 8.0  # M3x8 in place of the roof's own screw, into the standoff
HEAD = (5.7, 1.65)
STRAP = (20.0, 1.8)  # width, thickness
STRAP_Y = 24.0  # the middle of the plate's strap slots
GAP_L = 23.0  # what a strap gets, along y


def _rect(hx: float, hy: float):
    return poly([(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)])


def posts() -> list[tuple[float, float]]:
    """The roof screws under the block."""
    return [(sx * x, y) for x, y in P.BODY_POSTS for sx in (1, -1) if abs(y) < G.LI_ION[1] / 2]


def tray(lips: bool = True):
    w, l, _h = G.LI_ION
    hx, hy = w / 2 + FIT, l / 2 + FIT
    z0, z1 = P.Z_ROOF, P.Z_ROOF + G.TRAY_T
    outline = soften(_rect(hx + LIP_T, hy + LIP_T), 4.0)
    part = prism(outline, z0, z1)
    if lips:
        part += prism(outline - _rect(hx, hy), z0, z1 + LIP_H)
    for sx in (1, -1):
        for sy in (1, -1):
            y = sy * STRAP_Y
            part -= prism(slot((sx * 15.0, sy * 13.4), (sx * 15.0, sy * 33.6), 4.8), z0 - 1, z1 + 1)
            x0, x1 = sorted((sx * 14.0, sx * 50.0))
            part -= box(x0, y - GAP_L / 2, z1 - STRAP[1] - 0.2, x1, y + GAP_L / 2, z1 + LIP_H + 1)
    for y in range(-24, 25, 12):
        for x in (-6.5, 6.5) if (y // 12) % 2 else (0.0,):
            part -= prism(hexagon((x, float(y)), 9.0), z0 - 1, z1 + 1)
    for p in posts():
        part -= cyl(*p, z0 - 1, z1 + 1, D_M3)
        part -= cyl(*p, z1 - RECESS, z1 + 1, D_HEAD)
    return part


def screws():
    """The two screws that clamp the tray: shank down into the standoff, head in its recess."""
    seat = P.Z_ROOF + G.TRAY_T - RECESS
    out = None
    for p in posts():
        s = cyl(*p, seat - SCREW, seat, 3.0) + cyl(*p, seat, seat + HEAD[1], HEAD[0])
        out = s if out is None else out + s
    return out


def straps():
    """Both straps where they come up out of the plate and run out from under the block."""
    z1 = P.Z_ROOF + G.TRAY_T
    out = None
    for sx in (1, -1):
        for sy in (1, -1):
            y0, y1 = sy * STRAP_Y - STRAP[0] / 2, sy * STRAP_Y + STRAP[0] / 2
            x0, x1 = sorted((sx * 14.1, sx * 48.0))
            u0, u1 = sorted((sx * 14.1, sx * 15.9))
            s = box(x0, y0, z1 - STRAP[1], x1, y1, z1) + box(u0, y0, P.Z_ROOF - 0.5, u1, y1, z1)
            out = s if out is None else out + s
    return out


def tray_checks(part) -> list:
    block, bolts = G.li_ion(), screws()
    slack = FIT + 0.6
    ways = {"right": (slack, 0, 0), "left": (-slack, 0, 0), "front": (0, slack, 0), "back": (0, -slack, 0)}
    free = [n for n, v in ways.items() if overlap(part, block.translate(v)) < 1.0]
    in_way = overlap(part, block)
    grip = G.TRAY_T - RECESS
    bite = SCREW - grip - P.T_TOP
    held = min(overlap(part, bolts.translate((0, 0, -0.3))), overlap(part, bolts.translate((1.0, 0, 0))))
    return [
        ("the block sits in it", in_way < 1e-3, f"{in_way:.3f} mm3 in the way"),
        ("lips and wings stop the block on all four sides", not free, str(free or f"after {FIT:g} mm of slack")),
        (
            f"two M3x{SCREW:g} clamp it to the roof",
            len(posts()) == 2 and overlap(part, bolts) < 1e-3 and held > 1.0 and 3.0 <= bite <= 8.0,
            f"{grip:.1f} mm of tray under each head, {bite:.1f} mm of thread in the standoff",
        ),
        ("the block clears the screw heads", overlap(block, bolts) < 1e-3, f"{RECESS - HEAD[1]:.2f} mm under it"),
        ("both straps run out under the block", (v := overlap(part, straps())) < 1e-3, f"{v:.3f} mm3 in the way"),
    ]


def build() -> list[Accessory]:
    part = tray()
    return [
        Accessory(
            "li_ion_tray",
            "Li-ion tray",
            part,
            bed=(0, 0, -1),
            material="PA-CF",
            color="dark",
            holds=("battery",),
            in_assembly=False,
            replaces=("battery_pad",),
            hardware=f"2x M3x{SCREW:g} button head, instead of the roof's two middle screws",
            notes="Only for the 6S1P 21700 block, instead of battery_pad. PA-CF or PETG-CF; TPU is too soft.",
            checks=tray_checks(part),
        )
    ]
