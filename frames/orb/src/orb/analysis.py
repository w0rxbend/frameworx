"""How an arm of Orb rings, and what breaks it.

A 7 inch prop shakes the frame once per revolution. In a hover that is a band of frequencies, wider here than on other
frames because Orb hovers with and without a load, and no arm may ring in it. A beam with a rigid root promises too
much: the 3D study in studies/arm_fea.py shows how much of an arm's flex is in the plates between the four arms. So the
root here is a spring whose stiffness comes from that study. The method is the Armor Line's
(frames/griffin/src/griffin/analysis.py); the springs, the plates and the masses are ours.

  The beam    rigid as far as U_ROOT; from there to the outer bolt the arm and both plates bend as one section; from
              the outer bolt to the motor the arm bends alone.
  The spring  at U_ROOT: everything the beam does not say about the middle of the frame. One value for each end of the
              frame, for the arms in phase or one diagonal pair against the other, and for layers that may part between
              their bolts, only slip there, or do neither.
  The mode    Rayleigh's quotient on the static shape under a load at the motor; motor and prop stand high above the
              pad, so they rock as well as rise. The check uses the lowest of the twelve values, which
              belongs to layers that part.
  The joint   what the plates and the bolts take when the motor is pushed up or sideways. The bolts cross a thick arm
              between two thin plates, so they tilt and bend before they shear. The checks use the lower figure, with
              bolt heads that may tilt, and leave out the friction between the layers. Pushed sideways the arm itself
              can also go: between its two bolts it carries nearly twice the force that the motor sees, past its own
              lightening holes.
  The body    the top plate with the pack on it, the nose and the tail ring too. No beam says how: those figures are the
              study's own, from half of the whole frame, free in the air, with everything on board, and with layers that
              may part.

The laminate's constants, the bearing strength, the thrust coefficient and the masses of the electronics are
assumptions, not measurements: a tap test decides. In a fast cruise the props pass through the arms' modes, as they do
on any 7 inch frame: the flight controller's RPM filter belongs to the build."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from math import pi, sqrt

import numpy as np
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P

from orb import bolts, profiles, sizing

Row = tuple[str, bool, str]
YOUNG = 60_000.0  # MPa, woven 0/90 carbon along its fibres
G_SHEAR = 4_500.0  # MPa, in its plane
RHO = 1.55e-3  # g/mm3
RHO_ALUMINIUM = 2.7e-3
CARGO_NUTS, NUT_G = 21, 0.33  # the plain M3 nuts in the cargo plate
STRENGTH = 600.0  # MPa, in bending
SHEAR = 90.0  # MPa, in the plane of the plate, square to its fibres
SHEAR_PEAK = 1.67  # how far it peaks above its mean in the wall between two holes: from the study's plane model
BEARING = (300.0, 400.0)  # MPa on a bolt hole's wall: the range assumed for a woven plate; the lower one is checked
GRADES = {"10.9": (940.0, 1040.0)}  # MPa: yield, tensile strength
BOLT_SHEAR = 0.6  # of the tensile strength
BOLTS = {"M3": (3.0, 5.03), "M4": (4.0, 8.78)}  # diameter, stressed area of the thread
BORES = {"M3": P.D_M3, "M4": profiles.D_M4}

# --- what hangs on an arm, grams ------------------------------------------------------------------
MOTOR_G = 55.0  # a 2806.5 / 2807 with its wires
PROP_G = 9.5  # a 7 inch tri-blade
PROP_NUT_G = 2.0
BARE_TIP = MOTOR_G + PROP_G + PROP_NUT_G
MOTOR_SCREWS_G = 4.0  # its four M3 x 16
PAD_EXTRA = 2.7 + MOTOR_SCREWS_G  # and the arm guard
LINE_G = 6.0  # along the free arm: the wire clip and the wires' slack
PROP_RADIUS = 35.0  # mm, a tri-blade's radius of gyration about its shaft
PAD_RADIUS = 14.0  # mm, the guard's and the screws' about an axis across the pad

# --- the rest of the aircraft, grams: assumed -----------------------------------------------------
PACK_G = 520.0  # a 6S 3300 mAh
RATED_LOAD = 600.0  # what may hang under the belly before the hover comes nearer than a tenth to the arms' lowest mode
LOADS = {"no load": 0.0, "300 g of load": 300.0, "600 g of load": RATED_LOAD}
CARRIED = {
    "flight controller and 4-in-1 ESC": 35.0,
    "companion computer": 12.0,
    "video transmitter and antenna": 30.0,
    "FPV camera": 10.0,
    "GPS module": 10.0,
    "receiver": 2.0,
    "capacitor": 8.0,
    "XT60 and lead": 25.0,
}
ABOARD = [  # the whole aircraft but its arms' ends, the pack and the load, for the study's half model: what, the carbon
    # that carries it, from Y to Y, as far out as X, grams (prints and screws included)
    ("FPV camera in its mount", "standoff_front", (50.0, 62.0), 40.0, 15.0),
    ("video transmitter", "plate_mid", (22.0, 51.0), 20.0, 32.0),
    ("capacitor in its saddle", "plate_mid", (27.0, 61.0), 40.0, 10.5),
    ("flight controller, ESC and stack bolts", "puck", (-25.0, 25.0), 25.0, 50.0),
    ("shell", "plate_mid", (-76.0, 76.0), 80.0, 39.0),
    ("companion computer on its tray", "plate_mid", (-62.0, -40.0), 34.0, 18.0),
    ("legs and the arm bolts", "plate_bottom", (-76.0, 76.0), 80.0, 73.0),
    ("cargo plate with its nuts and keeper", "plate_bottom", (-30.0, 30.0), 30.0, 49.0),
    ("perch with GPS, receiver, XT60 and lead", "plate_top", (-75.0, -58.0), 40.0, 53.0),
    ("the standoffs' screws", "plate_top", (-75.0, 62.0), 50.0, 10.0),
]
PAD_G = 14.0  # under the pack
PACK_AT = ("plate_top", (-64.0, 68.0), 23.0)  # it weighs on the top plate there, and stiffens nothing
LOAD_AT = ("plate_bottom", (-30.0, 30.0), 30.0)  # the load, through the cargo plate's four bolts

# --- the hover ------------------------------------------------------------------------------------
THRUST_COEFFICIENT = (0.12, 0.15)  # of a 7 inch tri-blade, static
AIR = 1.225  # kg/m3
BLOCKED = 0.10  # no mode within a tenth of the hover band
SIDE_MIN = 2_000.0  # N, sideways at the motor
UP_MIN = 400.0  # N, up at the motor

# --- the root -------------------------------------------------------------------------------------
U_ROOT = 42.0  # where the spring sits. The springs below belong to this station and to the beam above it
ENDS, MOTIONS, HOLDS = ("front", "rear"), ("in_phase", "opposed"), ("parted", "slip", "bonded")
CASES = [(e, m, h) for e in ENDS for m in MOTIONS for h in HOLDS]
ROOT = dict(  # N m/rad, by fit_mode
    zip(
        CASES,
        (3058.2, 3305.2, 3883.0, 2705.3, 2912.8, 3362.3, 3034.2, 3279.2, 3867.5, 2701.7, 2912.8, 3371.2),
        strict=True,
    )
)
TWIST_ROOT = 231.7  # N m/rad about the arm's axis, from the lowest twist in the study
WHOLE = {
    "next": 206.8
}  # Hz: the lowest mode of the whole frame in the study's half model, layers free to part, loaded or not
PULL = 4.84  # N along a plate over the arm for 1 N up at the motor, the most in the study


def tip() -> float:
    """Grams on the pad."""
    return BARE_TIP + PAD_EXTRA


def tip_turn() -> float:
    """g mm2 about an axis in the middle of the pad: motor and prop, which stand above it, the guard and the screws."""
    r, h, half = E.MOTOR_D / 2, E.MOTOR_H, P.T_ARM / 2
    motor = (3 * r**2 + h**2) / 12 + (half + h / 2) ** 2
    prop = sum(P.PROP_Z) / 2 - (P.Z_ARM + half)
    return MOTOR_G * motor + (PROP_G + PROP_NUT_G) * prop**2 + PROP_G * PROP_RADIUS**2 / 2 + PAD_EXTRA * PAD_RADIUS**2


# --- the beam -------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _pad() -> tuple[float, float]:
    """(station where the arm turns into the motor pad, grams of its carbon from there on)."""
    u = P.ARM_NECK_U
    arm = F.SHEETS["arm"]().solid() & E.box(u, -60.0, -1.0, u + 90.0, 60.0, P.T_ARM + 1.0)
    return u, arm.volume * RHO


@lru_cache(maxsize=1)
def _along(n: int = 1200):
    u = np.linspace(U_ROOT, P.ARM_LEN, n)
    b = np.array([2 * P.arm_half_width(x) for x in u])
    held = u <= P.ARM_BOLT_U[1]
    return u, u[1] - u[0], b, np.where(held, P.T_BOTTOM + P.T_ARM + P.T_MID, P.T_ARM), held


def k_up(root: float = float("inf")) -> float:
    """N/mm at the motor, on a root spring of `root` N m/rad."""
    u, du, b, depth, _held = _along()
    beam = float(np.trapezoid((P.ARM_LEN - u) ** 2 / (YOUNG * b * depth**3 / 12), dx=du))
    return 1 / (beam + (P.ARM_LEN - U_ROOT) ** 2 / (root * 1000.0))


def mode(root: float = float("inf")) -> float:
    """Hz: the loaded arm on its root spring."""
    u, du, b, depth, held = _along()
    arm = P.ARM_LEN - u
    bend = arm / (YOUNG * b * depth**3 / 12)
    slope = np.concatenate(([0.0], np.cumsum((bend[:-1] + bend[1:]) / 2) * du)) + (P.ARM_LEN - U_ROOT) / (root * 1e3)
    lift = np.concatenate(([0.0], np.cumsum((slope[:-1] + slope[1:]) / 2) * du))
    k, rock, lift = 1 / lift[-1], slope[-1] / lift[-1], lift / lift[-1]
    from_pad, pad_g = _pad()
    free = ~held & (u < from_pad)
    mu = RHO * b * depth * (u < from_pad) + LINE_G * free / (free.sum() * du)
    moving = tip() + pad_g + tip_turn() * rock**2 + float(np.trapezoid(mu * lift**2, dx=du))
    return sqrt(k * 1000 / (moving / 1000)) / (2 * pi)


def fit_mode(hz: float) -> float:
    """The root spring that puts the mode at `hz`: how ROOT comes from the study."""
    low, high = 10.0, 1e6
    for _ in range(60):
        root = sqrt(low * high)
        low, high = (root, high) if mode(root) < hz else (low, root)
    return sqrt(low * high)


def k_twist() -> float:
    """N m/rad: one arm twisted at the motor, held at the outer bolt."""
    _u, du, b, _depth, held = _along()
    thin, wide = np.minimum(b, P.T_ARM), np.maximum(b, P.T_ARM)
    j = wide * thin**3 / 3 * (1 - 0.63 * thin / wide)
    return float(1e-3 / np.trapezoid(1 / (G_SHEAR * j[~held]), dx=du))


def twist(root: float | None = None) -> float:
    """Hz: one arm twisting about its own axis on a root that twists too."""
    k = 1 / (1 / k_twist() + 1 / (TWIST_ROOT if root is None else root))
    return sqrt(k / (tip_turn() * 1e-9)) / (2 * pi)


def fit_twist(hz: float) -> float:
    k = (2 * pi * hz) ** 2 * tip_turn() * 1e-9
    return 1 / (1 / k - 1 / k_twist())


def modes() -> dict[tuple[str, str, str], float]:
    return {case: mode(root) for case, root in ROOT.items()}


def study_inputs() -> dict:
    """What the 3D study is made from. It is written beside the results, and a test compares it with today's frame."""
    out = {}
    for name, make in F.SHEETS.items():
        sheet = make()
        turning = sheet.solid().matrix_of_inertia  # moves with every hole and edge, unlike the area alone
        out[name] = {
            "thickness_mm": sheet.thickness,
            "weave_deg": sizing.WEAVE[name],
            "area_mm2": round(sheet.face().area, 1),
            "turning_cm5": [round(turning[i][i] / 1e5, 1) for i in (0, 1)],
        }
    out["bolts_u_mm"] = list(P.ARM_BOLT_U)
    out["motor_u_mm"] = round(P.ARM_LEN, 2)
    out["load"] = {"tip_g": tip(), "line_g": LINE_G, "turn_g_mm2": round(tip_turn())}
    out["aboard"] = aboard()
    return out


