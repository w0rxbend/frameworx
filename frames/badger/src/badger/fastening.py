"""Every joint of the frame as lists: what to buy, what each screw does, what holds each print. Shared: the joints
themselves are declared in arm_module.py and aircraft.py, and proven there on the solids."""

from . import aircraft as X
from . import bay as B
from . import carbon as C
from . import gear as G
from . import layout as L
from . import params as P
from .aircraft import bonds, captures, screws
from .hardware import Screw, hardware_list, nut_faces
from .service import SCREW

Row = tuple[str, bool, str]
FINISH = "black"  # black oxide or black zinc: bare steel would shine out of the dark plates
OWN = "own"  # the lock of a screw that comes with its device

__all__ = ["bonds", "captures", "hardware", "hardware_mass", "screws"]


def bought() -> list[Screw]:
    """The screws to buy: one motor pattern, and not the camera's own two."""
    return [s for s in screws() if not s.alt and s.lock != OWN]


def _item(s: Screw) -> str:
    return next(r["item"] for r in hardware_list([s]) if "head screw" in r["item"])


def hardware() -> list[dict]:
    """The shopping list. Cable ties, straps, tape and glue are on it at 0 g: they are not in the frame's mass."""
    out = hardware_list(bought(), list(bonds()), C.posts())
    for row in out:
        if "screw" in row["item"] or "nut" in row["item"]:
            row["finish"] = FINISH
    for s in bought():  # a screw that the arm study counts on is bought in the class it was counted in
        if s.grade:
            next(r for r in out if r["item"] == _item(s))["class"] = s.grade
    ties, straps = B.ties(), G.straps()
    where = ", ".join(sorted({n.split("_")[1] for n in ties}))
    out.append({"item": f"cable tie, {B.TIE[0]:g} mm wide", "qty": len(ties), "mass_g": 0.0, "where": where})
    item = f"battery strap, {L.STRAP_W:g} mm wide"
    return [*out, {"item": item, "qty": len(straps), "mass_g": 0.0, "where": "deck"}]


def hardware_mass() -> float:
    return round(sum(r["mass_g"] for r in hardware()), 1)


def count(what: str, rows: list[dict] | None = None) -> int:
    return sum(r["qty"] for r in (hardware() if rows is None else rows) if what in r["item"])


def hardware_row(rows: list[dict] | None = None) -> Row:
    """The list against the model: as many screws, inserts, nuts and posts as are declared, and the same mass."""
    rows = hardware() if rows is None else rows
    mine = bought()
    want = {
        "head screw": len(mine),
        "heat-set insert": sum(s.thread == "insert" for s in mine),
        "nyloc nut": sum(len(nut_faces(s)) for s in mine),
        "hex post": len(C.posts()),
    }
    found = {k: count(k, rows) for k in want}
    classes = {r["item"]: r.get("class", "") for r in rows}
    weak = sorted({_item(s) for s in mine if s.grade != classes.get(_item(s), "")})
    m = X.masses()
    listed, model = sum(r["mass_g"] for r in rows), m["screws"] + m["posts"]
    ok = found == want and not weak and abs(listed - model) <= 0.05 * len(rows)
    text = ", ".join(f"{found[k]} of {n} {k}s" for k, n in want.items())
    text += "".join(f", {item} without its strength class" for item in weak)
    return "the hardware list adds up", ok, f"{text}; {listed:.1f} g listed, {model:.1f} g on the model"


def held_by(piece: str) -> str:
    """What holds a print, in words, by its name on the aircraft."""

    def short(name: str) -> str:
        for q in P.QUADS:
            name = name.removesuffix(f"_{q}")
        return name.removeprefix(SCREW).rstrip("_/") + (" screw" if name.startswith(SCREW) else "")

    out = []
    kinds = [f"{s.size} x {s.length:g} {s.head} head" for s in bought() if piece in s.members]
    out += [f"{kinds.count(k)}x {k}" for k in dict.fromkeys(kinds)]
    if inserts := sum(s.thread == "insert" and s.into == piece for s in bought()):
        out.append(f"{inserts}x M3 heat-set insert in it")
    by = dict.fromkeys(short(p) for c in captures() if piece in c.parts for p in c.by)
    if by:
        out.append("trapped by " + ", ".join(by))
    out += [b.glue for b in bonds() if b.part == piece]
    return "; ".join(out) or "nothing: it lies between the pack and its stop"


def joints() -> dict:
    """Every joint, for the manifest: the screws with how each is reached, what is trapped, what is glued."""
    return {
        "screws": [
            {
                "name": s.name,
                "screw": f"{s.size} x {s.length:g} {s.head}",
                "through": list(s.clamps),
                "into": s.into,
                "thread": s.thread,
                "engagement_mm": round(s.engagement, 2),
                "lock": s.lock,
                "class": s.grade,
                "access": "behind " + ", ".join(c.rstrip("_") for c in s.covered_by) if s.covered_by else "open",
                "alternative_pattern": s.alt,
                "note": s.note,
            }
            for s in screws()
        ],
        "trapped": [{"name": c.name, "parts": list(c.parts), "by": list(c.by), "play_mm": c.play} for c in captures()],
        "glued": [{"name": b.name, "part": b.part, "to": b.to, "glue": b.glue} for b in bonds()],
    }
