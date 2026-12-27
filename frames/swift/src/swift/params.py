"""Every number that shapes Swift. Millimetres; origin at the centre of the stack, +X right, +Y forward,
+Z up. Z = 5 is the top of the carbon the stack and the motors stand on.

Swift is a 7" frame in a modern camera-drone suit: a low, wide, faceted top shell (a drafted side facet, a crisp bevel,
a flat top), arms cut to the same facets, a light bar across the nose and four short landing legs. It is long-range,
sized round a 30.5 stack, an analog VTX (Rush Tank Max Solo class) with one SMA pigtail and one lollipop, a 19-22 mm
analog camera, a receiver and a big capacitor.
The skeleton is a glued carbon box (carbon.py): a 2 mm upper skin (body, four arms, motor pads), a 1.5 mm lower skin
(the arms' X alone) and eight identical webs on edge between them; and a 2 mm deck on four standoffs.
Everything you see from above is printed. Z_MID is the parting line: the top shell sits on it, the hull hangs under it.
"""

from math import sqrt

# --- props and motors ----------------------------------------------------------------------------
PROP_D = 177.8  # 7 inch
PROP_MARGIN = 2.5
TIP_GAP_MIN = 25.0
WHEELBASE = 290.0  # analysis.wheelbase_study(): the smallest round size whose props clear the body
MOTOR_D = 34.0  # 2806.5 / 2807 bell
MOTOR_H = 20.0
MOTOR_CIRCLE = (
    19.0  # the four M3 holes of a 2807 lie on a circle this wide (makers' drawings), at 45 degrees to the leads
)
MOTOR_BORE = 8.4  # through the upper skin only: room for the shaft's clip
MOTOR_SCREW = 5.0  # M3, 3 mm into the motor
LEAD_SLEEVE = (22.5, 7.4, 0.9, 4.0)  # the sleeve on a 2807's leads, from the same drawings: how far out from the axis,
# width, from and to which height over the pad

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
Z_PLATE = 5.0  # the top of the upper skin: what stands on the skeleton stands here
Z_MID = 2.5  # the parting line between the top shell and the hull, carried on round the arms
T_DECK = 2.0
Z_DECK = 32.0  # underside of the deck
Z_FLAT = Z_DECK + T_DECK  # the top shell is flush with the deck
PROP_Z = (Z_PLATE + MOTOR_H + 0.5, Z_PLATE + MOTOR_H + 8.5)

# --- the carbon box ------------------------------------------------------------------------------
T_UPPER, T_LOWER, T_WEB = 2.0, 1.5, 2.0
WEB_H = 13.0  # between the skins
Z_UPPER = Z_PLATE - T_UPPER  # its underside
Z_WEB = Z_UPPER - WEB_H  # the lower skin's top
Z_BOX = Z_WEB - T_LOWER  # the lowest carbon
# the upper skin's body, right half, nose to tail (a spline is drawn through these)
BODY = [
    (0.0, 68.0),
    (9.5, 65.5),
    (16.5, 59.0),
    (20.0, 47.0),
    (26.5, 28.0),  # wider amidships than Droplet (25 / 27): the faceted shell reads wide and low
    (29.0, 10.0),
    (29.0, -10.0),
    (26.5, -28.0),
    (21.5, -46.0),
    (17.0, -60.0),
    (12.0, -70.0),
    (0.0, -77.0),
]
W_ROOT, W_TIP = 29.0, 28.0  # the arm, both skins: at U_ROOT and at the motor, straight between
U_ROOT = 14.0
PAD_D = 30.0
BLEND = 2.0  # small: the shells' skirts must cover the plate's inside corners
STUB = 50.4  # where the body's shells end on an arm's edges and its cover begins, square across the wall
HUB_ROUND, FLANK_ROUND = 34.0, 10.0  # the lower skin's crotches at nose and tail, and on the flanks
WEB_V = (7.5, 11.05)  # a web's middle plane, off the arm's axis: at U_ROOT and at the motor, outside its screws
WEB_PAST = 8.0  # how far the webs run on past the motor's axis
WEB_GAP = 0.24  # between the corners of two neighbours in the hub
TAB, TAB_MOTOR = 8.0, 8.0  # the webs' tabs; the one beside the motor's axis
TAB_PITCH = 17.5  # about this far apart
SLOT_W = 2.15
RELIEF = 1.0  # beside every tab the cutter dips this far into the web: no round is left in the root
WEB_HOLES = (8.8, 4.4)  # lightening holes: across from the upper tabs, across from the lower ones
WEB_HOLES_FROM = 28.0
WINDOWS = {"n": 3, "from": 52.0, "short": 20.0, "bar": 9.0, "w": 10.0}  # between the webs, the same in both skins:
# how many, where the first begins, how far short of the motor the last one ends, the bar between two, width
KEY_MOTOR = 6.2  # through the lower skin under each motor screw: its head and the key
KEY_M2 = 4.6  # and under the small screws that the lower skin covers
SPACER_D = 6.0  # aluminium, round, on each stack bolt between the skins
STACK_WASHER = 0.5  # under each stack bolt's head
CUTTER = 2.0  # mm: every cut part has to come off a 2 mm bit
STRENGTH = 600.0  # MPa, woven carbon along its fibres
E_CARBON = 60_000.0


