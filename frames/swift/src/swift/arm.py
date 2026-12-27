"""How an arm of the carbon box rings, what may shake it, and what breaks it.

A 7" prop shakes its arm once per turn. What matters is where the props stay for minutes, the hover, and no arm may ring
near it. A beam on a rigid root promises too much: a third of an arm's flex sits in the hub between the four arms. So
the root here is a set of springs, fitted to the 3D study in studies/arm_fea.py; the numbers are in params.py and
belong to this carbon alone.

  Bending          Rayleigh's quotient on the static shape under a load at the motor, shear included. The motor and the
                   prop stand high above the arm, so they rock as well as rise.
  Twist and swing  two degrees of freedom at the motor, coupled: a motor that stands above the arm swings sideways when
                   the arm twists. Neither motion alone says where the mode is.
  Tabs             two skins and a web that hang together only at the tabs, as if no glue held in shear: each tab with
                   its own load, not with an equal share.

The gate is the lowest mode of the free aircraft with the heaviest motor and the heaviest pack it names, by this model
and by the 3D study, whichever is lower: at least MODE_MIN, and MARGIN above the top of the hover band.

Nothing here was measured. The laminate's constants, the thrust coefficients, the drag areas, the glue and the masses of
the electronics are assumptions. A tap test on a real skeleton decides."""

from dataclasses import dataclass
from functools import lru_cache
from math import hypot, pi, sqrt

import numpy as np

from . import carbon as C
from . import geometry as GEO
from . import params as P

Row = tuple[str, bool, str]
E, G12, NU = P.E_CARBON, 4_500.0, 0.05  # MPa: 0/90 cloth along its fibres, in its plane
SIGMA = P.STRENGTH
U_BOLT = P.STACK / sqrt(2)  # the stack's bolts, on the arms' axes: the beam starts there


def biased(e: float = E) -> tuple[float, float]:
    """(E, G) of the same cloth turned by 45 degrees: what the webs are cut from."""
    return 1 / (0.25 * (2 / e - 2 * NU / e) + 0.25 / G12), e / 2 / (1 + NU)


# ---- what hangs on an arm, grams -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class Load:
    motor: float  # with its leads
    pack: float


USUAL, HEAVY = Load(55.0, 320.0), Load(59.0, 450.0)  # 59 g: a maker's own figure for a 2807
LIGHT_PACK = 300.0
PROP_G, PROP_NUT_G = 9.5, 2.0  # a 7" tri-blade
PROP_R = 35.0  # mm, its radius of gyration about the shaft
BELL = (P.MOTOR_D, P.MOTOR_H)
# the prints and screws of one arm, as the 3D study counted them. The checks fail if the real ones weigh more
BOOT_G, CUP_G, SCREWS_G, LINE_G = P.STUDY_LOAD
BOOT_LOW, BOOT_TURN = 15.7 + P.Z_PLATE, 105.4  # its middle under the pad's top, mm; its inertia over its mass, mm2
PAD_MAX = BOOT_G + CUP_G + SCREWS_G


def lumps(load: Load = USUAL) -> list[tuple[float, float, float]]:
    """[(g, height over the pad, g mm2 about its own middle)] of all that rides on a pad."""
    d, h = BELL
    deep = P.Z_PLATE - P.Z_BOX
    ring = (P.CUP["r_in"] + P.CUP["wall"] / 2) ** 2 / 2
    return [
        (load.motor, h / 2, load.motor * (3 * (d / 2) ** 2 + h * h) / 12),
        (PROP_G + PROP_NUT_G, h + 4.5, PROP_G * PROP_R**2 / 2),
        (BOOT_G, -BOOT_LOW, BOOT_G * BOOT_TURN),
        (CUP_G, (P.CUP["top"] - P.Z_PLATE - deep) / 2, CUP_G * ring),
        (SCREWS_G, -2.0, SCREWS_G * (P.MOTOR_CIRCLE / 2) ** 2 / 2),
    ]


LINE = (P.STUB, P.U_MOTOR - 20.0, LINE_G)  # the cover beyond its cup, spread from u to u


