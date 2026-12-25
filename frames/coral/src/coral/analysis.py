"""Why Coral is shaped the way it is: numbers only.

layout_study()  where the motors go: true X at three tip gaps against a wide and a stretched X.
arm_study()     each arm as a cantilever from the keel wall to the motor: a flat printed plank (a typical printed X),
                a plank thick enough to match Coral's vertical strength, a Swan-style plan truss sized
                for the same strength, Coral's T-beam with a solid web, and Coral as built.
layer_checks()  the printed layers: interlayer shear in the web, the chord's lines where it slopes,
                the shin bent across its layers by a sideways or fore-aft blow at the ground, the mouth of
                its socket prised open by the foot's spigot, and the neck of the replaceable foot, which has
                to break before either.

Beam theory (Euler-Bernoulli) on the gross sections, windows included (where a window cuts the web the
section is flange + bead only); the shear flexibility of the struts between windows is not modelled,
so real stiffness is lower than the table says. Material: printed PA-CF, data-sheet class values,
not measured: along the lines E 4.2 GPa and 60 MPa; across the layers 25 MPa; layer-bond shear 18 MPa;
1.2 g/cm3 printed solid.
"""

from dataclasses import dataclass
from math import atan, cos, degrees, hypot, pi, sin, sqrt

import numpy as np

from coral import geometry as GEO
from coral import params as P

E = P.E_XY
STRENGTH = P.STRENGTH
RHO = 1.2e-3  # g / mm3
TIP_MASS = 40.0  # g: a 2207 motor, a 5 inch prop, nut and screws


# --- layout --------------------------------------------------------------------------------------
@dataclass
class Layout:
    name: str
    x: float
    y: float
    diagonal: float
    gap_side: float  # left prop to right prop
    gap_fore_aft: float
    arm: float  # keel wall to motor, the longest arm
    battery_clear: float  # prop disc to the battery's footprint, the closest
    roll_inertia: float  # of the four motors, relative to Coral
    pitch_inertia: float
    same_arms: bool


BATTERY_BOX = (17.5, P.STRAP_Y - 37.5, P.STRAP_Y + 37.5)  # half width, y0, y1 of the 35 x 75 pack


def _battery_clear(x: float, y: float) -> float:
    hw, y0, y1 = BATTERY_BOX
    out = []
    for sx in (1, -1):
        for sy in (1, -1):
            mx, my = sx * x, sy * y
            dx = max(abs(mx) - hw, 0.0)
            dy = max(y0 - my, my - y1, 0.0)
            out.append(hypot(dx, dy) - P.PROP_D / 2)
    return min(out)


def _layout(name, x, y) -> Layout:
    r = hypot(x, y)
    return Layout(
        name,
        x,
        y,
        2 * r,
        2 * x - P.PROP_D,
        2 * y - P.PROP_D,
        r - GEO.r_wall(),
        _battery_clear(x, y),
        x**2 / P.X_M**2,
        y**2 / P.Y_M**2,
        abs(x - y) < 1e-9,
    )


def layout_study() -> list[Layout]:
    def tx(gap):
        return (P.PROP_D + gap) / 2

    nose = 15.0 + P.PROP_KEEPOUT  # Swan's rule: a 15 mm channel for the camera between the front discs
    return [
        _layout("true X, tip gap 20", tx(20), tx(20)),
        _layout(f"true X, tip gap {P.TIP_GAP:g} (Coral)", P.X_M, P.Y_M),
        _layout("true X, tip gap 35", tx(35), tx(35)),
        _layout("wide X (Swan rule: 15 mm nose channel)", nose, tx(20)),
        _layout("stretched X", tx(20), tx(35)),
    ]


# --- sections ------------------------------------------------------------------------------------
@dataclass
class Section:
    area: float
    i_v: float  # about the horizontal axis through the centroid
    i_lat: float  # about the vertical axis
    c_v: float  # farthest fibre from the neutral axis, up or down
    c_lat: float
    zc: float  # neutral axis height
    rects: list  # (y0, y1, z0, z1) pieces, for the shear flow
    bead: tuple | None  # (z, r)


