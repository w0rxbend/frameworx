"""Perch: XT60 socket, GPS tray and antenna holder on the tail, on the two rear top-plate screws.

The battery covers the top of the body from end to end, so everything the tail carries sits behind it, in
one block that reaches out past the rim. At the bottom the battery socket, lying flat and facing straight
back: the lead comes up through the tail notch, and the pack plugs in from behind with one hand. Over it a
hollow riser lifts the GPS tray to where the pack hides little sky; the module's lead runs down inside. An
ear on the left carries the VTX antenna's SMA socket beside the plug, and two tubes leaning out of the riser
hold the receiver's antenna ends.
"""

from build123d import Axis, Pos, Rectangle, Vector, loft
from stinger import checks as C
from stinger import equipment as E
from stinger import frame as F
from stinger.accessories.gps_mast import SWAY, module_row
from stinger.accessories.kit import FIT, WALL, Accessory, P, box, cylinder, disc, hull, poly, prism, prism_y
from stinger.accessories.xt60_mount import EAR_R, EAR_T, HEAD_FREE, SCREW_FREE, TIE_ITEM, TIE_T, tail_joint

GPS = (22.0, 20.0, 6.0)  # module width (X), length (Y), height: BN-220 class
FLOOR_T = 1.8  # under the connector, and over it
RISE = 25.0  # from the connector's roof to the floor of the GPS tray
RISER_WALL = 2.4
LEDGE = 2.5  # the tray's floor is a ledge this wide round the riser's hollow
TIE_Y, TIE_W = 9.0, 3.2  # the zip tie crosses the connector this far behind its front end; width of its two holes
TIE_H = 2.0
LIP, LIP_LEN = 0.8, 8.0
LEAD = (9.0, 9.0)  # opening at the foot of the riser for the module's lead
SMA_X, SMA_D, SMA_H = -21.5, 6.5, 9.0
TAB = (13.0, 3.0, 14.0)  # width, thickness and height of the SMA tab
TUBE_LEAN, TUBE_LEN = 30.0, 15.0
TUBE_OD, TUBE_BORE = 6.4, 3.2
Z0 = P.Z_ROOF


def _tube(sx: int, x: float, y: float, z: float, d: float, s0: float, s1: float):
    return cylinder(0.0, 0.0, s0, s1, d).rotate(Axis.Y, sx * TUBE_LEAN).translate(Vector(sx * x, y, z))


def sway(outer: tuple[float, float], wall: float) -> float:
    """N/mm at the tray, along the frame: the riser as a square tube standing on the connector's roof."""
    w, d = outer
    return 3 * SWAY * (w * d**3 - (w - 2 * wall) * (d - 2 * wall) ** 3) / 12 / RISE**3


def tie_row(part) -> tuple[str, bool, str]:
    """A drawn strap: over the connector's roof inside the riser, out through its two holes, round under the block."""
    x_out, y = GPS[0] / 2 + FIT + WALL, E.XT60_SEAT[0] - TIE_Y
    roof = E.XT60_SEAT[1] + E.XT60[1] / 2 + FIT + FLOOR_T
    strap = box(-x_out - TIE_T, y - 1.25, Z0 - TIE_T, x_out + TIE_T, y + 1.25, roof + TIE_T)
    strap -= box(-x_out, y - 2, Z0, x_out, y + 2, roof)
    solids = {"the perch": part, **F.parts(), "battery": E.battery()}
    hits = {n: round(v, 2) for n, p in solids.items() if (v := C.overlap(p, strap)) > C.EPS}
    return (
        "a zip tie goes round the socket and squeezes it onto the connector",
        not hits and 0 < TIE_Y < E.XT60[2],
        f"blocked by {hits}" if hits else f"through two {TIE_W:g} x {TIE_H:g} mm holes, over the roof and under it",
    )


def lead_row() -> tuple[str, bool, str]:
    plug, lead = E.xt60(), E.power_lead()
    cuts = {n: round(v, 2) for n, p in F.parts().items() if (v := C.overlap(plug, p) + C.overlap(lead, p)) > C.EPS}
    return "plug and lead pass the frame", not cuts, str(cuts or "clear")


