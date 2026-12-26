"""What each Armor Line arm wears: a clip-on shroud over its root, wires and motor plug, a TPU boot under its
motor, and the screws that hold the arm and the motor. The arm, its motor and its boot leave the frame together.

  The shroud  has no screws. Four 45 degree lips snap under the arm's edges and a pull straight up lets go of them.
              Ledges rest it on the arm and stop it at the clamp plate's rounded ear; two nubs on the boot press it
              against that stop. A pocket keeps the M4 nut of the outer arm bolt from turning, but nothing printed is
              ever in the bolt's grip: the nut sits on carbon.
  The boot    has no screws either. It is a sleeve round the motor pad with a shelf under it, hooked over the arm at
              its toe and its heel. Its leg is an open tube, so the motor's screws are reached through it.

Both are drawn along an arm's own axis (u outward along +X, v across it along +Y) and turned into place, so every
copy is the same print, on every frame of the line. What differs from frame to frame comes from layout.py.
Millimetres, same datum as params."""

from dataclasses import replace
from functools import lru_cache
from math import asin, cos, hypot, radians, sin

from build123d import Axis, Kind, Part, Plane, Polygon, Pos, Rot, Solid, Vector, Wire, extrude, offset, revolve

from . import analysis as A
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from . import printcheck as PC
from .hardware import (
    JOINT_KINDS,
    Capture,
    Screw,
    body,
    check_capture,
    check_joint,
    check_rattle,
    check_screw,
    hexagon,
    mass,
    overlap,
)
from .service import SCREW, Bench, Move, Step, Task
from .service import rows as service_rows
from .shapes import box, cyl, disc, poly, prism, rect, soften

Row = tuple[str, bool, str]
UP = (0.0, 0.0, 1.0)
EPS = 1e-3
FIT = 0.1  # mm between a printed part and the carbon where the two locate each other
GROUND_MIN = 10.0  # mm under everything but the boots
RHO_PRINT = {"PETG/ASA": 1.27e-3, "TPU 95A": 1.21e-3}  # g/mm3, printed solid
MATERIALS = {
    "shroud_": "PETG/ASA",
    "boot_": "TPU 95A",
    "motor_": "bought",
    "post_": "aluminium",
    **dict.fromkeys(("floor", "core", "clamp", "deck", "arm_"), "carbon"),
}

# ---- the outside of an arm: the canopy's roots follow it as far as the seam, the shroud from there on --------------
U_SEAM = 68.0
SEAM = 0.5  # the shadow line between the two
ROOT_SKIN = 1.75  # wall of the canopy's roots, and how proud of the gap the shroud starts
FLOW = [  # u, height of the roof, half the width of its flat
    (28.0, 60.3, 4.0),  # inboard of the seam it falls by 41.5 degrees or more, so that the canopy prints roof down.
    (38.0, 51.4, 4.6),  # It starts well inside the body: a root that began near the flank left a slit beside itself
    (48.0, 42.5, 6.0),
    (55.0, 36.27, 7.4),
    (62.0, 30.04, 8.6),
    (U_SEAM, 24.7, 9.4),
    (72.0, 23.5, 9.2),  # and from the seam on it levels out in steps, so that no kink sits on the seam
    (78.0, 22.8, 8.9),
    (90.0, 21.45, 8.3),
    (136.0, 16.3, 5.8),
]
TONGUE = (1.5, 0.75, 0.15)  # under the shroud's end, from the canopy's root: reach past the seam, wall, air
TONGUE_GAP = 6.5  # half the width where it stops ahead of the block over the outer bolt's nut, which starts at the
# shroud's end: standing on that end it is printed without support. There it only fills the seam, up to the same air
SHOULDER = 1.4  # height over width of the round from the flank into the roof
SHOULDER_POWER = 1.45

# ---- the shroud ----------------------------------------------------------------------------------------------------
U_END = 136.0  # its roof, over the motor's wires
U_FOOT = 130.0  # its flanks end here, ahead of the boot's heel
Z_FOOT = L.Z_CLAMP + 1.8  # above this the shroud runs on over the heel
RIM_GAP = 0.6  # between the end of its roof and the boot's sleeve, all the way round the sleeve's curve
BOSS_W = 12.0  # the block over the outer bolt's nut
NUT_POCKET = 7.3  # across flats, for a 7.0 mm nut
NUT_TURN = 30.0  # degrees from the arm: a flat faces the print's top, so the pocket's ceiling is a short bridge
NUT_DEPTH = 5.6
BOLT_ROOM = (4.8, 0.7)  # over the bolt's tip: diameter, air beyond it
LEDGE_Z = L.Z_CLAMP + 1.9  # top of the ledges that rest on the arm: under the wires
LEDGE = (1.5, 1.0)  # how far they reach over the arm: at the clamp plate's ear, and beyond it
LEDGE_U = (83.5, 91.0, 95.0, 129.0)  # start, end of the ear's part, start of the rest, end
EAR_FIT = 0.08  # to the ear's rounded corner
LIPS = ((97.0, 107.0), (119.0, 129.0))
LIP = 0.7  # reach under the arm
LIP_TIP = 0.3  # height of its blunt tip
LIP_FIT = 0.05  # under the arm's edge
STRAIN_MAX = 1.5  # percent a clip may be bent: a printed PETG or ASA wall, many times over
PETG_E = 2000.0  # MPa, assumed
FRICTION = 0.3  # print on carbon, assumed