def aboard(pack: float = 0.0, load: float = 0.0) -> list:
    """ABOARD with a pack and a load of these masses, as the study wants it."""
    out = [[what, layer, list(y), x, g] for what, layer, y, x, g in ABOARD]
    for what, (layer, y, x), grams in (("pack on its pad", PACK_AT, pack and pack + PAD_G), ("load", LOAD_AT, load)):
        if grams:
            out.append([what, layer, list(y), x, grams])
    return out


# --- the hover band -------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def frame_mass() -> dict[str, float]:
    """Grams of the frame as it flies: carbon, standoffs, printed parts by their solid volume, and every screw, nut,
    washer and sleeve but the motors'."""
    from stinger import accessories as A
    from stinger import checks as C
    from stinger import fastening
    from stinger import hardware as H
    from stinger.export import density

    ms = C.mass()
    posts = sum(v for k, v in ms.items() if k.startswith("standoff"))
    prints = sum(p.volume * density(a.material) for a in A.assembly() for p in (a.part, *a.instances))
    screws = sum(H.mass(s) for s in fastening.screws() if not s.name.startswith("motor"))
    for name, ring in fastening.bush_solids(fastening.joints()).items():
        screws += ring.volume * (H.STEEL if "washer" in name else RHO_ALUMINIUM)
    screws += CARGO_NUTS * NUT_G
    return {"carbon": sum(ms.values()) - posts, "standoffs": posts, "prints": prints, "screws": screws}


