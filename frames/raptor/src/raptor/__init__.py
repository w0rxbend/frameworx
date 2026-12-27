"""Raptor 7": a computer-vision quad.

One floor from nose to tail with three bays on it (FPV camera and VTX, the stack, a Raspberry
Pi or Radxa), a servo turret under the nose that tilts a second camera from the horizon to
straight down, and four talon legs that keep the turret off the ground. The arms are clamped
between that floor and a short clamp plate over their roots. It runs on the Stinger engine with
its own dimensions, so every geometric check of that engine applies; how the arms ring and what
their joints take is in `raptor.analysis`.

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
    T_MID=sizing.T_CLAMP,
    T_TOP=sizing.T_TOP,
    STACK_STANDOFF_H=sizing.STACK_H,
    BAY_ON_DECK=False,
    BRACES=False,
    EXTRA_STANDOFFS={"neck": sizing.A1, "shoulder": sizing.SHOULDER},
    ARM_BOLT_U=sizing.ARM_BOLT_U,
    LEG_R=sizing.LEG_R,
    MOTOR_PAD_R=sizing.PAD_R,
    MOTOR_CIRCLE_D=sizing.MOTOR_CIRCLE_D,
    MOTOR_BORE_D=sizing.MOTOR_BORE,
    ARM_NECK_BACK=sizing.NECK_BACK,
    ARM_WIDTH=_width,
    F=sizing.F,
    R=sizing.R,
    A1=sizing.A1,
    NOSE_HOLE=sizing.NOSE_BOLT,
    VTX_BAY_Y=sizing.VTX_Y,
)

from stinger import accessories, checks, design, frame  # noqa: E402 - must follow configure()
from stinger import equipment as E  # noqa: E402

from raptor import analysis, bolts, profiles  # noqa: E402

# what the frame carries: a 7 inch drive and a long pack
E.MOTOR_D, E.MOTOR_H = 34.5, 21.0  # 2806.5 / 2807
E.PROP_T = 8.0
E.BATTERY_SIZE = (46.0, 140.0, 46.0)  # 6S 3000-4000 mAh LiPo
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

bolts.register()

design.NAME = "Raptor 7-inch"
design.SLUG = "raptor"
design.DOCUMENT = "Raptor-7inch"
design.MASS_LIMIT = 270.0  # the frame before this one weighed 318.3 g: 15 % less is 270.6
design.TIP_MASS = analysis.tip()
design.MOTORS = ("2806.5", "2807")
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
frame.EXTRA["core"] = ("core", params.Z_ARM)
_BOTTOM = ("plate_bottom", params.Z_BOTTOM, params.Z_ARM)
_CLAMP = ("plate_mid", params.Z_MID, params.Z_DECK)
checks.EXTRA_BOLTS.update(
    {
        "stack": (params.quad(params.S), 3.0, [_BOTTOM, ("core", params.Z_ARM, params.Z_MID), _CLAMP]),
        "arm_outer": (params.quad(params.C), 4.0, [_BOTTOM, ("arm_{q}", params.Z_ARM, params.Z_MID), _CLAMP]),
        "talon": (params.pair(sizing.TALON_F), 3.0, [_BOTTOM]),
        "nose_bolt": ([sizing.NOSE_BOLT], 3.0, [_BOTTOM]),
    }
)
from stinger.accessories import gps_mast, wire_clip  # noqa: E402

from raptor import payload  # noqa: E402

payload.register()
gps_mast.GPS = (25.0, 25.0, 8.0)  # covers the common 18-25 mm modules (M8N/M10 class)
gps_mast.HEIGHT = 40.0  # the pack ends well ahead of the tail: this is enough to look over it
gps_mast.FORWARD = 10.0  # there is room ahead of the screws: the tray keeps out of the hand on the plug
wire_clip.U = 104.0  # half-way between the plates and the motor pad
design.COLOR_OF.update(arm_guard="accent")
design.EXTRA_RENDERS[:] = [
    ("turret", ((0.75, 1.1, -0.42), (0, 0, 1), False), 0.42, ("turret",)),
    ("stance", ((1.0, 0.25, 0.12), (0, 0, 1), False), 1.0, ()),
]
from raptor import fit, guard  # noqa: E402

design.DRESSED_CHECKS += [guard.checks, fit.checks, analysis.checks]
accessories.MODULES = (
    "raptor.accessories.panels",
    "raptor.accessories.turret",
    "raptor.accessories.talon",
    "raptor.accessories.chin_bar",
    "raptor.accessories.sbc_tray",
    "camera_mount",
    "raptor.accessories.cap_saddle",
    "raptor.accessories.crown",
    "raptor.accessories.arm_guard",
    "raptor.accessories.pad",
    "wire_clip",
    "raptor.accessories.gopro_mount",
)
