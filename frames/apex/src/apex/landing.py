"""What the quad lands on, and what holds it there: the motor screws and the skids.

Every row is (name, passed, measured detail), like checks.frame_checks(). The functions take the screw,
the skid's parts and so on as arguments, so a test can hand them a bad one and see the check fail."""

from itertools import combinations
from math import hypot, pi

from apex import accessories as ACC
from apex import gear as G
from apex import params as P
from apex.accessories import motor_skid as SK
from apex.checks import EPS, Row, overlap

RECESS_MIN = 1.5  # mm of tread below the motor screws' heads
GROUND_MARGIN = 1.0  # mm between the ground and the next lowest thing
SHIFT = 0.6  # mm: how far a part is pushed to see whether something stops it


def thread_depth(screw: float, skid: bool = True) -> float:
    """How far a motor screw of this length goes into the motor's base."""
    return screw - P.T_ARM - P.M3_WASHER[1] - (P.SKID_PLATE if skid else 0.0)


def seat_share(plate, xy) -> float:
    """How much of the washer's ring has plate over it, all the way up to the arm."""
    ring = G.cyl(*xy, SK.Z_PLATE, P.Z_ARM, P.M3_WASHER[0]) - G.cyl(*xy, SK.Z_PLATE - 1, P.Z_ARM + 1, 3.6)
    return overlap(plate, ring) / ring.volume


def head_z() -> float:
    """The motor screws' heads end here."""
    return SK.Z_PLATE - P.M3_WASHER[1] - P.M3_HEAD[1]


def below() -> dict[str, float]:
    """The lowest point of everything under the quad except the skids, screw heads included."""
    out = {a.name: min(p.bounding_box().min.Z for p in (a.part, *a.instances)) for a in ACC.assembly()}
    out = {n: z for n, z in out.items() if n not in ("motor_skid", "skid_tread")}
    out["M3 heads under the bottom plate"] = P.Z_BOT - P.M3_HEAD[1]
    splitter = next(a for a in ACC.assembly() if a.name == "front_splitter").part
    xy = P.SPLITTER_HOLES[0]
    seat = splitter & (G.cyl(*xy, -10, 0, P.M3_HEAD[0]) - G.cyl(*xy, -11, 1, 3.6))
    out["M3 heads under the splitter"] = seat.bounding_box().min.Z - P.M3_HEAD[1]
    out["motor screw heads"] = head_z()
    return out


