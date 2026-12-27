"""Side panels with air intakes: three forward-facing scoops a side that ram air onto the stack.

They snap onto the same two arm standoffs as the other side panels and leave the same gap for the
motor wires. Each scoop is a wedge: open at the front, its outer wall runs back into the skin, and the
skin behind it is open, so whatever enters the mouth is turned inboard. Each scoop stands 1.5 mm
further out than the one ahead of it, so it reaches past its wake into clean air.

Drawn in the panel frame of `panel_variants`: x along the chord from the rear standoff, y inboard.
"""

from math import atan2, cos

from stinger.accessories.kit import Accessory, mirror_x, poly, prism, prism_x

from tigerbeetle.accessories.panel_variants import SKIN, _clips, _skin, _wire_gap, chord
from tigerbeetle.accessories.side_panel import GAP_H, R_OUT, Z0, Z1

DEPTHS = (7.5, 6.0, 4.5)  # how far each scoop stands out of the skin, rear to front
LENGTH, SPACE = 15.5, 1.5
RISE = 1.15  # the scoop's lower side climbs this much per mm outboard: it prints without support
Z_LOW = Z0 + GAP_H + 1.0
INTAKE_MIN = 100.0  # mm2 of open mouth per side


def _scoop(x0: float, depth: float):
    """(outer body, air space, mouth area) of one scoop whose tail is at x0."""
    x1, far = x0 + LENGTH, -R_OUT - depth
    t = SKIN / cos(atan2(depth, LENGTH))
    inner = -(R_OUT - SKIN)
    plan = poly([(x0, -R_OUT), (x1, far), (x1, inner), (x0, inner)])
    air = poly([(x0, -R_OUT + t), (x1, far + t), (x1, inner + 1), (x0, inner + 1)])

    def section(lift: float, top: float):
        """(y, z) outline whose lower side climbs outboard from the skin."""

        def z(y):
            return Z_LOW + lift + (-R_OUT - y) * RISE

        return poly([(inner + 1, z(inner + 1)), (inner + 1, top), (far - 1, top), (far - 1, z(far - 1))])

    outer_yz = section(-SKIN * RISE, Z1)
    air_yz = section(SKIN * RISE * 0.45, Z1 - SKIN)
    body = prism(plan, Z0, Z1) & prism_x(outer_yz, x0 - 1, x1 + 1)
    void = prism(air, Z0, Z1) & prism_x(air_yz, x0 - 1, x1)
    mouth = air_yz & poly([(far + t, Z0), (-R_OUT, Z0), (-R_OUT, Z1), (far + t, Z1)])
    return body, void, mouth.area


def _right():
    _a, _ang, length = chord()
    total = len(DEPTHS) * LENGTH + (len(DEPTHS) - 1) * SPACE
    first = (length - total) / 2
    scoops = [_scoop(first + k * (LENGTH + SPACE), d) for k, d in enumerate(DEPTHS)]
    part = _skin(length) - _wire_gap(length)
    for body, _void, _m in scoops:
        part += body
    for _body, void, _m in scoops:
        part -= void
    return _clips(part), sum(m for _b, _v, m in scoops)


def build() -> list[Accessory]:
    right, mouth = _right()
    own = [
        ("intake area", mouth >= INTAKE_MIN, f"{mouth:.0f} mm2 of open mouth in {len(DEPTHS)} scoops"),
        (
            "each scoop reaches past the one ahead",
            all(a > b for a, b in zip(DEPTHS, DEPTHS[1:], strict=False)),
            f"{', '.join(f'{d:g}' for d in reversed(DEPTHS))} mm, front to rear",
        ),
    ]
    return [
        Accessory(
            f"side_scoop_{side}",
            f"Side panel with air intakes, {side}",
            part,
            bed=(0, 0, 1),
            in_assembly=False,
            checks=list(own),
            ceilings=20.0,
            overhang=20.0,
            color="accent",
            notes="Swap for the vented panel, mouths towards the camera. Left and right are different prints.",
        )
        for side, part in (("right", right), ("left", mirror_x(right)))
    ]
