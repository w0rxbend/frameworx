"""How Swift is held together: every screw, every part trapped by its shape and every glued face, and the
checks that each of them is real (hardware.py does the geometry).

The positions come from params.py, the features (bosses, lugs, pilots, recesses, nut pockets) from shell.py and
accessories; a screw declared here that does not find its hole, its thread, its seat, room for its head and a
path for its driver fails `swift check`."""

from functools import lru_cache
from itertools import pairwise
from math import hypot

from build123d import Plane, SlotCenterToCenter, extrude

from swift import accessories as ACC
from swift import gear as G
from swift import geometry as GEO
from swift import params as P
from swift import shell as S
from swift.accessories import camera_cradle as CC
from swift.accessories.shells import sleeve_at
from swift.hardware import (
    Bond,
    Capture,
    Screw,
    body,
    check_bond,
    check_capture,
    check_screw,
    fixings,
    hardware_list,
    load_paths,
    mass,
)

Row = tuple[str, bool, str]
UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
KINDS = {
    "hole": "every screw has its hole, walled round, and nothing else in its way",
    "thread": "every screw has its thread: a pilot, a standoff, a nut's seat, a motor",
    "length": "every screw is the right length for its thread",
    "seat": "every screw head has a seat",
    "head": "every screw head has room",
    "driver": "every screw has a straight path for its driver",
}


def _arm_frame(q: str) -> tuple:
    dx, dy = P.arm_dir(q)
    return ((dx, dy, 0.0), (-dy, dx, 0.0), UP)


@lru_cache(maxsize=1)
def screws() -> tuple[Screw, ...]:
    out: list[Screw] = []
    z_post = P.Z_DECK - P.STANDOFF_L
    for i, (x, y) in enumerate(P.STANDOFFS):
        out.append(
            Screw(f"stack/bolt_{i}", "M3", "button", P.STACK_BOLT, (x, y, 0.0), UP, z_post,
                  ("plate", f"stack_nut_{i}", "esc", f"stack_washer_{i}", "fc", f"stack_shim_{i}"),
                  f"standoff_{i}", "tapped",
                  covered_by=("belly_pad",), note="tighten its lock nut on the plate first, then stack the boards")
        )  # fmt: skip
        out.append(
            Screw(f"stack/deck_{i}", "M3", "button", 5.0, (x, y, P.Z_FLAT), DOWN, P.T_DECK, ("deck",),
                  f"standoff_{i}", "tapped", covered_by=("battery",) + PACK_GEAR,
                  note="through the battery mat's holes")
        )  # fmt: skip
    for q in P.QUADS:
        foot = f"pod_foot:{q}"
        for size in P.MOTOR_HOLES:
            h = size / 2
            for k, (a, b) in enumerate((a, b) for a in (1, -1) for b in (1, -1)):
                x, y = P.on_arm(q, P.U_MOTOR + a * h, b * h)
                out.append(
                    Screw(f"motor/{q}_{size:g}_{k}", "M3", "button", P.MOTOR_SCREW, (x, y, -P.FOOT_FLOOR), UP,
                          P.FOOT_FLOOR + P.T_PLATE, (foot, "plate"), f"motor_{q}", "device", washer=True,
                          alt=size != P.MOTOR_HOLES[-1],
                          note="clamps the motor, the carbon and the foot; reached with everything fitted")
                )  # fmt: skip
        for i, (x, y) in enumerate(S.pod_ears(q)):
            top = P.POD_EAR["top"]
            out.append(
                Screw(f"cup/{q}_{i}", "M2", "pan", P.POD_EAR["screw"], (x, y, P.Z_MID + top), DOWN, top,
                      (f"pod_top:{q}",), foot, "self_tap", covered_by=("prop_",), note="from above, prop off")
            )  # fmt: skip
        for i, (x, y) in enumerate(S.leg_screws(q)):
            grip = P.LEG["flange"]
            out.append(
                Screw(f"leg/{q}_{i}", "M2", "pan", grip + S.LEG_BITE, (x, y, P.Z_FOOT - grip), UP, grip,
                      (f"leg:{q}",), foot, "self_tap", washer=True, note="a leg comes off without the motor")
            )  # fmt: skip
    for i, (x, y) in enumerate(P.BELLY_SCREWS):
        out.append(
            Screw(f"belly/{i}", "M3", "button", P.BELLY_SCREW, (x, y, P.BELLY_SEAT), UP, P.T_PLATE - P.BELLY_SEAT,
                  ("shell_belly", "plate"), "nut", "nut",
                  note="its nut waits in the camera cradle or the VTX tray")
        )  # fmt: skip
    cheek = CC.IN + CC.T
    for side, sx in (("right", 1), ("left", -1)):
        out.append(
            Screw(f"camera/pivot_{side}", "M2", "pan", 5.0, (sx * cheek, G.CAM_PIVOT[1], G.CAM_PIVOT[2]),
                  (-sx * 1.0, 0.0, 0.0), CC.T + CC.IN - G.CAMERA[0] / 2, ("camera_cradle",), "camera", "device",
                  covered_by=("shell_top",), note="before the top shell goes on")
        )  # fmt: skip
    for name, holes in (("camera", P.CRADLE_HOLES), ("vtx", P.VTX_TRAY_HOLES), ("cap", P.CAP_HOLES)):
        part = {"camera": "camera_cradle", "vtx": "vtx_tray", "cap": "cap_cradle"}[name]
        for i, (x, y) in enumerate(holes):
            out.append(
                Screw(f"{name}/base_{i}", "M2", "pan", 8.0, (x, y, 0.0), UP, P.T_PLATE, ("plate",), part, "self_tap",
                      covered_by=("belly_pad", "shell_belly"))
            )  # fmt: skip
    return tuple(out)