def _poly_props(pts) -> tuple[float, float, float, float]:
    """Area, centroid height, and second moments about z = 0 and about y = 0 of a polygon (y, z)."""
    a = cz = izz = iyy = 0.0
    for (y0, z0), (y1, z1) in zip(pts, pts[1:] + pts[:1], strict=True):
        c = y0 * z1 - y1 * z0
        a += c / 2
        cz += (z0 + z1) * c / 6
        izz += (z0 * z0 + z0 * z1 + z1 * z1) * c / 12
        iyy += (y0 * y0 + y0 * y1 + y1 * y1) * c / 12
    s = 1 if a > 0 else -1
    return s * a, cz / a, s * izz, s * iyy


def _section(rects: list, bead=None) -> Section:
    """rects: (y0, y1, z0, z1) pieces; bead: (z of its centre, its outline about the centre) or None."""
    a = sum((y1 - y0) * (z1 - z0) for y0, y1, z0, z1 in rects)
    sz = sum((y1 - y0) * (z1 - z0) * (z0 + z1) / 2 for y0, y1, z0, z1 in rects)
    if bead:
        ab, cb, izb, iyb = _poly_props(bead[1])
        a += ab
        sz += ab * (bead[0] + cb)
    zc = sz / a
    iv = sum((y1 - y0) * ((z1 - zc) ** 3 - (z0 - zc) ** 3) / 3 for y0, y1, z0, z1 in rects)
    il = sum((z1 - z0) * (y1**3 - y0**3) / 3 for y0, y1, z0, z1 in rects)
    zs = [z for r in rects for z in r[2:]]
    if bead:
        # about the bead's own centre, then moved to the section's neutral axis
        iv += izb - ab * cb**2 + ab * (bead[0] + cb - zc) ** 2
        il += iyb
        zs += [bead[0] + p[1] for p in bead[1]]
    cv = max(abs(z - zc) for z in zs)
    cl = max(max(abs(r[0]), abs(r[1])) for r in rects)
    return Section(a, iv, il, cv, cl, zc, rects, bead)


def _web_gap(r: float) -> tuple[float, float] | None:
    """The z range a web window opens at r, if any."""
    for w in GEO.web_windows():
        zs = []
        for (r0, z0), (r1, z1) in zip(w, w[1:] + w[:1], strict=True):
            if (r0 - r) * (r1 - r) <= 0 and r0 != r1:
                zs.append(z0 + (z1 - z0) * (r - r0) / (r1 - r0))
        if len(zs) >= 2:
            return (min(zs), max(zs))
    return None


def coral_section(r: float, windows: bool = True) -> Section:
    w, t = GEO.flange_half_width(r), P.T_DECK
    rects = []
    win = GEO.flange_window(r, 1) if windows else None
    if win:
        a0, a1 = win
        rects += [(-w, -a1, -t, 0.0), (-a0, a0, -t, 0.0), (a1, w, -t, 0.0)]
    else:
        rects.append((-w, w, -t, 0.0))
    zb = GEO.chord_z(r)
    bead = GEO.bead_section()
    top = zb + max(p[1] for p in bead)  # the web starts where the teardrop's point ends
    hw = P.T_WEB / 2
    gap = _web_gap(r) if windows else None
    if gap:
        if gap[1] < -t:
            rects.append((-hw, hw, gap[1], -t))
        if gap[0] > top:
            rects.append((-hw, hw, top, gap[0]))
    else:
        rects.append((-hw, hw, top, -t))
    return _section(rects, (zb, bead))


def plank_section(r: float, t: float) -> Section:
    w = GEO.flange_half_width(r)
    return _section([(-w, w, -t, 0.0)])


TRUSS_H = (15.0, 8.0)  # a Swan-style arm scaled to 5": tall at the keel, low at the pad