def empty() -> float:
    """Grams of the whole aircraft with its pack and without a load."""
    rest = sum(frame_mass().values()) + sum(CARRIED.values()) + len(P.MOTORS) * (BARE_TIP + MOTOR_SCREWS_G)
    return rest + PACK_G


def all_up() -> dict[str, float]:
    """Grams of the whole aircraft with each load."""
    return {name: empty() + load for name, load in LOADS.items()}


def hover(mass_g: float, ct: float) -> float:
    """Revolutions per second of a prop that carries a quarter of the aircraft."""
    thrust = mass_g / 1000 * 9.81 / len(P.MOTORS)
    return sqrt(thrust / (ct * AIR * (P.PROP_D / 1000) ** 4))


def hover_band(load: float = RATED_LOAD) -> tuple[float, float]:
    """Hz: from no load on the better prop to `load` grams on the worse one."""
    return hover(empty(), max(THRUST_COEFFICIENT)), hover(empty() + load, min(THRUST_COEFFICIENT))


def lowest_mode() -> float:
    """Hz: of everything that is found on the frame, in the beam and in the study."""
    return min(*modes().values(), twist(), WHOLE["next"])


def clear_load(hz: float) -> float:
    """Grams that may hang under the belly before the hover comes within a tenth of a mode at `hz`."""
    one = hover(1000.0, min(THRUST_COEFFICIENT))  # the speed goes with the root of the mass
    return 1000.0 * (hz / (1 + BLOCKED) / one) ** 2 - empty()


