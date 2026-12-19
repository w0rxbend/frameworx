"""Every dimension that shapes Hawk 7" (Cinema Pro Deadcat Studio Shell).

Millimetres; origin at stack centre, +X right, +Y forward, +Z up."""

from math import cos, hypot, radians, sin

LAYOUT = "deadcat"
PROP_D = 177.8
PROP_MARGIN = 2.5
TIP_GAP_MIN = 25.0
WHEELBASE = 304.6
MOTOR_D = 34.0
MOTOR_H = 20.0
MOTOR_HOLES = (16.0, 19.0)
MOTOR_BORE = 7.0

QUADS = ("front_right", "front_left", "rear_right", "rear_left")
_SIGN = {"front_right": (1, 1), "front_left": (-1, 1), "rear_right": (1, -1), "rear_left": (-1, -1)}
MOTORS = {
    "front_right": (118.0, 97.0),
    "front_left": (-118.0, 97.0),
    "rear_right": (105.5, -110.0),
    "rear_left": (-105.5, -110.0),
}
PROP_KEEPOUT = PROP_D / 2 + PROP_MARGIN


def sign(quad: str) -> tuple[int, int]:
    return _SIGN[quad]


def arm_len(quad: str) -> float:
    mx, my = MOTORS[quad]
    return hypot(mx, my)


U_MOTOR = max(arm_len(q) for q in QUADS)


def arm_dir(quad: str) -> tuple[float, float]:
    mx, my = MOTORS[quad]
    L = hypot(mx, my)
    return mx / L, my / L


def on_arm(quad: str, u: float, v: float = 0.0) -> tuple[float, float]:
    dx, dy = arm_dir(quad)
    return (u * dx - v * dy, u * dy + v * dx)


ARCH = "sandwich"
T_BOTTOM = 2.5
T_ARM = 8.0  # 6 -> 8 mm in v1.2: bending stiffness goes with the cube of it (see analysis.py)
T_CLAMP = 2.0
T_DECK = 2.0

Z_BOTTOM = 0.0
Z_ARM = Z_BOTTOM + T_BOTTOM
Z_CLAMP = Z_ARM + T_ARM
Z_FLOOR = Z_CLAMP + T_CLAMP
BAY_H = 28.0
Z_DECK = Z_FLOOR + BAY_H
Z_TOP = Z_DECK + T_DECK
Z_SPLIT = Z_ARM + min(2.5, T_ARM * 0.45)
PROP_Z = (Z_CLAMP + MOTOR_H + 0.5, Z_CLAMP + MOTOR_H + 8.5)
ROOT_GAP = 1.0
U_BOLT = 36.0  # the inner arm bolt, inside the hull

BODY_HALF = [
    (0.0, 76.0),
    (18.0, 72.0),
    (25.5, 56.0),
    (34.0, 35.0),
    (34.0, -35.0),
    (24.5, -54.0),
    (21.5, -78.0),
    (14.0, -84.0),
    (0.0, -86.0),
]
CLAMP_HALF = [
    (0.0, 40.5),
    (26.0, 40.0),
    (34.0, 34.0),
    (34.0, -34.0),
    (26.0, -35.5),
    (0.0, -35.5),
]
DECK_HALF = [
    (0.0, 34.0),
    (20.0, 32.0),
    (23.5, 18.0),
    (23.5, -24.0),
    (19.6, -58.0),
    (15.0, -63.0),
    (0.0, -64.0),
]

BODY_ROUND = 3.0
# The arm along its own axis (u from the stack's centre). Both plates reach out along each arm in an "ear"
# that carries a second clamp bolt: the arm is free only from that bolt to the motor.
U_HULL = 48.0  # where the plates' body outline crosses the arm: the ears start here
U_BOLT2 = 67.0  # the outer clamp bolt, in the ears: the arm's root for bending
U_CLAMP = 73.0  # the ears' tips; the arm tapers from here
U_PAD = 16.0  # the taper ends this far short of the motor, at the pad
W_CLAMP = 28.0
W_MIN = 17.0
PAD_D = 38.0
PAD_WINDOWS = (11.0, 8.0)  # four lightening holes in the pad, between the motor's slots: radius, diameter
STRENGTH = 600.0
E_CARBON = 60_000.0


