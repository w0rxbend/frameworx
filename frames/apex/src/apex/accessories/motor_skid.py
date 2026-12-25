"""Motor skid: the quad's feet, one under each motor, in two parts.

motor_skid   a rigid 2 mm plate. The four motor screws clamp it to the arm, a small washer under each
             head, so the screws' preload never passes through TPU.
skid_tread   the TPU that meets the ground: it stands SKID_H below the arm, past the screw heads and
             everything else under the quad. Its hub flares above the plate, in a countersink: once the
             plate is bolted up, the flare is shut in between the plate and the arm.
"""

from build123d import Align, Cone, Pos

from apex.accessories.base import Accessory, P, cyl
from apex.geometry import motor_holes

Z_PLATE = P.Z_ARM - P.SKID_PLATE  # the plate's underside: the washers sit here
Z_TREAD = P.Z_ARM - P.SKID_H  # the ground
BORE = 9.0  # room for the motor shaft and its circlip
HUB, FLARE = 14.0, 16.0  # the hub where it passes the plate, and at the arm
FIT = 0.15  # radial, hub to plate
HOLE = 3.4
WELL = 6.4  # past a head or a 6 mm washer
LAND = 0.5  # the flare's rim: no knife edge
POCKET = (10.4, 7.0)  # lightening pockets between the wells: radius, diameter


def screw_xy(q: str) -> list[tuple[float, float]]:
    return [(h.center().X, h.center().Y) for h in motor_holes(q)[1:]]


def _flare(x, y, grow: float):
    """The countersink: a 45 deg cone, then a short rim up to the arm."""
    h = (FLARE - HUB) / 2
    cone = Cone(HUB / 2 + grow, FLARE / 2 + grow, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Pos(x, y, P.Z_ARM - LAND - h) * cone + cyl(x, y, P.Z_ARM - LAND, P.Z_ARM, FLARE + 2 * grow)


def plate(q: str):
    mx, my = P.MOTORS[q]
    part = cyl(mx, my, Z_PLATE, P.Z_ARM, P.PAD_D)
    part -= cyl(mx, my, Z_PLATE - 1, P.Z_ARM + 1, HUB + 2 * FIT)
    part -= _flare(mx, my, FIT)
    for xy in screw_xy(q):
        part -= cyl(*xy, Z_PLATE - 1, P.Z_ARM + 1, HOLE)
    return part


def tread(q: str):
    mx, my = P.MOTORS[q]
    part = cyl(mx, my, Z_TREAD, Z_PLATE, P.PAD_D)
    for xy in screw_xy(q):
        part -= cyl(*xy, Z_TREAD - 1, Z_PLATE + 1, WELL)
    r, d = POCKET
    for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        part -= cyl(*P.on_arm(q, P.U_MOTOR + a * r, b * r), Z_TREAD - 1, Z_PLATE + 1, d)
    part += cyl(mx, my, Z_TREAD, P.Z_ARM, HUB) + _flare(mx, my, 0.0)
    return part - cyl(mx, my, Z_TREAD - 1, P.Z_ARM + 1, BORE)


def build() -> list[Accessory]:
    plates = [plate(q) for q in P.QUADS]
    treads = [tread(q) for q in P.QUADS]
    screws = f"M3x{P.MOTOR_SCREW:g} motor screws, an M3 small washer (ISO 7092, 6 mm) under each head"
    return [
        Accessory(
            "motor_skid",
            "Motor skid plate",
            plates[0],
            qty=4,
            instances=tuple(plates[1:]),
            material="PA-CF or PETG-CF",
            color="dark",
            hardware=screws,
            notes="Rigid on purpose: the motor screws clamp it. Countersink towards the arm. Never print it in TPU.",
        ),
        Accessory(
            "skid_tread",
            "Motor skid tread",
            treads[0],
            qty=4,
            instances=tuple(treads[1:]),
            color="accent",
            overhang=60.0,
            notes="Push its hub up through the skid plate until the flare opens, then bolt the plate to the arm.",
        ),
    ]
