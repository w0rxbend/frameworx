"""Why Pearl is shaped the way it is: two small studies, numbers only.

wheelbase_study()  how small the quad can be: the props' tip gap, and how far each prop disc stays from
                   the shell (the top shell's widest outline, wherever it is inside the props' band).
resonance()        the same arm's first bending mode with everything that really rides on it: the bare tip mass
                   flatters it, and even so it misses the target.
arm_study()        the 5 mm arm as a cantilever from the body to the motor: uniform widths against the
                   fully stressed taper. Beam theory (Euler-Bernoulli), woven carbon: E 60 GPa, 600 MPa.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import hypot, pi, sqrt

import numpy as np

from pearl import geometry as GEO
from pearl import params as P

E = P.E_CARBON
STRENGTH = P.STRENGTH
RHO = 1.55e-3
TIP_MASS = 40.0  # g: a 2207 motor and a 5.1" prop
TIP_GEAR = 34.0 + 4.5 + 1.5  # g: a 2207 with its leads, a three-blade 5.1" prop, its nut
F_TARGET = 250.0  # Hz: the collection's target for a first bending mode
F_ACCEPTED = 153.0  # Hz: an open defect, accepted for this revision. The arms miss the target and need a new
# skeleton; checks.arm_mode() reports it on every run and fails if the arm gets worse, or if this line goes stale
# how fast a 5.1" prop turns in a hover, from its static thrust, T = C_T rho n^2 D^4: an estimate, not a measurement
HOVER_KG = (0.65, 0.85)  # all-up, assumed
HOVER_CT = (0.12, 0.20)  # thrust coefficient of a three-blade 5" prop, assumed


def hover_band() -> tuple[float, float]:
    """Turns per second in a hover, slowest to fastest: once per turn is what an unbalanced prop shakes the arm at."""
    disc = 1.225 * (P.PROP_D / 1000) ** 4
    return tuple(sqrt(kg * 9.81 / 4 / (ct * disc)) for kg, ct in zip(HOVER_KG, reversed(HOVER_CT), strict=True))


@dataclass
class Arm:
    name: str
    mass: float
    k_vertical: float
    k_side: float
    f_vertical: float
    f_side: float
    freq: float


def beam(name: str, width, t: float = P.T_PLATE, n: int = 400) -> Arm:
    u = np.linspace(P.U_CLAMP, P.U_MOTOR, n)
    b = np.array([width(x) for x in u])
    m = P.U_MOTOR - u
    du = u[1] - u[0]
    iv, iside = b * t**3 / 12, t * b**3 / 12
    k_v = 1 / np.trapezoid(m**2 / (E * iv), dx=du)
    k_s = 1 / np.trapezoid(m**2 / (E * iside), dx=du)
    with np.errstate(divide="ignore"):
        fv = STRENGTH * b * t**2 / (6 * m)
        fs = STRENGTH * t * b**2 / (6 * m)
    mass = RHO * t * np.trapezoid(b, dx=du)
    freq = sqrt(k_v * 1000 / ((TIP_MASS + 0.24 * mass) / 1000)) / (2 * pi)
    return Arm(name, mass, k_v, k_s, float(fv[:-1].min()), float(fs[:-1].min()), freq)


@dataclass
class Carried:
    """What one arm really carries, g; the prints as solid, the way the mass table counts them."""

    gear: float  # motor, prop, nut
    pad: float  # the carbon round the motor beyond the arm's own strip
    prints: float  # the cup and the foot
    screws: float
    sleeves: float  # spread along the arm

    @property
    def tip(self) -> float:
        return self.gear + self.pad + self.prints + self.screws


@lru_cache(maxsize=1)
def carried() -> Carried:
    from pearl import accessories as ACC
    from pearl.checks import PETG, TPU
    from pearl.fastening import tip_hardware_mass

    grams = {
        a.name: a.part.volume * (TPU if a.material.startswith("TPU") else PETG)
        for a in ACC.assembly()
        if a.name in ("pod_top", "pod_foot", "sleeve_top_a", "sleeve_bottom_a")
    }
    pad = (pi / 4 * P.PAD_D**2 - P.W_MIN * P.PAD_D / 2) * P.T_PLATE * RHO
    sleeves = grams.pop("sleeve_top_a") + grams.pop("sleeve_bottom_a")
    return Carried(TIP_GEAR, pad, sum(grams.values()), tip_hardware_mass(), sleeves)


def resonance() -> float:
    """First bending mode of the arm, Hz, with the full tip mass, and the sleeves as mass along the arm."""
    a, c = chosen(), carried()
    return sqrt(a.k_vertical * 1000 / ((c.tip + 0.24 * (a.mass + c.sleeves)) / 1000)) / (2 * pi)


def arm_study() -> list[Arm]:
    rows = [beam(f"uniform {w:g} mm", lambda x, w=w: w) for w in (12.0, 16.0, P.W_CLAMP)]
    rows.append(beam(f"taper {P.W_CLAMP:g} -> {P.W_MIN:g} mm, 4 mm thick", P.arm_width, t=4.0))
    rows.append(beam(f"taper {P.W_CLAMP:g} -> {P.W_MIN:g} mm (Pearl)", P.arm_width))
    return rows


def chosen() -> Arm:
    return arm_study()[-1]


@dataclass
class Wheelbase:
    wheelbase: float
    tip_gap: float
    shell_clearance: float  # mm from the shell's widest outline to the nearest prop's keepout circle


def wheelbase_study() -> list[Wheelbase]:
    out = []
    pts = GEO.body_points()
    skin = P.GAP + P.T_SHELL  # the top shell's footprint is the plate's body grown by this
    for wb in (211.4, 220.0, 225.0, 230.0, P.WHEELBASE, 240.0):
        a = wb / 2 / sqrt(2)
        clear = (
            min(hypot(sx * a - x, sy * a - y) for x, y in pts for sx in (1, -1) for sy in (1, -1))
            - P.PROP_KEEPOUT
            - skin
        )
        out.append(Wheelbase(wb, wb / sqrt(2) - P.PROP_D, clear))
    return out


def tables() -> str:
    out = [
        "wheelbase  tip gap  shell clearance (footprint, all heights)",
        "-" * 60,
    ]
    for w in wheelbase_study():
        out.append(f"{w.wheelbase:9.1f} {w.tip_gap:8.1f} {w.shell_clearance:10.1f}")
    out += [""]
    head = f"{'arm, body to motor':36s} {'g':>5s} {'k up':>6s} {'k side':>7s} {'F up':>6s} {'F side':>7s} {'f1 Hz':>6s}"
    out += [head, "-" * len(head)]
    for a in arm_study():
        out.append(
            f"{a.name:36s} {a.mass:5.1f} {a.k_vertical:6.1f} {a.k_side:7.1f} {a.f_vertical:6.0f} {a.f_side:7.0f}"
            f" {a.freq:6.0f}"
        )
    c, f = carried(), resonance()
    band = hover_band()
    where = "inside" if band[0] <= f <= band[1] else "below" if f < band[0] else "above"
    out += [
        "",
        "first bending mode with all the arm carries",
        "-" * 43,
        f"at the tip: motor, prop, nut {c.gear:.1f} + pad {c.pad:.1f} + cup, foot {c.prints:.1f}"
        f" + screws {c.screws:.1f} = {c.tip:.1f} g; sleeves along the arm {c.sleeves:.1f} g",
        f"f1 = {f:.0f} Hz: {'meets' if f >= F_TARGET else 'MISSES'} the {F_TARGET:g} Hz target",
        f"a prop shakes it once per turn at {60 * f:.0f} rpm: {where} the {60 * band[0]:.0f}-{60 * band[1]:.0f} rpm"
        f" ({band[0]:.0f}-{band[1]:.0f} Hz) estimated for a hover",
    ]
    return "\n".join(out)