# --- the joint ------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Joint:
    """What holds an arm in the middle of the frame: two plates, the arm between them, two bolts."""

    plates: tuple[float, float]  # mm, below and above the arm
    arm: float
    width: float  # of the arm there, and of the strips of the plates that are counted
    bolts: tuple[tuple[float, str], ...]  # station and size, from the inside out
    alone: tuple[tuple[str, float, float], ...]  # where the plates carry without the arm: name, station, hole
    u_motor: float
    windows: tuple[tuple[float, float, float], ...] = ()  # through the arm between the bolts: from, to, width
    wide: Callable[[float], float] | None = None  # the arm's width at a station, where it is not `width`


def joint() -> Joint:
    (u0, u1), (at, d) = P.ARM_BOLT_U, profiles.ROOT_HOLES
    alone = (("stack bolts", 0.0, P.D_M3), ("cargo bolts", sizing.CARGO_U, P.D_M3), ("arm's end", sizing.ROOT_U, 0.0))
    return Joint(
        (P.T_BOTTOM, P.T_MID),
        P.T_ARM,
        sizing.ROOT_W,
        ((u0, "M3"), (u1, "M4")),
        alone,
        P.ARM_LEN,
        tuple((u, u, d) for u in at),
        lambda u: 2 * P.arm_half_width(u),
    )


