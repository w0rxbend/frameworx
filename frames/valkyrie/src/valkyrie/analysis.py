"""How an Armor Line arm rings, and what breaks it.

A 7" prop shakes the frame once per revolution. In a hover that is a fixed band of frequencies, and no arm may
ring in it. A beam with a rigid root promises too much: the 3D study in the frame's own studies/arm_fea.py shows
that about half of an arm's flex, and more when the layers slip, is in that root: in the plates between the four
arms. So the root here is a spring, and its stiffness comes from that study. It belongs to one frame, with its own
plates and its own angles between the arms: the numbers are in layout.py. Shared, but for them.

  The beam    rigid as far as U_ROOT; from there to the outer bolt the arm and both plates bend as one bolted
              section; from the outer bolt to the motor the arm bends alone.
  The spring  at U_ROOT: everything the beam does not say about the middle of the frame. Four values: the arms in
              phase or one diagonal pair against the other, the layers slipping between their bolts or not.
  The mode    Rayleigh's quotient on the static shape under a load at the motor. The motor and the prop stand high
              above the pad, so they rock as well as rise when the arm bends: both are counted.
  The joint   what the plates and the bolts take when the motor is pushed up or sideways. It gives way long before
              the bare arm does. The bolts cross a thick arm between two thinner plates, so they tilt and bend before
              they shear. How well a tightened head keeps its end from tilting is not known: both ends are given, free
              and clamped, and the gates use the lower one. The two plates need not be equally thick.

The arms do not all move together in the lowest mode: one diagonal pair goes up while the other goes down, and
the plates twist between them. The gate uses that mode with slipping layers, the lowest of the four figures.

What decides in a real frame is a tap test. The laminate's constants, the thrust coefficient, the masses of the
electronics and the bearing strength below are assumptions, not measurements. In a fast cruise the props pass
through the arms' modes, as they do on any 7" frame of this mass: the flight controller's RPM filter belongs to
the build."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache
from math import pi, sqrt

import numpy as np

from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .hardware import GRADES

Row = tuple[str, bool, str]
E = 60_000.0  # MPa, woven 0/90 carbon along its fibres
G_SHEAR = 4_500.0  # MPa, in its plane
STRENGTH = 600.0  # MPa, in bending
BEARING = (300.0, 400.0)  # MPa on a bolt hole's wall: the range assumed for a woven plate, the lower one gates
ARM_GRADE = "10.9"  # the strength class of the two arm bolts: arm_module.py orders what is counted here
BOLT_SHEAR = 0.6  # of the tensile strength
BOLTS = {"M3": (3.0, 5.03), "M4": (4.0, 8.78)}  # diameter, stressed area of the thread, which runs up to the head
BORES = {"M3": C.D_M3, "M4": C.D_M4}

# ---- what hangs on an arm, grams ---------------------------------------------------------------------------------
MOTOR_G = 55.0  # a 2807 / 2806.5 with its wires
PROP_G = 9.5  # a 7" tri-blade
PROP_NUT_G = 2.0
BARE_TIP = MOTOR_G + PROP_G + PROP_NUT_G
PROP_R = 35.0  # mm, a tri-blade's radius of gyration about its shaft
PAD_R = 14.0  # mm, the same for the boot and the motor's screws about an axis across the pad
TIP_EXTRA_MAX = 10.5  # the most a pad may carry besides them: the boot and the motor's screws
LINE_MAX = 13.0  # the most along the arm: the shroud, the wires, the motor plug

# ---- the hover ------------------------------------------------------------------------------------------------------
THRUST_COEFFICIENT = (0.12, 0.15)  # of a 7" tri-blade, static
AIR = 1.225  # kg/m3
BLOCKED = 0.10  # no mode within a tenth of the hover band
MODE_MIN = 175.0  # Hz, and never below this, however light the aircraft
TWIST_MIN = 250.0  # Hz, one arm twisting about its own axis
SIDE_MIN = 2_000.0  # N, sideways at the motor, with bolts whose heads may tilt
UP_MIN = 600.0  # N, up at the motor, the same way: more than 45 times the weight of the whole aircraft on one arm

# ---- the root ---------------------------------------------------------------------------------------------------
U_ROOT = 48.0  # where the spring sits. The springs below belong to this station and to the beam above
MOTIONS = ("in_phase", "opposed")
HOLDS = ("slip", "bonded")
ROOT = dict(zip(((m, h) for m in MOTIONS for h in HOLDS), L.ARM_ROOT, strict=True))  # N m/rad, by fit_mode
TWIST_ROOT = L.ARM_TWIST_ROOT  # N m/rad about the arm's axis, by fit_twist from the same study
PULL = L.ARM_PULL  # N along each plate at the outer bolt for 1 N up at the motor, from the same study


@dataclass(frozen=True)
class Joint:
    """What holds an arm in the middle of a frame, along the arm: two plates, the arm between them, a row of bolts."""

    plates: tuple[float, float]  # mm, below and above the arm
    arm: float  # mm thick
    width: float  # of the arm there, and of the strips of the plates that are counted
    bolts: tuple[tuple[float, str], ...]  # station and size, from the inside out
    alone: tuple[tuple[str, float, float], ...]  # where the plates carry without the arm: name, station, hole
    u_motor: float
    slot: tuple[float, float] | None = None  # the arm's own slot: the station of its inner end, and its width

    def names(self) -> list[str]:
        """The bolts in words, from the inside out."""
        n = len(self.bolts)
        return ["inner bolt", "outer bolt"] if n == 2 else [f"{size} bolt at {u:.0f} mm" for u, size in self.bolts]


def joint() -> Joint:
    """The line's own."""
    w = C.WEIGHT_SLOT
    return Joint(
        (L.T_BOTTOM, L.T_CLAMP),
        L.T_ARM,
        C.W_CLAMP,
        ((L.U_BOLT, "M3"), (L.U_BOLT2, "M4")),
        (("stack bolts", L.STACK / sqrt(2), C.D_M3), ("core's end", C.U_ROOT, 0.0)),
        L.U_MOTOR,
        (w[0] - w[2] / 2, w[2]),
    )


