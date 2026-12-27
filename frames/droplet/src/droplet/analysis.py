"""Why Droplet is shaped the way it is, in numbers.

wheelbase_study()  how small the quad can be: the props' tip gap, and how far each prop disc stays from the body (the
                   top shell's widest outline, wherever it is inside the props' band).
study()            the arms: how they ring and what they hold (arm.py)."""

from dataclasses import dataclass
from functools import lru_cache
from math import hypot, sqrt

from . import arm as A
from . import geometry as GEO
from . import params as P

mode_ok, TWIST_MIN = A.mode_ok, A.MODE_MIN  # what the repository's audit asks a table of modes for


@dataclass
class Wheelbase:
    wheelbase: float
    tip_gap: float
    body_clearance: float  # mm from the shell's widest outline to the nearest prop's keepout circle


def wheelbase_study() -> list[Wheelbase]:
    out = []
    pts = GEO.body_points()
    skin = P.GAP + P.T_SHELL  # the top shell's footprint is the carbon's body grown by this; the arms' roots end far
    # below the props
    for wb in (280.0, 285.0, P.WHEELBASE, 300.0, 310.0):
        a = wb / 2 / sqrt(2)
        clear = (
            min(hypot(sx * a - x, sy * a - y) for x, y in pts for sx in (1, -1) for sy in (1, -1))
            - P.PROP_KEEPOUT
            - skin
        )
        out.append(Wheelbase(wb, wb / sqrt(2) - P.PROP_D, clear))
    return out


@lru_cache(maxsize=1)
def study() -> dict:
    """The arms of the frame as it is drawn: Hz, N, g."""
    from .checks import frame_mass

    g = frame_mass()["frame"]
    usual, heavy = A.modes(A.USUAL), A.lowest_modes()
    swing = "twist and swing"
    lo, hi = A.hover_band(g)
    return {
        "modes_hz": {
            "usual load, one diagonal pair against the other": round(usual["one diagonal pair against the other"], 1),
            "usual load, twist and swing": round(usual[swing], 1),
            "heaviest load, one diagonal pair against the other": round(
                heavy["one diagonal pair against the other"], 1
            ),
            "heaviest load, twist and swing": round(heavy[swing], 1),
            "heaviest load, the 3D study's lowest": round(P.ARM_3D["heavy"], 1),
        },
        "twist_hz": round(heavy[swing], 1),
        "gate_hz": round(A.gate(g), 1),
        "hover_hz": [round(lo, 1), round(hi, 1)],
        "hover_frame_g": round(g, 1),
        "study_hz": P.ARM_3D,
        "root_springs_n_m_per_rad": list(P.ARM_ROOT),
        "rigid_root_hz": round(A.Beam().bending(1e15, A.lumps()), 1),
        "kept_up_to_m_s": A.kept_up_to(g, min(heavy.values())),
        "level_25_m_s_hz": round(A.level_flight(g, 25.0), 1),
        "holds_n": {k: round(v) for k, v in A.strength().items()},
        "tabs": {k: [[u, round(q, 2), round(n)] for u, q, n in rows] for k, rows in A.tab_loads().items()},
        "carried_g": {k: round(v, 1) for k, v in A.carried().items()},
    }


def tables() -> str:
    out = ["wheelbase  tip gap  body clearance (footprint, all heights)", "-" * 60]
    for w in wheelbase_study():
        out.append(f"{w.wheelbase:9.1f} {w.tip_gap:8.1f} {w.body_clearance:10.1f}")
    s = study()
    out += ["", "the arms, a beam on root springs fitted to the 3D study (studies/arm_fea.py)", "-" * 76]
    out += [f"{name:52s} {hz:6.1f} Hz" for name, hz in s["modes_hz"].items()]
    out += [f"{'on a rigid root, usual load':52s} {s['rigid_root_hz']:6.1f} Hz"]
    out += ["", "the 3D study alone, the lowest mode of the free aircraft", "-" * 57]
    names = {
        "usual": f"{A.USUAL.motor:g} g motors, {A.USUAL.pack:g} g pack",
        "heavy": f"{A.HEAVY.motor:g} g motors, {A.HEAVY.pack:g} g pack",
        "soft": "the same, laminate of 50 GPa instead of 60",
        "empty": "the same, every tab slot empty",
        "together": "the same, the mode of all four arms together",
        "old": "the 5 mm plate this box replaced, usual load",
    }
    out += [f"{names[k]:52s} {hz:6.1f} Hz" for k, hz in s["study_hz"].items()]
    lowest = min(A.lowest_modes().values())
    ok, text = A.mode_ok(lowest, s["hover_frame_g"])
    out += ["", f"the gate, heaviest load: {text}: {'met' if ok else 'MISSED'}", *A.notes(s["hover_frame_g"])]
    out += ["", "N at the motor at which each part alone gives", "-" * 45]
    out += [f"{name:52s} {n:6d} N" for name, n in s["holds_n"].items()]
    c = s["carried_g"]
    out += ["", f"on each pad besides motor and prop: boot {c['boot']} + cup {c['cup']} + screws {c['screws']} = "
            f"{c['pad']} g; cover along the arm {c['line']} g"]  # fmt: skip
    return "\n".join(out)
