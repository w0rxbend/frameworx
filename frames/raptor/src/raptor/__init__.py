"""Raptor 7": a computer-vision quad.

A wide rounded body with three bays on one deck (FPV camera and VTX, the stack, a Raspberry
Pi or Radxa), a servo turret under the nose that tilts a second camera from the horizon to
straight down, and four talon legs that keep the turret off the ground. It runs on the
Stinger engine with its own dimensions, so every geometric check of that engine applies; the
arm is sized in `stinger.structure` (beam model) and `stinger.fea` (finite elements).

Importing this package configures the engine. Nothing else of the engine may be imported
before it, because the engine's modules read the dimensions when they load.
"""

from stinger import params

from raptor import sizing


def _width(u: float) -> float:
    return sizing.arm_width(u, params.ARM_LEN - sizing.NECK_BACK)


params.configure(
    WHEELBASE=sizing.WHEELBASE,
    MOTOR_X=sizing.MOTOR_X,
    PROP_D=sizing.PROP_D,
    PROP_Z=sizing.PROP_Z,
    T_BOTTOM=sizing.T_BOTTOM,
    T_ARM=sizing.T_ARM,
    T_MID=sizing.T_DECK,
    T_TOP=sizing.T_TOP,
    T_BRACE=sizing.T_BRACE,
    STACK_STANDOFF_H=sizing.STANDOFF_H,
    BAY_ON_DECK=True,
    BRACES=True,
    EXTRA_STANDOFFS={
        "nose": sizing.NOSE,
        "mid_front": sizing.MID,
        "mid_rear": (sizing.MID[0], -sizing.MID[1]),
    },
    ARM_BOLT_U=sizing.ARM_BOLT_U,
    LEG_R=sizing.LEG_R,
    MOTOR_PAD_R=sizing.PAD_R,
    MOTOR_PATTERN=sizing.MOTOR_PATTERN,
    MOTOR_BORE_D=sizing.MOTOR_BORE,
    ARM_NECK_BACK=sizing.NECK_BACK,
    ARM_WIDTH=_width,
    LUG_U=sizing.LUG_U,
    LUG_OFFSET=3.6,
    LUG_R=5.0,
    BRACE_ACC_Y=42.0,
    F=sizing.F,
    R=sizing.R,
    A1=sizing.A1,
    NOSE_HOLE=sizing.NOSE_BOLT,
    VTX_BAY_Y=sizing.VTX_Y,
)

from stinger import accessories, checks, design, frame  # noqa: E402 - must follow configure()
from stinger import equipment as E  # noqa: E402

from raptor import profiles  # noqa: E402

# what the frame carries: a 7 inch drive and a long pack
E.MOTOR_D, E.MOTOR_H = 34.5, 21.0  # 2806.5 / 2807
E.PROP_T = 8.0
E.BATTERY_SIZE = (46.0, 140.0, 46.0)  # 6S 3000-4000 mAh LiPo, or a 6S2P 21700 pack
E.BATTERY_Y = 0.0
E.CAP_D, E.CAP_L = 12.5, 30.0
E.CAP_AT, E.CAP_ALONG, E.CAP_TIES = (0.0, sizing.CAP_Y), "x", tuple(profiles.CAP_TIES)
_TAIL, _OVER = sizing.R[1] - 5.6, params.Z_TOP - 5.5  # the lead passes over the companion computer's plugs
E.LEAD = [
    (0.0, -24.5, params.Z_DECK + 8.0),
    (0.0, -29.0, _OVER),
    (0.0, _TAIL, _OVER),
    (0.0, _TAIL, params.Z_ROOF - 0.5),
]