# ---- the beam ------------------------------------------------------------------------------------------------------
class Beam:
    """An arm from the stack's bolts to the motor, at n stations."""

    def __init__(self, e: float = E, n: int = 800):
        self.u = np.linspace(U_BOLT, P.U_MOTOR, n)
        self.du = self.u[1] - self.u[0]
        b = np.array([P.arm_width(x) for x in self.u])
        t, tl, tw, g = P.T_UPPER, P.T_LOWER, P.T_WEB, P.WEB_H
        v = np.array([C.web_v(x) for x in self.u])
        ew, gw = biased(e)
        zu, zl, zw = P.Z_UPPER + t / 2, P.Z_BOX + tl / 2, P.Z_WEB + g / 2
        # the windows carry nothing along the arm. In twist the bars between them bend; that flex is left to the fitted
        # twist spring, which so belongs to these windows as much as to the root
        at = [(self.u > a) & (self.u < c) for a, c, _w in C.windows()]
        net = b - sum(w * k for k, (_a, _c, w) in zip(at, C.windows(), strict=True))
        hole = sum(w**3 / 12 * k for k, (_a, _c, w) in zip(at, C.windows(), strict=True))
        au, al, aw = e * t * net, e * tl * net, ew * 2 * tw * g * np.ones(n)
        self.z = (au * zu + al * zl + aw * zw) / (au + al + aw)
        self.ei = au * (zu - self.z) ** 2 + al * (zl - self.z) ** 2 + aw * (zw - self.z) ** 2
        self.ei += e * net * (t**3 + tl**3) / 12 + ew * 2 * tw * g**3 / 12
        d = g + (t + tl) / 2
        self.ga = gw * 2 * tw * d * np.ones(n)
        self.eis = e * (t + tl) * (b**3 / 12 - hole) + aw * v**2
        self.gas = G12 * (t + tl) * net * 5 / 6
        self.gj = 4 * (2 * v * d) ** 2 / (2 * v / (G12 * t) + 2 * v / (G12 * tl) + 2 * d / (gw * tw))
        self.mu = C.RHO * ((t + tl) * net + 2 * tw * g)
        self.pad = (P.PAD_D**2 * pi / 4 - b[-1] * P.PAD_D / 2) * (t + tl) * C.RHO
        self.arm = P.U_MOTOR - self.u

    def k_up(self) -> float:
        """N/mm at the motor on a rigid root."""
        return 1 / float(np.trapezoid(self.arm**2 / self.ei + 1 / self.ga, dx=self.du))

    def k_side(self) -> float:
        return 1 / float(np.trapezoid(self.arm**2 / self.eis + 1 / self.gas, dx=self.du))

    def k_twist(self) -> float:
        return 1 / float(np.trapezoid(1 / self.gj, dx=self.du))

    def side_root(self, k_side: float, k_twist: float) -> float:
        """The sideways root spring, N mm/rad, from the 3D model's stiffness sideways and in twist. Its load acted at
        the upper skin, above the section's middle, so a part of the give was twist."""
        h = P.Z_UPPER + P.T_UPPER / 2 - self.z[-1]
        pure = 1 / (1 / k_side - h**2 / k_twist)
        return self.arm[0] ** 2 / (1 / pure - 1 / self.k_side())

    def bending(self, root: float, load: list, line: tuple = LINE) -> float:
        """Hz of the first bending mode on a root spring of `root` N mm/rad."""
        curve = self.arm / self.ei
        slope = np.r_[0.0, np.cumsum((curve[:-1] + curve[1:]) / 2) * self.du] + self.arm[0] / root
        rate = slope + 1 / self.ga
        lift = np.r_[0.0, np.cumsum((rate[:-1] + rate[1:]) / 2) * self.du]
        k = 1 / lift[-1]
        rock, lift = slope[-1] * k, lift * k
        seat = P.Z_PLATE - self.z[-1]
        moving = self.pad + sum(m * (1 + ((seat + h) * rock) ** 2) + i * rock**2 for m, h, i in load)
        on = (self.u >= line[0]) & (self.u <= line[1])
        moving += float(np.trapezoid((self.mu + line[2] * on / (on.sum() * self.du)) * lift**2, dx=self.du))
        return sqrt(k * 1e6 / moving) / (2 * pi)

    def twist_swing(self, side: float, twist: float, load: list, line: tuple = LINE) -> tuple[float, float]:
        """Hz of the coupled pair, the lower one first."""
        ks = 1 / (1 / self.k_side() + self.arm[0] ** 2 / side)
        kt = 1 / (1 / self.k_twist() + 1 / twist)
        seat = P.Z_PLATE - self.z[-1]
        own = 0.24 * float(np.trapezoid(self.mu, dx=self.du)) + self.pad + 0.24 * line[2]
        m = own + sum(a for a, _h, _i in load)
        s = sum(a * (seat + h) for a, h, _i in load)
        i = sum(a * (seat + h) ** 2 + j for a, h, j in load)
        w2 = np.linalg.eigvals(np.linalg.solve(np.array([[m, -s], [-s, i]]) * 1e-6, np.diag([ks, kt]))).real
        low, high = sorted(w2)
        return sqrt(low) / (2 * pi), sqrt(high) / (2 * pi)