def former_joint() -> Joint:
    """The joint of the frame before this one, for comparison: 8 mm arms between 2 and 1.5 mm plates on three M3."""
    first = (("stack bolts", 0.0, P.D_M3),)
    arm = ((27.0, 52.0, 8.0),), lambda u: 11.0 + 9.0 * (u + 45.0) / 132.0
    return Joint((2.0, 1.5), 8.0, 16.0, ((16.0, "M3"), (67.0, "M3"), (79.0, "M3")), first, 155.43, *arm)


def _reach(a: float, b: float, c: float) -> float:
    """The positive root of a x^2 + b x = c."""
    return (sqrt(b * b + 4 * a * c) - b) / (2 * a)


def bolt(size: str, side: bool, clamped: bool, bearing: float, t: float, arm: float) -> tuple[float, str]:
    """(N that one bolt passes into one plate `t` thick, what gives way first), with every material at its limit.
    `side`: both plates pull the same way. Otherwise they pull opposite ways, as when the arm bends up, and the bolt
    can also tilt as a whole. `clamped`: a tightened head and nut hold the bolt's ends square until they bend."""
    d, area = BOLTS[size]
    stretch, breaks = GRADES[bolts.GRADE]
    a, wall = arm / 2, d * bearing  # N for each mm of depth
    bends = stretch * sqrt(4 * area / pi) ** 3 / 6 / wall  # the bolt's own bending strength, over that
    end = bends if clamped else 0.0
    deep = {  # mm of a plate's wall that work, by the way the joint gives
        "the hole's wall": min(t, a),
        "the bolt bends once": _reach(0.75, t / 2, t**2 / 4 + bends + end),
        "the bolt bends twice": sqrt(2 * bends),
        "the bolt shears": BOLT_SHEAR * breaks * area / wall,
    }
    if not side:
        deep["the bolt tilts"] = _reach(0.25, a + t / 2, a**2 / 2 + t**2 / 4 + end)
        deep["the bolt tilts and bends in the plate"] = _reach(0.5, a, a**2 / 2 + bends)
    first = min(deep, key=deep.get)
    return deep[first] * wall, first


def up_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> tuple[float, str]:
    """(N upwards at the motor that use up the weakest section of the joint, which one). Inboard of the arm's end the
    two plates carry everything: they bend, and one is pulled while the other is pushed. That pull comes in through
    the arm bolts, and each passes no more than it can into the thinner plate. Only strips as wide as the arm count."""
    j = held or joint()
    apart = j.arm + sum(j.plates) / 2
    passes = [(u, bolt(size, False, clamped, bearing, min(j.plates), j.arm)[0]) for u, size in j.bolts]

    def plates(u: float, width: float, own: bool = False) -> float:
        pull = sum(n for at, n in passes if at > u or own and at == u)
        bend = sum((STRENGTH - pull / (width * t)) * width * t**2 / 6 for t in j.plates)
        return pull * apart + bend

    def arm(width: float) -> float:
        return STRENGTH * width * j.arm**2 / 6

    w, (u0, s0), (u1, s1) = j.width, j.bolts[0], j.bolts[-1]
    out = {f"the plates at the {n}": plates(u, w - hole, True) / (j.u_motor - u) for n, u, hole in j.alone}
    out["arm and plates at the inner bolt"] = (arm(w - BORES[s0]) + plates(u0, w - BORES[s0])) / (j.u_motor - u0)
    if j.windows:
        a, _b, d = j.windows[0]
        out["the bare arm at its first window"] = arm(w - d) / (j.u_motor - a)
    out["the bare arm at the outer bolt"] = arm(w - BORES[s1]) / (j.u_motor - u1)
    first = min(out, key=out.get)
    return out[first], first


