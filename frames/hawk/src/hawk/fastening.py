"""How Hawk 7" is held together: every screw, every part trapped by its shape and every glued face, and the
checks that each of them is real (hardware.py does the geometry).

The positions come from params.py, the features (lugs, bosses, ears, pilots, counterbores) from shell.py and
accessories; a screw declared here that does not find its hole, its thread, its seat, room for its head and
a path for its driver fails `hawk check`."""

from functools import lru_cache

from hawk import accessories as ACC
from hawk import gear as G
from hawk import geometry as GEO
from hawk import params as P
from hawk import shell as S
from hawk.hardware import (
    SIZES,
    Bond,
    Capture,
    Screw,
    check_bond,
    check_capture,
    check_screw,
    fixings,
    hardware_list,
    load_paths,
)

Row = tuple[str, bool, str]
UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
KINDS = {
    "hole": "every screw has its hole, walled round, and nothing else in its way",
    "thread": "every screw has its thread: an insert's boss, a pilot, a standoff, a nut's seat",
    "length": "every screw is the right length for its thread",
    "seat": "every screw head has a seat",
    "head": "every screw head has room",
    "driver": "every screw has a straight path for its driver",
}


def _quad_of(xy) -> str:
    return next(q for q in P.QUADS if GEO.in_quad(q, xy))


def _arm_frame(q: str) -> tuple:
    dx, dy = P.arm_dir(q)
    return ((dx, dy, 0.0), (-dy, dx, 0.0), UP)


def _fairing_name(q: str) -> str:
    return f"arm_fairing_front:{q}" if q.startswith("front") else f"arm_fairing_rear:{q}"