# ---- the boot ------------------------------------------------------------------------------------------------------
R_PAD = C.PAD_D / 2
R_LEG = (17.1, 18.5)  # inside: clear of the motor's screw heads; outside. What the leg weighs, the arm's mode pays
R_SHELF = 16.6  # the leg closes in to this under the pad, at 45 degrees: past the heads of the outermost motor screws
R_SLEEVE = R_PAD + 1.5
Z_RIM = L.Z_CLAMP + 1.5
FOOT = 0.5  # chamfer round the foot
HEEL_U = 130.6  # the heel's blocks start here and carry the shroud's flanks on into the sleeve
HEEL_AT = 45.0  # degrees round the sleeve from the arm: where they have run out into it
HEEL_HOOK = (1.0, 4.4)  # over the arm: reach, length
TOE_WALL = 1.8  # beside the arm's tab
TOE_ROOF = 1.5  # over it
TOE_CUT = 0.4  # the slot's upper corners are cut at 45 degrees, so its roof is a shorter bridge
TOE_OUT = 3.6  # the toe's reach beyond the pad
TOE_RAMP = 27.0  # degrees at which its sides run out into the sleeve
NUB = (L.Z_ARM + 1.5, L.Z_ARM + 5.5, 0.15)  # the pads that press on the shroud's flanks: z0, z1, squeeze
NUB_W = 0.65  # they stay behind the inner half of the flank's wall, out of sight

BOOT_SWING = 28.0  # degrees about the toe on its way off
BOOT_GIVE = 80.0  # mm3 of the boot the arm may push aside on the way: it is TPU, and the sleeve touches the pad

SQUEEZE = (("shroud_", "boot_"),)  # the only printed parts drawn into each other
SQUEEZE_MAX = 3.0  # mm3 per arm
LIMITS = {"motor_screws": 4, "motor": 4, "arm": 2, "arm_motor": 6, "boot": 0}  # screws a job may take


def half(u: float) -> float:
    return C.arm_width(u) / 2


# ---- the outside ---------------------------------------------------------------------------------------------------
def roof(u: float) -> tuple[float, float]:
    """(height of the roof's flat, half its width) at u."""
    for (u0, z0, a0), (u1, z1, a1) in zip(FLOW, FLOW[1:], strict=False):
        if u0 <= u <= u1:
            t = (u - u0) / (u1 - u0)
            return z0 + t * (z1 - z0), a0 + t * (a1 - a0)
    raise ValueError(f"no roof at u {u:g}")


def skin(u: float) -> float:
    """Half the outside width: the canopy's wall at the seam, the shroud's where the arm starts to taper."""
    t = min(1.0, max(0.0, (u - U_SEAM) / (C.U_CLAMP - U_SEAM)))
    return half(u) + L.GAP + ROOT_SKIN + t * (L.SHROUD_WALL - ROOT_SKIN)


def lining(u: float) -> float:
    """Half the shroud's inside width: at least GAP from the arm."""
    return max(skin(u) - L.SHROUD_WALL, half(u) + L.GAP)


def section(u: float, side: float, inset: float = 0.0, foot: float = 0.0, steps: int = 5) -> Wire:
    """A cross-section at u, `side` wide each way, its roof `inset` below the outside."""
    top, flat = roof(u)
    top, flat = top - inset, flat - inset / 2
    c = side - flat
    h = SHOULDER * c
    right = [(side, foot)]
    right += [(flat + c * (1 - (i / steps) ** SHOULDER_POWER), top - h * (1 - i / steps)) for i in range(steps + 1)]
    ring = [*right, *((-v, z) for v, z in reversed(right))]
    return Wire.make_polygon([Vector(u, v, z) for v, z in ring], close=True)