@dataclass(frozen=True)
class Shape:
    """What the beam needs to know of an arm. The defaults are the line's own."""

    width: Callable[[float], float] = C.arm_width
    t: float = L.T_ARM
    plates: float = L.T_BOTTOM + L.T_CLAMP  # bolted to the arm as far as u_bolt
    u_bolt: float = L.U_BOLT2
    d_bolt: float = C.D_M4
    u_motor: float = L.U_MOTOR
    u_pad: float = C.U_PAD
    pad_g: float = field(default_factory=lambda: pad_mass())


@lru_cache(maxsize=1)
def pad_mass() -> float:
    """The arm's own carbon round the motor, outboard of its taper."""
    u = L.U_MOTOR - C.U_PAD
    return (C.arm_outline() & C.rect(u, -60.0, u + 80.0, 60.0)).area * L.T_ARM * C.RHO


def _along(shape: Shape, n: int = 1200):
    u = np.linspace(U_ROOT, shape.u_motor, n)
    b = np.array([shape.width(x) for x in u])
    eared = u <= shape.u_bolt
    depth = np.where(eared, shape.t + shape.plates, shape.t)
    return u, u[1] - u[0], b, depth, eared


def k_beam(shape: Shape | None = None, side: bool = False) -> float:
    """N/mm at the motor with a rigid root."""
    shape = shape or Shape()
    u, du, b, depth, _eared = _along(shape)
    inertia = depth * b**3 / 12 if side else b * depth**3 / 12
    return float(1 / np.trapezoid((shape.u_motor - u) ** 2 / (E * inertia), dx=du))