def truss_height(r: float) -> float:
    r0, r1 = GEO.r_wall(), P.R_M - P.PAD_R
    s = min(max((r - r0) / (r1 - r0), 0.0), 1.0)
    return TRUSS_H[1] + (TRUSS_H[0] - TRUSS_H[1]) * (1 + cos(pi * s)) / 2


def truss_section(r: float, force: float) -> Section:
    """Two plan chords at the flange's edges, each as wide as `force` needs at STRENGTH (>= 2.4)."""
    w, h = GEO.flange_half_width(r), truss_height(r)
    c = max(2.4, 3 * force * (P.R_M - r) / (STRENGTH * h * h))
    c = min(c, w)
    return _section([(-w, -w + c, -h, 0.0), (w - c, w, -h, 0.0)])


# --- the beam ------------------------------------------------------------------------------------
@dataclass
class Arm:
    name: str
    mass: float  # g, keel wall to pad
    k_vertical: float  # N/mm at the motor
    k_side: float
    f_vertical: float  # N at the motor that brings the most loaded fibre to STRENGTH
    f_side: float
    freq: float  # Hz, first bending mode with the motor on the tip


N = 500


def stations() -> np.ndarray:
    return np.linspace(GEO.r_wall(), P.R_M - P.PAD_R, N)


def beam(name: str, section, extra_mass: float = 0.0) -> Arm:
    r = stations()
    secs = [section(x) for x in r]
    m = P.R_M - r
    iv = np.array([s.i_v for s in secs])
    il = np.array([s.i_lat for s in secs])
    cv = np.array([s.c_v for s in secs])
    cl = np.array([s.c_lat for s in secs])
    a = np.array([s.area for s in secs])
    k_v = 1 / np.trapezoid(m**2 / (E * iv), r)
    k_s = 1 / np.trapezoid(m**2 / (E * il), r)
    mass = RHO * np.trapezoid(a, r) + extra_mass
    freq = sqrt(k_v * 1000 / ((TIP_MASS + 0.24 * mass) / 1000)) / (2 * pi)
    return Arm(
        name, mass, k_v, k_s, float((STRENGTH * iv / (cv * m)).min()), float((STRENGTH * il / (cl * m)).min()), freq
    )


def _truss_ribs(force: float) -> float:
    """Mass of a Swan-style truss's diagonals: four bays, 2 mm ribs, the truss's mean height."""
    r0, r1 = GEO.r_wall() + 5, P.R_M - P.PAD_R - 3.5
    bay = (r1 - r0) / 4
    out = 0.0
    for k in range(4):
        x = r0 + bay * (k + 0.5)
        s = truss_section(x, force)
        gap = 2 * (GEO.flange_half_width(x) - (s.rects[0][1] - s.rects[0][0]))
        out += RHO * 2.0 * hypot(bay, max(gap, 0.0)) * truss_height(x)
    return out


def _plank_for(force: float) -> float:
    lo, hi = 2.0, 30.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if beam("", lambda x, t=mid: plank_section(x, t)).f_vertical < force else (lo, mid)
    return hi


def arm_study() -> list[Arm]:
    coral = beam("Coral as built: flange + web + chord, windows", coral_section)
    f = coral.f_vertical
    t = _plank_for(f)
    rows = [
        beam("flat plank 5 mm, same outline (typical printed X)", lambda x: plank_section(x, 5.0)),
        beam(f"flat plank {t:.1f} mm: Coral's vertical strength", lambda x: plank_section(x, t)),
        beam(
            f"Swan-style plan truss {TRUSS_H[0]:g} -> {TRUSS_H[1]:g} mm, same strength",
            lambda x: truss_section(x, f),
            _truss_ribs(f),
        ),
        beam("Coral, web without windows", lambda x: coral_section(x, windows=False)),
        coral,
    ]
    return rows


def chosen() -> Arm:
    return arm_study()[-1]


