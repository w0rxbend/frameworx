"""The camera's cradle: a base on the plate's nose, two cheeks with the pivot holes, and at its back corners
the two pockets that keep the front belly screws' nuts from turning."""

from build123d import Cylinder, Kind, Pos, offset

from pebble import gear as G
from pebble import params as P
from pebble.accessories.base import Accessory, box, cyl, nut_ear, nut_pocket, prism
from pebble.geometry import body_face

IN = G.CAMERA[0] / 2 + 0.35
T = 2.0
Y = (41.0, 50.0)
BASE = (36.5, 46.0, 2.0)  # y0, y1, thickness
BOSS = (5.0, 3.4)  # round its own two screws: diameter, height
D_PILOT = 1.8


def build() -> list[Accessory]:
    y0, y1, t = BASE
    z0 = P.T_PLATE
    part = box(-(IN + T), y0, z0, IN + T, y1, z0 + t)
    top = G.CAM_PIVOT[2] + 3.0
    for sx in (1, -1):
        lo, hi = sorted((sx * IN, sx * (IN + T)))
        part = part + box(lo, Y[0], z0, hi, Y[1], top)
    part = part - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(P.D_M2 / 2, 2 * (IN + T + 1), rotation=(0, 90, 0))
    nuts = [xy for xy in P.BELLY_SCREWS if xy[1] > 0]
    for xy in P.CRADLE_HOLES:
        part = part + cyl(*xy, z0, z0 + BOSS[1], BOSS[0])
    for xy in nuts:
        part = part + nut_ear(xy)
    for xy in P.CRADLE_HOLES:
        part = part - cyl(*xy, z0 - 1, z0 + BOSS[1] + 1, D_PILOT)
    for xy in nuts:
        part = part - nut_pocket(xy)
    part = part & prism(offset(body_face(), -0.6, kind=Kind.ARC), z0 - 1, z0 + 40)
    return [
        Accessory(
            "camera_cradle",
            "Camera cradle",
            part,
            holds=("camera",),
            bridges=38.0,  # the roofs of the two nut pockets
            overhang=5.0,
            hardware="2x M2x8 from below through the plate; 2x M2x5 camera side screws, through the shell's two "
            "side holes; 2x M3 nyloc nuts, dropped into the pockets before it goes on the plate",
        )
    ]
