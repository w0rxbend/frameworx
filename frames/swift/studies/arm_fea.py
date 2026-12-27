"""3D finite elements of Swift's carbon box: how its arms ring when the hub between them gives.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 python studies/arm_fea.py

About 1 to 4 minutes a case; 2.5 GB of memory, 3.5 for the case "empty". It writes studies/arm_fea.json and prints the
lines for src/swift/params.py.

The right half of the aircraft, cut at X = 0, in quadratic tetrahedra; the cut's conditions give all motions: left as
right (all arms together, nose against tail) and left against right (roll, one diagonal pair against the other). The
aircraft is free. The body is a mass with its pitch and roll inertia on the stack's bolts. The motor, the prop, the boot
and the cup are rigid bodies that stand on the upper skin at their real heights. The cover's weight is spread along the
arm; its stiffness, and that of every other print, is left out.

Glued faces are shared. In the case "empty" the tabs' slots are open: only the webs' long edges hold. Left out: the M2
holes, the slot under the VTX, the screws' preload, damping. The laminate's constants are assumed."""

import argparse
import json
import os
import resource
import tempfile
import time
from dataclasses import dataclass
from importlib.metadata import files, version
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from build123d import Align, Box, Pos, export_brep, extrude
from scipy.sparse.linalg import LinearOperator, eigsh
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, MeshTet, asm
from skfem.helpers import dot, sym_grad

from swift import arm as A
from swift import carbon as C
from swift import geometry as GEO
from swift import params as P

RESULT = Path(__file__).with_name("arm_fea.json")
CARBON = {"e": P.E_CARBON, "e3": 8_000.0, "g12": A.G12, "g13": 3_500.0, "nu12": A.NU, "nu13": 0.3}  # MPa
ALUMINIUM = {"e": 70_000.0, "e3": 70_000.0, "g12": 26_923.0, "g13": 26_923.0, "nu12": 0.3, "nu13": 0.3}
RHO = {"carbon": C.RHO * 1e-6, "aluminium": 2.7e-9}  # t/mm3
PAIRS = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
PAD_R = 12.0  # what of the upper skin round the motor's axis moves with it


@dataclass
class Layer:
    name: str
    solid: object
    axes: np.ndarray  # the laminate's axes 1, 2, 3 as columns
    material: str = "carbon"


@dataclass(frozen=True)
class Case:
    load: A.Load
    slots: str = "filled"
    e: float = P.E_CARBON
    statics: bool = False
    old: bool = False
    size: float = 5.0  # largest element, mm


CASES = {
    "usual": Case(A.USUAL, statics=True),
    "heavy": Case(A.HEAVY),
    "soft": Case(A.HEAVY, e=50_000.0),
    "empty": Case(A.HEAVY, slots="empty", size=6.5),  # coarser: its slots cost many elements
    "old plate": Case(A.USUAL, old=True),
}


# ---- the parts -----------------------------------------------------------------------------------------------------
def flat(deg: float) -> np.ndarray:
    co, si = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[co, -si, 0], [si, co, 0], [0, 0, 1.0]])


def on_edge(deg: float, weave: float) -> np.ndarray:
    """A web along a line `deg` from X, its fibres `weave` degrees from that line."""
    co, si = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    along, up, through = np.array([co, si, 0]), np.array([0, 0, 1.0]), np.array([si, -co, 0])
    a, b = np.cos(np.radians(weave)), np.sin(np.radians(weave))
    return np.column_stack([a * along + b * up, a * up - b * along, through])


