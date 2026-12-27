"""Which design the engine is building.

Stinger is the default. A sibling project (Hornet) reuses this engine with its own carbon
profiles and accessories: it sets these values and replaces `frame.SHEETS` and
`accessories.MODULES` before anything is built.
"""

NAME = "Stinger 5-inch"  # shown in the manifest
SLUG = "stinger"  # file-name stem of the assemblies
DOCUMENT = "Stinger-5inch"  # FreeCAD document name
EXTRA_COLORS: dict[str, tuple[float, float, float]] = {}  # render colour overrides, by material or colour key
MASS_LIMIT = 130.0  # grams of carbon the frame check accepts
TIP_MASS = 40.0  # grams on the end of an arm: motor, prop, screws
MOTORS: tuple[str, ...] = ("2207", "2306")  # the motor classes this frame takes: keys of motor_data.MOTORS
EQUIPMENT: dict[str, str] = {}  # manifest lines about what the frame carries, added to or replacing the defaults
EXTRA_RENDERS: list[tuple] = []  # more overview images: (name, view, zoom, accessory-name prefixes to frame)
GPS_MASK_LIMIT = 15.0  # degrees of sky the battery may hide from the GPS, seen along the frame
FORK_ANGLE = 42.0  # degrees off the lens's axis: the least at which the camera fork may come into the picture
PRONG_LOAD = 50.0  # N at the tip of one prong of that fork, at the allowable stress (a beam estimate)
DRESSED_CHECKS: list = []  # callables returning rows, for a sibling design's own checks on the dressed quad
FRAGILE: tuple[str, ...] = ("standoff",)  # parts that must not be counted on to shield the camera
COLOR_OF: dict[str, str] = {}  # accessory name -> colour key, for parts reused from Stinger in another palette


def colors() -> dict[str, tuple[float, float, float]]:
    from stinger.render import COLORS

    return {**COLORS, **EXTRA_COLORS}
