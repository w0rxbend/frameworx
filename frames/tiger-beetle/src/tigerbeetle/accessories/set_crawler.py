"""The crawler set: trail-rig protection for the arms, the body sides and the nose.

Three parts of an off-road rock crawler, each doing on the quad what it does on the truck:

  arm_crawler    a mud-terrain tyre tread wrapped over the arm: staggered blocks with wide bevelled grooves over
                 the roof, side biters down both edges and a solid shoulder block at each end, so the arm scrapes
                 on rock on replaceable rubber
  side_crawler   a rock slider (one unbroken tube on legs, the outermost line of the body, kicked out at the rear)
                 with two bonnet louvres and a raised snorkel standing over it; each opens forward, stands further
                 out than the one ahead of it, and feeds the stack
  nose_crawler   an exo-cage: stout bars that spread from a node in the belt up to the top chord, open over the
                 VTX, and a folded bash plate beside the camera

One lean (LEAN) sets every slanted line: the tread grooves, the mouths of louvres and snorkel, the skid ribs and
the bars of the cage. The belt of the nose runs at the height of the slider, so one line goes along the whole quad.

They use the mounts of `arm_armor`, `side_scoop` and `nose_panel`. The panels print upside down (top edge on the
bed), so every face that looks up once fitted is a 45 degree slope or a short bridge between two legs.
"""

from math import atan2, cos, hypot

import numpy as np
from build123d import Axis, Plane, Vector, chamfer, extrude
from stinger.accessories.kit import WALL, Accessory, box, mirror_x, poly, prism, prism_x, prism_y
from stinger.meshcheck import mesh

from tigerbeetle.accessories import arm_armor as A
from tigerbeetle.accessories import nose_panel as N
from tigerbeetle.accessories.panel_variants import SKIN, _clips, _place, _skin, _wire_gap, chord
from tigerbeetle.accessories.side_panel import GAP_H, R_OUT, Z0, Z1
from tigerbeetle.measure import overlap

CLIMB = 1.03  # rise per mm outboard of every sloped face: just steeper than 45 degrees
LEAN = 0.55  # every slanted line of the set: mm along per mm across, 29 degrees

# --- arm: the tyre ---
LUG_H, LUG_SIDE = 2.4, 1.8  # how far the blocks stand off the roof and off the side walls
# Grooves: the first and last centre line (between them and the ends stand solid shoulders) and how many
GROOVE_X, GROOVES = (31.9, 77.5), 7
# how wide; height of the 45 degree sides, which leave a 1.4 mm floor; the start off the centre line, which leaves a
# narrow rib between the two sides
GROOVE, GROOVE_V, GROOVE_IN = 5.2, 1.9, -0.6
PITCH = 2 * (GROOVE_X[1] - GROOVE_X[0]) / (GROOVES - 1)  # from groove to groove on one side; the sides alternate
FLANK_NOTCH = (30.0, 35.0)  # splits the long shoulder on the side whose first groove comes later
DRAIN = (1.6, 0.8, 4.2)  # the slot in the bottom of each groove, for mud and heat: width, from and to (mm out)
LONG_Z, SHORT_Z = 2.0, 5.4  # lower ends of the side blocks: long and short take turns, like a mud tyre's biters
SHOULDER = 1.2
SHELF, POCKET_WALL = 2.0, 1.6  # the roof is hollowed beside the wires: ribs left to rest on the arm, side wall
# the hollow in a block: gap to its grooves, rubber above it, start off the centre line
CORE_GAP, CORE_TOP, CORE_IN = 1.5, 1.6, 1.0
CORE_OUT = 1.6  # how far the hollow reaches out into the side blocks

