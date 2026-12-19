"""Every dimension that shapes Blizzard 7" (Aerospace Orbiter Spaceplane).

Millimetres; origin at the centre of the 30.5 stack, +X right, +Y forward, +Z up,
Z = 0 the underside of the bottom carbon plate.
"""

from math import atan2, cos, hypot, radians, sin, sqrt

# --- props, layout and motors -------------------------------------------------------------------
LAYOUT = "true_x"
PROP_D = 177.8  # 7 inch
PROP_MARGIN = 2.5
TIP_GAP_MIN = 25.0
WHEELBASE = 300.0
MOTOR_D = 34.0  # 2806.5 / 2807
MOTOR_H = 20.0
MOTOR_HOLES = (16.0, 19.0)  # 16x16 and 19x19 M3 slots
MOTOR_BORE = 7.0

QUADS = ("front_right", "front_left", "rear_right", "rear_left")
_SIGN = {"front_right": (1, 1), "front_left": (-1, 1), "rear_right": (1, -1), "rear_left": (-1, -1)}

U_MOTOR = WHEELBASE / 2
_A = U_MOTOR / sqrt(2)
MOTORS = {q: (_SIGN[q][0] * _A, _SIGN[q][1] * _A) for q in QUADS}
PROP_KEEPOUT = PROP_D / 2 + PROP_MARGIN


def sign(quad: str) -> tuple[int, int]:
    return _SIGN[quad]


def arm_dir(quad: str) -> tuple[float, float]:
    mx, my = MOTORS[quad]
    d = hypot(mx, my)
    return mx / d, my / d


def arm_angle(quad: str) -> float:
    dx, dy = arm_dir(quad)
    return atan2(dy, dx)


def arm_len(quad: str) -> float:
    mx, my = MOTORS[quad]
    return hypot(mx, my)


def on_arm(quad: str, u: float, v: float = 0.0) -> tuple[float, float]:
    dx, dy = arm_dir(quad)
    return (u * dx - v * dy, u * dy + v * dx)


# --- vertical stackup (sandwich-clamped 8 mm replaceable arms) ----------------------------------
ARCH = "sandwich"
T_BOTTOM = 2.5
T_ARM = 8.0  # 6 -> 8 mm in v1.2: bending stiffness goes with the cube of it (see analysis.py)
T_CLAMP = 2.0
T_DECK = 2.0

Z_BOTTOM = 0.0
Z_ARM = Z_BOTTOM + T_BOTTOM  # 2.5
Z_CLAMP = Z_ARM + T_ARM  # 10.5
Z_FLOOR = Z_CLAMP + T_CLAMP  # 12.5 (electronics bay floor over clamped roots)
BAY_H = 28.0
Z_DECK = Z_FLOOR + BAY_H  # 40.5
Z_TOP = Z_DECK + T_DECK  # 42.5
Z_SPLIT = Z_ARM + min(2.5, T_ARM * 0.45)  # 5.0 mm waist seam
PROP_Z = (Z_CLAMP + MOTOR_H + 0.5, Z_CLAMP + MOTOR_H + 8.5)
ROOT_GAP = 1.0  # interlocking clearance between adjacent arm roots
U_BOLT = 36.0  # the inner arm bolt, inside the hull

# --- carbon skeleton outlines -------------------------------------------------------------------
BODY_HALF = [
    (0.0, 76.0),
    (18.0, 72.0),
    (26.0, 56.0),
    (34.0, 35.0),
    (34.0, -35.0),
    (25.0, -54.0),
    (22.0, -78.0),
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
    (19.8, -58.0),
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
W_CLAMP = 28.0  # arm width under the clamp and ears
W_MIN = 17.0  # arm width at motor pad
PAD_D = 38.0
PAD_WINDOWS = (11.0, 8.0)  # four lightening holes in the pad, between the motor's slots: radius, diameter
STRENGTH = 600.0  # MPa woven carbon
E_CARBON = 60_000.0  # MPa


def arm_width(u: float) -> float:
    """Full width under the clamp, then a straight taper to the motor pad."""
    u_pad = U_MOTOR - U_PAD
    if u <= U_CLAMP:
        return W_CLAMP
    if u >= u_pad:
        return W_MIN
    return W_CLAMP + (W_MIN - W_CLAMP) * (u - U_CLAMP) / (u_pad - U_CLAMP)


# --- fasteners and hardware holes ---------------------------------------------------------------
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

VTX_Y = -58.5  # behind clamp plate: sits directly on bottom plate
VTX_TRAY_HOLES = [(8.0, -42.0), (-8.0, -42.0), (8.0, -75.0), (-8.0, -75.0)]
CRADLE_HOLES = [(7.0, 50.0), (-7.0, 50.0)]
# the capacitor cradle's screws come up through the whole sandwich: bottom plate, front arm roots, clamp plate
CAP_HOLES = [(sx * 6.0, 30.5 + sy * 5.5) for sx in (1, -1) for sy in (1, -1)]

STRAP_X = 16.5
STRAP = (18.0, 3.0)
STRAP_Y = -6.0

# --- orbiter case & landing gear ----------------------------------------------------------------
GAP = 0.35
WALL = 1.8
Z_BELLY = -4.0
Z_GROUND = -18.0  # underside of the four aerospace ski-feet (14 mm belly clearance)
MASS_LIMIT = 300.0  # g: the 8 mm sandwich-clamped carbon skeleton plus its 6 standoffs
HAS_GPS = True
HAS_ACTION_CAM = False
SMA_POS = (0.0, -82.0, Z_TOP + 15.5)
SMA_RAKE_DEG = 35.0


def sma_dir() -> tuple[float, float, float]:
    r = radians(SMA_RAKE_DEG)
    return (0.0, -cos(r), sin(r))


# ---- fastening: where the printed orbiter shell is screwed, pinned and trapped (features in shell.py,
# the screws themselves in fastening.py) ----
HULL_LUGS = [(39.0, 0.0), (-39.0, 0.0), (28.9, 62.0), (-28.9, 62.0), (28.2, -66.0), (-28.2, -66.0)]
LUG_D = 8.0  # outside diameter of a hull lug
LUG_H = 6.5  # height of the top shell's half of a lug, above the split
LUG_CBORE = 3.2  # depth of the head's counterbore under the belly's half
STRIPE_Z = 15.8  # centre height of the vermilion thermal stripes, above lugs/clamp and below louvers
STRIPE_H = 5.4  # height of each thermal stripe
STRIPE_X = (33.4, 38.8)  # inner face seated in fuselage recess, outer visible face
STRIPE_SEAT_X = 31.4  # inner screw seat on fuselage flank backing bosses (2.0 mm grip)
STRIPE_SCREWS_Y = (-18.0, 18.0)  # fore-aft symmetric M2 self-tap screws into each stripe
PIN_U = 103.5  # station of the arm fairing's cross pin under the arm
PIN_LEN = 30.0  # M3 x 30
PIN_Z = Z_ARM - 1.7  # the pin's axis: its shank clears the arm's underside by 0.2 mm
POD_EAR = PAD_D / 2 + GAP + 2.4 + 4.1  # radius of the collar-to-skid bolts: their washers clear the collar's wall
POD_EAR_D = 8.4
POD_EAR_H = 6.0  # thickness of an ear, on the collar and on the skid
NUT_POCKET = 3.0  # depth of the M3 nyloc's hexagonal pocket under a skid ear