def tunnel(us, side=skin, inset: float = 0.0, foot: float = 0.0) -> Solid:
    """The arm's outside (or a lining of it) through the stations `us`, along +X."""
    return Solid.loft([section(u, side(u), inset, foot) for u in us], ruled=True)


def _under(u: float, side: float, inset: float, foot: float = 0.0) -> Wire:
    """A cross-section past the seam that goes on falling as the canopy's root does, so that it prints with it."""
    (u0, z0, _a0), (u1, z1, a1) = next(p for p in zip(FLOW, FLOW[1:], strict=False) if p[1][0] == U_SEAM)
    drop = (z1 - z0) / (u1 - u0) * (u - U_SEAM)
    ring = section(U_SEAM, side, inset, foot)
    return Wire.make_polygon([Vector(u, p.Y, p.Z + (drop if p.Z > foot else 0.0)) for p in _corners(ring)], close=True)


def _corners(ring: Wire) -> list[Vector]:
    return [e @ 0 for e in ring.order_edges()]


def tongue(air: float = 0.0) -> Part:
    """What the canopy's root sends under the shroud's end and across the seam, so that nobody sees through it.
    `air` draws the room it needs there."""
    reach, wall, _air = TONGUE
    inner = half(U_SEAM) + L.GAP
    outer = inner + wall + air
    end = U_SEAM + reach + air
    rings = [(U_SEAM - 1.0, 0.0), (end, 0.0), *([(end + wall, wall)] if air else [])]  # the room closes at 45 degrees
    solid = lambda v, i: Solid.loft([_under(u, v - c, i + c, -1.0) for u, c in rings], ruled=True)  # noqa: E731
    out = solid(outer, ROOT_SKIN - wall - air) - solid(inner - 2 * air, ROOT_SKIN + 3 * air)
    us = (rings[0][0], rings[-1][0])
    w, stop = TONGUE_GAP - air, U_SEAM + (0.0 if air else SEAM - _air)
    return (out & box(us[0], -40.0, 0.0, us[1], 40.0, 60.0)) - box(stop, -w, -2.0, us[1] + 1.0, w, 60.0)


def seam_block() -> Part:
    """The tongue as one full block across the seam: a look from above must meet its outside there."""
    reach, wall, _air = TONGUE
    v, deep = half(U_SEAM) + L.GAP + wall, ROOT_SKIN - wall
    block = Solid.loft([_under(u, v, deep, -1.0) for u in (U_SEAM - 1.0, U_SEAM + reach)], ruled=True)
    return block & box(U_SEAM - 2.0, -40.0, 1.0, U_SEAM + 5.0, 40.0, 60.0)


# ---- the shroud ----------------------------------------------------------------------------------------------------
def ear_tip(grow: float = 0.0):
    """The clamp plate's ear as the shroud sees it."""
    w = C.W_CLAMP / 2
    f = soften(rect(U_SEAM - 40.0, -w, C.U_CLAMP, w), C.CLAMP_ROUND)
    return offset(f, grow, kind=Kind.ARC) if grow else f


def _ledges() -> Part:
    """Along both flanks: they stand on the arm, and reach round the ear's corners no steeper than 45 degrees, so
    that they print without support."""
    u0, u1, u2, u3 = LEDGE_U
    near, far = LEDGE
    out = None
    for s in (1, -1):
        inner = [(u0, half(u0) - near), (u1, half(u1) - near), (u2, half(u2) - far), (u3, half(u3) - far)]
        outer = [(u, lining(u) + 0.4) for u in (u3, C.U_CLAMP, u0)]
        f = poly([(u, s * v) for u, v in inner + outer]) - ear_tip(EAR_FIT)
        ledge = prism(f, L.Z_CLAMP + FIT, LEDGE_Z)
        out = ledge if out is None else out + ledge
    return out


def _lips() -> Part:
    """Under the arm's edges. The upper face leans 45 degrees, so a pull straight up spreads the flanks; so does
    the lower one on the way down."""
    z = L.Z_ARM - LIP_FIT
    back = L.GAP + 0.6  # into the flank
    profile = [(-back, z + back), (LIP, z - LIP), (LIP, z - LIP - LIP_TIP), (-back, z - 2 * LIP - LIP_TIP - back)]
    out = None
    for ends in LIPS:
        for s in (1, -1):
            rings = [
                Wire.make_polygon([Vector(u, s * (half(u) - r), max(zz, 0.0)) for r, zz in profile], close=True)
                for u in ends
            ]
            lip = Solid.loft(rings, ruled=True)
            out = lip if out is None else out + lip
    return out