def fitted(f, hz: float, lo: float, hi: float) -> float:
    """The spring at which f(spring) reaches this frequency."""
    for _ in range(90):
        mid = sqrt(lo * hi)
        lo, hi = (mid, hi) if f(mid) < hz else (lo, mid)
    return sqrt(lo * hi)


def fit_springs(beam: Beam, load: list, bend_hz: float, swing_hz: float, k_side: float, k_twist: float) -> tuple:
    """(up with the arms opposed, sideways, twist), N m/rad: the springs that give the 3D model's own frequencies. The
    one sideways comes from its stiffness, because one pair of modes cannot fix two springs."""
    up = fitted(lambda r: beam.bending(r, load), bend_hz, 1e5, 1e9)
    side = beam.side_root(k_side, k_twist)
    twist = fitted(lambda r: beam.twist_swing(side, r, load)[0], swing_hz, 1e4, 1e10)
    return tuple(round(float(k) / 1000, 1) for k in (up, side, twist))


def modes(load: Load = HEAVY, extra: float = 0.0, beam: Beam | None = None) -> dict[str, float]:
    """Hz of the two gated modes by the beam. `extra` grams ride on the pad on top, for a test."""
    beam = beam or Beam()
    up, side, twist = (1000.0 * k for k in P.ARM_ROOT)
    load = lumps(load) + ([(extra, 0.0, 0.0)] if extra else [])
    return {
        "one diagonal pair against the other": beam.bending(up, load),
        "twist and swing": beam.twist_swing(side, twist, load)[0],
    }


def study_inputs() -> dict:
    """What the 3D study is made from. It writes this beside its results, and a test compares it with the frame of
    today."""
    out = {}
    for name in ("upper_skin", "lower_skin", "web"):
        p = GEO.PLATES[name]()
        turning = p.solid().matrix_of_inertia  # moves with every hole and edge, unlike the area alone
        out[name] = {
            "z_mm": [p.z, p.z + (P.WEB_H if name == "web" else p.thickness)],
            "thickness_mm": p.thickness,
            "weave_deg": p.weave,
            "area_mm2": round(p.face.area, 1),
            "turning_cm5": [round(turning[i][i] / 1e5, 1) for i in (0, 1)],
        }
    out["web_line"] = [round(x, 3) for x in C.web_line()]
    out["spacer"] = [P.SPACER_D, P.WEB_H]
    out["bolts_u_mm"], out["motor_u_mm"] = round(U_BOLT, 2), P.U_MOTOR
    out["motor_circle_mm"] = P.MOTOR_CIRCLE
    for name, load in (("usual", USUAL), ("heavy", HEAVY)):
        out[f"pad_{name}"] = [[round(x, 1) for x in lump] for lump in lumps(load)]
    out["line"] = list(LINE)
    return out


# ---- what shakes it ------------------------------------------------------------------------------------------------
AIR = 1.225  # kg/m3
GRAVITY = 9.80665
THRUST_COEFFICIENT = (0.12, 0.165)  # of a 7" tri-blade, static: weaker than any measured, and the best
MARGIN = 1.27  # API 617: a mode this far above the running range counts as removed from it, however sharp it is
MODE_MIN = 250.0  # Hz, whatever the hover says
DRAG_AREA = 0.020  # m2 of the whole aircraft, assumed: the large end of a guess of 0.012 to 0.020
PITCH = 0.49  # pitch over diameter at which a 7x3.5's blades unload, assumed
# thrust against advance, as shares of the static thrust and of the advance at which it ends: the shape of one measured
# 5x3.75 three-blade, noted in an earlier study and not opened again
UNLOAD = ((0.0, 1.0), (0.22, 0.933), (0.33, 0.854), (0.44, 0.746), (0.55, 0.617), (0.67, 0.472), (0.78, 0.319),
          (0.89, 0.157), (1.0, 0.0))  # fmt: skip
