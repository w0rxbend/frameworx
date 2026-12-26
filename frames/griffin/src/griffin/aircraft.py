"""The finished Armor Line aircraft: carbon, prints, screws and gear in one place, what holds each of them,
and everything the frame promises about the whole. Shared: relative imports, no frame's data. The canopy and the
tail pod come from the frame's own body.py and tail.py, the numbers from layout.py and params.py.

  Joints     which screw goes where, what is held by its shape alone, what is glued, what a cable tie holds. Every
             item, bought or printed, must hang on the carbon by one of them.
  Tasks      the owner's jobs on the body, step by step, with the most screws each may take (arms: arm_module.py).
  Checks     clashes, joints, load paths, the camera's view, a GPS' sky, balance, mass, printing layer by layer."""

from dataclasses import replace
from functools import lru_cache
from itertools import combinations
from math import cos, radians, sin

import numpy as np
from build123d import CenterOf, Part, Rot

from . import analysis as A
from . import arm_module as M
from . import bay as B
from . import body as BODY
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from . import printcheck as PC
from . import tail as TAIL
from .hardware import (
    JOINT_KINDS,
    SIZES,
    Bond,
    Capture,
    Screw,
    body,
    check_bond,
    check_capture,
    check_clashes,
    check_joint,
    check_post,
    check_rattle,
    check_screw,
    distance,
    driver,
    fixings,
    load_paths,
    mass,
    material_of,
    overlap,
    post_mass,
)
from .service import LOOK, LOOK_UNDER, SCREW, Bench, Skin, Step, Task, check_fov, leaks
from .service import fov_rows as view_rows
from .service import rows as service_rows
from .shapes import cyl

Row = tuple[str, bool, str]
UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
EPS = 1e-3
CARBON = ("floor", "core", "clamp", "deck", "arm_")
PETG, TPU = "PETG/ASA", "TPU 95A"

BODY_PRINTS = {  # the prints that are not on the arms, by their names on the aircraft
    "canopy": PETG,
    "tail_pod": PETG,
    "tray": PETG,
    "vtx_tray": TPU,
    "saddle": TPU,
    "front_stop": TPU,
}
MATERIALS = {
    **M.MATERIALS,
    **BODY_PRINTS,
    "front_shim": TPU,
    "tie_": "nylon",
    "strap_": "nylon",
    **{n: "bought" for n in G.MASS_G},
    "battery": "bought",
}
STOPS = {"short": ("stop", 0), "standard": ("stop", 0), "long": ("stop_long", 1)}  # the front stop for each pack
SHIMMED = ("short",)  # packs that need the shim as well
HANGING = ("motor_wire_", "motor_plug_", "power_lead_", "xt60_plug")  # soldered or plugged in at both ends
PRESSED = (  # the only prints drawn into something: TPU, or pressed by TPU
    *M.SQUEEZE,
    ("saddle", "canopy"),
    ("vtx_tray", "tail_pod"),
)
PRESSED_MAX = {"saddle": 30.0, "vtx_tray": 3.0, "shroud_": M.SQUEEZE_MAX, "boot_": M.SQUEEZE_MAX}  # mm3
GAP_MIN = 0.08  # mm between two prints that do not press on each other: the drawn fit is 0.1
FOV_REACH = G.CAMERA[1] + G.CAMERA[4] - 1.5  # from the camera's pivot to the lens' pupil, just behind its front
PROPS_SEEN_MAX = 18.0  # percent of the camera's picture that the discs of the props may cross
GPS_HIDDEN_MAX = 13.0  # percent of the sky above SKY_FROM that the pack may hide
SKY_FROM = 10.0  # degrees over the horizon
PROP_COVER_MAX = 9.0  # percent of a prop's disc over its arm
BALANCE = 10.0  # mm: centre of gravity to the motors' centre, and to the props' plane
LIMITS = {  # screws a job may take
    "battery": 0,
    "usb": 0,
    "lid": 4,
    "boards": 8,
    "tail": 2,
    "vtx": 2,
    "skin": 4,
    "tilt": 2,
    "camera": 6,
    "stop": 0,
    "capacitor": 4,
    "tray": 12,
}


# ---- the parts -----------------------------------------------------------------------------------------------------
def prints_in_place(pack: str = "standard") -> dict[str, Part]:
    """{name: solid} of the body's prints, with the front stop that suits the pack."""
    out = {
        "canopy": BODY.canopy(STOPS[pack][1]),
        "tail_pod": TAIL.pod(),
        "tray": B.tray(),
        "vtx_tray": B.vtx_tray(),
        "saddle": B.saddle(),
        "front_stop": B.stop(*STOPS[pack]),
    }
    return out | ({"front_shim": B.shim()} if pack in SHIMMED else {})


@lru_cache(maxsize=4)
def world(pack: str = "standard") -> dict[str, Part]:
    """The whole aircraft without its screws and props."""
    gear = {n: p for n, (p, _c, _o) in G.build(pack).items()}
    return C.parts() | M.placed() | prints_in_place(pack) | gear | B.ties() | G.straps(pack)


