"""Orb 7": a cargo quad.

A low dome of a body on a true-X layout, so the load hangs under the centre of thrust and in the one place no propeller
blows on. Four 12 mm arms are bolted between a cross of a belly and a round deck; under the belly a printed cargo plate
with a grid of captive nuts, a servo release and four tall legs; on the deck bays for a stack, a camera, a Zero-size
companion computer and two more boards. It runs on the Stinger engine with its own dimensions, so every geometric check
of that engine applies; how the arms ring and what their joints take is in `orb.analysis`.

Importing this package configures the engine. Nothing else of the engine may be imported
before it, because the engine's modules read the dimensions when they load.
"""

from stinger import params

from orb import sizing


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
    STACK_STANDOFF_H=sizing.STANDOFF_H,
    BAY_ON_DECK=True,
    BRACES=False,
    EXTRA_STANDOFFS={"middle": sizing.MIDDLE},
    ARM_BOLT_U=sizing.ARM_BOLT_U,
    LEG_R=sizing.LEG_R,
    MOTOR_PAD_R=sizing.PAD_R,
    MOTOR_CIRCLE_D=sizing.MOTOR_CIRCLE_D,
    MOTOR_BORE_D=sizing.MOTOR_BORE,
    ARM_NECK_BACK=sizing.NECK_BACK,
    ARM_WIDTH=_width,
    F=sizing.CAM,
    R=sizing.REAR,
    VTX_BAY_Y=sizing.VTX_Y,
)

from stinger import accessories, checks, design, frame  # noqa: E402 - must follow configure()
from stinger import equipment as E  # noqa: E402

from orb import analysis, bolts, profiles  # noqa: E402

# what the frame carries: a 7 inch drive and a 6S pack along the top
E.MOTOR_D, E.MOTOR_H = 34.5, 21.0  # 2806.5 / 2807
E.PROP_T = 8.0
E.BATTERY_SIZE = (46.0, 132.0, 46.0)  # 6S 3000-3300 mAh
E.BATTERY_Y = 2.0
E.CAM_PIVOT = (0.0, params.F[1] + 7.0, params.Z_DECK + sizing.CAM_LIFT)
E.PAD_T = 2.4  # thicker than a screw head: the two camera standoffs' screws are under the pack
E.CAP_D, E.CAP_L = 12.5, 30.0
E.CAP_AT, E.CAP_ALONG, E.CAP_TIES = profiles.CAP_AT, "y", profiles.CAP_TIES
E.XT60_TILT, E.XT60_SEAT = 90.0, (sizing.REAR[1] - 9.65, params.Z_ROOF + 6.1)  # flat, facing back, under the GPS tray
_OVER, _UP = params.Z_DECK + 14.0, profiles.TAIL_NOTCH[0][1]  # over the companion computer; up through the notch
E.LEAD = [
    (0.0, -24.5, params.Z_DECK + 8.0),
    (0.0, -30.0, _OVER),
    (0.0, _UP, _OVER),
    (0.0, _UP, E.XT60_SEAT[1]),
    (0.0, _UP - 3.5, E.XT60_SEAT[1]),
]
E.HAND_L = 12.0  # the plug lies flat behind the perch: this much of it stands clear, where the others clear 15
E.VTX_LARGE_AT = (sizing.SIDE_BAY_X, 0.0)  # a 30.5 x 30.5 VTX goes in the right-hand side bay, under the gills

bolts.register()

design.NAME = "Orb 7-inch"
design.SLUG = "orb"
design.DOCUMENT = "Orb-7inch"
design.MASS_LIMIT = 256.8  # the frame before this one weighed 302.2 g: 15 % less is 256.9
design.TIP_MASS = analysis.tip()
design.MOTORS = ("2806.5", "2807")
design.GPS_MASK_LIMIT = 15.0
design.FORK_ANGLE = 44.0
design.EXTRA_COLORS.update(
    hull=(0.80, 0.81, 0.83),  # pale hull grey
    accent=(0.93, 0.42, 0.10),  # one warm marking colour
    tpu=(0.15, 0.16, 0.18),
    petg=(0.90, 0.90, 0.88),
    aluminium=(0.93, 0.42, 0.10),  # the standoffs are anodised in it
)

frame.SHEETS.clear()
frame.SHEETS.update(profiles.SHEETS)
for _name, _xy in profiles.PUCKS.items():
    frame.EXTRA[_name] = ("puck", params.Z_ARM, _xy)
_BELLY = ("plate_bottom", params.Z_BOTTOM, params.Z_ARM)
_DECK = ("plate_mid", params.Z_MID, params.Z_DECK)
_TOP = ("plate_top", params.Z_TOP, params.Z_ROOF)
checks.EXTRA_BOLTS.update(
    {
        "stack": (params.quad(params.S), 3.0, [_BELLY, ("puck_{q}", params.Z_ARM, params.Z_MID), _DECK]),
        "arm_outer": (params.quad(params.C), 4.0, [_BELLY, ("arm_{q}", params.Z_ARM, params.Z_MID), _DECK]),
        "front_standoff": (params.pair(params.F), 3.0, [_DECK, _TOP]),
        "rear_standoff": (params.pair(params.R), 3.0, [_DECK, _TOP]),
        "middle_standoff": (params.pair(sizing.MIDDLE), 3.0, [_DECK, _TOP]),
        "cargo": (profiles.CARGO_BOLTS, 3.0, [_BELLY]),
    }
)
from stinger.accessories import wire_clip  # noqa: E402

from orb import payload  # noqa: E402

payload.register()
design.EXTRA_COLORS.update(cargo=(0.80, 0.62, 0.30))
design.EQUIPMENT.update(
    vtx="20 x 20 behind the camera; 30.5 x 30.5 or 20 x 20 in either side bay, under the gills",
    companion_computer="Zero-size board with 58 x 23 mm M2.5 holes (Raspberry Pi Zero / Zero 2 W, "
    "Radxa Zero / Zero 3W / 3E), across the rear bay",
    cargo="bolted to a 15 mm M3 grid, strapped, or slung from a servo release; legs clear a 90 x 90 x 45 mm load",
)
wire_clip.U = 110.0  # on the free part of the arm, towards the motor
design.COLOR_OF.update(arm_guard="accent")
design.EXTRA_RENDERS[:] = [
    ("belly", ((0.8, -1.0, -0.75), (0, 0, 1), False), 1.0, ()),
    ("stance", ((1.0, 0.35, 0.10), (0, 0, 1), False), 1.0, ()),
]
from orb import fit  # noqa: E402

design.DRESSED_CHECKS += [fit.checks, analysis.checks]
accessories.MODULES = (
    "orb.accessories.shell",
    "orb.accessories.leg",
    "orb.accessories.cargo",
    "orb.accessories.sbc_tray",
    "nut_keeper",
    "orb.accessories.camera_mount",
    "cap_saddle",
    "orb.accessories.perch",
    "orb.accessories.arm_guard",
    "orb.accessories.pad",
    "wire_clip",
)
