"""Fastback 7", the grand tourer of the Armor Line: its name and colours, its props and motors, and where its arms
point.

One of the few modules that differ from frame to frame, with layout.py, body.py and tail.py. Millimetres; the origin
is the centre of the stack at the underside of the floor plate, +X right, +Y to the nose, +Z up. In an arm's own axes
`u` runs outward from the centre and `v` across."""

from math import cos, hypot, radians, sin

SLUG = "fastback"
LABEL = "Fastback"
STYLE = "GT Supercar Fastback Coupe"
COLORS = {  # what makes it Fastback in the pictures: crimson coachwork, and pearl silver on the pack's stop
    "shell": (0.74, 0.10, 0.13),
    "accent": (0.86, 0.88, 0.92),
}

# ---- props and motors ----------------------------------------------------------------------------------------------
PROP_D = 177.8
PROP_MARGIN = 2.5
PROP_KEEPOUT = PROP_D / 2 + PROP_MARGIN
TIP_GAP_MIN = 25.0
MOTOR_D = 34.0  # the bell of a 2806.5 or 2807
MOTOR_H = 20.0

# ---- the arms ------------------------------------------------------------------------------------------------------
LAYOUT = "wide_x"
U_MOTOR = 153.0  # the same on every Armor Line frame: one spare arm fits them all
TOWARDS = {  # a wide X: the motors stand further apart side to side than fore and aft, 42.9 degrees off the X axis
    "front_right": (114.0, 106.0),
    "front_left": (-114.0, 106.0),
    "rear_right": (114.0, -106.0),
    "rear_left": (-114.0, -106.0),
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
HAS_GPS = False
SMA_RAKE_DEG = 35.0  # the video antenna leans back, out from under the wing


def sma_dir() -> tuple[float, float, float]:
    r = radians(SMA_RAKE_DEG)
    return (0.0, -cos(r), sin(r))