ELECTRONICS_G = {"ESC": 16.0, "FC": 10.0, "capacitor": 10.0, "camera": 9.0, "VTX": 35.0, "receiver": 4.0,
                 "VTX antenna": 9.0, "battery lead and plug": 15.0, "straps": 8.0}  # fmt: skip


def all_up(frame_g: float, pack: float, motor: float = USUAL.motor) -> float:
    return frame_g + sum(ELECTRONICS_G.values()) + pack + len(P.QUADS) * (motor + PROP_G + PROP_NUT_G)


def _turns(thrust: float, ct: float) -> float:
    return sqrt(thrust / (ct * AIR * (P.PROP_D / 1000) ** 4))


def hover_band(frame_g: float) -> tuple[float, float]:
    """Turns per second in a hover: from the lightest load on the better prop to the heaviest on the weaker one."""
    light, heavy = all_up(frame_g, LIGHT_PACK), all_up(frame_g, HEAVY.pack, HEAVY.motor)
    lo, hi = (GRAVITY * g / 1000 / 4 for g in (light, heavy))
    return _turns(lo, THRUST_COEFFICIENT[1]), _turns(hi, THRUST_COEFFICIENT[0])


def level_flight(frame_g: float, speed: float) -> float:
    """Turns per second of the heaviest load in level flight at `speed` m/s, an estimate: the disc leans until its
    thrust balances weight and drag, and the wind through it unloads the blades. What a disc gains by moving is left
    out."""
    weight = GRAVITY * all_up(frame_g, HEAVY.pack, HEAVY.motor) / 1000
    drag = 0.5 * AIR * DRAG_AREA * speed**2
    thrust, axial = hypot(weight, drag) / 4, speed * drag / hypot(weight, drag)
    lo, hi = 20.0, 900.0
    for _ in range(60):
        n = (lo + hi) / 2
        share = np.interp(axial / (n * P.PROP_D / 1000) / PITCH, *zip(*UNLOAD, strict=True))
        lo, hi = (n, hi) if THRUST_COEFFICIENT[0] * share * AIR * n * n * (P.PROP_D / 1000) ** 4 < thrust else (lo, n)
    return n


def kept_up_to(frame_g: float, lowest: float) -> float:
    """m/s of level flight up to which the lowest mode stays MARGIN above the props' turns."""
    v = 0.0
    while MARGIN * max(level_flight(frame_g, v), hover_band(frame_g)[1]) <= lowest and v < 60:
        v += 0.1
    return round(v - 0.1, 1)


def gate(frame_g: float) -> float:
    return max(MODE_MIN, MARGIN * hover_band(frame_g)[1])


def lowest_modes(extra: float = 0.0) -> dict[str, float]:
    """The heaviest load: both modes of the beam, and the lowest of the 3D study."""
    return {**modes(HEAVY, extra), "the 3D study's lowest": P.ARM_3D["heavy"]}


PLACES = {  # y, z of the middle and (across, along, up) of what the body carries, mm, for its inertia
    "ESC": (0.0, 12.0, (46, 45, 8)), "FC": (0.0, 20.0, (42, 40, 8)), "capacitor": (31.0, 13.0, (27, 13, 13)),
    "camera": (51.0, 20.0, (22, 15, 22)), "VTX": (-46.0, 12.5, (25, 41, 12)), "receiver": (-6.0, 26.0, (18, 13, 4)),
    "VTX antenna": (-90.0, 40.0, (20, 20, 40)), "battery lead and plug": (-43.0, 28.0, (16, 20, 30)),
    "straps": (0.0, 45.0, (45, 20, 45)),
}  # fmt: skip


