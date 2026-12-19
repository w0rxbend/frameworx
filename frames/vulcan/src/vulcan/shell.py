"""Sculpted 3D case, tail, arm fairings, motor pods, landing skis, and flank gill strakes for Vulcan 7"
(Industrial Cyber-Mech), with the features that fasten them: lugs, bosses, ears, pilots and counterbores.
The screws that use those features are declared in fastening.py; every position they share lives in params.py."""

from functools import lru_cache

from build123d import (
    Axis,
    Compound,
    Kind,
    Part,
    Plane,
    Polygon,
    Pos,
    RegularPolygon,
    Solid,
    Vector,
    Wire,
    extrude,
    offset,
    revolve,
)

from vulcan import gear as G
from vulcan import geometry as GEO
from vulcan import params as P
from vulcan.hardware import NUT_CORNERS, SIZES, rod

M3, M2 = SIZES["M3"], SIZES["M2"]
UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)


def _sec_wire(y: float, half_pts: list[tuple[float, float]]) -> Wire:
    pts = [Vector(x, y, z) for x, z in half_pts]
    pts += [Vector(-x, y, z) for x, z in reversed(half_pts[:-1])]
    return Wire.make_polygon(pts, close=True)


def _section_half(bw: float, z0: float, z1: float, top_frac: float) -> list[tuple[float, float]]:
    h = max(z1 - z0, 2.0)
    return [
        (bw * 0.99, z0),
        (bw * 1.03, z0 + 0.25 * h),
        (bw * 1.03, z0 + 0.62 * h),
        (max(bw * top_frac, 0.8), z1),
        (0.0, z1),
    ]


TOP_STATIONS = [
    (-88.2, 12.0, P.Z_SPLIT + 16.0, 0.58),
    (-83.0, 19.5, P.Z_SPLIT + 26.0, 0.68),
    (-74.0, 22.8, P.Z_TOP - 1.0, 0.80),
    (-62.0, 23.6, P.Z_TOP, 0.88),
    (-46.0, 27.2, P.Z_TOP, 0.86),
    (-34.0, 36.2, P.Z_TOP, 0.78),
    (34.0, 36.2, P.Z_TOP, 0.78),
    (48.0, 31.2, P.Z_TOP, 0.76),
    (60.0, 27.2, P.Z_TOP - 2.5, 0.70),
    (71.0, 21.0, P.Z_TOP - 9.0, 0.62),
    (78.2, 11.5, P.Z_SPLIT + 16.0, 0.54),
]

BELLY_STATIONS = [
    (-88.0, 11.5, 0.5),
    (-81.0, 20.5, P.Z_BELLY),
    (-64.0, 26.0, P.Z_BELLY),
    (-35.0, 36.0, P.Z_BELLY),
    (35.0, 36.0, P.Z_BELLY),
    (56.0, 27.5, P.Z_BELLY),
    (71.0, 20.0, P.Z_BELLY),
    (78.0, 11.0, 0.5),
]

# The waist's vertical flank (y = -34..34, z = 14.88..28.75): where the magma-orange gill strakes bolt on.
SIDE_WALL_X = 1.03 * 36.2
SIDE_INNER_X = 1.03 * (36.2 - P.WALL)
SIDE_OUT_X = 43.2
SIDE_PILOT = 4.6


def _loft_from_stations(stations, z_base: float, inset: float = 0.0, z_drop: float = 0.0) -> Part:
    wires = []
    for y, bw, zt, tf in stations:
        b = max(bw - inset, 2.0)
        z_hi = max(zt - z_drop, z_base + 2.0)
        wires.append(_sec_wire(y, _section_half(b, z_base, z_hi, tf)))
    return Solid.loft(wires, ruled=True)


@lru_cache
def carbon_room() -> Part:
    parts = [
        GEO.prism(offset(GEO.body_outline(), P.GAP, kind=Kind.ARC), P.Z_BOTTOM - P.GAP, P.Z_ARM + P.GAP),
        GEO.prism(offset(GEO.clamp_outline(), P.GAP, kind=Kind.ARC), P.Z_CLAMP - P.GAP, P.Z_FLOOR + P.GAP),
        GEO.prism(offset(GEO.deck_outline(), P.GAP, kind=Kind.ARC), P.Z_DECK - P.GAP, P.Z_TOP + 12.0),
    ]
    for q in P.QUADS:
        parts.append(GEO.prism(offset(GEO.arm(q).face, P.GAP, kind=Kind.ARC), P.Z_ARM - P.GAP, P.Z_CLAMP + P.GAP))
    for x, y in P.STACK_STANDOFFS:
        parts.append(GEO.cyl(x, y, P.Z_FLOOR - 0.5, P.Z_DECK + 0.5, P.STANDOFF_D + 2 * P.GAP))
    for x, y in P.REAR_STANDOFFS:
        parts.append(GEO.cyl(x, y, P.Z_ARM - 0.5, P.Z_DECK + 0.5, P.STANDOFF_D + 2 * P.GAP))
    return Compound(children=parts)


