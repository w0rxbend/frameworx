"""Checks of the skeleton as modelled, and of the skin as a whole. Every row is (name, passed, detail)."""

from itertools import combinations
from math import atan2, degrees, hypot
from weakref import WeakKeyDictionary

import numpy as np
from build123d import Box, Keep, Plane, Pos, extrude

from . import carbon as C
from . import gear as G
from . import geometry as GEO
from . import params as P

Row = tuple[str, bool, str]
EPS = 1e-3
CARBON = C.RHO  # g / mm3
ALUMINIUM = 2.7e-3
PETG = 1.27e-3  # printed solid: an upper bound
TPU = 1.21e-3
MIN_WEB = GEO.MIN_WEB
MASS_LIMIT = 140.0  # g of carbon, spacers, standoffs and glue: the 5" engine allowed 105 g; a 7" with 145 mm arms and a
# 290 mm wheelbase carries ~30 % more plate. Typical open 7" long-range frames run 140-180 g of carbon.


# The skin's shells have up to a thousand faces, and a boolean against one meets them all. Each big part is cut
# once into blocks of a few dozen faces, and an overlap with a small part is the sum over the few blocks near it.
_BOXES: WeakKeyDictionary = WeakKeyDictionary()
_BLOCKS: WeakKeyDictionary = WeakKeyDictionary()
BLOCK_FACES, FEW = 60, 3


def _corners(shape) -> tuple:
    b, m = shape.bounding_box(optimal=False), 0.1
    return (b.min.X - m, b.min.Y - m, b.min.Z - m, b.max.X + m, b.max.Y + m, b.max.Z + m)


def box_of(shape) -> tuple:
    """A box round a shape, loose by 0.1 mm at least and measured once: an exact one round the top shell takes
    seconds, and this one only sorts out the pairs that cannot meet."""
    if shape not in _BOXES:
        _BOXES[shape] = _corners(shape)
    return _BOXES[shape]


def _apart(A: tuple, B: tuple) -> bool:
    return any(A[i + 3] < B[i] or B[i + 3] < A[i] for i in range(3))


def _split(solid, depth: int = 6) -> list:
    """Halved across the longer way, then again, until the pieces are small."""
    if depth == 0 or len(solid.faces()) <= BLOCK_FACES:
        return [solid]
    x0, y0, _z0, x1, y1, _z1 = _corners(solid)
    planes = [  # a hair off the middle, where the model has faces of its own
        (x1 - x0, Plane(origin=((x0 + x1) / 2 + 0.0137, 0, 0), z_dir=(1, 0, 0))),
        (y1 - y0, Plane(origin=(0, (y0 + y1) / 2 + 0.0137, 0), z_dir=(0, 1, 0))),
    ]
    for size, plane in sorted(planes, key=lambda p: -p[0]):
        if size > 6.0 and len(pieces := solid.split(plane, Keep.ALL)) > 1:
            return [b for piece in pieces for b in _split(piece, depth - 1)]
    return [solid]


def blocks(shape) -> list:
    """The part as a list of solids with few faces each. Their volumes must add up to the part's own, to the
    0.5 % OCCT's volume of a trimmed spline face is good for; if they do not, the part stays whole."""
    if shape not in _BLOCKS:
        cut = [shape]
        if len(shape.faces()) > 2 * BLOCK_FACES:
            cut = [b for s in shape.solids() for b in _split(s)]
            if abs(sum(b.volume for b in cut) - shape.volume) >= 5e-3 * shape.volume:
                cut = [shape]
        _BLOCKS[shape] = [None if b is shape else b for b in cut]  # a weak dictionary must not hold its own key
    return [shape if b is None else b for b in _BLOCKS[shape]]


def _near(part, box: tuple) -> list:
    """The part's blocks inside a box, or the whole part when the box takes in most of it."""
    if _apart(box_of(part), box):
        return []
    near = [p for p in blocks(part) if not _apart(box_of(p), box)]
    return near if len(near) <= FEW else [part]


def _common(a, b) -> float:
    try:
        r = a & b
    except Exception:  # noqa: BLE001 - OCCT throws on some touching-only contacts
        return 0.0
    v = float(r.volume) if r is not None else 0.0
    if v <= EPS:
        return 0.0
    # now and then OCCT hands back the whole of the smaller part for two that do not even touch: a part that
    # is all inside the other one has its skin there too
    small, big = sorted((a, b), key=lambda p: p.volume)
    return 0.0 if v > 0.99 * small.volume and skin_inside(small, big) < 0.25 else v


