"""The camera's cradle: a base on the plate's nose, two cheeks with the pivot holes, and at its back corners
the two pockets that keep the front belly screws' nuts from turning."""

from build123d import Cylinder, Kind, Pos, offset

from stingray import gear as G
from stingray import params as P
from stingray.accessories.base import Accessory, box, cyl, nut_ear, nut_pocket, prism
from stingray.geometry import body_face

IN = G.CAMERA[0] / 2 + 0.35
T = 2.0
Y = (45.0, 54.0)
BASE = (41.0, 50.0, 2.0)  # y0, y1, thickness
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
    # for a 19 mm camera: a pair of soft shims, one inside each cheek
    shim_t = (G.CAMERA[0] - 19.0) / 2
    shim = box(IN - shim_t, Y[0] + 1, z0 + t + 1, IN, Y[1] - 1, top)  # flush with the cheek: 1.7 mm over the bore
    shim = shim - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(
        P.D_M2 / 2 + 0.2, 2 * (IN + T + 1), rotation=(0, 90, 0)
    )
    return [
        Accessory(
            "camera_shim",
            "Shim for a 19 mm camera",
            shim,
            bed=(1, 0, 0),
            qty=2,
            material="TPU 95A",
            color="soft",
            in_assembly=False,
            holds=("camera",),
            notes="only for a 19 mm camera: one between each cheek and the camera",
        ),
        Accessory(
            "camera_cradle",
            "Camera cradle",
            part,
            holds=("camera",),
            bridges=38.0,  # the roofs of the two nut pockets
            overhang=5.0,
            hardware="2x M2x8 from below through the plate; 2x M2x5 camera side screws, before the shell goes on; "
            "2x M3 nyloc nuts, dropped into the pockets before it goes on the plate",
        ),
    ]
