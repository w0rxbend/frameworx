"""Envelopes of the parts the frame is built round. They are not exported for manufacture:
they exist so the clearance checks and the renders show a dressed quad, not bare carbon.

Sizes are the manufacturers' published outer dimensions rounded up; where a part has no
single standard (camera, battery) the envelope is the common worst case and is a parameter.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, hypot, radians, sin

from build123d import Align, Axis, Box, Cylinder, Part, Plane, Pos, Sphere, Vector

from stinger import design, motor_data
from stinger import params as P

MIN_Z = (Align.CENTER, Align.CENTER, Align.MIN)

# --- SpeedyBee F405 V3/V4 stack (30.5 x 30.5, M3) ------------------------------------------
ESC_SIZE = (45.6, 44.0, 8.0)  # BLS 55A 4-in-1
FC_SIZE = (41.6, 39.4, 7.8)
STACK_H = 18.3  # deck to the top of the FC, standoffs and grommets included
ESC_Z = P.Z_DECK + 2.5
FC_Z = P.Z_DECK + STACK_H - FC_SIZE[2]

# --- analog VTX ------------------------------------------------------------------------------
VTX_SIZE = (28.0, 28.0, 7.0)  # SpeedyBee TX800 with its heat sink; 20 x 20 holes
VTX_LARGE_SIZE = (36.0, 36.0, 8.0)  # 30.5 x 30.5 class (Rush Tank Ultimate, Unify Pro32 HV)
VTX_Z = P.Z_BAY + 5.0  # on 5 mm spacers above the bay floor
VTX_LARGE_AT: tuple[float, float] | None = None  # where the 30.5 class VTX goes, if not where the small one does

# --- camera ----------------------------------------------------------------------------------
# the camera's side screws; the tilt axis runs along X through this point, 1 mm above mid-height of the bay
CAM_PIVOT = (0.0, P.F[1] + 7.0, (P.Z_BAY + P.Z_TOP) / 2 + 1.0)
CAM_TILT = 30.0  # nominal up-tilt, degrees
CAM_TILT_RANGE = (15.0, 45.0)


@dataclass(frozen=True)
class Camera:
    name: str
    width: float  # also the height: these cameras are square from the front
    body_front: float  # body front face ahead of the side screws
    body_rear: float  # body rear face behind the side screws
    lens_d: float
    lens_len: float  # lens tip ahead of the body front face
    screw: float  # side screw thread


CAM_MICRO = Camera("micro 19 mm", 19.0, 5.0, 7.0, 14.0, 11.0, 2.0)  # Ratel 2 / Razer Micro / Phoenix 2
CAM_MINI = Camera("mini 22 mm", 22.0, 6.0, 8.0, 17.0, 12.0, 2.0)  # Razer Mini / Phoenix 2 Mini (21-22)

# --- drive -----------------------------------------------------------------------------------
MOTOR_D, MOTOR_H = 28.0, 19.5  # 2207 / 2306: the bell, and its top above the mount face
SHAFT_D, SHAFT_H = 5.0, 13.0
PROP_T = 7.0  # swept thickness of a 5.1 x 3.6 blade

# --- battery ---------------------------------------------------------------------------------
BATTERY_SIZE = (38.0, 78.0, 40.0)  # 6S 1100-1300 mAh; a 4S 1500 is smaller in every direction
BATTERY_Y = -8.0  # slid back: leaves the front of the deck to the action-camera mount
PAD_T = 1.6  # battery pad between the deck and the pack

# --- power ------------------------------------------------------------------------------------
XT60 = (15.8, 8.2, 16.0)  # connector body: width, thickness, length; its mate is the same again
XT60_TILT = 30.0  # the socket leans back this far from upright: a plug goes in past the props, one-handed
XT60_Y: float | None = None  # station where the two wires cross the top plate, in its tail notch
XT60_SEAT: tuple[float, float] | None = None  # (y, z) of its lower face, where the rule below does not fit
XT60_LIFT = 6.0  # the connector's lower end above the top plate
HAND_L = 15.0  # the end of the battery's plug that has to be free all round, for a finger and a thumb
CUPS = (12.0, 5.0, 8.0)  # solder cups and heat-shrink below the body
WIRE_D, WIRE_X = 4.5, 3.2  # 12 AWG silicone lead, and half the distance between the two
LEAD: list[tuple[float, float, float]] | None = None  # its run from the ESC to the tail, if not the usual one
CAP_D, CAP_L = 10.0, 20.0  # low-ESR capacitor: 1000 uF 35 V; the sevens take a 12.5 x 30 mm can
CAP_AT: tuple[float, float] = (0.0, 35.5)  # its middle
CAP_ALONG = "x"  # the way it lies
CAP_TIES: tuple[tuple[float, float], tuple[float, float]] | None = None  # the two deck holes its zip tie goes through


def box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> Part:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cylinder(x: float, y: float, z0: float, z1: float, d: float) -> Part:
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=MIN_Z)


def _slab(size, z0: float, center=(0.0, 0.0)) -> Part:
    return box(
        center[0] - size[0] / 2,
        center[1] - size[1] / 2,
        z0,
        center[0] + size[0] / 2,
        center[1] + size[1] / 2,
        z0 + size[2],
    )


def camera(cam: Camera = CAM_MICRO, tilt: float = CAM_TILT, grow: float = 0.0) -> Part:
    """Camera body + lens at the given up-tilt. `grow` pads every face (used for pockets)."""
    w = cam.width / 2 + grow
    body = box(-w, -cam.body_rear - grow, -w, w, cam.body_front + grow, w)
    lens = Pos(0, cam.body_front, 0) * Cylinder(
        cam.lens_d / 2 + grow, cam.lens_len + grow, rotation=(-90, 0, 0), align=MIN_Z
    )
    return (body + lens).rotate(Axis.X, tilt).translate(Vector(*CAM_PIVOT))


def camera_sweep(cam: Camera = CAM_MICRO, grow: float = 0.3, step: float = 5.0) -> Part:
    """Everything the camera touches over the whole tilt range."""
    lo, hi = CAM_TILT_RANGE
    out, a = camera(cam, lo, grow), lo + step
    while a <= hi + 1e-6:
        out = out + camera(cam, a, grow)
        a += step
    return out


def motor(xy) -> Part:
    """Its foot, as wide as the widest of the frame's motors, the bell above it, the shaft."""
    drawn = motor_data.named(design.MOTORS)
    foot, low = 2 * max(m.foot_r for m in drawn), P.Z_MID + min(m.bell_z for m in drawn)
    top = P.Z_MID + MOTOR_H
    return (
        cylinder(*xy, P.Z_MID, low, foot)
        + cylinder(*xy, low, top, MOTOR_D)
        + cylinder(*xy, top, top + SHAFT_H, SHAFT_D)
    )