def side_arm(held: Joint | None = None) -> dict[str, float]:
    """N sideways at the motor that use up the arm itself between and at its bolts, by the place where it goes. Between
    the bolts the arm carries `v` newtons across for each one at the motor. At a window the two rails beside it bend
    like the legs of a table on top of what the arm's own bending puts into them; between two windows the wall is
    sheared along the arm. The study's plane model of the arm agrees with these sums (studies/arm_fea.json)."""
    j = held or joint()
    (u0, _s0), (u1, s1), t, wide = j.bolts[0], j.bolts[-1], j.arm, j.wide or (lambda _u: j.width)
    v, out = (j.u_motor - u1) / (u1 - u0), {}
    rails = []
    for a, b, d in j.windows:
        for u in (a, b):
            rail, apart = (wide(u) - d) / 2, (wide(u) + d) / 2
            pulled = v * (u - u0) / (apart * rail * t)
            bent = v / 2 * ((b - a) / 2 + d / 2) / (t * rail**2 / 6)
            rails.append(STRENGTH / (pulled + bent))
    if rails:
        out["the arm's rails beside a window"] = min(rails)
    walls = []
    for (a, b, d), (a2, b2, d2) in zip(j.windows, j.windows[1:], strict=False):
        wall, pitch = (a2 - d2 / 2) - (b + d / 2), (a2 + b2 - a - b) / 2
        along = v * pitch / ((wide(b) + d) / 2)
        walls.append(SHEAR / (SHEAR_PEAK * along / (wall * t)))
    if walls:
        out["the arm's walls between two windows"] = min(walls)
    w, hole = wide(u1), BORES[s1]
    out["the arm at the outer bolt"] = STRENGTH * t * (w**3 - hole**3) / 12 / (w / 2) / (j.u_motor - u1)
    return out


def side_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> tuple[float, str]:
    """(N sideways at the motor at which the arm turns about one of its bolts while the others give way, or the arm
    itself breaks between them, which)."""
    j = held or joint()
    out = side_arm(j)
    passes = [(u, size, [bolt(size, True, clamped, bearing, t, j.arm) for t in j.plates]) for u, size in j.bolts]
    for pivot, _s in j.bolts:
        moment = sum(abs(u - pivot) * sum(n for n, _f in found) for u, _size, found in passes)
        far, size, found = max(passes, key=lambda p: abs(p[0] - pivot))
        out[f"{size} at {far:g} mm, {found[0][1]}"] = moment / (j.u_motor - pivot)
    first = min(out, key=out.get)
    return out[first], first


def outer_bolt_gives(bearing: float = BEARING[0], clamped: bool = False) -> float:
    """N upwards at the motor at which the outer bolt passes all it can and its holes start to give, by the study's
    stresses. The joint still carries more after that, up to up_joint."""
    j = joint()
    return bolt(j.bolts[-1][1], False, clamped, bearing, min(j.plates), j.arm)[0] / PULL


# --- checks and tables ----------------------------------------------------------------------------
def mode_row(hz: float, name: str, below: bool = False) -> Row:
    """Above the hover band by a tenth of its top, or with `below` under it by a tenth of its foot."""
    lo, hi = hover_band()
    grams = all_up().values()
    clear, off = (hz <= lo * (1 - BLOCKED), hz / lo - 1) if below else (hz >= hi * (1 + BLOCKED), hz / hi - 1)
    return (
        f"{name} is {100 * BLOCKED:.0f} % {'below' if below else 'above'} the hover band",
        clear,
        f"{hz:.0f} Hz; hover {lo:.0f}-{hi:.0f} Hz with {min(grams):.0f} to {max(grams):.0f} g, "
        f"{100 * off:+.0f} % from its {'foot' if below else 'top'}",
    )