def tread_is_shut_in(tread, plate) -> dict[str, float]:
    """The bolted-up tread pushed SHIFT mm down and to each side: mm3 of the plate or the screws it runs into."""
    q = P.QUADS[0]
    walls = [plate, *(G.cyl(*xy, head_z(), SK.Z_PLATE, P.M3_HEAD[0]) for xy in SK.screw_xy(q))]
    ways = {"down": (0, 0, -1), "+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}
    return {w: sum(overlap(tread.translate(tuple(SHIFT * c for c in d)), p) for p in walls) for w, d in ways.items()}


def fingers(tread) -> list:
    """The pieces of the tread's flare, cut off at its widest, just under the arm. A flare without slits is one ring."""
    mx, my = P.MOTORS[P.QUADS[0]]
    rim = tread & G.box(mx - 15, my - 15, P.Z_ARM - SK.LAND + 0.1, mx + 15, my + 15, P.Z_ARM - 0.1)
    return list(rim.solids())


def hole_area(plate) -> float:
    """mm2 of the plate's own hole at its narrowest, on its underside."""
    d, h = 10.0, 0.2
    disc = G.cyl(*P.MOTORS[P.QUADS[0]], SK.Z_PLATE, SK.Z_PLATE + h, d)
    return (disc.volume - overlap(plate, disc)) / h


def gives(tread, plate, most: float = 2.0, step: float = 0.05) -> float | None:
    """How far each finger of the flare has to move in, as a stiff piece, before all of them stand inside the plate's
    hole without touching each other. None if they never do. Measured on the two parts."""
    mx, my = P.MOTORS[P.QUADS[0]]
    lift = P.Z_ARM - SK.Z_PLATE - 0.5  # the hole at its narrowest, held against the flare
    plug = plate & G.box(mx - 15, my - 15, SK.Z_PLATE, mx + 15, my + 15, SK.Z_PLATE + 0.5)
    plug, pieces = plug.translate((0, 0, lift)), fingers(tread)
    ways = []
    for f in pieces:
        dx, dy = mx - f.center().X, my - f.center().Y
        far = hypot(dx, dy)
        if far < 0.1:  # a closed ring has nowhere to go
            return None
        ways.append((dx / far, dy / far))
    for k in range(round(most / step) + 1):
        now = [f.translate((k * step * x, k * step * y, 0)) for f, (x, y) in zip(pieces, ways, strict=True)]
        if any(overlap(f, g) > EPS for f, g in combinations(now, 2)):
            return None
        if all(overlap(f, plug) < EPS for f in now):
            return k * step
    return None


def landing_checks(screw: float = P.MOTOR_SCREW, plate=None, tread=None, ground: float | None = None) -> list[Row]:
    acc = {a.name: a.part for a in ACC.assembly()}
    plate, tread = plate or acc["motor_skid"], tread or acc["skid_tread"]
    ground = tread.bounding_box().min.Z if ground is None else ground
    lo, hi = P.MOTOR_THREAD
    rows: list[Row] = []
    for label, d in (
        (f"M3x{screw:g} with the skid", thread_depth(screw)),
        (f"M3x{P.MOTOR_SCREW_BARE:g} without it", thread_depth(P.MOTOR_SCREW_BARE, skid=False)),
    ):
        rows.append(
            (f"motor screws, {label}: {lo:g} to {hi:g} mm of thread", lo <= d <= hi, f"{d:.1f} mm in the motor")
        )
    shares = [seat_share(plate, xy) for xy in SK.screw_xy(P.QUADS[0])]
    rows.append(
        (
            "motor screws clamp the skid plate to the arm",
            min(shares) >= 0.9,
            f"{min(shares):.0%} of each washer's ring has rigid plate over it",
        )
    )
    shank = max(overlap(plate, G.cyl(*xy, SK.Z_PLATE - 1, P.Z_ARM, 3.0)) for xy in SK.screw_xy(P.QUADS[0]))
    rows.append(("motor screws pass the skid plate", shank < EPS, f"{shank:.3f} mm3 in the way"))
    stops = tread_is_shut_in(tread, plate)
    rows.append(
        (
            f"the tread cannot leave its plate ({SHIFT:g} mm, down and sideways)",
            min(stops.values()) > 0.5,
            ", ".join(f"{w} {v:.1f} mm3" for w, v in stops.items()),
        )
    )
    give = gives(tread, plate)
    pieces, hole = fingers(tread), hole_area(plate)
    flare = sum(p.volume / p.bounding_box().size.Z for p in pieces)
    how = f"{give:.2f} mm in each and they pass" if give is not None else "they cannot pass as stiff pieces"
    rows.append(
        (
            "the tread's flare folds small enough for the plate's hole",
            give is not None and flare < hole,
            f"{len(pieces)} piece(s) of flare, {flare:.1f} mm2 for a hole of {hole:.1f} mm2; {how}",
        )
    )
    rows.append(
        (
            f"motor screw heads sit {RECESS_MIN:g} mm or more up inside the tread",
            head_z() - ground >= RECESS_MIN,
            f"{head_z() - ground:.1f} mm",
        )
    )
    z, name = min((z, n) for n, z in below().items())
    rows.append(
        (
            "the quad stands on its four skids",
            z - ground >= GROUND_MARGIN,
            f"ground at Z {ground:.1f}; next lowest: {name}, {z - ground:.1f} mm up",
        )
    )
    return rows


def skid_mass() -> float:
    """Grams one skid adds under its motor: the plate at 1.2 g/cm3, the tread at 1.21, four steel washers."""
    acc = {a.name: a.part.volume for a in ACC.assembly()}
    od, t = P.M3_WASHER
    return acc["motor_skid"] * 1.2e-3 + acc["skid_tread"] * 1.21e-3 + 4 * pi / 4 * (od**2 - 3.2**2) * t * 7.85e-3