@lru_cache(maxsize=2)
def shroud_part(lips: bool = True) -> Part:
    """The shroud along +X. Without its lips it is what must lift off without touching anything."""
    us = sorted({C.U_CLAMP, *(u for u, _z, _a in FLOW if u >= U_SEAM)})
    outer = tunnel(us)
    out = outer - tunnel(us, lining, L.SHROUD_WALL, -1.0)
    w = BOSS_W / 2
    boss = prism(rect(U_SEAM, -w, L.U_BOLT2, w) + disc((L.U_BOLT2, 0.0), BOSS_W), L.Z_FLOOR + FIT, 40.0)
    out = out + (boss & outer)
    nut = (L.U_BOLT2, 0.0, L.Z_FLOOR)
    out = out - hexagon(nut, UP, -1.0, NUT_DEPTH, NUT_POCKET, NUT_TURN)
    d, air = BOLT_ROOM
    out = out - cyl(L.U_BOLT2, 0.0, L.Z_FLOOR, arm_bolts()[0].length + air, d)
    out = out + _ledges()
    if lips:
        out = out + _lips()
    out = out & box(U_SEAM + SEAM, -40.0, -1.0, U_END, 40.0, 40.0)
    um = L.U_MOTOR
    air = TONGUE[2]
    out = out - (tongue(air) + tongue(air).translate((0.0, 0.0, -3.0)))
    out = out - cyl(um, 0.0, -5.0, 60.0, 2 * (R_SLEEVE + RIM_GAP))
    return out - box(U_FOOT, -30.0, -5.0, um, 30.0, Z_FOOT)