def body(pack: float) -> tuple[float, float, float]:
    """(g, g mm2 in pitch, g mm2 in roll) of all that hangs on the stack's bolts, about the parting line's height."""
    from . import accessories as ACC
    from . import gear as G

    size = next(s for n, s in G.PACKS.items() if ("21700" in n) == (pack >= HEAVY.pack))
    items = [
        (pack, 0.0, P.Z_FLAT + G.PAD_T + size[2] / 2, size),
        (C.RHO * GEO.PLATES["deck"]().solid().volume, 0.0, P.Z_DECK + 1.0, (50, 90, 2)),
    ]
    items += [(ELECTRONICS_G[n], *PLACES[n]) for n in ELECTRONICS_G]
    for a in ACC.assembly():
        if a.name not in ("cover", "boot"):
            for part in (a.part, *a.instances):
                b = part.bounding_box()
                c = b.center()
                items.append((ACC.grams(a), c.Y, c.Z, tuple(b.size)))
    items.append((14.0, 0.0, 10.0, (30, 30, 25)))  # the stack's screws, nuts and posts
    mass = sum(i[0] for i in items)
    pitch = sum(m * (y * y + (z - P.Z_MID) ** 2 + (s[1] ** 2 + s[2] ** 2) / 12) for m, y, z, s in items)
    roll = sum(m * ((z - P.Z_MID) ** 2 + (s[0] ** 2 + s[2] ** 2) / 12) for m, y, z, s in items)
    return mass, pitch, roll


# ---- what breaks it ------------------------------------------------------------------------------------------------
UP_MIN, SIDE_MIN = 1000.0, 1600.0  # N at the motor
TIE = 4e4  # N/mm for each mm of a tab: a stiff one. Ten times softer moves the worst load by 3 % and spreads it


@lru_cache
def tab_loads(tie: float = TIE, dx: float = 0.5) -> dict[str, list[tuple[float, float, float]]]:
    """{side: [(u, N on the tab for 1 N up at the motor, N at the motor at which it gives)]} with no glue in shear:
    half an arm (one web, half of each skin) as three beams that hang together only at the tabs."""
    um, h, tu, tl, tw = P.U_MOTOR, P.WEB_H, P.T_UPPER, P.T_LOWER, P.T_WEB
    u0, u1, *_ = C.web_line()
    e45, g45 = biased()
    n, nd = round(u1 / dx), 6  # at each node: lift, slope, the web's turn and shift, the skins' shifts
    x = np.arange(n + 1) * dx
    k = np.zeros((nd * (n + 1),) * 2)

    def add(terms, c):
        i, v = [q for q, _ in terms], np.array([q for _, q in terms])
        k[np.ix_(i, i)] += c * np.outer(v, v)

    for s in range(n):
        xm = x[s] + dx / 2
        b = P.arm_width(max(xm, 12.0)) / 2 - sum(w / 2 for a, c, w in C.windows() if a < xm < c)
        i, j, q = nd * s, nd * (s + 1), 1.0 if xm > u0 else 1e-6
        for g in (-(3**-0.5), 3**-0.5):
            r = (g + 1) / 2
            bend = [(i, (-6 + 12 * r) / dx**2), (i + 1, (-4 + 6 * r) / dx), (j, (6 - 12 * r) / dx**2),
                    (j + 1, (-2 + 6 * r) / dx)]  # fmt: skip
            add(bend, E * b * (tu**3 + tl**3) / 12 * dx / 2)
        add([(i + 4, -1 / dx), (j + 4, 1 / dx)], E * b * tu * dx)
        add([(i + 5, -1 / dx), (j + 5, 1 / dx)], E * b * tl * dx)
        add([(i + 2, -1 / dx), (j + 2, 1 / dx)], q * e45 * tw * h**3 / 12 * dx)
        add([(i + 3, -1 / dx), (j + 3, 1 / dx)], q * e45 * tw * h * dx)
        add([(i, -1 / dx), (j, 1 / dx), (i + 2, -0.5), (j + 2, -0.5)], q * g45 * tw * h * 5 / 6 * dx)
    held = {}
    for side in ("lower", "upper"):
        held[side] = []
        for m in C.tabs()[side]:
            c, half, rows = C.on_web(m)[0], C.tab_length(m) / 2, []
            for a in np.nonzero(np.abs(x - c) <= half)[0]:
                r = np.zeros(nd)
                if side == "upper":
                    r[4], r[1], r[3], r[2] = 1, tu / 2, -1, h / 2
                else:
                    r[5], r[1], r[3], r[2] = 1, -tl / 2, -1, -h / 2
                k[nd * a : nd * a + nd, nd * a : nd * a + nd] += tie * dx * np.outer(r, r)
                rows.append((a, r))
            held[side].append((c, 2 * half, rows))
    f = np.zeros(nd * (n + 1))
    s = P.MOTOR_CIRCLE / 2 / 2**0.5
    for a in (um - s, um + s):  # half an arm, two screw lines: a quarter of 1 N each
        f[nd * round(a / dx)] += 0.25
    fixed = [1, 2, 3, 4, 5, nd * round(U_BOLT / dx)]
    free = np.setdiff1d(np.arange(len(f)), fixed)
    v = np.zeros(len(f))
    v[free] = np.linalg.solve(k[np.ix_(free, free)], f[free])
    out = {}
    for side, t in (("lower", tl), ("upper", tu)):
        out[side] = []
        for c, length, rows in held[side]:
            q = abs(sum(tie * dx * (r @ v[nd * a : nd * a + nd]) for a, r in rows))
            out[side].append((round(c, 1), float(q), C.tab_limit(length, t) / float(q)))
    return out


