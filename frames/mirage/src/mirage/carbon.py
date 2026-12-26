"""The carbon of an Armor Line frame: four arms from one cut file, an 8 mm core between their roots, a floor
and a clamp plate over both, and a deck on four hex posts.

  - One arm for the whole line: its shape is in this file, not in a frame's layout. It is symmetric, so it has no
    left, right, front or rear, and a broken one comes off without touching the stack.
  - The arms butt against the core. Every arm is held by its two bolts between the floor and the clamp plate; the
    four stack bolts hold the core between the same two plates.
  - Floor, clamp plate and core are cut with the weave along the arms: their drawings are turned by PLATE_WEAVE,
    and so is the plate when it is laid on the sheet. Every cut file has its fibres along X and Y.

What differs from frame to frame (the body's plan, the deck, the screws at nose and tail) comes from layout.py,
the arms' directions from params.py. Millimetres, same datum as those two."""

from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import atan2, degrees, hypot

from build123d import Kind, Part, Plane, Rot, Sketch, extrude, mirror, offset

from . import gear as G
from . import layout as L
from . import params as P
from .hardware import Post, overlap, post_body
from .shapes import cyl, disc, poly, prism, rect, slot, soften, whole, without_dust

Row = tuple[str, bool, str]
RHO = 1.55e-3  # g/mm3, carbon plate
RHO_POST = 2.7e-3  # aluminium
EPS = 1e-3

# ---- the arm, along its own axis -----------------------------------------------------------------------------
U_ROOT = 27.0  # the core's end; the arm starts ROOT_GAP further out
ROOT_GAP = 0.3
U_CLAMP = 89.0  # tips of the floor's and the clamp plate's ears; the arm tapers from here
U_PAD = 16.0  # the taper ends this far short of the motor
W_CLAMP = 26.0
W_MIN = 15.0
PAD_D = 35.6
TOE = (2.0, 8.0)  # the tab beyond the pad that the boot hooks on: reach, width
ARM_ROUND = 1.6
MOTOR_SLOT = (8.0, 9.5)  # half the motor's hole pattern: 16 x 16 to 19 x 19
MOTOR_BORE = 8.4
PAD_WINDOWS = (11.0, 9.0)  # four lightening holes: radius, diameter. A gram here counts whole in the arm's mode
WEIGHT_SLOT = (47.5, 71.5, 9.0)  # between the two arm bolts, on the neutral line: ends of its centre line, width

# ---- the plates ------------------------------------------------------------------------------------------------
CORE_IN = -2.0  # the strips along the arms start this far past the centre, so the four of them join
CORE_BORE = 34.0
CORE_RIM = 2.2  # carbon left round the bore: where two arms point far apart, the core is narrower than that
CORE_ROUND, FLOOR_ROUND, CLAMP_ROUND, DECK_ROUND = 3.0, 3.0, 6.0, 3.0
DECK_WINDOW_ROUND = 4.0
D_M3, D_M4 = 3.2, 4.2
D_NUT = 8.0  # the deck's holes over the stack's nuts: the socket goes through
ARM_BOLTS = ((L.U_BOLT, D_M3, "arm inner"), (L.U_BOLT2, D_M4, "arm outer"))  # station, hole, name
PLATE_WEAVE = 45.0  # degrees from the nose's axis to the fibres of floor, clamp plate and core
WEAVE_MAX = 7.0  # degrees between an arm and the fibres of any plate that carries it
MIN_WEB = 2.0
MIN_RING = 1.2  # carbon all round every screw hole


def arm_width(u: float) -> float:
    """Full width under the clamp plate's ears, then a straight taper to the motor pad."""
    a, b = U_CLAMP, L.U_MOTOR - U_PAD
    if u <= a:
        return W_CLAMP
    if u >= b:
        return W_MIN
    return W_CLAMP + (W_MIN - W_CLAMP) * (u - a) / (b - a)


