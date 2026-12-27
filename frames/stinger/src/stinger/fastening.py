"""Every screw of the frame as it is fitted, and the checks that each joint is real.

The joints of the carbon are declared here, from `params`; a printed part declares the ones it adds or
takes over. `joints()` is the frame dressed with its installed parts: a foot's bolt has replaced the
plain one it goes through. From that one list come the solids that are checked, the bill of materials
and the text in every printed part's `hardware` line.

`hardware.py` measures one screw against the whole aircraft: the hole, the thread, the length, the seat
and the room under and behind the head, the path of the driver. This module adds what is particular to
these frames:

  - nothing printed may carry the clamp load of a bolt that holds an arm: plastic creeps, the bolt goes
    slack and the arm rocks;
  - no two screws share a place, and no screw head is what the quad stands on;
  - every bolt hole in the plates has a screw, or is on the list of spare patterns;
  - an arm really slides out once the bolts the README names are undone.
"""

from dataclasses import replace
from functools import lru_cache
from itertools import combinations
from math import hypot

from stinger import equipment as E
from stinger import frame as F
from stinger import hardware as H
from stinger import motors
from stinger import params as P
from stinger.joints import DOWN, THREAD, Joint, seats

Row = tuple[str, bool, str]
EPS = 1e-3
# the plain M3 nut under the flight controller: a nyloc is too tall to go there
H.SIZES.setdefault("M3 plain", replace(H.SIZES["M3"], nut=(5.5, 2.4)))
_THREAD = {
    "nut": "nut",
    "plain_nut": "nut",
    "standoff": "tapped",
    "arm_standoff": "tapped",
    "motor": "device",
    "camera": "device",
}
STACK_TAIL = 2.0  # mm of stack bolt left above the flight controller for its own nut
COLUMN = (3.6, 5.5)  # the clamp load runs down this ring round the shank
POLYMERS = ("TPU", "PETG", "ASA", "PLA", "ABS", "Nylon", "Polycarbonate")
SPARE = {  # hole patterns that are there for the builder to use
    "accessory",
    "side_accessory",
    "vtx_30p5",
    "vtx_20",
    "bay_30p5",
    "bay_20",
    "cap_tie",
}
CARBON: tuple[str, ...] = ()  # names of the carbon in `wd`; empty: this engine's frame. A frame of its own sets it
EXTRA_JOINTS: list[Joint] = []  # joints of the carbon a sibling design adds
NOT_FITTED = ("prop_", "cargo")  # equipment that is off while anyone holds a driver
RIDES_ON_ARM = ("arm_guard", "claw", "wire_clip", "antenna_clip", "foot", "leg")  # leaves with the arm, or is off


# --- the joints of the carbon -----------------------------------------------------------------------
def _motor_seats() -> tuple:
    bolts = F.motor_bolts((P.ARM_LEN, 0.0))
    return tuple((*F.arm_to_frame(u, v, q), P.Z_ARM) for q in P.MOTORS for u, v in bolts)


def frame_joints() -> list[Joint]:
    """The bare carbon frame, screwed together with no printed part under any head."""
    floor, zb = P.Z_DECK - P.Z_BOTTOM, P.Z_BOTTOM
    out = [
        Joint(
            "stack",
            seats(P.quad(P.S), zb),
            floor,
            "plain_nut",
            arm=True,
            extra=E.STACK_H + STACK_TAIL - THREAD["plain_nut"],
            size="M3 plain",
            where=f"stack bolts: through the {floor:g} mm floor, nut on the deck in the nut keeper, then the stack",
        ),
        Joint(
            "arm_inner",
            seats(P.quad(P.B), zb),
            floor,
            "arm_standoff",
            into="standoff_stack",
            arm=True,
            where="inner arm bolts, from below into the stack standoffs",
        ),
        Joint(
            "arm_outer",
            seats(P.quad(P.C), zb),
            floor,
            "nut",
            arm=True,
            where="outer arm bolts, from below, nut on the deck",
        ),
    ]
    tags: dict[str, list] = {}
    for name, (x, y, z0, h) in P.STANDOFFS.items():
        tags.setdefault(name.removeprefix("standoff_").rsplit("_", 1)[0], []).append((x, y, z0, h))
    for tag, spots in tags.items():
        points = [(x, y) for x, y, _z, _h in spots]
        if not tag.startswith("stack_"):
            out.append(
                Joint(
                    f"{tag}_standoff",
                    seats(points, zb),
                    spots[0][2] - zb,
                    "standoff",
                    into="standoff_",
                    where=f"{tag.replace('_', ' ')} standoffs, from below",
                )
            )
        out.append(
            Joint(
                f"top_{tag}",
                seats(points, P.Z_ROOF),
                P.T_TOP,
                "standoff",
                into="standoff_",
                axis=DOWN,
                where="top plate into the standoffs",
            )
        )
    if P.BRACES:
        out.append(
            Joint(
                "brace",
                seats(P.quad(P.LUG), P.Z_BRACE),
                P.T_BRACE + P.T_ARM,
                "nut",
                arm=True,
                where="braces to the arm lugs",
            )
        )
    out.append(
        Joint(
            "motor",
            _motor_seats(),
            P.T_ARM,
            "motor",
            into="motor_",
            arm=True,
            where=f"motors, four on a {P.MOTOR_CIRCLE_D:g} mm circle: check your motor's thread depth",
        )
    )
    return out + list(EXTRA_JOINTS)


