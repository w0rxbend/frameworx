"""The carbon box: two skins and eight webs on edge between them, glued.

  upper skin   2 mm: the body, the arms and the motor pads. The stack, the motors and the prints stand on it.
  lower skin   1.5 mm: the arms' X alone, its crotches at nose and tail filled with a wide round.
  webs         2 mm, eight identical straight strips, two to an arm. They stand outside the motor's screws, so the box
               reaches the motor whole, and draw together towards the hub, where neighbours meet corner to corner.

Every web has 8 mm tabs through both skins. The windows between an arm's webs take weight out of the skins where it
does least. The motor bolts to the upper skin alone; the lower one has a hole under each screw for its head and the key.

Fibres. The skins' run along the arms: their cut files are turned by 45 degrees, so the arms lie along X and Y. The
webs carry shear, so theirs run at 45 degrees to the web: its cut file is turned as well. One rule for all: the cloth
runs along the drawing's X axis (`weave0` in the name), and the cutter must not turn a part.

Everything is drawn for a 2 mm bit. Beside every tab it dips 1 mm into the web's long edge, so the tab is straight
through the whole skin and the web's edge lies flat on it.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import atan2, degrees, hypot, pi

from build123d import Part, Pos, Rot, Sketch, extrude

from . import geometry as GEO
from . import params as P

RHO = 1.55e-3  # g/mm3
RHO_GLUE = 1.2e-3
SKIN_WEAVE = 45.0  # degrees from the aircraft's X to the skins' fibres: along two of the arms
WEB_WEAVE = 45.0  # and from a web's long side to its own
BIT = P.CUTTER / 2 - 0.001  # a hair under the bit's radius, so that a drawn R1 does not count as a miss
BEARING, TAB_SHEAR = 300.0, 60.0  # MPa: a tab's end on its slot; the tab's own root, 0/90 cloth in its plane


@dataclass(frozen=True)
class Plate:
    name: str
    face: Sketch  # as it sits on the aircraft; a web as it stands, x along it and y up from the lower skin
    thickness: float
    z: float = 0.0
    count: int = 1
    weave: float = 0.0  # degrees from the face's X to its fibres

    @property
    def cut_face(self) -> Sketch:
        return Rot(0, 0, -self.weave) * self.face if self.weave else self.face

    @property
    def stem(self) -> str:
        return f"{self.name}_{self.thickness:g}mm_x{self.count}_weave0"

    @property
    def mass(self) -> float:
        """Grams of one."""
        return self.face.area * self.thickness * RHO

    @property
    def cut_length(self) -> float:
        return sum(e.length for e in self.face.edges())

    def solid(self) -> Part:
        """One piece as it comes off the sheet."""
        return extrude(self.cut_face, amount=self.thickness)

    def placed(self) -> Part:
        return GEO.prism(self.face, self.z, self.z + self.thickness)


# ---- a web's line, its tabs and its holes ------------------------------------------------------------------------
def web_line() -> tuple[float, float, float, float]:
    """(u0, u1, v(u0), v(u1)) of the middle plane of the web on an arm's left; the right one mirrors it. It starts where
    the corners of two neighbouring arms' webs stand WEB_GAP apart: that closes the box round the hub."""
    va, vb = P.WEB_V
    k = (vb - va) / (P.U_MOTOR - P.U_ROOT)
    inner = P.T_WEB / 2 * (1 + abs(k)) + P.WEB_GAP / 2**0.5
    u0, u1 = (inner + va - k * P.U_ROOT) / (1 - k), P.U_MOTOR + P.WEB_PAST
    return u0, u1, va + k * (u0 - P.U_ROOT), va + k * (u1 - P.U_ROOT)


def web_length() -> float:
    u0, u1, v0, v1 = web_line()
    return hypot(u1 - u0, v1 - v0)


def on_web(m: float) -> tuple[float, float]:
    """(u, v) at m mm along a web from its inner end."""
    u0, u1, v0, v1 = web_line()
    n = web_length()
    return u0 + (u1 - u0) * m / n, v0 + (v1 - v0) * m / n


def web_v(u: float) -> float:
    u0, u1, v0, v1 = web_line()
    return v0 + (v1 - v0) * (u - u0) / (u1 - u0)


def motor_screws(quad: str | None = None, turn: float = 45.0) -> list:
    """The motor's four holes, on the maker's circle and at 45 degrees to the leads, which leave along the arm: (u, v)
    from the motor's axis, or (x, y) on one arm. `turn` is for the test that turns them."""
    from math import cos, radians, sin

    r = P.MOTOR_CIRCLE / 2
    at = [(r * cos(radians(turn + 90 * i)), r * sin(radians(turn + 90 * i))) for i in range(4)]
    return at if quad is None else [P.on_arm(quad, P.U_MOTOR + a, b) for a, b in at]