def _belly_outer(inset: float = 0.0) -> Part:
    wires = []
    z_top = P.Z_SPLIT - P.GAP
    for y, bw, zb in BELLY_STATIONS:
        b = max(bw - inset, 2.0)
        z_lo = zb + inset
        z_ch = min(z_lo + 3.0, z_top - 1.2)
        x_lo = max(b - 3.0, 1.0)
        half = [(b, z_top), (b, z_ch), (x_lo, z_lo), (0.0, z_lo)]
        pts = [Vector(x, y, z) for x, z in half] + [Vector(-x, y, z) for x, z in reversed(half[:-1])]
        wires.append(Wire.make_polygon(pts, close=True))
    return Solid.loft(wires, ruled=True)


# ---- fastening features ----------------------------------------------------------------------------------------


def lug(xy, z0: float, z1: float, d: float = P.LUG_D, reach: float = 7.0) -> Part:
    """A lug standing outside a hull wall: a round boss, and a web running back towards the centreline that
    the wall swallows. Add it to the outer solid before the cavity is cut."""
    x, y = xy
    sx = 1 if x > 0 else -1
    web = GEO.box(min(x, x - sx * reach), y - d / 2, z0, max(x, x - sx * reach), y + d / 2, z1)
    return GEO.cyl(x, y, z0, z1, d) + web


PIVOT_PORT = 5.0  # a hole in each flank, on the camera's pivot axis: its screws go in and out through the hull
WIRE_PORT = (9.0, 5.0)  # width and height of a motor-wire port in the hull's wall


@lru_cache
def fuselage_top() -> Part:
    """The upper faceted cyber-mech shell. It is lowered over the finished frame, rests on the four
    clamp-plate ears, and is pulled down onto them by six M3 screws that come up through the belly's lugs
    into heat-set inserts in its own lugs. Four M2 holes in the vertical flank walls take the magma-orange
    gill strakes' screws from inside on the bench. The camera goes in afterwards, through the nose window,
    and its two pivot screws through the ports in the flanks."""
    outer = _loft_from_stations(TOP_STATIONS, P.Z_SPLIT)
    for xy in P.HULL_LUGS:
        outer = outer + lug(xy, P.Z_SPLIT, P.Z_SPLIT + P.LUG_H)
    inner_st = [(y, bw, zt, tf) for y, bw, zt, tf in TOP_STATIONS if -84.0 <= y <= 74.0]
    inner_st = [(-84.5, 16.0, P.Z_SPLIT + 22.0, 0.60), *inner_st, (74.5, 15.5, P.Z_SPLIT + 21.0, 0.58)]
    cavity = _loft_from_stations(inner_st, P.Z_SPLIT - 1.0, inset=P.WALL, z_drop=P.WALL)
    stack_bay = GEO.box(-24.2, -24.0, P.Z_SPLIT - 1.0, 24.2, 40.0, P.Z_DECK - 0.4)
    tail_bay = GEO.box(-16.0, -78.0, P.Z_SPLIT - 1.0, 16.0, -22.0, P.Z_DECK - 0.4)
    nose_bay = GEO.box(-14.5, 38.0, P.Z_SPLIT - 1.0, 14.5, 64.0, P.Z_DECK - 0.4)
    deck_cut = GEO.prism(offset(GEO.deck_outline(), P.GAP, kind=Kind.ARC), P.Z_DECK - 0.4, P.Z_TOP + 6.0)
    walls = outer - cavity
    # it goes on from above: nothing of it may tuck under the clamp plate
    under = GEO.prism(offset(GEO.clamp_outline(), P.GAP, kind=Kind.ARC), P.Z_SPLIT - 1.0, P.Z_FLOOR + P.GAP)
    cuts = [stack_bay, tail_bay, nose_bay, deck_cut, G.eye(), under, carbon_room()]
    for y in (-14.0, -7.0, 0.0, 7.0, 14.0):
        cuts.append(Pos(0, y, P.Z_FLOOR + 13.5) * GEO.box(-46.0, -1.3, -3.5, 46.0, 1.3, 3.5))
    for y in (-50.0, -56.0, -62.0, -68.0):
        cuts.append(GEO.box(-10.0, y - 1.4, P.Z_DECK - 3.0, 10.0, y + 1.4, P.Z_TOP + 4.0))
    out = walls - Compound(children=cuts)
    # the saddles: where the walls cross the clamp plate's ears they sit on the carbon, with no gap
    out = out + (walls & GEO.prism(GEO.ears(), P.Z_FLOOR, P.Z_FLOOR + P.GAP + 0.05))
    bores = []
    for q in P.QUADS:  # a port over each clamp ear: the motor's wires come in here from the fairing's tunnel
        port = GEO.slot(P.on_arm(q, P.U_HULL - 20.0), P.on_arm(q, P.U_CLAMP - 4.0), WIRE_PORT[0])
        bores.append(GEO.prism(port, P.Z_FLOOR, P.Z_FLOOR + WIRE_PORT[1]))
    for x, y in P.HULL_LUGS:  # heat-set inserts, pressed in from the split
        bores.append(GEO.cyl(x, y, P.Z_SPLIT - 0.1, P.Z_SPLIT + M3.insert[1] + 1.2, M3.insert[0]))
    bores.append(rod((-45.0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]), (1.0, 0.0, 0.0), 0.0, 90.0, PIVOT_PORT))
    for sx in (1, -1):  # the gill strakes' M2 screws go out through the vertical flank wall from inside
        for y in P.SIDE_SCREWS_Y:
            bores.append(rod((sx * (SIDE_INNER_X - 1.0), y, P.SIDE_SCREW_Z), (sx * 1.0, 0.0, 0.0), 0.0, 4.0, M2.clear))
    return out - Compound(children=bores)