@lru_cache(maxsize=1)
def screws() -> tuple[Screw, ...]:
    out: list[Screw] = []
    sandwich = P.Z_FLOOR - P.Z_BOTTOM  # bottom plate (2.5), arm (8), clamp plate (2) = 12.5 mm

    # ---- the carbon skeleton ------------------------------------------------------------------------------
    for i, (x, y) in enumerate(P.STACK_STANDOFFS):
        q = _quad_of((x, y))
        stack = ("bottom_plate", f"arm_{q}", "clamp_plate")
        out.append(
            Screw(f"frame/stack_{i}", "M3", "button", 16.0, (x, y, P.Z_BOTTOM), UP, sandwich, stack,
                  f"standoff_stack_{i}", "tapped", note="clamps the arm's root and carries the stack standoff")
        )  # fmt: skip
        out.append(
            Screw(f"deck/stack_{i}", "M3", "button", 6.0, (x, y, P.Z_TOP), DOWN, P.T_DECK, ("top_deck",),
                  f"standoff_stack_{i}", "tapped", covered_by=("battery",),
                  note="under the battery: the pad has a hole over each")
        )  # fmt: skip
    for q in P.QUADS:
        stack = ("bottom_plate", f"arm_{q}", "clamp_plate")
        for tag, u, hidden in (("in", P.U_BOLT, ("belly_tub",)), ("out", P.U_BOLT2, ())):
            x, y = P.on_arm(q, u)
            out.append(
                Screw(f"frame/arm_{tag}_{q}", "M3", "button", 20.0, (x, y, P.Z_BOTTOM), UP, sandwich, stack,
                      "nut", "nut", covered_by=hidden,
                      note="the outer one, in the ears, is the arm's root" if tag == "out" else "")
            )  # fmt: skip
    for i, (x, y) in enumerate(P.REAR_STANDOFFS):
        out.append(
            Screw(f"frame/rear_{i}", "M3", "button", 6.0, (x, y, P.Z_BOTTOM), UP, P.T_BOTTOM, ("bottom_plate",),
                  f"standoff_rear_{i}", "tapped")
        )  # fmt: skip
        out.append(
            Screw(f"tail/deck_{i}", "M3", "button", 10.0, (x, y, P.Z_TOP + S.TAIL_LUG_H), DOWN,
                  S.TAIL_LUG_H + P.T_DECK, ("tail_unit", "top_deck"), f"standoff_rear_{i}", "tapped",
                  note="the rear deck screws, through the tail pod's lugs")
        )  # fmt: skip

    # ---- motors: both patterns are checked, one set is bought ---------------------------------------------
    for q in P.QUADS:
        u_m = P.arm_len(q)
        for size in P.MOTOR_HOLES:
            h = size / 2
            for k, (a, b) in enumerate((a, b) for a in (1, -1) for b in (1, -1)):
                x, y = P.on_arm(q, u_m + a * h, b * h)
                out.append(
                    Screw(f"motor/{q}_{size:g}_{k}", "M3", "socket", P.T_ARM + 4.0, (x, y, P.Z_ARM), UP, P.T_ARM,
                          (f"arm_{q}",), f"motor_{q}", "device", covered_by=(f"landing_leg:{q}",),
                          alt=size != P.MOTOR_HOLES[-1],
                          note="check the motor's thread depth: 4 mm goes in")
                )  # fmt: skip

    # ---- the hull -----------------------------------------------------------------------------------------
    seat_z = P.Z_BELLY + P.LUG_CBORE
    for i, (x, y) in enumerate(P.HULL_LUGS):
        out.append(
            Screw(f"hull/lug_{i}", "M3", "socket", 10.0, (x, y, seat_z), UP, P.Z_SPLIT - seat_z, ("belly_tub",),
                  "fuselage_top", "insert", note="pulls the two shells together onto the clamp ears")
        )  # fmt: skip
    for i, (x, y) in enumerate(P.SHOE_SCREWS):
        out.append(
            Screw(f"shoe/{i}", "M2", "pan", 6.0, (x, y, P.Z_TOP - P.WALL), UP, P.WALL,
                  ("fuselage_top",), "action_shoe", "self_tap", bench=True,
                  note="from inside the top shell's front roof, before it goes on the frame")
        )  # fmt: skip
    side_grip = S.SIDE_WALL_X - S.SIDE_INNER_X
    for side, sx in (("right", 1), ("left", -1)):
        for i, y in enumerate(P.SIDE_SCREWS_Y):
            out.append(
                Screw(f"side/{side}_{i}", "M2", "pan", 6.0, (sx * S.SIDE_INNER_X, y, P.SIDE_SCREW_Z),
                      (sx * 1.0, 0.0, 0.0), side_grip, ("fuselage_top",), f"side_accent:{side}", "self_tap",
                      bench=True, note="from inside the top shell, before it goes on the frame")
            )  # fmt: skip

    # ---- the arms' armor ----------------------------------------------------------------------------------
    for q in P.QUADS:
        at, axis, grip = S.pin_seat(q)
        fairing = _fairing_name(q)
        out.append(
            Screw(f"fairing/pin_{q}", "M3", "button", P.PIN_LEN, at, axis, grip, (fairing,), fairing, "insert",
                  span=P.arm_width(P.PIN_U) + 2 * P.GAP, note="a cross pin under the arm, clear of the carbon")
        )  # fmt: skip
        ear_grip = 2 * P.POD_EAR_H + P.GAP - P.NUT_POCKET
        for i, (x, y) in enumerate(S.pod_ears(q)):
            out.append(
                Screw(f"pod/{q}_{i}", "M3", "button", 14.0, (x, y, P.Z_ARM + P.POD_EAR_H), DOWN, ear_grip,
                      (f"motor_pod:{q}", f"landing_leg:{q}"), "nut", "nut", washer=True,
                      covered_by=("prop_",), note="snug, not tight: both ears are TPU")
            )  # fmt: skip

    # ---- inside -------------------------------------------------------------------------------------------
    for i, (x, y) in enumerate(P.CRADLE_HOLES):
        out.append(
            Screw(f"cradle/base_{i}", "M2", "pan", 6.0, (x, y, P.Z_BOTTOM), UP, P.T_BOTTOM, ("bottom_plate",),
                  "camera_cradle", "self_tap")
        )  # fmt: skip
    cheek = ACC.cradle_cheek()
    for side, sx in (("right", 1), ("left", -1)):
        clamped = ("camera_cradle", "camera_shim") if sx > 0 else ("camera_cradle",)
        out.append(
            Screw(f"cradle/pivot_{side}", "M2", "socket", 6.0, (sx * cheek, G.CAM_PIVOT[1], G.CAM_PIVOT[2]),
                  (-sx * 1.0, 0.0, 0.0), ACC.CRADLE_T + 0.35, clamped, "camera", "device",
                  note="the camera's own side screws, through the ports in the hull's flanks")
        )  # fmt: skip
    for i, (x, y) in enumerate(P.VTX_TRAY_HOLES):
        out.append(
            Screw(f"vtx/{i}", "M2", "pan", 6.0, (x, y, P.Z_BOTTOM), UP, P.T_BOTTOM, ("bottom_plate",),
                  "vtx_tray", "self_tap")
        )  # fmt: skip
    for i, (x, y) in enumerate(P.CAP_HOLES):
        q = _quad_of((x, y))
        out.append(
            Screw(f"cap/{i}", "M2", "pan", 16.0, (x, y, P.Z_BOTTOM), UP, sandwich,
                  ("bottom_plate", f"arm_{q}", "clamp_plate"), "cap_cradle", "self_tap")
        )  # fmt: skip
    return tuple(out)


@lru_cache(maxsize=1)
def captures() -> tuple[Capture, ...]:
    carbon = ("bottom_plate", "clamp_plate", "arm_")
    out = [Capture("hull clamshell", ("fuselage_top", "belly_tub"), carbon)]
    for q in P.QUADS:
        out.append(
            Capture(f"pad clamp {q}", (f"motor_pod:{q}", f"landing_leg:{q}"), (f"arm_{q}",), frame=_arm_frame(q))
        )
        out.append(
            Capture(
                f"fairing seat {q}",
                (_fairing_name(q),),
                (f"arm_{q}", "clamp_plate", f"motor_pod:{q}"),
                frame=_arm_frame(q),
            )
        )
    return tuple(out)


@lru_cache(maxsize=1)
def bonds() -> tuple[Bond, ...]:
    return (Bond("pad glued to the deck", "battery_pad", "top_deck", DOWN, area_min=2000.0),)