def _same_axis(a, b, axis) -> bool:
    d = [a[i] - b[i] for i in range(3)]
    along = sum(d[i] * axis[i] for i in range(3))
    return hypot(*(d[i] - along * axis[i] for i in range(3))) < 0.01


def fitted(accessories) -> list[Joint]:
    """The joints of the frame with these printed parts on it. Two parts that both claim one bolt is an error."""
    out = frame_joints()
    taken: dict[tuple, str] = {}
    for acc in accessories:
        for j in acc.joints:
            for name in j.replaces:
                i = next((i for i, o in enumerate(out) if o.name == name), None)
                if i is None:
                    continue
                old = out[i]
                keep = [p for p in old.at if not any(_same_axis(p, q, j.axis) for q in j.at)]
                gone = [p for p in old.at if p not in keep]
                for p in gone:
                    taken[(name, p)] = acc.name
                out[i] = old.under(*keep)
            for name in j.replaces:
                for (n, p), who in taken.items():
                    if n == name and who != acc.name and any(_same_axis(p, q, j.axis) for q in j.at):
                        raise ValueError(f"{acc.name} and {who} both take over the {name} bolt at {p}")
    for acc in accessories:
        out += acc.joints
    return [j for j in out if j.at]


@lru_cache(maxsize=1)
def joints() -> tuple[Joint, ...]:
    from stinger import accessories as A

    return tuple(fitted(A.assembly()))


# --- solids -------------------------------------------------------------------------------------------
def bush_solids(js) -> dict:
    """name -> metal ring, for every sleeve and washer."""
    out = {}
    for j in js:
        for i, at in enumerate(j.at):
            for b in j.bushes:
                out[f"{b.name}#{j.name}{i + 1}"] = H.rod(at, j.axis, b.s0, b.s1, b.od, b.bore)
    return out


def _gear() -> dict:
    out = {}
    for name, (part, _c, _o) in E.build().items():
        if name.startswith(NOT_FITTED):
            continue
        if name in ("esc", "fc"):  # the boards have their own mounting holes
            for x, y in P.quad(P.S):
                part = part - E.cylinder(x, y, P.Z_DECK, P.Z_TOP, 3.4)
        out[name] = part
    return out


def placed(accessories) -> dict:
    out = {}
    for acc in accessories:
        for i, part in enumerate((acc.part, *acc.instances)):
            out[acc.name if i == 0 else f"{acc.name}#{i + 1}"] = part
    return out


def world(accessories, js) -> dict:
    """The aircraft on the bench: carbon, standoffs, printed parts, metal rings, electronics; no props, no load."""
    worn = {n: p for acc in accessories for n, p in acc.wears.items()}
    return {**F.parts(), **placed(accessories), **bush_solids(js), **_gear(), **worn}


def polymers(accessories) -> set[str]:
    names = set()
    for acc in accessories:
        if any(p.lower() in acc.material.lower() for p in POLYMERS):
            names |= set(placed([acc]))
    return names


def _box(part):
    b = part.bounding_box()
    return (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)


def _near(part_box, box, pad: float = 0.2) -> bool:
    return all(part_box[i] <= box[i + 3] + pad and part_box[i + 3] >= box[i] - pad for i in range(3))


def _on_axis(prefix: str, at, axis, s0: float, s1: float, boxes: dict) -> str | None:
    """The part called `prefix...` that the screw's axis runs through between s0 and s1."""
    a, b = (tuple(at[i] + s * axis[i] for i in range(3)) for s in (s0, s1))
    line = tuple(min(a[i], b[i]) for i in range(3)) + tuple(max(a[i], b[i]) for i in range(3))
    hits = [n for n, bx in boxes.items() if n.startswith(prefix) and _near(bx, line, 0.05)]
    return min(hits, key=len) if hits else None