design.NAME = "Raptor 7-inch"
design.SLUG = "raptor"
design.DOCUMENT = "Raptor-7inch"
design.MASS_LIMIT = 320.0
design.TIP_MASS = sizing.TIP_MASS
design.GPS_MASK_LIMIT = 15.0
design.FORK_ANGLE = 45.0
design.FRAGILE = (*design.FRAGILE, "turret")  # the lens must not count on the parts that carry it
design.EQUIPMENT.update(
    vtx="analog, 20 x 20 or 30.5 x 30.5 M3, front bay",
    companion_computer="85 x 56 mm board with 58 x 49 mm M2.5 holes (Raspberry Pi 3/4/5, Radxa ROCK 3C/4C+/5C), "
    "or a Zero-size board with 58 x 23 mm holes; rear bay",
    vision_camera="25 x 24 mm board with 21 x 12.5 mm M2 holes (Raspberry Pi Camera Module 2 / 3), on the chin turret",
    tilt_servo="9 g micro servo (SG90 / MG90S class), direct drive",
)
design.EXTRA_COLORS.update(
    accent=(0.55, 0.95, 0.10),  # acid green: the parts that take the hits, and the tag
    tpu=(0.13, 0.13, 0.15),
    petg=(0.92, 0.92, 0.90),  # the turret is rigid and printed light, so the camera stays cool in the sun
    aluminium=(0.20, 0.20, 0.22),  # black standoffs
)

frame.SHEETS.clear()
frame.SHEETS.update(profiles.SHEETS)
_Z = (params.Z_ARM, params.Z_MID)
frame.EXTRA.update({"core_nose": ("core_nose", _Z[0]), "core_tail": ("core_tail", _Z[0])})
for _sx, _side in ((1, "right"), (-1, "left")):
    for _sy, _end in ((1, "front"), (-1, "rear")):
        frame.EXTRA[f"puck_{_end}_{_side}"] = ("puck", _Z[0], (_sx * sizing.MID[0], _sy * sizing.MID[1]))
_BOTTOM = ("plate_bottom", params.Z_BOTTOM, params.Z_ARM)
_DECK = ("plate_mid", params.Z_MID, params.Z_DECK)
_TOP = ("plate_top", params.Z_TOP, params.Z_ROOF)
checks.EXTRA_BOLTS.update(
    {
        "front_core": (params.pair(params.F), 3.0, [("core_nose", *_Z)]),
        "rear_core": (params.pair(params.R), 3.0, [("core_tail", *_Z)]),
        "nose_standoff": (params.pair(sizing.NOSE), 3.0, [_BOTTOM, ("core_nose", *_Z), _DECK, _TOP]),
        "mid_standoff": (params.quad(sizing.MID), 3.0, [_BOTTOM, ("puck_{q}", *_Z), _DECK, _TOP]),
        "nose_bolt": ([sizing.NOSE_BOLT], 3.0, [_BOTTOM, ("core_nose", *_Z), _DECK]),
    }
)
from stinger.accessories import arm_guard, gps_mast, wire_clip  # noqa: E402

from raptor import payload  # noqa: E402

payload.register()
gps_mast.GPS = (25.0, 25.0, 8.0)  # covers the common 18-25 mm modules (M8N/M10 class)
gps_mast.HEIGHT = 40.0  # the pack ends well ahead of the tail: this is enough to look over it
gps_mast.FORWARD = 10.0  # there is room ahead of the screws: the tray keeps out of the hand on the plug
arm_guard.MOTOR_BASE_D = 34.6  # a 28xx motor
wire_clip.U = 112.0  # between the brace lug and the motor
design.COLOR_OF.update(arm_guard="accent")
design.EXTRA_RENDERS[:] = [
    ("turret", ((0.75, 1.1, -0.42), (0, 0, 1), False), 0.42, ("turret",)),
    ("stance", ((1.0, 0.25, 0.12), (0, 0, 1), False), 1.0, ()),
]
from raptor import guard  # noqa: E402

design.DRESSED_CHECKS.append(guard.checks)
accessories.MODULES = (
    "raptor.accessories.panels",
    "raptor.accessories.turret",
    "raptor.accessories.talon",
    "raptor.accessories.chin_bar",
    "raptor.accessories.sbc_tray",
    "nut_keeper",
    "camera_mount",
    "cap_saddle",
    "raptor.accessories.crown",
    "arm_guard",
    "raptor.accessories.pad",
    "wire_clip",
    "gopro_mount",
)
