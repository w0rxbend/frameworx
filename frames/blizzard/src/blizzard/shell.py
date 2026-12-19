"""Sculpted aerospace orbiter case, dorsal fin, arm fairings, motor pods, and landing skids for Blizzard 7",
with the features that fasten them: lugs, bosses, ears, pilots and counterbores. The screws that use those
features are declared in fastening.py; every position they share lives in params.py."""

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

from blizzard import gear as G
from blizzard import geometry as GEO
from blizzard import params as P
from blizzard.hardware import NUT_CORNERS, SIZES, rod

M3, M2 = SIZES["M3"], SIZES["M2"]
UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)


def _sec_wire(y: float, half_pts: list[tuple[float, float]]) -> Wire:
    """Closed symmetric XZ wire at station y from right-half points (bottom-to-top, ending at x=0)."""
    pts = [Vector(x, y, z) for x, z in half_pts]
    pts += [Vector(-x, y, z) for x, z in reversed(half_pts[:-1])]
    return Wire.make_polygon(pts, close=True)


def _orbiter_half(bw: float, z0: float, z1: float, top_frac: float = 0.66) -> list[tuple[float, float]]:
    """Chamfered spacecraft cross-section: vertical waist skirt, drafted lower flank, shoulder bevel, flat crown."""
    h = max(z1 - z0, 2.0)
    z_sk = z0 + min(4.5, 0.22 * h)
    z_sh = z0 + 0.66 * h
    x_sh = max(bw * 0.88, 1.5)
    x_top = max(bw * top_frac, 0.8)
    return [
        (bw, z0),
        (bw, z_sk),
        (x_sh, z_sh),
        (x_top, z1),
        (0.0, z1),
    ]


# Stations for the orbiter upper fuselage: (y, half_width, z_top, top_frac)
# Widest amidships (36.5 mm half-width clears 34 mm plates + gap + wall), tapering cleanly to nose & tail.
TOP_STATIONS = [
    (-88.2, 12.0, P.Z_SPLIT + 15.0, 0.55),
    (-83.0, 19.5, P.Z_SPLIT + 26.0, 0.65),
    (-74.0, 23.0, P.Z_TOP - 1.0, 0.78),
    (-62.0, 24.2, P.Z_TOP, 0.88),
    (-46.0, 27.5, P.Z_TOP, 0.86),
    (-34.0, 36.5, P.Z_TOP, 0.78),
    (34.0, 36.5, P.Z_TOP, 0.78),
    (48.0, 31.5, P.Z_TOP, 0.75),
    (60.0, 27.5, P.Z_TOP - 3.0, 0.68),
    (71.0, 21.0, P.Z_TOP - 9.5, 0.60),
    (78.2, 11.5, P.Z_SPLIT + 15.0, 0.52),
]

# Stations for the obsidian thermal belly tub: (y, half_width, z_bottom)
BELLY_STATIONS = [
    (-88.0, 11.5, 0.5),
    (-81.0, 20.5, P.Z_BELLY),
    (-64.0, 26.5, P.Z_BELLY),
    (-35.0, 36.3, P.Z_BELLY),
    (35.0, 36.3, P.Z_BELLY),
    (56.0, 28.0, P.Z_BELLY),
    (71.0, 20.0, P.Z_BELLY),
    (78.0, 11.0, 0.5),
]


def _loft_from_stations(stations, z_base: float, inset: float = 0.0, z_drop: float = 0.0) -> Part:
    wires = []
    for y, bw, zt, tf in stations:
        b = max(bw - inset, 2.0)
        z_hi = max(zt - z_drop, z_base + 2.0)
        wires.append(_sec_wire(y, _orbiter_half(b, z_base, z_hi, tf)))
    return Solid.loft(wires, ruled=True)