# --- the printed layers --------------------------------------------------------------------------
def _shear_flow_peak(sec: Section) -> float:
    """Largest V Q / (I t) over horizontal cuts through the web, per newton of shear: the stress on a
    layer bond (the unibody prints upside down, so every horizontal plane is a layer)."""
    best = 0.0
    zs = sorted({z for r in sec.rects for z in r[2:]})
    lo, hi = zs[0], zs[-1]
    for k in range(1, 80):
        z = lo + (hi - lo) * k / 80
        q, t = 0.0, 0.0
        for y0, y1, z0, z1 in sec.rects:
            if z0 < z:
                top = min(z1, z)
                q += (y1 - y0) * (top - z0) * ((z0 + top) / 2 - sec.zc)
            if z0 < z < z1:
                t += y1 - y0
        if sec.bead and sec.bead[0] + max(p[1] for p in sec.bead[1]) <= z:
            ab, cb, _i, _j = _poly_props(sec.bead[1])
            q += ab * (sec.bead[0] + cb - sec.zc)
        if t > 0:
            best = max(best, abs(q) / (sec.i_v * t))
    return best


@dataclass
class Layers:
    web_shear_per_n: float  # MPa per N of vertical load at the motor, worst solid station
    f_web_shear: float  # N at the motor that brings the layer bonds in the web to SHEAR_Z
    chord_slope: float  # deg, steepest the chord gets before the shin
    f_chord_cross: float  # N at the motor that brings the chord's lines, resolved across layers, to STRENGTH_Z
    f_foot_side: float  # N at the ground, across the arm, that brings the shin to STRENGTH_Z
    f_foot_fore_aft: float  # N at the ground, along the arm, shin alone (the chord's support ignored)
    f_mouth_side: float  # N at the ground, across the arm, that splits the socket's mouth (STRENGTH)
    f_mouth_fore_aft: float  # the same along the arm
    f_fuse_side: float  # N at the ground, across the arm, that brings the replaceable foot's neck to STRENGTH
    f_fuse_fore_aft: float  # the same along the arm
    f_fuse_diagonal: float  # the same at 45 deg between the two, along the neck's diagonal
    f_foot_up: float  # N up on one foot (landing) that brings the arm to STRENGTH
    f_neck_up: float  # N up at the middle of one sole that brings the foot's neck to STRENGTH
    f_neck_up_edge: float  # N up at the worst spot on the sole's edge that does
    pad_pull_through: float  # N per motor screw: head (5.5 mm) shearing out of the 5 mm pad, at SHEAR_Z


def _stadium(length: float, width: float) -> tuple[float, float]:
    """Second moments of a slot: about its long axis (bending across) and about its short axis."""
    s, r = length - width, width / 2
    i_long = s * width**3 / 12 + pi * r**4 / 4
    # the two half discs about the short axis: their own pi r^4 / 8 each, moved out to s / 2 + their centroid
    i_short = width * s**3 / 12 + pi * r**4 / 4 + pi * r**2 * (s / 2) ** 2 + 4 / 3 * r**3 * s
    return i_long, i_short


def neck_stress(side=0.0, fore=0.0, up=0.0, at=(0.0, 0.0), neck: tuple[float, float] = P.NECK) -> float:
    """MPa at the worst corner of the foot's neck, at its top, from a force at the ground: `side` across the arm,
    `fore` along it, `up`, applied at `at` (along, across) from the neck's own axis. Compression counts like tension;
    the twist from pushing the sole, which stands outboard, is left out: it would only break the neck a bit sooner."""
    a, b = neck
    lever = P.Z_SPLIT - P.Z_GROUND
    along, across = abs(fore * lever) + abs(up * at[0]), abs(side * lever) + abs(up * at[1])
    return up / (a * b) + 6 * along / (b * a * a) + 6 * across / (a * b * b)


