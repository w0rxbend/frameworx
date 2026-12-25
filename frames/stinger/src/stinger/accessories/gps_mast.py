"""GPS mast and XT60 socket at the tail: the GPS module looks over the battery.

A GPS hears the satellites badly next to a video transmitter, an ESC or carbon, and not at all through a
battery. The mast lifts the module to about the top of the pack, so the pack hides little sky or none, and
stands far enough back that a pack strapped a few millimetres aft does not push on it. The column is a square
tube: stiff for its weight, and the module's lead runs down inside it. Behind its foot is the battery socket
every tail part of this engine carries (see xt60_mount); on a low mast the tray leans forward, out of the way
of the hand on the plug. It prints standing, without support.

The numbers below are the five-inch frames'. A sibling design with a taller pack sets its own.
"""

from math import radians, tan

from build123d import Pos, Rectangle, loft

from stinger import equipment as E
from stinger.accessories.kit import FIT, WALL, Accessory, P, box, cylinder
from stinger.accessories.xt60_mount import EAR_T, SOCKET_NOTE, TIE_ITEM, drill, ears, socket, socket_checks, tail_joint
from stinger.checks import EPS, overlap

GPS = (22.0, 20.0, 6.0)  # pocket: width, length, height. BN-220 class; 18 and 20 mm modules sit on foam tape
HEIGHT = 38.0  # top of the tray above the top plate: 3.6 mm under the top of a 40 mm pack
FORWARD = 5.0  # the tray's middle stands this far ahead of the two screws
COLUMN = (22.0, 18.0)  # outside, across and along
COLUMN_WALL = 2.4
COLUMN_BACK = 3.0  # its rear face stands this far behind the screws: just ahead of the socket
FLARE = 40.0  # degrees from vertical
FLOOR_T = 1.6
LEAD = (8.0, 9.0)  # where the lead leaves the column at its foot
KEY_D = 6.0  # a 2 mm hex key passes the tray on its way to each screw
SWAY = 26.0  # N/mm2: TPU 95A in bending


def _sway() -> float:
    """Fore-and-aft stiffness of the column at the tray, N/mm: a cantilever of its full height."""
    b, h = COLUMN
    i = (b * h**3 - (b - 2 * COLUMN_WALL) * (h - 2 * COLUMN_WALL) ** 3) / 12
    return 3 * SWAY * i / HEIGHT**3


def mast():
    """(the solid, not yet drilled; what to cut from it last; station of its front face)."""
    _x, y = P.R
    z0 = P.Z_ROOF
    w, l, h = GPS[0] + 2 * FIT, GPS[1] + 2 * FIT, GPS[2]
    tray = (w + 2 * WALL, l + 2 * WALL)
    cw, cl = COLUMN
    y_col, y_tray = y - COLUMN_BACK + cl / 2, y + FORWARD
    add, cut = socket(y)
    part = ears() + add + box(-cw / 2 - 2, y, z0, cw / 2 + 2, y_col + cl / 2 + 2, z0 + EAR_T)
    z_tray = z0 + HEIGHT - FLOOR_T - h
    reach = max((tray[0] - cw) / 2, (tray[1] - cl) / 2 + abs(y_tray - y_col))
    rise = reach / tan(radians(FLARE))
    z_col = z_tray - rise
    part += box(-cw / 2, y_col - cl / 2, z0, cw / 2, y_col + cl / 2, z_col + 0.01)
    part += loft([Pos(0, y_col, z_col) * Rectangle(cw, cl), Pos(0, y_tray, z_tray) * Rectangle(*tray)])
    ty0, ty1 = y_tray - tray[1] / 2, y_tray + tray[1] / 2
    part += box(-tray[0] / 2, ty0, z_tray - 0.01, tray[0] / 2, ty1, z0 + HEIGHT)
    part -= box(-w / 2, ty0 + WALL, z_tray + FLOOR_T, w / 2, ty1 - WALL, z0 + HEIGHT + 1)
    iw, il = cw / 2 - COLUMN_WALL, cl / 2 - COLUMN_WALL
    part -= box(-iw, y_col - il, z0 + EAR_T, iw, y_col + il, z0 + HEIGHT)  # the tube, open into the tray
    part -= box(-LEAD[0] / 2, y_col, z0 + EAR_T, LEAD[0] / 2, y_col + cl, z0 + EAR_T + LEAD[1])
    return part, cut, max(ty1, y_col + cl / 2)


def finish(part, cut):
    """The mast with its socket and its two screws cut in."""
    part = drill(part - cut)
    for x, y in P.pair(P.R):
        part -= cylinder(x, y, P.Z_ROOF + EAR_T, P.Z_ROOF + HEIGHT + 1, KEY_D)
    return part


def antenna() -> tuple[float, float]:
    """(y, z) of the module's top, in the middle of the tray."""
    return P.R[1] + FORWARD, P.Z_ROOF + HEIGHT


def module_row(part, y: float, top: float, size) -> tuple[str, bool, str]:
    """The module, drawn as a block, drops into its pocket and has a ledge under it."""
    w, l, h = size
    block = box(-w / 2, y - l / 2, top - h, w / 2, y + l / 2, top)
    under = box(-w / 2, y - l / 2, top - h - 0.4, w / 2, y + l / 2, top - h - 0.01)
    cuts, ledge = overlap(part, block), overlap(part, under) / under.volume
    return (
        "the GPS module fits its pocket and rests on a ledge",
        cuts < EPS and ledge >= 0.2,
        f"{w:g} x {l:g} x {h:g} mm: {cuts:.2f} mm3 in its way, {100 * ledge:.0f}% of its underside carried",
    )


def mast_checks(part, front: float) -> list:
    rear = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2
    return [
        module_row(part, *antenna(), GPS),
        ("a pack strapped 5 mm aft still clears it", rear - front >= 5.0, f"{rear - front:.1f} mm to the battery"),
        ("the column does not sway", _sway() >= 2.0, f"{_sway():.1f} N/mm at the tray, 2 wanted"),
        ("prints standing", FLARE <= 45.0, f"flare {FLARE:g} deg from vertical"),
        *socket_checks(part),
    ]


def build() -> list[Accessory]:
    raw, cut, front = mast()
    part = finish(raw, cut)
    return [
        Accessory(
            "gps_mast",
            "GPS mast and XT60 socket",
            part,
            holds=("xt60", "power_lead"),
            checks=mast_checks(part, front),
            ceilings=22.0,
            joints=(tail_joint("gps_mast"),),
            gps=antenna(),
            hardware=f"{TIE_ITEM}, foam tape under the module",
            notes=(
                SOCKET_NOTE + "Print it standing. The GPS module sits in the tray on foam tape, its lead runs down "
                "inside the column and out at the foot. A hex key reaches the two screws past the tray's sides."
            ),
        )
    ]