@lru_cache
def carbon_room() -> Part:
    """Every carbon plate & standoff enlarged by GAP so no printed case intersects carbon."""
    parts = [
        GEO.prism(offset(GEO.body_outline(), P.GAP, kind=Kind.ARC), P.Z_BOTTOM - P.GAP, P.Z_ARM + P.GAP),
        GEO.prism(offset(GEO.clamp_outline(), P.GAP, kind=Kind.ARC), P.Z_CLAMP - P.GAP, P.Z_FLOOR + P.GAP),
        GEO.prism(offset(GEO.deck_outline(), P.GAP, kind=Kind.ARC), P.Z_DECK - P.GAP, P.Z_TOP + 12.0),
    ]
    for q in P.QUADS:
        arm_face = GEO.arm(q).face
        parts.append(GEO.prism(offset(arm_face, P.GAP, kind=Kind.ARC), P.Z_ARM - P.GAP, P.Z_CLAMP + P.GAP))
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
        z_ch = min(z_lo + 3.2, z_top - 1.5)
        x_lo = max(b - 3.2, 1.0)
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
    """Arctic-white faceted aerospace orbiter upper shell, lowered over the finished frame, resting on the four
    clamp-plate ears and pulled down onto them by six M3 screws through the belly's lugs into heat-set inserts.
    The two vermilion thermal stripes screw into its waist flanks from inside on the bench."""
    outer = _loft_from_stations(TOP_STATIONS, P.Z_SPLIT)
    for xy in P.HULL_LUGS:
        outer = outer + lug(xy, P.Z_SPLIT, P.Z_SPLIT + P.LUG_H)
    inner_st = [(y, bw, zt, tf) for y, bw, zt, tf in TOP_STATIONS if -84.0 <= y <= 74.0]
    inner_st = [(-84.5, 16.0, P.Z_SPLIT + 21.0, 0.58), *inner_st, (74.5, 15.5, P.Z_SPLIT + 20.5, 0.56)]
    cavity = _loft_from_stations(inner_st, P.Z_SPLIT - 1.0, inset=P.WALL, z_drop=P.WALL)
    # stepped central bay clearing ESC/FC stack, tail VTX, and nose camera while keeping continuous side walls
    stack_bay = GEO.box(-24.2, -24.0, P.Z_SPLIT - 1.0, 24.2, 40.0, P.Z_DECK - 0.4)
    tail_bay = GEO.box(-16.0, -78.0, P.Z_SPLIT - 1.0, 16.0, -22.0, P.Z_DECK - 0.4)
    nose_bay = GEO.box(-14.5, 38.0, P.Z_SPLIT - 1.0, 14.5, 64.0, P.Z_DECK - 0.4)
    # deck window so the carbon top deck drops in flush
    deck_cut = GEO.prism(offset(GEO.deck_outline(), P.GAP, kind=Kind.ARC), P.Z_DECK - 0.4, P.Z_TOP + 6.0)
    walls = outer - cavity
    # flat inner backing rails behind the vermilion stripe recesses: uniform 2.0 mm wall and flat screw seat
    z_sr0 = P.STRIPE_Z - P.STRIPE_H / 2 - 0.2
    z_sr1 = P.STRIPE_Z + P.STRIPE_H / 2 + 0.2
    for sx in (1, -1):
        x0, x1 = sorted((sx * P.STRIPE_SEAT_X, sx * (P.STRIPE_X[0] + 1.6)))
        walls = walls + (GEO.box(x0, -27.4, z_sr0, x1, 27.4, z_sr1) & outer)
    cuts = [stack_bay, tail_bay, nose_bay, deck_cut, G.eye(), carbon_room()]
    # side cooling louvers along the ESC/FC waist (above the stripe band)
    for y in (-14.0, -7.0, 0.0, 7.0, 14.0):
        cuts.append(Pos(0, y, P.Z_FLOOR + 12.0) * GEO.box(-46.0, -1.3, -4.5, 46.0, 1.3, 4.5))
    # VTX top cooling slots in the tail
    for y in (-50.0, -56.0, -62.0, -68.0):
        cuts.append(GEO.box(-10.0, y - 1.4, P.Z_DECK - 3.0, 10.0, y + 1.4, P.Z_TOP + 4.0))
    # side stripe relief recesses so vermilion thermal stripes sit flush against a flat vertical wall
    for sx in (1, -1):
        x0, x1 = sorted((sx * P.STRIPE_X[0], sx * 42.0))
        cuts.append(GEO.box(x0, -27.2, z_sr0 + 0.05, x1, 27.2, z_sr1 - 0.05))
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
    for sx in (1, -1):  # the thermal stripes' M2 screws drive outward from inside the waist flanks
        grip = P.STRIPE_X[0] - P.STRIPE_SEAT_X
        for y in P.STRIPE_SCREWS_Y:
            bores.append(rod((sx * P.STRIPE_SEAT_X, y, P.STRIPE_Z), (sx * 1.0, 0.0, 0.0), -1.0, grip + 1.0, M2.clear))
    return out - Compound(children=bores)


@lru_cache
def thermal_belly() -> Part:
    """Obsidian beveled lower heat-shield tub wrapping the bottom carbon plate: goes on from below, bears on
    the underside of the bottom plate's ears, and carries the heads of the six hull screws in counterbored lugs."""
    outer = _belly_outer(0.0)
    z_top = P.Z_SPLIT - P.GAP
    for xy in P.HULL_LUGS:
        outer = outer + lug(xy, P.Z_BELLY, z_top)
    inner = _belly_outer(P.WALL)
    # wide access window so every screw head under the bottom plate (except inner arm bolts) stays reachable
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


STRIPE_PILOT = 4.4  # depth of the M2 self-tap pilot inside the 5.4 mm stripe (leaves 1.0 mm solid outer face)