def fitted(solids: dict) -> dict:
    """A world with its screws in it, under the names service.py gives them."""
    return solids | {SCREW + s.name: body(s) for s in screws() if not s.alt}


# ---- joints --------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def screws() -> tuple[Screw, ...]:
    """Every screw of the frame, the camera's own two included."""
    out = list(M.screws())
    on_top = ("battery", "strap_", "xt60_plug", "front_shim")  # off before anyone reaches for the boards
    corners = {(1, 1): "front_right", (-1, 1): "front_left", (1, -1): "rear_right", (-1, -1): "rear_left"}
    for x, y in C.stack_holes():
        where = corners[1 if x > 0 else -1, 1 if y > 0 else -1]
        out.append(
            Screw(
                f"stack/{where}",
                "M3",
                "button",
                L.STACK_BOLT,
                (x, y, 0.0),
                UP,
                L.Z_FLOOR,
                ("floor", "core", "clamp"),
                "nut",
                "nut",
                lock="nyloc",
                second_nut=L.FC_FEET[1],
                carries=("esc", "fc"),
                covered_by=on_top,
                note="the tray keeps the lower nut from turning; the upper one goes on through the deck",
            )
        )
    for q in P.QUADS:
        at = (*P.on_arm(q, L.U_BOLT), L.Z_TOP)
        out.append(Screw(f"deck/{q}", "M3", "button", 8.0, at, DOWN, L.T_DECK, ("deck",), f"post_{q}", "tapped",
                         lock="patch"))  # fmt: skip
    for group, part, points in (("pod", "tail_pod", L.POD_SCREWS), ("nose", "canopy", L.NOSE_SCREWS)):
        for x, y in points:
            side = "right" if x > 0 else "left"
            out.append(Screw(f"{group}/{side}", "M3", "button", 8.0, (x, y, 0.0), UP, L.T_BOTTOM, ("floor",), part,
                             "insert", insert="5.7", lock="patch"))  # fmt: skip
    for s, side in ((1, "right"), (-1, "left")):
        at, axis = BODY.camera_screw(s)
        a = radians(L.CAM_KEY_TILT)
        out.append(
            Screw(f"camera/{side}", "M2", "socket", 6.0, at, axis, BODY.CHEEK[0] + BODY.CHEEK[1] - G.CAMERA[0] / 2,
                  ("canopy",), "camera", "device", lock="own", structural=False, approach=(s * cos(a), 0.0, sin(a)),
                  note="the camera's own screw; a ball-end key comes in through the flank")
        )  # fmt: skip
    return tuple(out)


@lru_cache(maxsize=1)
def captures() -> tuple[Capture, ...]:
    """What is held by shape. A cable tie counts as a part: it is drawn, and it holds or it does not."""
    out = [
        Capture("canopy's rear edge", ("canopy",), ("floor", "clamp", "tail_pod")),
        Capture("front stop", ("front_stop",), ("canopy",)),
        Capture("tray", ("tray",), ("clamp", "esc", "post_", f"{SCREW}stack/")),
        Capture("VTX tray", ("vtx_tray",), ("floor", "arm_", "tail_pod")),
        Capture("video antenna", ("lollipop",), ("tail_pod",)),
        Capture("capacitor", ("capacitor", "tie_capacitor"), ("tray", "clamp")),
        Capture("VTX", ("vtx", "tie_vtx_0", "tie_vtx_1"), ("vtx_tray", "floor")),
        Capture("battery", ("battery",), ("saddle", "strap_", "front_stop", "tail_pod"), play=1.0),
    ]
    if P.HAS_GPS:
        out.append(Capture("GPS", ("gps",), ("tail_pod",)))
    out += [Capture(f"strap {i}", (f"strap_{i}",), ("deck", "battery"), play=3.5) for i in range(len(L.STRAP_Y))]
    return (*M.captures(), *out)


TIGHT = ("canopy's rear edge", "front stop", "tray", "VTX tray")  # the captures of prints: they may not rattle
TIGHT += ("GPS",) if P.HAS_GPS else ()


@lru_cache(maxsize=1)
def bonds() -> tuple[Bond, ...]:
    a = radians(L.RX_TURN)
    out = [
        Bond("saddle", "saddle", "deck", DOWN, 1500.0),
        Bond("receiver", "rx", "tail_pod", (cos(a), sin(a), 0.0), 150.0, "double-sided foam tape"),
        Bond("XT60", "xt60", "tail_pod", (0.0, 1.0, 0.0), 200.0, "hot glue: only against the pull of the plug"),
    ]
    for i, side in enumerate(("right", "left")):
        x, y, _z = L.RX_ANTENNAS[i][1]
        n = (x * x + y * y) ** 0.5  # square to the antenna, and level
        out.append(Bond(f"antenna {side}", f"rx_antenna_{side}", "tail_pod", (y / n, -x / n, 0.0), 20.0, "hot glue"))
    return tuple(out)