PACK_GEAR = ("lead", "xt60")  # what comes away with the pack


@lru_cache(maxsize=1)
def captures() -> tuple[Capture, ...]:
    out = [
        Capture("top shell under the deck", ("shell_top",), ("deck", "plate", "shell_belly")),
        Capture("pad in the belly's window", ("belly_pad",), ("shell_belly", "plate")),
        Capture("grommet in the deck", ("lead_grommet",), ("deck",)),
    ]
    for side, sx in (("right", 1), ("left", -1)):
        n = S.usb_plane(sx).z_dir
        frame = ((n.X, n.Y, n.Z), (0.0, 1.0, 0.0), (-n.Z, 0.0, n.X))
        out.append(Capture(f"plug in its window {side}", (f"usb_plug:{side}",), ("shell_top",), frame=frame))
    for side, (_p0, d) in zip(("right", "left"), S.rx_tube_axes(), strict=True):
        level = (-d[1], d[0], 0.0)
        n = hypot(*level[:2])
        level = (level[0] / n, level[1] / n, 0.0)
        across = (d[1] * level[2] - d[2] * level[1], d[2] * level[0], d[0] * level[1] - d[1] * level[0])
        out.append(Capture(f"tube in its hole {side}", (f"rx_tube:{side}",), ("shell_top",), frame=(d, level, across)))
    for q in P.QUADS:
        ends = (f"pod_top:{q}", f"pod_foot:{q}")
        out.append(
            Capture(f"top sleeve {q}", (sleeve_at("top", q),), ("plate", "shell_top", *ends), frame=_arm_frame(q))
        )
        out.append(
            Capture(
                f"bottom sleeve {q}", (sleeve_at("bottom", q),), ("plate", "shell_belly", *ends), frame=_arm_frame(q)
            )
        )
    return tuple(out)


@lru_cache(maxsize=1)
def bonds() -> tuple[Bond, ...]:
    return (
        Bond("mat glued to the deck", "battery_pad", "deck", DOWN, area_min=1500.0, glue="contact adhesive"),
        Bond("light pipe glued behind the nose", "light_pipe", "shell_top", (0.0, 1.0, 0.0), area_min=40.0,
             glue="clear CA or epoxy"),
    )  # fmt: skip


@lru_cache(maxsize=1)
def world() -> dict:
    """Every solid of the assembled aircraft by name."""
    out = dict(GEO.parts())
    out.update(ACC.placed())
    out.update({n: p for n, (p, _c, _o) in G.build().items()})
    return out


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
    return load_paths(list(GEO.PLATES), list(screws()), list(captures()), list(bonds()), world())