# ---- the boot ------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def boot_part() -> Part:
    """The boot along +X."""
    um, zg = L.U_MOTOR, L.Z_GROUND
    r0, r1 = R_LEG
    shelf = L.Z_ARM
    profile = [
        (r0, zg),
        (r1 - FOOT, zg),
        (r1, zg + FOOT),
        (r1, shelf - 4.1),
        (R_SLEEVE, shelf - 1.5),
        (R_SLEEVE, Z_RIM),
        (R_PAD, Z_RIM),
        (R_PAD, shelf),
        (R_SHELF, shelf),
        (R_SHELF, shelf - 0.8),
        (r0, shelf - 0.8 - (r0 - R_SHELF)),
    ]
    out = revolve(Plane.XZ * Polygon(*profile, align=None), Axis.Z)
    # the toe: a housing round the arm's tab, on the same axis as the sleeve
    reach, tab = C.TOE
    top = L.Z_CLAMP + TOE_CUT + TOE_ROOF
    r = R_PAD + TOE_OUT
    side = [(R_PAD, shelf - 0.6 - TOE_OUT), (r, shelf - 0.6), (r, top - 0.6), (r - 0.6, top), (R_PAD, top)]
    toe = revolve(Plane.XZ * Polygon(*side, align=None), Axis.Z)
    w = tab / 2 + FIT + TOE_WALL
    # in plan: a straight run at TOE_RAMP to the housing's round end, from its corner in to the sleeve
    at, turn = asin(w / r), radians(TOE_RAMP)
    corner, back = (r * cos(at), w), (-sin(at + turn), cos(at + turn))
    run = (r - R_SLEEVE) / sin(turn) + 1.0
    end = tuple(c + run * d for c, d in zip(corner, back, strict=True))
    half_plan = [(r + 1.0, 0.0), (r + 1.0, w), corner, end, (10.0, end[1])]
    out = out + (toe & prism(poly([*half_plan, *((x, -y) for x, y in reversed(half_plan[1:]))]), -20.0, 20.0))
    a, z = tab / 2 + FIT, L.Z_CLAMP
    mouth = [(-a, shelf), (a, shelf), (a, z), (a - TOE_CUT, z + TOE_CUT), (TOE_CUT - a, z + TOE_CUT), (-a, z)]
    across = Plane(origin=(10.0, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    out = out - extrude(across * Polygon(*mouth, align=None), amount=R_PAD + reach + FIT - 10.0)
    out = Pos(um, 0, 0) * out
    # room for the arm: it comes into the neck from above, and past the pad its fillets and its tab need FIT
    arm = offset(C.arm_outline(), FIT, kind=Kind.ARC)
    neck = arm & rect(60.0, -40.0, um - 5.0, 40.0)
    out = out - prism(neck, L.Z_CLAMP, 40.0)
    for part in _heel():
        out = out + part
    out = out - prism(neck + (arm & rect(um + R_PAD / 2, -w, um + 40.0, w)), shelf, L.Z_CLAMP)
    return out - cyl(um, 0.0, shelf, 40.0, 2 * R_PAD)


def _heel() -> list[Part]:
    """Beside the arm on each side: a block that carries the shroud's flank on and flares into the sleeve, printed at
    45 degrees out of it; its hook over the arm's edge; and on its end the nub that presses on the shroud."""
    ring = L.U_MOTOR - R_PAD
    u0, u1 = HEEL_U, ring + 2.8
    reach, length = HEEL_HOOK
    z0, z1, squeeze = NUB
    tip = U_FOOT - squeeze
    ramp = u0 + 1.0 - tip
    corner = hypot(L.U_MOTOR - u0, half(u0) + L.GAP + L.SHROUD_WALL)  # the furthest from the motor's axis
    low = L.Z_ARM - 0.5 - (corner - R_LEG[1])
    cone = [(R_LEG[1] - 0.5, low - 0.5), (corner, L.Z_ARM - 0.5), (corner, Z_RIM), (R_LEG[1] - 0.5, Z_RIM)]
    block = Pos(L.U_MOTOR, 0, 0) * revolve(Plane.XZ * Polygon(*cone, align=None), Axis.Z)
    nub = [(u0 + 1.0, z0 - ramp), (tip, z0), (tip, z1), (u0 + 1.0, z1 + ramp)]
    flank = half(U_FOOT) + L.GAP
    out = []
    for s in (1, -1):

        def beside(a: float, b: float, ua: float, ub: float, s=s):
            """A strip from a to b beyond the arm's edge."""
            return poly([(u, s * (half(u) + v)) for u, v in ((ua, a), (ub, a), (ub, b), (ua, b))])

        # in plan the outside leaves the flank's line and runs out on the sleeve as its tangent
        a = radians(HEEL_AT)
        on_ring = (L.U_MOTOR - (R_SLEEVE - 0.02) * cos(a), (R_SLEEVE - 0.02) * sin(a))
        out_of = [(u0, half(u0) + L.GAP + L.SHROUD_WALL), (u0 + 2.2, half(u0 + 2.2) + L.GAP + L.SHROUD_WALL + 0.35)]
        inside = [(u1 + 2.0, on_ring[1] - 1.0), (u1, half(u1) + FIT), (u0, half(u0) + FIT)]
        plan = poly([(u, s * v) for u, v in (*out_of, on_ring, *inside)])
        out.append(block & prism(plan, -30.0, 30.0))
        out.append(prism(beside(-reach, FIT + 0.5, u0, u0 + length), L.Z_CLAMP + FIT, Z_RIM))
        v0, v1 = sorted((s * (flank + 0.05), s * (flank + 0.05 + NUB_W)))
        out.append(extrude(Plane.XZ * Polygon(*nub, align=None), amount=60.0, both=True))
        out[-1] = out[-1] & box(tip - 1.0, v0, -30.0, u0 + 1.0, v1, 30.0)
    return out


# ---- in place ------------------------------------------------------------------------------------------------------
def turned(part: Part, quad: str) -> Part:
    return Rot(0, 0, C.axis(quad)) * part


@lru_cache(maxsize=1)
def placed() -> dict[str, Part]:
    """{name: solid}: a shroud and a boot on every arm."""
    out = {}
    for q in P.QUADS:
        out[f"shroud_{q}"] = turned(shroud_part(), q)
        out[f"boot_{q}"] = turned(boot_part(), q)
    for name, part in out.items():
        part.label = name
    return out


def prints() -> list[PC.Print]:
    """The two designs as they are printed, without supports."""
    return [
        PC.Print("shroud", shroud_part(), "PETG/ASA", 4, 40.0, 10.0, "standing on its root end", Rot(0, -90, 0)),
        PC.Print("boot", boot_part(), "TPU 95A", 4, 50.0, 5.0, "foot down"),
    ]


# ---- screws --------------------------------------------------------------------------------------------------------
def arm_bolts() -> tuple[Screw, Screw]:
    """The two bolts of an arm along +X: the inner one into its post, the outer one into a nyloc on carbon."""
    grip = L.Z_FLOOR
    stack = ("floor", "arm_", "clamp")
    return (
        Screw("arm/out_", "M4", "button", 20.0, (L.U_BOLT2, 0.0, 0.0), UP, grip, stack, "nut", "nut", lock="nyloc",
              grade=A.ARM_GRADE, note="the shroud's pocket keeps the nut from turning"),
        Screw("arm/in_", "M3", "button", 20.0, (L.U_BOLT, 0.0, 0.0), UP, grip, stack, "post_", "tapped", lock="patch",
              grade=A.ARM_GRADE, note="a stainless one bends at half the load"),
    )  # fmt: skip


@lru_cache(maxsize=1)
def screws() -> tuple[Screw, ...]:
    """What holds the arms and the motors. Both motor patterns are declared, one set is bought."""
    out = []
    for q in P.QUADS:
        for s in arm_bolts():
            out.append(
                replace(
                    s,
                    name=s.name + q,
                    at=(*P.on_arm(q, s.at[0]), 0.0),
                    clamps=("floor", f"arm_{q}", "clamp"),
                    into="nut" if s.thread == "nut" else f"post_{q}",
                    nut_turn=C.axis(q) + NUT_TURN if s.thread == "nut" else 0.0,
                )
            )
        for h in C.MOTOR_SLOT:
            for k, (a, b) in enumerate((a, b) for a in (1, -1) for b in (1, -1)):
                at = (*P.on_arm(q, L.U_MOTOR + a * h, b * h), L.Z_ARM)
                out.append(
                    Screw(f"motor/{q}_{2 * h:g}_{k}", "M3", "button", L.T_ARM + 4.0, at, UP, L.T_ARM, (f"arm_{q}",),
                          f"motor_{q}", "device", lock="patch", alt=h != max(C.MOTOR_SLOT),
                          note="check the motor's thread depth: 4 mm goes in")
                )  # fmt: skip
    return tuple(out)


@lru_cache(maxsize=1)
def captures() -> tuple[Capture, ...]:
    """Held by shape alone. A shroud's own stops are all carbon and steel but one: only the boot's nubs keep it from
    shaking outward."""
    out = []
    for q in P.QUADS:
        x, y = P.arm_dir(q)
        frame = ((x, y, 0.0), (-y, x, 0.0), UP)
        hard = (f"arm_{q}", "clamp", f"{SCREW}arm/out_{q}", f"boot_{q}")
        out.append(Capture(f"shroud {q}", (f"shroud_{q}",), hard, frame))
        out.append(Capture(f"boot {q}", (f"boot_{q}",), (f"arm_{q}",), frame))
    return tuple(out)


def fitted(solids: dict) -> dict:
    """A world with this module's screws in it, under the names service.py gives them."""
    return solids | {SCREW + s.name: body(s) for s in screws() if not s.alt}


@lru_cache(maxsize=1)
def world() -> dict:
    """The frame's carbon and gear with every arm dressed: enough to prove this module on its own."""
    return C.parts() | placed() | {n: p for n, (p, _c, _o) in G.build().items()}


# ---- masses --------------------------------------------------------------------------------------------------------
WIRE_G = 0.0115  # g/mm, 18 AWG in silicone: assumed
PLUG_G = 4.0  # a mated motor plug: assumed


def masses() -> dict[str, float]:
    """Grams on one arm. `pad` is what the motor's end carries besides motor, prop and nut; `line` hangs along the
    free part of the arm: the shroud, the plug and the wires beyond the outer bolt."""
    shroud = shroud_part().volume * RHO_PRINT["PETG/ASA"]
    boot = boot_part().volume * RHO_PRINT["TPU 95A"]
    q = P.QUADS[0]
    held = {s.name: mass(s) for s in screws() if not s.alt and q in s.name}
    motor = sum(g for n, g in held.items() if n.startswith("motor/"))
    wires = 3 * WIRE_G * (L.U_MOTOR - P.MOTOR_D / 2 - L.U_BOLT2 - G.PLUG[0])
    return {
        "shroud": shroud,
        "boot": boot,
        "motor screws": motor,
        "arm bolts": sum(held.values()) - motor,
        "pad": boot + motor,
        "line": shroud + PLUG_G + wires,
    }


# ---- the clips -----------------------------------------------------------------------------------------------------
def clip(ends, reach: float = LIP) -> dict[str, float]:
    """One lip, by hand: the straight part of the flank above it bends as a cantilever `reach` mm outward. The round
    into the roof gives as well, so the real strain and force are lower; the flank beside the lip makes the force
    higher. `pull` is the way out over the 45 degree face with friction."""
    t = L.SHROUD_WALL
    out = {"strain": 0.0, "force": 0.0, "pull": 0.0}
    for u in ends:
        top, flat = roof(u)
        free = top - SHOULDER * (skin(u) - flat) - (L.Z_ARM - LIP_FIT - reach)
        strain = 100.0 * 1.5 * t * reach / free**2
        force = abs(ends[1] - ends[0]) * t**3 * PETG_E * reach / (4 * free**3)
        if strain > out["strain"]:
            out = {"strain": strain, "force": force, "pull": force * (1 + FRICTION) / (1 - FRICTION)}
    return out


# ---- taking it apart -----------------------------------------------------------------------------------------------
def shroud_off(q: str) -> Step:
    """The lips ride up the arm's sides, the flanks past the boot's nubs; nothing else touches."""
    rub = ((f"arm_{q}", L.T_ARM + 2.0), (f"boot_{q}", L.T_ARM + 2.0))
    return Step("shroud pulled up", off=(f"shroud_{q}",), path=((0.0, 0.0, 45.0),), snaps=rub)


def with_motor(q: str) -> tuple:
    """The motor, its half of the wires and the plug."""
    return (f"motor_{q}", f"motor_plug_{q}", *(f"motor_wire_{q}_{i}" for i in range(3)))


def motor_off(q: str) -> Step:
    return Step("motor off", undo=(f"motor/{q}",), off=with_motor(q), path=((0.0, 0.0, 45.0),), unplug=1)


def arm_out(q: str, motor: bool = True) -> Step:
    x, y = P.arm_dir(q)
    off = (f"arm_{q}", f"boot_{q}", *(with_motor(q) if motor else ()))
    return Step("arm drawn out", undo=(f"arm/in_{q}",), off=off, path=((60.0 * x, 60.0 * y, 0.0),), unplug=int(motor))


def boot_off(q: str) -> Step:
    """The heel's hooks are pulled off the arm's edges, the boot swings down about its toe and comes away. The TPU
    has to give all the way through the swing: the sleeve is drawn to touch the pad."""
    x, y = P.arm_dir(q)
    toe = ((*P.on_arm(q, L.U_MOTOR + R_PAD), L.Z_CLAMP + FIT), (-y, x, 0.0))
    way = tuple(Move((out * x, out * y, z), -BOOT_SWING, toe) for out, z in ((0.0, 0.0), (8.0, -2.0), (20.0, -45.0)))
    rub = ((f"arm_{q}", 30.0), (f"motor_{q}", 30.0))
    return Step("boot unhooked at the heel and swung off", off=(f"boot_{q}",), path=way, snaps=rub)


def tasks(q: str) -> tuple[Task, ...]:
    """The jobs on one arm, with the frame's limits."""
    nut = Step("outer arm bolt out", undo=(f"arm/out_{q}",))
    where = q.replace("_", " ")
    jobs = (
        ("motor_screws", "Motor screws re-torqued", (Step("motor screws, through the boot", undo=(f"motor/{q}",)),)),
        ("motor", "Motor swapped", (shroud_off(q), motor_off(q))),
        ("arm", "Arm swapped with its motor and boot", (nut, shroud_off(q), arm_out(q))),
        ("arm_motor", "Arm swapped, motor moved over", (nut, shroud_off(q), motor_off(q), arm_out(q, motor=False))),
        ("boot", "Boot swapped", (boot_off(q),)),
    )
    return tuple(Task(f"{name}_{q}", f"{title}, {where}", steps, LIMITS[name]) for name, title, steps in jobs)


# ---- checks --------------------------------------------------------------------------------------------------------
SCREW_KINDS = {
    "hole": "has its hole, and nothing else in its way",
    "thread": "has its thread, or its nut a seat",
    "length": "is the right length",
    "seat": "has a full seat under its head",
    "head": "has room for its head",
    "driver": "can be reached with a straight key",
}


def _join(found: dict) -> str:
    return "; ".join(f"{k}: {v}" for k, v in found.items())


def fit_rows(solids: dict) -> list[Row]:
    """Solids, clashes, prop discs and feet."""
    rows: list[Row] = []
    mine = {n: p for n, p in solids.items() if n.startswith(("shroud_", "boot_"))}
    for name, part in (("shroud", shroud_part()), ("boot", boot_part())):
        n = len(part.solids())
        rows.append((f"{name}: one valid solid", n == 1 and part.is_valid, f"{n} solid(s), {part.volume:.0f} mm3"))
    hits, pressed = {}, {}
    for a, x in mine.items():
        for b, y in fitted(solids).items():
            if b in mine and b <= a or (v := overlap(x, y)) <= EPS:
                continue
            pair = any(m.startswith(p) and n.startswith(r) for p, r in SQUEEZE for m, n in ((a, b), (b, a)))
            (pressed if pair else hits)[f"{a} in {b}"] = round(v, 2)
    rows.append(("shrouds and boots cut into nothing: carbon, gear, screws", not hits, _join(hits) or "clear"))
    ok = len(pressed) == len(P.QUADS) and all(0.5 < v <= SQUEEZE_MAX for v in pressed.values())
    rows.append(("each boot presses on its shroud, lightly", ok, _join(pressed) or "nowhere"))
    discs = {f"prop {q}": G.keepout(xy) for q, xy in L.MOTORS.items()}
    hits = {f"{a} in {b}": round(v, 2) for a, x in mine.items() for b, y in discs.items() if (v := overlap(x, y)) > EPS}
    rows.append((f"they stay {P.PROP_MARGIN:g} mm outside every prop disc", not hits, _join(hits) or "clear"))
    feet = [p.bounding_box().min.Z for n, p in mine.items() if n.startswith("boot_")]
    lowest = min(p.bounding_box().min.Z for n, p in fitted(solids).items() if not n.startswith("boot_"))
    ok = all(abs(z - L.Z_GROUND) < 0.01 for z in feet) and lowest - L.Z_GROUND >= GROUND_MIN
    text = f"feet at {min(feet):.2f} to {max(feet):.2f}, the rest {lowest - L.Z_GROUND:.1f} mm above ground"
    rows.append((f"it stands level on its boots, at least {GROUND_MIN:g} mm clear", ok, text))
    return rows


def capture_rows(solids: dict) -> list[Row]:
    held = fitted(solids)
    loose = {c.name: ", ".join(v) for c in captures() if (v := check_capture(c, held, []))}
    shaky = {c.name: ", ".join(v) for c in captures() if (v := check_rattle(c, held, [], MATERIALS))}
    n = f"{len(captures())} parts"
    return [
        ("every shroud and boot is trapped in all six directions", not loose, _join(loose) or n),
        ("none of them rattles: 0.15 mm at most", not shaky, _join(shaky) or n),
    ]


def screw_rows(solids: dict) -> list[Row]:
    """hardware.py's checks on the arms' and the motors' screws, both motor patterns, boots and shrouds on."""
    found: dict[str, dict] = {k: {} for k in (*SCREW_KINDS, *JOINT_KINDS)}
    for s in screws():
        for kind, text in check_screw(s, solids) + check_joint(s, solids, MATERIALS):
            found[kind][s.name] = text
    titles = {k: f"every arm and motor screw {v}" for k, v in SCREW_KINDS.items()}
    titles |= {k: f"arm and motor screws: {v}" for k, v in JOINT_KINDS.items()}
    return [(t, not found[k], _join(found[k]) or f"{len(screws())} screws") for k, t in titles.items()]


def clip_rows(solids: dict) -> list[Row]:
    worst = max((clip(e) for e in LIPS), key=lambda c: c["strain"])
    pull = 2 * sum(clip(e)["pull"] for e in LIPS)
    text = f"{worst['strain']:.2f} %, about {pull:.0f} N to pull a shroud off: by hand, not tested"
    rows = [(f"a shroud's lips bend its flanks by {STRAIN_MAX:g} % at most", worst["strain"] <= STRAIN_MAX, text)]
    # without its lips and with no squeeze allowed on carbon, the shroud must come straight up free
    q = P.QUADS[0]
    bare = Bench({**solids, f"shroud_{q}": turned(shroud_part(lips=False), q)}, screws())
    step = replace(shroud_off(q), snaps=((f"boot_{q}", L.T_ARM + 2.0),))
    res = bare.run(Task("lift", "lift", (step,)))
    free = "; ".join(t for _s, _k, t in res.problems) or "clear"
    return [*rows, ("on its way up a shroud rubs on nothing but its lips and the nubs", res.ok, free)]


def boot_give(q: str) -> float:
    """The most the arm overlaps a boot on its way off, drawn stiff, mm3."""
    arm, boot = C.parts()[f"arm_{q}"], placed()[f"boot_{q}"]
    toe = boot_off(q).path[0].about
    return max(overlap(boot.rotate(Axis(*toe), -a), arm) for a in range(0, int(BOOT_SWING) + 1, 4))


def service_check(solids: dict, quads=(P.QUADS[0], P.QUADS[2])) -> list[Row]:
    """The jobs on a front and a rear arm: the two sides are mirror images."""
    bench = Bench(solids, screws())
    rows = service_rows([bench.run(t) for q in quads for t in tasks(q)])
    give = boot_give(quads[0])
    text = f"{give:.0f} mm3 at the tightest; how hard that is by hand is not tested"
    return [*rows, (f"a boot gives way by {BOOT_GIVE:g} mm3 at most when it is swung off", give <= BOOT_GIVE, text)]


def checks(solids: dict | None = None) -> list[Row]:
    """Everything this module promises, on `solids` (the whole aircraft, or this module's own world)."""
    solids = world() if solids is None else solids
    m = masses()
    return [
        *fit_rows(solids),
        *capture_rows(solids),
        *screw_rows(solids),
        *clip_rows(solids),
        *service_check(solids),
        *PC.rows(prints()),
        *A.checks(m["pad"], m["line"]),
    ]