def k_up(root: float, shape: Shape | None = None) -> float:
    """N/mm at the motor on a root spring of `root` N m/rad."""
    shape = shape or Shape()
    return 1 / (1 / k_beam(shape) + (shape.u_motor - U_ROOT) ** 2 / (root * 1000.0))


def fit_root(k: float, shape: Shape | None = None) -> float:
    """The root spring that gives `k` N/mm at the motor."""
    shape = shape or Shape()
    return (shape.u_motor - U_ROOT) ** 2 / (1 / k - 1 / k_beam(shape)) / 1000.0


def fit_mode(hz: float, tip: float, line: float, shape: Shape | None = None, turn: float | None = None) -> float:
    """The root spring that puts the arm's mode at `hz` under these loads: how ROOT comes from the study. The quotient
    on a static shape reads a little high, and fitting it to the study's frequency takes that out again."""
    low, high = 100.0, 1e6
    for _ in range(60):
        root = sqrt(low * high)
        low, high = (root, high) if mode(root, tip, line, shape, turn) < hz else (low, root)
    return sqrt(low * high)


def tip_turn(extra: float) -> float:
    """g mm2 about an axis in the middle of the pad, along the arm or across it: the motor and the prop, which stand
    above it, and `extra` grams of boot and screws round it."""
    pad = L.Z_ARM + L.T_ARM / 2
    motor = (3 * (P.MOTOR_D / 2) ** 2 + P.MOTOR_H**2) / 12 + (L.Z_CLAMP + P.MOTOR_H / 2 - pad) ** 2
    high = (G.prop_plane() - pad) ** 2
    return MOTOR_G * motor + (PROP_G + PROP_NUT_G) * high + PROP_G * PROP_R**2 / 2 + extra * PAD_R**2


def mode(root: float, tip: float, line: float, shape: Shape | None = None, turn: float | None = None) -> float:
    """Hz: the arm on its root spring with `tip` grams on the pad and `line` grams spread between the outer bolt
    and the pad. The arm's and the plates' own carbon is counted where it is. `turn` is what the load on the pad
    puts against rocking, g mm2: tip_turn, unless a study left it out."""
    shape = shape or Shape()
    turn = tip_turn(tip - BARE_TIP) if turn is None else turn
    u, du, b, depth, eared = _along(shape)
    arm = shape.u_motor - u
    bend = arm / (E * b * depth**3 / 12)
    slope = np.concatenate(([0.0], np.cumsum((bend[:-1] + bend[1:]) / 2) * du))
    slope = slope + (shape.u_motor - U_ROOT) / (root * 1000.0)
    lift = np.concatenate(([0.0], np.cumsum((slope[:-1] + slope[1:]) / 2) * du))
    k = 1 / lift[-1]
    rock = slope[-1] / lift[-1]
    lift = lift / lift[-1]
    on_pad = u > shape.u_motor - shape.u_pad
    free = ~eared & ~on_pad
    mu = C.RHO * b * depth * ~on_pad + line * free / (free.sum() * du)
    moving = tip + shape.pad_g + turn * rock**2 + float(np.trapezoid(mu * lift**2, dx=du))
    return sqrt(k * 1000 / (moving / 1000)) / (2 * pi)


def k_twist(shape: Shape | None = None) -> float:
    """N m/rad: one arm twisted at the motor, rigid at the outer bolt."""
    shape = shape or Shape()
    _u, du, b, _depth, eared = _along(shape)
    j = b * shape.t**3 / 3 * (1 - 0.63 * shape.t / b)
    return float(1e-3 / np.trapezoid(1 / (G_SHEAR * j[~eared]), dx=du))


def _ring(k: float, extra: float) -> float:
    return sqrt(k / (tip_turn(extra) * 1e-9)) / (2 * pi)


def twist(extra: float, shape: Shape | None = None, root: float | None = None) -> float:
    """Hz: one arm twisting about its axis on a root that twists too, with the motor, the prop and `extra` grams of
    boot and screws as the inertia."""
    root = TWIST_ROOT if root is None else root
    return _ring(1 / (1 / k_twist(shape) + 1 / root), extra)


