"""Shared print rules, bed placement, and the ten checks every printed part of Valkyrie 7" must pass: seven
on the print itself, then that it can be put on, that its copies are one print, and that it is fastened."""

from dataclasses import dataclass, field
from math import atan2, degrees

from build123d import Axis, CenterOf, Part, Pos, Vector, extrude

from valkyrie import gear as G
from valkyrie import geometry as GEO
from valkyrie import params as P
from valkyrie.checks import overlap

BED = 220.0
THIN = 0.9
N_CHECKS = 10
LATER = ("prop_", "battery", "lollipop", "gps", "action_cam", "motor_screws")  # gear that goes on after the armor
BACK_OUT = (1.0, 3.0, 6.0, 12.0, 24.0, 48.0)  # mm a part is drawn back along its mounting direction


@dataclass
class Accessory:
    name: str
    title: str
    part: Part
    bed: tuple = (0, 0, -1)
    qty: int = 1
    instances: tuple = ()
    tags: tuple = ()  # one name per placed copy (the first is `part`): "front_right", "left"...
    material: str = "PETG/ASA"
    color: str = "shell"
    holds: tuple = ()
    mount: tuple = (0, 0, -1)  # the direction it travels to reach its seat
    before: tuple = ()  # name prefixes of frame parts and gear that go on after it, so are not in its way
    bridges: float = 0.0
    overhang: float = 0.0
    hardware: str = ""
    notes: str = ""
    in_assembly: bool = True
    thin_share: float = 0.06
    checks: list = field(default_factory=list)

    def placed(self) -> dict[str, Part]:
        """Every copy in its place, by name: "side_accent:left", "landing_leg:rear_right", or just "tail_unit"."""
        solids = (self.part, *self.instances)
        if len(solids) == 1:
            return {self.name: self.part}
        tags = self.tags or tuple(str(i + 1) for i in range(len(solids)))
        return {f"{self.name}:{t}": p for t, p in zip(tags, solids, strict=True)}


def prism(face, z0: float, z1: float) -> Part:
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)


box, cyl, poly, disc = GEO.box, GEO.cyl, GEO.poly, GEO.disc


def lay_on_bed(part: Part, bed) -> Part:
    n, down = Vector(*bed).normalized(), Vector(0, 0, -1)
    axis = n.cross(down)
    if axis.length > 1e-9:
        out = part.rotate(Axis((0, 0, 0), axis), n.get_signed_angle(down, axis))
    elif n.Z > 0:
        out = part.rotate(Axis.X, 180)
    else:
        out = part.moved(Pos(0, 0, 0))
    bb = out.bounding_box()
    return out.translate(Vector(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z))


_OBST = None


def obstacles() -> dict:
    out = {n: p for n, (p, _c, _o) in G.build().items() if not n.startswith(("prop_", "camera"))}
    out["camera"] = G.camera_sweep()
    for q, xy in P.MOTORS.items():
        out[f"prop_{q}"] = G.keepout(xy)
    return out


def goes_on(acc: Accessory) -> tuple[bool, str]:
    """Drawn back along its mounting direction, a part must clear the carbon, the standoffs and the gear that
    is on the frame before it, all the way out."""
    in_way = {**GEO.parts(), **{n: p for n, (p, _c, _o) in G.build().items()}}
    in_way = {n: p for n, p in in_way.items() if not n.startswith((*LATER, *acc.holds, *acc.before))}
    d = Vector(*acc.mount).normalized()
    hits = {}
    for part in acc.placed().values():
        for back in BACK_OUT:
            moved = part.translate(d * -back)
            for n, p in in_way.items():
                if (v := overlap(moved, p)) > 1e-3:
                    hits[n] = max(hits.get(n, 0.0), round(v, 2))
    way = "from above" if d.Z < -0.9 else "from below" if d.Z > 0.9 else f"along {tuple(round(c, 2) for c in d)}"
    return not hits, f"{way}: {hits or 'clear'}"


def same_print(acc: Accessory) -> tuple[bool, str]:
    """Every copy of a part must be the one print turned about Z, never its mirror image."""
    copies = acc.placed()
    if len(copies) == 1:
        return True, "one piece"
    names = list(copies)
    first = copies[names[0]]
    c0 = first.center(CenterOf.MASS)
    worst = 0.0
    for n in names[1:]:
        other = copies[n]
        c1 = other.center(CenterOf.MASS)
        turns = [0.0, 180.0, 90.0, -90.0, degrees(atan2(c1.Y, c1.X) - atan2(c0.Y, c0.X))]
        best = 1.0
        for t in turns:
            turned = first.rotate(Axis.Z, t)
            turned = turned.translate(c1 - turned.center(CenterOf.MASS))
            try:
                best = min(best, 1.0 - (turned & other).volume / other.volume)
            except Exception:  # noqa: BLE001
                continue
            if best < 0.01:
                break
        worst = max(worst, best)
    return worst < 0.01, f"{len(copies)} copies, the least alike differs by {100 * worst:.2f}% of its volume"


def check(acc: Accessory) -> list:
    from valkyrie import fastening as F
    from valkyrie import printcheck as PC

    global _OBST
    if _OBST is None:
        _OBST = obstacles()
    rows = []
    part = acc.part
    n = len(part.solids())
    rows.append(("one valid solid", n == 1 and part.is_valid, f"{n} solid(s), {part.volume / 1000:.2f} cm3"))
    placed = (part, *acc.instances)
    hits = {k: round(v, 2) for p in placed for k, f in GEO.parts().items() if (v := overlap(p, f)) > 1e-3}
    rows.append(("does not cut into the frame", not hits, str(hits or "clear")))
    hits = {
        k: round(v, 2)
        for p in placed
        for k, o in _OBST.items()
        if not k.startswith(acc.holds) and (v := overlap(p, o)) > 1e-3
    }
    rows.append(("clear of electronics, motors and prop discs", not hits, str(hits or "clear")))
    bedded = lay_on_bed(part, acc.bed)
    bb = bedded.bounding_box()
    contact = sum(
        f.area
        for f in bedded.faces()
        if f.bounding_box().size.Z < 1e-4 and abs(f.center().Z) < 1e-4 and f.normal_at().Z < -0.999
    )
    rows.append(("lies on a flat face", contact >= 20.0, f"{contact:.0f} mm2 on the bed"))
    rows.append(
        (
            f"fits a {BED:g} mm bed",
            max(bb.size.X, bb.size.Y) <= BED,
            f"{bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f} mm",
        )
    )
    bridges, overhang = PC.down_faces(bedded)
    rows.append(
        (
            "prints without supports",
            bridges <= acc.bridges + 5.0 and overhang <= acc.overhang + 5.0,
            f"bridges {bridges:.0f} mm2 (limit {acc.bridges:g}), overhang {overhang:.0f} mm2 (limit {acc.overhang:g})",
        )
    )
    thin = PC.thinnest(bedded, THIN)
    rows.append((f"walls at least {THIN:g} mm", thin <= acc.thin_share, f"{100 * thin:.1f}% under {THIN:g} mm"))
    rows.append(("goes on along its mounting direction", *goes_on(acc)))
    rows.append(("every copy is the same print", *same_print(acc)))
    rows.append(("fastened, with a load path to the carbon", *F.held(acc)))
    rows.extend(acc.checks)
    return rows