def fit(js, wd: dict) -> list[tuple[Joint, H.Screw]]:
    """Every screw as `hardware.Screw`. The carbon it clamps is found, not declared: whatever frame part
    stands round the shank between the head and the thread."""
    boxes = {n: _box(p) for n, p in wd.items()}
    carbon = [n for n in (CARBON or F.parts()) if n in wd and not n.startswith("standoff")]
    out = []
    for j in js:
        axis = j.axis
        size = H.SIZES[j.size]
        for i, at in enumerate(j.at):
            ring = H.rod(at, axis, 0.0, j.grip, size.clear + 3.0, size.clear + 0.6)
            bx = _box(ring)
            layers = [n for n in carbon if _near(boxes[n], bx) and H.overlap(wd[n], ring) >= 0.5]
            layers.sort(key=lambda n: sum(axis[k] * (boxes[n][k] + boxes[n][k + 3]) / 2 for k in range(3)))

            def named(prefix, at=at, j=j):
                return _on_axis(prefix, at, j.axis, 0.0, j.grip, boxes) or f"{prefix} (missing)"

            clamps = (*(named(p) for p in j.first), *layers, *(named(p) for p in j.last))
            into = "nut"
            if j.into != "nut":
                into = _on_axis(j.into, at, axis, j.grip, j.length, boxes) or f"{j.into} (missing)"
            s = H.Screw(
                f"{j.name}/{i + 1}",
                j.size,
                j.head,
                j.length,
                at,
                axis,
                j.grip,
                clamps or ("nothing",),
                into,
                _THREAD[j.kind],
                covered_by=j.covered_by,
                bench=j.bench,
            )
            out.append((j, s))
    return out


@lru_cache(maxsize=1)
def screws() -> list[H.Screw]:
    """Every screw of the dressed quad, in the form the Armor Line's `fastening.screws()` has (tools/cad_audit)."""
    from stinger import accessories as A

    return [s for _j, s in fit(joints(), world(A.assembly(), joints()))]


def faults(j: Joint, s: H.Screw, wd: dict, plastic: set[str], boxes: dict | None = None) -> list[tuple[str, str]]:
    """What is wrong with one screw: the general checks of `hardware`, then this engine's own."""
    boxes = boxes or {n: _box(p) for n, p in wd.items()}
    reach = _box(H.rod(s.at, s.axis, -H.head_top(s) - H.DRIVER_REACH, s.length + 1.0, 10.0))
    near = {n: p for n, p in wd.items() if n in s.clamps or n == s.into or _near(boxes[n], reach)}
    out = H.check_screw(s, near) + driver_faults(s, near)
    if s.thread == "tapped" and s.into in near:
        b = boxes[s.into]
        height = b[5] - b[2]
        if s.engagement > height / 2:
            out.append(("length", f"{s.engagement:.1f} mm into a {height:g} mm standoff: past its middle"))
    out += bush_faults(j, s, near)
    if j.arm:
        out += arm_clamp_faults(j, s, near, plastic)
    return out


def lifted(name: str, covered_by) -> bool:
    """Whether `covered_by` really names this part: itself or one of its copies ("leg#2"), not a longer name that
    only starts the same. The battery comes off in one movement; the battery pad stays strapped to the plate."""
    return name.split("#")[0] in covered_by


def driver_faults(s: H.Screw, wd: dict) -> list[tuple[str, str]]:
    """`hardware` matches `covered_by` by prefix, so "battery" would excuse "battery_pad" as well. This looks at
    the parts it let through by that accident."""
    if s.bench:
        return []
    excused = {n: p for n, p in wd.items() if n.startswith(s.covered_by) and not lifted(n, s.covered_by)}
    key = H.driver(s)
    hits = {n: round(v, 2) for n, p in excused.items() if (v := H.overlap(p, key)) > EPS}
    return [("driver", f"the driver's path is blocked by {hits}")] if hits else []