def fit_twist(hz: float, extra: float, shape: Shape | None = None) -> float:
    """The root's stiffness in twist that puts the mode at `hz`: how TWIST_ROOT comes from the study."""
    k = (2 * pi * hz) ** 2 * tip_turn(extra) * 1e-9
    return 1 / (1 / k - 1 / k_twist(shape))


def modes(extra: float = TIP_EXTRA_MAX, line: float = LINE_MAX, shape: Shape | None = None, root=None) -> dict:
    """{(motion, hold): Hz}. Without arguments: the arm loaded to its limits."""
    return {k: mode(v, BARE_TIP + extra, line, shape) for k, v in (ROOT if root is None else root).items()}


def study_inputs() -> dict:
    """What the 3D study is made from: the plates as they are cut and laid, the bolts, the posts and the loads. The
    study writes it beside its results, and a test compares it with the frame of today."""
    out = {}
    for name in ("arm", "floor", "clamp", "core", "deck"):
        p = C.PLATES[name]()
        turning = p.solid().matrix_of_inertia  # moves with every hole and edge, unlike the area alone
        out[name] = {
            "z_mm": [p.z, p.z + p.thickness],
            "weave_deg": round(p.weave, 2),
            "area_mm2": round(p.cut_face.area, 1),
            "turning_cm5": [round(turning[i][i] / 1e5, 1) for i in (0, 1)],
        }
    post = C.posts()[0]
    out["bolts_u_mm"] = [round(L.STACK / 2 * sqrt(2), 2), L.U_BOLT, L.U_BOLT2]
    out["motor_u_mm"] = L.U_MOTOR
    out["post"] = [post.size, post.length]
    out["pad_g"], out["line_g"] = BARE_TIP + TIP_EXTRA_MAX, LINE_MAX
    out["turn_g_mm2"] = round(tip_turn(TIP_EXTRA_MAX))
    return out


# ---- the hover band -----------------------------------------------------------------------------------------------
def all_up(frame_g: float, pack: str) -> float:
    """Grams of the whole aircraft with this pack, by the same assumed masses as aircraft.balance."""
    return frame_g + G.PACKS[pack].mass_g + len(P.QUADS) * BARE_TIP + G.carried(pack)


def hover(mass_g: float, ct: float) -> float:
    """Revolutions per second of a prop that carries a quarter of the aircraft."""
    thrust = mass_g / 1000 * 9.81 / len(P.QUADS)
    return sqrt(thrust / (ct * AIR * (P.PROP_D / 1000) ** 4))


def hover_band(frame_g: float = L.FRAME_LIMIT) -> tuple[float, float]:
    """Hz, once per revolution: from the lightest pack on the better prop to the heaviest on the worse one."""
    loads = [all_up(frame_g, name) for name in G.PACKS]
    return hover(min(loads), max(THRUST_COEFFICIENT)), hover(max(loads), min(THRUST_COEFFICIENT))


# ---- strength -----------------------------------------------------------------------------------------------------
def f_up(shape: Shape | None = None) -> float:
    """N upwards at the motor that take the bare arm to STRENGTH at the outer bolt's hole. The joint inboard of that
    hole gives way long before: see up_joint."""
    shape = shape or Shape()
    net = shape.width(shape.u_bolt) - shape.d_bolt
    return STRENGTH * net * shape.t**2 / (6 * (shape.u_motor - shape.u_bolt))


def _reach(a: float, b: float, c: float) -> float:
    """The positive root of a x^2 + b x = c."""
    return (sqrt(b * b + 4 * a * c) - b) / (2 * a)