def skin_inside(small, big) -> float:
    """The share of a part's surface that lies inside another one, by nine points on each face. One point alone
    proves nothing: OCCT now and then takes a single corner far outside for one inside."""
    solids, inside, total = big.solids(), 0.0, 0.0
    for face in small.faces():
        points = [face.position_at(u, v) for u in (0.2, 0.5, 0.8) for v in (0.2, 0.5, 0.8)]
        inside += face.area * sum(any(s.is_inside(p) for s in solids) for p in points) / len(points)
        total += face.area
    return inside / total


def overlap(a, b) -> float:
    """Shared volume, mm3."""
    A = _near(a, box_of(b))
    B = _near(b, box_of(a)) if A else []
    return sum(_common(p, q) for p in A for q in B if not _apart(box_of(p), box_of(q)))


def moved(shape, step: tuple):
    """The shape moved by a step, and its blocks with it."""
    out = shape.translate(step)
    if len(cut := blocks(shape)) > 1:
        _BLOCKS[out] = [b.translate(step) for b in cut]
    return out


def bites(a, b, least: float) -> bool:
    """Whether two parts share at least this much volume: block by block, and no further than it takes."""
    got = 0.0
    if _apart(box_of(a), box_of(b)):
        return False
    for p in blocks(a):
        if _apart(box_of(p), box_of(b)):
            continue
        for q in blocks(b):
            if not _apart(box_of(p), box_of(q)) and (got := got + _common(p, q)) >= least:
                return True
    return False


def bore(part, xy, d: float, z0: float, z1: float) -> tuple[bool, str]:
    pin = GEO.cyl(*xy, z0, z1, d)
    ring = GEO.cyl(*xy, z0, z1, d + 2.4) - GEO.cyl(*xy, z0 - 1, z1 + 1, d + 0.4)
    inside, around = overlap(part, pin), overlap(part, ring)
    return inside < EPS and around > EPS, f"{inside:.3f} mm3 in the bore, {around:.1f} mm3 round it"


def plate_web(face) -> float:
    f = face.faces()[0]
    wires = [f.outer_wire(), *f.inner_wires()]
    best = float("inf")
    for a, b in combinations(wires, 2):
        A, B = a.bounding_box(), b.bounding_box()
        if A.min.X - B.max.X > best or B.min.X - A.max.X > best or A.min.Y - B.max.Y > best or B.min.Y - A.max.Y > best:
            continue
        best = min(best, a.distance_to(b))
    return best


def carbon_mass() -> tuple[float, float]:
    b = GEO.build()
    c = sum(p.volume * CARBON for p, m in b.values() if m == "carbon")
    a = sum(p.volume * ALUMINIUM for p, m in b.values() if m == "aluminium")
    return c, a