# ---- taking it apart -----------------------------------------------------------------------------------------------
PACK_OFF = Step(
    "straps opened, plug pulled, pack off",
    off=("battery", "xt60_plug"),
    path=((0.0, 0.0, 60.0),),
    unplug=1,
)
LID_OFF = Step(
    "four screws, lid lifted off with its saddle",
    undo=("deck/",),
    off=("deck", "saddle"),
    path=((0.0, 0.0, 45.0),),
    snaps=(("canopy", L.Z_PACK - L.Z_TOP),),  # the saddle's edge rubs in the roof's opening
)
POD_PARTS = ("tail_pod", "rx", "rx_antenna_right", "rx_antenna_left", "xt60", "lollipop")
POD_PARTS += ("gps",) if P.HAS_GPS else ()
IN_THE_POD = f"{'GPS, ' if P.HAS_GPS else ''}receiver, antennas, XT60"
POD_OFF = Step(
    "two screws from below, pod back and up",
    undo=("pod/",),
    off=POD_PARTS,
    path=((0.0, -8.0, 0.0), (0.0, -8.0, 60.0)),
    snaps=(("vtx_tray", 3.0),),  # its ears are squeezed under the pod's ribs
    unplug=3 if P.HAS_GPS else 2,  # the receiver, the video antenna and the GPS
)
CANOPY_UP = Step(
    "two screws from below, canopy up with its camera",
    undo=("nose/",),
    off=("canopy", "camera", "front_stop"),
    path=((0.0, 0.0, 60.0),),
    snaps=(("saddle", L.Z_PACK - L.Z_TOP),),
    unplug=1,
)
CANOPY_OFF = (*(M.shroud_off(q) for q in P.QUADS), CANOPY_UP)  # its tongues lie under the shrouds' ends
STOP_SNAP = (("canopy", B.ROOF_T + B.BARB[1] + 0.5),)  # until the barbs are above the roof


def tasks(pack: str = "standard") -> tuple[Task, ...]:
    hands = G.hands()
    shim = ("front_shim",) if pack in SHIMMED else ()
    pack_off = replace(PACK_OFF, off=(*PACK_OFF.off, *shim))
    room = lambda what: tuple((n, p) for n, p in hands.items() if n.startswith(what))  # noqa: E731
    boards = Step("four nuts, boards up", undo=("stack/",), off=("fc", "esc"), path=((0.0, 0.0, 45.0),), unplug=2)
    tray_out = Step(
        "VTX drawn back in its tray",
        off=("vtx", "vtx_tray", "tie_vtx_0", "tie_vtx_1"),
        path=((0.0, 0.0, 3.0), (0.0, -70.0, 3.0)),
    )
    camera = Step("the camera's two screws, canopy in hand", undo=("camera/",))
    stop_out = Step("stop pulled up out of the roof", off=("front_stop",), path=((0.0, 0.0, 30.0),), snaps=STOP_SNAP)
    tie_cut = Step(
        "the capacitor's tie cut and drawn out",
        off=("tie_capacitor",),
        path=((0.0, 0.0, 45.0),),
        snaps=(("tray", 45.0), ("capacitor", 45.0), ("canopy", 45.0), ("front_stop", 45.0)),  # cut, it is a loose strip
    )
    cap_out = Step(
        "capacitor up, and back past the roof's edge",
        off=("capacitor",),
        path=((0.0, 0.0, 8.0), (0.0, -1.8, 12.0), (0.0, -1.8, 45.0)),
        solder=2,
    )
    bay_out = Step("tray lifted off the posts", off=("tray", "capacitor", "tie_capacitor"), path=((0.0, 0.0, 45.0),))
    jobs = (
        ("battery", "Battery swapped", (Step("fingers beside the plug", clear=room("finger_")), pack_off)),
        ("usb", "USB plugged in", (Step("through the flank", clear=room("usb_"), unplug=0),)),
        ("lid", "Stack opened", (pack_off, LID_OFF)),
        ("boards", "Flight controller and ESC lifted", (pack_off, LID_OFF, boards)),
        ("tail", f"Tail pod off: {IN_THE_POD}", (pack_off, POD_OFF)),
        ("vtx", "VTX out", (pack_off, POD_OFF, tray_out)),
        ("skin", "Skin off", (pack_off, POD_OFF, *CANOPY_OFF)),
        ("tilt", "Camera tilted", (Step("through the ports in the flanks", undo=("camera/",)),)),
        ("camera", "Camera out", (pack_off, POD_OFF, *CANOPY_OFF, camera)),
        ("stop", "Front stop changed for another pack", (pack_off, stop_out)),
        ("capacitor", "Capacitor swapped", (pack_off, LID_OFF, tie_cut, cap_out)),
        ("tray", "Tray out", (pack_off, POD_OFF, *CANOPY_OFF, LID_OFF, boards, bay_out)),
    )
    note = {
        "boards": "the ESC's motor wires and power leads stay soldered: long enough to lift it, not to take it away",
        "tray": "with the capacitor on it the tray is longer than the lid's opening, so the skin comes off first",
        "stop": "its barbs snap through the roof's slots: how hard that is by hand is not tested",
    }
    return tuple(Task(n, title, steps, LIMITS[n], note.get(n, "")) for n, title, steps in jobs)