def build() -> list[Accessory]:
    rx, ry = P.R
    seat_y, seat_z = E.XT60_SEAT
    w, l, h = GPS[0] + 2 * FIT, GPS[1] + 2 * FIT, GPS[2]
    x_out = w / 2 + WALL
    y1 = ry - EAR_R  # front of the block: level with the back of the ears
    y0 = y1 - (WALL + l + WALL)
    yc = (y0 + y1) / 2
    xw, xt = E.XT60[0] + 2 * FIT, E.XT60[1] + 2 * FIT
    z_low = seat_z + xt / 2 + FLOOR_T  # the connector's roof
    z_gps = z_low + RISE  # floor of the GPS pocket
    top = z_gps + h
    part = box(-x_out, y0, Z0, x_out, y1, top + LIP)
    for sx in (1, -1):
        knee = (sx * (x_out - 1.4), y1 - 4.0)
        part += prism(hull([((sx * rx, ry), EAR_R), (knee, 4.0)][::sx]), Z0, Z0 + EAR_T)
    y_tab = y1 - 6.0
    foot = [(SMA_X - TAB[0] / 2, y_tab - 1.0), (-x_out + 1, y_tab - 1.0), (-x_out + 1, y1 + 2.0), (-rx - EAR_R, ry)]
    part += prism(poly(foot[::1]), Z0, Z0 + EAR_T)
    tab = box(SMA_X - TAB[0] / 2, y_tab - 1.0, Z0, SMA_X + TAB[0] / 2, y_tab - 1.0 + TAB[1], Z0 + TAB[2])
    part += tab - prism_y(disc((SMA_X, Z0 + SMA_H), SMA_D), y_tab - 5, y_tab + 5)
    # the GPS pocket and its two snap lips, the hollow riser under it and the way out for the lead
    part -= box(-w / 2, y0 + WALL, z_gps, w / 2, y1 - WALL, top + LIP + 1)
    for sx in (1, -1):
        x_in, x_w = (w / 2 - LIP, w / 2) if sx > 0 else (-w / 2, -w / 2 + LIP)
        part += box(x_in, yc - LIP_LEN / 2, top, x_w, yc + LIP_LEN / 2, top + LIP)
    hx, hy, tx, ty = x_out - RISER_WALL, (y1 - y0) / 2 - RISER_WALL, w / 2 - LEDGE, l / 2 - LEDGE
    z_taper = z_gps - max(hx - tx, hy - ty)
    hollow = box(-hx, yc - hy, z_low, hx, yc + hy, z_taper)
    hollow += loft(
        [Pos(0, yc, z_taper - 0.01) * Rectangle(2 * hx, 2 * hy), Pos(0, yc, z_gps + 0.01) * Rectangle(2 * tx, 2 * ty)]
    )
    part -= hollow
    part -= box(-LEAD[0] / 2, y1 - RISER_WALL - 1, z_low, LEAD[0] / 2, y1 + 1, z_low + LEAD[1])
    # the connector: a flat pocket open to the back, and a narrower way through for the solder cups
    part -= box(-xw / 2, y0 - 1, seat_z - xt / 2, xw / 2, seat_y, seat_z + xt / 2)
    cw, ct, _ch = E.CUPS
    part -= box(-cw / 2 - 0.4, seat_y - 1, seat_z - ct / 2 - 0.4, cw / 2 + 0.4, y1 + 1, seat_z + ct / 2 + 0.4)
    y_tie = seat_y - TIE_Y
    part -= box(-x_out - 1, y_tie - TIE_W / 2, z_low, x_out + 1, y_tie + TIE_W / 2, z_low + TIE_H)
    tube = (x_out - TUBE_OD / 2, y1 - 4.0, z_low + 5.0)
    for sx in (1, -1):
        stub = _tube(sx, *tube, TUBE_OD, -3.0, TUBE_LEN) & box(-60, y0, z_low, 60, y1 + 4, Z0 + 60)
        part += stub - hollow
    for sx in (1, -1):
        part -= _tube(sx, *tube, TUBE_BORE, 1.0, TUBE_LEN + 2.0)
        part -= cylinder(sx * rx, ry, Z0 - 1, Z0 + EAR_T + 1, SCREW_FREE)
        part -= cylinder(sx * rx, ry, Z0 + EAR_T, Z0 + 60, HEAD_FREE)
    stiff = sway((2 * x_out, y1 - y0), RISER_WALL)
    battery_rear = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2
    plug = E.xt60()
    antenna = prism_y(disc((SMA_X, Z0 + SMA_H), 9.5), y0 - 60.0, y_tab - 1.0)
    out = -(seat_y - 2 * E.XT60[2]) + y0
    own = [
        (
            "sits behind the battery",
            ry + EAR_R <= battery_rear,
            f"ears to Y {ry + EAR_R:.1f}, battery from Y {battery_rear:.1f}",
        ),
        module_row(part, yc, top, GPS),
        ("the riser does not sway", stiff >= 2.0, f"{stiff:.0f} N/mm at the tray, 2 wanted"),
        tie_row(part),
        lead_row(),
        ("the battery's plug stands out far enough to grip", out >= 10.0, f"{out:.1f} mm behind the block"),
        ("the VTX antenna passes the plug", C.overlap(antenna, plug) < C.EPS, f"antenna at X {SMA_X:g}"),
    ]
    return [
        Accessory(
            "perch",
            "Perch (XT60 socket, GPS tray and antenna holder)",
            part,
            checks=own,
            color="accent",
            holds=("xt60", "power_lead"),
            ceilings=xw * (seat_y - y0) + 12.6 * (y1 - seat_y) + 60.0,
            overhang=30.0,
            joints=(tail_joint("perch"),),
            gps=(yc, top),
            hardware=f"{TIE_ITEM}, the SMA socket's own nut",
            notes=(
                "Solder the XT60, push it in from behind until it stops, put a drop of CA beside it and pull "
                "a 2.5 mm zip tie tight through the two holes over its roof and round under the block. "
                "The GPS module presses under the two lips, its lead runs down inside the riser. The VTX "
                "pigtail goes through the tab on the left, its antenna pointing back; the receiver's antenna ends go "
                "in the tubes."
            ),
        )
    ]