def frame_checks() -> list[Row]:
    rows: list[Row] = []
    parts = GEO.parts()
    for name, part in parts.items():
        n = len(part.solids())
        rows.append((f"{name}: one valid solid", n == 1 and part.is_valid, f"{n} solid(s), {part.volume:.0f} mm3"))
    hits = [(a, b, round(v, 3)) for (a, pa), (b, pb) in combinations(parts.items(), 2) if (v := overlap(pa, pb)) > EPS]
    rows.append(("no two skeleton parts overlap", not hits, str(hits or "none")))

    upper, lower, deck = parts["upper_skin"], parts["lower_skin"], parts["deck"]
    bad = []

    def holed(name, part, xy, d, z0, z1):
        ok, det = bore(part, xy, d, z0 + 0.01, z1 - 0.01)
        if not ok:
            bad.append(f"{name} {xy}: {det}")

    motors = [xy for q in P.QUADS for xy in C.motor_screws(q)]
    for xy in GEO.stack_holes() + list(P.HULL_SCREWS) + motors:
        holed("upper skin", upper, xy, 3.0, P.Z_UPPER, P.Z_PLATE)
    for xy in C.small_holes():
        holed("upper skin", upper, xy, 2.0, P.Z_UPPER, P.Z_PLATE)
    for xy in GEO.stack_holes():
        holed("lower skin", lower, xy, 3.0, P.Z_BOX, P.Z_WEB)
    for xy in P.STANDOFFS:
        holed("deck", deck, xy, 3.0, P.Z_DECK, P.Z_FLAT)
    rows.append(
        (
            "every bolt has its hole, walled round",
            not bad,
            "; ".join(bad) or "stack, deck, hull, motors, cradles, VTX tray",
        )
    )

    gaps = [hypot(a[0] - b[0], a[1] - b[1]) - P.PROP_D for a, b in combinations(P.MOTORS.values(), 2)]
    rows.append(("props clear each other", min(gaps) >= P.TIP_GAP_MIN, f"{min(gaps):.1f} mm between tips"))
    lolly = G.lollipop()
    for q, xy in P.MOTORS.items():
        k = G.keepout(xy)
        inside = {n: round(v, 2) for n, p in parts.items() if (v := overlap(p, k)) > EPS}
        rows.append((f"prop {q}: skeleton {P.PROP_MARGIN} mm outside its disc", not inside, str(inside or "clear")))
        v = overlap(lolly, k)
        rows.append((f"prop {q}: clear of the lollipop antenna", v < EPS, f"{v:.2f} mm3"))

    gear = G.build()
    probes = {
        "4-in-1 ESC": gear["esc"][0],
        "flight controller": gear["fc"][0],
        "receiver": gear["rx"][0],
        "Rush Tank Max Solo in the tail": gear["vtx"][0],
        f"camera {G.TILT[0]:g}-{G.TILT[1]:g} deg": G.camera_sweep(),
        **{f"{name} on the deck": G.battery(size) for name, size in G.PACKS.items()},
        "the ESC's big capacitor": gear["capacitor"][0],
        "LED strip behind the light bar": gear["led"][0],
        "battery lead": gear["lead"][0],
        "mated XT60 behind the pack": gear["xt60"][0],
    }
    for label, probe in probes.items():
        inside = {n: round(v, 2) for n, p in parts.items() if (v := overlap(p, probe)) > EPS}
        rows.append((f"{label} fits the skeleton", not inside, str(inside or "clear")))

    v = overlap(gear["led"][0], G.camera_sweep())
    rows.append(("LED strip clear of the camera's sweep", v < EPS, f"{v:.3f} mm3"))
    c, a = carbon_mass()
    g = sum(C.glue().values())
    rows.append(
        (
            f"skeleton mass, glue included, under {MASS_LIMIT:g} g",
            c + a + g < MASS_LIMIT,
            f"{c:.1f} g carbon + {a:.1f} g spacers and standoffs + {g:.1f} g glue = {c + a + g:.1f} g",
        )
    )
    return rows


def frame_mass() -> dict[str, float]:
    """Grams of the whole frame without its electronics, prints solid."""
    from . import accessories as ACC
    from . import fastening as FS

    printed = sum(ACC.grams(a) * a.qty for a in ACC.assembly())
    out = {
        "carbon": carbon_mass()[0],
        "glue": sum(C.glue().values()),
        "hardware": FS.hardware_mass(),
        "prints": printed,
    }
    return out | {"frame": sum(out.values())}


MIN_ROUND = 1.0  # mm: the smallest inside corner of a cut part, half a 2 mm bit
HEAD_ROOM = 0.25  # mm from a motor screw's head to the web beside it
KEY_ROOM = 0.25  # mm round a head or a key on its way through the lower skin
SLEEVE_ROOM = 0.3  # mm round the maker's sleeve on a motor's leads
PROUD = 0.1  # mm a tab may stand over its skin


def motor_circle(face, quad: str = P.QUADS[0]) -> list[tuple[float, float]]:
    """(distance from the motor's axis, angle to the arm in degrees) of every screw hole that a skin has on a pad."""
    out = []
    mx, my = P.MOTORS[quad]
    dx, dy = P.arm_dir(quad)
    for w in face.faces()[0].inner_wires():
        b = w.bounding_box()
        x, y = b.center().X - mx, b.center().Y - my
        if len(w.edges()) == 1 and 0.1 < hypot(x, y) < P.PAD_D / 2:
            out.append((hypot(x, y), degrees(atan2(x * -dy + y * dx, x * dx + y * dy)) % 90.0))
    return out