ASIDE = ("prop_", "strap_", "power_lead_")  # a hand bends or swings these out of the way


def bench(solids: dict) -> Bench:
    """The aircraft's bench. The one for world() is kept: the checks, the lists and the exports prove the same steps."""
    return _bench() if solids is world() else Bench(solids, screws(), bonds(), aside=ASIDE)


@lru_cache(maxsize=1)
def _bench() -> Bench:
    return Bench(world(), screws(), bonds(), aside=ASIDE)


# ---- numbers -------------------------------------------------------------------------------------------------------
def masses() -> dict[str, float]:
    """Grams of the frame as it is bought and printed, prints solid. Not in it: the camera's own screws, cable ties,
    straps, glue, the shim and the second front stop."""
    c = C.masses()
    out = {"carbon": c["carbon"], "posts": sum(post_mass(p) for p in C.posts())}
    for name, part in prints_in_place().items():
        out[name] = part.volume * M.RHO_PRINT[MATERIALS[name]]
    arm = M.masses()
    out |= {"shrouds": 4 * arm["shroud"], "boots": 4 * arm["boot"]}
    out["screws"] = sum(mass(s) for s in screws() if not s.alt and s.lock != "own")
    out["frame"] = sum(out.values())
    return out


def items(pack: str = "standard") -> list[tuple[str, float, tuple, tuple]]:
    """(name, grams, centre, sides of its box) of everything that flies with this pack, screws and props included.
    The gear's masses are assumed."""
    out: list[tuple[str, float, tuple, tuple]] = []

    def add(name: str, grams: float, part: Part) -> None:
        out.append((name, grams, tuple(part.center(CenterOf.MASS)), tuple(part.bounding_box().size)))

    for name, part in world(pack).items():
        material = material_of(name, MATERIALS)
        if name == "battery":
            grams = G.PACKS[pack].mass_g
        elif material == "bought":
            grams = G.gear_mass(name)
        else:
            rho = {**M.RHO_PRINT, "carbon": C.RHO, "aluminium": C.RHO_POST, "nylon": G.RHO_NYLON}[material]
            grams = part.volume * rho
        add(name, grams, part)
    for s in screws():
        if not s.alt:
            add(SCREW + s.name, mass(s), body(s))
    for name, part in G.props().items():
        add(name, A.PROP_G + A.PROP_NUT_G, part)
    return out


def balance(pack: str = "standard") -> tuple[float, tuple[float, float, float]]:
    """(all-up grams, centre of gravity) with this pack."""
    everything = items(pack)
    total = sum(g for _n, g, _c, _s in everything)
    return total, tuple(sum(g * c[i] for _n, g, c, _s in everything) / total for i in range(3))


ON_THE_ARMS = (*CARBON, "post_", "shroud_", "boot_", "motor_", "prop_", f"{SCREW}arm/", f"{SCREW}motor/")


def body_turn(pack: str) -> tuple[float, float]:
    """(grams, g mm2 nose up and down about the arms' roots) of what hangs on the stack's bolts: everything that the
    arm study in studies/ does not model itself. Every item counts as a box."""
    y0, z0 = 0.0, (L.Z_ARM + L.Z_CLAMP) / 2
    hung = [i for i in items(pack) if not i[0].startswith(ON_THE_ARMS)]
    turn = sum(g * ((y - y0) ** 2 + (z - z0) ** 2 + (dy**2 + dz**2) / 12) for _n, g, (_x, y, z), (_dx, dy, dz) in hung)
    return sum(g for _n, g, _c, _s in hung), turn


def sky_hidden(gps: Part, pack: Part, n: int = 100_000) -> float:
    """Percent of the sky above SKY_FROM degrees that the pack hides from the GPS' patch."""
    rng = np.random.default_rng(1)
    z = rng.uniform(sin(radians(SKY_FROM)), 1.0, n)
    a = rng.uniform(0.0, 2 * np.pi, n)
    flat = np.sqrt(1.0 - z * z)
    d = np.stack([flat * np.cos(a), flat * np.sin(a), z], axis=1)
    g, b = gps.bounding_box(), pack.bounding_box()
    eye = np.array(((g.min.X + g.max.X) / 2, (g.min.Y + g.max.Y) / 2, g.max.Z))
    with np.errstate(divide="ignore"):
        t0, t1 = (np.array(tuple(b.min)) - eye) / d, (np.array(tuple(b.max)) - eye) / d
    near, far = np.minimum(t0, t1).max(axis=1), np.maximum(t0, t1).min(axis=1)
    return 100.0 * float(((near < far) & (far > 0)).mean())


