"""Fastback's checks: the carbon skeleton (holes, webs, prop discs, the electronics it must hold, the arm cut
files), then the whole aircraft (its stance and the arms' first bending mode). The printed parts' own checks
are in accessories/base.py, the screws' in fastening.py."""

from itertools import combinations
from math import hypot

from fastback import gear as G
from fastback import geometry as GEO
from fastback import params as P
from fastback.hardware import overlap

Row = tuple[str, bool, str]
EPS = 1e-3
CARBON = 1.55e-3
ALUMINIUM = 2.7e-3
PETG = 1.27e-3
TPU = 1.21e-3
MIN_WEB = 2.0


def bore(part, xy, d: float, z0: float, z1: float) -> tuple[bool, str]:
    pin = GEO.cyl(*xy, z0, z1, d)
    ring = GEO.cyl(*xy, z0, z1, d + 2.4) - GEO.cyl(*xy, z0 - 1, z1 + 1, d + 0.4)
    inside, around = overlap(part, pin), overlap(part, ring)
    return inside < EPS and around > EPS, f"{inside:.3f} mm3 in bore, {around:.1f} mm3 around"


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


def arm_cut_files() -> tuple[bool, str]:
    """Every arm on the quad is one of the arm cut files, or that plate turned over, and the counts add up."""
    from build123d import Plane, mirror

    cut = {k: make() for k, make in GEO.PLATES.items() if k.startswith("arm")}
    used = dict.fromkeys(cut, 0)
    bad = []
    for q in P.QUADS:
        face = GEO.arm(q).face
        if P.sign(q)[0] < 0:
            face = mirror(face, Plane.YZ)  # a left-hand arm is a right-hand plate turned over
        match = [k for k, plate in cut.items() if (face - plate.face).area + (plate.face - face).area < 0.5]
        if match:
            used[match[0]] += 1
        else:
            bad.append(q)
    short = [f"{k} cut x{cut[k].count}, used x{n}" for k, n in used.items() if n != cut[k].count]
    ok = not bad and not short
    detail = ", ".join(f"{k} x{n}" for k, n in used.items()) if ok else "; ".join(bad + short)
    return ok, detail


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

    bp, cp, dk = parts["bottom_plate"], parts["clamp_plate"], parts["top_deck"]
    bad = []
    for xy in GEO.clamp_bolts():
        for nm, pt, z0, z1 in (("bottom", bp, P.Z_BOTTOM, P.Z_ARM), ("clamp", cp, P.Z_CLAMP, P.Z_FLOOR)):
            ok, det = bore(pt, xy, 3.0, z0 + 0.05, z1 - 0.05)
            if not ok:
                bad.append(f"{nm} {xy}: {det}")
    for xy in P.STANDOFFS:
        ok, det = bore(dk, xy, 3.0, P.Z_DECK + 0.05, P.Z_TOP - 0.05)
        if not ok:
            bad.append(f"deck {xy}: {det}")
    for q in P.QUADS:
        arm_p = parts[f"arm_{q}"]
        for xy in GEO.motor_holes(q):
            ok, det = bore(arm_p, xy, 3.0, P.Z_ARM + 0.05, P.Z_CLAMP - 0.05)
            if not ok:
                bad.append(f"motor {q} {xy}: {det}")

    rows.append(("every bolt has its hole, walled round", not bad, "; ".join(bad) or "stack, clamp, standoffs, motors"))

    gaps = [hypot(a[0] - b[0], a[1] - b[1]) - P.PROP_D for a, b in combinations(P.MOTORS.values(), 2)]
    rows.append(("props clear each other", min(gaps) >= P.TIP_GAP_MIN, f"{min(gaps):.1f} mm between tips"))
    lolly = G.lollipop()
    for q, xy in P.MOTORS.items():
        k = G.keepout(xy)
        inside = {n: round(v, 2) for n, p in parts.items() if (v := overlap(p, k)) > EPS}
        rows.append((f"prop {q}: skeleton {P.PROP_MARGIN} mm outside its disc", not inside, str(inside or "clear")))
        v = overlap(lolly, k)
        rows.append((f"prop {q}: clear of lollipop antenna", v < EPS, f"{v:.2f} mm3"))

    gear = G.build()
    probes = {
        "4-in-1 ESC": gear["esc"][0],
        "flight controller": gear["fc"][0],
        "receiver": gear["rx"][0],
        "VTX in tail bay": gear["vtx"][0],
        f"camera {G.TILT[0]:g}-{G.TILT[1]:g} deg": G.camera_sweep(),
        "battery on deck": gear["battery"][0],
        "ESC capacitor": gear["capacitor"][0],
    }
    if P.HAS_GPS:
        probes["GPS module"] = gear["gps"][0]
    if P.HAS_ACTION_CAM:
        probes["action camera"] = gear["action_cam"][0]
    for label, probe in probes.items():
        inside = {n: round(v, 2) for n, p in parts.items() if (v := overlap(p, probe)) > EPS}
        rows.append((f"{label} fits the skeleton", not inside, str(inside or "clear")))

    kit = {n: p for n, (p, _c, _o) in gear.items() if not n.startswith(("prop", "camera"))}
    kit["camera sweep"] = probes[f"camera {G.TILT[0]:g}-{G.TILT[1]:g} deg"]
    hits = [(a, b, round(v, 1)) for (a, pa), (b, pb) in combinations(kit.items(), 2) if (v := overlap(pa, pb)) > EPS]
    rows.append(("electronics, battery and motors clear each other", not hits, str(hits or "none")))
    ok, detail = arm_cut_files()
    rows.append(("each arm is one of the cut files (left arms turned over)", ok, detail))
    for name, make in GEO.PLATES.items():
        web = plate_web(make().face)
        rows.append((f"{name}: narrowest carbon web", web >= MIN_WEB - 1e-6, f"{web:.2f} mm"))
    c, a = carbon_mass()
    rows.append(
        (f"skeleton mass under {P.MASS_LIMIT:g} g", c + a < P.MASS_LIMIT, f"{c:.1f} g carbon + {a:.1f} g standoffs")
    )
    return rows


LEGS = "landing_leg"  # the printed part the aircraft stands on


def skin_checks() -> list[Row]:
    """The whole aircraft: how it stands, and how its arms ring."""
    from fastback import accessories as ACC
    from fastback import analysis as AN

    rows: list[Row] = []
    legs = [a for a in ACC.assembly() if a.name == LEGS]
    lows = [p.bounding_box().min.Z for a in legs for p in (a.part, *a.instances)]
    ground = min(lows)
    rest = [p for a in ACC.assembly() if a.name != LEGS for p in (a.part, *a.instances)]
    rest += [p for n, (p, _c, _o) in G.build().items() if not n.startswith("prop")]
    rest += list(GEO.parts().values())
    lowest_else = min(p.bounding_box().min.Z for p in rest)
    ok = max(lows) - ground < 1e-3 and lowest_else - ground >= 10.0
    rows.append(
        (
            "stands level on 4 landing pods, belly >= 10 mm above ground",
            ok,
            f"pods at z {ground:.1f}; next lowest {lowest_else - ground:.1f} mm up",
        )
    )
    ok, detail = AN.verdict()
    rows.append((f"arms' first bending mode at least {AN.TARGET_HZ:g} Hz with all the pad carries", ok, detail))
    return rows


def report(rows: list[Row]) -> bool:
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    failed = sum(1 for r in rows if not r[1])
    print(f"{len(rows) - failed}/{len(rows)} checks passed")
    return failed == 0
