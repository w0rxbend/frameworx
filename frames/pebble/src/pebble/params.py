"""Every number that shapes Pebble. Millimetres; origin at the centre of the stack, +X right, +Y forward,
+Z up, Z = 0 the underside of the carbon plate.

The skeleton is carbon: one 5 mm plate (body, four arms, motor pads) and a 2 mm deck on four standoffs.
Everything you see is printed: the plate's mid-plane Z_MID is the parting line, and every shell sits on
it, the upper ones from above, the lower ones from below, each printed standing on that rim.
"""

from math import sqrt

# --- props and motors ----------------------------------------------------------------------------
PROP_D = 129.5  # 5.1 inch
PROP_MARGIN = 2.5
TIP_GAP_MIN = 20.0
WHEELBASE = 225.0  # analysis.wheelbase_study(): the smallest round size whose props clear the shell
MOTOR_D = 28.0  # 2207 / 2306 bell
MOTOR_H = 17.0
MOTOR_HOLES = 16.0  # 16x16 M3
MOTOR_BORE = 7.0

QUADS = ("front_right", "front_left", "rear_right", "rear_left")
_SIGN = {"front_right": (1, 1), "front_left": (-1, 1), "rear_right": (1, -1), "rear_left": (-1, -1)}


def sign(quad: str) -> tuple[int, int]:
    return _SIGN[quad]


def arm_dir(quad: str) -> tuple[float, float]:
    sx, sy = _SIGN[quad]
    return sx / sqrt(2), sy / sqrt(2)


def on_arm(quad: str, u: float, v: float = 0.0) -> tuple[float, float]:
    """A point u along the arm from the centre and v to its left."""
    dx, dy = arm_dir(quad)
    return (u * dx - v * dy, u * dy + v * dx)


U_MOTOR = WHEELBASE / 2
MOTORS = {q: on_arm(q, U_MOTOR) for q in QUADS}
PROP_KEEPOUT = PROP_D / 2 + PROP_MARGIN

# --- heights -------------------------------------------------------------------------------------
T_PLATE = 5.0
Z_MID = T_PLATE / 2  # the parting line of every shell
T_DECK = 2.0
Z_DECK = 30.0  # underside of the deck
Z_FLAT = Z_DECK + T_DECK  # the top shell is flush with the deck
PROP_Z = (T_PLATE + MOTOR_H + 0.5, T_PLATE + MOTOR_H + 8.5)

# --- carbon plate --------------------------------------------------------------------------------
# the body, right half, nose to tail (a spline is drawn through these)
BODY = [
    (0.0, 64.0),
    (8.5, 61.5),
    (13.5, 55.0),
    (18.0, 43.0),
    (22.5, 25.0),
    (24.0, 8.0),
    (24.0, -8.0),
    (22.5, -25.0),
    (19.0, -42.0),
    (14.5, -54.0),
    (8.5, -62.0),
    (0.0, -65.0),
]
U_CLAMP = 34.0  # where the arm leaves the body
W_CLAMP = 20.0
W_MIN = 12.0
PAD_D = 32.0
BLEND = 2.0  # small: the shells' skirts must cover the plate's inside corners
STRENGTH = 600.0  # MPa, woven carbon
E_CARBON = 60_000.0


def arm_width(u: float) -> float:
    """Fully stressed taper: width follows the bending moment F (U_MOTOR - u) down to W_MIN."""
    if u <= U_CLAMP:
        return W_CLAMP
    return max(W_MIN, W_CLAMP * (U_MOTOR - u) / (U_MOTOR - U_CLAMP))