def prop_cover(side=M.skin) -> float:
    """Percent of a prop's swept ring that the arm in its shroud covers, from the shroud's flank."""
    r1, r0 = P.PROP_D / 2, P.MOTOR_D / 2
    g = np.linspace(-r1, r1, 801)
    x, y = np.meshgrid(g, g)
    r = np.hypot(x, y)
    ring = (r < r1) & (r > r0)
    half = np.array([side(u) if u <= M.U_END else 0.0 for u in g + L.U_MOTOR])
    return 100.0 * float((ring & (np.abs(y) < half[None, :]) & (x < 0)).sum() / ring.sum())


# ---- as they are printed -------------------------------------------------------------------------------------------
def designs() -> list[PC.Print]:
    """The body's prints on the bed, without supports: its six parts, the other front stop and the shim."""
    over, end = Rot(180, 0, 0), Rot(0, -90, 0)
    brim = "standing on one end, with a brim"
    return [
        PC.Print("canopy", BODY.canopy(), PETG, 1, 160.0, 160.0, "roof down", over),
        PC.Print("tail_pod", TAIL.pod(), PETG, 1, 160.0, 60.0, "roof down", over),
        PC.Print("tray", B.tray(), PETG, 1, 60.0, 5.0, "flat"),
        PC.Print("vtx_tray", B.vtx_tray(), TPU, 1, 60.0, 5.0, "flat"),
        PC.Print("saddle", B.saddle(), TPU, 1, 5.0, 5.0, "flat"),
        PC.Print("front_stop", B.stop(*STOPS["standard"]), TPU, 1, 15.0, 10.0, brim, end),
        PC.Print("front_stop_long", B.stop(*STOPS["long"]), TPU, 1, 15.0, 10.0, brim, end),
        PC.Print("front_shim", B.shim(), TPU, 1, 5.0, 5.0, "standing on one end", end),
    ]


def prints() -> list[PC.Print]:
    """Every design of the frame: the arms' two and the body's."""
    return [*M.prints(), *designs()]


# ---- checks --------------------------------------------------------------------------------------------------------
def _join(found: dict) -> str:
    return "; ".join(f"{k}: {v}" for k, v in found.items())


def soft_of(a: str, b: str) -> str | None:
    """Which of the two is the soft one, if this pair is meant to press."""
    for soft, hard in PRESSED:
        for x, y in ((a, b), (b, a)):
            if x.startswith(soft) and y.startswith(hard):
                return soft
    return None


def own_parts(solids: dict) -> dict:
    """What this module places: the body's prints, the ties and the straps."""
    names = (*BODY_PRINTS, "front_shim", "tie_", "strap_")
    return {n: p for n, p in solids.items() if n.startswith(names)}


def clash_rows(solids: dict, label: str = "") -> list[Row]:
    """Nothing runs into anything but the pairs in PRESSED, and those do press. Triangle skins pick the candidates,
    the exact intersection decides."""
    all_in = fitted(solids)
    skins = {n: Skin.of(p) for n, p in all_in.items()}
    mine = own_parts(solids)
    hits, pressed = {}, {}
    for a in mine:
        for b in all_in:
            if (b in mine and b <= a) or not skins[a].meets(skins[b]):
                continue
            if (v := overlap(all_in[a], all_in[b])) > EPS:
                soft = soft_of(a, b)
                if soft and 0.3 < v <= PRESSED_MAX[soft]:
                    pressed[f"{a} in {b}"] = round(v, 1)
                else:
                    hits[f"{a} in {b}"] = round(v, 2)
    found = [set(pair.split(" in ")) for pair in pressed]
    want = [{s, h} for s, h in PRESSED if not s.endswith("_")]
    rows = [(f"nothing in the body runs into anything{label}", not hits, _join(hits) or f"{len(mine)} parts clear")]
    text = "the soft parts press where they should"
    return [*rows, (f"{text}{label}", all(pair in found for pair in want), _join(pressed) or "nowhere")]


def fit_rows(solids: dict) -> list[Row]:
    rows: list[Row] = []
    mine = own_parts(solids)
    bad = {n: f"{len(p.solids())} solids" for n, p in mine.items() if len(p.solids()) != 1 or not p.is_valid}
    rows.append(skin_row(solids))
    rows.append(("every print of the body is one valid solid", not bad, _join(bad) or f"{len(mine)} parts"))
    rows += clash_rows(solids)
    for pack in G.PACKS:  # the other packs with their stops, against the body they sit on
        if pack != "standard":
            changed = {n: p for n, p in world(pack).items() if n.startswith(("battery", "front_", "strap_"))}
            around = {n: p for n, p in solids.items() if n not in changed and not n.startswith("tie_")}
            around["canopy"] = world(pack)["canopy"]  # a long pack's stop needs the front slots cut open
            near = {**around, **changed}
            hits = {}
            for a, b in combinations(near, 2):
                if (a in changed or b in changed) and (v := overlap(near[a], near[b])) > EPS:
                    hits[f"{a} in {b}"] = round(v, 2)
            rows.append((f"the {pack} pack fits with its stop", not hits, _join(hits) or "clear"))
    discs = {f"prop {q}": G.keepout(xy) for q, xy in L.MOTORS.items()}
    hits = {f"{a} in {b}": round(v, 2) for a, x in mine.items() for b, y in discs.items() if (v := overlap(x, y)) > EPS}
    rows.append((f"the body stays {P.PROP_MARGIN:g} mm outside every prop disc", not hits, _join(hits) or "clear"))
    low = min(p.bounding_box().min.Z for n, p in fitted(solids).items() if not n.startswith("boot_"))
    text = f"{low - L.Z_GROUND:.1f} mm at the lowest point"
    rows.append((f"at least {M.GROUND_MIN:g} mm under the belly", low - L.Z_GROUND >= M.GROUND_MIN, text))
    return [*rows, gap_row(solids), *gear_rows(solids)]