def axis(quad: str) -> float:
    """An arm's direction, degrees from +X."""
    x, y = P.arm_dir(quad)
    return degrees(atan2(y, x))


@lru_cache(maxsize=1)
def _plan() -> tuple[list, list, list]:
    """The plan curve's points and slopes: a monotone cubic, so it never bulges between two points."""
    ys, bs = ([p[i] for p in L.HALF] for i in (0, 1))
    h = [b - a for a, b in zip(ys, ys[1:], strict=False)]
    d = [(b - a) / step for a, b, step in zip(bs, bs[1:], h, strict=False)]
    m = [d[0], *(0.0 for _ in d[1:]), d[-1]]
    for i in range(1, len(d)):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return ys, bs, m


def half_width(y: float) -> float:
    """Half the body's width at y: the outside of the canopy and the tail pod."""
    ys, bs, m = _plan()
    i = min(max(bisect_right(ys, y) - 1, 0), len(ys) - 2)
    h = ys[i + 1] - ys[i]
    t = (y - ys[i]) / h
    return (
        (2 * t**3 - 3 * t**2 + 1) * bs[i]
        + (t**3 - 2 * t**2 + t) * h * m[i]
        + (3 * t**2 - 2 * t**3) * bs[i + 1]
        + (t**3 - t**2) * h * m[i + 1]
    )


# ---- holes: every one of them belongs to a screw, and is cut and checked from this one list ---------------------
@dataclass(frozen=True)
class Hole:
    at: tuple[float, float]
    d: float
    screw: str  # the group of screws that uses it


def stack_holes() -> list[tuple[float, float]]:
    h = L.STACK / 2
    return [(sx * h, sy * h) for sx in (1, -1) for sy in (1, -1)]


def _stack() -> list[Hole]:
    return [Hole(xy, D_M3, "stack") for xy in stack_holes()]


def _arms() -> list[Hole]:
    return [Hole(P.on_arm(q, u), d, s) for q in P.QUADS for u, d, s in ARM_BOLTS]


def holes() -> dict[str, list[Hole]]:
    """{plate: its screw holes, as it sits on the aircraft}. Not in the list: the motor's slots, and the deck's
    holes over the stack's nuts, which no screw passes."""
    return {
        "core": _stack(),
        "floor": _stack()
        + _arms()
        + [Hole(xy, D_M3, "pod") for xy in L.POD_SCREWS]
        + [Hole(xy, D_M3, "nose") for xy in L.NOSE_SCREWS],
        "clamp": _stack() + _arms(),
        "deck": [Hole(P.on_arm(q, L.U_BOLT), D_M3, "deck") for q in P.QUADS],
        **{f"arm_{q}": [Hole(P.on_arm(q, u), d, s) for u, d, s in ARM_BOLTS] for q in P.QUADS},
    }


def _drill(face: Sketch, plate: str) -> Sketch:
    for h in holes()[plate]:
        face -= disc(h.at, h.d)
    return face


# ---- outlines ---------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def arm_outline() -> Sketch:
    """The arm as it is cut: along +X from the stack's centre, holes and all."""
    um = L.U_MOTOR
    us = (U_ROOT + ROOT_GAP, U_CLAMP, um - U_PAD, um)
    f = poly([(u, arm_width(u) / 2) for u in us] + [(u, -arm_width(u) / 2) for u in reversed(us)])
    f += disc((um, 0.0), PAD_D)
    f += rect(um + PAD_D / 4, -TOE[1] / 2, um + PAD_D / 2 + TOE[0], TOE[1] / 2)
    f = soften(f, ARM_ROUND)
    for u, d, _s in ARM_BOLTS:
        f -= disc((u, 0.0), d)
    f -= disc((um, 0.0), MOTOR_BORE)
    a, b = MOTOR_SLOT
    for s in (1, -1):
        for t in (1, -1):
            f -= slot((um + s * a, t * a), (um + s * b, t * b), D_M3)
    r, d = PAD_WINDOWS
    for x, y in ((r, 0.0), (-r, 0.0), (0.0, r), (0.0, -r)):
        f -= disc((um + x, y), d)
    u0, u1, w = WEIGHT_SLOT
    f -= slot((u0, 0.0), (u1, 0.0), w)
    return f


