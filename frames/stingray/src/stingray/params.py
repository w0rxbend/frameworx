"""Every number that shapes Stingray. Millimetres; origin at the centre of the stack, +X right, +Y forward,
+Z up, Z = 0 the underside of the carbon plate.

A 7" long-range frame sized round a 30.5 stack, an analog VTX (Rush Tank Max Solo class) with one SMA
pigtail and one lollipop, a 19-22 mm analog camera, a receiver and a big capacitor.
The skeleton is carbon: one 5 mm plate (body, four arms, motor pads) and a 2 mm deck on four standoffs.
Everything you see is printed: the plate's mid-plane Z_MID is the parting line, and every shell sits on
it, the upper ones from above, the lower ones from below, each printed standing on that rim.
"""

from math import sqrt

# --- props and motors ----------------------------------------------------------------------------
PROP_D = 177.8  # 7 inch
PROP_MARGIN = 2.5
TIP_GAP_MIN = 25.0
WHEELBASE = 290.0  # analysis.wheelbase_study(): the smallest round size the body clears
MOTOR_D = 34.0  # 2806.5 / 2807 bell
MOTOR_H = 20.0
MOTOR_HOLES = (16.0, 19.0)  # 16x16 and 19x19 M3: one slot each corner takes both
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
Z_DECK = 32.0  # underside of the deck
Z_FLAT = Z_DECK + T_DECK  # the top shell is flush with the deck
PROP_Z = (T_PLATE + MOTOR_H + 0.5, T_PLATE + MOTOR_H + 8.5)

# --- carbon plate --------------------------------------------------------------------------------
# the body, right half, nose to tail (a spline is drawn through these)
BODY = [
    (0.0, 68.0),
    (9.5, 65.5),
    (16.5, 59.0),
    (20.0, 47.0),
    (25.0, 28.0),
    (27.0, 10.0),
    (27.0, -10.0),
    (25.0, -28.0),
    (21.5, -46.0),
    (17.0, -60.0),
    (12.0, -70.0),
    (0.0, -77.0),
]
U_CLAMP = 40.0  # where the arm leaves the body
W_CLAMP = 24.0
W_MIN = 14.0
PAD_D = 38.0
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
STANDOFF_L = 7.0
STACK_BOLT = 28.0
LOCK_NUT = (5.5, 2.4)  # plain M3 nut: across flats, height
# What a bolt clamps at a board's hole is not the board but the silicone grommet pressed into it. These two are
# the grommets in the box of the SpeedyBee F405 V4 / BLS 55A stack: sellers list them as M3 x 8.1 mm for the ESC and
# M3 x 8 mm for the FC, and the two boards stacked as 16.1 mm. No drawing; another stack has other heights
ESC_HOLE, FC_HOLE = 8.1, 8.0
BOARD_GAP = 1.0  # a 1 mm nylon washer between the two boards' grommets
SHIM = 0.5  # M3 shims (3 x 6 mm, DIN 988) on the FC's grommets take up what is left
GROMMET_D = 7.0  # the grommets' flange, assumed
BOARD_HOLE = 4.0  # the FC's and the ESC's own holes, for M3 through a grommet
D_M3 = 3.2
D_M2 = 2.2
BELLY_SCREWS = [(16.2, 44.0), (-16.2, 44.0), (17.2, -44.0), (-17.2, -44.0)]  # the belly, M3 from below
VTX_Y = -46.0  # the Rush Tank Max Solo lies lengthwise in the tail, its MMCX towards the SMA
VTX_TRAY_HOLES = [(15.0, -25.0), (-15.0, -25.0), (8.5, -68.2), (-8.5, -68.2)]  # its tray, M2, outside its walls
CRADLE_HOLES = [(6.0, 43.4), (-6.0, 43.4)]  # the camera cradle, M2
CAP_HOLES = [(sx * 5.5, 31.0 + sy * 6.4) for sx in (1, -1) for sy in (1, -1)]  # its cradle, M2, under the walls

