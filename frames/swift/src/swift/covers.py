"""The prints round the carbon box: the limb each arm wears, the boot under its motor, and the hull under the body.

One smooth limb runs from the body to the motor's cup: `limb()` is its outside, `limb_room()` what it leaves inside
for the carbon and the leads. Its section is cut to the body's facets: upright sides, a bevel at 45 degrees, a flat top.
Two prints share it. The body's shells carry its root (`root()` above the parting line for the top shell, the hull's own
walls below it), because the body is not the same fore and aft of an arm; the cover carries the rest and is the same on
all four arms. They meet on an arc round the arm's axis, so a cover lifts straight off.

  cover   snaps over both skins from above; four hooks, sloped on both faces, reach under the lower skin; the motor's
          cup is its end
  boot    TPU, pushed up from below before the cover goes on; its rim snaps over the lower skin's edge, and the cup
          round it then keeps it shut. Below the cup it runs down in a cone at 45 degrees: the landing leg
  hull    a flat sole, a chamfer, a skirt up to the parting line, and the four roots' lower walls. Its floor is open
          along the X: the lower skin shows, and every stack bolt is in reach

All of them print standing on their lowest edge. The leads lie on the upper skin under a ceiling whose flanks lean in
at 45 degrees."""

from functools import lru_cache
from math import atan2, cos, degrees, hypot, pi, sqrt

from build123d import (
    Axis,
    Circle,
    Compound,
    Edge,
    Kind,
    Part,
    Plane,
    Polygon,
    Pos,
    Rot,
    Solid,
    Vector,
    Wire,
    extrude,
    offset,
    revolve,
    sweep,
)

from . import carbon as C
from . import geometry as GEO
from . import params as P
from . import shell as S
from .hardware import SIZES

FIRST = P.QUADS[0]
UM = P.U_MOTOR
R_IN, R_OUT = P.CUP["r_in"], P.CUP["r_in"] + P.CUP["wall"]
Z_LIP = P.Z_BOX - P.GAP / 2  # the upper face of the hull's lips; the covers' hooks begin there too
FAR = 60.0


