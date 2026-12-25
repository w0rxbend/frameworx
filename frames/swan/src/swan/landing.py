"""What the quad lands on: four TPU legs under the motors, and the screws that hold them.

Every row is (name, passed, measured detail), like checks.frame_checks(). landing_checks() takes the legs, the
clamps and the screw as arguments, so a test can hand it bad ones and see the check fail."""

from swan import accessories as ACC
from swan import gear as G
from swan import geometry as GEO
from swan import params as P
from swan.accessories import landing_leg as LEG
from swan.checks import EPS, Row, overlap

PACK_MIN = 4.0  # mm between the battery's underside and the ground
SHIFT = 0.6  # mm: how far a leg is pushed to see whether something stops it
M2_HEAD = (3.8, 2.0)  # socket head: diameter, height


def _copies(name: str) -> list:
    acc = next(a for a in ACC.assembly() if a.name == name)
    return [acc.part, *acc.instances]


def leg_mass() -> float:
    """Grams one leg adds under its motor: TPU at 1.21 g/cm3, its clamp plate at 1.2."""
    return _copies("landing_leg")[0].volume * 1.21e-3 + _copies("leg_clamp")[0].volume * 1.2e-3


def thread_depth(screw: float) -> float:
    """How far a motor screw of this length goes into the motor's base, through the clamp's posts and the pad."""
    return screw - P.T_CLAMP - (P.T_FLANGE - LEG.SQUEEZE) - P.Z_PAD


def bearing(clamp, xy) -> float:
    """How much of a post's end, pushed up onto the pad, meets the pad: 1 is all of it."""
    top = clamp & GEO.cyl(*xy, -LEG.SQUEEZE - 0.5, 0.0, LEG.POST_D + 0.1)
    if not top.solids():
        return 0.0
    want = GEO.cyl(*xy, 0.0, 0.5, LEG.POST_D) - GEO.cyl(*xy, -1.0, 1.0, P.D_M2)
    return overlap(GEO.parts()["unibody"], top.translate((0, 0, 0.5 + LEG.SQUEEZE))) / want.volume


def stops(leg, clamp) -> dict[str, float]:
    """The bolted-up leg pushed SHIFT mm down and to each side: mm3 of its clamp it runs into."""
    ways = {"down": (0, 0, -1), "+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}
    return {w: overlap(leg.translate(tuple(SHIFT * c for c in d)), clamp) for w, d in ways.items()}


def others() -> dict[str, float]:
    """The lowest point of everything but the legs, the motor screws' heads included."""
    out = {n: p.bounding_box().min.Z for n, p in GEO.parts().items()}
    out |= {n: p.bounding_box().min.Z for n, (p, _c, _o) in G.build().items()}
    out |= {a.name: a.part.bounding_box().min.Z for a in ACC.assembly() if a.name != "landing_leg"}
    out["motor screw heads"] = -P.T_FLANGE - P.T_CLAMP - M2_HEAD[1]
    return out


def landing_checks(legs=None, clamps=None, screw: float = P.MOTOR_SCREW) -> list[Row]:
    legs, clamps = legs or _copies("landing_leg"), clamps or _copies("leg_clamp")
    boxes = [p.bounding_box() for p in legs]
    ground = min(b.min.Z for b in boxes)
    spread = max(b.min.Z for b in boxes) - ground
    rows: list[Row] = []
    pack = G.battery().bounding_box()
    low = others()
    z, name = min((z, n) for n, z in low.items())
    rows.append(
        (
            f"the battery stays {PACK_MIN:g} mm or more off the ground",
            pack.min.Z - ground >= PACK_MIN,
            f"{pack.min.Z - ground:.1f} mm, strap not counted; next lowest: {name}, {z - ground:.1f}",
        )
    )
    # the feet: where each leg is lowest
    feet = [(p & GEO.box(-200, -200, ground - 1, 200, 200, ground + 0.2)) for p in legs]
    spots = [f.bounding_box().center() for f in feet if f.solids()]
    corners = {(c.X > 0, c.Y > 0) for c in spots if abs(c.X) > pack.max.X and abs(c.Y) > 0.5 * pack.max.Y}
    rows.append(
        (
            "four feet, level, outside the battery's footprint",
            len(corners) == 4 and spread < 0.01,
            f"at {', '.join(f'({c.X:.0f}, {c.Y:.0f})' for c in spots)} mm, level within {spread:.3f}",
        )
    )
    d, (lo, hi) = thread_depth(screw), P.MOTOR_THREAD
    rows.append(
        (f"motor screws M2x{screw:g}: {lo:g} to {hi:g} mm of thread", lo <= d <= hi, f"{d:.1f} mm in the motor")
    )
    q = P.QUADS[0]
    holes = GEO.motor_holes(q)
    share = min(bearing(clamps[0], xy) for xy in holes)
    rows.append(
        (
            "the clamp's posts bear on the motor pad, not on TPU",
            share >= 0.9,
            f"{share:.0%} of each post's end on the pad",
        )
    )
    s = stops(legs[0], clamps[0])
    rows.append(
        (
            f"the clamp holds the leg ({SHIFT:g} mm, down and sideways)",
            min(s.values()) > 0.5,
            ", ".join(f"{w} {v:.1f} mm3" for w, v in s.items()),
        )
    )
    z0 = -P.T_FLANGE - P.T_CLAMP
    tools = [
        GEO.cyl(*xy, z0 - M2_HEAD[1], z0, M2_HEAD[0] + 0.4) + GEO.cyl(*xy, z0 - 45.0, z0 - M2_HEAD[1], 2.6)
        for xy in holes
    ]
    hit = sum(overlap(t, p) for t in tools for p in (legs[0], clamps[0]))
    rows.append(("motor screw heads and driver pass the leg", hit < EPS, f"{hit:.3f} mm3 in the way"))
    return rows