def bush_faults(j: Joint, s: H.Screw, wd: dict) -> list[tuple[str, str]]:
    """The metal rings fit their place, and a washer really holds the printed part it is there for."""
    out = []
    for b in j.bushes:
        ring = H.rod(s.at, s.axis, b.s0, b.s1, b.od, b.bore)
        own = tuple(x.name for x in j.bushes)
        hits = {n: round(v, 2) for n, p in wd.items() if not n.startswith(own) and (v := H.overlap(p, ring)) > EPS}
        if hits:
            out.append(("bush", f"{b.name} cuts into {hits}"))
    if j.traps:
        washer = max(j.bushes, key=lambda b: b.od)
        sleeve = min(j.bushes, key=lambda b: b.od)
        inward = washer.s1 <= sleeve.s0 + EPS
        s0, s1 = (washer.s1, washer.s1 + 0.4) if inward else (washer.s0 - 0.4, washer.s0)
        held = 0.0
        if washer.od > sleeve.od + 0.5:
            rim = H.rod(s.at, s.axis, s0, s1, washer.od, sleeve.od + 0.4)
            held = sum(H.overlap(p, rim) for n, p in wd.items() if n.startswith(j.traps)) / rim.volume
        if held < 0.6:
            out.append(("bush", f"{washer.name} holds {j.traps} on {100 * held:.0f}% of its rim"))
    return out


def arm_clamp_faults(j: Joint, s: H.Screw, wd: dict, plastic: set[str]) -> list[tuple[str, str]]:
    """The load path of a bolt that holds an arm: a ring round its shank, from the head to the thread, must be
    metal or carbon. The ring is measured in the assembled solids, so a wrong declaration cannot hide plastic."""
    ring = H.rod(s.at, s.axis, 0.0, s.grip, COLUMN[1], COLUMN[0])
    soft = {n: round(v, 2) for n in sorted(plastic & set(wd)) if (v := H.overlap(wd[n], ring)) > EPS}
    out = []
    if soft:
        out.append(("clamp", f"printed plastic in the clamp of an arm bolt: {soft}"))
    hard = sum(H.overlap(p, ring) for n, p in wd.items() if n not in plastic)
    need = 0.6 if j.name in ("stack", "motor") else 0.95  # the root is open round a stack bolt, the pad is slotted
    if hard < need * ring.volume:
        out.append(("clamp", f"only {100 * hard / ring.volume:.0f}% of the clamp is metal or carbon"))
    return out


# --- checks ------------------------------------------------------------------------------------------
def joint_rows(js, wd: dict, plastic: set[str], prefix: str = "joint") -> list[Row]:
    boxes = {n: _box(p) for n, p in wd.items()}
    bad: dict[str, list[str]] = {}
    for j, s in fit(js, wd):
        for kind, text in faults(j, s, wd, plastic, boxes):
            bad.setdefault(j.name, []).append(f"{s.name} {kind}: {text}")
    rows = []
    for j in js:
        good = f"{j.qty} x {j.item}, grip {j.grip:.1f} mm, {j.length - j.grip:.1f} mm past it"
        rows.append((f"{prefix} {j.name}", j.name not in bad, "; ".join(bad.get(j.name, [])[:4]) or good))
    return rows


def collision_row(js, wd: dict) -> Row:
    bodies = [(s.name, H.body(s)) for _j, s in fit(js, wd)]
    boxes = {n: _box(b) for n, b in bodies}
    hits = [
        (a, b, round(v, 2))
        for (a, pa), (b, pb) in combinations(bodies, 2)
        if _near(boxes[a], boxes[b]) and (v := H.overlap(pa, pb)) > EPS
    ]
    return (f"no two of the {len(bodies)} screws touch", not hits, str(hits or "none"))


def ground_row(js, wd: dict, plastic: set[str]) -> Row:
    """What the quad stands on is a printed part, and every screw head is at least a millimetre above it."""
    feet = min((_box(wd[n])[2] for n in plastic), default=0.0)
    low = min((_box(H.body(s))[2], s.name) for _j, s in fit(js, wd))
    return (
        "no screw head touches the ground",
        low[0] >= feet + 1.0,
        f"feet to Z {feet:.2f}, lowest screw {low[1]} to Z {low[0]:.2f}",
    )


def hole_row(js) -> Row:
    """Every bolt hole of the three plates has a screw through it, unless it is one of the spare patterns."""
    shanks = [
        (x, y, min(z, z + j.axis[2] * j.length), max(z, z + j.axis[2] * j.length))
        for j in js
        if abs(j.axis[2]) > 0.99
        for x, y, z in j.at
    ]
    middle = {
        "plate_bottom": P.Z_BOTTOM + P.T_BOTTOM / 2,
        "plate_mid": P.Z_MID + P.T_MID / 2,
        "plate_top": P.Z_TOP + P.T_TOP / 2,
    }
    orphans = []
    for name, z in middle.items():
        for h in F.SHEETS[name]().holes:
            if h.name in SPARE:
                continue
            if not any(hypot(h.x - x, h.y - y) < 0.05 and z0 < z < z1 for x, y, z0, z1 in shanks):
                orphans.append(f"{name} {h.name} ({h.x:.1f}, {h.y:.1f})")
    return ("every bolt hole in the plates has its screw", not orphans, "; ".join(orphans) or "none left over")