def strips(u1: float) -> Sketch:
    """Four strips as wide as the arms' roots, from the centre out to u1."""
    out = None
    for q in P.QUADS:
        s = Rot(0, 0, axis(q)) * rect(CORE_IN, -W_CLAMP / 2, u1, W_CLAMP / 2)
        out = s if out is None else out + s
    return out


@lru_cache(maxsize=1)
def floor_outline() -> Sketch:
    """The body's plan, inside the canopy's wall, with an ear along each arm."""
    y0, y1 = L.FLOOR_Y
    n = round((y1 - y0) / 4.0)
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    side = [(half_width(y) - L.WALL - L.GAP, y) for y in ys]
    return soften(poly(side + [(-x, y) for x, y in reversed(side)]) + strips(U_CLAMP), FLOOR_ROUND)


@lru_cache(maxsize=1)
def deck_outline() -> Sketch:
    """The lid's edge, without its holes: the canopy's roof opening follows it."""
    half = [(0.0, L.DECK_HALF[0][1]), *L.DECK_HALF, (0.0, L.DECK_HALF[-1][1])]
    return soften(poly(whole(half)), DECK_ROUND)


# ---- the parts --------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Plate:
    name: str
    face: Sketch  # as it sits on the aircraft
    thickness: float
    z: float
    count: int = 1
    weave: float = 0.0  # degrees from +X to the plate's fibres on the aircraft
    drawn: Sketch | None = None  # the cut file's face, when it is drawn first and placed afterwards

    @property
    def cut_face(self) -> Sketch:
        """The cut file: turned so that the sheet's fibres run along X and Y, without arcs too short to cut."""
        if self.drawn is not None:
            return without_dust(self.drawn)
        return without_dust(Rot(0, 0, -self.weave) * self.face if self.weave else self.face)

    @property
    def stem(self) -> str:
        return f"{self.name}_{self.thickness:g}mm_x{self.count}_weave0"

    @property
    def mass(self) -> float:
        return self.face.area * self.thickness * RHO

    def solid(self) -> Part:
        """One piece as it comes off the sheet."""
        return extrude(self.cut_face, amount=self.thickness)

    def placed(self) -> Part:
        return prism(self.face, self.z, self.z + self.thickness)


@lru_cache
def arm(quad: str = "front_right") -> Plate:
    a = axis(quad)
    return Plate("arm", Rot(0, 0, a) * arm_outline(), L.T_ARM, L.Z_ARM, 4, a, arm_outline())


@lru_cache(maxsize=1)
def core() -> Plate:
    """Fills the sandwich between the arms' roots, and stays clear of every root where the arms are not in line."""
    f = soften(strips(U_ROOT), CORE_ROUND)
    bore, room = disc((0.0, 0.0), CORE_BORE), offset(f, -CORE_RIM, kind=Kind.ARC)
    if (bore - room).area > EPS:
        bore = soften(bore & room, 1.0)
    f -= bore
    side = W_CLAMP / 2 + ROOT_GAP
    for q in P.QUADS:
        f -= Rot(0, 0, axis(q)) * rect(U_ROOT, -side, U_ROOT + 30.0, side)
    return Plate("core", _drill(f, "core"), L.T_ARM, L.Z_ARM, weave=PLATE_WEAVE)


@lru_cache(maxsize=1)
def floor() -> Plate:
    f = _drill(floor_outline(), "floor")
    for p0, p1, w in L.FLOOR_SLOTS:
        f -= slot(p0, p1, w)
    return Plate("floor", f, L.T_BOTTOM, 0.0, weave=PLATE_WEAVE)


