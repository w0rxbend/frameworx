"""Does everything on board have room where the design puts it, and does it come out again? Part of the checks on the
dressed frame.

The engine asks this of the stack, the video transmitter, the camera and the battery against the bare carbon. Here every
piece of gear is held against every carbon plate, printed part and screw, and the jobs the README promises are carried
out on the solids: a quarter of the shell comes off once its propeller is turned out of the way, an arm comes out with
its leg while the cargo plate and the stack stay on, and the cargo plate comes off while the arms stay on.
"""

from functools import lru_cache
from math import atan2, degrees, hypot

from stinger import checks as C
from stinger import equipment as E
from stinger import fastening
from stinger import frame as F
from stinger import hardware as H
from stinger import params as P

from orb import profiles

Row = tuple[str, bool, str]
# the screws that hold a piece of gear go into it
OWN = {"esc": "screw stack", "fc": "screw stack", "camera": "screw camera_mount", "motor": "screw motor"}
SHELL_OUT = 33.0  # mm: a quarter of the shell is out from under the top plate
PLAY = 0.7  # mm: more than a printed groove and a latch have
BLADE_W = 20.0  # mm: wider than a 7 inch tri-blade anywhere
QUARTERS = {"front_right": "shell_a", "rear_left": "shell_a#2", "front_left": "shell_b", "rear_right": "shell_b#2"}
FAR = 60.0  # mm: a part that has gone this far is off
NUDGE = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 11.0, 14.0, 18.0, 23.0, 29.0, 36.0, 44.0, 52.0, FAR]


@lru_cache(maxsize=1)
def scene() -> dict:
    """name -> solid: the carbon, the prints, the gear and the screws, each in its place. The blades are left out;
    `blade_rows` looks at them."""
    from stinger import accessories as A

    fitted = A.assembly()
    joints = list(fastening.joints())
    world = fastening.world(fitted, joints)
    screws = {f"screw {s.name}": H.body(s) for _j, s in fastening.fit(joints, world)}
    return {**F.parts(), **fastening.placed(fitted), **gear(), **screws, **fastening.bush_solids(joints)}


def gear() -> dict:
    return {n: p for n, (p, _c, _o) in E.build().items() if not n.startswith("prop_")}


def _boxes(solids: dict) -> dict:
    return {n: p.bounding_box() for n, p in solids.items()}


def _meet(a, b) -> bool:
    return all(getattr(a.min, c) < getattr(b.max, c) and getattr(b.min, c) < getattr(a.max, c) for c in "XYZ")


def hits(part, others: dict, boxes: dict) -> dict[str, float]:
    """What `part` cuts into, in mm3."""
    box = part.bounding_box()
    return {n: round(v, 2) for n, p in others.items() if _meet(box, boxes[n]) and (v := C.overlap(part, p)) > C.EPS}


def straight(direction) -> list:
    return [(d, tuple(d * k for k in direction)) for d in NUDGE]


def way(names, solids: dict, steps, skip: tuple[str, ...] = ()) -> dict:
    """What these parts touch on the way out: {name: [mm along the way, mm3]}, the first time each."""
    boxes, out = _boxes(solids), {}
    others = {n: p for n, p in solids.items() if n not in names and not n.startswith(skip or ("\0",))}
    for d, by in steps:
        for name in names:
            for n, v in hits(solids[name].translate(by), others, boxes).items():
                out.setdefault(n, [d, v])
    return out


def _outward(quad: str) -> tuple[float, float, float]:
    x, y = P.MOTORS[quad]
    r = hypot(x, y)
    return x / r, y / r, 0.0


def gear_rows(solids: dict | None = None) -> list[Row]:
    solids = solids or scene()
    boxes = _boxes(solids)
    probes = {**gear(), "vtx 30.5": E.vtx_large()}
    for name in ("capacitor", "vtx"):
        probes[name] = solids[name]
    frame = {n: p for n, p in solids.items() if n not in gear()}
    found = {}
    for name, part in probes.items():
        mine = OWN.get(name.split("_")[0], "\0")
        if cut := {n: v for n, v in hits(part, frame, boxes).items() if not n.startswith(mine)}:
            found[name] = cut
        for other, p in probes.items():
            if other > name and {name, other} != {"xt60", "power_lead"} and (v := C.overlap(part, p)) > C.EPS:
                found.setdefault(name, {})[other] = round(v, 2)
    return [
        ("every piece of gear has its place to itself", not found, str(found or f"{len(probes)} pieces, nothing cut")),
    ]


def _off(quad: str) -> list:
    """The way a quarter of the shell goes: out from under the top plate, then up over the wires' clip."""
    x, y, _z = _outward(quad)
    steps = [(d, (d * x, d * y, 0.0)) for d in NUDGE if d < SHELL_OUT]
    return steps + [(SHELL_OUT + d, (SHELL_OUT * x, SHELL_OUT * y, float(d))) for d in range(0, 31, 3)]


def blades(quad: str, turned: float = 0.0):
    """A propeller of three blades with one of them `turned` degrees from straight away from the body."""
    (x, y), (z0, z1) = P.MOTORS[quad], P.PROP_Z
    blade = E.box(0.0, -BLADE_W / 2, z0, P.PROP_D / 2, BLADE_W / 2, z1)
    out = degrees(atan2(y, x)) + turned
    first, *more = (blade.rotate(E.Axis.Z, out + 120.0 * k).translate((x, y, 0.0)) for k in range(3))
    for one in more:
        first += one
    return first