def arm_width(u: float) -> float:
    """Full width under the clamp, then a straight taper to the motor pad."""
    u_pad = U_MOTOR - U_PAD
    if u <= U_CLAMP:
        return W_CLAMP
    if u >= u_pad:
        return W_MIN
    return W_CLAMP + (W_MIN - W_CLAMP) * (u - U_CLAMP) / (u_pad - U_CLAMP)


STACK = 30.5
D_M3 = 3.2
D_M2 = 2.2
STANDOFF_D = 5.0
STACK_STANDOFFS = [
    (15.25, 15.25),
    (-15.25, 15.25),
    (15.25, -15.25),
    (-15.25, -15.25),
]
REAR_STANDOFFS = [
    (15.8, -56.0),
    (-15.8, -56.0),
]
STANDOFFS = STACK_STANDOFFS + REAR_STANDOFFS

VTX_Y = -58.5
VTX_TRAY_HOLES = [(8.0, -42.0), (-8.0, -42.0), (8.0, -75.0), (-8.0, -75.0)]
CRADLE_HOLES = [(7.0, 50.0), (-7.0, 50.0)]
# the capacitor cradle's screws come up through the whole sandwich: bottom plate, front arm roots, clamp plate
CAP_HOLES = [(sx * 6.0, 30.5 + sy * 5.5) for sx in (1, -1) for sy in (1, -1)]

STRAP_X = 16.5
STRAP = (18.0, 3.0)
STRAP_Y = -6.0

GAP = 0.35
WALL = 1.8
Z_BELLY = -4.0
Z_GROUND = -20.0
MASS_LIMIT = 300.0  # 250 before v1.2: the 8 mm arms and the eight clamp ears add ~80 g of carbon
HAS_GPS = True
HAS_ACTION_CAM = True
SMA_POS = (0.0, -82.0, Z_TOP + 16.0)
SMA_RAKE_DEG = 35.0


def sma_dir() -> tuple[float, float, float]:
    r = radians(SMA_RAKE_DEG)
    return (0.0, -cos(r), sin(r))


# ---- fastening: where the printed shell is screwed, pinned and trapped (features in shell.py, the screws
# themselves in fastening.py) ----
HULL_LUGS = [(39.0, 0.0), (-39.0, 0.0), (28.9, 62.0), (-28.9, 62.0), (28.2, -66.0), (-28.2, -66.0)]
LUG_D = 8.0  # outside diameter of a hull lug
LUG_H = 6.5  # height of the top shell's half of a lug, above the split
LUG_CBORE = 3.2  # depth of the head's counterbore under the belly's half
SHOE_X = 17.0  # half-width of the action-camera pad on the front roof crown
SHOE_Y = (38.0, 58.0)  # fore-aft span of the action-camera pad, 1.5 mm ahead of the battery
SHOE_SCREWS = [(10.5, 43.0), (-10.5, 43.0)]  # two M2 screws up through the front roof from inside on the bench
SIDE_Y = (-24.0, 24.0)  # fore-aft span of the teal studio accent strips
SIDE_Z = (13.0, 19.5)  # vertical span of the teal strips, on the lower vertical flank above the middle lug
SIDE_SCREWS_Y = (-16.0, 16.0)  # two M2 screws per strip, driven horizontally from inside the top shell on the bench
SIDE_SCREW_Z = (SIDE_Z[0] + SIDE_Z[1]) / 2
PIN_U = 105.0  # station of each arm fairing's cross pin under the arm
PIN_LEN = 30.0  # M3 x 30
PIN_Z = Z_ARM - 1.7  # the pin's axis: its shank clears the arm's underside by 0.2 mm
POD_EAR = PAD_D / 2 + GAP + 2.4 + 4.1  # radius of the collar-to-ski bolts: their washers clear the collar's wall
POD_EAR_D = 8.4
POD_EAR_H = 6.0  # thickness of an ear, on the collar and on the ski
NUT_POCKET = 3.0  # depth of the M3 nyloc's hexagonal pocket under a ski ear