def box(slots: str) -> list[Layer]:
    """The box without the M2 holes and the VTX's slot, which cost many elements and no stiffness."""
    lower, upper = C.lower_outline(), GEO.outline()
    for xy in GEO.stack_holes():
        lower, upper = lower - GEO.disc(xy, P.D_M3), upper - GEO.disc(xy, P.D_M3)
    for xy in P.HULL_SCREWS:
        upper = upper - GEO.disc(xy, P.D_M3)
    for q in P.QUADS:
        upper = upper - GEO.disc(P.MOTORS[q], P.MOTOR_BORE)
        for xy in C.motor_screws(q):
            upper, lower = upper - GEO.disc(xy, P.D_M3), lower - GEO.disc(xy, P.KEY_MOTOR)
        for a, b, w in C.windows():
            hole = GEO.slot(P.on_arm(q, a + w / 2), P.on_arm(q, b - w / 2), w)
            upper, lower = upper - hole, lower - hole
        if slots == "empty":
            for f in C.slots("upper", q):
                upper = upper - f
            for f in C.slots("lower", q):
                lower = lower - f
    out = [
        Layer("lower", GEO.prism(lower, P.Z_BOX, P.Z_WEB), flat(C.SKIN_WEAVE)),
        Layer("upper", GEO.prism(upper, P.Z_UPPER, P.Z_PLATE), flat(C.SKIN_WEAVE)),
    ]
    blank = extrude(C.web_blank(), amount=P.T_WEB / 2, both=True)
    for q in P.QUADS:
        for s in (1, -1):
            if P.MOTORS[q][0] > 0:
                place = C.web_place(q, s)
                u0, u1, v0, v1 = C.web_line()
                a, b = P.on_arm(q, u0, s * v0), P.on_arm(q, u1, s * v1)
                turn = float(np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])))
                out.append(Layer(f"web {q} {s}", blank.moved(place), on_edge(turn, C.WEB_WEAVE)))
    for x, y in GEO.stack_holes():
        if x > 0:
            out.append(Layer(f"spacer {y:g}", Pos(x, y, P.Z_WEB) * C.spacer(), flat(0.0), "aluminium"))
    return out


OLD = {
    "t": 5.0,
    "u": 40.0,
    "w": (24.0, 14.0),
    "pad": 38.0,
    "prints": (12.9, 5.1, 12.6),
    "low": -7.0,
}  # the plate this box replaced: its
# thickness, its arm's taper from u, its pad; cup, foot and leg, screws, sleeves, g; the height of the first of them


def old_plate() -> list[Layer]:
    """The one-piece 5 mm plate of the first version, fibres along its arms."""

    def width(u):
        return max(OLD["w"][1], OLD["w"][0] * min(1.0, (P.U_MOTOR - u) / (P.U_MOTOR - OLD["u"])))

    f = GEO.body_face()
    for q in P.QUADS:
        us = [0.0, OLD["u"], *np.linspace(OLD["u"] + 4, P.U_MOTOR, 24)]
        side = [P.on_arm(q, u, width(u) / 2) for u in us] + [P.on_arm(q, u, -width(u) / 2) for u in reversed(us)]
        f = f + GEO.poly(side) + GEO.disc(P.MOTORS[q], OLD["pad"])
    f = GEO.close(f, P.BLEND)
    for xy in GEO.stack_holes() + list(P.HULL_SCREWS):
        f = f - GEO.disc(xy, P.D_M3)
    for q in P.QUADS:
        f = f - GEO.disc(P.MOTORS[q], 7.0)
        for a in (1, -1):
            for b in (1, -1):
                f = f - GEO.slot(
                    P.on_arm(q, P.U_MOTOR + 8 * a, 8 * b), P.on_arm(q, P.U_MOTOR + 9.5 * a, 9.5 * b), P.D_M3
                )
    windows = [GEO.soften(GEO.rect(-9.0, -9.0, 9.0, 9.0), 3.0), GEO.slot((0.0, -36.0), (0.0, -54.0), 10.0)]
    for s in (1, -1):
        windows += [
            GEO.slot((s * 17.6, -31.0), (s * 17.4, -36.0), 5.0),
            GEO.slot((s * 18.5, 25.0), (s * 17.0, 36.0), 5.0),
        ]
        windows += [GEO.slot((s * 14.5, -7.0), (s * 14.5, 7.0), 6.0)]
    for w in windows:
        f = f - w
    return [Layer("upper", GEO.prism(f, 0.0, OLD["t"]), flat(C.SKIN_WEAVE))]


def rides(case: Case) -> tuple[list, tuple]:
    """(what stands on a pad, what is spread along an arm)"""
    if not case.old:
        return A.lumps(case.load), A.LINE
    prints, screws, sleeves = OLD["prints"]
    pad = [(prints, OLD["low"], prints * (OLD["pad"] / 2) ** 2 / 2), (screws, -7.0, screws * 128.0)]
    return A.lumps(case.load)[:2] + pad, (28.0, P.U_MOTOR - 18.6, sleeves)