@lru_cache
def belly_tub() -> Part:
    """The lower shell: it goes on from below, bears on the underside of the bottom plate's ears, and carries
    the heads of the six hull screws in counterbored lugs."""
    outer = _belly_outer(0.0)
    z_top = P.Z_SPLIT - P.GAP
    for xy in P.HULL_LUGS:
        outer = outer + lug(xy, P.Z_BELLY, z_top)
    inner = _belly_outer(P.WALL)
    # the window: wide and long enough to reach every screw head under the bottom plate with the belly on
    win = GEO.box(-19.0, -80.0, P.Z_BELLY - 2.0, 19.0, 60.0, P.Z_SPLIT + 0.2)
    walls = outer - inner
    # it goes on from below: nothing of it may stand over the bottom plate
    over = GEO.prism(offset(GEO.body_outline(), P.GAP, kind=Kind.ARC), P.Z_BOTTOM - P.GAP, P.Z_SPLIT)
    out = walls - Compound(children=[win, over, carbon_room()])
    out = out + (walls & GEO.prism(GEO.ears(), P.Z_BOTTOM - P.GAP - 0.05, P.Z_BOTTOM))
    bores = []
    for x, y in P.HULL_LUGS:
        bores.append(GEO.cyl(x, y, P.Z_BELLY - 1.0, z_top + 1.0, M3.clear))
        bores.append(GEO.cyl(x, y, P.Z_BELLY - 1.0, P.Z_BELLY + P.LUG_CBORE, M3.heads["socket"][0] + 0.7))
    return out - Compound(children=bores)


TAIL_LUG_H = 3.0