def across(face, us) -> list[list[tuple[float, float]]]:
    """At each u: where a cut across the front right arm runs through the carbon, as [(v, v)], inside the arm's
    strip."""
    rings = []
    for w in (face.faces()[0].outer_wire(), *face.faces()[0].inner_wires()):
        n = max(40, int(w.length / 0.1))
        pts = np.array([(p.X, p.Y) for p in (w.position_at(i / n) for i in range(n))])
        rings.append(np.c_[pts.sum(1), pts[:, 1] - pts[:, 0]] / sqrt(2))
    out = []
    for u in us:
        hits = []
        for ring in rings:
            a, b = ring, np.roll(ring, -1, axis=0)
            on = (a[:, 0] > u) != (b[:, 0] > u)
            hits += list(a[on, 1] + (b[on, 1] - a[on, 1]) * (u - a[on, 0]) / (b[on, 0] - a[on, 0]))
        hits.sort()
        half = P.arm_width(u) / 2
        cuts = [(max(p, -half), min(q, half)) for p, q in zip(hits[::2], hits[1::2], strict=True)]
        out.append([(p, q) for p, q in cuts if q > p])
    return out


@lru_cache(maxsize=1)
def strength() -> dict[str, float]:
    """N at the motor at which each part alone reaches its limit, every tab slot counted as empty."""
    us = np.arange(40.0, P.U_MOTOR - 14.0, 0.5)
    lever = P.U_MOTOR - us
    d = P.WEB_H + (P.T_UPPER + P.T_LOWER) / 2
    up, lo = across(C.upper_skin().face, us), across(C.lower_skin().face, us)
    width = {k: np.array([sum(q - p for p, q in cut) for cut in cuts]) for k, cuts in (("up", up), ("lo", lo))}
    turn = {k: np.array([sum(q**3 - p**3 for p, q in cut) / 3 for cut in cuts]) for k, cuts in (("up", up), ("lo", lo))}
    b = np.array([P.arm_width(u) for u in us])
    loads = tab_loads()
    v = P.WEB_V[1] - P.T_WEB / 2 - P.MOTOR_CIRCLE / 2 / 2**0.5  # from a screw out to the web's inner face
    return {
        "up: upper skin": float((SIGMA * width["up"] * P.T_UPPER * d / lever).min()),
        "up: lower skin": float((SIGMA * width["lo"] * P.T_LOWER * d / lever).min()),
        "up: webs in shear": 2 * P.T_WEB * d * SIGMA / 4,  # cloth at 45 degrees; half of what theory gives
        "up: lower tabs, bare": min(f for *_x, f in loads["lower"]),
        "up: upper tabs, bare": min(f for *_x, f in loads["upper"]),
        "up: pad, from the screws to the webs": 4 * SIGMA * (3 * v + 5.7) * P.T_UPPER**2 / 6 / v,
        "side: both skins, slots empty": float(
            (SIGMA * (turn["up"] * P.T_UPPER + turn["lo"] * P.T_LOWER) / (b / 2) / lever).min()
        ),
    }