@lru_cache
def tabs() -> dict[str, tuple]:
    """{"lower": middles, "upper": middles} of the tabs, along the web from its inner end. The outermost upper one
    stands beside the motor's axis, where the load comes in; the outermost lower one as close to the pad as the key's
    hole lets it. From there to the hub both follow one even pitch, the lower ones half a pitch off the upper ones."""
    u0, u1, v0, v1 = web_line()
    h = P.MOTOR_CIRCLE / 2 / 2**0.5
    side = web_v(P.U_MOTOR - h) - P.SLOT_W / 2 - h  # from the inner screws' line to the slot's edge
    reach = max((P.KEY_MOTOR / 2 + GEO.MIN_WEB) ** 2 - side**2, 0.0) ** 0.5
    first, last = u0 + 9.0, P.U_MOTOR - h - reach - (P.TAB / 2 + 0.05) - 0.3
    n = round((last - first) / P.TAB_PITCH + 0.5)
    step = (last - first) / (n - 0.5)
    k = web_length() / (u1 - u0)
    upper = [first + step * i for i in range(n)] + [P.U_MOTOR]
    lower = [first + step * (i + 0.5) for i in range(n)]
    return {"lower": tuple((u - u0) * k for u in lower), "upper": tuple((u - u0) * k for u in upper)}


def tab_length(m: float) -> float:
    return P.TAB_MOTOR if abs(on_web(m)[0] - P.U_MOTOR) < 0.5 else P.TAB


def web_holes() -> list:
    """[(middle along the web, height, diameter)]: a large hole across from every upper tab, a small one across from
    every lower one. There, and only there, a hole stays clear of the half rounds beside the tabs."""
    big, small = P.WEB_HOLES
    out = [(m, big) for m in tabs()["upper"][:-1]] + [(m, small) for m in tabs()["lower"]]
    return sorted((m, P.WEB_H / 2, d) for m, d in out if d and on_web(m)[0] > P.WEB_HOLES_FROM)


def web_blank() -> Sketch:
    """The web between the skins, without its tabs."""
    f = GEO.rect(0, 0, web_length(), P.WEB_H)
    for x, y, d in web_holes():
        f = f - GEO.disc((x, y), d)
    return f


def web_face(relief: float = P.RELIEF) -> Sketch:
    f, n = web_blank(), web_length()
    for m in tabs()["lower"]:
        f = f + GEO.rect(m - P.TAB / 2, -P.T_LOWER, m + P.TAB / 2, 1.0)
    for m in tabs()["upper"]:
        h = tab_length(m) / 2
        f = f + GEO.rect(m - h, P.WEB_H - 1.0, m + h, P.WEB_H + P.T_UPPER)
    if relief:
        for name, y in (("lower", 0.0), ("upper", P.WEB_H)):
            for m in tabs()[name]:
                for s in (1, -1):
                    x = m + s * (tab_length(m) / 2 + relief)
                    if relief < x < n - relief:
                        f = f - GEO.disc((x, y), 2 * relief)
    return f


# ---- the skins ---------------------------------------------------------------------------------------------------
def slots(side: str, quad: str, skip: int | None = None) -> list:
    """The tabs' slots of one arm in one skin. Their ends are round, so a slot is longer than its tab until the tab's
    corners fit; the glue fills the lens that is left. `skip` leaves one out, for a test."""
    out, r = [], P.SLOT_W / 2
    for i, m in enumerate(tabs()[side]):
        h = tab_length(m) / 2 - (r * r - (P.T_WEB / 2) ** 2) ** 0.5 + 0.05
        (ua, va), (ub, vb) = on_web(m - h), on_web(m + h)
        for s in (1, -1):
            if i != skip:
                out.append(GEO.slot(P.on_arm(quad, ua, s * va), P.on_arm(quad, ub, s * vb), P.SLOT_W))
    return out


def windows() -> list[tuple[float, float, float]]:
    """[(from u, to u, width)] of the round-ended windows on an arm's axis."""
    w = P.WINDOWS
    lo, hi = w["from"], P.U_MOTOR - w["short"]
    long = (hi - lo - w["bar"] * (w["n"] - 1)) / w["n"]
    return [(lo + (long + w["bar"]) * i, lo + (long + w["bar"]) * i + long, w["w"]) for i in range(w["n"])]


@lru_cache
def lower_outline() -> Sketch:
    """The X. Its crotches at nose and tail are filled with a wide round, which is cheap stiffness; those on the flanks
    stay small, for the hull's skirt runs past there."""
    x = Sketch()
    for q in P.QUADS:
        x = x + GEO.arm_band(q, 0.0, P.U_MOTOR) + GEO.disc(P.MOTORS[q], P.PAD_D)
    ends = GEO.poly([(0, 0), (60, 60), (-60, 60)]) + GEO.poly([(0, 0), (60, -60), (-60, -60)])
    return GEO.close(x, P.FLANK_ROUND) + (GEO.close(x, P.HUB_ROUND) & ends)


def small_holes() -> list:
    """Every M2 screw through the upper skin."""
    return GEO.vtx_holes() + list(P.CRADLE_HOLES) + list(P.CAP_HOLES)


def key_holes() -> list:
    """Those of them whose heads the lower skin covers: a hole for the key under each."""
    f = lower_outline()
    return [xy for xy in small_holes() if (f & GEO.disc(xy, P.KEY_M2)).area > 1e-3]


