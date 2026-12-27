"""Screws, heat-set inserts and nuts as solids, and the checks that a joint is real: the hole, the thread,
the seat under the head, room for the head, a straight path for the driver, enough thread, and a load path
from every printed part back to the carbon.

This is the Armor Line's module, with this frame's own overlap test: checks.py cuts the big shells into blocks,
so that a thousand questions about them take minutes and not hours. The joints
themselves, which screw goes where, are declared in fastening.py."""

from collections import deque
from dataclasses import dataclass
from math import pi

from build123d import Circle, Part, Plane, extrude

from .checks import bites, moved, overlap

EPS = 1e-3
STEEL = 7.85e-3  # g/mm3
BRASS = 8.5e-3
DRIVER_REACH = 45.0  # mm of straight, clear path behind a head for the key
SEAT = 0.6  # share of the ring under a head that must bear on the part
WALL = 0.85  # share of the ring round an insert, a pilot or a thread that must be material
METAL = 0.97  # the same round a thread in a standoff: a screw that leaves it at the far end is too long
FILL = 0.6  # share of the ring round the shank, head to thread, that the clamped parts must fill


@dataclass(frozen=True)
class Size:
    d: float  # nominal thread
    clear: float  # clearance hole in a printed part (carbon holes are P.D_M3 / P.D_M2)
    heads: dict  # head name -> (diameter, height, driver diameter)
    insert: tuple  # heat-set insert: (bore in the print, length, wall round the bore)
    pilot: tuple  # self-tapping into a print: (pilot bore, wall round it, least engagement)
    nut: tuple  # nyloc nut: (across flats, height)
    washer: tuple  # (outside diameter, thickness)
    tapped: float  # least engagement in a tapped metal thread


SIZES = {
    "M3": Size(
        d=3.0,
        clear=3.4,
        heads={"socket": (5.5, 3.0, 3.5), "button": (5.7, 1.65, 3.0)},
        insert=(4.0, 4.0, 1.5),  # M3 x 4 mm long, 4.6 mm knurl: 4.0 mm bore, 1.5 mm of wall round it
        pilot=(2.6, 1.5, 4.0),
        nut=(5.5, 4.0),
        washer=(7.0, 0.5),
        tapped=3.0,
    ),
    "M2": Size(
        d=2.0,
        clear=2.3,
        heads={"socket": (3.8, 2.0, 2.5), "pan": (4.0, 1.6, 3.0)},
        insert=(3.2, 3.0, 1.3),
        pilot=(1.8, 1.2, 3.0),
        nut=(4.0, 1.6),
        washer=(5.0, 0.3),
        tapped=2.0,
    ),
}
THREADS = ("insert", "self_tap", "tapped", "nut", "device")
NUT_CORNERS = 1.1547  # across corners over across flats


@dataclass(frozen=True)
class Screw:
    """One screw. `at` is the seat (where the underside of the head, or of its washer, meets the first clamped part),
    `axis` the unit vector from the head into the thread, `grip` the distance from the seat to where the thread starts
    (the insert's mouth, the standoff's face, the nut, the pilot)."""

    name: str
    size: str
    head: str
    length: float
    at: tuple
    axis: tuple
    grip: float
    clamps: tuple  # names of the parts the shank passes through, in order from the head
    into: str  # the part that takes the thread, or "nut"
    thread: str  # one of THREADS
    span: float = 0.0  # part of the grip that crosses open air on purpose (a pin under an arm)
    covered_by: tuple = ()  # name prefixes of parts that go on after this screw and may hide its head
    bench: bool = False  # driven on the bench, before the sub-assembly meets the frame
    washer: bool = False
    alt: bool = False  # an alternative position of another screw (a second motor pattern): checked, not counted
    note: str = ""

    @property
    def reach(self) -> float:
        """How far past the seat the screw ends: a washer under the head takes its thickness off the length."""
        return self.length - (SIZES[self.size].washer[1] if self.washer else 0.0)

    @property
    def engagement(self) -> float:
        return self.reach - self.grip


@dataclass(frozen=True)
class Capture:
    """Parts trapped by shape. `parts` move as one body, together with the screws that only join them to
    each other; shaken `play` mm either way along each of `frame`'s three directions, the body must run into
    something in `by` (name prefixes)."""

    name: str
    parts: tuple
    by: tuple
    frame: tuple = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    play: float = 0.6


@dataclass(frozen=True)
class Bond:
    """A glued face: `part` sits on `to`, pressed along `normal` (pointing from the part into `to`)."""

    name: str
    part: str
    to: str
    normal: tuple = (0.0, 0.0, -1.0)
    area_min: float = 400.0
    glue: str = "contact adhesive or 3M VHB"


