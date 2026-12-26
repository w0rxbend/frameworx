"""What else could have made the arm's joint strong enough, and what it would have weighed.

    uv run --frozen python studies/joint_options.py          (from frames/griffin)

Every row is judged by analysis.py's own joint model, with BEARING's lower strength and both ends: bolts free to tilt,
and bolts with clamped heads. Not part of `griffin check`; a test holds the rows that the README quotes.

The masses are the difference to v2.0's first joint (plates of 2.5 mm, bolts at 36 and 76 mm): the plates by their
thickness, the ears by their length, the bolts, nuts and posts by hardware.py's sums. What the slots, the core's bore
and the deck give back is not in them: it is the same for every row, and the README says how much it is."""

from dataclasses import replace
from math import pi, sqrt

from griffin import analysis as AN
from griffin import arm_module as M
from griffin import carbon as C
from griffin import layout as L
from griffin import params as P
from griffin.hardware import ALUMINIUM, mass

FIRST_AT = 76.0  # the outer bolt's station in v2.0's first joint
POST_M4 = (7.0, 3.3)  # across flats and bore of an M4 hex post
STACK_U = L.STACK / sqrt(2)


def option(below=2.5, above=2.5, outer=FIRST_AT, inner_size="M3", outer_size="M4", width=C.W_CLAMP, arm=L.T_ARM):
    bolts = ((L.U_BOLT, inner_size), (outer, outer_size))
    return replace(AN.joint(), plates=(below, above), arm=arm, width=width, bolts=bolts)


FIRST = option()
V12 = AN.Joint(  # three M3 bolts an arm, the innermost under the stack; its arms ended at the frame's two centre lines
    (2.5, 2.5),
    8.0,
    28.0,
    ((STACK_U, "M3"), (36.0, "M3"), (67.0, "M3")),
    (("stack bolts", STACK_U, 3.2), ("arms' ends", 15.4, 0.0)),
    153.018,
)
OPTIONS = {
    "v1.2, 28 mm wide, three M3": V12,
    "v2.0 at first: 2.5 / 2.5 mm": FIRST,
    "an M4 inner bolt": option(inner_size="M4"),
    "both plates 3 mm": option(3.0, 3.0),
    "both plates 3 mm, M4 inner bolt": option(3.0, 3.0, inner_size="M4"),
    "outer bolt 7 mm further out": option(outer=83.0),
    "ears and arms 30 mm wide": option(width=30.0),
    "both plates 3 mm, outer bolt out": option(3.0, 3.0, 83.0),
    "both plates 3 mm, outer bolt out, M4 inner bolt": option(3.0, 3.0, 83.0, "M4"),
    "both plates 3.5 mm, outer bolt out": option(3.5, 3.5, 83.0),
    "2.5 / 4 mm, outer bolt out": option(2.5, 4.0, 83.0),
    "2 / 4 mm, outer bolt out": option(2.0, 4.0, 83.0),
}


def grams(j: AN.Joint) -> float:
    """More than FIRST, for the whole frame."""

    def plates(o: AN.Joint) -> float:
        areas = [C.PLATES[n]().face.area for n in ("floor", "clamp")]
        ears = len(P.QUADS) * ((o.bolts[-1][0] - L.U_BOLT2) * o.width + 2 * (o.width - C.W_CLAMP) * C.U_CLAMP / 2)
        arms = len(P.QUADS) * (o.width - C.W_CLAMP) * (L.U_MOTOR - C.U_ROOT) * o.arm
        return C.RHO * (sum((a + ears) * t for a, t in zip(areas, o.plates, strict=True)) + arms)

    def steel(o: AN.Joint) -> float:
        outer, inner = (mass(replace(s, size=o.bolts[i][1])) for s, i in zip(M.arm_bolts(), (-1, 0), strict=True))
        return len(P.QUADS) * (outer + inner)

    def posts(o: AN.Joint) -> float:
        if o.bolts[0][1] == "M3":
            return C.masses()["posts"]
        flats, bore = POST_M4
        return len(P.QUADS) * ALUMINIUM * (0.866 * flats**2 - pi * bore**2 / 4) * L.BAY_H

    return sum(f(j) - f(FIRST) for f in (plates, steel, posts))


def table() -> list[dict]:
    out = []
    for name, j in OPTIONS.items():
        side, up = ([f(clamped=c, held=j)[0] for c in (False, True)] for f in (AN.f_side_joint, AN.f_up_joint))
        ok = side[0] >= AN.SIDE_MIN and up[0] >= AN.UP_MIN
        out.append({"name": name, "side": side, "up": up, "grams": None if j is V12 else grams(j), "ok": ok})
    return out


SLEEVES = {"M3": 5.0, "M4": 7.0}  # mm outside: a metal sleeve over each arm bolt, through both plates and the arm


def helped() -> dict[str, tuple]:
    """v2.0's first joint with what may be added to its holes, each at its best: {what: (N sideways, N up)}, bolts free
    to tilt. None of it changes the plates at the stack bolts, only how much the arm bolts pass into them."""
    found = {}

    def judge(what: str, clamped: bool = False) -> None:
        found[what] = tuple(f(clamped=clamped, held=FIRST)[0] for f in (AN.f_side_joint, AN.f_up_joint))

    judge("washers that hold every head square", clamped=True)
    plain = AN.bolt

    def in_a_hard_arm(size, side, clamped, bearing=AN.BEARING[0], t=None, arm=None):
        """The bolt stands in the arm as in steel: it can only bend at the arm's face, and the plate's wall gives."""
        d, area = AN.BOLTS[size]
        stretch, _breaks = AN.GRADES[AN.ARM_GRADE]
        bends = stretch * sqrt(4 * area / pi) ** 3 / 6 / (d * bearing)
        return min(t, sqrt(2 * t**2 + 4 * bends) - t) * d * bearing, "the bolt bends at the arm's face"

    bolts, bores = dict(AN.BOLTS), dict(AN.BORES)
    try:
        AN.bolt = in_a_hard_arm
        judge("bushings in the arm, as hard as can be")
        AN.bolt = plain
        AN.BOLTS.update({size: (d, bolts[size][1]) for size, d in SLEEVES.items()})
        AN.BORES.update(SLEEVES)
        judge("sleeves through plates and arm, bonded into all three")
    finally:
        AN.bolt = plain
        AN.BOLTS.update(bolts)
        AN.BORES.update(bores)
    return found


if __name__ == "__main__":
    print(f"wanted, bolts free to tilt: {AN.SIDE_MIN:g} N sideways, {AN.UP_MIN:g} N up")
    print(f"{'':48s} {'side N':>13s} {'up N':>11s} {'more g':>7s}")
    for r in table():
        ends = [" to ".join(f"{n:.0f}" for n in r[k]) for k in ("side", "up")]
        more = "" if r["grams"] is None else f"{r['grams']:+.1f}"
        print(f"{r['name']:48s} {ends[0]:>13s} {ends[1]:>11s} {more:>7s}  {'passes' if r['ok'] else 'fails'}")
    print("\nv2.0's first joint, with something in its holes, each at its best and the bolts free to tilt otherwise:")
    for what, (side, up) in helped().items():
        print(f"{what:56s} {side:6.0f} N sideways {up:6.0f} N up")
