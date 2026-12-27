"""Shell: four TPU quarters that close the body and take its knocks.

The body is a low dome. Each quarter starts under the deck, wraps the deck's edge in a thick rim, and leans in over the
bays to meet the top plate. What used to be a hull panel and a bumper is one print, and it needs no screw:

  - a groove in the rim takes the edge of the deck between a lip below and a bead above, so the quarter can neither
    rise nor drop;
  - two latches under the deck click into holes in it, so the quarter cannot slide out again;
  - a cradle in the dome sits against the main standoff that stands on the same diagonal.

It goes on from outside along its arm. To take it off, turn the propeller so that no blade points at the body, press the
two latches down with a finger from below, pull the quarter out from under the top plate and lift it. The gate over the
arm is open at the bottom, and the motor's wires come in through it. The dome leaves the nose open for the camera and
the tail for the computer's plugs; the rim runs on across both and closes the circle. There it bows out by 4 mm, with
the same section all the way. No facet leans more than 45 degrees, so it prints standing on its rim without support. Two
mirrored prints, two of each.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

from build123d import Axis, Cone, Pos
from stinger import equipment as E
from stinger.accessories.kit import (
    CLIP_BORE,
    SEAT,
    Accessory,
    P,
    box,
    cylinder,
    mirror_x,
    poly,
    prism,
    prism_x,
)

from orb import profiles, sizing
from orb.payload import spin

SKIN = 1.6
R_MAX = 79.0  # the rim, all round but for the bow at the nose and the tail
RIM_IN = sizing.BODY_R + 0.3  # the bottom of the groove
FLANGE_IN = 71.0  # the groove's lower lip reaches in this far under the deck
FLANGE_T = 1.8
BEAD = 1.6  # over the deck a bead leans in this far, on a slope that prints: the quarter hangs on it
BAND = 3.0  # the rim runs upright to this height over the deck
FACETS = ((7.0, 30.0), (None, 45.0))  # then in: to this height at this lean, and on to the top plate at that one
CREST = 6.0  # where the dome is cut open the rim ends this high over the deck
Z0, Z1 = P.Z_DECK + SEAT, P.Z_TOP - SEAT
FOOT = P.Z_MID - SEAT - FLANGE_T
SEAM = 0.2  # degrees between two neighbours, on each side
BOW = (45.0, 38.0)  # there the rim follows a rounder circle, so that a wall meets it before the lens: its centre on the
# Y axis, its radius
BOW_FILLET = 40.0  # and this one, hollow, leads from the rim into it
END = 66.0  # the dome ends here, degrees from the side; the rim goes on to the nose
LATCHES = (
    profiles.LATCHES
)  # degrees from the side: a tongue reaches in under the deck here, with a nub that clicks into it
TONGUE = (8.5, 5.0)  # width, and how far it goes on inwards past the middle of its nub
NUB = (profiles.LATCH_D - 0.4, 2.4, 1.6)  # diameter at its foot and at its tip, height
CRADLE = 1.8  # TPU outside the standoff
GILLS = (11.0, 16.0, 21.0, 26.0)  # degrees: over the side bay
GILL_DEG = 2.4
GILL_H = (8.6, 20.0)  # heights over the deck
GATE = (16.0, 12.0, 4.0)  # the way in over the arm: width under the deck, width over it, height of its upright sides
BLUNT = 1.1
EDGE_MIN = 0.15  # mm: anything shorter is two shapes that nearly meet
LINE = 0.6  # depth of the panel lines


def _outer() -> list[tuple[float, float]]:
    """The outer face from the foot up, as (radius, z)."""
    out = [(R_MAX - 2.6, FOOT), (R_MAX, FOOT + 2.6), (R_MAX, P.Z_DECK + BAND)]
    for top, lean in FACETS:
        r, z = out[-1]
        z1 = Z1 if top is None else P.Z_DECK + top
        out.append((r - (z1 - z) * tan(radians(lean)), z1))
    return out


def top_radius() -> float:
    return _outer()[-1][0]


def _inner() -> list[tuple[float, float]]:
    """The inner face over the deck, from the top down: the skin's thickness inside the outer one, but the rim is solid
    out from the groove."""
    pts = _outer()[2:]
    (_t0, a0), (_t1, a1) = FACETS
    k = SKIN * tan(radians((a1 - a0) / 2))
    r1, z1 = pts[1]
    knee = (r1 - SKIN * cos(radians(a0)) - k * sin(radians(a0)), z1 - SKIN * sin(radians(a0)) + k * cos(radians(a0)))
    crown = (pts[2][0] - SKIN / cos(radians(a1)), Z1)
    low = knee[1] - (RIM_IN - knee[0]) / tan(radians(a0))
    edge = crown[0] + BLUNT  # the top edge would run out to a blade: it ends square
    z = P.Z_DECK + SEAT
    bead = [(RIM_IN, z + 2 * BEAD), (RIM_IN - BEAD, z + BEAD), (RIM_IN, z)]
    return [(edge, Z1), (edge, Z1 - BLUNT), knee, (RIM_IN, low), *bead]


def _section():
    return poly([(FLANGE_IN, FOOT), *_outer(), *_inner(), (RIM_IN, P.Z_MID - SEAT), (FLANGE_IN, P.Z_MID - SEAT)])


def _slab(z0: float, z1: float, r0: float = 50.0, r1: float = 90.0):
    return poly([(r0, z0), (r1, z0), (r1, z1), (r0, z1)])


def _on_diagonal(part):
    return part.rotate(Axis.Z, 45.0)


def _gate():
    """Open at the bottom, so that the quarter slides over the arm and the deck's finger; over the deck a gate with a
    pointed roof for the motor's wires."""
    low, wide, side = GATE
    h, z = wide / 2, P.Z_DECK + side
    tunnel = poly([(-h, FOOT - 1), (h, FOOT - 1), (h, z), (0.0, z + h), (-h, z)])
    out = _on_diagonal(prism_x(tunnel, 60.0, 90.0))
    out += _on_diagonal(box(60.0, -low / 2, FOOT - 1, 90.0, low / 2, P.Z_MID + 0.5))
    return out + prism(profiles._base(-0.3), P.Z_MID - SEAT, P.Z_DECK + SEAT)