def rod(origin, axis, s0: float, s1: float, d: float, d_in: float = 0.0) -> Part:
    """A cylinder (or a tube, with `d_in`) along `axis`, from s0 to s1 mm past `origin`."""
    o = tuple(origin[i] + s0 * axis[i] for i in range(3))
    face = Circle(d / 2) - Circle(d_in / 2) if d_in > 0 else Circle(d / 2)
    return extrude(Plane(origin=o, z_dir=axis) * face, amount=s1 - s0)


def _head(s: Screw) -> tuple[float, float, float]:
    d, h, drv = SIZES[s.size].heads[s.head]
    return d, h, drv


def head(s: Screw, grow: float = 0.0) -> Part:
    d, h, _ = _head(s)
    if s.washer:
        w_d, w_t = SIZES[s.size].washer
        return rod(s.at, s.axis, -w_t - h, -w_t, d + 2 * grow) + rod(s.at, s.axis, -w_t, 0.0, w_d + 2 * grow)
    return rod(s.at, s.axis, -h, 0.0, d + 2 * grow)


def head_top(s: Screw) -> float:
    return _head(s)[1] + (SIZES[s.size].washer[1] if s.washer else 0.0)


def shank(s: Screw, d: float | None = None, s0: float = 0.0, s1: float | None = None) -> Part:
    return rod(s.at, s.axis, s0, s.reach if s1 is None else s1, SIZES[s.size].d if d is None else d)


def nut(s: Screw) -> Part:
    """The nut as the cylinder inside its hexagon (a pocket for it is a hexagon of NUT_CORNERS x its flats)."""
    d, h = SIZES[s.size].nut
    return rod(s.at, s.axis, s.grip, s.grip + h, d)


def driver(s: Screw) -> Part:
    top = head_top(s)
    return rod(s.at, s.axis, -top - DRIVER_REACH, -top - 0.05, _head(s)[2])


def body(s: Screw) -> Part:
    """The screw as it is drawn in the assembly: head, shank, and its nut if it has one."""
    out = head(s) + shank(s, s0=s.reach - s.length)
    return out + nut(s) if s.thread == "nut" else out


def masses(s: Screw) -> dict:
    """Grams of the screw itself and of what it needs: its insert, its nut, its washer."""
    z = SIZES[s.size]
    d, h, _ = _head(s)
    out = {"screw": STEEL * (pi * z.d**2 / 4 * s.length * 0.82 + pi * d**2 / 4 * h * 0.75)}
    if s.thread == "nut":
        out["nut"] = STEEL * (0.866 * z.nut[0] ** 2 - pi * z.d**2 / 4) * z.nut[1]
    if s.thread == "insert":
        out["insert"] = BRASS * pi / 4 * ((z.insert[0] + 0.6) ** 2 - z.d**2) * z.insert[1] * 0.8
    if s.washer:
        out["washer"] = STEEL * pi / 4 * (z.washer[0] ** 2 - z.d**2) * z.washer[1]
    return out


def mass(s: Screw) -> float:
    return sum(masses(s).values())


def _share(part, probe) -> float:
    return overlap(part, probe) / probe.volume


def _matches(name: str, prefixes) -> bool:
    return any(name == p or name.startswith(p) for p in prefixes)


