"""Why Eagle 7" has the arms it has.

The arm is a cantilever (Euler-Bernoulli, woven carbon: E 60 GPa, 600 MPa) carrying the motor, the prop and
everything bolted to the motor pad. On Eagle's deadcat layout the rear arms are slightly longer than the
front ones (152.4 vs 152.1 mm), so the longer rear arm governs the first bending mode (`U_MOTOR`). What
matters in the air is that mode: a 7" prop turns at 6 500 to 11 500 rpm from hover to a hard cruise, 110 to
190 Hz once per revolution, and the arm must not ring inside that band. The target is TARGET_HZ, a third
above the top of it; only a full-throttle punch (17 000 rpm and more) reaches that, and passes through in a
moment.

v1.1 of this unibody frame put the mode at 159 Hz with a bare 62 g on the tip on a 6.5 mm plate, and at
about 134 Hz once the printed landing claw, collar and pad carbon it actually carried were counted. v1.2
keeps the one-piece unibody plate and changes the geometry, in order of what it buys:

  1. plate thickness 6.5 -> 8 mm: stiffness goes with the cube, mass with the first power;
  2. a bolted 2.5 mm carbon root brace plate reaching out along each arm in an ear with a second M3 bolt at
     U_BOLT2, so the arm bends alone only past that bolt (152.4 - 46 = 106.4 mm free became 78.4 mm);
  3. a straight taper from 28 mm at the brace ear tip to 17 mm at the pad, instead of narrowing early;
  4. less on the tip: a thin-walled octagonal stealth claw, a low gold collar and four 8 mm pad windows.

The model: rigid inboard of the hull line U_HULL; from there to the outer brace bolt U_BOLT2 the unibody
plate and brace ear bend as one bolted section (at vibration amplitudes the bolts' preload keeps the faces
from slipping); from U_BOLT2 to the motor the unibody arm bends alone. The mode is a Rayleigh quotient on
the static shape under a tip load, so the arm's and the fairing's own mass count where they are, not as a
rule of thumb. What it leaves out, honestly: the plate's own flexibility inboard of the hull line, the
joint's damping, and the prop's gyroscopics. Expect the real number within 10 to 15 % below; a tap test on
the first build decides.
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import hypot, pi, sqrt

import numpy as np

from eagle import params as P

E = P.E_CARBON
STRENGTH = P.STRENGTH
G_SHEAR = 4_500.0  # MPa, in-plane shear of a woven 0/90 plate: the torsion figure is an estimate
RHO = 1.55e-3
TARGET_HZ = 250.0
BAND_HZ = (110.0, 190.0)  # once per revolution, hover to hard cruise
MOTOR_G = 55.0  # a 2807 / 2806.5 with its wires
PROP_G = 9.5  # a 7" tri-blade
PROP_NUT_G = 2.0
BARE_TIP = MOTOR_G + PROP_G + PROP_NUT_G
V11_TIP = 62.0  # what v1.1's study assumed
V11_CARRIED = BARE_TIP + 7.8 + 7.6 + 6.8  # plus its v1.1 claw, collar and 6.5 mm pad's own carbon


@dataclass
class Arm:
    name: str
    mass: float  # g, the free part of the arm
    tip_mass: float  # g, everything the pad carries
    k_vertical: float  # N/mm at the motor
    k_side: float
    f_vertical: float  # N at the motor that takes the root to STRENGTH
    f_side: float
    freq: float  # Hz, first bending mode with tip_mass
    freq_bare: float  # Hz, with a motor and a prop only
    torsion: float  # Hz, first twisting mode (estimate)


def v11_width(u: float) -> float:
    """The v1.1 taper: 26 mm at the hull line, narrowing towards a point and cut off at 15 mm."""
    return 26.0 if u <= 46.0 else max(15.0, 26.0 * (P.U_MOTOR - u) / (P.U_MOTOR - 46.0))


def beam(
    name: str,
    width,
    t: float = P.T_ARM,
    u_root: float = P.U_HULL,
    u_bolt: float | None = P.U_BOLT2,
    tip: float = BARE_TIP,
    line: float = 0.0,
    n: int = 1200,
) -> Arm:
    """`width(u)` in mm; rigid inboard of `u_root`; unibody plate and brace ear as one section out to
    `u_bolt` (None: no brace ears); `tip` grams on the pad; `line` grams of fairing spread along the free arm."""
    u = np.linspace(u_root, P.U_MOTOR, n)
    du = u[1] - u[0]
    b = np.array([width(x) for x in u])
    eared = np.zeros(n, bool) if u_bolt is None else u <= u_bolt
    depth = np.where(eared, t + P.T_BRACE, t)
    iv, iside = b * depth**3 / 12, depth * b**3 / 12
    m = P.U_MOTOR - u  # moment arm of a unit load at the motor
    k_v = 1 / np.trapezoid(m**2 / (E * iv), dx=du)
    k_s = 1 / np.trapezoid(m**2 / (E * iside), dx=du)
    # the static shape under a tip load, normalised to 1 at the motor
    slope = np.concatenate(([0.0], np.cumsum((m / (E * iv))[:-1] + (m / (E * iv))[1:]) * du / 2))
    shape = np.concatenate(([0.0], np.cumsum(slope[:-1] + slope[1:]) * du / 2))
    shape /= shape[-1]
    free = ~eared
    span = max(u[free][-1] - u[free][0], 1e-9)
    mu = RHO * t * b * free + line / span * free  # g/mm that moves with the arm
    arm_mass = float(RHO * t * np.trapezoid(b[free], dx=du))

    def mode(tip_g: float) -> float:
        modal = tip_g + float(np.trapezoid(mu * shape**2, dx=du))
        return sqrt(k_v * 1000 / (modal / 1000)) / (2 * pi)

    # strength at the root of the free arm, on the net section if a bolt goes through it there
    i0 = int(np.argmax(free))
    net = b[i0] - (P.D_M3 if u_bolt is not None else 0.0)
    fv = STRENGTH * net * t**2 / (6 * m[i0])
    fs = STRENGTH * t * net**2 / (6 * m[i0])
    # twisting: a flat bar, with the motor, prop and claw as the inertia about the arm's axis
    j = b * t**3 / 3 * (1 - 0.63 * t / b)
    k_t = 1 / np.trapezoid(1 / (G_SHEAR * j[free]), dx=du)  # N mm / rad
    offset = (t + P.MOTOR_H) / 2
    inertia = MOTOR_G * ((3 * (P.MOTOR_D / 2) ** 2 + P.MOTOR_H**2) / 12 + offset**2) + PROP_G * 35.0**2 / 2
    inertia += max(tip - BARE_TIP, 0.0) * 14.0**2  # the claw and collar, about that far off the axis
    torsion = sqrt(k_t * 1e-3 / (inertia * 1e-9)) / (2 * pi)
    return Arm(name, arm_mass, tip, float(k_v), float(k_s), float(fv), float(fs), mode(tip), mode(BARE_TIP), torsion)


@lru_cache(maxsize=1)
def tip_mass() -> dict:
    """Everything one motor pad carries, in grams (measured on the longer rear arm). Printed parts are
    counted solid: an upper bound."""
    from eagle import fastening as F
    from eagle import geometry as GEO
    from eagle import shell as S
    from eagle.checks import TPU

    q = max(P.QUADS, key=P.arm_len)
    pad = (GEO.main_plate().face & GEO.disc(P.MOTORS[q], P.PAD_D)).area - P.W_MIN * P.PAD_D / 2
    return {
        "motor": MOTOR_G,
        "prop": PROP_G,
        "prop nut": PROP_NUT_G,
        "pad beyond the arm's width (carbon)": round(pad * P.T_ARM * RHO, 1),
        "collar (TPU, solid)": round(S.motor_pod(q).volume * TPU, 1),
        "claw (TPU, solid)": round(S.landing_leg(q).volume * TPU, 1),
        "screws, nuts, washers": round(F.tip_hardware_mass(q), 1),
    }


@lru_cache(maxsize=1)
def line_mass() -> float:
    """The fairing and its pin, spread along the longer rear arm, in grams."""
    from eagle import fastening as F
    from eagle import shell as S
    from eagle.checks import PETG
    from eagle.hardware import mass

    q = max(P.QUADS, key=P.arm_len)
    pin = next(s for s in F.screws() if s.name == f"fairing/pin_{q}")
    return S.arm_fairing(q).volume * PETG + mass(pin)


@lru_cache(maxsize=1)
def arm_study() -> list[Arm]:
    all_up = sum(tip_mass().values())
    line = line_mass()
    label = f"{P.W_CLAMP:g} -> {P.W_MIN:g}"
    return [
        beam("v1.1 as published: 6.5 mm, bare 62 g tip", v11_width, t=6.5, u_bolt=None, tip=V11_TIP),
        beam("v1.1 with what its pad carried", v11_width, t=6.5, u_bolt=None, tip=V11_CARRIED, line=8.0),
        beam(f"  + {P.T_ARM:g} mm unibody plate", v11_width, u_bolt=None, tip=all_up, line=line),
        beam(f"  + {P.T_BRACE:g} mm brace ears, bolt at u = {P.U_BOLT2:g}", v11_width, tip=all_up, line=line),
        beam(f"  + straight taper {label} mm (Eagle)", P.arm_width, tip=all_up, line=line),
    ]


def chosen() -> Arm:
    return arm_study()[-1]


def min_tip_gap() -> float:
    return min(hypot(a[0] - b[0], a[1] - b[1]) - P.PROP_D for a, b in combinations(P.MOTORS.values(), 2))


def body_clearance(motors=None) -> float:
    """How far the nearest prop disc stays from the fuselage, in mm (negative: the disc cuts into it)."""
    from build123d import Compound, Plane, Vertex

    from eagle import shell as S

    motors = list(P.MOTORS.values()) if motors is None else motors
    body = S.fuselage_top()
    best = float("inf")
    for z in (P.PROP_Z[0], (P.PROP_Z[0] + P.PROP_Z[1]) / 2, P.PROP_Z[1]):
        cut = list(body.intersect(Plane.XY.offset(z)))
        if not cut:
            continue
        outline = Compound(children=cut)
        best = min(best, *(Vertex(x, y, z).distance_to(outline) - P.PROP_D / 2 for x, y in motors))
    return best


def verdict() -> tuple[bool, str]:
    arm = chosen()
    ok = arm.freq >= TARGET_HZ and arm.torsion >= TARGET_HZ
    return ok, (
        f"{arm.freq:.0f} Hz with the {arm.tip_mass:.1f} g the pad carries ({arm.freq_bare:.0f} Hz with a motor "
        f"and a prop only), twisting {arm.torsion:.0f} Hz; target {TARGET_HZ:g} Hz, "
        f"prop band {BAND_HZ[0]:g}-{BAND_HZ[1]:g} Hz"
    )


def tables() -> str:
    out = [
        f"layout: {P.LAYOUT}, wheelbase: {P.WHEELBASE:.1f} mm, min prop tip gap: {min_tip_gap():.1f} mm",
        f"body clearance (nearest prop disc to the fuselage): {body_clearance():.1f} mm",
        f"target: first bending mode >= {TARGET_HZ:g} Hz with everything the pad carries "
        f"(once-per-rev band, hover to hard cruise: {BAND_HZ[0]:g}-{BAND_HZ[1]:g} Hz)",
        "",
        "on one motor pad: "
        + ", ".join(f"{k} {v:g} g" for k, v in tip_mass().items())
        + f" = {sum(tip_mass().values()):.1f} g; along the arm: fairing and pin {line_mass():.1f} g",
        "",
    ]
    head = (
        f"{'arm, free length to the motor':44s} {'g':>5s} {'tip g':>6s} {'k up':>6s} {'k side':>7s} {'F up':>6s}"
        f" {'F side':>7s} {'f1 Hz':>6s} {'bare':>5s} {'twist':>6s}"
    )
    out += [head, "-" * len(head)]
    for a in arm_study():
        out.append(
            f"{a.name:44s} {a.mass:5.1f} {a.tip_mass:6.1f} {a.k_vertical:6.1f} {a.k_side:7.1f} {a.f_vertical:6.0f}"
            f" {a.f_side:7.0f} {a.freq:6.0f} {a.freq_bare:5.0f} {a.torsion:6.0f}"
        )
    out += ["", "f1: with the tip mass in its row; bare: the same arm with a motor, a prop and its nut only", ""]
    ok, text = verdict()
    out.append(("reached: " if ok else "NOT reached: ") + text)
    return "\n".join(out)