def orphan_holes() -> list[str]:
    """Round bolt holes in the carbon that no screw uses, and screws through the carbon that have none."""
    out = []
    for name, make in GEO.PLATES.items():
        used = {(round(s.at[0], 2), round(s.at[1], 2)) for s in screws() if name in s.clamps}
        used = {xy for xy in used if name == "deck" or all(hypot(xy[0] - m[0], xy[1] - m[1]) > 14 for m in _motors())}
        cut = set()
        for w in make().face.faces()[0].inner_wires():
            bb = w.bounding_box()
            round_ = abs(bb.size.X - bb.size.Y) < 1e-3 and len(w.edges()) == 1
            if round_ and bb.size.X < 4.0:
                cut.add((round(bb.center().X, 2), round(bb.center().Y, 2)))
        near = lambda p, group: any(hypot(p[0] - g[0], p[1] - g[1]) < 0.05 for g in group)  # noqa: E731
        out += [f"{name}: hole at {p} without a screw" for p in cut if not near(p, used)]
        out += [f"{name}: screw at {p} without a hole" for p in used if not near(p, cut)]
    return out


def _motors() -> list:
    return list(P.MOTORS.values())


STACK_PARTS = {  # what the four stack bolts pass through or into, besides the boards: name, item, g/cm3
    "stack_nut_": ("M3 thin nut, 2.4 mm (locks each stack bolt to the plate)", 7.85),
    "stack_washer_": (f"M3 nylon washer, {P.BOARD_GAP:g} mm (between the boards)", 1.15),
    "stack_shim_": (f"M3 shim, 3 x 6 mm, DIN 988, {P.SHIM:g} mm (on the FC; pick them to your own boards)", 7.85),
    "standoff_": (f"M3 x {P.STANDOFF_L:g} mm aluminium hex standoff, {P.STANDOFF_AF:g} mm across flats", 2.7),
}


def hardware() -> list[dict]:
    rows = hardware_list(list(screws()), list(bonds()))
    for prefix, (item, rho) in STACK_PARTS.items():
        found = [p for n, p in GEO.parts().items() if n.startswith(prefix)]
        grams = round(sum(p.volume for p in found) * rho / 1000, 1)
        rows.append({"item": item, "qty": len(found), "mass_g": grams, "where": "stack"})
    return rows


def hardware_mass() -> float:
    return round(sum(r["mass_g"] for r in hardware()), 1)


def tip_hardware_mass(q: str = P.QUADS[0]) -> float:
    """Screws and washers that ride on one motor pad."""
    return sum(mass(s) for s in screws() if not s.alt and s.name.startswith((f"motor/{q}_", f"cup/{q}_", f"leg/{q}_")))


USB_PLUG = (12.0, 6.5)  # a slim USB-C plug's moulded body


def usb_reach(sx: int):
    """The way in for a USB plug: from outside to the flight controller's edge on that flank."""
    length, h = USB_PLUG
    x0, z = G.FC[0] / 2 + 0.2, P.USB[2]
    plane = Plane(origin=(sx * x0, 0, z), x_dir=(0, 1, 0), z_dir=(sx, 0, 0))
    return extrude(plane * SlotCenterToCenter(length - h, h), amount=60.0 - x0)


def _hits(w: dict, probe, skip: tuple) -> dict:
    return {n: round(v, 2) for n, p in w.items() if not n.startswith(skip) and (v := ACC.overlap(p, probe)) > 1e-3}


def access_rows(w: dict) -> list[Row]:
    """The battery lead's way from the ESC to the open air, and a USB plug's way in."""
    lead, plug = w["lead"], w["xt60"]
    esc_gap = lead.distance_to(w["esc"])
    out_of = lead.bounding_box().max.Z - P.Z_FLAT
    hits = {**_hits(w, lead, PACK_GEAR), **_hits(w, plug, PACK_GEAR)}
    discs = {q: round(v, 2) for q, xy in P.MOTORS.items() if (v := ACC.overlap(plug + lead, G.keepout(xy))) > 1e-3}
    ok = len(lead.solids()) == 1 and esc_gap <= 5.0 and out_of >= 5.0
    return [
        (
            f"the battery lead gets out: {G.LEAD_D:g} mm of room inside, two {G.WIRE_D:g} mm wires through the deck",
            ok and not hits and not discs,
            str({**hits, **discs}) if hits or discs else f"starts {esc_gap:.1f} mm from the ESC, clear all the way",
        ),
        (
            f"a {USB_PLUG[0]:g} x {USB_PLUG[1]:g} mm USB plug reaches the flight controller from either flank",
            not (usb := {**_hits(w, usb_reach(1), ("usb_plug",)), **_hits(w, usb_reach(-1), ("usb_plug",))}),
            str(usb) if usb else "through the windows, their plugs out",
        ),
    ]


CONTACT = 0.02  # mm: two faces nearer than this touch