@lru_cache
def tail_unit() -> Part:
    """Angular cyber-mech rear reactor cowl with GPS bay & twin antenna pylons. Two lugs sit on the deck
    over the rear standoffs: the rear deck screws go through them."""
    z0 = P.Z_TOP  # it sits on the deck and on the hull's roof
    gx, gy, _gz = G.GPS
    x, y, z = G.GPS_POS
    base = Solid.loft(
        [
            Wire.make_polygon(
                [Vector(-15.5, -52.8, z0), Vector(15.5, -52.8, z0), Vector(15.5, -84.0, z0), Vector(-15.5, -84.0, z0)],
                close=True,
            ),
            Wire.make_polygon(
                [
                    Vector(-15.2, -53.0, z + 7.0),
                    Vector(15.2, -53.0, z + 7.0),
                    Vector(15.2, -83.8, z + 7.0),
                    Vector(-15.2, -83.8, z + 7.0),
                ],
                close=True,
            ),
        ],
        ruled=True,
    )
    turret = GEO.box(-7.0, -84.0, z + 2.0, 7.0, -75.0, P.SMA_POS[2] + 5.5)
    part = base + turret
    for sx in (1, -1):
        x0, x1 = sorted((sx * 11.2, sx * 15.2))
        part = part + GEO.box(x0, -84.0, z0 + 4.0, x1, -76.0, P.SMA_POS[2] + 8.0)
    cuts = [
        GEO.box(x - gx / 2 - 0.3, y - gy / 2 - 0.3, z, x + gx / 2 + 0.3, y + gy / 2 + 0.3, z + 20.0),
        G.along(P.SMA_POS, P.sma_dir(), -14.0, 12.0, 6.6),
    ]
    for sx, sy in P.REAR_STANDOFFS:
        part = part + GEO.cyl(sx, sy, P.Z_TOP, P.Z_TOP + TAIL_LUG_H, 8.4)
        part = part + GEO.box(min(sx, 0.9 * sx), sy - 4.2, P.Z_TOP, max(sx, 0.9 * sx), sy + 4.2, P.Z_TOP + TAIL_LUG_H)
        cuts.append(GEO.cyl(sx, sy, P.Z_TOP - 1.0, P.Z_TOP + TAIL_LUG_H + 0.1, M3.clear))
        cuts.append(GEO.cyl(sx, sy, P.Z_TOP + TAIL_LUG_H, z + 30.0, M3.heads["button"][0] + 1.3))  # head and driver
    return part - Compound(children=cuts)


FAIRING_WALL = 2.4
FAIRING_RISE = 6.3  # roof above the arm's top face
TUNNEL_H = 4.2  # the wire tunnel under the roof
SHOULDER = 1.6  # each side of the tunnel, the fairing sits on the arm's top face
POD_WALL = 2.4
THROAT = 12.0  # width of the tunnel's mouth at the hull end: its cheeks are the stop against the clamp ear


def fairing_span(quad: str) -> tuple[float, float]:
    """From just off the clamp ear's tip to where the taper ends at the motor pad."""
    return P.U_CLAMP + 0.3, P.arm_len(quad) - P.U_PAD


def pin_seat(quad: str) -> tuple[tuple, tuple, float]:
    """The cross pin under the arm: its seat (under the head, on the fairing's ear), its axis and its grip."""
    dx, dy = P.arm_dir(quad)
    half = P.arm_width(P.PIN_U) / 2 + P.GAP + FAIRING_WALL
    x, y = P.on_arm(quad, P.PIN_U, -half)
    return (x, y, P.PIN_Z), (-dy, dx, 0.0), P.PIN_LEN - M3.insert[1]