@lru_cache
def thermal_stripe(right: bool = True) -> Part:
    """Vermilion aerospace accent strake seated in the fuselage waist flank, fore-aft symmetric so left and
    right are identical prints turned 180 deg about Z. Fastened from inside the top shell on the bench."""
    sx = 1 if right else -1
    x_in, x_out = P.STRIPE_X
    pts = [
        (x_in, -26.8),
        (x_out, -23.0),
        (x_out, 23.0),
        (x_in, 26.8),
    ]
    face = GEO.poly([(sx * x, y) for x, y in pts])
    part = GEO.prism(face, P.STRIPE_Z - P.STRIPE_H / 2, P.STRIPE_Z + P.STRIPE_H / 2)
    pilots = [
        rod((sx * x_in, y, P.STRIPE_Z), (sx * 1.0, 0.0, 0.0), -0.5, STRIPE_PILOT, M2.pilot[0])
        for y in P.STRIPE_SCREWS_Y
    ]
    return part - Compound(children=pilots)


FIN_LUG_H = 3.0


@lru_cache
def dorsal_fin() -> Part:
    """Swept orbiter tail dorsal fin rising behind the battery deck: carries GPS, SMA bulkhead & dual RX tubes.
    Two lugs sit on the top deck over the rear standoffs so the rear deck screws bolt it down."""
    z0 = P.Z_TOP
    st = [
        # (z, y_front, y_back, half_w)
        (z0, -54.0, -84.0, 13.5),
        (z0 + 7.0, -55.0, -84.5, 14.5),
        (z0 + 7.5, -55.5, -84.0, 14.5),
        (z0 + 15.5, -58.0, -84.0, 14.0),
    ]
    base = Solid.loft(
        [
            Wire.make_polygon(
                [
                    Vector(-hw, yf, z),
                    Vector(hw, yf, z),
                    Vector(hw, yb, z),
                    Vector(-hw, yb, z),
                ],
                close=True,
            )
            for z, yf, yb, hw in st
        ],
        ruled=True,
    )
    tail_crest = Solid.loft(
        [
            Wire.make_polygon(
                [
                    Vector(-8.0, -76.0, z0 + 13.5),
                    Vector(8.0, -76.0, z0 + 13.5),
                    Vector(8.0, -84.0, z0 + 13.5),
                    Vector(-8.0, -84.0, z0 + 13.5),
                ],
                close=True,
            ),
            Wire.make_polygon(
                [
                    Vector(-5.5, -78.5, z0 + 21.5),
                    Vector(5.5, -78.5, z0 + 21.5),
                    Vector(5.5, -84.0, z0 + 21.5),
                    Vector(-5.5, -84.0, z0 + 21.5),
                ],
                close=True,
            ),
        ],
        ruled=True,
    )
    fin = base + tail_crest
    gx, gy, _gz = G.GPS
    x, y, z = G.GPS_POS
    cuts = [
        GEO.box(x - gx / 2 - 0.3, y - gy / 2 - 0.3, z, x + gx / 2 + 0.3, y + gy / 2 + 0.3, z + 20.0),
        G.along(P.SMA_POS, P.sma_dir(), -14.0, 12.0, 6.6),
    ]
    # dual RX antenna wire channels angled outward and backward at 40 deg
    for sx in (1, -1):
        p0 = (sx * 9.0, -79.0, z0 + 5.5)
        dv = (sx * 0.55, -0.55, 0.63)
        cuts.append(G.along(p0, dv, -6.0, 18.0, 3.6))
    for sx, sy in P.REAR_STANDOFFS:
        fin = fin + GEO.cyl(sx, sy, z0, z0 + FIN_LUG_H, 8.4)
        fin = fin + GEO.box(min(sx, 0.75 * sx), sy - 4.2, z0, max(sx, 0.75 * sx), sy + 4.2, z0 + FIN_LUG_H)
        cuts.append(GEO.cyl(sx, sy, z0 - 1.0, z0 + FIN_LUG_H + 0.1, M3.clear))
        cuts.append(GEO.cyl(sx, sy, z0 + FIN_LUG_H, z0 + 30.0, M3.heads["button"][0] + 1.3))
    return fin - Compound(children=cuts)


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
    """Aerodynamic upper arm shroud with a wire tunnel. It drops over the arm and sits on its top face; the
    clamp ear stops it inboard and the motor collar outboard; one M3 pin under the arm, from an ear on one
    side into a heat-set insert in a boss on the other, keeps it down. Printed roof down, so nothing bridges."""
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
        GEO.prism(GEO.arm_strip(quad, u0 - 2.0, u1 + 2.0, grow=P.GAP), zb - 1.0, P.Z_CLAMP),
        GEO.prism(GEO.arm_strip(quad, u0 - 2.0, u1 + 2.0, grow=-SHOULDER), P.Z_CLAMP - 0.05, P.Z_CLAMP + TUNNEL_H),
        rod(at, axis, -8.0, 0.0, M3.heads["button"][0] + 1.5),  # flat spot-face under the head
        rod(at, axis, -1.0, FAIRING_WALL + 0.5, M3.clear),
        rod(at, axis, P.PIN_LEN - boss - 0.3, P.PIN_LEN + 1.0, M3.insert[0]),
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
    """Either side of the motor pad, across the arm: where the collar and the skid are bolted to each other."""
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
    """Obsidian TPU bumper collar round the 38 mm motor pad, lipped over its top edge. Two ears across the arm
    are bolted to the skid's ears below: collar and skid clamp the pad between them."""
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
    for xy in pod_ears(quad):
        cup = cup + _ear(quad, xy, z0, z0 + P.POD_EAR_H, r_pad + POD_WALL / 2)
    u_m = P.arm_len(quad)
    cuts = [
        GEO.prism(GEO.arm_strip(quad, u_m - 30.0, u_m - 8.0, grow=P.GAP + 0.4), z0 - 1.0, z_top + 1.0),
        carbon_room(),
    ]
    cuts += [GEO.cyl(*xy, z0 - 1.0, z0 + P.POD_EAR_H + 1.0, M3.clear) for xy in pod_ears(quad)]
    return cup - Compound(children=cuts)