def _line(at: tuple[float, float], lean: float) -> list[tuple[float, float]]:
    """The section of a panel line on the outer face at `at`, where the face leans by `lean`."""
    (r, z), n = at, (cos(radians(lean)), sin(radians(lean)))
    t = (-n[1], n[0])
    w = LINE + 0.3
    v = [(r + 0.3 * n[0] + s * w * t[0], z + 0.3 * n[1] + s * w * t[1]) for s in (-1, 1)]
    return [v[0], v[1], (r - LINE * n[0], z - LINE * n[1])]


def _lines():
    """Two shallow grooves: round the shoulder of the dome, and across it either side of the arm."""
    _a, _b, shoulder, knee, _crown = _outer()
    return [spin(poly(_line(at, lean)), -1.0, 91.0) for at, lean in ((shoulder, 15.0), (knee, 37.5))]


def _bow():
    """What the bow adds to the rim: the rim's own section, chamfer, panel line and lean, carried first round the hollow
    fillet and then round the rounder circle. The three circles touch, so nothing steps."""
    (y, r), f = BOW, BOW_FILLET
    fy = ((R_MAX + f) ** 2 - (r + f) ** 2 + y**2) / (2 * y)
    fx = sqrt((R_MAX + f) ** 2 - fy**2)
    pts = _outer()
    k = (P.Z_DECK + CREST - pts[2][1]) / (pts[3][1] - pts[2][1])
    pts = [*pts[:3], (pts[2][0] + k * (pts[3][0] - pts[2][0]), P.Z_DECK + CREST)]
    edge, line = ([(R_MAX - a, z) for a, z in q] for q in (pts, _line(pts[2], 15.0)))  # as (depth, z)
    deep, foot, crest = 12.0, FOOT, P.Z_DECK + CREST
    round_ = poly([(r - deep, foot), *((r - d, z) for d, z in edge), (r - deep, crest)]) - poly(
        [(r - d, z) for d, z in line]
    )
    hollow = poly([(f + deep, foot), *((f + d, z) for d, z in edge), (f + deep, crest)]) - poly(
        [(f + d, z) for d, z in line]
    )
    a0 = degrees(atan2(fy - y, fx))  # from the rounder circle's centre to the fillet's
    a1 = degrees(atan2(fy, fx)) + 180.0  # and from the fillet's centre back to the frame's
    out = spin(round_, a0, 90.0).translate((0.0, y, 0.0)) + spin(hollow, a1, a0 + 180.0).translate((fx, fy, 0.0))
    return out & spin(_slab(foot, crest, RIM_IN + 0.5, 90.0), END, 90.0 - SEAM)


