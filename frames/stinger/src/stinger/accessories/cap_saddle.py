"""Capacitor saddle for the sandwich decks: the low-ESR capacitor lies on the deck, close to the ESC.

One zip tie goes down through a hole in the deck either side of the can, under the deck (there is a gap as
high as an arm between the skins) and back over the can. The saddle keeps the can off the carbon and stops
it rolling; a lip at each end stops it sliding out from under the tie.
"""

from math import hypot

from build123d import Axis, Vector

from stinger import equipment as E
from stinger import frame as F
from stinger.accessories.kit import FIT, WALL, Accessory, P, box, disc, poly, prism_y

FLOOR_T = 1.6
CHEEK_Z = 0.42  # the cheeks rise to this share of the can's diameter
CHEEK_T = 2.0
LIP = 1.2  # height of the end lips above the saddle's floor
TIE_W, TIE_DEPTH = 3.2, 0.8
Z0 = P.Z_BAY


def _saddle():
    """The saddle about the middle of the can, lying along Y."""
    length, r = E.CAP_L, E.CAP_D / 2 + FIT
    half, top = r + CHEEK_T, Z0 + FLOOR_T + E.CAP_D * CHEEK_Z
    end = length / 2 + FIT
    part = prism_y(poly([(-half, Z0), (half, Z0), (half, top), (-half, top)]), -end - WALL, end + WALL)
    part -= prism_y(disc((0.0, E.cap_z()), 2 * r), -end, end)
    for a, b in ((-end - WALL - 1, -end), (end, end + WALL + 1)):  # over the end lips the leads and the vent stay free
        part -= box(-half - 1, a, Z0 + FLOOR_T + LIP, half + 1, b, top + 1)
    part -= box(-half + 4.0, -length / 4, Z0 - 1, half - 4.0, length / 4, E.cap_z())
    tie = _tie_offset()
    for a, b in ((-half - 1, -half + TIE_DEPTH), (half - TIE_DEPTH, half + 1)):
        part -= box(a, tie - TIE_W / 2, Z0 - 1, b, tie + TIE_W / 2, top + 1)
    return part


def _tie_offset() -> float:
    """How far the zip tie sits from the middle of the can, along it."""
    (x, y), (tx, ty) = E.CAP_AT, E.CAP_TIES[0]
    return ty - y if E.CAP_ALONG == "y" else tx - x


def build() -> list[Accessory]:
    (x, y), length = E.CAP_AT, E.CAP_L
    part, tie = _saddle(), _tie_offset()
    if E.CAP_ALONG == "x":
        part = part.rotate(Axis.Z, -90.0)
    part = part.translate(Vector(x, y, 0.0))
    deck = [(h.x, h.y) for h in F.SHEETS["plate_mid"]().holes]
    found = all(any(hypot(hx - tx, hy - ty) < 0.01 for hx, hy in deck) for tx, ty in E.CAP_TIES)
    gap = E.cap_to_esc()
    own = [
        ("short leads to the ESC", gap <= 25.0, f"{gap:.1f} mm from the can to the ESC"),
        ("a deck hole for the zip tie on each side", found, f"at {E.CAP_TIES}"),
        (
            "the tie crosses the middle half of the can",
            abs(tie) <= length / 4,
            f"{abs(tie):.1f} mm off the middle of a {length:g} mm can",
        ),
    ]
    return [
        Accessory(
            "cap_saddle",
            f"Capacitor saddle ({E.CAP_D:g} x {E.CAP_L:g} mm can)",
            part,
            holds=("capacitor",),
            checks=own,
            hardware="1x 2.5 mm zip tie",
            notes="Lay the can in the saddle; the tie goes through the two deck holes beside it and over the can.",
        )
    ]