def bolt(
    size: str, side: bool, clamped: bool, bearing: float = BEARING[0], t: float | None = None, arm: float | None = None
) -> tuple[float, str]:
    """(N that one bolt passes into one plate `t` thick, what gives way first), with every material at its limit: the
    bolt lies in the arm between two plates, and each hole's wall presses on it with `bearing`. `side`: both plates
    pull the same way, as under a load sideways. Otherwise they pull opposite ways, as when the arm bends up, and the
    bolt can also tilt as a whole. `clamped`: a tightened head and nut hold the bolt's ends square until they bend.
    Friction between the layers is left out. Without `t` it is the thinner of the line's two plates."""
    d, area = BOLTS[size]
    stretch, breaks = GRADES[ARM_GRADE]
    own = joint()
    t, a = min(own.plates) if t is None else t, (own.arm if arm is None else arm) / 2
    wall = d * bearing  # N for each mm of depth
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


def up_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> dict[str, float]:
    """N upwards at the motor at which each section of the arm's joint is used up. The arm ends at the core, so from
    there inward the two plates carry everything: they bend, and one is pulled while the other is pushed. That pull can
    only come in through the arm bolts, and each passes no more than it can into the thinner plate. The weakest place
    is where the stack bolts' holes narrow the plates; only the strips along the arm are counted there. Further out the
    arm helps. By hand, and on the assumption that a hole or a bolt which gives still carries its load."""
    j = held or joint()
    apart = j.arm + sum(j.plates) / 2
    passes = [(u, bolt(size, False, clamped, bearing, min(j.plates), j.arm)[0]) for u, size in j.bolts]

    def plates(u: float, width: float, own: bool = False) -> float:
        """N mm that both plates take at u while they pass what comes in further out, with `own` at u as well."""
        pull = sum(n for at, n in passes if at > u or own and at == u)
        bend = sum((STRENGTH - pull / (width * t)) * width * t**2 / 6 for t in j.plates)
        return pull * apart + bend

    def arm(width: float) -> float:
        return STRENGTH * width * j.arm**2 / 6

    w = j.width
    out = {f"plates at the {n}": plates(u, w - hole, True) / (j.u_motor - u) for n, u, hole in j.alone}
    for name, (u, size) in list(zip(j.names(), j.bolts, strict=True))[:-1]:
        net = w - BORES[size]
        out[f"arm and plates at the {name}"] = (arm(net) + plates(u, net)) / (j.u_motor - u)
    if j.slot:
        out["bare arm at its slot"] = arm(w - j.slot[1]) / (j.u_motor - j.slot[0])
    u, size = j.bolts[-1]
    return out | {"bare arm at the outer bolt": arm(w - BORES[size]) / (j.u_motor - u)}


def f_up_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> tuple[float, str]:
    limits = up_joint(bearing, clamped, held)
    first = min(limits, key=limits.get)
    return limits[first], first


def f_up_give(bearing: float = BEARING[0], clamped: bool = False) -> float:
    """N upwards at the motor at which the outer bolt passes all it can into the plates and its joint starts to give, by
    the study's stresses."""
    return bolt("M4", False, clamped, bearing)[0] / PULL


def landing(force: float, frame_g: float = L.FRAME_LIMIT) -> float:
    """mm of free fall on four feet at once that load every arm to `force`, with the heaviest pack: the arms' own
    spring takes it all. What the boots take is not counted, because nobody has measured it."""
    stored = len(P.QUADS) * force**2 / (2 * k_up(ROOT["in_phase", "slip"]))  # N mm
    return stored / (max(all_up(frame_g, n) for n in G.PACKS) * 9.81e-3)


def side_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> dict[str, float]:
    """N sideways at the motor at which the arm turns about each of its bolts, while the others give way. The bolts are
    the only things that hold the arm sideways; with two of them the outer one is the pivot's near side and takes more
    than the load itself. Each plate takes what a bolt passes into it at its own thickness."""
    j = held or joint()
    gives = []
    for name, (u, size) in zip(j.names(), j.bolts, strict=True):
        found = [bolt(size, True, clamped, bearing, t, j.arm) for t in j.plates]
        how = list(dict.fromkeys(first for _n, first in found))
        text = how[0] if len(how) == 1 else f"{how[0]} below, {how[1]} above"
        gives.append((u, sum(n for n, _first in found), f"{name}, {text}"))
    out = {}
    for u0, _n, _text in gives:
        others = [(abs(u - u0), n, text) for u, n, text in gives if u != u0]
        out["; ".join(text for _a, _n, text in others)] = sum(a * n for a, n, _t in others) / (j.u_motor - u0)
    return out