def _latch(deg: float):
    """A tongue on from the groove's lower lip, and its nub."""
    w, on = TONGUE
    r, top = profiles.LATCH_R, P.Z_MID - SEAT
    tongue = box(r - on, -w / 2, FOOT, RIM_IN + 0.5, w / 2, top)  # it ends inside the rim, corners and all
    d0, d1, h = NUB
    nub = Pos(r, 0.0, top - 0.01) * Cone(d0 / 2, d1 / 2, h, align=E.MIN_Z)
    return (tongue + nub).rotate(Axis.Z, deg)


def nub_volume() -> float:
    """mm3 of the two nubs of a quarter: all that may scrape along the deck when it is pulled off."""
    d0, d1, h = NUB
    return 2.02 * pi * h / 12 * (d0**2 + d0 * d1 + d1**2)


def _quarter():
    """The front-right quarter."""
    dome = spin(_section(), SEAM, END)
    rim = spin(_section() & _slab(FOOT - 1, P.Z_DECK + CREST), END - 1.0, 90.0 - SEAM)
    part = dome + rim
    cuts = [_gate()]
    lo, hi = (P.Z_DECK + h for h in GILL_H)
    cuts += [spin(_slab(lo, hi), a - GILL_DEG / 2, a + GILL_DEG / 2) for a in GILLS]
    cuts += _lines()
    for x, y in (P.F, (P.R[0], -P.R[1])):  # the heads of the screws under the deck, whichever end this quarter is at
        cuts.append(cylinder(x, y, FOOT - 1, P.Z_MID, 8.0))
    part -= cuts
    # where the dome leans in over the main standoff it bulges out round it
    outside = spin(poly([(90.0, Z0), *_inner()[::-1], (90.0, Z1)]), SEAM, END)
    part += cylinder(*P.B, P.Z_DECK + CREST, Z1, CLIP_BORE + 2 * CRADLE) & outside
    r, half = hypot(*P.B), CLIP_BORE / 2
    part -= cylinder(*P.B, Z0 - 1, Z1 + 1, CLIP_BORE) + _on_diagonal(box(r - 10.0, -half, Z0, r, half, Z1 + 1))
    part += _bow()
    for a in LATCHES:
        part += _latch(a)
    assert len(part.solids()) == 1 and part.is_valid, "a shell quarter did not come out as one valid solid"
    return part


def build() -> list[Accessory]:
    right = _quarter()
    left = mirror_x(right)
    clear = sizing.MOTOR_R - sizing.PROP_D / 2 - R_MAX
    top = top_radius()
    grip = sizing.BODY_R - FLANGE_IN
    short, small = min(e.length for e in right.edges()), min(f.area for f in right.faces())
    own = [
        (
            "no sliver of a face or an edge",
            short >= EDGE_MIN and small >= 1.0,
            f"shortest edge {short:.2f} mm, smallest face {small:.1f} mm2",
        ),
        ("never leans further than it can print", max(a for _z, a in FACETS) <= 45.0, "45 deg from upright at most"),
        (
            "stays below the propellers out at the rim",
            P.Z_DECK + CREST < P.PROP_Z[0],
            f"rim to Z {P.Z_DECK + CREST:g}, blades from Z {P.PROP_Z[0]:g}",
        ),
        ("blade tips pass the rim", clear >= P.PROP_MARGIN, f"{clear:.1f} mm at R {R_MAX:g}"),
        (
            "the top plate covers the dome's edge",
            0.0 < sizing.TOP_R - top < 2.0,
            f"R {top:.1f} under R {sizing.TOP_R:g}",
        ),
        (
            "the rim holds the edge of the deck",
            grip >= 3.0,
            f"{grip:.1f} mm of TPU under it, {R_MAX - RIM_IN:.1f} outside",
        ),
    ]
    notes = (
        "Turn the propeller so that no blade points at the body. Push the quarter on along the arm until the groove "
        "sits on the edge of the deck and both latches click. To take it off, press the latches down from below, pull "
        "it out from under the top plate and lift it. Print it standing on its rim, with a brim."
    )
    common = {
        "color": "hull",
        "qty": 2,
        "notes": notes,
        "ceilings": 52.0,
        "overhang": 20.0,
    }
    return [
        Accessory(
            "shell_a",
            "Shell quarter A (front right, rear left)",
            right,
            instances=(right.rotate(Axis.Z, 180.0),),
            checks=list(own),
            **common,
        ),
        Accessory(
            "shell_b",
            "Shell quarter B (front left, rear right)",
            left,
            instances=(left.rotate(Axis.Z, 180.0),),
            checks=list(own),
            **common,
        ),
    ]