def check_screw(s: Screw, world: dict) -> list[tuple[str, str]]:
    """What is wrong with one screw, as (kind, text) with kind one of hole, thread, length, seat, head, driver.
    `world` maps every part of the assembled aircraft (carbon, standoffs, printed parts, gear) to its solid."""
    z = SIZES[s.size]
    hd, _hh, _drv = _head(s)
    seat_d = z.washer[0] if s.washer else hd
    named = [n for n in (*s.clamps, s.into) if n != "nut"]
    missing = [n for n in named if n not in world]
    if missing or s.thread not in THREADS or (s.into == "nut") != (s.thread == "nut"):
        return [("hole", f"bad declaration: missing {missing}, thread {s.thread!r} into {s.into!r}")]
    out: list[tuple[str, str]] = []
    ax = s.axis
    if abs(sum(c * c for c in ax) - 1.0) > 1e-6:
        out.append(("hole", "axis is not a unit vector"))

    # the hole: nothing in the shank's way in what it clamps, and those parts fill the grip round it
    core = shank(s, s1=s.grip)
    ring = rod(s.at, ax, 0.0, s.grip, z.clear + 3.0, z.clear + 0.6)
    filled = 0.0
    for n in s.clamps:
        v = overlap(world[n], core)
        if v > EPS:
            out.append(("hole", f"{n}: {v:.2f} mm3 in the shank's way"))
        w = overlap(world[n], ring)
        if w < 0.5:
            out.append(("hole", f"{n}: no wall round the hole"))
        filled += w
    if filled < FILL * ring.volume * (1.0 - s.span / s.grip):
        out.append(("hole", f"the clamped parts fill {100 * filled / ring.volume:.0f}% of the {s.grip:g} mm grip"))
    # nothing else may be in the screw's way
    whole = shank(s)
    for n, p in world.items():
        if n not in named and (v := overlap(p, whole)) > EPS:
            out.append(("hole", f"passes through {n} ({v:.2f} mm3), which is not one of its parts"))

    # the thread
    e = s.engagement
    if s.thread == "insert":
        bore, length, wall = z.insert
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.grip + length, bore - 0.2))) > EPS:
            out.append(("thread", f"{s.into}: no {bore:g} mm bore for the insert ({v:.2f} mm3 in it)"))
        if (v := overlap(tgt, shank(s, s0=s.grip))) > EPS:
            out.append(("thread", f"{s.into}: the screw bottoms out ({v:.2f} mm3)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.grip + length, bore + 2 * wall, bore + 0.2))) < WALL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of a {wall:g} mm wall round the insert"))
        if not 0.7 * length <= e <= length + 3.0:
            out.append(("length", f"{e:.1f} mm in a {length:g} mm insert"))
    elif s.thread == "self_tap":
        pilot, wall, least = z.pilot
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.reach + 0.3, pilot - 0.2))) > EPS:
            out.append(("thread", f"{s.into}: no {pilot:g} mm pilot, or too shallow ({v:.2f} mm3 in it)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.reach, z.d + 0.2 + 2 * wall, z.d + 0.2))) < WALL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of a {wall:g} mm wall round the pilot"))
        if e < least:
            out.append(("length", f"{e:.1f} mm of thread in plastic, {least:g} mm wanted"))
    elif s.thread == "tapped":
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.reach + 0.3, z.d - 0.7))) > EPS:
            out.append(("thread", f"{s.into}: no bore on the screw's axis ({v:.2f} mm3 in it)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.reach, z.d + 1.6, z.d + 0.2))) < METAL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of the thread's wall is there"))
        if e < z.tapped:
            out.append(("length", f"{e:.1f} mm in the thread, {z.tapped:g} mm wanted"))
    elif s.thread == "nut":
        n_d, n_h = z.nut
        k = nut(s)
        hits = {n: round(v, 2) for n, p in world.items() if (v := overlap(p, k)) > EPS}
        if hits:
            out.append(("thread", f"the nut cuts into {hits}"))
        pad = rod(s.at, ax, s.grip - 0.4, s.grip, n_d, z.clear + 0.4)
        if (f := _share(world[s.clamps[-1]], pad)) < SEAT:
            out.append(("thread", f"the nut bears on {100 * f:.0f}% of its face on {s.clamps[-1]}"))
        if e < n_h:
            out.append(("length", f"{e:.1f} mm past the stack, the nut is {n_h:g} mm"))
    else:  # device: a thread in a bought part (a motor, a camera)
        if (f := _share(world[s.into], shank(s, s0=s.grip))) < 0.5:
            out.append(("thread", f"only {100 * f:.0f}% of the thread end is inside {s.into}"))
        if not 2.0 <= e <= 5.0:
            out.append(("length", f"{e:.1f} mm into {s.into}: 2 to 5 mm is what such threads take"))

    # the seat under the head, and room for the head
    under = rod(s.at, ax, 0.0, 0.4, seat_d, z.clear + 0.4)
    if (f := _share(world[s.clamps[0]], under)) < SEAT:
        out.append(("seat", f"the head bears on {100 * f:.0f}% of its seat on {s.clamps[0]}"))
    room = rod(s.at, ax, -head_top(s), -0.02, seat_d + 0.4)
    hits = {n: round(v, 2) for n, p in world.items() if (v := overlap(p, room)) > EPS}
    if hits:
        out.append(("head", f"no room for the head: {hits}"))

    # the driver
    key = driver(s)
    if s.bench:
        hits = {n: round(v, 2) for n in named if (v := overlap(world[n], key)) > EPS}
    else:
        hits = {
            n: round(v, 2) for n, p in world.items() if not _matches(n, s.covered_by) and (v := overlap(p, key)) > EPS
        }
    if hits:
        out.append(("driver", f"the driver's path is blocked by {hits}"))
    return out


