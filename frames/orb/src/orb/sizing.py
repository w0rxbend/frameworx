"""The numbers Orb is built on. They are set before the engine is imported.

A cargo quad is sized from the load outwards:

  - the load hangs under the centre of thrust, so the body is round and the layout a true X: the same from every side,
    with the load in the one place no propeller blows on;
  - the body's widest point (the rim of its shell, 79 mm out) and the 7 inch propellers fix the motor circle at
    170.5 mm: 2.6 mm between a blade tip and the rim;
  - an arm rings on what holds it, not on its own stiffness. Most of its flex under the motor is in the two plates it
    is bolted between (see `analysis`, studies/arm_fea.py and the README, "Calculation"). So the arms are 12 mm thick,
    which puts those plates that far apart, and slim; the plate below them is 4 mm thick but only a cross; and
    nothing that does not work in bending fills the gap between the two.
"""

from math import cos, radians, sin, sqrt

# --- airframe ---------------------------------------------------------------------------------
MOTOR_R = 170.5  # motor circle
WHEELBASE = 2 * MOTOR_R
MOTOR_X = MOTOR_R / sqrt(2)  # true X
PROP_D = 177.8  # 7 inch

# --- sheet stock ------------------------------------------------------------------------------
T_ARM = 12.0
T_BOTTOM = 4.0  # the belly cross, under the arms' roots: the cargo hangs from it
T_DECK = 2.5  # the deck, over them: the one floor every board stands on
T_TOP = 1.5
STANDOFF_H = 25.0  # all ten are the same
PROP_Z = (T_BOTTOM + T_ARM + 17.0, T_BOTTOM + T_ARM + 33.0)  # blade band on a 28xx motor, flex included

WEAVE = {  # degrees of the fibres from the part's own X axis: what the shop must know besides the outline
    "plate_bottom": 45.0,  # both plates that hold the arms are cut from the sheet turned by 45 degrees, so that their
    "plate_mid": 45.0,  # fibres run along the arms
    "plate_top": 0.0,
    "arm": 0.0,  # along the arm
    "puck": 0.0,
}

# --- arm ----------------------------------------------------------------------------------------
ARM_BOLT_U = (38.0, 81.0)  # M3 into a standoff, M4 into a nyloc in the leg
ROOT_U = 32.5  # the arm starts here, just inside its first bolt: it reaches neither the stack bolts nor the load's
LEG_R = 7.5  # round the outer bolt: the ends of the plates' fingers
MOTOR_CIRCLE_D = 19.0  # DIAMETER of the circle a 28xx motor's four M3 stand on: opposite holes are this far apart
PAD_LOBE = 5.0  # carbon round a motor screw
PAD_R = MOTOR_CIRCLE_D / 2 + PAD_LOBE  # 14.5: reach of the motor pad's four lobes; the motor's foot reaches 13
MOTOR_BORE = 11.0  # all the screws leave room for, and just inside the recess in the motor's foot
NECK_BACK = 17.0
ROOT_W = 13.0
EDGE_W = 14.2  # where the plates let go of the arm and it is bent the hardest
NECK_W = 8.0
EDGE_U = ARM_BOLT_U[1] + LEG_R  # 88.5: station where the plates end

# --- body ----------------------------------------------------------------------------------------
BODY_R = 75.0  # the deck
TOP_R = 60.0  # the top plate: the shell leans in between the two
CAM = (17.5, 56.0)  # the camera hangs between these two standoffs
CAM_LIFT = 11.5  # its tilt axis over the deck: a 22 mm one dips into the deck's window and rises into the fork
REAR = (16.5, -69.0)  # and the perch stands on these: just inside the deck's rim
MIDDLE = (26.2, 0.0)  # one pair under the middle of the pack, between the ESC and the boards of the side bays
VTX_Y = 36.5  # 20 x 20 VTX behind the camera
SIDE_BAY_X = 47.0  # middle of each side bay: 30.5 x 30.5 and 20 x 20 patterns
SBC_Y = -46.0  # middle of the companion computer, across the rear bay
CARGO_U = 12.0  # the cargo plate's own bolts, on the arms' axes between the stack bolts and the arms' roots
LEG_PEG_U = 69.5  # a peg on each leg goes in here, so that one bolt is enough to hold it


def arm_width(u: float, neck_u: float) -> float:
    """Full width of the arm at station u (mm from the stack bolt): it swells a little to the edge of the plates,
    then tapers straight to the neck. `neck_u` is where the neck starts."""
    if u <= ROOT_U:
        return ROOT_W
    if u <= EDGE_U:
        return ROOT_W + (EDGE_W - ROOT_W) * (u - ROOT_U) / (EDGE_U - ROOT_U)
    if u >= neck_u:
        return NECK_W
    return EDGE_W + (NECK_W - EDGE_W) * (u - EDGE_U) / (neck_u - EDGE_U)


def polar(r: float, deg: float) -> tuple[float, float]:
    return r * cos(radians(deg)), r * sin(radians(deg))
