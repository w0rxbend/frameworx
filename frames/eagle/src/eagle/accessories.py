"""Every printed design with all that its builder needs: how many, in what, which way up, what it is screwed to and
what to look out for. Shared: the shapes and the prints come from arm_module.py and aircraft.py."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from build123d import Location, Part, Rot

from . import aircraft as X
from . import arm_module as M
from . import carbon as C
from . import fastening as F
from . import params as P
from . import printcheck as base  # tools/cad_audit lays a part down with accessories.base.lay_on_bed
from .hardware import overlap

TEXT = {  # title, colour, note
    "shroud": (
        "Arm shroud",
        "shell",
        "clips over the arm from above and roofs the wires; pulls straight up by hand, with the outer arm bolt in "
        "place or out. The pocket in its root keeps that bolt's nut from turning",
    ),
    "boot": (
        "Motor boot",
        "soft",
        "bumper, foot and vibration pad in one, held under the motor by nothing but its shape. The motor's screws "
        "bear on the carbon through its holes: it is never clamped",
    ),
    "canopy": (
        "Canopy",
        "shell",
        "one piece from the nose to the tail pod, with the camera in it. Press the two inserts in from below",
    ),
    "tail_pod": (
        "Tail pod",
        "shell",
        f"carries {'the GPS, ' if P.HAS_GPS else ''}the receiver, all three antennas and the XT60. "
        "Press the two inserts in from below",
    ),
    "tray": (
        "Stack tray",
        "dark",
        "keeps the stack bolts' lower nuts from turning and carries the capacitor. It sits under the ESC",
    ),
    "vtx_tray": ("VTX tray", "soft", "goes in from behind, under the clamp plate; the pod holds its ears down"),
    "saddle": ("Battery saddle", "soft", "glue it to the lid; the lid's screws stay in reach through it"),
    "front_stop": ("Front stop", "accent", "snaps into the canopy's roof, for the standard and the short pack"),
    "front_stop_long": ("Front stop, long pack", "accent", "the same stop for a pack of 103 mm, in the front slots"),
    "front_shim": ("Pack shim", "soft", "only for a pack of 75 mm: it fills the gap behind the front stop"),
}
SPARE = ("front_stop_long", "front_shim")  # printed for another pack, not on the aircraft as it is drawn


@dataclass(frozen=True)
class Accessory:
    name: str
    title: str
    design: base.Print
    part: Part  # in its place on the aircraft
    bed: Location  # turns the part from there to the bed
    instances: tuple = ()  # the other copies
    tags: tuple = ()  # what tells the copies apart, `part` first
    color: str = "shell"
    notes: str = ""
    in_assembly: bool = True

    @property
    def qty(self) -> int:
        return self.design.qty

    @property
    def material(self) -> str:
        return self.design.material

    @property
    def hardware(self) -> str:
        """What holds it on, from the declared joints: it cannot say something else than the screws do."""
        return F.held_by(next(iter(self.placed())).removesuffix("_long"))

    def placed(self) -> dict[str, Part]:
        """Every copy in its place, by its name on the aircraft."""
        copies = (self.part, *self.instances)
        return dict(zip([f"{self.name}_{t}" for t in self.tags] or [self.name], copies, strict=True))


@lru_cache(maxsize=1)
def build_all() -> tuple[Accessory, ...]:
    out = []
    for d in X.prints():
        title, color, notes = TEXT[d.name]
        on_arms = [M.placed()[f"{d.name}_{q}"] for q in P.QUADS] if d.qty == len(P.QUADS) else [d.solid]
        bed = d.turn * Rot(0, 0, -C.axis(P.QUADS[0])) if len(on_arms) > 1 else d.turn
        tags = P.QUADS if len(on_arms) > 1 else ()
        item = Accessory(d.name, title, d, on_arms[0], bed, tuple(on_arms[1:]), tags, color, notes, d.name not in SPARE)
        out.append(item)
    return tuple(out)


def assembly() -> list[Accessory]:
    return [a for a in build_all() if a.in_assembly]


def placed() -> dict[str, Part]:
    """Every printed piece on the aircraft, by name."""
    return {n: p for a in assembly() for n, p in a.placed().items()}


def pairs() -> tuple[list, list]:
    """(prints that run into each other, soft ones that press where they are meant to), as [name, name, mm3]."""
    hits, pressed = [], []
    for (a, x), (b, y) in combinations(placed().items(), 2):
        if (v := overlap(x, y)) > X.EPS:
            soft = X.soft_of(a, b)
            (pressed if soft and v <= X.PRESSED_MAX[soft] else hits).append([a, b, round(v, 2)])
    return hits, pressed


def clashes() -> list:
    return pairs()[0]