@lru_cache(maxsize=1)
def world() -> dict:
    """Every solid of the assembled aircraft by name. The motor screw heads drawn in gear.py are left out:
    here the motor screws are screws."""
    out = dict(GEO.parts())
    out.update(ACC.placed(everything=True))
    out.update({n: p for n, (p, _c, _o) in G.build().items() if not n.startswith("motor_screws")})
    return out


def roots() -> list[str]:
    return list(GEO.parts())


@lru_cache(maxsize=1)
def problems() -> dict:
    """Every screw's problems, by kind: {kind: {screw name: text}}."""
    out: dict[str, dict[str, str]] = {k: {} for k in KINDS}
    w = world()
    for s in screws():
        for kind, text in check_screw(s, w):
            out[kind][s.name] = text if s.name not in out[kind] else out[kind][s.name] + "; " + text
    return out


@lru_cache(maxsize=1)
def paths() -> dict:
    return load_paths(roots(), list(screws()), list(captures()), list(bonds()), world())


def held(acc) -> tuple[bool, str]:
    """One printed part: is it fastened at two points (or trapped, or glued), and does it reach the carbon?"""
    bad, chains = [], []
    for name in acc.placed():
        n = fixings(name, list(screws()), list(captures()), list(bonds()))
        chain = paths().get(name)
        if chain is None:
            bad.append(f"{name}: no load path to the carbon")
            continue
        if n < (2 if acc.in_assembly else 1):
            bad.append(f"{name}: held at {n} point(s)")
        chains.append(" > ".join(f"{how} > {to}" for how, to in reversed(chain)))
    if bad:
        return False, "; ".join(bad)
    first = chains[0]
    return True, first if len(chains) == 1 else f"{first} (and {len(chains) - 1} more like it)"


def hardware() -> list[dict]:
    return hardware_list(list(screws()), list(bonds()))


def hardware_mass() -> float:
    return round(sum(r["mass_g"] for r in hardware()), 1)


def tip_hardware_mass(q: str = P.QUADS[0]) -> float:
    """Screws, nuts and washers that ride on one motor pad: the motor's four and the collar's two."""
    from hawk.hardware import mass

    return sum(mass(s) for s in screws() if not s.alt and s.name.startswith((f"motor/{q}_", f"pod/{q}_")))


def fastening_checks() -> list[Row]:
    rows: list[Row] = []
    all_screws = list(screws())
    n = len(all_screws)
    found = problems()
    for kind, title in KINDS.items():
        bad = found[kind]
        detail = "; ".join(f"{k}: {v}" for k, v in bad.items()) if bad else f"{n} screws"
        if kind == "driver" and not bad:
            hidden = sum(1 for s in all_screws if s.covered_by)
            bench = sum(1 for s in all_screws if s.bench)
            detail = f"{n - hidden - bench} reachable as built, {hidden} behind a part that comes off, {bench} bench"
        rows.append((title, not bad, detail))

    w = world()
    loose = {c.name: v for c in captures() if (v := check_capture(c, w, all_screws))}
    rows.append(
        (
            "every trapped part is trapped in all six directions",
            not loose,
            "; ".join(f"{k}: free along {', '.join(v)}" for k, v in loose.items()) or f"{len(captures())} captures",
        )
    )
    glued = {b.name: check_bond(b, w) for b in bonds()}
    rows.append(
        (
            "every glued part has its contact face",
            all(ok for ok, _a in glued.values()),
            ", ".join(f"{k}: {a:.0f} mm2" for k, (_ok, a) in glued.items()),
        )
    )
    printed = ACC.placed(everything=True)
    lost = [name for name in printed if paths().get(name) is None]
    rows.append(
        (
            "every printed part has a load path to the carbon",
            not lost,
            ", ".join(lost) or f"{len(printed)} pieces",
        )
    )
    # the motor screws against everything printed, with the same clearance the ski's pockets give them
    from hawk.hardware import head, shank

    hits = {}
    for s in all_screws:
        if s.name.startswith("motor/"):
            solid = head(s, grow=0.2) + shank(s)
            for name, part in printed.items():
                if (v := ACC.overlap(part, solid)) > 1e-3:
                    hits[f"{s.name} in {name}"] = round(v, 2)
    count = sum(1 for s in all_screws if s.name.startswith("motor/"))
    rows.append(
        (
            "motor screws and their heads clear every printed part (16 x 16 and 19 x 19)",
            not hits,
            str(hits) if hits else f"{count} positions",
        )
    )
    sizes = sorted({(s.size, s.head) for s in all_screws})
    known = all(s.size in SIZES and s.head in SIZES[s.size].heads for s in all_screws)
    items = hardware()
    rows.append(
        (
            "hardware list adds up",
            known and sum(r["qty"] for r in items if "screw" in r["item"]) == sum(1 for s in all_screws if not s.alt),
            f"{len(items)} lines, {sum(r['qty'] for r in items)} pieces, {hardware_mass():g} g; "
            + ", ".join(f"{a} {b}" for a, b in sizes),
        )
    )
    return rows