def checks() -> list[Row]:
    found = modes()
    lowest = min(found, key=found.get)
    (up, first_up), (side, first_side) = up_joint(), side_joint()
    return [
        mode_row(found[lowest], f"the lowest arm mode on its supported root ({' '.join(lowest).replace('_', ' ')})"),
        mode_row(twist(), "an arm's twist"),
        mode_row(WHOLE["next"], "the lowest mode of the whole frame, loaded or not, by the 3D study,"),
        (
            f"an arm's joint takes {UP_MIN:g} N up at the motor, its bolts free to tilt",
            up >= UP_MIN,
            f"{up:.0f} N, first to go: {first_up}; {up_joint(clamped=True)[0]:.0f} N with clamped heads",
        ),
        (
            f"an arm's joint takes {SIDE_MIN:g} N sideways, its bolts free to tilt",
            side >= SIDE_MIN,
            f"{side:.0f} N, first to go: {first_side}; {side_joint(clamped=True)[0]:.0f} N with clamped heads",
        ),
    ]


def _joints(held: Joint | None = None) -> dict:
    return {
        what: {f"{b:g} MPa": [round(force(b, c, held)[0]) for c in (False, True)] for b in BEARING}
        for what, force in (("up_n", up_joint), ("side_n", side_joint))
    }


def data() -> dict:
    lo, hi = hover_band()
    return {
        "model": "beam on a root spring fitted to studies/arm_fea.json; first mode by Rayleigh's quotient",
        "tip_g": tip(),
        "line_g": LINE_G,
        "tip_turn_g_mm2": round(tip_turn()),
        "frame_g": {k: round(v, 1) for k, v in frame_mass().items()},
        "all_up_g": {k: round(v) for k, v in all_up().items()},
        "hover_hz": [round(lo, 1), round(hi, 1)],
        "modes_hz": {"/".join(k): round(v, 1) for k, v in modes().items()},
        "k_up_n_mm": {"/".join(k): round(k_up(v), 1) for k, v in ROOT.items()},
        "root_nm_rad": {"/".join(k): v for k, v in ROOT.items()},
        "twist_hz": round(twist(), 1),
        "whole_frame_hz": WHOLE,
        "side_arm_n": {k: round(v) for k, v in side_arm().items()},
        "rigid_root": {"mode_hz": round(mode(), 1), "k_up_n_mm": round(k_up(), 1), "note": "not reached in the frame"},
        "arm_bolts_class": bolts.GRADE,
        "joint": "N at the motor for each bearing strength: [bolts free to tilt, heads clamped]",
        **_joints(),
        "outer_bolt_gives_up_n": {
            f"{b:g} MPa": [round(outer_bolt_gives(b, c)) for c in (False, True)] for b in BEARING
        },
        "former_frame": {
            **_joints(former_joint()),
            "side_arm_n": {k: round(v) for k, v in side_arm(former_joint()).items()},
            "note": "three M3 bolts an arm, two of them near its outer end; its modes are in the study",
        },
        "rated_load_g": RATED_LOAD,
        "load_the_modes_allow_g": round(clear_load(lowest_mode())),
        "checks": [{"name": n, "passed": ok, "detail": d} for n, ok, d in checks()],
    }


def table() -> str:
    rigid, found = k_up(), modes()
    out = [
        f"{'end':6s} {'arms':9s} {'layers':7s} {'root N m/rad':>13s} {'k up N/mm':>10s} {'in root':>8s} {'mode Hz':>8s}"
    ]
    for (end, motion, hold), root in ROOT.items():
        k = k_up(root)
        out.append(
            f"{end:6s} {motion.replace('_', ' '):9s} {hold:7s} {root:13.0f} {k:10.1f} {100 * (1 - k / rigid):6.0f} %"
            f" {found[end, motion, hold]:8.0f}"
        )
    out.append(f"a rigid root would give {rigid:.0f} N/mm and {mode():.0f} Hz: no frame reaches that")
    old = former_joint()
    out.append(
        f"the frame before took {up_joint(held=old)[0]:.0f} N up and {side_joint(held=old)[0]:.0f} N sideways at the"
        f" motor; now the outer bolt's holes start to give at {outer_bolt_gives():.0f} N up"
    )
    out.append(f"up to {clear_load(lowest_mode()):.0f} g of load keep a hover a tenth below the lowest of all modes")
    return "\n".join(out + [f"{'PASS' if ok else 'FAIL'}  {n}: {d}" for n, ok, d in checks()])
