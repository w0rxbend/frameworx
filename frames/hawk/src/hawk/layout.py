"""Where everything sits on Hawk 7": the Z stack, the stations along an arm, the outlines of the body's
carbon and the places of the gear.

This is one of the few modules that differ from frame to frame (with params, body and tail); the modules that
read it are shared by the whole Armor Line. Millimetres, same datum as params: the stack's centre, the
underside of the floor plate at Z 0, +Y to the nose. In an arm's own axes `u` runs outward, `v` across."""

from . import params as P

# ---- the Z stack ---------------------------------------------------------------------------------------------
T_BOTTOM, T_ARM, T_CLAMP, T_DECK = 2.0, 8.0, 4.0, 2.0  # three stocks: 2, 4 and 8 mm
BAY_H = 25.0  # the hex posts between the clamp plate and the deck
Z_ARM = T_BOTTOM
Z_CLAMP = Z_ARM + T_ARM
Z_FLOOR = Z_CLAMP + T_CLAMP  # the bay's floor: top of the clamp plate
Z_DECK = Z_FLOOR + BAY_H
Z_TOP = Z_DECK + T_DECK
Z_ROOF = 42.8  # the canopy's roof, flush round the lid
Z_PACK = Z_TOP + 2.6  # the pack lies on the TPU saddle
Z_POD = 52.5  # the tail pod's roof: the XT60's mouth
Z_GROUND = -16.0

# ---- along an arm: the same on every Armor Line frame, so one spare arm fits them all (its shape: carbon.py) -----
U_BOLT = 36.0  # the inner arm bolt, into a hex post
U_BOLT2 = 83.0  # the outer arm bolt, M4 into a nyloc on the clamp plate
U_MOTOR = P.U_MOTOR
MOTORS = P.MOTORS

# ---- the body's plan: the canopy and the tail pod follow this curve, the floor plate lies inside it -----------
HALF = [  # y, half width: a smooth curve through these points (carbon.half_width)
    (-110.0, 13.0),
    (-101.0, 14.0),  # the tail is narrow, or the pod would reach into the rear props' discs
    (-93.0, 15.7),
    (-86.0, 17.5),
    (-76.0, 20.8),
    (-64.0, 26.0),
    (-52.0, 31.4),
    (-42.0, 34.9),
    (-32.0, 37.1),
    (-22.0, 38.4),
    (-12.0, 39.0),  # the wide front arms put their posts far out, so deck and canopy are widest there
    (18.0, 39.0),
    (27.0, 38.0),
    (36.0, 34.6),
    (44.0, 30.3),
    (51.0, 27.6),  # the neck: the action camera's strap runs down beside it, through the wings of the roof plate
    (55.5, 26.7),
    (60.0, 26.15),
    (70.0, 24.8),
    (78.0, 23.0),
    (88.0, 20.0),
]
Y_SPLIT = -48.0  # the canopy ends here; the tail pod starts Y_SEAM further back
Y_SEAM = 0.5
WALL = 1.6  # the canopy's
SHROUD_WALL = 1.25  # the arms' clip-on shrouds: their lips and the room for the wires are sized for this
GAP = 0.35  # between a printed part and the carbon

# ---- the floor plate -------------------------------------------------------------------------------------------
FLOOR_Y = (-88.0, 71.0)
POD_SCREWS = [(19.0, -52.0), (-19.0, -52.0)]  # M3 x 8 up through the floor into the tail pod's inserts
NOSE_SCREWS = [(18.0, 60.0), (-18.0, 60.0)]  # the same joint at the nose, for the canopy that carries the camera
FLOOR_SLOTS = [  # end, end, width
    ((0.0, -50.0), (0.0, -66.0), 12.0),  # the VTX's air
    ((0.0, 49.0), (0.0, 56.0), 20.0),  # the nose's drain: nothing stands there, and it saves a gram
]