def weakest(way: str) -> tuple[float, str]:
    return min((n, name.split(": ")[1]) for name, n in strength().items() if name.startswith(way))


# ---- the checks ----------------------------------------------------------------------------------------------------
def mode_ok(lowest: float, frame_g: float) -> tuple[bool, str]:
    need, (lo, hi) = gate(frame_g), hover_band(frame_g)
    text = f"{lowest:.0f} Hz, at least {need:.0f}; hover {lo:.0f}-{hi:.0f} Hz"
    text += f", {100 * (lowest / hi - 1):+.0f} % from its top"
    return lowest >= need, text


def carried() -> dict[str, float]:
    """Grams of prints and screws on one arm, from the parts as they are drawn."""
    from .checks import PETG, TPU
    from .covers import R_OUT, boot, cover
    from .fastening import tip_hardware_mass

    cup = (cover() & GEO.cyl(*P.MOTORS[P.QUADS[0]], -30.0, 30.0, 2 * R_OUT + 0.2)).volume * PETG
    boot_g, screws = boot().volume * TPU, tip_hardware_mass()
    return {
        "boot": boot_g,
        "cup": cup,
        "screws": screws,
        "pad": boot_g + cup + screws,
        "line": cover().volume * PETG - cup,
    }


def checks(frame_g: float) -> list[Row]:
    rows: list[Row] = []
    found = lowest_modes()
    name, lowest = min(found.items(), key=lambda kv: kv[1])
    ok, text = mode_ok(lowest, frame_g)
    others = ", ".join(f"{k} {v:.0f}" for k, v in found.items() if k != name)
    rows.append(
        (
            f"the arms' lowest mode, {HEAVY.motor:g} g motors and a {HEAVY.pack:g} g pack",
            ok,
            f"{text} ({name}; {others})",
        )
    )
    need = MARGIN * hover_band(frame_g)[1]
    empty = P.ARM_3D["empty"]
    rows.append(("the same with every tab slot empty", empty >= need, f"{empty:.0f} Hz, at least {need:.0f}"))
    c = carried()
    detail = f"boot {c['boot']:.1f} + cup {c['cup']:.1f} + screws {c['screws']:.1f} = {c['pad']:.1f} g"
    rows.append(
        ("a pad carries no more than the study counted", c["pad"] <= PAD_MAX, f"{detail}, at most {PAD_MAX:.1f}")
    )
    rows.append(("nor does the arm", c["line"] <= LINE_G, f"{c['line']:.1f} g of cover along it, at most {LINE_G:g}"))
    for way, least in (("up", UP_MIN), ("side", SIDE_MIN)):
        n, what = weakest(way)
        rows.append(
            (
                f"an arm holds {least:g} N {way}ways at the motor"
                if way == "side"
                else f"an arm holds {least:g} N up at the motor, bare tabs, no glue in shear",
                n >= least,
                f"{n:.0f} N, first {what}",
            )
        )
    return rows


def notes(frame_g: float) -> list[str]:
    """What the gate does not cover, printed with every check."""
    out = []
    soft, need = P.ARM_3D["soft"], gate(frame_g)
    word = "OPEN" if soft < need else "NOTE"
    out.append(
        f"{word}  a laminate of 50 GPa instead of 60, heaviest load: {soft:.0f} Hz against {need:.0f}. A tap test "
        "decides"
    )
    lowest = min(lowest_modes().values())
    v = kept_up_to(frame_g, lowest)
    fast = level_flight(frame_g, 25.0)
    out.append(
        f"NOTE  level flight, an estimate: the lowest mode stays {100 * (MARGIN - 1):.0f} % above the props' turns up "
        f"to {v:.0f} m/s; at 25 m/s they reach {fast:.0f} Hz, {100 * (1 - fast / lowest):.0f} % below it"
    )
    lo, hi = hover_band(frame_g)
    out.append(
        f"NOTE  the blades' own beat in a hover, three per turn: {3 * lo:.0f}-{3 * hi:.0f} Hz. The mode in which "
        f"all four arms move together lies at {P.ARM_3D['together']:.0f} Hz. How loud it is depends on the damping, "
        "which nobody knows"
    )
    return out