@lru_cache
def upper_skin() -> Plate:
    f = GEO.outline()
    for xy in GEO.stack_holes() + list(P.HULL_SCREWS):
        f = f - GEO.disc(xy, P.D_M3)
    for xy in small_holes():
        f = f - GEO.disc(xy, P.D_M2)
    f = f - GEO.slot(*P.VTX_AIR, P.VTX_AIR_W) - GEO.slot(*P.LED_WAY, P.LED_WAY_W)
    for q in P.QUADS:
        f = f - GEO.disc(P.MOTORS[q], P.MOTOR_BORE)
        for xy in motor_screws(q):
            f = f - GEO.disc(xy, P.D_M3)
        f = _open(f, q, "upper")
    return Plate("upper_skin", f, P.T_UPPER, P.Z_UPPER, weave=SKIN_WEAVE)


@lru_cache
def lower_skin() -> Plate:
    f = lower_outline()
    for xy in GEO.stack_holes():
        f = f - GEO.disc(xy, P.D_M3)
    for xy in key_holes():
        f = f - GEO.disc(xy, P.KEY_M2)
    for q in P.QUADS:
        for xy in motor_screws(q):
            f = f - GEO.disc(xy, P.KEY_MOTOR)
        f = _open(f, q, "lower")
    return Plate("lower_skin", f, P.T_LOWER, P.Z_BOX, weave=SKIN_WEAVE)


def _open(f, quad: str, side: str):
    for a, b, w in windows():
        f = f - GEO.slot(P.on_arm(quad, a + w / 2), P.on_arm(quad, b - w / 2), w)
    for s in slots(side, quad):
        f = f - s
    return f


@lru_cache
def web() -> Plate:
    return Plate("web", web_face(), P.T_WEB, P.Z_WEB, 2 * len(P.QUADS), WEB_WEAVE)


# ---- in place ----------------------------------------------------------------------------------------------------
def web_place(quad: str, side: int):
    """The move that stands a web up on the lower skin, on an arm's left (side 1) or right (-1)."""
    u0, u1, v0, v1 = web_line()
    a, b = P.on_arm(quad, u0, side * v0), P.on_arm(quad, u1, side * v1)
    turn = degrees(atan2(b[1] - a[1], b[0] - a[0]))
    return Pos(a[0], a[1], P.Z_WEB) * Rot(0, 0, turn) * Rot(90, 0, 0)


@lru_cache
def webs() -> dict[str, Part]:
    flat = extrude(web().face, amount=P.T_WEB / 2, both=True)
    return {
        f"web_{q}_{'left' if s > 0 else 'right'}": Part(flat.moved(web_place(q, s)).wrapped)
        for q in P.QUADS
        for s in (1, -1)
    }


def spacer() -> Part:
    x = GEO.cyl(0, 0, 0, P.WEB_H, P.SPACER_D)
    return x - GEO.cyl(0, 0, -1, P.WEB_H + 1, P.D_M3)


# ---- what holds it together --------------------------------------------------------------------------------------
@lru_cache
def glue() -> dict[str, float]:
    """Grams of epoxy, by place, an estimate: 0.1 mm under both long edges of every web; the slots round their tabs
    and the half rounds beside them, filled; a concave fillet of 1.5 mm on both sides of each web on the lower skin,
    and half as much squeezed out under the upper one, where nobody can wipe it."""
    n, count = web_length(), web().count
    lines = 0.1 * P.T_WEB * n * 2 * count
    filled = 0.0
    for side, t in (("lower", P.T_LOWER), ("upper", P.T_UPPER)):
        tabbed = sum(tab_length(m) for m in tabs()[side]) * P.T_WEB * 2
        filled += len(P.QUADS) * (sum(f.area for f in slots(side, P.QUADS[0])) - tabbed) * t
        filled += len(tabs()[side]) * 2 * count * pi / 2 * P.RELIEF**2 * P.T_WEB
    bead = (1 - pi / 4) * 1.5**2 * 2 * n * count
    return {"lines": RHO_GLUE * lines, "slots": RHO_GLUE * filled, "fillets": RHO_GLUE * bead * 1.5}


def tab_limit(length: float, t: float) -> float:
    """N across a web at which one bare tab gives: its end crushes the slot's, or it shears off at its root."""
    return min(BEARING * P.T_WEB * t, TAB_SHEAR * length * P.T_WEB)


# ---- can it be cut -----------------------------------------------------------------------------------------------
def left_standing(face) -> float:
    """mm2 that a 2 mm bit leaves in a part's inside corners, openings included."""
    return sum(f.area for f in GEO.close(face, BIT).faces()) - sum(f.area for f in face.faces())


def as_cut(face) -> Sketch:
    """The part as the bit leaves it, with what it cannot reach."""
    return GEO.close(face, BIT)


def narrowest_web_carbon(face) -> float:
    """A web's narrowest carbon: from a hole to its edges, or to the next hole."""
    f = face.faces()[0]
    inner = sorted(f.inner_wires(), key=lambda w: w.bounding_box().center().X)
    gaps = [w.distance_to(f.outer_wire()) for w in inner]
    return min(gaps + [a.distance_to(b) for a, b in zip(inner, inner[1:], strict=False)])