def f_side_joint(bearing: float = BEARING[0], clamped: bool = False, held: Joint | None = None) -> tuple[float, str]:
    limits = side_joint(bearing, clamped, held)
    first = min(limits, key=limits.get)
    return limits[first], first


# ---- checks -------------------------------------------------------------------------------------------------------
def mode_ok(lowest: float, frame_g: float = L.FRAME_LIMIT) -> tuple[bool, str]:
    """The gate: outside the hover band by a tenth, and not below MODE_MIN."""
    lo, hi = hover_band(frame_g)
    clear = lowest >= hi * (1 + BLOCKED) or lowest <= lo * (1 - BLOCKED)
    text = f"{lowest:.0f} Hz; hover {lo:.0f}-{hi:.0f} Hz, {100 * (lowest / hi - 1):+.0f} % from its top"
    return clear and lowest >= MODE_MIN, text


def checks(
    extra: float = TIP_EXTRA_MAX,
    line: float = LINE_MAX,
    frame_g: float = L.FRAME_LIMIT,
    shape: Shape | None = None,
    root: dict | None = None,
    held: Joint | None = None,
) -> list[Row]:
    """The arms' own gates. Without arguments: every load at its limit, so a frame inside its limits passes."""
    found = modes(extra, line, shape, root)
    lowest = min(found, key=found.get)
    ok, text = mode_ok(found[lowest], frame_g)
    twisting = twist(extra, shape)
    side, first = f_side_joint(held=held)
    up, first_up = f_up_joint(held=held)
    return [
        (
            f"lowest arm mode {100 * BLOCKED:.0f} % clear of the hover band and at least {MODE_MIN:g} Hz",
            ok,
            f"{' '.join(lowest).replace('_', ' ')}: {text}",
        ),
        (f"an arm twists at {TWIST_MIN:g} Hz or more", twisting >= TWIST_MIN, f"{twisting:.0f} Hz"),
        (
            f"the arm's joint takes {SIDE_MIN:g} N sideways, its bolts free to tilt",
            side >= SIDE_MIN,
            f"{side:.0f} N, first to go: {first}; {f_side_joint(clamped=True, held=held)[0]:.0f} N with clamped heads",
        ),
        (
            f"the arm's joint takes {UP_MIN:g} N up at the motor, its bolts free to tilt",
            up >= UP_MIN,
            f"{up:.0f} N, first to go: {first_up}; {f_up_joint(clamped=True, held=held)[0]:.0f} N with clamped heads",
        ),
        (
            f"a pad carries at most {TIP_EXTRA_MAX:g} g besides motor and prop, an arm {LINE_MAX:g} g along it",
            extra <= TIP_EXTRA_MAX and line <= LINE_MAX,
            f"{extra:.1f} g and {line:.1f} g",
        ),
    ]


def _ends(force: Callable[[float, bool], float]) -> dict[str, list[int]]:
    """{bearing strength: [N with bolts free to tilt, N with their heads clamped]}."""
    return {f"{b:g} MPa": [round(force(b, clamped)) for clamped in (False, True)] for b in BEARING}