@lru_cache(maxsize=1)
def clamp() -> Plate:
    """No window in the middle, here or in the floor: that carbon is what holds the arms' roots level."""
    return Plate(
        "clamp", _drill(soften(strips(U_CLAMP), CLAMP_ROUND), "clamp"), L.T_CLAMP, L.Z_CLAMP, weave=PLATE_WEAVE
    )


@lru_cache(maxsize=1)
def deck() -> Plate:
    f = deck_outline() - soften(rect(*L.DECK_WINDOW), DECK_WINDOW_ROUND)
    for xy in stack_holes():
        f -= disc(xy, D_NUT)
    f = _drill(soften(f, 1.0), "deck")  # the window runs into the rear nut holes: no sharp points where they meet
    length, w = L.STRAP_SLOT
    run = (length - w) / 2
    for sx in (1, -1):
        for y in L.STRAP_Y:
            f -= slot((sx * L.STRAP_X, y - run), (sx * L.STRAP_X, y + run), w)
    return Plate("deck", f, L.T_DECK, L.Z_DECK)


PLATES = {"arm": arm, "core": core, "floor": floor, "clamp": clamp, "deck": deck}


def posts() -> list[Post]:
    """The hex posts between the clamp plate and the deck, one over each inner arm bolt."""
    return [Post(f"post_{q}", "M3", (*P.on_arm(q, L.U_BOLT), L.Z_FLOOR), (0.0, 0.0, 1.0), L.BAY_H) for q in P.QUADS]


@lru_cache(maxsize=1)
def build() -> dict[str, tuple[Part, str]]:
    """{name: (solid, material)}, everything in its place."""
    out = {n: (PLATES[n]().placed(), "carbon") for n in ("floor", "core", "clamp", "deck")}
    out |= {f"arm_{q}": (arm(q).placed(), "carbon") for q in P.QUADS}
    out |= {p.name: (post_body(p), "aluminium") for p in posts()}
    for name, (part, _m) in out.items():
        part.label = name
    return out


def parts() -> dict[str, Part]:
    return {n: p for n, (p, _m) in build().items()}


def masses() -> dict[str, float]:
    """Grams: one of each plate, then the carbon and the posts of the whole frame."""
    one = {n: make().mass for n, make in PLATES.items()}
    carbon = sum(PLATES[n]().count * m for n, m in one.items())
    return {**one, "carbon": carbon, "posts": sum(post_body(p).volume for p in posts()) * RHO_POST}


# ---- checks -------------------------------------------------------------------------------------------------------
def web(face: Sketch) -> float:
    """The narrowest carbon between any two edges that do not meet: hole to hole and hole to rim."""
    f = face.faces()[0]
    wires = [f.outer_wire(), *f.inner_wires()]
    return min((a.distance_to(b) for a, b in combinations(wires, 2)), default=float("inf"))


def ring_missing(part: Part, hole: Hole, z0: float, z1: float) -> tuple[float, float]:
    """(carbon left in the hole, share of the MIN_RING wall round it that is not there)."""
    pin = cyl(*hole.at, z0 - 1, z1 + 1, hole.d - 0.02)
    wall = cyl(*hole.at, z0, z1, hole.d + 2 * MIN_RING) - cyl(*hole.at, z0 - 1, z1 + 1, hole.d + 0.02)
    return overlap(part, pin), 1.0 - overlap(part, wall) / wall.volume


def off_weave(weave: float, arms: list[float]) -> float:
    """The worst angle between an arm and the nearest fibres of a 0/90 plate, degrees."""
    return max(abs((a - weave + 45.0) % 90.0 - 45.0) for a in arms)


def weaves(plates: dict | None = None) -> dict[str, float]:
    """{plate: how far its fibres run off the arms it carries}. The deck carries none."""
    every = [axis(q) for q in P.QUADS]
    plates = {n: PLATES[n]() for n in ("floor", "core", "clamp")} if plates is None else plates
    out = {n: off_weave(p.weave, every) for n, p in plates.items()}
    return out | {f"arm_{q}": off_weave(arm(q).weave, [axis(q)]) for q in P.QUADS}


