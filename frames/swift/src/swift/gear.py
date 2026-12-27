"""What the frame carries, as envelopes for the clearance checks and the pictures. The named parts use
their published sizes, rounded up a little; see README for where each number comes from."""

from functools import lru_cache
from math import cos, radians, sin

from build123d import Axis, Cylinder, Part, Plane, Pos, RectangleRounded, extrude

from . import params as P
from .geometry import MIN_Z, box, cyl

ESC = (46.0, 44.5, 8.5)  # SpeedyBee BLS 55A class 4-in-1 (45.6 x 44 x 8.1), 30.5 holes, on gummies
ESC_Z = P.Z_PLATE + P.LOCK_NUT[1]  # on the nuts that lock the stack's bolts to the carbon
FC = (42.0, 40.0, 8.0)  # SpeedyBee F405 V4 class FC (41.6 x 39.4 x 7.8)
FC_Z = ESC_Z + P.ESC_HOLE + P.BOARD_GAP  # grommet on washer on grommet
RX = (18.0, 13.0, 4.0)  # an ELRS receiver, on top of the FC
RX_Y = -6.0
RX_Z = FC_Z + FC[2] + 0.5
VTX = (25.0, 41.0, 12.0)  # Rush Tank Max Solo (40 x 24 x 10.5 listed) with its fan, lengthwise, in its tray
VTX_Z = P.Z_PLATE + 1.5
PACKS = {  # what the deck is checked with: across, along, up
    "6S LiPo up to 45 x 80 x 45": (45.0, 80.0, 45.0),
    "6S1P 21700 Li-ion, 3 x 2 cells": (66.0, 72.0, 45.0),  # 21.5 mm cells lying along the frame, plus wrap
}
BATTERY = PACKS["6S LiPo up to 45 x 80 x 45"]
BATTERY_Y = 0.0
PAD_T = 2.8  # thicker than the deck screws' heads, which stay reachable through the mat's holes
CAP = (13.0, 27.0, 31.0)  # the ESC's low-ESR capacitor (1000 uF 35 V / 680 uF 50 V, 12.5 x 25): d, length, y
CAP_Z = P.Z_PLATE + 1.5  # it lies across the frame in front of the stack, in its cradle


def capacitor() -> Part:
    d, length, y = CAP
    return Pos(0, y, CAP_Z + d / 2) * Cylinder(d / 2, length, rotation=(0, 90, 0))


# the widest the cradle takes, a 22 mm analog camera (19 mm with its shims): width, ahead / behind the
# side screws, lens diameter, lens length
CAMERA = (22.0, 5.0, 9.0, 14.0, 12.0)
CAM_PIVOT = (0.0, 51.0, 21.4)  # low enough that the 20 deg tilt clears the flat ceiling behind the deck
TILT = (20.0, 45.0)
EYE = (12.5, 17.0, 20.0, 5.0, -3.0, 32.0)  # the nose's window, off the camera's middle axis: half width, how far up and
# down, corner radius, from / to. Its sill lies low: the lens reaches out over it, and the shell has to lift off past it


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
    rx, up, down, r, d0, d1 = EYE
    o = tuple(CAM_PIVOT[i] + d0 * ax[i] for i in range(3))
    plane = Plane(origin=o, x_dir=(1, 0, 0), z_dir=ax)
    middle = (up - down) / 2 * (1 if plane.y_dir.Z > 0 else -1)
    return extrude(plane * Pos(0, middle) * RectangleRounded(2 * rx, up + down, r), amount=d1 - d0)


LOLLIPOP = (30.0, 26.0, 12.0)  # the VTX antenna on the SMA: stem length, head diameter, head thickness


def lollipop() -> Part:
    """The single analog VTX antenna, straight out of the tail's SMA bulkhead."""
    from . import shell as S

    mouth, d = S.sma_axis()
    s0 = P.SMA[4]  # it screws onto the bulkhead's thread, at the boss's outer face
    stem, head_d, head_t = LOLLIPOP
    return S.along(mouth, d, s0, s0 + stem, 8.0) + S.along(mouth, d, s0 + stem, s0 + stem + head_t, head_d)


# a short LED strip on the back of the light bar's pipe, inside the hull's nose (a 5 mm wide WS2812-2020 strip, 4 LEDs,
# on tape): length, thickness with the tape, height, its back y
LED = (24.0, 2.2, 5.0, 57.1)


def led_strip() -> Part:
    length, t, h, y0 = LED
    zc = P.Z_MID - P.LIGHT_BAR[1] / 2 - 0.9
    return box(-length / 2, y0, zc - h / 2, length / 2, y0 + t, zc + h / 2)


WIRE_D = 4.5  # a 12 AWG silicone wire over its insulation; the lead is two of them
LEAD_D = 10.0  # the room the pair needs inside, slack and all
LEAD_START = (-25.5, 18.7, 25.7)  # y and z where it comes up behind the boards, z of its run over the VTX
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
    top = P.Z_PLATE + P.MOTOR_H
    return cyl(*xy, P.Z_PLATE, top, P.MOTOR_D) + cyl(*xy, top, top + 12, 5.0)


def bell(xy) -> Part:
    return cyl(*xy, P.Z_PLATE + 0.8, P.Z_PLATE + P.MOTOR_H, P.MOTOR_D + 0.6)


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
    from . import covers as K

    out = {
        "esc": (stacked(ESC, ESC_Z, P.ESC_HOLE), "pcb", 1.0),
        "fc": (stacked(FC, FC_Z, P.FC_HOLE), "pcb", 1.0),
        "rx": (_board(RX, RX_Z, RX_Y), "pcb", 1.0),
        "vtx": (_board(VTX, VTX_Z, P.VTX_Y), "pcb", 1.0),
        "camera": (camera(), "camera", 1.0),
        "capacitor": (capacitor(), "battery", 1.0),
        "battery": (battery(), "battery", 1.0),
        "lollipop": (lollipop(), "camera", 1.0),
        "led": (led_strip(), "pcb", 1.0),
        "lead": (lead(), "battery", 1.0),
        "xt60": (xt60(), "accent", 1.0),
    }
    for q, xy in P.MOTORS.items():
        out[f"motor_{q}"] = (motor(xy), "motor", 1.0)
        out[f"wires_{q}"] = (K.leads(q) + K.lead_sleeve(q), "camera", 1.0)
        out[f"prop_{q}"] = (prop(xy), "prop", 0.25)
    return out
