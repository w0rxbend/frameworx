"""What every printed part of Stingray shares: the print rules, a few solids, and the checks.

Printed in PETG (or ASA) unless a part says otherwise; holes and fits are modelled at the size that
comes out right on a 0.4 mm nozzle.
"""

from dataclasses import dataclass, field
from functools import cached_property
from math import atan2, degrees

from build123d import Axis, Location, Part, Plane, Pos, RegularPolygon, Rot, Vector, extrude

from stingray import gear as G
from stingray import geometry as GEO
from stingray import params as P
from stingray.checks import overlap
from stingray.hardware import SIZES

FIT = 0.2
WALL = 1.6
BED = 180.0
THIN = 0.9


@dataclass
class Accessory:
    name: str
    title: str
    part: Part
    bed: tuple = (0, 0, -1)  # outward normal of the face that lies on the bed
    qty: int = 1
    moves: tuple = ()  # how the one printed solid gets from where it is drawn to each further place
    places: tuple = ()  # the places' names, `part`'s own first; by default the four arms, or right and left
    material: str = "PETG"
    color: str = "shell"
    holds: tuple = ()
    bridges: float = 0.0  # mm2 the print may bridge
    overhang: float = 0.0  # mm2 it may overhang
    hardware: str = ""
    notes: str = ""
    in_assembly: bool = True
    thin_share: float = 0.02  # share of the ray samples allowed under THIN (cut edges read as thin)
    checks: list = field(default_factory=list)

    @cached_property
    def instances(self) -> tuple:
        """The further copies: the printed solid itself, moved, so every check of an assembled part is a check of
        the file that gets printed. Nothing here can be a mirror image."""
        return tuple(self.part.moved(m) for m in self.moves)

    def placed(self) -> dict:
        """Every copy where it goes on the aircraft, by name: the four at the arms by quadrant, pairs by side."""
        parts = (self.part, *self.instances)
        names = self.places or {1: ("",), 2: ("right", "left"), 4: P.QUADS}[len(parts)]
        return {f"{self.name}:{n}" if n else self.name: p for n, p in zip(names, parts, strict=True)}


def arm_turn(quad: str) -> Location:
    """The turn about the stack's middle that takes the front right arm onto another one."""
    return Rot(0, 0, {"front_right": 0.0, "front_left": 90.0, "rear_left": 180.0, "rear_right": -90.0}[quad])


ARM_TURNS = tuple(arm_turn(q) for q in P.QUADS[1:])
HALF_TURN = arm_turn("rear_left")


def onto(line0, line1) -> Location:
    """The move that takes one line (point, direction) onto another equally steep: a turn about Z and a shift."""
    (p0, d0), (p1, d1) = line0, line1
    turn = degrees(atan2(d1[1], d1[0]) - atan2(d0[1], d0[0]))
    return Pos(*p1) * Rot(0, 0, turn) * Pos(*(-c for c in p0))


def prism(face, z0: float, z1: float) -> Part:
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)


def prism_x(face, x0: float, x1: float) -> Part:
    """Profile drawn as (y, z), extruded along X."""
    return extrude(Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * face, amount=x1 - x0)


def prism_y(face, y0: float, y1: float) -> Part:
    """Profile drawn as (x, z), extruded along Y."""
    return extrude(Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * face, amount=y1 - y0)


box, cyl, poly, disc = GEO.box, GEO.cyl, GEO.poly, GEO.disc


def mirror_x(part: Part) -> Part:
    return part.mirror(Plane.YZ)


# a belly screw's nyloc nut sits on the plate, inside a pocket of whatever is bolted down beside it: a flat on
# each side stops it turning, the roof stops it lifting while the screw finds the thread from below
NUT_ROOM, NUT_ROOF = 0.2, 1.2


def nut_ear(xy) -> Part:
    flats, h = SIZES["M3"].nut
    return cyl(*xy, P.T_PLATE, P.T_PLATE + h + NUT_ROOM + NUT_ROOF, flats + 3.6)


def nut_pocket(xy) -> Part:
    flats, h = SIZES["M3"].nut
    hexagon = Pos(*xy) * RegularPolygon((flats + NUT_ROOM) / 2, 6, major_radius=False, rotation=30)
    pocket = prism(hexagon, P.T_PLATE - 1, P.T_PLATE + h + NUT_ROOM)
    return pocket + cyl(*xy, P.T_PLATE, P.T_PLATE + 20, SIZES["M3"].clear)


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


def obstacles() -> dict:
    out = {n: p for n, (p, _c, _o) in G.build().items() if not n.startswith(("prop_", "camera"))}
    out["camera"] = G.camera_sweep()
    for q, xy in P.MOTORS.items():
        out[f"prop_{q}"] = G.keepout(xy)
    return out


_OBST = None


def one_print(acc: Accessory, others: dict | None = None) -> tuple[bool, str]:
    """The printed solid itself, set down at every place the parts list gives it: enough places for its quantity,
    and nothing of the frame or of another printed part in its way at any of them."""
    from stingray import accessories as ACC

    copies = acc.placed()
    if len(copies) != acc.qty:
        return False, f"{acc.qty} to print, {len(copies)} places to put them"
    if others is None:
        others = {n: p for n, p in ACC.placed().items() if n not in copies}
    around = {**GEO.parts(), **others}
    hits = {}
    for name, solid in copies.items():
        rest = {**around, **{n: p for n, p in copies.items() if n != name}}
        for n, p in rest.items():
            if (v := overlap(solid, p)) > 1e-3:
                hits[f"{name} / {n}"] = round(v, 2)
    return not hits, str(hits or f"clear at {len(copies)} places")


def check(acc: Accessory) -> list:
    from stingray import printcheck as PC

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
    br, ov = PC.down_faces(bedded)
    rows.append(
        (
            "prints without support",
            br <= acc.bridges + 3 and ov <= acc.overhang + 3,
            f"{br:.0f} mm2 bridged (allowed {acc.bridges:.0f}), {ov:.0f} mm2 overhanging (allowed {acc.overhang:.0f})",
        )
    )
    share = PC.thinnest(part, THIN)
    rows.append(
        (
            f"no walls under {THIN} mm",
            share <= acc.thin_share,
            f"{share:.1%} of the surface (allowed {acc.thin_share:.0%})",
        )
    )
    if acc.qty > 1 and acc.in_assembly:
        rows.append(("the one print fits at every place it goes", *one_print(acc)))
    return rows + list(acc.checks)