@lru_cache
def arm_fairing(quad: str) -> Part:
    """Armored arm shield with a wire tunnel. It drops over the arm and sits on its top face; the clamp ear
    stops it inboard and the motor collar outboard; one M3 pin under the arm, from an ear on one side into a
    heat-set insert in a boss on the other, keeps it down. Printed roof down, so nothing bridges."""
    u0, u1 = fairing_span(quad)
    z_lo = P.Z_ARM + 0.4
    z_hi = P.Z_CLAMP + FAIRING_RISE

    def _w(u: float, z1: float, top_f: float = 0.78) -> Wire:
        hw = P.arm_width(u) / 2 + P.GAP + FAIRING_WALL
        zm = z_lo + 0.70 * (z1 - z_lo)
        pts = [(hw, z_lo), (hw, zm), (hw * top_f, z1), (-hw * top_f, z1), (-hw, zm), (-hw, z_lo)]
        return Wire.make_polygon([Vector(*P.on_arm(quad, u, v), z) for v, z in pts], close=True)

    out = Solid.loft([_w(u0, z_hi), _w(u1, z_hi)], ruled=True)
    # the pin's ears: a plain one for the head, a boss for the insert, both running the full height
    half = P.arm_width(P.PIN_U) / 2 + P.GAP
    boss = P.PIN_LEN - FAIRING_WALL - 2 * half
    z_roof = z_hi
    zb, zm = P.PIN_Z - 3.8, z_lo + 0.70 * (z_roof - z_lo)
    dx, dy = P.arm_dir(quad)
    plane = Plane(origin=(*P.on_arm(quad, P.PIN_U - 4.5), 0.0), x_dir=(-dy, dx, 0.0), z_dir=(dx, dy, 0.0))
    far = [(half, zb), (half + boss, zb), (half + boss, zm), (half + 1.4, z_roof), (half, z_roof)]
    near = [(-half, zb), (-half, z_lo + 1.0), (-half - FAIRING_WALL, z_lo + 1.0), (-half - FAIRING_WALL, zb)]
    out = out + extrude(plane * Polygon(*far, align=None), amount=9.0)
    out = out + extrude(plane * Polygon(*near, align=None), amount=9.0)
    at, axis, _grip = pin_seat(quad)
    cuts = [
        GEO.prism(GEO.arm_strip(quad, u0 - 2.0, u1 + 2.0, grow=P.GAP), zb - 1.0, P.Z_CLAMP),  # the arm itself
        GEO.prism(GEO.arm_strip(quad, u0 - 2.0, u1 + 2.0, grow=-SHOULDER), P.Z_CLAMP - 0.05, P.Z_CLAMP + TUNNEL_H),
        rod(at, axis, -8.0, 0.0, M3.heads["button"][0] + 1.5),  # a flat spot-face under the head
        rod(at, axis, -1.0, FAIRING_WALL + 0.5, M3.clear),
        rod(at, axis, P.PIN_LEN - boss - 0.3, P.PIN_LEN + 1.0, M3.insert[0]),
        # its outboard end hugs the motor collar
        GEO.cyl(*P.MOTORS[quad], zb - 1.0, z_hi + 1.0, 2 * (P.PAD_D / 2 + P.GAP + POD_WALL + 0.3)),
    ]
    out = out - Compound(children=cuts)
    # the throat: two cheeks that narrow the tunnel's mouth and face the flat tip of the clamp ear
    for side in (1, -1):
        v0, v1 = side * THROAT / 2, side * (P.arm_width(u0) / 2 - SHOULDER + 0.1)
        cheek = GEO.poly([P.on_arm(quad, u, v) for u, v in ((u0, v0), (u0 + 2.0, v0), (u0 + 2.0, v1), (u0, v1))])
        out = out + GEO.prism(cheek, P.Z_CLAMP, P.Z_CLAMP + TUNNEL_H + 0.1)
    return out


def pod_ears(quad: str) -> list[tuple[float, float]]:
    """Either side of the motor pad, across the arm: where the collar and the ski are bolted to each other."""
    u_m = P.arm_len(quad)
    return [P.on_arm(quad, u_m, s * P.POD_EAR) for s in (1, -1)]


def _ear(quad: str, xy, z0: float, z1: float, r_from: float) -> Part:
    """A round ear with a web back to the ring it hangs on, starting `r_from` from the motor's axis."""
    mx, my = P.MOTORS[quad]
    plane = Plane(origin=(mx, my, z0), x_dir=(xy[0] - mx, xy[1] - my, 0.0), z_dir=UP)
    web = Polygon((r_from, -3.4), (P.POD_EAR, -3.4), (P.POD_EAR, 3.4), (r_from, 3.4), align=None)
    return GEO.cyl(*xy, z0, z1, P.POD_EAR_D) + extrude(plane * web, amount=z1 - z0)


POD_TOP = 3.0  # the collar's height above the arm's top face


@lru_cache
def motor_pod(quad: str) -> Part:
    """Low-profile magma-orange TPU bumper collar round the 38 mm motor pad, lipped over its top edge. Two
    ears across the arm are bolted to the ski's ears below: collar and ski clamp the pad between them."""
    mx, my = P.MOTORS[quad]
    r_pad = P.PAD_D / 2 + P.GAP
    r_out = r_pad + POD_WALL
    r_in = P.MOTOR_D / 2 + 0.9
    z0 = P.Z_ARM
    z_top = P.Z_CLAMP + POD_TOP
    prof = [
        (r_pad, z0),
        (r_out, z0),
        (r_out, z_top - 1.2),
        (r_out - 1.2, z_top),
        (r_in, z_top),
        (r_in, P.Z_CLAMP + P.GAP),
        (r_pad, P.Z_CLAMP + P.GAP),
    ]
    cup = Pos(mx, my, 0) * revolve(Plane.XZ * Polygon(*prof, align=None), Axis.Z)
    for xy in pod_ears(quad):  # the webs start inside the ring's wall: nothing to trim back off the pad
        cup = cup + _ear(quad, xy, z0, z0 + P.POD_EAR_H, r_pad + POD_WALL / 2)
    u_m = P.arm_len(quad)
    cuts = [
        GEO.prism(GEO.arm_strip(quad, u_m - 30.0, u_m - 8.0, grow=P.GAP + 0.4), z0 - 1.0, z_top + 1.0),
        carbon_room(),
    ]
    cuts += [GEO.cyl(*xy, z0 - 1.0, z0 + P.POD_EAR_H + 1.0, M3.clear) for xy in pod_ears(quad)]
    return cup - Compound(children=cuts)