def fuse_load(neck: tuple[float, float] = P.NECK) -> tuple[float, float]:
    """N at the ground (across the arm, along it) that break the foot's neck, at STRENGTH. The foot prints on its
    side, so its lines run along the leg. A slanting blow adds the two stresses at the neck's corner, so a square
    neck breaks down to sqrt(2) earlier; the shin's and the socket's add up no faster, so a margin that holds both
    ways holds in every direction between."""
    return P.STRENGTH / neck_stress(side=1.0, neck=neck), P.STRENGTH / neck_stress(fore=1.0, neck=neck)


def landing_loads(neck: tuple[float, float] = P.NECK) -> tuple[float, float]:
    """N straight up under one foot that break its neck: at the middle of the sole, which the leg's lean and the
    neck's own offset put outboard of the neck, and at the worst spot on the sole's edge, as on a stone."""
    from coral.accessories import leg_tip

    x = GEO.shin_r(P.Z_GROUND) - (GEO.shin_r(P.Z_SPLIT) - P.NECK_IN)
    length, width = (d - 2 * leg_tip.CHAMFER for d in leg_tip.OUTER)
    r, s = width / 2, (length - width) / 2  # the sole is a slot: two half discs of radius r, s from its middle
    edge = [(x + s + r * cos(t), r * sin(t)) for t in np.linspace(0, pi / 2, 91)]
    worst = max(neck_stress(up=1.0, at=p, neck=neck) for p in edge)
    return P.STRENGTH / neck_stress(up=1.0, at=(x, 0.0), neck=neck), P.STRENGTH / worst


def shin_capacity() -> tuple[float, float]:
    """N at the ground (across the arm, along it) that bring the unibody's shin to STRENGTH_Z."""
    _a, _c, sock_side, sock_fore = _poly_props(GEO.socket_points())
    z_socket = P.Z_SPLIT + P.SPIGOT_L + P.SOCKET_FIT
    best_side, best_fore = float("inf"), float("inf")
    for k in range(60):
        z = -P.T_PAD + (P.Z_SPLIT + P.T_PAD) * k / 59  # from under the pad down to the shin's end
        lever = z - P.Z_GROUND
        hl, hw = GEO.shin_half(z)
        il, is_ = _stadium(2 * hl, 2 * hw)
        if z < z_socket:
            il, is_ = il - sock_side, is_ - sock_fore
        if abs(z - P.Z_PIN) < P.D_M2 / 2:  # the cross screw's hole
            wide = P.SPIGOT[1] + 2 * P.SOCKET_FIT  # through the walls only: the socket is already out
            il -= P.D_M2 * ((2 * hw) ** 3 - wide**3) / 12
            is_ -= (2 * hw - wide) * P.D_M2**3 / 12
        best_side = min(best_side, P.STRENGTH_Z * il / (hw * lever))
        best_fore = min(best_fore, P.STRENGTH_Z * is_ / (hl * lever))
    return best_side, best_fore


def spigot_grip() -> tuple[float, float, float]:
    """How the spigot prises the socket when the ground pushes sideways with 1 N: N on the wall at the mouth, N on the
    opposite wall at the spigot's top, and how far up from the mouth the first one reaches (mm). The spigot is
    rigid and its pressure on the walls linear along its length: the only line that balances force and moment."""
    lever, length = P.Z_SPLIT - P.Z_GROUND, P.SPIGOT_L
    at_mouth = (4 * length + 6 * lever) / length**2  # N per mm of height
    reach = at_mouth * length**3 / (12 * lever + 6 * length)
    mouth = at_mouth * reach / 2
    return mouth, mouth - 1.0, reach


def socket_wall() -> float:
    """The least wall round the socket at its mouth, mm."""
    hl, hw = GEO.shin_half(P.Z_SPLIT)
    r = min(hl, hw)
    pts = GEO.socket_points()
    best = float("inf")
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1], strict=True):
        for k in range(21):
            x, y = x0 + (x1 - x0) * k / 20, y0 + (y1 - y0) * k / 20
            best = min(best, r - hypot(max(abs(x) - (hl - r), 0.0), max(abs(y) - (hw - r), 0.0)))
    return best