# --- deck ----------------------------------------------------------------------------------------
DECK_INSET = 1.8  # the deck is the top shell's flat, this far in (GAP + the rebate's wall)
DECK_MIN = 8.0  # half width below which the deck stops: the shell closes over nose and tail
DECK_Y1 = 40.0  # and it stops short of the camera's sweep
AIR = ((0.0, -28.0), (0.0, 14.0))  # a slot over the stack, for its air
AIR_W = 10.0
STRAP_X = 12.2
STRAP = (17.0, 2.6)  # slot length, width: 15 mm straps, clear of the deck's screws
STRAP_YS = (28.0, -28.0)  # two straps, near the pack's two ends
LEAD = (12.0, 7.4, -43.1)  # the battery lead's way out: a slot across the deck's tail (x, y size, y), behind
# the longest pack; a TPU grommet lines it

# --- shells --------------------------------------------------------------------------------------
GAP = 0.3  # shell to carbon
T_SHELL = 1.3
SKIRT = 3.0  # the shells rise straight this far from the parting line: over the plate's edge
# the top shell's ridge along its length (the virtual apex of its faceted sections) before it is cut flat
# at Z_FLAT: high in the middle, so the flat is wide enough for the deck; nose and tail keep a sharp ridge
CREST = [(-78.6, 7.0), (-74.0, 24.0), (-64.0, 37.0), (-48.0, 58.0), (-30.0, 70.0), (24.0, 70.0), (40.0, 62.0),
         (54.0, 46.0), (64.0, 31.0), (69.6, 7.0)]  # fmt: skip
CHINE = (0.20, 9.0, 0.45)  # the chine: flares out by this share of the half width, at most this high above
# the skirt and this share of the way up to the ridge; from there the side leans in to the flat or the ridge
BELLY_DEPTH = 7.0  # the belly's crest below the parting line (mirrored), before its pad window
BELLY_WINDOW = 8.0  # the TPU pad's window: the body outline this far in
Z_FOOT = -4.4  # the belly pad's underside, and the motor feet's
POD_SPLIT = 0.0  # a motor's cup meets its foot here: the foot prints on its clamped face, its leg up
FOOT_FLOOR = 1.5  # the foot's floor under the motor pad: the motor's screws clamp it to the carbon
FOOT_BORE = 5.0  # radius of the hole in its middle, for the motor's shaft clip
FOOT_SEAT = 7.6  # width of the open recess round each motor screw's washer
MOTOR_SCREW = 10.0  # M3: floor + plate + 3.5 mm, less the washer
BELLY_SEAT = -2.2  # where the belly screws' heads bear, up inside its bosses
BELLY_SCREW = 12.0
POD_EAR = {"out": 2.0, "d": 5.2, "top": 2.2, "screw": 6.0}  # the lugs that tie a motor's cup to its foot
SLEEVE_LIP = {"z": 8.7, "half": 5.0, "foot": 3.0}  # the cup's wedge over the top sleeve's end (from z up, this
# half width) and the foot's shelf under the bottom sleeve's end (this far out)
Z_LEG = -30.0  # the end of each printed leg; its TPU boot adds 1.6: the quad stands on four legs alone
# top sleeves: a gable with a sharp crest, swept down from a tall root (the manta's wing) to the pod; the
# motor wires run inside under a flat the printer bridges
SLEEVE = {"wire": 2.6, "crease": True, "crest_root": 22.0, "crest_tip": 13.0, "eave_root": 9.0, "eave_tip": 7.8,
          "sweep": 2.0, "bridge_half": 5.0}  # fmt: skip
SLEEVE_LOW = {"wire": 0.0, "crest_root": 7.6, "crest_tip": 7.0, "fullness": 3.4}  # bottom sleeves, unmirrored
U_SLEEVE = 28.0  # sleeves start inside the body: each is trimmed back to the body shell's inside
POD = {"r_in": 18.2, "z_top": 13.2, "round": 1.8}  # the cup round each motor's base

USB = (15.4, 9.8, 20.0)  # a window in each flank for the FC's USB plug: length, height (the flank leans), z

# --- antennas and air --------------------------------------------------------------------------------
# the VTX's SMA bulkhead in the tail: y, rake up from level (45 deg: the lollipop clears the props), bore,
# boss diameter, boss proud
SMA = (-71.0, 45.0, 6.6, 12.0, 3.0)
RX_TUBES = (
    (8.0, -63.0),
    (0.35, -0.5, 0.79),
    4.2,
)  # where the receiver's two antenna tubes leave the shell (x mirrored)
GRILLE = (-63.0, -48.0, 8.0, 2.2, 4.0)  # over the VTX's fan: y0, y1, half width, hole d, pitch