@lru_cache
def landing_leg(quad: str) -> Part:
    """Thin-walled hollow faceted TPU landing ski pod under the motor, aligned across the arm so all four
    corners share one identical print turned about Z.

    Its top flange sits under the motor pad and carries four blind pockets for the motor's M3 screw heads
    (both the 16 x 16 and the 19 x 19 pattern). Two ears across the arm take the M3 bolts from the collar
    above; a hexagonal pocket under each ear holds the nyloc nut. Printed flange down."""
    mx, my = P.MOTORS[quad]
    u_m = P.arm_len(quad)
    z0 = P.Z_GROUND
    z1 = P.Z_ARM - P.GAP
    zf = z1 - 4.4  # underside of the flange: clears the 3 mm screw heads plus gap with 1 mm roof

    def _oct(hu: float, hv: float, cu: float, cv: float, z: float) -> Wire:
        pts = [
            (hu, hv - cv),
            (hu - cu, hv),
            (-(hu - cu), hv),
            (-hu, hv - cv),
            (-hu, -(hv - cv)),
            (-(hu - cu), -hv),
            (hu - cu, -hv),
            (hu, -(hv - cv)),
        ]
        return Wire.make_polygon([Vector(*P.on_arm(quad, u_m + du, dv), z) for du, dv in pts], close=True)

    flange = Pos(mx, my, 0) * revolve(
        Plane.XZ * Polygon((10.0, z1), (17.6, z1), (17.6, zf), (10.0, zf), align=None), Axis.Z
    )
    outer = Solid.loft(
        [
            _oct(13.2, 15.8, 5.8, 5.8, zf),
            _oct(7.2, 15.0, 2.2, 2.2, z0 + 4.0),
            _oct(7.2, 12.2, 2.0, 2.0, z0),
        ],
        ruled=True,
    )
    inner = Solid.loft(
        [
            _oct(11.0, 13.6, 5.0, 5.0, zf + 0.05),
            _oct(5.0, 12.8, 1.6, 1.6, z0 + 4.0),
            _oct(5.0, 9.8, 1.4, 1.4, z0 - 0.5),
        ],
        ruled=True,
    )
    leg = flange + outer
    cuts = [inner, G.screw_heads(quad, grow=P.GAP, top=P.Z_ARM + 1.0), carbon_room()]
    for xy in pod_ears(quad):
        leg = leg + _ear(quad, xy, z1 - P.POD_EAR_H, z1, 14.2)
        cuts.append(GEO.cyl(*xy, z1 - P.POD_EAR_H - 1.0, z1 + 1.0, M3.clear))
        hexagon = Pos(*xy, z1 - P.POD_EAR_H - 1.0) * RegularPolygon(M3.nut[0] / 2 * NUT_CORNERS + 0.15, 6)
        cuts.append(extrude(hexagon, amount=P.NUT_POCKET + 1.0))
    return leg - Compound(children=cuts)


@lru_cache
def side_accent(right: bool = True) -> Part:
    """Signature magma-orange faceted gill strake bolted flush along the hull's vertical flank waist.
    Fore-aft symmetric so the left side is the same print rotated 180 deg about Z; two M2 screws driven from
    inside the top shell on the bench self-tap into its pilots."""
    sx = 1 if right else -1
    ya, yb = P.SIDE_Y
    pts = [(SIDE_WALL_X, ya), (SIDE_OUT_X, ya + 5.0), (SIDE_OUT_X, yb - 5.0), (SIDE_WALL_X, yb)]
    face = GEO.poly([(sx * x, y) for x, y in pts])
    part = GEO.prism(face, P.SIDE_Z[0], P.SIDE_Z[1])
    cuts = []
    for y in (-10.5, -3.5, 3.5, 10.5):
        cuts.append(Pos(sx * SIDE_OUT_X, y, P.SIDE_SCREW_Z) * GEO.box(-1.2, -1.1, -4.0, 1.2, 1.1, 4.0))
    for y in P.SIDE_SCREWS_Y:
        cuts.append(rod((sx * SIDE_WALL_X, y, P.SIDE_SCREW_Z), (sx * 1.0, 0.0, 0.0), -0.5, SIDE_PILOT, M2.pilot[0]))
    return part - Compound(children=cuts)