def blocked_sector(part, quad: str) -> float:
    """Degrees either side of the line from the motor to the body in which this quarter of the shell, on its way off,
    comes through the disc of its own propeller."""
    (x, y), (ox, oy, _z) = P.MOTORS[quad], _outward(quad)
    disc, widest = E.cylinder(x, y, *P.PROP_Z, P.PROP_D), 0.0
    for _d, by in _off(quad):
        cut = part.translate(by) & disc
        if cut is None or not cut.solids():
            continue
        for v in cut.tessellate(0.1, 0.2)[0]:
            dx, dy = v.X - x, v.Y - y
            widest = max(widest, degrees(abs(atan2(-dx * oy + dy * ox, -dx * ox - dy * oy))))
    return widest


def blade_rows(solids: dict | None = None, turned: float = 0.0) -> list[Row]:
    """The same way out past the quarter's own propeller, turned so that one blade points straight away from the body:
    the other two then stand 60 degrees either side of the shell's way."""
    solids = solids or scene()
    found, sector = {}, 0.0
    for quad, name in QUARTERS.items():
        sector = max(sector, blocked_sector(solids[name], quad))
        if out := way((name,), {name: solids[name], "blades": blades(quad, turned)}, _off(quad)):
            found[name] = out
    good = f"a blade within {sector:.0f} deg of the line to the body is in the way; with one turned outwards none is"
    return [
        (
            "a quarter of the shell passes its propeller, one blade turned straight away from the body",
            not found,
            f"touches {found}" if found else good,
        )
    ]


def shell_rows(solids: dict | None = None) -> list[Row]:
    """Off with everything else on the frame; only the latches' nubs scrape under the deck."""
    from orb.accessories import shell

    solids = solids or scene()
    nubs = shell.nub_volume()
    found = {}
    for quad, name in QUARTERS.items():
        out = way((name,), solids, _off(quad))
        latched = out.pop("plate_mid", [0.0, 0.0])
        if out or not 0.0 < latched[1] <= nubs:
            found[name] = {**out, "plate_mid": latched}
    return [
        (
            "each quarter of the shell pulls off along its arm once its two latches are pressed",
            not found,
            f"touches {found}" if found else f"{SHELL_OUT:g} mm out, then up: no screw, and nothing else is touched",
        )
    ]


def arm_rows(solids: dict | None = None) -> list[Row]:
    """An arm with its motor, its guard and its clip, after its two bolts and its leg: everything else stays."""
    solids = solids or scene()
    found = {}
    for quad, at in P.MOTORS.items():
        own = [n for n in solids if quad in n and n.startswith(("arm_", "motor_"))]
        near = [n for n, p in solids.items() if n.startswith(("arm_guard", "wire_clip")) and _same_side(p, at)]
        out = way((*own, *near), {n: p for n, p in solids.items() if not _undone(n, p, at)}, straight(_outward(quad)))
        if out:
            found[quad] = out
    return [
        (
            "an arm comes out with the cargo plate, the shell and the stack left alone",
            not found,
            f"touches {found}" if found else "each of the four: one M3 from below, one M4 with the leg from above",
        )
    ]


def hold_rows(solids: dict | None = None) -> list[Row]:
    """A quarter of the shell with its latches home, pushed every way it could work loose: the deck stops it."""
    solids = solids or scene()
    part, deck = solids["shell_a"], solids["plate_mid"]
    (x, y, _z), p = _outward("front_right"), PLAY
    ways = {"out": (p * x, p * y, 0.0), "aside": (-p * y, p * x, 0.0), "back aside": (p * y, -p * x, 0.0)}
    ways |= {"up": (0.0, 0.0, p), "down": (0.0, 0.0, -p)}
    loose = [name for name, by in ways.items() if C.overlap(part.translate(by), deck) < 0.5]
    text = f"loose {loose}" if loose else f"{', '.join(ways)}: it meets the deck within {p:g} mm"
    return [("the shell cannot work loose with its latches home", not loose, text)]


def _same_side(part, at) -> bool:
    c = part.bounding_box().center()
    return c.X * at[0] > 0 and c.Y * at[1] > 0


def _undone(name: str, part, at) -> bool:
    """The arm's own two bolts, its leg with the metal in it, and the motor's screws, which travel with it."""
    if not _same_side(part, at):
        return False
    return name.startswith(("leg", "screw leg", "screw arm_inner", "screw motor"))


def cargo_rows(solids: dict | None = None) -> list[Row]:
    solids = solids or scene()
    mine = [n for n in solids if n.startswith("cargo_plate")]
    out = way(mine, solids, straight((0.0, 0.0, -1.0)), ("screw cargo_plate", "cargo"))
    arms = {j.name for j in fastening.joints() if j.arm}
    apart = min(hypot(x - a, y - b) for x, y in profiles.CARGO_BOLTS for a, b in (*P.quad(P.B), *P.quad(P.S)))
    return [
        (
            "the cargo plate comes off on four screws that hold nothing else",
            not out and "cargo_plate" not in arms,
            f"touches {out}" if out else f"straight down, clear; the next bolt is {apart:.1f} mm away",
        )
    ]


def checks() -> list[Row]:
    return gear_rows() + shell_rows() + blade_rows() + hold_rows() + arm_rows() + cargo_rows()
