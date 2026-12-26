"""What the frame carries, as envelopes for the clearance checks and the pictures: common published
outer sizes of 5" class parts, rounded up, not any one product."""

from functools import lru_cache
from math import cos, radians, sin

from build123d import Axis, Cylinder, Part, Plane, Pos, RectangleRounded, extrude

from pebble import params as P
from pebble.geometry import MIN_Z, box, cyl

ESC = (38.0, 38.0, 6.0)  # 4-in-1, 30.5 holes, on gummies
ESC_Z = P.T_PLATE + P.LOCK_NUT[1]  # on the nuts that lock the stack's bolts to the plate
FC = (36.0, 36.0, 6.0)
FC_Z = ESC_Z + P.ESC_HOLE + P.BOARD_GAP  # grommet on washer on grommet
RX = (11.0, 16.0, 3.0)  # a small ELRS receiver, on top of the FC
RX_Y = -8.0
RX_Z = FC_Z + FC[2] + 1.0
VTX = (25.0, 25.0, 8.0)  # a "lite" digital air unit with its heat sink, on its seat in the tail
VTX_SEAT = 5.4  # the seat's height: a belly screw's nut fits under the unit's edge
VTX_Z = P.T_PLATE + VTX_SEAT
PACKS = {"6S LiPo 1100-1300 mAh, up to 35 x 75 x 35": (35.0, 75.0, 35.0)}  # across, along, up
BATTERY = PACKS["6S LiPo 1100-1300 mAh, up to 35 x 75 x 35"]
BATTERY_Y = 3.0
PAD_T = 2.8  # thicker than the deck screws' heads, which stay reachable through the mat's holes
CAMERA = (19.0, 5.0, 7.0, 14.0, 11.0)  # width, body ahead of / behind the side screws, lens diameter, length
CAM_PIVOT = (0.0, 47.0, 19.5)
TILT = (20.0, 45.0)
EYE = (11.0, 15.5, 5.0, -3.0, 30.0)  # the nose's window: half width, half height, corner radius, from / to


def camera(tilt: float = 30.0, grow: float = 0.0, lens_extra: float = 0.0) -> Part:
    w, ahead, behind, lens_d, lens_l = CAMERA
    h = w / 2 + grow
    body = box(-h, -behind - grow, -h, h, ahead + grow, h)
    lens = Pos(0, ahead, 0) * Cylinder(lens_d / 2 + grow, lens_l + grow + lens_extra, rotation=(-90, 0, 0), align=MIN_Z)
    return (body + lens).rotate(Axis.X, tilt).translate(CAM_PIVOT)


def camera_sweep(grow: float = 0.3) -> Part:
    out = camera(TILT[0], grow)
    for a in range(int(TILT[0]) + 5, int(TILT[1]) + 1, 5):
        out += camera(a, grow)
    return out


def eye() -> Part:
    """The nose's window: a rounded-rectangle tunnel along the camera's middle tilt."""
    a = radians((TILT[0] + TILT[1]) / 2)
    ax = (0.0, cos(a), sin(a))
    rx, rz, r, d0, d1 = EYE
    o = tuple(CAM_PIVOT[i] + d0 * ax[i] for i in range(3))
    return extrude(Plane(origin=o, x_dir=(1, 0, 0), z_dir=ax) * RectangleRounded(2 * rx, 2 * rz, r), amount=d1 - d0)


WIRE_D = 4.5  # a 12 AWG silicone wire over its insulation; the lead is two of them
LEAD_D = 10.0  # the room the pair needs inside, slack and all
LEAD_START = (-25.0, 9.0, 23.6)  # y and z where it comes up behind the boards, z of its run over the VTX
XT60 = (16.4, 8.6, 34.0)  # a mated pair: across, along, up; it stands behind the pack, tied to its strap


def lead() -> Part:
    """The battery lead: up from the ESC's back edge, aft over the VTX, up through the deck's tail."""
    y0, z0, z1 = LEAD_START
    y1, r = P.LEAD[2], LEAD_D / 2
    out = cyl(0, y0, z0, z1, LEAD_D)
    out += Pos(0, y0, z1) * Cylinder(r, y0 - y1, rotation=(90, 0, 0), align=MIN_Z)
    for sx in (1, -1):
        out += cyl(sx * WIRE_D / 2, y1, z1, P.Z_FLAT + 8.0, WIRE_D)
    return out


def xt60() -> Part:
    w, t, h = XT60
    y, z = P.LEAD[2], P.Z_FLAT + 8.0
    return box(-w / 2, y - t / 2 - 1.5, z, w / 2, y + t / 2 - 1.5, z + h)


def motor(xy) -> Part:
    top = P.T_PLATE + P.MOTOR_H
    return cyl(*xy, P.T_PLATE, top, P.MOTOR_D) + cyl(*xy, top, top + 12, 5.0)


def bell(xy) -> Part:
    return cyl(*xy, P.T_PLATE + 0.8, P.T_PLATE + P.MOTOR_H, P.MOTOR_D + 0.6)


def prop(xy) -> Part:
    return cyl(*xy, P.PROP_Z[0] + 0.5, P.PROP_Z[1] - 0.5, P.PROP_D)


def keepout(xy) -> Part:
    return cyl(*xy, P.PROP_Z[0], P.PROP_Z[1], 2 * P.PROP_KEEPOUT)


def battery(size=None) -> Part:
    w, length, h = size or BATTERY
    z = P.Z_FLAT + PAD_T
    return box(-w / 2, BATTERY_Y - length / 2, z, w / 2, BATTERY_Y + length / 2, z + h)


def _board(size, z, y=0.0) -> Part:
    return box(-size[0] / 2, y - size[1] / 2, z, size[0] / 2, y + size[1] / 2, z + size[2])


def stacked(size, z, at_hole: float) -> Part:
    """A board of the stack: its envelope with the four corners open, and in each the silicone grommet, `at_hole`
    high, that the bolt really clamps. The board's own holes are BOARD_HOLE: nothing wider than a bolt passes them."""
    out, h = _board(size, z), P.STACK / 2
    for x, y in ((sx * h, sy * h) for sx in (1, -1) for sy in (1, -1)):
        out = out - cyl(x, y, z - 1, z + size[2] + 1, P.GROMMET_D + 1.0)
        out = out + cyl(x, y, z, z + at_hole, P.GROMMET_D)
    for x, y in ((sx * h, sy * h) for sx in (1, -1) for sy in (1, -1)):
        out = out - cyl(x, y, z - 1, z + at_hole + 1, P.D_M3)
    return out


@lru_cache(maxsize=1)
def build() -> dict[str, tuple[Part, str, float]]:
    out = {
        "esc": (stacked(ESC, ESC_Z, P.ESC_HOLE), "pcb", 1.0),
        "fc": (stacked(FC, FC_Z, P.FC_HOLE), "pcb", 1.0),
        "rx": (_board(RX, RX_Z, RX_Y), "pcb", 1.0),
        "vtx": (_board(VTX, VTX_Z, P.VTX_Y), "pcb", 1.0),
        "camera": (camera(), "camera", 1.0),
        "battery": (battery(), "battery", 1.0),
        "lead": (lead(), "battery", 1.0),
        "xt60": (xt60(), "accent", 1.0),
    }
    for q, xy in P.MOTORS.items():
        out[f"motor_{q}"] = (motor(xy), "motor", 1.0)
        out[f"prop_{q}"] = (prop(xy), "prop", 0.25)
    return out
