"""Hawk 7", the camera ship of the Armor Line: its name and colours, its props and motors, and where its arms point.

One of the few modules that differ from frame to frame, with layout.py, body.py and tail.py. Millimetres; the origin
is the centre of the stack at the underside of the floor plate, +X right, +Y to the nose, +Z up. In an arm's own axes
`u` runs outward from the centre and `v` across."""

from math import cos, hypot, radians, sin

SLUG = "hawk"
LABEL = "Hawk"
STYLE = "Titanium Cinema Deadcat"
COLORS = {  # what makes it Hawk in the pictures: titanium silver, and one accent on the pack's stop
    "shell": (0.66, 0.67, 0.68),
    "accent": (0.06, 0.72, 0.72),
}

# ---- props and motors ----------------------------------------------------------------------------------------------
PROP_D = 177.8
PROP_MARGIN = 2.5
PROP_KEEPOUT = PROP_D / 2 + PROP_MARGIN
TIP_GAP_MIN = 25.0
MOTOR_D = 34.0  # the bell of a 2806.5 or 2807
MOTOR_H = 20.0

# ---- the arms ------------------------------------------------------------------------------------------------------
LAYOUT = "deadcat"
U_MOTOR = 153.0  # the same on every Armor Line frame: one spare arm fits them all
TOWARDS = {  # the front pair stands wider than the rear one: 39.4 and 46.2 degrees off the X axis
    "front_right": (118.0, 97.0),
    "front_left": (-118.0, 97.0),
    "rear_right": (105.5, -110.0),
    "rear_left": (-105.5, -110.0),
}
QUADS = tuple(TOWARDS)


def sign(quad: str) -> tuple[int, int]:
    x, y = TOWARDS[quad]
    return (1 if x > 0 else -1, 1 if y > 0 else -1)


def arm_dir(quad: str) -> tuple[float, float]:
    x, y = TOWARDS[quad]
    n = hypot(x, y)
    return x / n, y / n


def on_arm(quad: str, u: float, v: float = 0.0) -> tuple[float, float]:
    dx, dy = arm_dir(quad)
    return (u * dx - v * dy, u * dy + v * dx)


MOTORS = {q: on_arm(q, U_MOTOR) for q in QUADS}
WHEELBASE = 2 * U_MOTOR

# ---- what this frame carries ---------------------------------------------------------------------------------------
HAS_GPS = True
SMA_RAKE_DEG = 35.0  # the video antenna leans back


def sma_dir() -> tuple[float, float, float]:
    r = radians(SMA_RAKE_DEG)
    return (0.0, -cos(r), sin(r))