def skin_row(solids: dict) -> Row:
    """Nobody can look into the canopy, into the tail pod or through the seams at the arms but through the openings that
    body.py and tail.py declare. The tail pod is looked at from below as well; the canopy is open there, on both sides
    of the floor plate."""
    round_it = [p for n, p in solids.items() if n in ("canopy", "tail_pod", "floor") or n.startswith("shroud_")]
    seams = [M.turned(M.seam_block(), q) for q in P.QUADS]
    declared = [*BODY.openings(), *TAIL.openings()]
    found = leaks(round_it, [BODY.outside(), TAIL.outside(), *seams], declared)
    found |= leaks(round_it, [TAIL.outside()], declared, [LOOK_UNDER])
    text = "; ".join(f"{a:g} mm2 from {d}, at {at}" for d, (a, at) in found.items())
    return (
        "the skin has no opening that is not declared",
        not found,
        text or f"{len(LOOK)} directions, and the tail pod from below",
    )


def bought(solids: dict) -> dict:
    """What was not made for this frame, with the camera at every tilt it can be set to."""
    out = {n: p for n, p in solids.items() if material_of(n, MATERIALS) == "bought"}
    return out | {"camera": G.camera_sweep(0.0)}


def gear_rows(solids: dict) -> list[Row]:
    """The bought parts among themselves, the props, and the camera's way from its lowest tilt to its highest."""
    kit = bought(solids)
    hits = {f"{a} in {b}": round(v, 2) for a, b in combinations(kit, 2) if (v := overlap(kit[a], kit[b])) > EPS}
    rows = [("no bought part runs into another", not hits, _join(hits) or f"{len(kit)} parts clear")]
    motors = {f"motor_{q}" for q in P.QUADS}
    discs = {f"prop {q}": G.keepout(xy) for q, xy in L.MOTORS.items()}
    hits = {
        f"{a} in {b}": round(v, 2)
        for a, x in kit.items()
        if a not in motors
        for b, y in discs.items()
        if (v := overlap(x, y)) > EPS
    }
    rows.append(
        ("and none reaches into a prop disc", not hits, _join(hits) or f"antennas included, {len(discs)} discs")
    )
    own = {n: p for n, p in fitted(solids).items() if n not in kit and not n.startswith(f"{SCREW}camera/")}
    hits = {n: round(v, 2) for n, p in own.items() if (v := overlap(kit["camera"], p)) > EPS}
    text = f"the camera swings from {G.TILT[0]:g} to {G.TILT[1]:g} degrees without touching anything"
    return [*rows, (text, not hits, _join(hits) or "clear")]


def hole_row(declared=None) -> Row:
    """Every screw hole in the carbon has its screw, and every screw through carbon has its hole. The motors' screws
    run in slots."""
    left = [(n, h) for n, hs in C.holes().items() for h in hs]
    count, lost = len(left), []
    for s in screws() if declared is None else declared:
        for plate in s.clamps:
            if s.alt or s.name.startswith("motor/") or not plate.startswith(CARBON):
                continue
            mine = [
                (n, h)
                for n, h in left
                if n == plate
                and abs(h.at[0] - s.at[0]) + abs(h.at[1] - s.at[1]) < 0.01
                and 0 < h.d - SIZES[s.size].d < 0.5
            ]
            if mine:
                left.remove(mine[0])
            else:
                lost.append(f"{s.name} finds none in {plate}")
    lost += [f"{n} has one for {h.screw} at ({h.at[0]:.1f}, {h.at[1]:.1f}) that nothing uses" for n, h in left]
    return (
        "every screw hole in the carbon has its screw, and the other way round",
        not lost,
        "; ".join(lost) or f"{count}",
    )


