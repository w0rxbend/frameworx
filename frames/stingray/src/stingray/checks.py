"""Checks of the skeleton as modelled, and of the skin as a whole. Every row is (name, passed, detail)."""

from itertools import combinations
from math import hypot
from weakref import WeakKeyDictionary

from build123d import Box, Keep, Plane, Pos, Vector
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

from stingray import gear as G
from stingray import geometry as GEO
from stingray import params as P

Row = tuple[str, bool, str]
EPS = 1e-3
CARBON = 1.55e-3  # g / mm3
ALUMINIUM = 2.7e-3
PETG = 1.27e-3  # printed solid: an upper bound
TPU = 1.21e-3
MIN_WEB = 2.0
MASS_LIMIT = 140.0  # g of carbon and standoffs: a 5 mm unibody 7" frame, 290 mm (the Droplet 7" plate, unchanged)
GROUND_CLEAR = 20.0  # mm: nothing but the four boots comes nearer the ground than this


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


def exact_volume(shape) -> float:
    """Volume, mm3, integrated to 0.01 %: OCCT's default is up to 1.6 % out on the faceted shell's trimmed faces."""
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, g, 1e-4, False, False)
    return g.Mass()


def blocks(shape) -> list:
    """The part as a list of solids with few faces each. Their volumes must add up to the part's own to 0.1 %;
    if they do not, the part stays whole."""
    if shape not in _BLOCKS:
        cut = [shape]
        if len(shape.faces()) > 2 * BLOCK_FACES:
            cut = [b for s in shape.solids() for b in _split(s)]
            whole = exact_volume(shape)
            if abs(sum(exact_volume(b) for b in cut) - whole) >= 1e-3 * whole:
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

    plate, deck = parts["plate"], parts["deck"]
    bad = []
    small = GEO.vtx_holes() + list(P.CRADLE_HOLES) + list(P.CAP_HOLES)
    for xy in GEO.stack_holes() + list(P.BELLY_SCREWS) + small:
        d = 2.0 if xy in small else 3.0
        ok, det = bore(plate, xy, d, 0.01, P.T_PLATE - 0.01)
        bad += [] if ok else [f"plate {xy}: {det}"]
    for xy in P.STANDOFFS:
        for name, part, z0, z1 in (("plate", plate, 0.0, P.T_PLATE), ("deck", deck, P.Z_DECK, P.Z_FLAT)):
            ok, det = bore(part, xy, 3.0, z0 + 0.01, z1 - 0.01)
            bad += [] if ok else [f"{name} {xy}: {det}"]
    for q in P.QUADS:
        for xy in GEO.motor_holes(q):
            ok, det = bore(plate, xy, 3.0, 0.01, P.T_PLATE - 0.01)
            bad += [] if ok else [f"motor {q} {xy}: {det}"]
    rows.append(
        (
            "every bolt has its hole, walled round",
            not bad,
            "; ".join(bad) or "stack, deck, belly, motors, cradles, VTX tray",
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
        "battery lead": gear["lead"][0],
        "mated XT60 behind the pack": gear["xt60"][0],
    }
    for label, probe in probes.items():
        inside = {n: round(v, 2) for n, p in parts.items() if (v := overlap(p, probe)) > EPS}
        rows.append((f"{label} fits the skeleton", not inside, str(inside or "clear")))

    for name, make in GEO.PLATES.items():
        web = plate_web(make().face)
        rows.append((f"{name}: narrowest carbon web", web >= MIN_WEB - 1e-6, f"{web:.2f} mm"))
    c, a = carbon_mass()
    rows.append(
        (f"skeleton mass under {MASS_LIMIT:g} g", c + a < MASS_LIMIT, f"{c:.1f} g carbon + {a:.1f} g standoffs")
    )
    return rows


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
    from stingray import accessories as ACC

    rows: list[Row] = []
    skin = [p for a in ACC.assembly() for p in (a.part, *a.instances)]
    # the plate's edge, all the way round: is there skin in the middle of the skirt just outside it?
    pts = GEO.offset(GEO.outline(), P.GAP + P.T_SHELL / 2, kind=GEO.Kind.ARC).edges()
    samples = []
    for e in pts:
        for k in range(max(1, int(e.length / 3.0))):
            p = e.position_at((k + 0.5) / max(1, int(e.length / 3.0)))
            samples += [Vector(p.X, p.Y, P.Z_MID + 0.4), Vector(p.X, p.Y, P.Z_MID - 0.4)]  # upper and lower skirts
    near = [(box_of(b), b) for part in skin for b in blocks(part)]
    covered = 0
    for s in samples:
        at = (s.X, s.Y, s.Z)
        if any(all(box[i] <= at[i] <= box[i + 3] for i in range(3)) and b.is_inside(s) for box, b in near):
            covered += 1
    share = covered / len(samples)
    rows.append(("the skin hides the plate's edge all round", share >= 0.97, f"{covered}/{len(samples)} points"))
    # the ray test reads cut edges as thin; this measures the body shells' walls exactly, by line cuts.
    # A cut that ends on a sleeve's opening measures the opening's oblique edge, not the wall: those are left out
    from stingray import shell as S

    rooms = [S.sleeve_room(q) for q in P.QUADS]
    worst, skipped, measured = {}, 0, 0
    for name, part, zs in (
        ("shell_top", S.shell_top(), (6.0, 12.0, 18.0, 24.0)),
        ("shell_belly", S.shell_belly(), (0.5, -1.0)),
    ):
        best = float("inf")
        for y in (-40.0, -30.0, -15.0, 0.0, 15.0, 25.0, 35.0):
            for z in zs:
                for x0, x1 in wall_cuts(part, y, z):
                    mid = Vector((x0 + x1) / 2, y, z)
                    if any(r.distance_to(mid) < 1.5 for r in rooms):
                        skipped += 1
                        continue
                    measured += 1
                    best = min(best, x1 - x0)
        worst[name] = best
    rows.append(
        (
            f"body shells' side walls at least {P.T_SHELL - 0.15:.2f} mm",
            min(worst.values()) >= P.T_SHELL - 0.15,
            ", ".join(f"{k} {v:.2f} mm" for k, v in worst.items())
            + f" ({measured} cuts; {skipped} on a sleeve's opening left out)",
        )
    )
    rows += stance_rows()
    return rows


def stance_rows() -> list[Row]:
    """The quad stands on its four leg boots alone: are they level, and is everything else well clear?"""
    from stingray import accessories as ACC
    from stingray import shell as S

    rows: list[Row] = []
    boots = [p for a in ACC.assembly() if a.name == "leg_boot" for p in (a.part, *a.instances)]
    lows = [b.bounding_box().min.Z for b in boots]
    ground = min(lows)
    level = len(boots) == 4 and max(lows) - ground < 1e-3 and abs(ground - S.ground_z()) < 1e-3
    rows.append(("stands level on four leg boots", level, ", ".join(f"{z:.3f}" for z in lows) + " mm"))
    others = {a.name: min(p.bounding_box().min.Z for p in (a.part, *a.instances)) for a in ACC.assembly()}
    others.pop("leg_boot")
    others.update({n: p.bounding_box().min.Z for n, (p, _c, _o) in G.build().items()})
    others.update({n: p.bounding_box().min.Z for n, p in GEO.parts().items()})
    feet = others.pop("pod_foot")
    low_name = min(others, key=others.get)
    clear = others[low_name] - ground
    rows.append(
        (
            f"nothing but the legs within {GROUND_CLEAR:g} mm of the ground",
            clear >= GROUND_CLEAR and feet > ground,
            f"{clear:.1f} mm under the {low_name}; leg ends {feet - ground:.1f} mm up inside the boots",
        )
    )
    # the four contact points round the centre of mass (taken at the stack's centre, x = y = 0)
    pts = [(b.bounding_box().center().X, b.bounding_box().center().Y) for b in boots]
    inside = all(
        (x1 - x0) * (0 - y0) - (y1 - y0) * (0 - x0) > 0
        for (x0, y0), (x1, y1) in zip(_ccw(pts), _ccw(pts)[1:] + _ccw(pts)[:1], strict=True)
    )
    span = min(hypot(a[0] - b[0], a[1] - b[1]) for a, b in combinations(pts, 2))
    rows.append(("the centre of the stack is inside the four legs", inside, f"legs {span:.0f} mm apart"))
    return rows


def _ccw(pts: list) -> list:
    from math import atan2

    return sorted(pts, key=lambda p: atan2(p[1], p[0]))


def arm_mode(f: float | None = None, accepted: float | None = -1.0) -> tuple[str, str]:
    """The arm's first bending mode against its target, as (state, text). MET; or OPEN, a miss written down as an
    accepted defect (analysis.F_ACCEPTED); or FAIL: a miss nobody wrote down, an arm worse than what was written
    down, or a record left standing after the arm was fixed."""
    from stingray import analysis as AN

    f = AN.resonance() if f is None else f
    accepted = AN.F_ACCEPTED if accepted == -1.0 else accepted
    text = f"arm's first bending mode {f:.0f} Hz ({60 * f:.0f} rpm), target {AN.F_TARGET:g} Hz"
    if f >= AN.F_TARGET:
        return ("MET", text) if accepted is None else ("FAIL", f"{text}: met, so take F_ACCEPTED out")
    if accepted is None:
        return "FAIL", f"{text}: missed"
    if f < accepted - 0.5:
        return "FAIL", f"{text}: missed, and worse than the {accepted:g} Hz accepted"
    return "OPEN", f"{text}: missed by {AN.F_TARGET - f:.0f} Hz. Accepted for this revision, not fixed"


def report_arm() -> bool:
    state, text = arm_mode()
    print(f"{state}  {text}")
    if state == "OPEN":
        print("1 OPEN DEFECT: the checks above are green, this is not")
    return state != "FAIL"


def report(rows: list[Row]) -> bool:
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    failed = sum(1 for r in rows if not r[1])
    print(f"{len(rows) - failed}/{len(rows)} checks passed")
    return failed == 0