SLIDE = (1.0, 3.0, 6.0, 10.0, 15.0, 21.0, 28.0, 36.0, 45.0, 55.0, 70.0)


def _quadrant(x: float, y: float) -> str:
    return f"{'front' if y > 0 else 'rear'}_{'right' if x > 0 else 'left'}"


def arm_bolts_to_undo(js, quad: str = "front_right") -> int:
    """Bolts that have to come out for one arm (the stack bolts only have to be slackened)."""
    own = [j for j in js if j.arm and j.name not in ("stack", "motor")]
    return sum(1 for j in own for x, y, _z in j.at if _quadrant(x, y) == quad)


def arm_release_row(js, wd: dict) -> Row:
    """With its own bolts out and the stack bolts left standing, each of the four arms slides out along its axis."""
    off = [j for j in js if j.arm and j.name not in ("stack", "motor")]
    loose = {n for n in wd if n.startswith(RIDES_ON_ARM)} | set(bush_solids(off))
    stay = [(s.name, H.body(s)) for j, s in fit(js, wd) if j not in off and j.name != "motor"]
    solids = [(n, p) for n, p in wd.items() if n not in loose] + stay
    boxes = {n: _box(p) for n, p in solids}
    hits: dict[str, dict[str, float]] = {}
    for quad, (mx, my) in P.MOTORS.items():
        tag = f"arm_{quad}"
        dx, dy = (P.ARM_DIR[0] if mx > 0 else -P.ARM_DIR[0]), (P.ARM_DIR[1] if my > 0 else -P.ARM_DIR[1])
        for d in SLIDE:
            moved = wd[tag].translate((d * dx, d * dy, 0.0))
            mb = _box(moved)
            for n, p in solids:
                if n in (tag, f"motor_{quad}") or not _near(boxes[n], mb):
                    continue
                if (v := H.overlap(moved, p)) > 0.05:
                    row = hits.setdefault(tag, {})
                    row[n] = round(max(v, row.get(n, 0.0)), 2)
    counts = sorted({arm_bolts_to_undo(js, q) for q in P.MOTORS})
    k = " or ".join(str(c) for c in counts)
    return (
        f"each of the four arms slides out with its {k} bolts undone and the stack bolts slackened",
        not hits,
        f"blocked by {hits}" if hits else f"{SLIDE[-1]:g} mm along its own axis, clear",
    )


def checks() -> list[Row]:
    from stinger import accessories as A

    acc = A.assembly()
    js = list(joints())
    wd, plastic = world(acc, js), polymers(acc)
    rows = joint_rows(js, wd, plastic)
    rows += motors.checks(wd, js)
    rows += [collision_row(js, wd), ground_row(js, wd, plastic), hole_row(js), arm_release_row(js, wd)]
    for v in A.build_all():  # a variant is checked on a frame that wears only what it is screwed to
        if v.in_assembly or not v.joints:
            continue
        worn = [*(a for a in A.assembly() if a.name in v.needs), v]
        own = [j for j in fitted(worn) if j in v.joints]
        rows += joint_rows(own, world(worn, own), polymers(worn), f"variant {v.name}, joint")
    return rows


# --- shopping list ---------------------------------------------------------------------------------------
def shopping_list() -> list[dict]:
    """The screws, nuts, washers and spacers of the dressed frame, longest first."""
    rows: dict[str, dict] = {}

    def add(item: str, qty: int, where: str, key: tuple) -> None:
        row = rows.setdefault(item, {"item": item, "qty": 0, "where": [], "key": key})
        row["qty"] += qty
        if where and where not in row["where"]:
            row["where"].append(where)

    for j in joints():
        kind = 2 if j.kind == "motor" else 1 if j.size.startswith("M3") else 3
        add(j.item, j.qty, j.where or j.name.replace("_", " "), (kind, -j.length))
        for b in j.bushes:
            add(b.item, j.qty, j.where or j.name.replace("_", " "), (4, 0))
    out = sorted(rows.values(), key=lambda r: (r["key"], r["item"]))
    return [{"item": r["item"], "qty": r["qty"], "where": "; ".join(r["where"])} for r in out]