def _ring_stress(load: float, span: float, other: float, patch: float, t: float) -> float:
    """MPa in a closed rectangular ring, 1 mm high and t thick all round, pushed outward on one side of `span`
    (centre lines) by `load` N spread over its middle `patch` mm: bending at the corner plus the pull in the two
    sides of length `other`, or bending at the middle of the pushed side, whichever is more."""
    fixed = load * (3 * span**2 - patch**2) / (24 * span)  # its end moment, were the corners held
    near, far = 1 / span, 1 / other
    turn = fixed / (2 * near + 4 * far - 2 * far**2 / (near + 2 * far))  # how far the corners do turn
    corner = fixed - 2 * near * turn
    middle = load / 2 * (span / 2 - patch / 4) - corner
    return max(6 * corner / t**2 + load / 2 / t, 6 * middle / t**2)


def socket_capacity() -> tuple[float, float]:
    """N at the ground (across the arm, along it) that split the socket's mouth, at STRENGTH along its lines.
    The spigot's push at the mouth is carried by the ring of wall it bears on and by nothing else, taken as thick as
    the wall's thinnest spot: the help from the shin above is left out, so are the corners' stress peaks."""
    t = socket_wall()
    if t <= 0:
        return 0.0, 0.0
    push, _top, reach = spigot_grip()
    length, width, c = P.SPIGOT
    along, across = length + 2 * P.SOCKET_FIT + t, width + 2 * P.SOCKET_FIT + t
    side = _ring_stress(push / reach, along, across, length - 2 * c, t)
    fore = _ring_stress(push / reach, across, along, width - 2 * c, t)
    return P.STRENGTH / side, P.STRENGTH / fore


def layer_checks() -> Layers:
    r = stations()
    peaks = [_shear_flow_peak(coral_section(x)) for x in r if _web_gap(x) is None]
    peak = max(peaks)
    # the chord: bending stress in the bead, resolved across the layers where the bead slopes
    worst = float("inf")
    slope = 0.0
    pts = GEO.chord_samples()
    for (r0, z0), (r1, z1) in zip(pts, pts[1:], strict=False):
        x = (r0 + r1) / 2
        if x > P.R_M - P.PAD_R or x < GEO.r_wall():
            continue
        a = abs(atan((z1 - z0) / (r1 - r0)))
        slope = max(slope, degrees(a))
        sec = coral_section(x)
        sigma_per_n = (P.R_M - x) * (sec.zc - (sec.bead[0] - P.R_BEAD)) / sec.i_v
        cross = sigma_per_n * sin(a) ** 2
        if cross > 0:
            worst = min(worst, P.STRENGTH_Z / cross)
    side, fore = shin_capacity()
    # landing: a vertical load under the sole, which the leaning leg puts outboard of R_SHIN
    r_sole = GEO.shin_r(P.Z_GROUND)
    secs = [(x, coral_section(x)) for x in r]
    f_up = min(STRENGTH * s.i_v / (s.c_v * (r_sole - x)) for x, s in secs)
    pull = pi * 5.5 * P.T_PAD * P.SHEAR_Z
    diagonal = STRENGTH / neck_stress(side=sqrt(0.5), fore=sqrt(0.5))
    return Layers(
        peak, P.SHEAR_Z / peak, slope, worst, side, fore, *socket_capacity(), *fuse_load(), diagonal, f_up,
        *landing_loads(), pull,
    )  # fmt: skip