# ---- the deck: a lid in the canopy's roof ------------------------------------------------------------------------
DECK_HALF = [  # x, y of the right half, tail to nose
    (24.0, -44.0),
    (28.8, -30.0),
    (30.0, -22.0),
    (32.8, 6.0),
    (32.8, 22.0),
    (32.2, 28.5),
    (24.0, 36.4),
]
DECK_WINDOW = (-14.0, -39.0, 14.0, 0.0)  # x0, y0, x1, y1

# ---- the stack -----------------------------------------------------------------------------------------------
STACK = 30.5
ESC_Z = 16.0  # underside of the ESC's envelope
ESC_FEET = (18.0, 24.5)  # its grommets, from the M3 nylocs on the clamp plate to the FC's grommets
FC_Z = 26.0
FC_FEET = (24.5, 30.5)  # the FC's; the second nut of each stack bolt sits on top of them, and may sit no higher
STACK_BOLT = 35.0  # M3 x 35: 0.5 mm of thread past that nut, and the pack's straps pass between it and the deck
CAP_POS = (0.0, 31.0, Z_FLOOR + 8.0)  # the capacitor's centre, lying across
USB_SIDES = (1, -1)  # a window in both flanks
USB_POS = (0.0, 30.0)  # y, z of the USB socket at the FC's edge

# ---- nose ----------------------------------------------------------------------------------------------------
CAM_PIVOT = (0.0, 59.8, 23.0)  # low and far ahead: the action camera's base passes over it
CAM_KEY_TILT = 20.0  # degrees: a ball-end key comes down through the flank to the camera's screws
STOP_X, STOP_Y = 14.0, (43.5, 53.5)  # the roof's slots for the pack's front stop: two each side, two rows
STOP_SLOT = (10.2, 2.1)  # across, along

# ---- tail ----------------------------------------------------------------------------------------------------
VTX_POS = (0.0, -58.5, 3.8)  # centre of its underside
GPS_POS = (0.0, -82.8, 42.3)  # centre of its underside; it lies flat under the pod's roof
RX_SIZE = (4.0, 18.0, 13.0)
RX_POS = (15.9, -76.5, 20.5)  # centre of its underside; it stands on its long edge, taped to the pod's flank
RX_TURN = -18.5  # degrees about Z: along that flank
RX_ANTENNAS = [((sx * 13.8, -69.0, 44.5), (sx * 0.42, -0.50, 0.757)) for sx in (1, -1)]  # a point, a direction
RX_ANTENNA_S = (-4.5, 60.0)  # from inside the pod to the tip, measured from that point
XT60_Y = -64.0  # the socket faces up behind the pack, its mouth at Z_POD
SMA_SEAT = (0.0, -98.3, 32.5)  # on the raked tail plane
SMA_OUT = 4.6  # the lollipop's root, this far out along the bore
SMA_WALL = (-4.0, -1.0)  # the pod's wall that the socket is bolted to, along the same bore

# ---- the pack ------------------------------------------------------------------------------------------------
PACK_REAR = -48.4  # the pod's front wall: every pack sits against it
STRAP_X = 26.3
STRAP_W = 16.0  # narrower than on an X frame, and a little further aft: the front posts stand in the way
STRAP_Y = (8.5, -10.9)
STRAP_SLOT = (17.4, 3.2)  # length, width of the deck's slots for them

# ---- the arms' roots: from studies/arm_fea.json, for these plates and these angles (analysis.py says how) --------
ARM_ROOT = (2762.0, 4394.0, 2458.0, 3848.0)  # N m/rad: in phase, slipping and bonded; opposed, the same two
ARM_TWIST_ROOT = 260.1  # N m/rad: the lowest of the four cases
ARM_PULL = 7.4  # N along a plate for 1 N up at the motor: the highest

# ---- limits --------------------------------------------------------------------------------------------------
SKELETON_LIMIT = 270.0  # g, the carbon with its four posts
# g, carbon, prints and hardware. The Armor Line's is 460. This frame's roof is an action camera's base as well: its
# wings, its flags and the wall behind them make the canopy some 9 g heavier than Griffin's
FRAME_LIMIT = 475.0
