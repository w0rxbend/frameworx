"""The receiver's two antenna tubes and the VTX's tray.

The tubes are soft TPU: each pushes into its hole in the top shell's tail, a collar stops it, and the
receiver's antenna wire runs up its bore. They point up and back, apart from each other, clear of the
props. The Rush Tank Max Solo has no standard mounting pattern, so it lies in a printed tray bolted to
the plate, held by a strap through the tray's two slots.
"""

from build123d import Kind, offset

from stingray import gear as G
from stingray import params as P
from stingray import shell as S
from stingray.accessories.base import Accessory, box, cyl, nut_ear, nut_pocket, onto, prism
from stingray.geometry import body_face, poly

TUBE_LEN = 34.0
TUBE_OD = 4.0
TUBE_ID = 2.0
COLLAR = (7.0, 1.5)  # diameter, thickness, sitting on the shell's outside
TUBE_IN = 8.2  # how far it reaches into the shell
COLLAR_AT = 1.4  # the tail's facet is oblique to the tube: the collar rests on it on its high side


BARB = (-8.0, -6.8, 5.3)  # a bead behind the shell's wall: from, to, diameter; it pushes through the 4.2 mm hole
TIP = (5.6, 1.6)  # a bead at the tip: it finishes the tube and is the face it prints standing on


def _tube(p0, d) -> object:
    body = S.along(p0, d, -TUBE_IN, TUBE_LEN, TUBE_OD) + S.along(p0, d, COLLAR_AT, COLLAR_AT + COLLAR[1], COLLAR[0])
    body = body + S.along(p0, d, BARB[0], BARB[1], BARB[2])
    body = body + S.along(p0, d, TUBE_LEN - TIP[1], TUBE_LEN, TIP[0])
    return body - S.along(p0, d, -TUBE_IN - 1, TUBE_LEN + 1, TUBE_ID)


def tray() -> object:
    vx, vy, _vh = G.VTX
    wall, base, h = 2.0, 1.5, 6.0
    x0, x1 = -vx / 2 - 0.3 - wall, vx / 2 + 0.3 + wall
    y0, y1 = P.VTX_Y - vy / 2 - 0.3 - wall, P.VTX_Y + vy / 2 + 0.3 + wall
    z0 = P.T_PLATE
    out = box(x0, y0, z0, x1, y1, z0 + base + h) - box(
        x0 + wall, y0 + wall, z0 + base, x1 - wall, y1 - wall, z0 + base + h + 1
    )
    # outside its walls: the four screws' bosses and the pockets for the rear belly screws' nuts
    nuts = [xy for xy in P.BELLY_SCREWS if xy[1] < 0]
    for xy in P.VTX_TRAY_HOLES:
        out = out + cyl(*xy, z0, z0 + 3.4, 5.0)
    for xy in nuts:
        out = out + nut_ear(xy)
    out = out - box(-vx / 2 - 0.3, P.VTX_Y - vy / 2 - 0.3, z0 + base, vx / 2 + 0.3, P.VTX_Y + vy / 2 + 0.3, z0 + 20)
    for xy in P.VTX_TRAY_HOLES:
        out = out - cyl(*xy, z0 - 1, z0 + 5, 1.8)
    for xy in nuts:
        out = out - nut_pocket(xy)
    # the fan's air from below through the plate's slot
    out = out - prism(
        poly([(-6, P.VTX_Y - 12), (6, P.VTX_Y - 12), (6, P.VTX_Y + 12), (-6, P.VTX_Y + 12)]), z0 - 1, z0 + base + 1
    )
    # strap slots through both side walls, either side of the nuts; the MMCX end is open towards the SMA
    for y in (P.VTX_Y - 9, P.VTX_Y + 12):
        out = out - box(x0 - 1, y - 5.5, z0 + base + 1.5, x1 + 1, y + 5.5, z0 + base + 4.0)
    out = out - box(-6, y0 - 1, z0 + base, 6, y0 + wall + 1, z0 + base + h + 1)
    # the tail narrows: the tray follows the inside of the top shell and the plate's outline
    return out & S.TOP.cavity() & prism(offset(body_face(), -0.6, kind=Kind.ARC), z0 - 1, z0 + 20)


def build() -> list[Accessory]:
    right, left = S.rx_tube_axes()
    return [
        Accessory(
            "rx_tube",
            "Receiver antenna tube",
            _tube(*right),
            bed=tuple(right[1]),
            qty=2,
            moves=(onto(right, left),),
            material="TPU 95A",
            color="accent",
            bridges=40.0,  # the undersides of its collar and its barb
            overhang=40.0,
            notes="prints tip down; push it into its hole in the tail up to the collar; the antenna runs up its bore",
        ),
        Accessory(
            "vtx_tray",
            "VTX tray",
            tray(),
            holds=("vtx",),
            bridges=135.0,  # the floor over the fan's slot, the strap slots, the roofs of the two nut pockets
            overhang=10.0,
            hardware="4x M2x8 from below through the plate; 2x M3 nyloc nuts, dropped into the pockets before it "
            "goes on the plate; a 10 mm strap through the slots",
        ),
    ]