STACK = 30.5  # M3
# One M3 line at each corner of the stack does both jobs. From below: the bolt, the plate, a plain nut that
# locks the bolt to the carbon (the battery's load goes through it, not through the boards), the ESC, a nylon
# washer, the FC, shims, then a hex female standoff on the bolt's end, with the deck screwed down onto it. The
# standoff's top carries the deck, so its height is fixed and the shims fill the grip under it:
# fastening.stack_rows() fails if they do not
STANDOFFS = [(15.25, 15.25), (-15.25, 15.25), (15.25, -15.25), (-15.25, -15.25)]
STANDOFF_AF = 5.0  # across flats: a 5 mm spanner holds it while the deck's screw turns
STANDOFF_D = 2 * STANDOFF_AF / sqrt(3)  # across corners: the room the prints leave it
STANDOFF_L = 10.0
STACK_BOLT = 25.0
LOCK_NUT = (5.5, 2.4)  # plain M3 nut: across flats, height
# What a bolt clamps at a board's hole is not the board but the silicone grommet pressed into it. No product is
# named for this frame, so these two heights are an assumption: measure your own boards
ESC_HOLE, FC_HOLE = 6.0, 6.0
BOARD_GAP = 0.5  # a 0.5 mm nylon washer between the two boards' grommets
SHIM = 0.1  # M3 shims (3 x 6 mm, DIN 988) on the FC's grommets take up what is left
GROMMET_D = 7.0  # the grommets' flange, assumed
BOARD_HOLE = 4.0  # the FC's and the ESC's own holes, for M3 through a grommet
D_M3 = 3.2
D_M2 = 2.2
BELLY_SCREWS = [(13.9, 39.5), (-13.9, 39.5), (14.45, -40.0), (-14.45, -40.0)]  # the belly, M3 from below
VTX_Y = -43.0
VTX_HOLES = 20.0  # M2, a 'lite' digital air unit (25 x 25) on its printed seat on the plate's tail
CRADLE_HOLES = [(6.0, 39.0), (-6.0, 39.0)]  # the camera cradle, M2

# --- deck ----------------------------------------------------------------------------------------
DECK_INSET = 1.8  # the deck is the top shell's flat, this far in (GAP + the rebate's wall)
DECK_MIN = 8.0  # half width below which the deck stops: the shell closes over nose and tail
DECK_Y1 = 37.0  # and it stops short of the camera's sweep
AIR = ((0.0, -28.0), (0.0, 14.0))  # a slot over the stack, for its air
AIR_W = 10.0
STRAP_X = 14.0
STRAP = (22.0, 2.6)  # slot length, width: a 20 mm strap, clear of the deck's screws
STRAP_YS = (0.0,)
LEAD = (12.0, 7.4, -39.6)  # the battery lead's way out: a slot across the deck's tail (x, y size, y), behind
# the pack; a TPU grommet lines it

# --- shells --------------------------------------------------------------------------------------
GAP = 0.3  # shell to carbon
T_SHELL = 1.3
FULLNESS = 2.8  # superellipse exponent of the body shells' cross-sections
SKIRT = 3.0  # the shells rise straight this far from the parting line: over the plate's edge
# crest of the top shell along its length before it is cut flat at Z_FLAT: high, so the flat is wide
CREST = [(-66.6, 7.0), (-62.0, 18.0), (-54.0, 28.0), (-42.0, 36.0), (-24.0, 42.5), (22.0, 42.5), (40.0, 35.5),
         (52.0, 28.0), (60.0, 19.0), (65.6, 7.0)]  # fmt: skip
BELLY_DEPTH = 7.0  # the belly's crest below the parting line (mirrored), before its pad window
BELLY_WINDOW = 4.6  # the TPU pad's window: the body outline this far in
Z_FOOT = -4.4  # the belly pad's and the motor feet's underside: the quad stands on five points
FOOT_FLOOR = 1.5  # the foot's floor under the motor pad: the motor's screws clamp it to the carbon
FOOT_BORE = 5.0  # radius of the hole in its middle, for the motor's shaft clip
FOOT_SEAT = 7.6  # width of the open recess round each motor screw's washer
MOTOR_SCREW = 10.0  # M3: floor + plate + 3.5 mm, less the washer
BELLY_SEAT = -2.2  # where the belly screws' heads bear, up inside its bosses
BELLY_SCREW = 12.0
POD_EAR = {"out": 2.0, "d": 5.2, "top": 2.2, "screw": 6.0}  # the lugs that tie a motor's cup to its foot
SLEEVE_LIP = {"z": 8.2, "half": 5.0, "foot": 3.0}  # the cup's wedge over the top sleeve's end (from z up, this
# half width) and the foot's shelf under the bottom sleeve's end (this far out)
SLEEVE = {"wire": 2.6, "crest_root": 11.5, "crest_tip": 10.5, "fullness": 3.4}  # top sleeves: wires inside
SLEEVE_LOW = {"wire": 0.0, "crest_root": 7.6, "crest_tip": 7.0, "fullness": 3.4}  # bottom sleeves, unmirrored
U_SLEEVE = 26.0  # sleeves start inside the body: each is trimmed back to the body shell's inside
POD = {"r_in": 15.2, "z_top": 10.5, "round": 1.6}  # the cup round each motor's base
USB = (14.0, 7.0, 17.5)  # a window in each flank for the FC's USB plug: length, height, z of its middle