def arm_width(u: float) -> float:
    return W_ROOT + (W_TIP - W_ROOT) * min(max((u - U_ROOT) / (U_MOTOR - U_ROOT), 0.0), 1.0)


STACK = 30.5  # M3
# One M3 line at each corner of the stack does both jobs. From below: the bolt and its washer, the lower skin, an
# aluminium spacer, the upper skin, a plain nut that locks the bolt to the carbon (the battery's load goes through it,
# not through the boards), the ESC, a nylon washer, the FC, shims, then a hex female standoff on the bolt's end, with
# the deck screwed down onto it. The standoff's top carries the deck, so its height is fixed and the shims fill the
# grip under it: fastening.stack_rows() fails if they do not
STANDOFFS = [(15.25, 15.25), (-15.25, 15.25), (15.25, -15.25), (-15.25, -15.25)]
STANDOFF_AF = 5.0  # across flats: a 5 mm spanner holds it while the deck's screw turns
STANDOFF_D = 2 * STANDOFF_AF / sqrt(3)  # across corners: the room the prints leave it
STANDOFF_L = 7.0
STACK_BOLT = 40.0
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
HULL_SCREWS = [(16.2, 44.0), (-16.2, 44.0), (17.2, -44.0), (-17.2, -44.0)]  # the hull, M3 from below
VTX_Y = -45.5  # the Rush Tank Max Solo lies lengthwise in the tail, its MMCX towards the SMA
# its tray, M2, outside its walls. The front pair stands beside the rear arms' webs, not between them: there the lower
# skin has a hole for the key, and the closed box stays closed
VTX_TRAY_HOLES = [(15.7, -33.3), (-15.7, -33.3), (8.5, -68.2), (-8.5, -68.2)]
VTX_AIR = ((0.0, -36.0), (0.0, -54.0))  # a slot in the upper skin under its tray: air to its fan
VTX_AIR_W = 10.0
LED_WAY = ((-2.0, 60.5), (2.0, 60.5))  # and one at the nose: the light bar's plug goes down through it into the hull
LED_WAY_W = 4.0
TRAY_SCREW = 5.0  # M2, through 2 mm of carbon into the cradles and the tray
CRADLE_HOLES = [(6.0, 43.4), (-6.0, 43.4)]  # the camera cradle, M2
CAP_HOLES = [(sx * 5.5, 31.0 + sy * 6.4) for sx in (1, -1) for sy in (1, -1)]  # its cradle, M2, under the walls

# --- deck ----------------------------------------------------------------------------------------
DECK_INSET = 1.8  # the deck is the top shell's flat, this far in (GAP + the rebate's wall)
DECK_MIN = 8.0  # half width below which the deck stops: the shell closes over nose and tail
DECK_Y1 = 40.0  # and it stops short of the camera's sweep
AIR = ((0.0, -28.0), (0.0, 14.0))  # a slot over the stack, for its air
AIR_W = 10.0
STRAP_X = 12.8
STRAP = (17.0, 2.6)  # slot length, width: 15 mm straps, clear of the deck's screws
STRAP_YS = (28.0, -28.0)  # two straps, near the pack's two ends
LEAD = (12.0, 7.4, -43.1)  # the battery lead's way out: a slot across the deck's tail (x, y size, y), behind
# the longest pack; a TPU grommet lines it