# ---- mesh and matrices ----------------------------------------------------------------------------------------------
def tetrahedra(layers: list[Layer], size: float):
    keep = Pos(0, 0, -100) * Box(400, 800, 400, align=(Align.MIN, Align.CENTER, Align.MIN))
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", 2)
        occ = gmsh.model.occ
        with tempfile.TemporaryDirectory() as tmp:
            vols = []
            for i, layer in enumerate(layers):
                f = Path(tmp) / f"{i}.brep"
                export_brep(layer.solid & keep, str(f))
                vols += [(v, i) for v in occ.importShapes(str(f), highestDimOnly=True)]
        parts = [[vols[0][0]]]
        if len(vols) > 1:
            _out, parts = occ.fragment([vols[0][0]], [v for v, _ in vols[1:]])
        occ.synchronize()
        for key, value in (("MeshSizeMax", size), ("MeshSizeMin", 0.4 * size), ("MeshSizeFromCurvature", 7)):
            gmsh.option.setNumber(f"Mesh.{key}", value)
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        index = np.zeros(int(tags.max()) + 1, int)
        index[tags.astype(int)] = np.arange(len(tags))
        cells, region, seen = [], [], set()
        for (_v, i), pieces in zip(vols, parts, strict=True):
            for dim, tag in pieces:
                if dim == 3:
                    if tag in seen:
                        raise RuntimeError(f"{layers[i].name} overlaps another part")
                    seen.add(tag)
                    cells.append(index[gmsh.model.mesh.getElements(3, tag)[2][0].astype(int)].reshape(-1, 4))
                    region += [i] * len(cells[-1])
    finally:
        gmsh.finalize()
    p, t, region = xyz.reshape(-1, 3), np.vstack(cells), np.array(region)
    a = p[t[:, 0]]  # now and then a sliver of four points in one plane is left: its volume of nothing breaks the matrix
    vol = np.abs(np.einsum("ij,ij->i", p[t[:, 1]] - a, np.cross(p[t[:, 2]] - a, p[t[:, 3]] - a))) / 6
    return p, t[vol > 1e-7], region[vol > 1e-7]


def stiffness(m: dict, axes: np.ndarray) -> np.ndarray:
    s = np.zeros((6, 6))
    s[0, 0] = s[1, 1] = 1 / m["e"]
    s[2, 2] = 1 / m["e3"]
    s[0, 1] = s[1, 0] = -m["nu12"] / m["e"]
    s[0, 2] = s[2, 0] = s[1, 2] = s[2, 1] = -m["nu13"] / m["e"]
    s[3, 3] = s[4, 4] = 1 / m["g13"]
    s[5, 5] = 1 / m["g12"]
    c = np.linalg.inv(s)
    full = np.zeros((3,) * 4)
    for i, (a, b) in enumerate(PAIRS):
        for j, (p, q) in enumerate(PAIRS):
            for x, y in {(a, b), (b, a)}:
                for z, w in {(p, q), (q, p)}:
                    full[x, y, z, w] = c[i, j]
    full = np.einsum("ai,bj,ck,dl,ijkl->abcd", axes, axes, axes, axes, full)
    return np.array([[full[a + b] for b in PAIRS] for a in PAIRS])


def voigt(e):
    return [e[0, 0], e[1, 1], e[2, 2], 2 * e[1, 2], 2 * e[0, 2], 2 * e[0, 1]]


class Solver:
    """A direct solver told that the matrix is symmetric and positive: it keeps one triangle, half the memory. What
    rides on the carbon as rigid bodies would fill whole blocks of the matrix, a gigabyte and more; it is `rows` with a
    weight each instead, a + rows.T @ diag(weights) @ rows, and Woodbury's formula adds it to the solution."""

    def __init__(self, a, rows=None, weights=None):
        lib = next(f for f in files("mkl") if "mkl_rt" in f.name)
        os.environ.setdefault("PYPARDISO_MKL_RT", str(lib.locate()))
        import pypardiso

        self.solver = pypardiso.PyPardisoSolver(mtype=2)
        self.upper = sp.triu(a, format="csr")
        self.upper.sort_indices()
        self.solver.factorize(self.upper)
        self.rows = rows
        if rows is not None:
            self.back = self._plain(np.asfortranarray(rows.T.toarray()))
            self.small = np.linalg.inv(np.diag(1 / weights) + rows @ self.back)

    def _plain(self, b):
        return self.solver.solve(self.upper, b)

    def __call__(self, b):
        x = self._plain(np.asarray(b, float).ravel()).ravel()
        return x if self.rows is None else x - self.back @ (self.small @ (self.rows @ x))

    def free(self):
        self.solver.free_memory(everything=True)