def tables() -> str:
    out = [f"Layout (prop keepout radius {P.PROP_KEEPOUT:.2f} mm; battery 35 x 75 on top)"]
    head = (("X", 6), ("Y", 6), ("diag", 6), ("gap L-R", 8), ("gap F-R", 8), ("arm", 6), ("batt", 6),
            ("roll I", 7), ("pitch I", 7))  # fmt: skip
    out.append(f"{'':44s} " + " ".join(f"{h:>{w}s}" for h, w in head))
    for r in layout_study():
        out.append(
            f"{r.name:44s} {r.x:6.1f} {r.y:6.1f} {r.diagonal:6.1f} {r.gap_side:8.1f} {r.gap_fore_aft:8.1f}"
            f" {r.arm:6.1f} {r.battery_clear:6.1f} {r.roll_inertia:7.2f} {r.pitch_inertia:7.2f}"
        )
    out.append("")
    out.append(
        f"Arm, keel wall to motor pad; load on the motor axis; E {E / 1000:g} GPa, strength {STRENGTH:g} MPa,"
        f" tip mass {TIP_MASS:g} g"
    )
    out.append(f"{'':52s} {'g':>5s} {'k up':>6s} {'k side':>7s} {'F up':>6s} {'F side':>7s} {'Hz':>5s}")
    for a in arm_study():
        out.append(
            f"{a.name:52s} {a.mass:5.1f} {a.k_vertical:6.1f} {a.k_side:7.1f} {a.f_vertical:6.0f}"
            f" {a.f_side:7.0f} {a.freq:5.0f}"
        )
    f1 = chosen().freq
    out.append("")
    out.append(f"First mode {f1:.0f} Hz = {60 * f1:.0f} rpm: a 2207 on 6S passes it at high throttle, once per turn")
    lay = layer_checks()
    out.append("")
    out.append("Printed layers (the unibody prints upside down: every horizontal plane is a layer bond)")
    out.append(f"  web, layer-bond shear: {lay.web_shear_per_n * 100:.2f} MPa per 100 N at the motor;"
               f" reaches {P.SHEAR_Z:g} MPa at {lay.f_web_shear:.0f} N")  # fmt: skip
    out.append(f"  chord: steepest {lay.chord_slope:.0f} deg before the pad; its lines resolved across the layers"
               f" reach {P.STRENGTH_Z:g} MPa at {lay.f_chord_cross:.0f} N at the motor")  # fmt: skip
    out.append(f"  leg, sideways at the ground (across the arm), shin across its layers: {lay.f_foot_side:.0f} N")
    out.append(f"  leg, fore-aft at the ground (along the arm), shin alone: {lay.f_foot_fore_aft:.0f} N")
    push, top, _reach = spigot_grip()
    out.append(
        f"  leg, its socket's mouth ({socket_wall():.2f} mm of wall at the thinnest) prised open by the spigot:"
        f" {lay.f_mouth_side:.0f} N across the arm, {lay.f_mouth_fore_aft:.0f} N along it"
    )
    out.append(
        f"  replaceable foot, its neck breaks at {lay.f_fuse_side:.0f} N across, {lay.f_fuse_fore_aft:.0f} N along,"
        f" {lay.f_fuse_diagonal:.0f} N at 45 deg between"
    )
    out.append(
        f"    the shin holds {min(lay.f_foot_side / lay.f_fuse_side, lay.f_foot_fore_aft / lay.f_fuse_fore_aft):.1f}"
        f" times that, the socket's mouth"
        f" {min(lay.f_mouth_side / lay.f_fuse_side, lay.f_mouth_fore_aft / lay.f_fuse_fore_aft):.1f} times; as the neck"
        f" breaks, the spigot pushes {push * lay.f_fuse_side:.0f} N on the mouth and {top * lay.f_fuse_side:.0f} N at"
        f" its top"
    )
    out.append(
        f"  landing straight up on one foot: its neck breaks at {lay.f_neck_up:.0f} N under the middle of the sole,"
        f" {lay.f_neck_up_edge:.0f} N at the worst spot on its edge"
    )
    out.append(
        f"    the arm reaches {STRENGTH:g} MPa at {lay.f_foot_up:.0f} N,"
        f" {lay.f_foot_up / lay.f_neck_up:.1f} times the neck under the middle of the sole"
    )
    out.append(f"  motor screw pulling through the 5 mm pad: {lay.pad_pull_through:.0f} N per screw")
    return "\n".join(out)