def gap_row(solids: dict) -> Row:
    """Prints that meet keep their drawn gap: less would bind, so nothing may lie closer than GAP_MIN. The same goes for
    the hard skins on the carbon: a rib that touches a plate's sharp edge is cut or lifts its part."""
    prints = {n: p for n, p in solids.items() if n.startswith((*BODY_PRINTS, "shroud_", "boot_"))}
    plates = {n: p for n, p in solids.items() if n.startswith(CARBON)}
    feet = [  # their bosses stand on the floor plate, on purpose
        cyl(x, y, L.Z_ARM - 0.5, L.Z_ARM + 0.5, B.BOSS_D + 0.5) for x, y in (*L.NOSE_SCREWS, *L.POD_SCREWS)
    ]
    skins = {n: prints[n] - feet for n in ("canopy", "tail_pod") if n in prints}
    close = {}
    pairs = [*combinations(prints.items(), 2), *((s, c) for s in skins.items() for c in plates.items())]
    for (a, x), (b, y) in pairs:
        p, q = x.bounding_box(), y.bounding_box()
        apart = max(max(p.min.X - q.max.X, q.min.X - p.max.X), max(p.min.Y - q.max.Y, q.min.Y - p.max.Y))
        if soft_of(a, b) or max(apart, p.min.Z - q.max.Z, q.min.Z - p.max.Z) > 1.0:
            continue
        if ("front_stop" in (a, b)) and "canopy" in (a, b):
            continue  # it snaps into the canopy: its own capture says how tightly
        close[f"{a} to {b}"] = round(distance(x, y), 2)
    tight = {k: v for k, v in close.items() if v < GAP_MIN}
    text = _join(tight) or f"{len(close)} pairs, the closest {min(close.values(), default=0.0):g} mm"
    return f"prints that do not press keep {GAP_MIN:g} mm apart, and the skins from the carbon", not tight, text


def body_screws() -> list[Screw]:
    """Those that arm_module.py does not check."""
    arms = {s.name for s in M.screws()}
    return [s for s in screws() if s.name not in arms]


def screw_rows(solids: dict) -> list[Row]:
    found: dict[str, dict] = {k: {} for k in (*M.SCREW_KINDS, *JOINT_KINDS)}
    mine = body_screws()
    for s in mine:
        for kind, text in check_screw(s, solids) + check_joint(s, solids, MATERIALS):
            found[kind][s.name] = text
    titles = {k: f"every body screw {v}" for k, v in M.SCREW_KINDS.items()}
    titles |= {k: f"body screws: {v}" for k, v in JOINT_KINDS.items()}
    rows = [(t, not found[k], _join(found[k]) or f"{len(mine)} screws") for k, t in titles.items()]
    bad = {p.name: ", ".join(v) for p in C.posts() if (v := check_post(p, solids, list(screws())))}
    rows.append(("every post stands on both faces and cannot turn", not bad, _join(bad) or f"{len(C.posts())} posts"))
    hits = {f"{a} / {b}": v for (a, b), v in check_clashes(list(screws()), C.posts()).items()}
    fitted_ones = f"{sum(not s.alt for s in screws())} screws"
    return [*rows, ("no two fasteners meet", not hits, _join(hits) or fitted_ones), hole_row()]


def capture_rows(solids: dict) -> list[Row]:
    held = fitted(solids)
    mine = captures()[len(M.captures()) :]
    loose = {c.name: ", ".join(v) for c in mine if (v := check_capture(c, held, []))}
    shaky = {c.name: ", ".join(v) for c in mine if c.name in TIGHT and (v := check_rattle(c, held, [], MATERIALS))}
    weak = {}
    for b in bonds():
        ok, area = check_bond(b, solids)
        if not ok:
            weak[b.name] = f"{area:.0f} mm2, {b.area_min:g} wanted"
    return [
        ("what is held by its shape is trapped in all six directions", not loose, _join(loose) or f"{len(mine)} parts"),
        ("no print of the body rattles: 0.15 mm at most", not shaky, _join(shaky) or f"{len(TIGHT)} parts"),
        ("every glued face is large enough", not weak, _join(weak) or f"{len(bonds())} faces"),
    ]


def load_rows(solids: dict, joints: tuple | None = None) -> list[Row]:
    """Every item, bought or printed, hangs on the carbon by declared joints, at two points at least. `joints` is
    (screws, captures, bonds)."""
    held_by = [list(j) for j in (joints or (screws(), captures(), bonds()))]
    roots = list(C.parts())
    paths = load_paths(roots, *held_by, solids)
    items = [n for n in solids if n not in roots and not n.startswith(HANGING)]
    lost = [n for n in items if n not in paths]
    slack = [n for n in items if n in paths and fixings(n, *held_by) < 2 and n != "front_shim"]
    text = f"{len(items)} items, {max(len(p) for p in paths.values())} joints at most to the carbon"
    return [
        ("every item reaches the carbon", not lost, ", ".join(lost) or text),
        ("every item is held at two points at least", not slack, ", ".join(slack) or f"{len(items)} items"),
    ]


def view(pack: str = "standard") -> dict:
    """What hides the FPV camera's picture, with this pack and its stop."""
    seen = {n: p for n, p in world(pack).items() if n != "camera"}
    return check_fov(seen, L.CAM_PIVOT, FOV_REACH)