def prop(xy) -> Part:
    z = P.Z_MID + MOTOR_H + 1.0
    return cylinder(*xy, z, z + PROP_T, P.PROP_D)


def prop_keepout(xy) -> Part:
    """Where no body or accessory material may be: the prop disc plus margin over the blade band."""
    return cylinder(*xy, P.PROP_Z[0], P.PROP_Z[1], 2 * P.PROP_KEEPOUT_R)


def xt60_seat() -> tuple[float, float]:
    """(y, z) of the middle of the connector's lower face."""
    if XT60_SEAT is not None:
        return XT60_SEAT
    y = P.R[1] - 5.6 if XT60_Y is None else XT60_Y
    return y - XT60_LIFT * sin(radians(XT60_TILT)) / cos(radians(XT60_TILT)), P.Z_ROOF + XT60_LIFT


def along_plug(part: Part) -> Part:
    """A part drawn upright on the connector's axis (its lower face on Z = 0) -> its place on the tail."""
    y, z = xt60_seat()
    return part.rotate(Axis.X, XT60_TILT).translate(Vector(0.0, y, z))


def xt60() -> Part:
    """The quad's connector with its solder cups, and the battery's half plugged into it."""
    w, t, h = XT60
    cw, ct, ch = CUPS
    upright = box(-w / 2, -t / 2, 0.0, w / 2, t / 2, 2 * h) + box(-cw / 2, -ct / 2, -ch, cw / 2, ct / 2, 0.01)
    return along_plug(upright)


