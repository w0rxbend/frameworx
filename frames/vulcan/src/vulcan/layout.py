"""Where everything sits on Vulcan 7": the Z stack, the stations along an arm, the outlines of the body's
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

# ---- the body's plan: the canopy and the tail pod follow this line, the floor plate lies inside it -----------
HALF = [  # y, half width: straight runs. Every corner has a point close by on both sides, so it stays a crease
    (-118.5, 16.4),  # the tail and its two pylons run straight back between the rear props' discs
    (-88.4, 16.4),
    (-87.4, 16.4),
    (-86.4, 16.781),
    (-34.4, 36.619),
    (-33.4, 37.0),
    (-32.4, 37.0),
    (31.0, 37.0),
    (32.0, 37.0),
    (33.0, 36.621),
    (78.5, 19.379),
    (79.5, 19.0),
    (80.5, 18.0),  # the nose's corners are cut at 45 degrees
    (81.5, 17.0),
]
Y_SPLIT = -48.0  # the canopy ends here; the tail pod starts Y_SEAM further back
Y_SEAM = 0.5
WALL = 1.6  # the canopy's
SHROUD_WALL = 1.25  # the arms' clip-on shrouds: their lips and the room for the wires are sized for this
GAP = 0.35  # between a printed part and the carbon

# ---- the floor plate -------------------------------------------------------------------------------------------
FLOOR_Y = (-87.0, 79.5)  # from where the tail's straight part begins to the inside of the nose's wall
POD_SCREWS = [(19.0, -52.0), (-19.0, -52.0)]  # M3 x 8 up through the floor into the tail pod's inserts
NOSE_SCREWS = [(19.0, 58.0), (-19.0, 58.0)]  # the same joint at the nose, for the canopy that carries the camera
FLOOR_SLOTS = [  # end, end, width
    ((0.0, -50.0), (0.0, -66.0), 12.0),  # the VTX's air
    ((0.0, 52.0), (0.0, 60.0), 8.0),  # the nose's drain, under the camera
]

# ---- the deck: a lid in the canopy's roof ------------------------------------------------------------------------
DECK_HALF = [  # x, y of the right half, tail to nose
    (24.0, -44.0),
    (29.6, -28.5),
    (30.2, -22.0),
    (30.2, 22.0),
    (29.6, 28.5),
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
CAM_PIVOT = (0.0, 52.5, 24.5)
CAM_KEY_TILT = 20.0  # degrees: a ball-end key comes down through the flank to the camera's screws
STOP_X, STOP_Y = 14.0, (43.5, 53.5)  # the roof's slots for the pack's front stop: two each side, two rows
STOP_SLOT = (10.2, 2.1)  # across, along

# ---- tail ----------------------------------------------------------------------------------------------------
VTX_POS = (0.0, -58.5, 3.8)  # centre of its underside
GPS_POS = (0.0, -82.8, 42.3)  # centre of its underside; it lies flat under the pod's roof
RX_SIZE = (4.0, 18.0, 13.0)
RX_POS = (20.0, -67.2, 20.5)  # centre of its underside; it stands on its long edge, taped to the pod's flank
RX_TURN = -20.7  # degrees about Z: along that flank
RX_ANTENNAS = [((sx * 14.6, -69.0, 44.5), (sx * 0.42, -0.50, 0.757)) for sx in (1, -1)]  # a point, a direction
RX_ANTENNA_S = (-4.5, 60.0)  # from inside the pod to the tip, measured from that point
XT60_Y = -64.0  # the socket faces up behind the pack, its mouth at Z_POD
SMA_SEAT = (0.0, -96.75, 32.5)  # on the raked tail plane
SMA_OUT = 4.6  # the lollipop's root, this far out along the bore
SMA_WALL = (-4.0, -1.0)  # the pod's wall that the socket is bolted to, along the same bore

# ---- the pack ------------------------------------------------------------------------------------------------
PACK_REAR = -48.4  # the pod's front wall: every pack sits against it
STRAP_X = 26.3
STRAP_W = 20.0
STRAP_Y = (11.4, -11.4)
STRAP_SLOT = (20.8, 3.2)  # length, width of the deck's slots for them

# ---- the arms' roots: from studies/arm_fea.json, for these plates and these angles (analysis.py says how) --------
ARM_ROOT = (2820.0, 4531.0, 2467.0, 3883.0)  # N m/rad: in phase, slipping and bonded; opposed, the same two
ARM_TWIST_ROOT = 253.3  # N m/rad: the lowest of the four cases
ARM_PULL = 7.42  # N along a plate for 1 N up at the motor: the highest

# ---- limits --------------------------------------------------------------------------------------------------
SKELETON_LIMIT = 270.0  # g, the carbon with its four posts
FRAME_LIMIT = 460.0  # g, carbon, prints and hardware. It was 450 before the arms' joint was made stronger
