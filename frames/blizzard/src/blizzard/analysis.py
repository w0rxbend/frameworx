"""Blizzard's two studies: which wheelbase the props need, and how strong the 6 mm arm is (Euler-Bernoulli)."""

from dataclasses import dataclass
from math import pi, sqrt

import numpy as np

from blizzard import params as P

E = P.E_CARBON
STRENGTH = P.STRENGTH
RHO = 1.55e-3
TIP_MASS = 62.0  # g: a 2806.5 motor, a 7" prop and the TPU motor pod


@dataclass
class Arm:
    name: str
    mass: float
    k_vertical: float
    k_side: float
    f_vertical: float
    f_side: float
    freq: float


def beam(name: str, width, t: float = P.T_ARM, n: int = 400) -> Arm:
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


def arm_study() -> list[Arm]:
    rows = [beam(f"uniform {w:g} mm, 6 mm", lambda x, w=w: w) for w in (14.0, 18.0, P.W_CLAMP)]
    rows.append(beam(f"taper {P.W_CLAMP:g} -> {P.W_MIN:g} mm, 5 mm", P.arm_width, t=5.0))
    rows.append(beam(f"taper {P.W_CLAMP:g} -> {P.W_MIN:g} mm, 6 mm (Blizzard)", P.arm_width, t=P.T_ARM))
    return rows


def chosen() -> Arm:
    return arm_study()[-1]


@dataclass
class Wheelbase:
    wheelbase: float
    tip_gap: float
    body_clearance: float


def body_clearance(motors) -> float:
    """How far the nearest prop disc stays from the orbiter fuselage, in mm (negative: the disc cuts into it).

    The fuselage is sliced at the bottom, middle and top of the props' height band, and each slice's outline is
    measured from every motor axis. The arm fairings and motor pods travel with the motors, so they do not count;
    every printed part is still checked against the real prop discs (plus 2.5 mm) by `blizzard check`.
    """
    from build123d import Compound, Plane, Vertex

    from blizzard import shell as S

    body = S.fuselage_top()
    best = float("inf")
    for z in (P.PROP_Z[0], (P.PROP_Z[0] + P.PROP_Z[1]) / 2, P.PROP_Z[1]):
        cut = list(body.intersect(Plane.XY.offset(z)))
        if not cut:
            continue
        outline = Compound(children=cut)
        best = min(best, *(Vertex(x, y, z).distance_to(outline) - P.PROP_D / 2 for x, y in motors))
    return best


def wheelbase_study() -> list[Wheelbase]:
    out = []
    for wb in (284.0, 290.0, P.WHEELBASE, 304.0, 312.0):
        a = wb / 2 / sqrt(2)
        motors = [(sx * a, sy * a) for sx in (1, -1) for sy in (1, -1)]
        out.append(Wheelbase(wb, wb / sqrt(2) - P.PROP_D, body_clearance(motors)))
    return out


def tables() -> str:
    out = [f"wheelbase  tip gap  body clearance (mm; props need >= {P.TIP_GAP_MIN:g} and >= {P.PROP_MARGIN:g})"]
    out += ["-" * len(out[0])]
    for w in wheelbase_study():
        out.append(f"{w.wheelbase:9.1f} {w.tip_gap:8.1f} {w.body_clearance:14.1f}")
    out += [""]
    head = (
        f"{'arm, clamp to motor':40s} {'g':>5s} {'k up':>6s} {'k side':>7s} {'F up':>6s} {'F side':>7s} {'f1 Hz':>6s}"
    )
    out += [head, "-" * len(head)]
    for a in arm_study():
        out.append(
            f"{a.name:40s} {a.mass:5.1f} {a.k_vertical:6.1f} {a.k_side:7.1f} {a.f_vertical:6.0f} {a.f_side:7.0f}"
            f" {a.freq:6.0f}"
        )
    return "\n".join(out)
