"""Crown: GPS mast, XT60 socket and antenna holder on the two tail screws of the top plate.

The mast and the socket behind its foot are the engine's (see its gps_mast): the GPS module stands high
enough to look over the pack. The crown adds its spikes: an upright tab on the left for the VTX antenna's
SMA socket, and a tube leaning out on each side for the receiver's two antenna ends.
"""

from build123d import Axis, Vector
from stinger.accessories.gps_mast import antenna, finish, mast, mast_checks
from stinger.accessories.kit import Accessory, P, box, cylinder, disc, poly, prism_y
from stinger.accessories.xt60_mount import EAR_T, HEAD_FREE, SOCKET_NOTE, TIE_ITEM, tail_joint

TAB = (14.0, 3.0, 17.0)  # width, thickness, height of the SMA tab
TAB_X = -20.0
SMA_D, SMA_H = 6.5, 9.0
TUBE_X, TUBE_LEAN, TUBE_LEN = 19.0, 30.0, 17.0
TUBE_OD, TUBE_BORE = 6.4, 3.2
PAD = (24.0, 14.0)  # the ears grow a pad ahead of the screws for the tubes: half-width, how far ahead
Z0 = P.Z_ROOF


def build() -> list[Accessory]:
    rx, ry = P.R
    raw, cut, front = mast()
    y_tube = ry + PAD[1] - TUBE_OD / 2 - 1.2
    part = raw + box(-PAD[0], ry, Z0, PAD[0], ry + PAD[1], Z0 + EAR_T)
    tw, tt, th = TAB
    y_tab = ry - 5.0 + 0.2
    spike = [
        (TAB_X - tw / 2, Z0 + 0.01),
        (TAB_X + tw / 2, Z0 + 0.01),
        (TAB_X + tw / 2, Z0 + th - 5),
        (TAB_X, Z0 + th),
        (TAB_X - tw / 2, Z0 + th - 5),
    ]
    part += prism_y(poly(spike) - disc((TAB_X, Z0 + SMA_H), SMA_D), y_tab, y_tab + tt)
    bores = None
    for sx in (1, -1):
        at = Vector(sx * TUBE_X, y_tube, Z0 + EAR_T - 0.5)
        tube = cylinder(0.0, 0.0, -4.0, TUBE_LEN, TUBE_OD).rotate(Axis.Y, sx * TUBE_LEAN).translate(at)
        part += tube & box(-80.0, ry - 40.0, Z0, 80.0, ry + 60.0, Z0 + 60.0)
        bore = cylinder(0.0, 0.0, -8.0, TUBE_LEN + 2.0, TUBE_BORE).rotate(Axis.Y, sx * TUBE_LEAN).translate(at)
        bores = bore if bores is None else bores + bore
    part = finish(part, cut) - bores
    head = PAD[1] - 1.2 - TUBE_OD - HEAD_FREE / 2
    own = [
        *mast_checks(part, front),
        (
            "a driver reaches both screws past the tubes",
            head >= 0.5,
            f"{head:.1f} mm from a tube to the key's path",
        ),
    ]
    return [
        Accessory(
            "crown",
            "Crown (GPS mast, XT60 socket and antenna holder)",
            part,
            holds=("xt60", "power_lead"),
            checks=own,
            color="accent",
            ceilings=24.0,
            overhang=30.0,
            joints=(tail_joint("crown"),),
            gps=antenna(),
            hardware=f"{TIE_ITEM}, the SMA socket's own nut, foam tape under the module",
            notes=(
                SOCKET_NOTE
                + "Print it standing. The VTX pigtail goes through the tab on the left, antenna pointing back; the "
                "receiver's antenna ends push into the two tubes. The GPS module sits in the tray on foam tape, its "
                "lead runs down inside the column and out at the foot."
            ),
        )
    ]