# --- side: slider, louvres, snorkel ---
Y_OUT, Y_IN = -R_OUT, -(R_OUT - SKIN)  # the skin's two faces (outboard is negative y)
RAIL_W, RAIL_H, RAIL_BEVEL, RAIL_Y = 5.2, 5.6, 2.0, -13.5
Z_RAIL = Z0 + GAP_H
Z_DECK = Z_RAIL + RAIL_H  # top of the slider
KICK_Y, KICK_X = -15.2, (2.8, 9.0, 14.5)  # the rail's centre line at the rear kick-out: its end, and the bend back
RAIL_FRONT = 55.2
LEG_W = 3.0
LEGS = ((5.2, KICK_Y), (41.0, RAIL_Y), (53.0, RAIL_Y))  # behind the snorkel, under each louvre
# Intakes, rear to front: (tail, end of the taper, lower lip, how far it stands out, floor of the mouth, foot, bevel)
SNORKEL = (7.5, 15.0, 31.0, 10.5, Z_DECK + 0.4, Z_DECK - RAIL_BEVEL + 0.1, 1.6)
LOUVRES = (
    (33.0, 39.0, 47.5, 6.5, Z_DECK + 1.2, Z_DECK - 0.4, 0.8),
    (49.5, 53.0, 60.0, 3.1, Z_DECK + 1.2, Z_DECK - 0.4, 0.8),
)
FRAME = 2.4  # skin left between a mouth and the opening behind it
COLLAR, COLLAR_L = 1.0, 2.8  # the flange round the snorkel's mouth
SKID_X, SKID_W, SKID_H = (19.4, 23.4), 2.2, 1.0  # skid ribs on the snorkel's flank
INTAKE_MIN, FREE_MIN, FREE_EACH = 100.0, 45.0, 10.0

# --- nose: exo-cage and bash plate ---
X_SKIN = N.X_WALL + N.SKIN
CAGE, CAGE_BEVEL = 4.0, 1.5  # how far the bars stand off the skin
BAR = 3.8
CAGE_Y = (40.5, 95.4)
BELT = (Z_RAIL, Z_RAIL + 4.4)  # the lower chord, in line with the slider
Z_TOP = 30.4  # lower edge of the upper chord
NODE_Y, NODE_W = 63.3, 0.6  # where the two middle bars meet on the belt: under the rear tab
BAY_REAR, BAY_FRONT = 8.0, 10.4  # width of the bays either side of them
X_BASH, BASH_T = 28.6, 2.0
BASH_FOLD = 2.8
BASH_RIBS, BASH_RIB_W, BASH_RIB_H = (107.4, 113.0), 3.4, 1.2
VENT_MIN = 180.0


# --- arm cover ------------------------------------------------------------------------------
def _grooves(ends: int = 0):
    """(x at the centre line, side) of every groove, the two sides taking turns; `ends` more past either end."""
    return [(GROOVE_X[0] + k * PITCH / 2, -1 if k % 2 else 1) for k in range(-ends, GROOVES + ends)]


def _lane(x0: float, x1: float, side: int, y0: float = -GROOVE_IN, y1: float = 16.0):
    """Plan of a band x0..x1 (at the centre line) that runs outward and back, on one side of the arm."""
    k = LEAN
    return poly(
        [(x0 + k * y0, side * y0), (x1 + k * y0, side * y0), (x1 + k * y1, side * y1), (x0 + k * y1, side * y1)]
    )


