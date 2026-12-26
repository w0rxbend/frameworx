"""The VTX's seat: it lifts the air unit over two nut pockets and lets the air through under it.

The unit's four M2 screws come up through the plate and the seat into its own threads. The two pockets at the
seat's front corners keep the rear belly screws' nuts from turning."""

from build123d import Kind, offset

from pebble import gear as G
from pebble import geometry as GEO
from pebble import params as P
from pebble.accessories.base import Accessory, box, cyl, nut_ear, nut_pocket, prism
from pebble.hardware import SIZES

RAIL = 5.4  # width of the two rails the unit's screws go through
CROSS = 2.4  # of the two webs that tie them


def seat() -> object:
    vx, vy, _vh = G.VTX
    z0, z1 = P.T_PLATE, G.VTX_Z
    out = None
    for sx in (1, -1):
        x0, x1 = sorted((sx * vx / 2, sx * (vx / 2 - RAIL)))
        rail = box(x0, P.VTX_Y - vy / 2, z0, x1, P.VTX_Y + vy / 2, z1)
        out = rail if out is None else out + rail
    for y in (P.VTX_Y + vy / 2 - CROSS, P.VTX_Y - vy / 2):
        out = out + box(-vx / 2, y, z0, vx / 2, y + CROSS, z0 + 2.4)
    nuts = [xy for xy in P.BELLY_SCREWS if xy[1] < 0]
    for xy in nuts:
        out = out + nut_ear(xy)
    for xy in GEO.vtx_holes():
        out = out - cyl(*xy, z0 - 1, z1 + 1, SIZES["M2"].clear)
    for xy in nuts:
        out = out - nut_pocket(xy)
    return out & prism(offset(GEO.body_face(), -0.6, kind=Kind.ARC), z0 - 1, z1)


def build() -> list[Accessory]:
    return [
        Accessory(
            "vtx_seat",
            "VTX seat",
            seat(),
            holds=("vtx",),
            bridges=40.0,  # the roofs of the two nut pockets
            hardware="4x M2x14 from below through the plate and the seat into the air unit; 2x M3 nyloc nuts, dropped "
            "into the pockets before it goes on the plate",
        )
    ]