def check_capture(c: Capture, world: dict, screws: list[Screw]) -> list[str]:
    """Directions in which a trapped body can still leave: an empty list is a body that cannot move."""
    missing = [n for n in c.parts if n not in world]
    if missing:
        return [f"unknown part {missing}"]
    group = set(c.parts)
    moving = [world[n] for n in c.parts]
    moving += [body(s) for s in screws if not s.alt and {*s.clamps, s.into} - {"nut"} <= group]
    walls = [p for n, p in world.items() if n not in group and _matches(n, c.by)]
    if not walls:
        return [f"nothing matches {c.by}"]
    walls.sort(key=lambda p: len(p.faces()))  # the quick ones first: one hit is enough
    loose = []
    for axis, label in zip(c.frame, ("first", "second", "third"), strict=True):
        for sign in (1, -1):
            step = tuple(sign * c.play * a for a in axis)
            if not any(bites(shifted, w, 0.02) for shifted in (moved(m, step) for m in moving) for w in walls):
                loose.append(f"{'+' if sign > 0 else '-'}{label} axis {tuple(round(a, 2) for a in axis)}")
    return loose


def check_bond(b: Bond, world: dict) -> tuple[bool, float]:
    if b.part not in world or b.to not in world:
        return False, 0.0
    step = tuple(0.1 * n for n in b.normal)
    area = overlap(world[b.part].translate(step), world[b.to]) / 0.1
    return area >= b.area_min, area


def load_paths(roots, screws: list[Screw], captures: list[Capture], bonds: list[Bond], world: dict) -> dict:
    """Breadth-first from the carbon: for every part reached, the chain of joints that holds it, as a list
    of (joint name, part it hangs from)."""
    links: dict[str, list[tuple[str, str]]] = {}

    def link(a: str, b: str, how: str) -> None:
        links.setdefault(a, []).append((b, how))
        links.setdefault(b, []).append((a, how))

    for s in screws:
        if s.alt:
            continue
        members = [n for n in (*s.clamps, s.into) if n != "nut"]
        for i, a in enumerate(members):
            for b in members[i + 1 :]:
                link(a, b, s.name)
    for c in captures:
        for p in c.parts:
            for q in c.parts:
                if p < q:
                    link(p, q, c.name)
            for w in world:
                if w not in c.parts and _matches(w, c.by):
                    link(p, w, c.name)
    for b in bonds:
        link(b.part, b.to, b.name)

    paths: dict[str, list[tuple[str, str]]] = {r: [] for r in roots}
    todo = deque(roots)
    while todo:
        a = todo.popleft()
        for b, how in links.get(a, ()):
            if b not in paths:
                paths[b] = [*paths[a], (how, a)]
                todo.append(b)
    return paths


def fixings(part: str, screws: list[Screw], captures: list[Capture], bonds: list[Bond]) -> int:
    """How well a part is held: one per screw, two for a capture or a bond (each fixes it on its own)."""
    n = sum(1 for s in screws if not s.alt and part in (*s.clamps, s.into))
    n += 2 * sum(1 for c in captures if part in c.parts)
    return n + 2 * sum(1 for b in bonds if b.part == part)


def hardware_list(screws: list[Screw], bonds: list[Bond] = ()) -> list[dict]:
    """The shopping list: screws by size, head and length, then inserts, nuts and washers."""
    rows: dict[tuple, dict] = {}

    def add(key: tuple, item: str, where: str, grams: float) -> None:
        row = rows.setdefault(key, {"item": item, "qty": 0, "mass_g": 0.0, "where": []})
        row["qty"] += 1
        row["mass_g"] += grams
        if where not in row["where"]:
            row["where"].append(where)

    for s in screws:
        if s.alt:
            continue
        where = s.name.split("/")[0]
        z = SIZES[s.size]
        g = masses(s)
        add((0, s.size, s.length, s.head), f"{s.size} x {s.length:g} {s.head} head screw", where, g["screw"])
        if s.thread == "insert":
            item = f"{s.size} heat-set insert, {z.insert[1]:g} mm long ({z.insert[0]:g} mm bore)"
            add((1, s.size), item, where, g["insert"])
        if s.thread == "nut":
            add((2, s.size), f"{s.size} nyloc nut", where, g["nut"])
        if s.washer:
            add((3, s.size), f"{s.size} washer, {z.washer[0]:g} mm", where, g["washer"])
    for b in bonds:
        add((4, b.name), b.glue, b.part, 0.0)
    out = []
    for key in sorted(rows):
        row = rows[key]
        out.append({**row, "mass_g": round(row["mass_g"], 1), "where": ", ".join(row["where"])})
    return out
