"""Stack-nut keeper: a flat PETG ring under the ESC that stops the four stack nuts turning.

The stack bolts clamp the arm roots from below, and their nuts sit on the deck under the ESC, where no
spanner reaches. With the ring round them the bolts can be slackened half a turn from below, an arm
pulled and changed, and the bolts tightened again, with the stack still in place. The nuts themselves
bear on the carbon: the ring only stands round them.
"""

from build123d import Axis

from stinger import checks as C
from stinger import equipment as E
from stinger.accessories.kit import M3_NUT_AF, Accessory, P, disc, hexagon, poly, prism

THICK = 2.0
RIM = 5.6  # plastic to this far outside a nut's centre
BAR = 4.4  # and this far inside
Z0 = P.Z_DECK


def _square(half: float, r: float):
    return poly([(-half, -half), (half, -half), (half, half), (-half, half)], r)


def build() -> list[Accessory]:
    s = P.S[0]
    part = prism(_square(s + RIM, RIM) - _square(s - BAR, 2.0), Z0, Z0 + THICK)
    # the ring is widest at its corners: an arc of plastic goes all round each nut
    for x, y in P.quad(P.S):
        part += prism(disc((x, y), 2 * RIM), Z0, Z0 + THICK)
    for xy in P.quad(P.S):
        part -= prism(hexagon(xy, M3_NUT_AF), Z0 - 1, Z0 + THICK + 1)
    x, y = P.S
    nut = prism(hexagon((0.0, 0.0), 5.5), Z0, Z0 + THICK).rotate(Axis.Z, 12.0).translate((x, y, 0.0))
    turned = C.overlap(part, nut)
    own = [
        ("a nut cannot turn in it", turned > 0.2, f"a nut turned 12 deg cuts {turned:.2f} mm3 into the ring"),
        ("fits under the ESC", Z0 + THICK <= E.ESC_Z - 0.3, f"{E.ESC_Z - Z0 - THICK:.1f} mm left under the board"),
    ]
    return [
        Accessory(
            "nut_keeper",
            "Stack-nut keeper",
            part,
            material="PETG",
            checks=own,
            notes=(
                "Lay it on the deck round the four stack nuts before the ESC goes on. Print it flat, 100 % infill. "
                "M3 plain nuts, 2.4 mm high: a nyloc is too tall to go under the ESC."
            ),
        )
    ]