# --- what the arms' study found (studies/arm_fea.py prints these lines; tests hold them to its results) ---------
STUDY_LOAD = (4.3, 3.2, 1.9, 8.8)  # g on one arm: the boot, the motor's cup, the motor's screws; the cover along it
ARM_ROOT = (9789.3, 32834.2, 401.5)  # N m/rad: up, one diagonal pair against the other; sideways; twist
ARM_3D = {
    "usual": 270.1,
    "heavy": 264.1,
    "soft": 243.6,
    "empty": 244.7,
    "old": 57.7,
    "together": 335.5,
}  # Hz, the lowest mode of the free aircraft

# --- shells --------------------------------------------------------------------------------------
GAP = 0.3  # shell to carbon
T_SHELL = 1.3
# the top shell's cross-section is faceted: a straight skirt, a side facet drafted FACET_DRAFT deg in up to
# FACET_SHOULDER of the height, a bevel, and a flat top FACET_FLAT of the half width
FACET_DRAFT = 8.0
FACET_SHOULDER = 0.62
FACET_FLAT = 0.72
SKIRT = 3.0  # the shells rise straight this far from the parting line: over the plate's edge
# crest of the top shell along its length: just above Z_FLAT amidships (a flat top, not a dome cut flat),
# then straight bevelled slopes down to the nose and the tail
CREST = [(-78.6, 7.0), (-75.0, 15.0), (-68.0, 24.0), (-58.0, 30.5), (-47.0, 34.8), (44.0, 34.8),
         (54.0, 30.0), (62.0, 22.0), (66.5, 14.0), (69.6, 7.0)]  # fmt: skip
HULL_SEAT = -2.2  # where the hull screws' heads bear, up inside its bosses
HULL_SCREW = 12.0
# the prints round an arm (covers.py). Outside, one smooth limb from the body to the motor; the body's shells take its
# root, a cover snaps over the rest, and the seam between them is an arc round the arm's axis
LIP = (2.1, 1.2)  # the hull's lips under the lower skin: thickness, and how far they reach in
Z_RIM = Z_BOX - GAP / 2 - LIP[0]  # the covers' and the hull's lowest edge: they print standing on it
# a cover's four hooks under the lower skin's edge, two on each side: from and to which u, how far they reach in under
# the edge, the upright tip between their two 45 degree faces. Pushed on from above, or pulled off, the carbon's edge
# rides on one of the two and opens the walls
HOOKS = {"at": ((57.0, 67.0), (106.0, 116.0)), "reach": 0.8, "tip": 0.2}
# studies/snap_fea.py prints this line: N on the roof to push a cover on, N to pull it off, the walls' worst strain
# in %; mm that 10 N push the loose hull's flank
SNAP = {"on": 16, "off": 13, "strain": 0.21, "flank": 3.2}
SIDE = 1.0  # the covers' side walls: both skins back them
ROOF = 1.1
WIRE_H, WIRE_M = 3.0, 4.2  # the leads' channel over the upper skin, along the arm and at the motor, over their sleeve
CUP = {"r_in": 18.2, "wall": 1.1, "top": 11.2}  # round the motor's bell, which clears it by 0.9 mm
# a TPU landing leg grows down out of every motor's boot, a cone at 45 degrees: how far below the covers' rim it
# reaches, its wall
LEG = {"h": 10.4, "wall": 1.4}
Z_GROUND = Z_RIM - LEG["h"]  # the quad stands on its four legs, the hull 10 mm up
BOOT_SOLE = 1.6

USB = (14.0, 7.0, 20.0)  # a window in each flank for the FC's USB plug: length, height, z of its middle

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

# --- the light bar --------------------------------------------------------------------------------
# an opening across the hull's nose, up against the parting line: the top shell closes it, so nothing has to bridge it
# in the print. A clear PETG light pipe sits in it, a short LED strip on its back. Not in the top shell: there both met
# the camera's lens whenever the shell came off. Half width, height, the lower corners' bevel
LIGHT_BAR = (12.0, 3.2, 1.2)
PIPE_FLANGE = (2.0, 1.6, 59.6, 0.1)  # its rim's margin round the opening, how far the tongue starts inside it, y of its
# flat back, how far it stays under the parting line