def data(extra: float = TIP_EXTRA_MAX, line: float = LINE_MAX, frame_g: float = L.FRAME_LIMIT) -> dict:
    """The study's figures for the manifest and studies.json."""
    lo, hi = hover_band(frame_g)
    return {
        "model": "beam on a root spring fitted to studies/arm_fea.json; first mode by Rayleigh's quotient",
        "tip_g": round(BARE_TIP + extra, 1),
        "line_g": round(line, 1),
        "modes_hz": {f"{m}/{h}": round(v, 1) for (m, h), v in modes(extra, line).items()},
        "twist_hz": round(twist(extra), 1),
        "hover_hz": [round(lo, 1), round(hi, 1)],
        "hover_frame_g": frame_g,
        "k_up_n_mm": {f"{m}/{h}": round(k_up(v), 1) for (m, h), v in ROOT.items()},
        "k_up_rigid_root_n_mm": round(k_beam(), 1),
        "root_nm_rad": {f"{m}/{h}": v for (m, h), v in ROOT.items()},
        "arm_bolts_class": ARM_GRADE,
        "f_up_joint": _ends(lambda b, c: f_up_joint(b, c)[0]),
        "f_up_outer_bolt_gives": _ends(f_up_give),
        "f_up_bare_arm_n": round(f_up()),
        "landing_mm": {
            "outer bolt gives": [round(landing(f_up_give(clamped=c), frame_g)) for c in (False, True)],
            "joint used up": [round(landing(f_up_joint(clamped=c)[0], frame_g)) for c in (False, True)],
        },
        "f_side_joint": _ends(lambda b, c: f_side_joint(b, c)[0]),
        "tip_gap_mm": round(C.tip_gap(), 1),
    }


def tables(extra: float = TIP_EXTRA_MAX, line: float = LINE_MAX, frame_g: float = L.FRAME_LIMIT) -> str:
    rigid = k_beam()
    found = modes(extra, line)
    out = [
        f"arm: {C.U_ROOT + C.ROOT_GAP:g} to {L.U_MOTOR:g} mm, {C.W_CLAMP:g} -> {C.W_MIN:g} mm wide, {L.T_ARM:g} mm "
        f"thick, {C.masses()['arm']:.1f} g; tip gap {C.tip_gap():.1f} mm",
        f"on the pad {BARE_TIP + extra:.1f} g, along the arm {line:.1f} g",
        "",
        f"{'arms':10s} {'layers':8s} {'root N m/rad':>13s} {'k up N/mm':>10s} {'flex in root':>13s} {'mode Hz':>8s}",
    ]
    for (motion, hold), root in ROOT.items():
        k = k_up(root)
        out.append(
            f"{motion.replace('_', ' '):10s} {hold:8s} {root:13.0f} {k:10.1f} {100 * (1 - k / rigid):11.0f} %"
            f" {found[motion, hold]:8.0f}"
        )
    out.append(f"a rigid root would give {rigid:.0f} N/mm and {mode(1e9, BARE_TIP + extra, line):.0f} Hz")
    out += ["", f"load at the motor, by hand, arm bolts of class {ARM_GRADE}, bearing strength assumed:"]
    for b in BEARING:
        for clamped in (False, True):
            heads = f"{b:g} MPa bearing, bolts {'clamped at their heads' if clamped else 'free to tilt'}"
            (up, first), (side, then) = f_up_joint(b, clamped), f_side_joint(b, clamped)
            out.append(f"  {heads}:")
            out.append(
                f"     up {up:.0f} N, first to go: {first}; the outer bolt gives at {f_up_give(b, clamped):.0f} N"
            )
            out.append(f"     sideways {side:.0f} N, first to go: {then}")
    out.append(f"  the bare arm would take {f_up():.0f} N up: the joint does not")
    for what, force in (("the outer bolt gives", f_up_give), ("the joint is used up", lambda **k: f_up_joint(**k)[0])):
        low, high = (landing(force(clamped=c), frame_g) for c in (False, True))
        out.append(f"  a flat landing on four feet loads the arms until {what} after {low:.0f} to {high:.0f} mm")
    out.append("")
    out += [f"{'reached' if ok else 'NOT reached'}: {name}: {text}" for name, ok, text in checks(extra, line, frame_g)]
    return "\n".join(out)