def one_arm_file() -> tuple[bool, str]:
    """Every arm on the quad is the one cut file, whichever way up and wherever it goes."""
    cut = PLATES["arm"]()
    bad = []
    flip = mirror(cut.cut_face, Plane.XZ)
    if (cut.cut_face - flip).area + (flip - cut.cut_face).area > 0.01:
        bad.append("not symmetric: a left and a right arm")
    for q in P.QUADS:
        back = Rot(0, 0, -axis(q)) * arm(q).face
        if (back - cut.cut_face).area + (cut.cut_face - back).area > 0.01:
            bad.append(q)
    if cut.count != len(P.QUADS):
        bad.append(f"cut x{cut.count}")
    return not bad, "; ".join(bad) or f"{cut.stem}, {cut.mass:.1f} g each"


def tip_gap() -> float:
    return min(hypot(a[0] - b[0], a[1] - b[1]) for a, b in combinations(L.MOTORS.values(), 2)) - P.PROP_D


def checks() -> list[Row]:
    """The skeleton: solids, overlaps, holes, webs, weave, one arm file, prop discs, gear and mass."""
    rows: list[Row] = []
    built = parts()
    for name, part in built.items():
        n = len(part.solids())
        rows.append((f"{name}: one valid solid", n == 1 and part.is_valid, f"{n} solid(s), {part.volume:.0f} mm3"))
    hits = [(a, b, round(v, 3)) for (a, x), (b, y) in combinations(built.items(), 2) if (v := overlap(x, y)) > EPS]
    rows.append(("no two skeleton parts overlap", not hits, str(hits or "none")))
    bad, count = [], 0
    for name, hs in holes().items():
        plate = PLATES["arm" if name.startswith("arm_") else name]()
        for h in hs:
            count += 1
            left, missing = ring_missing(built[name], h, plate.z, plate.z + plate.thickness)
            if left > EPS or missing > 1e-3:
                x, y = h.at
                bad.append(f"{name}, {h.screw} at ({x:.1f}, {y:.1f}): {100 * missing:.1f} % of the wall gone")
    label = f"every screw hole is open, with {MIN_RING:g} mm of carbon round it"
    rows.append((label, not bad, "; ".join(bad) or f"{count} holes"))
    for name, make in PLATES.items():
        w = web(make().face)
        rows.append((f"{name}: narrowest web at least {MIN_WEB:g} mm", w >= MIN_WEB - 1e-6, f"{w:.2f} mm"))
    off = weaves()
    worst = max(off, key=off.get)
    label = f"fibres within {WEAVE_MAX:g} deg of every arm"
    rows.append((label, off[worst] <= WEAVE_MAX, f"{off[worst]:.1f} deg at worst ({worst})"))
    rows.append(("four arms from one cut file", *one_arm_file()))
    gap = tip_gap()
    rows.append(("props clear each other", gap >= P.TIP_GAP_MIN, f"{gap:.1f} mm between tips"))
    discs = {f"prop {q}": G.keepout(xy) for q, xy in L.MOTORS.items()}
    gear = {n: p for n, (p, _c, _o) in G.build().items()} | {"camera": G.camera_sweep()}
    label = f"the skeleton stays {P.PROP_MARGIN:g} mm outside every prop disc"
    for text, solids in ((label, discs), ("the skeleton is clear of all the gear", gear)):
        hits = [(a, b, round(v, 2)) for a, x in built.items() for b, y in solids.items() if (v := overlap(x, y)) > EPS]
        rows.append((text, not hits, str(hits or "clear")))
    m = masses()
    total = m["carbon"] + m["posts"]
    rows.append(
        (
            f"skeleton under {L.SKELETON_LIMIT:g} g",
            total <= L.SKELETON_LIMIT,
            f"{m['carbon']:.1f} g carbon + {m['posts']:.1f} g posts = {total:.1f} g",
        )
    )
    return rows