def lead_path() -> list[tuple[float, float, float]]:
    """One wire of the power lead, as (extra distance from the centre line, y, z): from the ESC's rear edge
    along the bay floor and up to the socket."""
    if LEAD is not None:
        return LEAD
    y_up, r = P.R[1] + 3.5, WIRE_D / 2 + 0.2
    y_cross = P.R[1] - 5.6 if XT60_Y is None else XT60_Y
    over = P.Z_TOP - 4.1  # between the tail mount and the top plate
    apart = 4.2  # the two wires go up either side of the antenna's pigtail
    return [
        (0.0, -ESC_SIZE[1] / 2 - r, ESC_Z + 1.0),
        (0.0, P.VTX_BAY_Y + 18.0, P.Z_BAY + r),
        (0.0, P.VTX_BAY_Y - 10.0, P.Z_BAY + r),
        (apart, y_up, P.Z_BAY + r),
        (apart, y_up, over),
        (0.0, y_cross, over),
        (0.0, y_cross, P.Z_ROOF - 0.5),
    ]


def rod(a, b, d: float) -> Part:
    """A round bar between two points, with a ball on its second end so a bent wire is one body."""
    n = Vector(*b) - Vector(*a)
    bar = Plane(origin=a, z_dir=n) * Cylinder(d / 2, n.length, align=MIN_Z)
    return bar + Pos(*b) * Sphere(d / 2)


def power_lead() -> Part:
    points = lead_path()
    out = None
    for sx in (1, -1):
        for a, b in zip(points, points[1:], strict=False):
            seg = rod((sx * (WIRE_X + a[0]), *a[1:]), (sx * (WIRE_X + b[0]), *b[1:]), WIRE_D)
            out = seg if out is None else out + seg
    return out


def cap_z() -> float:
    """Height of the can's axis: it lies in a saddle with 1.6 mm of TPU under it."""
    return P.Z_BAY + 1.6 + CAP_D / 2 + 0.2


def capacitor() -> Part:
    (x, y), z, half = CAP_AT, cap_z(), CAP_L / 2
    if CAP_ALONG == "x":
        return Pos(x - half, y, z) * Cylinder(CAP_D / 2, CAP_L, rotation=(0, 90, 0), align=MIN_Z)
    return Pos(x, y - half, z) * Cylinder(CAP_D / 2, CAP_L, rotation=(-90, 0, 0), align=MIN_Z)


def cap_to_esc() -> float:
    """Gap in plan between the can and the ESC, where the power pads are: the leads' free length."""
    a, b = capacitor().bounding_box(), ESC_SIZE
    dx = max(a.min.X - b[0] / 2, -b[0] / 2 - a.max.X, 0.0)
    dy = max(a.min.Y - b[1] / 2, -b[1] / 2 - a.max.Y, 0.0)
    return hypot(dx, dy)


def vtx_large() -> Part:
    return _slab(VTX_LARGE_SIZE, VTX_Z, VTX_LARGE_AT or (0.0, P.VTX_BAY_Y))


def battery() -> Part:
    return _slab(BATTERY_SIZE, P.Z_ROOF + PAD_T, (0.0, BATTERY_Y))


@lru_cache(maxsize=1)
def build() -> dict[str, tuple[Part, str, float]]:
    """name -> (part, colour key, opacity) for the renders."""
    out: dict[str, tuple[Part, str, float]] = {
        "esc": (_slab(ESC_SIZE, ESC_Z), "pcb", 1.0),
        "fc": (_slab(FC_SIZE, FC_Z), "pcb", 1.0),
        "vtx": (_slab(VTX_SIZE, VTX_Z, (0.0, P.VTX_BAY_Y)), "pcb", 1.0),
        "camera": (camera(), "camera", 1.0),
        "battery": (battery(), "battery", 1.0),
        "xt60": (xt60(), "highlight", 1.0),
        "power_lead": (power_lead(), "highlight", 1.0),
        "capacitor": (capacitor(), "battery", 1.0),
    }
    for name, xy in P.MOTORS.items():
        out[f"motor_{name}"] = (motor(xy), "motor", 1.0)
        out[f"prop_{name}"] = (prop(xy), "prop", 0.28)
    out.update(EXTRA)
    for name, (part, _c, _o) in out.items():
        part.label = name
    return out


EXTRA: dict[str, tuple[Part, str, float]] = {}  # gear a sibling design adds: name -> (part, colour key, opacity)