def box_checks() -> list[Row]:
    """The glued box: can it be cut and put together, does the maker's motor fit it, and is it closed?"""
    from . import covers as K
    from .hardware import SIZES

    rows: list[Row] = []
    plates = {n: make() for n, make in GEO.PLATES.items()}
    found = {n: C.narrowest_web_carbon(p.face) if n == "web" else plate_web(p.face) for n, p in plates.items()}
    thin = [n for n, w in found.items() if w < MIN_WEB - 1e-6]
    rows.append(
        (
            f"no carbon narrower than {MIN_WEB:g} mm in any cut part",
            not thin,
            ", ".join(f"{n} {w:.2f}" for n, w in found.items()),
        )
    )
    left = {n: C.left_standing(p.face) for n, p in plates.items()}
    rows.append(
        (
            f"no inside corner under R{MIN_ROUND:g}: a {P.CUTTER:g} mm bit cuts every part",
            max(left.values()) < 0.01,
            ", ".join(f"{n} {max(v, 0.0):.3f} mm2 left standing" for n, v in left.items()),
        )
    )
    # the webs as the bit leaves them, in the skins
    skins = {n: GEO.parts()[n] for n in ("lower_skin", "upper_skin")}
    cut = extrude(C.as_cut(plates["web"].face), amount=P.T_WEB / 2, both=True)
    bad, reach = [], []
    for q in P.QUADS:
        for s in (1, -1):
            w = cut.moved(C.web_place(q, s))
            b = w.bounding_box()
            reach.append((b.min.Z, b.max.Z))
            bad += [f"{q} {s} in the {n}: {v:.2f} mm3" for n, k in skins.items() if (v := overlap(w, k)) > EPS]
            gap = max(w.distance_to(k) for k in skins.values())
            bad += [f"{q} {s} stands {gap:.2f} mm off a skin"] if gap > 0.02 else []
    lo, hi = min(r[0] for r in reach), max(r[1] for r in reach)
    short = max(r[0] for r in reach) > P.Z_BOX + 1e-3 or min(r[1] for r in reach) < P.Z_PLATE - 1e-3
    flush = lo >= P.Z_BOX - PROUD and hi <= P.Z_PLATE + PROUD and not short
    n = sum(len(t) for t in C.tabs().values())
    rows.append(
        (
            "every tab sits in its slot, through the whole skin and flush, every web flat on both skins",
            not bad and flush,
            "; ".join(bad) or f"{n} tabs on each of {plates['web'].count} webs; they reach Z {lo:.2f} and {hi:.2f}",
        )
    )
    webs = C.webs()
    order = ("front_right", "front_left", "rear_left", "rear_right")
    gaps = [
        webs[f"web_{a}_left"].distance_to(webs[f"web_{b}_right"])
        for a, b in zip(order, order[1:] + order[:1], strict=True)
    ]
    rows.append(
        (
            "the webs close the box round the hub",
            max(gaps) <= 0.3,
            f"neighbours' corners at most {max(gaps):.2f} mm apart",
        )
    )
    past = past_the_screws()
    rows.append(("and run on past the motor's outer screws", past >= 1.0, f"{past:.2f} mm"))
    off = [abs((plates[n].weave - degrees(atan2(*reversed(P.arm_dir(q))))) % 90.0) for n in skins for q in P.QUADS]
    off = max(min(d, 90.0 - d) for d in off)
    stems = [p.stem for p in plates.values()]
    rows.append(
        (
            "the skins' fibres run along the arms, the webs' at 45 degrees to them",
            off <= 1.0 and plates["web"].weave == 45.0 and all(s.endswith("_weave0") for s in stems),
            f"skins {off:.1f} degrees off, webs at {plates['web'].weave:g}; every cut file is weave0",
        )
    )
    holes = {n: motor_circle(plates[n].face, q) for n in skins for q in P.QUADS}
    fits = all(
        len(h) == 4 and all(abs(r - P.MOTOR_CIRCLE / 2) <= 0.1 and abs(a - 45.0) < 0.5 for r, a in h)
        for h in holes.values()
    )
    sample = holes["upper_skin"]
    rows.append(
        (
            f"the pads fit the motor's own holes: four on a {P.MOTOR_CIRCLE:g} mm circle, 45 degrees off its leads",
            fits,
            "circles of " + ", ".join(f"{2 * r:.1f}" for r, _a in sample) + " mm in both skins",
        )
    )
    q = P.QUADS[0]
    mine = {n: w for n, w in webs.items() if q in n}
    head = SIZES["M3"].heads["button"]
    room = min(
        GEO.cyl(*xy, P.Z_UPPER - head[1], P.Z_UPPER, head[0]).distance_to(w)
        for xy in C.motor_screws(q)
        for w in mine.values()
    )
    rows.append(("the motor screws' heads clear the webs", room >= HEAD_ROOM, f"{room:.2f} mm"))
    ways = [(xy, head[0]) for xy in C.motor_screws(q)] + [(xy, SIZES["M2"].heads["pan"][0]) for xy in C.key_holes()]
    tight = min(GEO.cyl(*xy, P.Z_BOX, P.Z_WEB, d).distance_to(skins["lower_skin"]) for xy, d in ways)
    rows.append(
        (
            "every head and key passes the lower skin from below",
            tight >= KEY_ROOM - 1e-6,
            f"{tight:.2f} mm round the tightest head",
        )
    )
    inside = [xy for xy in C.small_holes() + list(P.HULL_SCREWS) if between_webs(xy)]
    rows.append(
        (
            "nothing opens into the closed box but the motors' screws and the windows",
            not inside,
            str(inside or "no other screw between the webs"),
        )
    )
    sleeve, cover = K.lead_sleeve(q), K.cover()
    carbon = [skins["upper_skin"], *mine.values()]
    hit = overlap(sleeve, cover) + sum(overlap(sleeve, k) for k in carbon)
    air = sleeve.distance_to(cover) if hit < EPS else 0.0
    rows.append(
        (
            "the maker's sleeve on the motor's leads runs out along the arm, clear of the cover",
            hit < EPS and air >= SLEEVE_ROOM,
            f"{air:.2f} mm" if hit < EPS else f"{hit:.1f} mm3 in the way",
        )
    )
    return rows