def _groove(x: float, side: int, top: float, high: float):
    """A groove in the roof with 45 degree sides down to a narrow floor at `top`, extruded along its lane."""
    w, f, z, k = GROOVE / 2, GROOVE / 2 - GROOVE_V, top + GROOVE_V, LEAN
    section = poly([(-w, high + 1), (-w, z), (-f, top), (f, top), (w, z), (w, high + 1)])
    start = Plane(origin=(x - k * GROOVE_IN, -side * GROOVE_IN, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    along = Vector(k, side, 0.0)
    return extrude(start * section, amount=17.3 * along.length, dir=along.normalized())


def _arm(half):
    top = A.cover_top()
    high = top + LUG_H
    core = prism(A.plan(half, WALL), -A.HOOK_T, top + 0.01)
    keep = prism(A.plan(half, WALL), -10, high + 5)
    tread = prism(A.plan(half, WALL + LUG_SIDE), -A.HOOK_T, high)
    tread = chamfer(tread.faces().sort_by(Axis.Z)[-1].edges(), SHOULDER)
    short = []  # the side blocks that end at SHORT_Z: every other one along each edge
    for i, (x, side) in enumerate(_grooves()):
        tread -= _groove(x, side, top, high)
        tread -= prism(_lane(x - GROOVE / 2, x + GROOVE / 2, side, 2.0), -5, high + 1) - keep
        if i % 4 < 2 and i + 2 < GROOVES:
            short.append(_lane(x + GROOVE / 2 - 0.01, x + PITCH - GROOVE / 2 + 0.01, side, 2.0))
    for lane in short:
        tread -= prism(lane, -5, SHORT_Z) - keep
    tread -= box(A.U0 - 1, -30, -5, A.U1 + 1, 30, LONG_Z) - keep
    tread -= box(FLANK_NOTCH[0], -30, -5, FLANK_NOTCH[1], 0, high + 1) - keep
    body = core + tread
    # between the hooks the walls end at the arm's lower face
    x0, x1, mid = A.U0 + A.HOOK_LEN, A.U1 - A.HOOK_LEN, (A.U0 + A.U1) / 2
    for a, b in ((x0, mid - A.HOOK_LEN / 2), (mid + A.HOOK_LEN / 2, x1)):
        body -= box(a, -30, -5, b, 30, 0.0)
    part = A.mount_cover(body, half)
    # Hollow beside the wires and up into every block. What stays under each groove is a rib that rests on the arm.
    a_top, roof = A.M.T_ARM + A.FIT, A.M.T_ARM + A.FIT + A.TUNNEL[1]
    inside = A.plan(half, WALL - POCKET_WALL) & poly(
        [(A.U0 + WALL, -20), (A.U1 - WALL, -20), (A.U1 - WALL, 20), (A.U0 + WALL, 20)]
    )
    low, up = prism(inside, a_top - 1, roof), prism(inside, roof - 0.5, high - CORE_TOP)
    # the same hollow goes on into the side blocks, widening at 45 degrees from the arm's upper face
    wide = extrude(Plane.XY.offset(a_top) * A.plan(half), amount=CORE_OUT, taper=-44)
    wide += prism(A.plan(half, CORE_OUT * 0.96), a_top + CORE_OUT, high - CORE_TOP)
    wide -= box(A.U0 - 9, -20, 0, A.U0 + WALL, 20, 20) + box(A.U1 - WALL, -20, 0, A.U1 + 9, 20, 20)
    wide -= box(FLANK_NOTCH[0] - WALL, -20, 0, FLANK_NOTCH[1] + WALL, -5.5, 20)
    for x, side in _grooves(2):
        gap = GROOVE / 2 + WALL * hypot(1, LEAN)
        part -= wide & prism(_lane(x + gap, x + PITCH - gap, side, CORE_IN), 0, 20)
        for room, gap, y0 in ((low, SHELF / 2, A.TUNNEL[0] / 2 - 0.2), (up, GROOVE / 2 + CORE_GAP, CORE_IN)):
            part -= room & prism(_lane(x + gap, x + PITCH - gap, side, y0), 0, 20)
    for x, side in _grooves():
        w, y0, y1 = DRAIN
        part -= prism(_lane(x - w / 2, x + w / 2, side, y0, y1), roof - 0.5, high) & box(
            A.U0 + 3, -20, 0, A.U1 - 3, 20, 20
        )
    return part.clean()


# --- body side ------------------------------------------------------------------------------
def _rail(length: float):
    """The slider: a bevelled tube from the front ring, past louvres and snorkel, kicked out at the rear, back to the
    rear ring."""
    line = [(length - 0.5, Y_OUT + 1.0), (RAIL_FRONT, RAIL_Y), (KICK_X[2], RAIL_Y)]
    line += [(KICK_X[1], KICK_Y), (KICK_X[0], KICK_Y), (-0.5, Y_OUT + 1.0)]
    w = RAIL_W / 2
    left, right = [], []
    for i, p in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        n1, n2 = _normal(a, p) if i else _normal(p, b), _normal(p, b) if i < len(line) - 1 else _normal(a, p)
        m = (n1[0] + n2[0], n1[1] + n2[1])
        k = w * 2 / (m[0] ** 2 + m[1] ** 2)
        left.append((p[0] + m[0] * k, p[1] + m[1] * k))
        right.append((p[0] - m[0] * k, p[1] - m[1] * k))
    tube = prism(poly(left + right[::-1]), Z_RAIL, Z_DECK)
    ends = [f for f in tube.faces() if abs(f.normal_at().Z) > 0.99]
    return chamfer([e for f in ends for e in f.edges()], RAIL_BEVEL)


def _normal(a, b):
    d = hypot(b[0] - a[0], b[1] - a[1])
    return (-(b[1] - a[1]) / d, (b[0] - a[0]) / d)


def _leg(x: float, y: float):
    """A leg from the skin down and out to the rail centred at y, 45 degrees all the way. Its upper face meets the
    outer edge of the flat on top of the rail, so the whole width of the flat's first layer lands on it."""
    y_far, y_in = y - RAIL_W / 2 + RAIL_BEVEL, Y_OUT + 0.4
    rise = (y_in - y_far) * CLIMB
    pts = [(y_far, Z_DECK - 1.5), (y_far, Z_DECK), (y_in, Z_DECK + rise), (y_in, Z_DECK + rise - 4.0)]
    pts.append((y_far + 2.5 / CLIMB, Z_DECK - 1.5))
    return prism_x(poly(pts), x - LEG_W / 2, x + LEG_W / 2)


def _lip(spec, z: float) -> float:
    """x of an intake's lip at height z: the mouth leans back, so it looks forward and a little up."""
    return spec[2] - LEAN * (z - Z_DECK)


def _behind(spec, d: float, d0: float | None = None):
    """Everything further than d behind the leaning mouth (and no further than d0)."""
    back = [(-9, 60), (-9, 0)] if d0 is None else [(_lip(spec, 60) - d0, 60), (_lip(spec, 0) - d0, 0)]
    return prism_y(poly([*back, (_lip(spec, 0) - d, 0), (_lip(spec, 60) - d, 60)]), -40, 5)


def _duct(spec):
    """(body, air) of a forward intake. The plan tapers from the skin at its tail to its full depth. The floor falls
    outboard from the skin to the outer wall, which gives the mouth its height where the clean air is; behind the
    mouth it also falls from both ends to a valley, which gives the opening through the skin its height. Either
    slope is 45 degrees, so it prints without support."""
    x0, x_full, x1, depth, z_low, z_foot, e = spec
    far = Y_OUT - depth
    y_w, k = far + WALL, depth / (x_full - x0)
    t = WALL / cos(atan2(k, 1.0))
    x_a, x_b = x0 + (Y_OUT + t - Y_IN) / k, x0 + (Y_OUT + t - y_w) / k
    x_v = (x_a + _lip(spec, z_low) - FRAME) / 2

    def above(z):
        """The room above the floor whose lowest line is at z."""
        ramp = poly([(-40, z + (-40 - y_w) * CLIMB), (2, z + (2 - y_w) * CLIMB), (2, 80), (-40, 80)])
        valley = poly([(x_v, z), (x_v + 40, z + 40 * CLIMB), (x_v - 40, z + 40 * CLIMB)])
        return prism_x(ramp, -5, 75) + prism_y(valley, -40, 2)

    plan = poly([(x0, Y_OUT), (x_full, far), (x1 + 9, far), (x1 + 9, Y_IN), (x0, Y_IN)])
    roof = poly([(5, z_foot), (5, Z1), (far + e, Z1), (far, Z1 - e), (far, z_foot)])
    body = prism(plan, z_foot, Z1) & prism_x(roof, -5, 75) & above(z_low - WALL * hypot(1, CLIMB)) & _behind(spec, 0)
    # the outer wall runs down to the foot
    wall = [(x0, Y_OUT), (x_full, far), (x1 + 9, far), (x1 + 9, y_w), (x_b, y_w), (x_a, Y_IN), (x0, Y_IN)]
    body += prism(poly(wall), z_foot, Z1) & prism_x(roof, -5, 75) & _behind(spec, 0)
    top, b = Z1 - WALL, e * 0.6
    roof = prism_x(poly([(2, 0), (2, top), (y_w + b, top), (y_w, top - b), (y_w, 0)]), -5, 75)
    y_c = Y_OUT - 0.01
    x_c = x0 + (Y_OUT + t - y_c) / k
    outboard = prism(poly([(x_c, y_c), (x_b, y_w), (x1 + 1, y_w), (x1 + 1, y_c)]), 0, 60)
    inboard = prism(poly([(x_a, Y_IN), (x_c, y_c), (x1 + 1, y_c), (x1 + 1, 1), (x_a, 1)]), 0, 60)
    return body, (outboard + (inboard & _behind(spec, FRAME))) & roof & above(z_low)


def _collar():
    """The flange round the snorkel's mouth and the skid ribs on its flank, all at the one lean."""
    depth, z_foot, e = SNORKEL[3], SNORKEL[5], SNORKEL[6]
    far = Y_OUT - depth
    y_c = far - COLLAR
    side = poly([(far + e, z_foot), (far + e, Z1), (far + e - COLLAR, Z1), (y_c, Z1 - e), (y_c, z_foot)])
    out = [prism_x(side, 0, 60) & _behind(SNORKEL, 0, COLLAR_L)]
    z0, z1 = Z_DECK + 0.8, Z1 - e - 0.8
    run = LEAN * (z1 - z0)
    for x in SKID_X:
        rib = poly([(x, z0), (x + SKID_W, z0), (x + SKID_W - run, z1), (x - run, z1)])
        rib = prism_y(rib, far - SKID_H, far + 0.01)
        out.append(chamfer(rib.faces().sort_by(Axis.Y)[0].edges(), SKID_H - 0.1))
    return out


def _side():
    _a, _ang, length = chord()
    part = _skin(length) - _wire_gap(length)
    ducts = [_duct(spec) for spec in (SNORKEL, *LOUVRES)]
    for body, _void in ducts:
        part += body
    for body in (*_collar(), _rail(length), *(_leg(x, y) for x, y in LEGS)):
        part += body
    for _body, void in ducts:
        part -= void
    return _clips(part).clean(), [void for _body, void in ducts]


# --- nose -----------------------------------------------------------------------------------
def _bars():
    """Side view (y, z) of the cage's three bays, as (between the bars, opening in the skin). The two middle bars
    rise from a node on the belt, the outer ones run parallel to them; the skin keeps a 45 degree gusset in the
    lower corner of each outer bay."""
    (z0, z1), w = (BELT[1], Z_TOP), BAR * hypot(1, LEAN)

    def bay(a: float, b: float, side: int):
        """Between two parallel bars, a..b off the node at the belt; the lower edge climbs away from corner b."""
        run, z = LEAN * (z1 - z0), (b - a) * CLIMB / (1 + LEAN * CLIMB)
        whole = [(b, z0), (b + run, z1), (a + run, z1), (a, z0)]
        return tuple(
            poly([(NODE_Y + side * y, z) for y, z in p]) for p in (whole, [*whole[:3], (a + LEAN * z, z0 + z)])
        )

    n, run = NODE_W / 2, LEAN * (z1 - z0)
    middle = poly([(NODE_Y - n, z0), (NODE_Y + n, z0), (NODE_Y + n + run, z1), (NODE_Y - n - run, z1)])
    return [bay(n + w, n + w + BAY_REAR, -1), (middle, middle), bay(n + w, n + w + BAY_FRONT, 1)]


def _outline(z0: float = Z0):
    """Side view of the cage above z0: its rear end is the rearmost bar."""
    (y0, y1), edge = CAGE_Y, NODE_Y - NODE_W / 2 - 2 * BAR * hypot(1, LEAN) - BAY_REAR
    z = BELT[1] + (edge - y0) / LEAN  # where the leaning end meets the upright one
    return poly([(y0, Z1), (y0, z), (edge + LEAN * (BELT[1] - z0), z0), (y1, z0), (y1, Z1)])


def _cage():
    """The skin along the VTX bay and the bars on it, from the belt up; the front ends in a solid post, into which
    the way in for the front nut cuts a flute."""
    truss = _outline(BELT[0])
    for b, _hole in _bars():
        truss -= b
    bars = prism_x(truss, X_SKIN - 0.01, X_SKIN + CAGE)
    part = chamfer(bars.faces().sort_by(Axis.X)[-1].edges(), CAGE_BEVEL)
    part += prism_x(_outline(), N.X_WALL, X_SKIN)
    # the belt's upper face looks up: over the gussets a wedge makes it a slope that grows out of the skin
    z, d = BELT[1], CAGE - CAGE_BEVEL
    wedge = prism_y(poly([(X_SKIN, z - 0.5), (X_SKIN + d, z - 0.5), (X_SKIN + d, z), (X_SKIN, z + d * CLIMB)]), 0, 200)
    for b, hole in _bars():
        part += wedge & prism_x(b, 0, 60)
        part -= prism_x(hole, 0, 60)
    return part


def _bash():
    """The bash plate beside the camera: folded in plan, bevelled along the lines of the cage's belt and upper
    chord, hollow behind. The belt runs on across it, with skid ribs above."""
    c = N.F.standoffs()["standoff_front_right"]
    xf, yf, w, t = c[0] + N.RING_BORE / 2, N.Y_FRONT, N.X_WALL, BASH_T
    x0, y0 = X_SKIN + CAGE - CAGE_BEVEL, CAGE_Y[1] - 0.6
    plan = [(w, y0), (x0, y0), (X_BASH, 99.4), (X_BASH, 115.5), (xf + 2, yf), (xf, yf), (xf, c[1]), (w, c[1])]

    def fold(d):
        x, b = X_BASH - d, BASH_FOLD
        return poly([(10, Z0), (x - b, Z0), (x, BELT[0]), (x, Z_TOP), (x - b, Z1), (10, Z1)])

    part = prism(poly(plan), Z0, Z1) & prism_y(fold(0), 90, 130)
    room_pts = [(w - 1, 96.8), (x0 - t, 96.8), (X_BASH - t, 100.0), (X_BASH - t, 106.6), (w - 1, 103.2)]
    part -= prism(poly(room_pts), Z0 - 1, Z1 + 1) & prism_y(fold(t), 90, 130)
    h, (b0, b1) = BASH_RIB_H, BELT
    belt = [(w, y0), (x0 + h, y0), (X_BASH + h, 99.0), (X_BASH + h, 116.0), (xf + 2 + h, yf), (xf, yf), (xf, c[1])]
    belt = prism(poly([*belt, (w, c[1])]), b0, b1)
    flat = [f for f in belt.faces() if abs(f.normal_at().Z) > 0.99]
    outer = [e for f in flat for e in f.edges() if min(v.X for v in e.vertices()) > xf + 1]
    part += chamfer(outer, h - 0.05) - prism(poly(room_pts), 0, 60)
    ribs = []
    z0, z1 = b1 + 0.8, Z_TOP - 0.4
    run = LEAN * (z1 - z0)
    for y in BASH_RIBS:
        ribs.append(poly([(y, z0), (y + BASH_RIB_W, z0), (y + BASH_RIB_W - run, z1), (y - run, z1)]))
    for r in ribs:
        rib = prism_x(r, X_BASH - 0.01, X_BASH + h)
        part += chamfer(rib.faces().sort_by(Axis.X)[-1].edges(), h - 0.1)
    return part


def _nose():
    c = N.F.standoffs()["standoff_front_right"]
    part = _cage() + _bash()
    for cut in N._front_edge():
        part -= prism_x(cut, c[0] + N.RING_BORE / 2 - 1, 60)
    return N.mount_nose(part, "nose_panel")


def _vent_area(part) -> float:
    """Open area of the cage's skin over the VTX bay, measured on the finished part in a 0.2 mm slice of the wall:
    only what is free inside the panel's own outline counts, not the air behind its leaning rear edge."""
    x, t = N.X_WALL + 1.0, 0.2
    probe = prism_x(_outline(), x, x + t)
    return (probe.volume - overlap(part, probe)) / t


def _through(part, voids) -> float:
    """Open area through the skin (mm2), measured on the finished right-hand part in a 0.2 mm slice."""
    _a, _ang, length = chord()
    sheet = box(0, Y_OUT + 0.6, Z0, length, Y_OUT + 0.8, Z1)
    return sum((p.volume - overlap(part, _place(p))) / 0.2 for p in (void & sheet for void in voids))


def _mouths(part, step: float = 0.2) -> list[tuple[float, float]]:
    """(open, unshadowed) area of each mouth seen from straight ahead (mm2), rear to front. Rays run forward along
    the chord from a grid just inside each lip and are tested against the finished part: a ray that starts in rubber
    is not open, a ray that meets anything ahead is in the shadow of what stands there."""
    (ax, ay), ang, _length = chord()
    v, t = mesh(part.translate((-ax, -ay, 0)).rotate(Axis.Z, -ang), 0.05, 0.2)
    a, e1, e2 = v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]
    det = e1[:, 1] * e2[:, 2] - e1[:, 2] * e2[:, 1]
    k = np.abs(det) > 1e-9  # the faces that run along the rays cannot stop them
    a, e1, e2, det = a[k], e1[k], e2[k], det[k]
    out = []
    for spec in (SNORKEL, *LOUVRES):
        y_w, z_low = Y_OUT - spec[3] + WALL, spec[4]
        ys, zs = np.meshgrid(np.arange(y_w + step / 2, Y_OUT, step), np.arange(z_low + step / 2, Z1, step))
        k = zs > z_low + (ys - y_w) * CLIMB
        y, z = ys[k][:, None], zs[k][:, None]
        dy, dz = y - a[:, 1], z - a[:, 2]
        p, q = (dy * e2[:, 2] - dz * e2[:, 1]) / det, (dz * e1[:, 1] - dy * e1[:, 2]) / det
        x = a[:, 0] + p * e1[:, 0] + q * e2[:, 0]
        hits = ((p >= 0) & (q >= 0) & (p + q <= 1) & (x > _lip(spec, z) - 0.1)).sum(axis=1)
        out.append((float((hits % 2 == 0).sum() * step**2), float((hits == 0).sum() * step**2)))
    return out


def build() -> list[Accessory]:
    mid, half, slack = A.half_widths()
    local = _arm(half)
    arms = A.place_cover(local, mid)
    rise = local.bounding_box().max.Z
    out = [
        Accessory(
            "arm_crawler",
            "Arm cover, tyre tread",
            arms["front_right"],
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(arms[q] for q in A.QUADS[1:]),
            in_assembly=False,
            checks=[
                ("follows the traced arm", slack < 1.0, f"at most {slack:.2f} mm of extra play on the narrower side"),
                A.one_print(local, mid),
                ("stays under the props", rise < 14.0, f"tread top {rise:.1f} mm above the arm's lower face"),
            ],
            # the hooks, 1.4 mm cantilevers; the floors of the grooves, bridges 1.4 mm wide of about 6 mm2 each
            ceilings=6 * A.HOOK * A.HOOK_LEN + GROOVES * 6.5,
            color="tpu",
            notes="Lay the motor wires on the arm, then press it down from above until the hooks snap under. "
            "It replaces the wire clip. Print it on its tread.",
        )
    ]
    side, voids = _side()
    mouths, through = _mouths(side), _through(side, voids)
    mouth, free = (sum(m[k] for m in mouths) for k in (0, 1))
    wires = overlap(side, _place(_wire_gap(chord()[2])))
    own = [
        ("intake area", mouth >= INTAKE_MIN, f"{mouth:.0f} mm2 of open mouth in a snorkel and {len(LOUVRES)} louvres"),
        (
            "every mouth reaches past the one ahead",
            free >= FREE_MIN and min(f for _m, f in mouths) >= FREE_EACH,
            f"{free:.0f} mm2 see clear air straight ahead: {', '.join(f'{f:.0f}' for _m, f in mouths)}, rear to front",
        ),
        ("the air gets through the skin", through >= mouth, f"{through:.0f} mm2 of openings inboard"),
        ("the motor-wire gap stays open", wires < 1e-3, f"{wires:.3f} mm3 in the gap"),
    ]
    for name, part in (("right", side), ("left", mirror_x(side))):
        out.append(
            Accessory(
                f"side_crawler_{name}",
                f"Body side with rock slider and snorkel, {name}",
                part,
                bed=(0, 0, 1),
                in_assembly=False,
                checks=list(own),
                # the flat on top of the slider, 1.2 mm wide: five bridges of 9 to 15 mm2, about 13 mm long at most,
                # between its legs, the snorkel's wall and the two rings
                ceilings=60.0,
                color="sand",
                notes="Swap for the vented panel, mouths towards the camera. Left and right are different prints. "
                "Lead the motor wires out under the slider.",
            )
        )
    nose = _nose()
    vents = _vent_area(nose)
    own = N.nose_checks(nose, "nose_panel")
    own.append(("open over the VTX", vents >= VENT_MIN, f"{vents:.0f} mm2"))
    for name, part in (("right", nose), ("left", mirror_x(nose))):
        out.append(
            Accessory(
                f"nose_crawler_{name}",
                f"Nose exo-cage with bash plate, {name}",
                part,
                bed=(0, 0, 1),
                in_assembly=False,
                checks=list(own),
                ceilings=5.0,  # the 0.6 mm wide bottom of the middle bay, hairline flats on belt and skid ribs
                color="sand",
                joints=N.nose_joints(f"nose_crawler_{name}", "nose_panel"),
                notes="Snap it round the camera mount's sleeve from outside, then bolt both tabs up under the top "
                "plate. Fits only with the printed camera mount in place.",
            )
        )
    return out