def smooth(a: float, b: float, t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return a + (b - a) * (1 - cos(pi * t)) / 2


# ---- the limb, as three curves along the arm -----------------------------------------------------------------------
# (u, height of the crest): high at the body, so the root flows into its flank and the ceiling inside gets narrow; low
# halfway out; up a little at the motor, over the sleeve on its leads
CREST = ((30.0, 18.6), (37.0, 17.6), (44.0, 15.0), (52.0, 13.4), (64.0, 12.0), (80.0, 11.0), (98.0, 10.5),
         (112.0, 10.5), (122.0, 10.9), (142.0, 10.95))  # fmt: skip
ROOT_FLARE = (3.2, 30.0, 66.0)  # mm more half width at the first u, none from the second one on
CUP_FILLET = 30.0  # the round in which the limb runs into the cup
SEAM = (43.0, 18.0)  # the arc where the body's root ends and the cover begins: its u on the axis, its radius


def crest(u: float) -> float:
    return S.curve(CREST, u)


def half(u: float) -> float:
    """The room the skins need, off the arm's axis."""
    return P.arm_width(max(u, 0.0)) / 2 + P.GAP


def flare(u: float) -> float:
    more, u0, u1 = ROOT_FLARE
    return more * min(max((u1 - u) / (u1 - u0), 0.0), 1.0) ** 2.0


def _fillet_reach() -> float:
    """How far short of the motor's axis the round into the cup begins."""
    return sqrt((R_OUT + CUP_FILLET) ** 2 - (half(UM) + P.SIDE + CUP_FILLET) ** 2)


def cup_flare(u: float) -> float:
    """How much further out the limb is where it runs into the cup, a round of CUP_FILLET against both."""
    uc = UM - _fillet_reach()
    return CUP_FILLET - sqrt(max(CUP_FILLET**2 - (u - uc) ** 2, 0.0)) if u > uc else 0.0


def outside(u: float) -> float:
    """The limb's half width."""
    return half(u) + P.SIDE + flare(u) + cup_flare(u)


STEPS = (SEAM[0] + 6.0, SEAM[0] + 0.7, SEAM[0] - 4.0)  # u where the ceiling in the root steps up, towards the body
RISER = 0.3


def roof(u: float) -> float:
    """mm of print over the leads: the body's shell at the root, the cover's further out."""
    return smooth(P.T_SHELL, P.ROOF, (u - P.STUB) / 10.0)


def ceiling(u: float) -> float:
    """The room over the upper skin. Along the arm it follows the crest, never steeper than a printer bridges. In the
    root, where the crest climbs, it goes up in flat steps, each as high as the shell over it allows."""
    if u > STEPS[0]:
        return crest(u) - roof(u)
    return _step(min(x for x in STEPS if x >= u))


@lru_cache
def _step(u: float) -> float:
    """The highest ceiling at u that leaves T_SHELL over it and lies no wider than the flat top above."""
    return crest(STEPS[0]) - roof(STEPS[0]) if u >= STEPS[0] else crest(u) - P.T_SHELL


Z_FLANK = P.Z_PLATE + 0.1  # where the ceiling's flanks begin to lean in: they rest on the upper skin's edges
Z_SHOULDER = P.Z_PLATE + 0.5  # the sides are upright to here, over both skins' edges; then the bevel leans in as the
# channel's flank under it does, so the wall between them keeps one thickness


def flat_top(u: float) -> float:
    """Half the width of the limb's flat top: what the bevel at 45 degrees leaves of it."""
    return outside(u) - (crest(u) - Z_SHOULDER)


def _at(quad: str, u: float):
    """(v, z) -> a point in the upright plane across an arm at u."""

    def place(v: float, z: float) -> Vector:
        return Vector(*P.on_arm(quad, u, v), z)

    return place


def limb_section(u: float, quad: str = FIRST, z0: float = P.Z_RIM, chamfer: float = 0.0) -> Wire:
    b, f = outside(u), _at(quad, u)
    half_ = [(b - chamfer, z0), (b, z0 + chamfer)] if chamfer else [(b, z0)]
    half_ += [(b, Z_SHOULDER), (flat_top(u), crest(u))]
    return Wire.make_polygon([f(x, z) for x, z in half_] + [f(-x, z) for x, z in reversed(half_)], close=True)


def _stations(u0: float, u1: float, step: float = 5.0) -> list:
    n = max(2, round((u1 - u0) / step))
    return [u0 + (u1 - u0) * i / n for i in range(n + 1)]


LIMB = (16.0, UM - round(_fillet_reach() * R_OUT / (R_OUT + CUP_FILLET), 1))  # its end touches the cup without a step
SHOULDER = (37.0, 56.0, 1.5)  # from u to u the sections stand this close: here the limb changes its shape, and the
# seam cuts it


@lru_cache
def limb() -> Solid:
    """The one limb, from inside the body to inside the motor's cup. The body's roots and the cover are cut out of the
    same solid, so they meet flush at the seam."""
    a, b, step = SHOULDER
    us = [*_stations(LIMB[0], a), *_stations(a, b, step)[1:], *_stations(b, LIMB[1])[1:]]
    return S.lofted([limb_section(u, chamfer=EDGE) for u in us])


def limb_room(u0: float = 12.0, u1: float = UM - 4.0, floor: float = Z_LIP) -> Solid:
    """What a limb leaves inside, from the hull's lips, or another `floor`, to the leads' ceiling."""
    zs = Z_FLANK
    us = sorted({*_stations(u0, u1, 4.0), *STEPS, *(x + RISER for x in STEPS)})
    secs = []
    for u in us:
        h, c, f = half(u), ceiling(u), _at(FIRST, u)
        wide = h + max(flare(u) - (P.T_SHELL - P.SIDE), 0.0)  # the root's walls are the body's, 1.3 mm
        k = h - (c - zs)
        right = [(wide, floor), (wide, zs - (wide - h)), (k, c)]
        pts = [f(x, z) for x, z in right] + [f(-x, z) for x, z in reversed(right)]
        secs.append(Wire.make_polygon(pts, close=True))
    return Solid.make_loft(secs, ruled=True)


def seam(grow: float) -> Part:
    """The upright body beyond the seam: all of an arm inside it is the cover's. `grow` moves its edge inward."""
    u, r = SEAM[0], SEAM[1]
    face = GEO.disc(P.on_arm(FIRST, u + r), 2 * (r + grow)) + strip(P.STUB - grow, UM + FAR, FAR)
    return GEO.prism(face, -FAR, FAR)


def strip(u0: float, u1: float, half_width: float, v0: float | None = None):
    a = -half_width if v0 is None else v0
    return GEO.poly([P.on_arm(FIRST, u, v) for u, v in ((u0, a), (u1, a), (u1, half_width), (u0, half_width))])


def turned(quad: str, prof: list) -> Part:
    mx, my = P.MOTORS[quad]
    return Pos(mx, my, 0) * revolve(Plane.XZ * Polygon(*prof, align=None), Axis.Z)


def four(part: Part) -> list:
    """An arm's part on all four arms."""
    return [part, *(part.moved(Rot(0, 0, a)) for a in (90.0, 180.0, -90.0))]


def _one(part) -> Part:
    """The part as its one solid; crumbs that a boolean leaves on a touching face are dropped, anything bigger is an
    error."""
    solids = sorted(part.solids(), key=lambda k: -k.volume)
    if any(k.volume > 1.0 for k in solids[1:]):
        raise ValueError(f"in pieces: {[round(k.volume, 1) for k in solids]} mm3")
    return Part(Compound([solids[0]]).wrapped)


# ---- the cover -----------------------------------------------------------------------------------------------------
GROOVE = (0.3, 0.4)  # the seam of the body, carried on along the limb and round the cup: depth, half height
EDGE = 0.3  # the chamfer along the lowest edge: what is left of the wall is what holds the print on its bed
CUP_BEVEL = 0.7


def _cup_outside() -> list:
    """The cup's outer profile, from its rim to its top, as (r, z)."""
    d, h = GROOVE
    z1, r = P.CUP["top"], R_OUT
    out = [(r - EDGE, P.Z_RIM), (r, P.Z_RIM + EDGE), (r, P.Z_MID - h), (r - d, P.Z_MID), (r, P.Z_MID + h)]
    out += [(r, z1 - CUP_BEVEL), (r - CUP_BEVEL, z1)]
    return out


def groove() -> list:
    """The two long V cuts at the parting line's height, one along each side of the limb."""
    d, h = GROOVE
    out = []
    for s in (1, -1):
        secs = []
        for u in _stations(P.STUB - 12.0, LIMB[1] - 0.4, 3.0):
            f, b = _at(FIRST, u), outside(u)
            tri = [(b + 0.5, P.Z_MID - h * (1 + 0.5 / d)), (b + 0.5, P.Z_MID + h * (1 + 0.5 / d)), (b - d, P.Z_MID)]
            secs.append(Wire.make_polygon([f(s * v, z) for v, z in tri], close=True))
        out.append(Solid.make_loft(secs, ruled=True))
    return out


def hook_profile(h: float) -> list:
    """A hook across the arm, as (v, z), on a wall whose inside is h off the arm's axis. Both faces lean at 45 degrees:
    the upper one lets go when the cover is pulled, the lower one runs from the tip out to the wall and leads in."""
    reach, tip, edge = P.HOOKS["reach"], P.HOOKS["tip"], h - P.GAP
    top, inward, root = Z_LIP + P.GAP, reach + P.GAP, h + P.SIDE / 2
    return [
        (root, top),
        (h, top),
        (edge - reach, top - inward),
        (edge - reach, top - inward - tip),
        (h, top - 2 * inward - tip),
        (root, top - 2 * inward - tip),
    ]


def hooks() -> list:
    out = []
    for u0, u1 in P.HOOKS["at"]:
        for s in (1, -1):
            secs = [Wire.make_polygon([_at(FIRST, u)(s * v, z) for v, z in hook_profile(half(u))], close=True)
                    for u in (u0, u1)]  # fmt: skip
            out.append(Solid.make_loft(secs, ruled=True))
    return out


@lru_cache
def cover(hooked: bool = True) -> Part:
    """One print, the same on all four arms. `hooked` is there for the tests that take the hooks away, and for the
    paths: once the walls stand apart by the hooks' reach, this is what goes past the carbon."""
    room = limb_room(floor=P.Z_RIM - 1.0)  # open from below: the skins pass between the walls
    out = (limb() - room - groove()) & seam(-P.GAP / 2)
    out = out - GEO.cyl(*P.MOTORS[FIRST], -FAR, FAR, 2 * R_IN)
    out = out + (turned(FIRST, [(R_IN, P.Z_RIM), *_cup_outside(), (R_IN, P.CUP["top"])]) - room)
    return _one(out + hooks() if hooked else out)


# ---- the boot ------------------------------------------------------------------------------------------------------
BOOT_RIM = 1.5  # height of the rim over the lower skin


def leg_r() -> float:
    """The leg's radius on the ground: the cone starts at the cup's bore and leans in at 45 degrees."""
    return R_IN - 0.15 - (P.LEG["h"] - LEG_DROP)


LEG_DROP = 0.3  # how far under the cup's rim the cone begins


@lru_cache
def boot(rim: float = 1.0) -> Part:
    """TPU, printed as it stands. From the ground up: the leg, a hollow cone that opens at 45 degrees; the ring that
    fills the cup's mouth; a rim that reaches `rim` in over the lower skin's edge. Four wells run from the pad's
    underside down through the cone: the carbon stands on them, and the motor's screws stay in reach through them."""
    r, ro, foot = P.PAD_D / 2, R_IN - 0.15, leg_r()
    w = P.LEG["wall"] * sqrt(2)  # the cone's wall, measured level
    under, over = P.Z_BOX - 0.05, P.Z_WEB + 0.05
    top = over + BOOT_RIM  # the rim's mouth is wider than the pad: it leads in, all round
    z1 = P.Z_RIM - LEG_DROP
    wall = ro - 1.4  # from it the rim leans in at 45 degrees, clear of the pad's edge
    inner = P.Z_GROUND + P.BOOT_SOLE + (wall - (foot + P.BOOT_SOLE - w))  # where the cone's inside meets the ring's
    snap = [(ro, top - 0.4), (ro - 0.4, top), (r + 0.1, top), (r - rim, top - rim - 0.1), (r - rim, over)]
    snap = [*snap, (r + 0.1, over)] if rim else [(ro, over)]
    prof = [(0.0, P.Z_GROUND), (foot, P.Z_GROUND), (ro, z1), *snap,
            (wall, over - (wall - r - 0.1) if rim else over), (wall, inner),
            (foot + P.BOOT_SOLE - w, P.Z_GROUND + P.BOOT_SOLE), (0.0, P.Z_GROUND + P.BOOT_SOLE)]  # fmt: skip
    b = turned(FIRST, prof)
    hollow = [(0.0, P.Z_GROUND), (foot, P.Z_GROUND), (ro - 0.2, z1 - 0.2), (ro - 0.2, under), (0.0, under)]
    d = P.KEY_MOTOR + 0.4
    wells = C.motor_screws(FIRST)
    tubes = [GEO.cyl(*xy, P.Z_GROUND, under, d + 2.4) for xy in wells]
    for tube in tubes:
        b = b + (tube & turned(FIRST, hollow))
    b = b - GEO.prism(strip(UM - R_OUT - 10.0, UM - 5.0, half(UM) + 0.1), under, FAR)
    for xy in wells:
        b = b - GEO.cyl(*xy, -FAR, FAR, d)
    v, end = C.web_v(UM + P.WEB_PAST), UM + P.WEB_PAST + P.GAP  # the rim gives way to the ends of the two webs
    for a, c in ((v - 1.0, v + 1.0), (-v - 1.0, -v + 1.0)):
        b = b - GEO.prism(strip(UM - 5.0, end, c + P.GAP, a - P.GAP), over - 0.01, FAR)
    return _one(b)


# ---- the body's side of a limb ---------------------------------------------------------------------------------------
def root(upper: bool) -> Part:
    """The limb from the body's middle to the seam, above the parting line or below it, hollow."""
    out = (limb() - seam(P.GAP / 2)) - limb_room(8.0, P.STUB + 8.0)
    z0, z1 = (P.Z_MID, FAR) if upper else (P.Z_RIM - 1.0, P.Z_MID)
    return out & GEO.box(-200, -200, z0, 200, 200, z1)


def passage() -> Part:
    """An arm's and its leads' way through the body's wall."""
    return limb_room(12.0, P.STUB + 8.0)


# ---- the hull --------------------------------------------------------------------------------------------------------
# From the sole up to the skirt. Small and at 45 degrees amidships, where the four screws stand: a full sole closes
# round them. Beyond |y| = from it grows, over `soft` gently at first, to this height at the tips, where it takes this
# share of the half width
HULL_CHAMFER = {"small": 1.8, "high": 9.0, "share": 0.5, "from": 49.5, "soft": 5.0}
HULL_IN = P.GAP + 0.04  # the inside's offset from the carbon: not on its room's own face
BOSS_D = 8.4
HEAD_D = 6.2
LEDGE = 1.0  # how far the sole is as thick as its lips, outside the lower skin's edge
SOLE_STRAP = 5.5  # what is left of the floor under each arm at the seam: it makes one part of the hull
AIR_HOLES = {"y": (-66.0, -40.0), "half": 9.0, "d": 2.6, "pitch": 5.0}  # through the tail's floor, to the VTX's fan


def hull_chamfer(y: float) -> tuple[float, float]:
    """How far in, how far up. Both grow evenly towards nose and tail, so the sole narrows in one sweep and the
    chamfer's upper edge climbs in another."""
    k = HULL_CHAMFER
    b = GEO.half_width(y, P.GAP + P.T_SHELL)
    tip = max(abs(p[1]) for p in GEO.body_points() if y == 0 or p[1] * y > 0)
    x = max(abs(y) - k["from"], 0.0)
    x = x * x / (2 * k["soft"]) if x < k["soft"] else x - k["soft"] / 2
    t = min(x / (tip - k["from"] - k["soft"] / 2), 1.0)
    big = k["share"] * b
    return min(k["small"], big) + max(big - k["small"], 0.0) * t, k["small"] + (k["high"] - k["small"]) * t


def _hull_section(y: float, inner: bool) -> Wire:
    """Flat sole, chamfer, straight skirt to the parting line; the inside is T_SHELL in, along the true normal: where
    the outline runs across the frame (nose, tail) the section's inset in x is wider."""
    b, t = GEO.half_width(y, P.GAP + P.T_SHELL), P.T_SHELL
    c, up = hull_chamfer(y)
    if inner:
        tx = min(b - GEO.half_width(y, HULL_IN), 3.0 * t)
        b_in, slant = b - tx, (tx + t) / 2 * hypot(c, up)
        z_w = min(max(P.Z_RIM + (up * (c - tx) + slant) / c, P.Z_RIM + t + 0.05), P.Z_MID)
        x_s = max(min(b - c + (c * t - slant) / up, b_in - 0.05), 0.05)
        pts = [(b_in, P.Z_MID + 1.0), (b_in, z_w), (x_s, P.Z_RIM + t), (0.0, P.Z_RIM + t)]
    else:
        pts = [(b, P.Z_MID), (b, P.Z_RIM + up), (b - c, P.Z_RIM), (0.0, P.Z_RIM)]
    v = [Vector(x, y, z) for x, z in pts] + [Vector(-x, y, z) for x, z in reversed(pts[:-1])]
    return Wire.make_polygon(v, close=True)


def hull_solid(inner: bool = False) -> Solid:
    ys = [p[1] for p in GEO.grown_points(round(P.GAP + P.T_SHELL, 4))]
    d = P.T_SHELL if inner else 0.0
    y0, y1 = min(ys) + 0.05 + d, max(ys) - 0.05 - d
    return Solid.make_loft([_hull_section(y, inner) for y in S.stations(y0, y1, 34)])


@lru_cache
def box_room() -> Part:
    """The lower skin and the webs, GAP all round (half of it below: the sole's lips carry the skin's edge)."""
    return GEO.prism(offset(C.lower_outline(), P.GAP, kind=Kind.ARC), Z_LIP, P.Z_MID + 2.0)


def hull_window(inset: float = P.LIP[1]):
    """The hull's floor is open along the X: the lower skin is the sole there, its edges on lips."""
    r = (SEAM[0] - SOLE_STRAP) * sqrt(2)
    diamond = GEO.poly([(r, 0), (0, r), (-r, 0), (0, -r)])
    return offset(C.lower_outline() & diamond, -inset, kind=Kind.ARC)


def air_holes() -> list:
    a, out, row = AIR_HOLES, [], 0
    y = a["y"][0]
    keep = offset(C.lower_outline(), a["d"] / 2 + 2.5, kind=Kind.ARC).faces()[0]
    while y <= a["y"][1] + 1e-9:
        room = GEO.half_width(y, P.GAP + P.T_SHELL) - hull_chamfer(y)[0] - a["d"] / 2 - 0.3
        x = -a["half"] + (a["pitch"] / 2 if row % 2 else 0.0)
        while x <= a["half"] + 1e-9:
            if abs(x) <= room and not keep.is_inside((x, y, 0)):
                out.append((x, y))
            x += a["pitch"]
        y, row = y + a["pitch"] * 0.866, row + 1
    return out


def light_slot(grow: float, top: float, y0: float, y1: float) -> Part:
    """The light bar's opening, grow bigger to the sides and below, as a bar along y from y0 to y1."""
    w, h, c = P.LIGHT_BAR
    x, z = w + grow, P.Z_MID - h - grow
    right = [(x, top), (x, z + c), (x - c, z)]
    face = GEO.poly(right + [(-x, z) for x, z in reversed(right)])
    return extrude(Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * face, amount=y1 - y0)


@lru_cache
def light_pipe() -> Part:
    """Clear PETG: a flat-backed block that fills the hull's nose up to its wall, so its rim can be glued there, and a
    tongue in the opening, flush with the outside. The top shell closes both from above."""
    margin, t, yb, low = P.PIPE_FLANGE
    top = P.Z_MID - low
    flange = light_slot(margin, top, yb, 90.0) & hull_solid(inner=True).translate((0, -0.03, 0))
    tongue = light_slot(-0.15, top, yb + t - 0.5, 90.0) & hull_solid()
    return flange + tongue


def _within_the_hull() -> list:
    """Where the roots' walls would stand inside the hull and do nothing: upright steps that follow its chamfer in."""
    out = []
    for z in (P.Z_RIM + P.T_SHELL, P.Z_RIM + HULL_CHAMFER["small"]):
        inset = max(HULL_CHAMFER["small"] - (z - P.Z_RIM), 0.0) + 1.7
        out.append(GEO.prism(offset(GEO.body_face(), -inset, kind=Kind.ARC), z, P.Z_MID + 1.0))
    return out


@lru_cache
def hull() -> Part:
    outer = hull_solid()
    tub = outer - hull_solid(inner=True)
    wall = root(upper=False)
    for q in four(limb_room(12.0, P.STUB + 8.0)):
        tub = tub - q
    within = _within_the_hull()
    for part in four(wall):
        tub = S.joined(tub, part - within)
    ledge = GEO.prism(offset(C.lower_outline(), LEDGE, kind=Kind.ARC), P.Z_RIM, Z_LIP) & outer
    tub = S.joined(tub, ledge)
    tub = tub - box_room() - S.carbon_room() - GEO.prism(hull_window(), P.Z_RIM - 1.0, P.Z_BOX + 1.0)
    for xy in P.HULL_SCREWS:  # from the sole up to the upper skin's underside, the screw's head up inside
        boss = GEO.cyl(*xy, P.Z_RIM, P.Z_UPPER - 0.02, BOSS_D) & outer
        tub = tub + (boss - box_room())
        tub = (
            tub
            - GEO.cyl(*xy, P.Z_RIM - 1.0, P.HULL_SEAT, HEAD_D)
            - GEO.cyl(*xy, P.Z_RIM - 1.0, P.Z_MID + 1.0, SIZES["M3"].clear)
        )
    tub = tub - light_slot(0.0, P.Z_MID + 1.0, 50.0, 90.0)
    for xy in air_holes():
        tub = tub - GEO.cyl(*xy, P.Z_RIM - 1.0, P.Z_RIM + P.T_SHELL + 1.0, AIR_HOLES["d"])
    return _one(tub)


# ---- the leads ------------------------------------------------------------------------------------------------------
LEAD_D = 2.4  # one of a motor's three, 18 AWG in silicone: assumed
LEAD_BEND = 6.0  # mm: the least radius asked of them
LEAD_IN = 33.5  # u where they reach the ESC


def lead_sleeve(quad: str = FIRST, turn: float = 0.0) -> Part:
    """The maker's sleeve on the motor's leads, as on its drawing, set midway between two screw holes."""
    reach, w, z0, z1 = P.LEAD_SLEEVE
    box = GEO.box(-reach, -w / 2, P.Z_PLATE + z0, -9.0, w / 2, P.Z_PLATE + z1)
    x, y = P.MOTORS[quad]
    dx, dy = P.arm_dir(quad)
    return Pos(x, y, 0) * Rot(0, 0, degrees(atan2(dy, dx)) + turn) * box


def leads(quad: str = FIRST) -> Part:
    """A motor's three leads, side by side on the upper skin: out of their sleeve, down onto the carbon in an S of
    LEAD_BEND, and along the arm to the ESC's corner."""
    r = LEAD_D / 2
    z1, z0 = P.Z_PLATE + (P.LEAD_SLEEVE[2] + P.LEAD_SLEEVE[3]) / 2, P.Z_PLATE + r + 0.05
    drop, u1 = z1 - z0, UM - P.LEAD_SLEEVE[0]
    run = sqrt(4 * LEAD_BEND * drop - drop * drop)  # an S of two equal arcs
    up = Plane(origin=(0, 0, 0), x_dir=(*P.arm_dir(quad), 0), z_dir=(P.arm_dir(quad)[1], -P.arm_dir(quad)[0], 0))
    mid = up.from_local_coords((u1 - run / 2, (z0 + z1) / 2, 0))
    a, b = up.from_local_coords((LEAD_IN, z0, 0)), up.from_local_coords((u1 - run, z0, 0))
    c = up.from_local_coords((u1, z1, 0))
    along = Vector(*P.arm_dir(quad), 0)
    path = Wire([Edge.make_line(a, b), Edge.make_tangent_arc(b, along, mid), Edge.make_tangent_arc(c, along * -1, mid)])
    dx, dy = P.arm_dir(quad)
    face = Plane(origin=a, x_dir=(-dy, dx, 0), z_dir=along) * Circle(r)
    one = sweep(face, path=path)
    out = Part()
    for k in (-1, 0, 1):
        out = out + one.translate((-dy * k * LEAD_D * 1.02, dx * k * LEAD_D * 1.02, 0))
    return out