def past_the_screws() -> float:
    """mm from the motor's outer screws to the webs' ends, along the arm."""
    return C.web_line()[1] - P.U_MOTOR - max(u for u, _v in C.motor_screws())


def between_webs(xy) -> bool:
    """Whether a point lies between the two webs of an arm."""
    for q in P.QUADS:
        dx, dy = P.arm_dir(q)
        u, v = xy[0] * dx + xy[1] * dy, abs(-xy[0] * dy + xy[1] * dx)
        if u > 0 and v < C.web_v(u) + P.T_WEB / 2 + 1.0:
            return True
    return False


def wall_cuts(part, y: float, z: float) -> list[tuple[float, float]]:
    """Where a thin line along x at (y, z) runs inside the part: [(x0, x1)], joined up across the blocks."""
    line = Pos(0, y, z) * Box(90, 0.01, 0.01)
    spans = []
    for block in blocks(part):
        if not _apart(box_of(block), box_of(line)):
            hit = block & line
            boxes = [sol.bounding_box() for sol in hit.solids()] if hit is not None else []
            spans += [(b.min.X, b.max.X) for b in boxes]
    out: list[tuple[float, float]] = []
    for x0, x1 in sorted(spans):
        if out and x0 - out[-1][1] < 1e-3:
            out[-1] = (out[-1][0], max(x1, out[-1][1]))
        else:
            out.append((x0, x1))
    return out


