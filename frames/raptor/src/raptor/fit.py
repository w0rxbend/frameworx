"""Does everything on board have room where the design puts it, and does it come out again? Part of the checks on the
dressed frame.

The engine asks this of the stack, the video transmitter, the camera and the battery against the bare carbon. Here every
piece of gear is held against every carbon plate, printed part and screw, the capacitor is lifted out, and the side
panels are taken off the way their note says.
"""

from functools import lru_cache

from stinger import checks as C
from stinger import equipment as E
from stinger import fastening
from stinger import frame as F
from stinger import hardware as H

Row = tuple[str, bool, str]
# the screws that hold a piece of gear go into it
OWN = {"esc": "screw stack", "fc": "screw stack", "camera": "screw camera_mount", "motor": "screw motor"}
CAN_GAP = 1.0  # mm: the least between the capacitor's sleeve and any cut edge of carbon
LIFT = 30.0  # mm: the can is out of the saddle and past everything by then
OFF_FIRST = ("plate_top", "battery", "gopro_mount", "crown", "xt60", "power_lead")
OFF_FIRST += ("screw top_", "screw gopro", "screw crown")
SNAP = 4.0  # mm: over the first of them a panel's own rings are still opening round their standoffs


@lru_cache(maxsize=1)
def scene() -> dict:
    """name -> solid: the carbon, the prints, the gear and the screws, each in its place. The blades are left out."""
    from stinger import accessories as A

    fitted = A.assembly()
    joints = list(fastening.joints())
    world = fastening.world(fitted, joints)
    screws = {f"screw {s.name}": H.body(s) for _j, s in fastening.fit(joints, world)}
    return {**F.parts(), **fastening.placed(fitted), **gear(), **screws}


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


def gear_rows(solids: dict | None = None) -> list[Row]:
    solids = solids or scene()
    boxes = _boxes(solids)
    probes = {**gear(), "vtx 30.5": E.vtx_large()}
    if "capacitor" in solids:
        probes["capacitor"] = solids["capacitor"]
    frame = {n: p for n, p in solids.items() if n not in probes}
    found = {}
    for name, part in probes.items():
        mine = OWN.get(name.split("_")[0], "\0")
        if cut := {n: v for n, v in hits(part, frame, boxes).items() if not n.startswith(mine)}:
            found[name] = cut
    can = probes["capacitor"]
    gap, who = min((can.distance_to(p), n) for n, p in F.parts().items())
    return [
        ("every piece of gear has its place to itself", not found, str(found or f"{len(probes)} pieces, nothing cut")),
        (
            "the capacitor keeps off the cut edges of the carbon",
            gap >= CAN_GAP,
            f"{gap:.2f} mm to {who}, {CAN_GAP:g} wanted",
        ),
    ]


def way(names: tuple[str, ...], solids: dict, steps, skip: tuple[str, ...] = ()) -> dict:
    """What these parts touch on the way: {name: [mm along the way, mm3]}, the first time each."""
    boxes, out = _boxes(solids), {}
    others = {n: p for n, p in solids.items() if n not in names and not n.startswith(skip or ("\0",))}
    for at, by in steps:
        for name in names:
            for n, v in hits(solids[name].translate(by), others, boxes).items():
                out.setdefault(n, [at, v])
    return out


def can_rows(solids: dict | None = None) -> list[Row]:
    solids = {**(solids or scene()), "vtx 30.5": E.vtx_large()}
    steps = [(d, (0.0, 0.0, d)) for d in [0.5 * k for k in range(1, 9)] + [float(k) for k in range(5, int(LIFT) + 1)]]
    found = way(("capacitor",), solids, steps, OFF_FIRST)
    return [
        (
            "the capacitor lifts straight out with the top plate off",
            not found,
            f"touches {found}" if found else f"{LIFT:g} mm up, clear of everything, its zip tie cut",
        )
    ]


def panel_rows(solids: dict | None = None) -> list[Row]:
    """Outward past its rings, then up, with everything else still on the frame; the blades are turned away."""
    from raptor.accessories import panels  # not at the top: it would hide the engine's `accessories` in the package

    solids, rows = solids or scene(), []
    for name in ("panel_front_right", "panel_front_left", "panel_rear_right", "panel_rear_left"):
        side = 1.0 if name.endswith("right") else -1.0
        out, up = panels.OFF[name.split("_")[1]]
        steps = [(d, (side * d, 0.0, 0.0)) for d in [0.5 * k for k in range(1, 9)] + list(range(5, int(out) + 1))]
        steps += [(out + d, (side * out, 0.0, float(d))) for d in range(1, int(up) + 1, 2)]
        found = way((name,), solids, steps)
        rings = {n for n, (at, _v) in found.items() if n.startswith("standoff_") and at < SNAP}
        late = way((name,), {n: solids[n] for n in (name, *rings)}, [s for s in steps if s[0] >= SNAP])
        found = {n: v for n, v in found.items() if n not in rings} | late
        rows.append(
            (
                f"{name} comes off by hand",
                not found and len(rings) == 2,
                f"touches {found}" if found else f"{out:g} mm out past its {len(rings)} rings, then up, clear",
            )
        )
    return rows


def checks() -> list[Row]:
    return gear_rows() + can_rows() + panel_rows()