def hand_rows(solids: dict) -> list[Row]:
    """Room for a finger on each side of the plug, a USB plug in each flank, the straps' way up, and the keys to the
    camera's screws through their ports."""
    hits = {}
    for name, room in G.hands().items():
        rest = {n: p for n, p in solids.items() if not name.startswith("strap_") or not n.startswith("strap_")}
        for n, p in rest.items():
            if (v := overlap(room, p)) > EPS:
                hits[f"{name} meets {n}"] = round(v, 1)
    for s in screws():
        if s.lock == "own":
            for n, p in solids.items():
                if (v := overlap(driver(s), p)) > EPS:
                    hits[f"the key to {s.name} meets {n}"] = round(v, 1)
    rows = [("fingers, plugs, straps and keys have room", not hits, _join(hits) or f"{len(G.hands())} places")]
    around = {n: p for n, p in fitted(solids).items() if n != "lollipop"}
    hits = {n: round(v, 1) for n, p in around.items() if (v := overlap(p, G.sma_socket())) > EPS}
    text = f"a socket {G.SMA_SOCKET[0]:g} mm across reaches the video antenna's nut"
    return [*rows, (text, not hits, _join(hits) or "clear")]


def props_seen() -> dict[float, float]:
    """{camera's tilt: percent of its picture that the front props' discs cross}. A turning prop is a haze, not a
    wall, but it is there."""
    return {t: r["blocked"] for t, r in check_fov(G.props(), L.CAM_PIVOT, FOV_REACH).items()}


def props_row() -> Row:
    seen = props_seen()
    text = ", ".join(f"{v:g} % at {t:g} deg" for t, v in seen.items())
    return (
        f"the props' discs cross at most {PROPS_SEEN_MAX:g} % of the picture",
        max(seen.values()) <= PROPS_SEEN_MAX,
        text,
    )


def number_rows(solids: dict) -> list[Row]:
    rows: list[Row] = []
    if "gps" in solids:
        hidden = sky_hidden(solids["gps"], solids["battery"])
        ok = hidden <= GPS_HIDDEN_MAX
        rows.append((f"the pack hides at most {GPS_HIDDEN_MAX:g} % of the GPS' sky", ok, f"{hidden:.1f} %"))
    cover = prop_cover()
    text = f"{cover:.1f} %"
    rows.append((f"an arm covers at most {PROP_COVER_MAX:g} % of its prop's ring", cover <= PROP_COVER_MAX, text))
    middle = sum(y for _x, y in L.MOTORS.values()) / len(L.MOTORS)
    for name in G.PACKS:
        total, (x, y, z) = balance(name)
        y -= middle
        ok = abs(x) <= 1.0 and abs(y) <= BALANCE and abs(z - G.prop_plane()) <= BALANCE
        text = f"{y:+.1f} mm fore and aft of the motors' centre, {z - G.prop_plane():+.1f} to the props' plane"
        text += f", {total:.0f} g all-up, assumed"
        rows.append((f"balance within {BALANCE:g} mm with the {name} pack", ok, text))
    m = masses()
    text = ", ".join(f"{k} {v:.1f}" for k, v in m.items() if k != "frame")
    rows.append(
        (f"the whole frame under {L.FRAME_LIMIT:g} g", m["frame"] <= L.FRAME_LIMIT, f"{m['frame']:.1f} g: {text}")
    )
    return rows


def service(solids: dict) -> list:
    """The body's jobs carried out on the model."""
    b = bench(solids)
    return [b.run(t) for t in tasks()]


def every_job() -> list:
    """The body's jobs and those on a front and a rear arm, as they are published."""
    b = bench(world())
    return [*service(world()), *(b.run(t) for q in (P.QUADS[0], P.QUADS[2]) for t in M.tasks(q))]


def loads() -> tuple[float, float, float]:
    """What the arms' study is fed: grams on a pad and along an arm, and the frame's own."""
    m = M.masses()
    return m["pad"], m["line"], masses()["frame"]


def study() -> dict:
    return A.data(*loads())


def study_text() -> str:
    return A.tables(*loads())


def service_check(solids: dict) -> list[Row]:
    done = service(solids)
    off = {n for r in done for n in r.pieces}
    stuck = [n for n in BODY_PRINTS if n in solids and n not in off]
    text = ", ".join(stuck) or f"{len(BODY_PRINTS)} parts"
    return [*service_rows(done), ("every print of the body comes off in one of these jobs", not stuck, text)]


def checks(solids: dict | None = None) -> list[Row]:
    """Everything this module promises on the whole aircraft."""
    solids = world() if solids is None else solids
    rows = [*fit_rows(solids), *screw_rows(solids), *capture_rows(solids), *load_rows(solids), *hand_rows(solids)]
    for pack in ("standard", "long"):
        rows += [(f"{t}, {pack} pack", ok, d) for t, ok, d in view_rows(view(pack), 0.0)]
    rows.append(props_row())
    return [*rows, *service_check(solids), *number_rows(solids), *PC.rows(designs())]
