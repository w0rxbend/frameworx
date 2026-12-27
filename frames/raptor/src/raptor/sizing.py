"""The numbers Raptor is built on. They are set before the engine is imported.

A seven-inch quad that carries a companion computer is half as heavy again as a racing five-inch, its arms are half as
long again, and its motors turn slower: in a hover its props go round about 137 to 161 times a second. That sizes the
arm, and even more what holds it: two thirds of an arm's flex is in the plates between the four arms (see `analysis`,
studies/arm_fea.py and the README, "Calculation"). So:

  - 10 mm arms. The floor and the clamp plate lie that far apart, and their stiffness against the arms' bending grows
    with the square of it; the arm itself can then be slim;
  - the floor, the clamp plate and the core have their fibres along the arms, and no hole in the middle but the bolts';
  - the clamp plate covers the arms' roots and nothing else. The bays stand on the floor;
  - the outer arm bolt is an M4, 68 mm out. That takes the fore-and-aft load side braces used to take.
"""

# --- airframe ---------------------------------------------------------------------------------
WHEELBASE = 328.0
MOTOR_X = 126.0  # wide: the body between the props is 74 mm across, and the camera sees no blade
PROP_D = 177.8  # 7 inch
PROP_Z = (28.0, 44.0)  # blade band on a 28xx motor, flex included

# --- sheet stock ------------------------------------------------------------------------------
T_ARM = 10.0
T_BOTTOM = 2.5  # floor: the one full-length plate below
T_CLAMP = 2.0  # over the arms and the core only
T_TOP = 2.0
STACK_H = 23.0  # the four standoffs on the clamp plate; those on the floor are 12 mm longer: 35

WEAVE = {  # degrees of the fibres from the part's own X axis: what the shop must know besides the outline
    "plate_bottom": 45.0,  # the floor, the clamp plate and the core are cut from the sheet turned by 45 degrees, so
    "plate_mid": 45.0,  # that their fibres run along the arms, which stand 39 degrees off the X axis
    "core": 45.0,
    "plate_top": 0.0,
    "arm": 0.0,  # along the arm
}

# --- arm ----------------------------------------------------------------------------------------
ARM_BOLT_U = (18.0, 68.0)  # M3 into a stack standoff, M4 into a nyloc on the clamp plate
ROOT_U = 7.4  # the arm starts here, just outside the core: no arm reaches a stack bolt
LEG_R = 7.5  # round the outer bolt: the plates' legs are this wide at their ends, and wider inboard
MOTOR_CIRCLE_D = 19.0  # DIAMETER of the circle a 28xx motor's four M3 stand on: opposite holes are this far apart
PAD_LOBE = 5.0  # carbon round a motor screw
PAD_R = MOTOR_CIRCLE_D / 2 + PAD_LOBE  # 14.5: reach of the motor pad's four lobes; the motor's foot reaches 13
MOTOR_BORE = 11.0  # all the screws leave room for, and just inside the recess in the motor's foot
NECK_BACK = 20.0
ROOT_W = 16.0
EDGE_W = 17.0  # widest: where the sandwich lets go of the arm and the bending moment peaks
NECK_W = 9.8
EDGE_U = ARM_BOLT_U[1] + LEG_R  # 75.5: station where the plates end

# --- body hard points (right-hand side) -----------------------------------------------------------
F = (15.5, 102.0)  # front standoffs: the FPV camera hangs between them
TALON_F = (29.5, 101.0)  # the front talons' own bolts
R = (28.0, -134.0)  # tail standoffs: rear talons, rear of the side panels
A1 = (21.0, 75.6)  # neck standoffs; the action-camera mount's rear screws go into them
SHOULDER = (26.3, 53.0)  # one pair half-way between them and the stack's, just outboard of the pack
NOSE_BOLT = (0.0, 106.0)  # third bolt of the turret bracket
VTX_Y = 65.0
CAP_Y = 37.5  # the capacitor lies across the bay between the ESC and the VTX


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