def skin_checks() -> list[Row]:
    """The printed parts together: does the skin hide the carbon, and is it clear of what it covers?"""
    from . import accessories as ACC
    from . import covers as K
    from . import fastening as FS
    from . import shell as S
    from .hardware import body

    rows: list[Row] = []
    skin = [p for p in ACC.placed().values()]
    share, seen = hidden(skin)
    rows.append(("the skin hides the carbon box from every side", share >= 0.97, seen))
    placed = {n: p.bounding_box().min.Z for n, p in ACC.placed().items()}
    lows = [z for n, z in placed.items() if n.startswith("boot")]
    screws = [body(s).bounding_box().min.Z for s in FS.screws()]
    inside = [p.bounding_box().min.Z for n, (p, _c, _o) in G.build().items() if not n.startswith("prop")]
    others = [z for n, z in placed.items() if not n.startswith("boot")]
    up = min(P.Z_BOX, *screws, *inside, *others) - max(lows)
    # the window is a hole: its lowest edge lies where its tunnel goes through the shell's wall
    window = ((S.TOP.solid() - S.TOP.solid(-P.T_SHELL)) & G.eye()).bounding_box().min.Z
    pipe = K.light_pipe().bounding_box().min.Z
    rows.append(
        (
            "stands on its four legs, everything else at least 10 mm up",
            len(lows) == 4 and max(lows) - min(lows) < 0.01 and up >= 10.0,
            f"legs at Z {lows[0]:.2f}; next lowest {up:.1f} mm up, the camera's window {window - lows[0]:.1f} mm, "
            f"the light bar {pipe - lows[0]:.1f} mm",
        )
    )
    # the ray test reads cut edges as thin; this measures the body shells' walls exactly, by line cuts
    worst = {}
    # the probes stay off the arms' roots, whose walls a line along x meets at a slant
    flank = [(y, z) for y in (-4.0, 4.0) for z in (6.0, 14.0)]
    ends = [(y, z) for y in (-60.0, -50.0, 50.0) for z in (6.0, 12.0, 18.0)]
    high = [(y, z) for y in (-40.0, -30.0, 25.0, 35.0) for z in (21.0, 24.0)]
    below = [(y, z) for y in (-60.0, -4.0, 4.0, 55.0) for z in (1.5, -1.0)]
    for name, part, probes in (("shell_top", S.shell_top(), flank + ends + high), ("hull", K.hull(), below)):
        worst[name] = min(x1 - x0 for y, z in probes for x0, x1 in wall_cuts(part, y, z))
    rows.append(
        (
            f"body shells' side walls at least {P.T_SHELL - 0.15:.2f} mm",
            min(worst.values()) >= P.T_SHELL - 0.15,
            ", ".join(f"{k} {v:.2f} mm" for k, v in worst.items()),
        )
    )
    return rows


LOOKS = (("upper_skin", 4.0), ("lower_skin", -10.75), ("halfway", -3.5))  # which outline, and at which height


def hidden(skin: list) -> tuple[float, str]:
    """(share, text): from points just off both skins' edges and halfway between them, a level look outward, square to
    the edge, has to end on a printed part."""
    from . import printcheck as PC

    mesh = [PC.mesh(p, 0.05, 0.2) for p in skin]
    tris = np.vstack([v[t] for v, t in mesh])
    hits, parts = [0, 0], []
    for name, z in LOOKS:
        face = GEO.outline() if name == "upper_skin" else C.lower_outline()
        near = tris[(tris[:, :, 2].min(1) <= z) & (tris[:, :, 2].max(1) >= z)]
        cuts = np.array([_level_cut(t, z) for t in near])
        a, b = cuts[:, 0], cuts[:, 1]
        got = total = 0
        for e in face.faces()[0].outer_wire().edges():
            for k in range(max(1, int(e.length / 3.0))):
                t = (k + 0.5) / max(1, int(e.length / 3.0))
                p, d = e.position_at(t), e.tangent_at(t)
                n = np.array([d.Y, -d.X])
                if face.faces()[0].is_inside((p.X + 0.05 * n[0], p.Y + 0.05 * n[1], 0.0)):
                    n = -n
                o = np.array([p.X, p.Y]) + 0.01 * n
                # each cut is a short line in the plane: does the look cross it, ahead of the eye?
                sa, sb = ((q - o) @ np.array([-n[1], n[0]]) for q in (a, b))
                cross = (sa > 0) != (sb > 0)
                w = sa[cross] / (sa[cross] - sb[cross])
                ahead = ((a[cross] - o) @ n) * (1 - w) + ((b[cross] - o) @ n) * w
                got, total = got + bool((ahead > 0).any()), total + 1
        parts.append(f"{name.replace('_', ' ')} {got}/{total}")
        hits = [hits[0] + got, hits[1] + total]
    return hits[0] / hits[1], ", ".join(parts)


def _level_cut(tri, z: float) -> list:
    """The two ends of the line in which a triangle crosses this height."""
    out = []
    for p, q in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
        if (p[2] > z) != (q[2] > z):
            out.append((p + (q - p) * (z - p[2]) / (q[2] - p[2]))[:2])
    return out if len(out) == 2 else [np.zeros(2), np.zeros(2)]


def report(title: str, rows: list[Row]) -> bool:
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    failed = sum(1 for r in rows if not r[1])
    print(f"{title}: {len(rows) - failed}/{len(rows)} checks passed")
    return failed == 0