class Half:
    def __init__(self, case: Case, body: tuple, size: float):
        self.layers = old_plate() if case.old else box(case.slots)
        self.body = body
        p, t, region = tetrahedra(self.layers, size)
        mesh = MeshTet(p.T.copy(), t.T.copy())
        element = ElementVector(ElementTetP2())
        basis = Basis(mesh, element, intorder=4)
        self.x, self.n = basis.doflocs, basis.N
        self.comp = np.zeros(self.n, int)
        for k in range(3):
            self.comp[basis.nodal_dofs[k]] = k
            self.comp[basis.edge_dofs[k]] = k
        self.k = self.m = sp.csr_matrix((self.n, self.n))
        skin, on_upper = np.zeros(self.n, bool), np.zeros(self.n, bool)
        self.grams = 0.0
        for i, layer in enumerate(self.layers):
            c = stiffness(CARBON | {"e": case.e} if layer.material == "carbon" else ALUMINIUM, layer.axes)
            rho = RHO[layer.material]

            def bend(u, v, _w, c=c):
                a, b = voigt(sym_grad(u)), voigt(sym_grad(v))
                return sum(c[i, j] * a[j] * b[i] for i in range(6) for j in range(6) if abs(c[i, j]) > 1e-6)

            def inertia(u, v, _w, rho=rho):
                return rho * dot(u, v)

            mine = np.nonzero(region == i)[0]
            for some in np.array_split(mine, max(1, len(mine) // 5000)):  # a whole skin at once takes gigabytes
                part = Basis(mesh, element, intorder=4, elements=some)
                dofs = np.unique(part.element_dofs)
                skin[dofs] |= layer.material == "carbon"
                on_upper[dofs] |= layer.name == "upper"
                self.k = self.k + asm(BilinearForm(bend), part)
                self.m = self.m + asm(BilinearForm(inertia), part)
                self.grams += 2 * float(part.dx.sum() * rho * 1e6)
        lumps, line = rides(case)
        extra, self.rows = np.zeros(self.n), []
        self.riding, self.weights = [], []  # every way a rigid body moves: its row, and its mass or inertia
        for mx, my in (xy for xy in P.MOTORS.values() if xy[0] > 0):
            c, s = mx / P.U_MOTOR, my / P.U_MOTOR
            du = (self.x[0] - mx) * c + (self.x[1] - my) * s
            dv = -(self.x[0] - mx) * s + (self.x[1] - my) * c
            pad = on_upper & (np.hypot(du, dv) < PAD_R)
            z = np.nonzero(pad & (self.comp == 2))[0]
            rows = {"w": self._row(z, np.full(len(z), 1 / len(z)))}
            for name, d in (("rock", du), ("twist", dv)):
                q = d[z] - d[z].mean()
                rows[name] = self._row(z, q / (q @ q))
            ix, iy = np.nonzero(pad & (self.comp == 0))[0], np.nonzero(pad & (self.comp == 1))[0]
            for name, (cx, cy) in (("side", (-s, c)), ("along", (c, s))):
                shares = np.r_[np.full(len(ix), cx / len(ix)), np.full(len(iy), cy / len(iy))]
                rows[name] = self._row(np.r_[ix, iy], shares)
            level = self.x[2][ix].mean()  # the two rows in the skin's plane are averages at this height
            for m, h, turn in lumps:
                up = P.Z_PLATE + h - level
                a, b = rows["along"] - up * rows["rock"], rows["side"] - up * rows["twist"]
                self.riding += [rows["w"], a, b, rows["rock"], rows["twist"]]
                self.weights += [m * 1e-6] * 3 + [turn * 1e-6] * 2
            for k in range(3):
                u = du + P.U_MOTOR
                on = skin & (self.comp == k) & (u > line[0]) & (u < line[1]) & (np.abs(dv) < 14.5)
                extra[on] += line[2] * 1e-6 / on.sum()
            self.rows.append(rows)
        self.lumps = lumps
        self.m = self.m + sp.diags(extra)

    def _row(self, at, val):
        return sp.csr_matrix((val, (np.zeros(len(at), int), at)), shape=(1, self.n))

    def _bolt(self, x, y, comp):
        return (self.comp == comp) & (np.hypot(self.x[0] - x, self.x[1] - y) < 3.4)

    def supports(self, mirror: bool, held: bool):
        """(fixed unknowns, the body's mass on its bolts, rows and weights of its other motions) of the free half, or
        with the stack's bolts held."""
        cut = np.abs(self.x[0]) < 1e-3
        fixed = cut & (self.comp == 0) if mirror else cut & (self.comp != 0)
        add, (mass, pitch, roll) = sp.csr_matrix((self.n, self.n)), self.body
        bolts = [xy for xy in GEO.stack_holes() if xy[0] > 0]
        rows = []
        for x, y in bolts:
            at = np.nonzero(self._bolt(x, y, 2))[0]
            rows.append(self._row(at, np.full(len(at), 1 / len(at))))
            for k in (0, 1):
                on = self._bolt(x, y, k)
                add = add + sp.diags(on * (mass / 2 / len(bolts) * 1e-6 / on.sum()))
            if held:
                fixed = fixed | self._bolt(x, y, 2)
        if held:
            return fixed, add, [], []
        if mirror:
            ys = np.array([y for _x, y in bolts])
            heave = sum(rows) / len(rows)
            turn = sum(float(y) * r for y, r in zip(ys, rows, strict=True)) / float(ys @ ys)
            return fixed, add, [heave, turn], [mass / 2 * 1e-6, pitch / 2 * 1e-6]
        xs = np.array([x for x, _y in bolts])
        turn = sum(float(x) * r for x, r in zip(xs, rows, strict=True)) / float(xs @ xs)
        return fixed, add, [turn], [roll / 2 * 1e-6]

    def modes(self, mirror: bool, count: int = 8) -> list[dict]:
        fixed, add, body, heavy = self.supports(mirror, False)
        keep = np.nonzero(~fixed)[0]
        riding = sp.vstack(self.riding + body).tocsr()[:, keep]
        weights = np.array(self.weights + heavy)
        k, m = self.k.tocsr()[keep][:, keep], (self.m + add).tocsr()[keep][:, keep]
        k = ((k + k.T) / 2).tocsc()
        solver = Solver(k + 1e3 * m, riding, 1e3 * weights)
        mass = LinearOperator(k.shape, lambda x: m @ x + riding.T @ (weights * (riding @ x)), dtype=float)
        lam, v = eigsh(k, k=count, M=mass, sigma=-1e3, OPinv=LinearOperator(k.shape, solver, dtype=float))
        solver.free()
        out = []
        for i in np.argsort(lam):
            hz = float(np.sqrt(max(lam[i], 0.0)) / (2 * np.pi))
            if hz < 12.0:
                continue  # the whole aircraft moving freely
            full = np.zeros(self.n)
            full[keep] = v[:, i]
            got = [{n: float((r @ full).item()) for n, r in rows.items()} for rows in self.rows]
            part = {"bend": 0.0, "twist": 0.0, "side": 0.0}
            for g in got:
                for mm, h, turn in self.lumps:
                    part["bend"] += mm * (g["w"] ** 2 + (g["along"] - h * g["rock"]) ** 2) + turn * g["rock"] ** 2
                    swing = g["side"] - h * g["twist"]
                    part["side"] += mm * g["side"] ** 2
                    part["twist"] += mm * (swing**2 - g["side"] ** 2) + turn * g["twist"] ** 2
            together = got[0]["w"] * got[1]["w"] >= 0
            out.append(
                {
                    "hz": round(hz, 1),
                    "kind": max(part, key=part.get),
                    "front_and_rear": "alike" if together else "opposed",
                }
            )
        return out

    def static(self, mirror: bool, signs: tuple, name: str) -> float:
        """N/mm at the motor (up, side), N m/rad (twist), the body held at the stack's bolts."""
        fixed = self.supports(mirror, True)[0]
        keep = np.nonzero(~fixed)[0]
        k = self.k.tocsr()[keep][:, keep]
        k = (k + k.T) / 2 + 40.0 * self.m.tocsr()[keep][:, keep]  # 1 Hz: no motion of the whole is quite free
        if mirror:  # a mirrored half can slide along y; the loads are balanced, so this spring carries nothing
            at = np.nonzero(np.any([self._bolt(x, y, 1) for x, y in GEO.stack_holes()], axis=0))[0]
            row = self._row(at, np.full(len(at), 1 / len(at))).tocsr()[:, keep]
            k = k + 1e4 * (row.T @ row)
        row = {"up": "w", "side": "side", "twist": "twist"}[name]
        f = np.asarray(sum(s * r[row] for s, r in zip(signs, self.rows, strict=True)).todense()).ravel()
        solver = Solver(k.tocsr(), sp.vstack(self.riding).tocsr()[:, keep], 40.0 * np.array(self.weights))
        u = np.zeros(self.n)
        u[keep] = solver(f[keep])
        solver.free()
        give = float((self.rows[0][row] @ u)[0]) * signs[0]
        return round(1 / give / (1000 if name == "twist" else 1), 1)


def run(name: str, case: Case, size: float) -> dict:
    t0 = time.time()
    body = A.body(case.load.pack)
    h = Half(case, body, size)
    left = {"alike": h.modes(True), "opposed": h.modes(False)}  # the left half against the right one
    every = sorted((m | {"left_and_right": k} for k, ms in left.items() for m in ms), key=lambda m: m["hz"])
    out = {"lowest_hz": every[0]["hz"], "modes": [m for m in every if m["hz"] < 700.0]}
    out["together_hz"] = next(
        m["hz"] for m in every if m["kind"] == "bend" and m["left_and_right"] == m["front_and_rear"] == "alike"
    )
    out |= {"carbon_and_spacers_g": round(h.grams, 1), "body_g_gmm2": [round(x) for x in body]}
    out |= {"size_mm": size, "unknowns": int(h.n)}
    if case.statics:
        out["k_up_opposed"] = h.static(False, (1, -1), "up")
        out["k_side"] = h.static(True, (1, -1), "side")
        out["k_twist"] = h.static(True, (1, 1), "twist")
    print(f"{name:10s} lowest {out['lowest_hz']} Hz: " + " ".join(f"{m['hz']:.0f}{m['kind'][0]}" for m in every[:9])
          + f"  [{h.n} unknowns, {time.time() - t0:.0f} s, "
          f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB at most]", flush=True)  # fmt: skip
    return out


def springs(usual: dict) -> tuple:
    """The beam's root springs that give the study's own frequencies."""
    ms = usual["modes"]
    opposed = next(
        m["hz"] for m in ms if m["kind"] == "bend" and m["left_and_right"] == m["front_and_rear"] == "opposed"
    )
    swing = min(m["hz"] for m in ms if m["kind"] != "bend" and m["left_and_right"] == "alike")
    return A.fit_springs(A.Beam(), A.lumps(A.USUAL), opposed, swing, usual["k_side"], usual["k_twist"] * 1000)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cases", nargs="*", default=list(CASES), help="which: " + ", ".join(CASES))
    ap.add_argument("--size", type=float, default=0.0, help="largest element, mm (0: each case's own)")
    ap.add_argument("--dry", action="store_true", help="print only, write nothing")
    args = ap.parse_args()
    inputs = json.loads(json.dumps(A.study_inputs()))
    old = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.exists() else {}
    cases = old["cases"] if old.get("inputs") == inputs else {}
    for name in args.cases:
        cases[name] = run(name, CASES[name], args.size or CASES[name].size)
        if not args.dry:
            data = {
                "what": "half model of the free aircraft, see arm_fea.py; modes in Hz, N/mm and N m/rad at the motor",
                "solvers": {n: version(n) for n in ("gmsh", "scikit-fem", "pypardiso")},
                "carbon_mpa": CARBON,
                "inputs": inputs,
                "cases": cases,
            }
            RESULT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    if "usual" in cases:
        print(f"ARM_ROOT = {springs(cases['usual'])}")
    if CASES.keys() <= cases.keys():
        lows = {n.split()[0]: cases[n]["lowest_hz"] for n in CASES}
        print(f"ARM_3D = {lows | {'together': cases['heavy']['together_hz']}}")


if __name__ == "__main__":
    main()