@lru_cache
def orbiter_skid(quad: str) -> Part:
    """Aerospace ski-runner landing foot under each motor pad, aligned radially along the arm axis so all four
    skids are rotated copies of one identical print.

    Its top flange sits under the motor pad with four blind pockets clearing both 16 x 16 and 19 x 19 motor
    screw heads; two clamping ears across the arm carry M3 nyloc nuts in hexagonal pockets to clamp the pad
    against the motor collar above. Printed flange down, zero supports."""
    mx, my = P.MOTORS[quad]
    dx, dy = P.arm_dir(quad)
    z0 = P.Z_GROUND  # -18.0
    z1 = P.Z_ARM - P.GAP  # 2.15
    zf = z1 - 4.2  # underside of the top flange (-2.05)
    # circular top flange under the motor pad
    flange = GEO.cyl(mx, my, zf, z1, 2 * 17.8)
    # sculpted upturned ski-runner pylon extruded 12 mm across the arm (aligned along arm_dir)
    # x_dir = arm_dir (s), z_dir = (dy, -dx, 0) so y_dir = z_dir x x_dir = (0, 0, +1) (aircraft Z)
    ski_w = 12.0
    ski_plane = Plane(
        origin=(mx - ski_w / 2 * dy, my + ski_w / 2 * dx, 0.0),
        x_dir=(dx, dy, 0.0),
        z_dir=(dy, -dx, 0.0),
    )
    ski_prof = [
        (-13.5, zf + 1.0),
        (-13.5, zf),
        (-19.5, z0 + 3.2),
        (-15.5, z0),
        (15.5, z0),
        (19.5, z0 + 3.2),
        (13.5, zf),
        (13.5, zf + 1.0),
    ]
    skid = flange + extrude(ski_plane * GEO.poly(ski_prof), amount=ski_w)
    # pointed weight-relief arch through the pylon (slopes <= 39 deg from vertical -> zero overhang flange-down)
    arch_plane = Plane(
        origin=(mx - (ski_w / 2 + 2.0) * dy, my + (ski_w / 2 + 2.0) * dx, 0.0),
        x_dir=(dx, dy, 0.0),
        z_dir=(dy, -dx, 0.0),
    )
    arch_prof = [
        (-6.8, zf),
        (-6.8, -6.0),
        (0.0, -14.5),
        (6.8, -6.0),
        (6.8, zf),
    ]
    cuts = [
        extrude(arch_plane * GEO.poly(arch_prof), amount=ski_w + 4.0),
        GEO.cyl(mx, my, zf - 0.5, z1 + 1.0, 10.0),  # central lightening bore matching the arch
        G.screw_heads(quad, grow=P.GAP, top=P.Z_ARM + 1.0),
        carbon_room(),
    ]
    for xy in pod_ears(quad):
        skid = skid + _ear(quad, xy, z1 - P.POD_EAR_H, z1, 14.0)
        cuts.append(GEO.cyl(*xy, z1 - P.POD_EAR_H - 1.0, z1 + 1.0, M3.clear))
        hexagon = Pos(*xy, z1 - P.POD_EAR_H - 1.0) * RegularPolygon(M3.nut[0] / 2 * NUT_CORNERS + 0.15, 6)
        cuts.append(extrude(hexagon, amount=P.NUT_POCKET + 1.0))
    return skid - Compound(children=cuts)