def _span(part, xy) -> tuple[float, float]:
    """From where to where a part reaches along a stack bolt, in the ring just outside the bolt's holes."""
    ring = GEO.cyl(*xy, -5.0, P.Z_FLAT + 5.0, P.STANDOFF_AF) - GEO.cyl(*xy, -6.0, P.Z_FLAT + 6.0, P.D_M3 + 0.4)
    bb = (part & ring).bounding_box()
    return bb.min.Z, bb.max.Z


def stack_rows(w: dict) -> list[Row]:
    """Whether each stack bolt really clamps something: face on face, from the plate up to the deck, no gap."""
    bad, grip = [], ""
    for i, xy in enumerate(P.STANDOFFS):
        names = (
            "plate",
            f"stack_nut_{i}",
            "esc",
            f"stack_washer_{i}",
            "fc",
            f"stack_shim_{i}",
            f"standoff_{i}",
            "deck",
        )
        spans = [_span(w[n], xy) for n in names]
        for (a, (_a0, a1)), (b, (b0, _b1)) in pairwise(zip(names, spans, strict=True)):
            if abs(b0 - a1) > CONTACT:
                bad.append(f"{a} / {b}: {b0 - a1:+.2f} mm")
        between = spans[2:-2]
        grip = " + ".join(f"{z1 - z0:.1f}" for z0, z1 in between) + f" = {between[-1][1] - between[0][0]:.1f} mm"
    detail = "; ".join(bad) or f"between nut and standoff: ESC, washer, FC, shims {grip}"
    return [("the stack is clamped with no gap, from the plate to the deck", not bad, detail)]


def pack_rows(w: dict, packs: dict | None = None) -> list[Row]:
    """Every battery the deck is offered with, on the deck of the whole aircraft: clear of the props and of every
    part. No strap is modelled."""
    rows: list[Row] = []
    deck = GEO.parts()["deck"].bounding_box().size.X
    others = {n: p for n, p in w.items() if n != "battery" and not n.startswith("prop_")}
    discs = {f"disc_{q}": G.keepout(xy) for q, xy in P.MOTORS.items()}
    for name, size in (packs or G.PACKS).items():
        pack = G.battery(size)
        hits = _hits({**others, **discs}, pack, ())
        gap = min(pack.distance_to(d) for d in discs.values())
        out = (size[0] - deck) / 2
        side = f"{out:.1f} mm wider than the deck on each side" if out > 0 else "no wider than the deck"
        rows.append(
            (f"{name}: clear of the props and of every part", not hits,
             str(hits) if hits else f"{gap:.1f} mm to the nearest prop's keep-out; {side}")
        )  # fmt: skip
    return rows


def fastening_checks() -> list[Row]:
    rows: list[Row] = []
    all_screws = list(screws())
    n = len(all_screws)
    found = problems()
    for kind, title in KINDS.items():
        bad = found[kind]
        detail = "; ".join(f"{k}: {v}" for k, v in bad.items()) if bad else f"{n} screw positions"
        if kind == "driver" and not bad:
            hidden = sum(1 for s in all_screws if s.covered_by)
            detail = f"{n - hidden} reachable as built, {hidden} behind a part that comes off"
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
    printed = ACC.placed()
    counts = {name: fixings(name, all_screws, list(captures()), list(bonds())) for name in printed}
    lost = [name for name in printed if paths().get(name) is None or counts[name] < 2]
    rows.append(
        (
            "every printed part is held at two points or trapped, with a load path to the carbon",
            not lost,
            ", ".join(lost) or f"{len(printed)} pieces",
        )
    )
    fitted = [(s.name, body(s)) for s in all_screws if not s.alt]
    crossed = [
        f"{a} / {b}" for i, (a, pa) in enumerate(fitted) for b, pb in fitted[i + 1 :] if ACC.overlap(pa, pb) > 1e-3
    ]
    rows.append(("no two screws touch", not crossed, "; ".join(crossed) or f"{len(fitted)} screws, every pair"))
    orphans = orphan_holes()
    rows.append(("every bolt hole in the carbon has its screw", not orphans, "; ".join(orphans) or "none left over"))
    items = hardware()
    rows.append(
        (
            "hardware list adds up",
            sum(r["qty"] for r in items if "screw" in r["item"]) == sum(1 for s in all_screws if not s.alt),
            f"{len(items)} lines, {sum(r['qty'] for r in items)} pieces, {hardware_mass():g} g",
        )
    )
    return rows + stack_rows(w) + access_rows(w) + pack_rows(w)
