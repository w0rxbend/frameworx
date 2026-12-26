"""How stiff the arms' roots really are: a 3D finite-element study of one half of the frame.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 \
        python studies/arm_fea.py            (from the frame's folder; gmsh also needs the system's libGLU)

It writes arm_fea.json beside itself. Not part of the frame's `check`: the solvers are not among its dependencies.
layout.py carries the root springs fitted to that file, `--fit` prints them, and a test holds the two together. The file
knows its frame by the folder it lies in, so that a sibling can take it over as it is.

The model. The frame's right half: a front arm, a rear arm and half of every plate, cut along the one plane of symmetry
that a frame with two arm angles still has; quadratic tetrahedra; each plate an orthotropic 0/90 laminate with its
fibres where the cut file puts them. The motor, the prop and what the pad carries are a mass spread over the pad, with a
moment of inertia against the pad's rocking because motor and prop stand above it; the shroud and the wires are a mass
along the arm. Both loads are the most that analysis.py allows. The layers never part. How well they hold together
sideways is not known, so both ends are solved:

  slip    layers tied to each other only round the bolts
  bonded  layers tied over their whole faces, as if the preload held everywhere

A bolted sandwich lies between the two. Each solution gives two ways of moving, told apart by the two motors' signs:

  held     left as right, the plates held at the stack bolts: `in_phase`, all four arms up together, and
           `rocking_held`, the nose arms up and the tail arms down. No aircraft does the second: its body would have to
           stand still in a vice. It is the far limit
  free     left as right, the body a rigid mass on the stack bolts: `in_phase_free` and `rocking_free`
  counter  left against right, the body turning with the stack bolts: `opposed`, one diagonal pair up and the other
           down, and `rolling_free`, both right arms up and both left ones down

analysis.py uses `in_phase` and `opposed`. The free cases are here to show whether they lie above the opposed one. The
body's mass and inertia come from the masses in gear.py and the parts on the aircraft, with the pack that turns
hardest; its centre is taken to lie between the stack bolts.

For every motion: the modes from its own upwards, the first mode in which an arm twists about its own axis
(`twist_hz`), the stiffness at the motor of the softer arm, the same mode with the motor's height left out (`flat_hz`),
and `pull`, the newtons that run along the clamp plate between the two arm bolts for one newton up at the motor, on the
arm where they are most.

What it leaves out: bolt preload, friction, damping, the prop's gyroscopics and the printed parts' stiffness. The
elastic constants are assumed, not measured: a tap test decides."""

import argparse
import json
import os
import tempfile
from dataclasses import dataclass
from importlib import import_module
from importlib.metadata import files, version
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from build123d import export_brep
from scipy.sparse.linalg import LinearOperator, eigsh
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, MeshTet, asm
from skfem.helpers import dot, sym_grad

RESULT = Path(__file__).with_suffix(".json")
CARBON = {"e": 60_000.0, "e3": 8_000.0, "g12": 4_500.0, "g13": 3_500.0, "nu12": 0.05, "nu13": 0.3}  # MPa, assumed
ALUMINIUM = {"e": 70_000.0, "e3": 70_000.0, "g12": 26_900.0, "g13": 26_900.0, "nu12": 0.3, "nu13": 0.3}
RHO = {"carbon": 1.55e-9, "aluminium": 2.7e-9}  # t/mm3
SETUPS = {  # +1 left as right, -1 left against right; the motions with both motors up, and with one up and one down
    "held": (1, "in_phase", "rocking_held"),
    "free": (1, "in_phase_free", "rocking_free"),
    "counter": (-1, "rolling_free", "opposed"),
}
LOADED = ("in_phase", "opposed")  # the ones whose stiffness is asked for
PAIRS = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]  # Voigt order


@dataclass
class Layer:
    name: str
    solid: object  # in the aircraft's axes, x > 0
    fibres: float  # degrees from X
    material: str = "carbon"


@dataclass
class Case:
    layers: list  # the two arms first
    arms: list  # degrees from X
    u_motor: float
    bolts: list  # (u, radius tied round it): the stack bolt first
    stack: float  # the stack bolts' distance from both axes
    width: float  # of the clamp plate's ears
    tip: float  # g on each pad
    line: float  # g along each arm
    turn: float  # g mm2 of a pad's load, against rocking about any axis across the motor's
    body: tuple  # g on the stack bolts, and g mm2 nose up and down and rolling


# ---- the frame ------------------------------------------------------------------------------------------------
def frame(name: str) -> Case:
    X, A, C, G, L, S = (
        import_module(f"{name}.{m}") for m in ("aircraft", "analysis", "carbon", "gear", "layout", "shapes")
    )
    parts, half = C.parts(), S.box(0.0, -220.0, -50.0, 220.0, 220.0, 100.0)
    quads = ("front_right", "rear_right")
    layers = [Layer("arm", parts[f"arm_{q}"], C.axis(q)) for q in quads]
    layers += [Layer(n, parts[n] & half, C.PLATES[n]().weave) for n in ("floor", "clamp", "core", "deck")]
    for q in quads:
        a = np.radians(C.axis(q))
        x, y = L.U_BOLT * np.cos(a), L.U_BOLT * np.sin(a)
        layers.append(Layer("post", S.cyl(x, y, L.Z_FLOOR, L.Z_DECK, 5.0), 0.0, "aluminium"))
    bolts = [(L.STACK / 2 * 2**0.5, 4.3), (L.U_BOLT, 4.3), (L.U_BOLT2, 5.0)]
    pack = max(G.PACKS, key=lambda p: X.body_turn(p)[1])
    z0 = (L.Z_ARM + L.Z_CLAMP) / 2
    hung = [i for i in X.items(pack) if not i[0].startswith(X.ON_THE_ARMS)]
    roll = sum(g * (x**2 + (z - z0) ** 2 + (dx**2 + dz**2) / 12) for _n, g, (x, _y, z), (dx, _dy, dz) in hung)
    tip, turn = A.BARE_TIP + A.TIP_EXTRA_MAX, A.tip_turn(A.TIP_EXTRA_MAX)
    angles = [C.axis(q) for q in quads]
    body = (*X.body_turn(pack), roll)
    return Case(layers, angles, L.U_MOTOR, bolts, L.STACK / 2, C.W_CLAMP, tip, A.LINE_MAX, turn, body)


# ---- mesh -------------------------------------------------------------------------------------------------------
def tetrahedra(case: Case, size: float):
    """Points, tetrahedra and each one's layer: the layers' touching faces share their nodes."""
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        with tempfile.TemporaryDirectory() as tmp:
            vols = []
            for i, layer in enumerate(case.layers):
                f = Path(tmp) / f"{i}.brep"
                export_brep(layer.solid, str(f))
                vols.append(occ.importShapes(str(f), highestDimOnly=True))
        _out, parts = occ.fragment(vols[0], [v for vs in vols[1:] for v in vs])
        occ.synchronize()
        if any(len(vs) != 1 for vs in vols) or any(len(p) != 1 for p in parts):
            raise RuntimeError("a layer is not one solid in the half model")
        for key, value in (("MeshSizeMax", size), ("MeshSizeMin", 0.4 * size), ("MeshSizeFromCurvature", 7)):
            gmsh.option.setNumber(f"Mesh.{key}", value)
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        index = np.zeros(int(tags.max()) + 1, int)
        index[tags.astype(int)] = np.arange(len(tags))
        t, r = [], []
        for k, p in enumerate(parts):
            nodes = gmsh.model.mesh.getElements(3, p[0][1])[2][0]
            cells = index[nodes.astype(int)].reshape(-1, 4)
            t.append(cells)
            r += [k] * len(cells)
        return xyz.reshape(-1, 3), np.vstack(t), np.array(r)
    finally:
        gmsh.finalize()


# ---- material -----------------------------------------------------------------------------------------------------
def stiffness(e, e3, g12, g13, nu12, nu13, turn=0.0):
    """A 0/90 plate's 6 x 6 stiffness, its fibres `turn` degrees from X."""
    s = np.zeros((6, 6))
    s[0, 0] = s[1, 1] = 1 / e
    s[2, 2] = 1 / e3
    s[0, 1] = s[1, 0] = -nu12 / e
    s[0, 2] = s[2, 0] = s[1, 2] = s[2, 1] = -nu13 / e
    s[3, 3] = s[4, 4] = 1 / g13
    s[5, 5] = 1 / g12
    c = np.linalg.inv(s)
    full = np.zeros((3,) * 4)
    for i, (a, b) in enumerate(PAIRS):
        for j, (p, q) in enumerate(PAIRS):
            for x, y in {(a, b), (b, a)}:
                for z, w in {(p, q), (q, p)}:
                    full[x, y, z, w] = c[i, j]
    rot = turned(turn)
    full = np.einsum("ai,bj,ck,dl,ijkl->abcd", rot, rot, rot, rot, full)
    return np.array([[full[a + b] for b in PAIRS] for a in PAIRS])


def turned(degrees: float) -> np.ndarray:
    co, si = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return np.array([[co, -si, 0], [si, co, 0], [0, 0, 1]])


def voigt(e):
    return [e[0, 0], e[1, 1], e[2, 2], 2 * e[1, 2], 2 * e[0, 2], 2 * e[0, 1]]


def pardiso():
    """The direct solver. `uv run --with` puts its library where pypardiso does not look, so say where it is."""
    lib = next(f for f in files("mkl") if "mkl_rt" in f.name)
    os.environ.setdefault("PYPARDISO_MKL_RT", str(lib.locate()))
    import pypardiso

    return pypardiso.PyPardisoSolver(mtype=11)


# ---- solution -----------------------------------------------------------------------------------------------------
class Half:
    """The assembled half: stiffness, mass, and where every unknown sits."""

    def __init__(self, case: Case, size: float):
        self.case = case
        p, t, r = tetrahedra(case, size)
        points, cells, offset = [], [], 0  # every layer gets nodes of its own, tied again later
        for k in range(len(case.layers)):
            used = np.unique(t[r == k])
            index = np.zeros(len(p), int)
            index[used] = np.arange(len(used))
            points.append(p[used])
            cells.append(index[t[r == k]] + offset)
            offset += len(used)
        mesh = MeshTet(np.vstack(points).T.copy(), np.vstack(cells).T.copy())
        region = np.sort(r)
        element = self.element = ElementVector(ElementTetP2())
        self.mesh, self.region = mesh, region
        basis = Basis(mesh, element, intorder=4)
        self.nodes, self.x, self.n = offset, basis.doflocs, basis.N
        self.comp, self.layer = np.zeros(self.n, int), np.zeros(self.n, int)
        for k in range(3):
            self.comp[basis.nodal_dofs[k]] = k
            self.comp[basis.edge_dofs[k]] = k
        self.k = self.m = sp.csr_matrix((self.n, self.n))
        for i, layer in enumerate(case.layers):
            part = Basis(mesh, element, intorder=4, elements=np.nonzero(region == i)[0])
            self.layer[np.unique(part.element_dofs)] = i
            c = stiffness(**(CARBON if layer.material == "carbon" else ALUMINIUM), turn=layer.fibres)
            rho = RHO[layer.material]

            def bend(u, v, _w, c=c):
                a, b = voigt(sym_grad(u)), voigt(sym_grad(v))
                return sum(c[i, j] * a[j] * b[i] for i in range(6) for j in range(6) if abs(c[i, j]) > 1e-6)

            def inertia(u, v, _w, rho=rho):
                return rho * dot(u, v)

            self.k = self.k + asm(BilinearForm(bend), part)
            self.m = self.m + asm(BilinearForm(inertia), part)
        self.along = [turned(-a) @ self.x for a in case.arms]  # every point in each arm's own axes
        extra = np.zeros(self.n)
        self.pads, self.moves, self.rock, high = [], [], [], []
        for i, at in enumerate(self.along):
            on_arm = self.layer == i
            pad = on_arm & (np.hypot(at[0] - case.u_motor, at[1]) < 13.0)
            free = on_arm & (at[0] > 70.0) & (at[0] < case.u_motor - 17.0)
            for k in range(3):
                for where, grams in ((pad, case.tip), (free, case.line)):
                    here = where & (self.comp == k)
                    extra[here] += grams * 1e-6 / here.sum()
            self.pads.append(pad)
            self.moves.append([self.mean(pad & (self.comp == k)) for k in range(3)])
            # how far the pad rocks, as an average over its points: about the axis across the arm, and about its own
            lifted = np.nonzero(pad & (self.comp == 2))[0]
            for c in (at[0], at[1]):
                c = c[lifted] - c[lifted].mean()
                row = sp.csr_matrix((c / (c @ c), (np.zeros(len(c), int), lifted)), shape=(1, self.n))
                self.rock.append(row)
                high.append(case.turn * 1e-6 * (row.T @ row))
        self.m = self.m + sp.diags(extra)
        self.high = sum(high)
        # the two stack bolts, by the plates and boards clamped on them
        x, y, s = self.x[0], self.x[1], case.stack
        clamped = (self.comp == 2) & ~self.names("deck", "post")
        self.stack = [clamped & (np.hypot(x - s, y - sign * s) < 3.0) for sign in (1, -1)]
        front, rear = (self.mean(at) for at in self.stack)
        self.lift, self.pitch, self.roll = (front + rear) / 2, (front - rear) / (2 * s), (front + rear) / (2 * s)

    def mean(self, at: np.ndarray) -> sp.csr_matrix:
        """The row that averages what lies at `at`."""
        return sp.csr_matrix(at / at.sum())

    def names(self, *wanted) -> np.ndarray:
        return np.isin(self.layer, [i for i, y in enumerate(self.case.layers) if y.name in wanted])

    def supports(self, setup: str):
        """What stands still, and half of the body as a rigid mass on the stack bolts. In the cut plane a mirror holds
        a point square to it, and a counter-mirror everything else."""
        cut = np.abs(self.x[0]) < 1e-3
        side = SETUPS[setup][0]
        fixed = cut & (self.comp == 0 if side > 0 else self.comp != 0)
        mass, pitch, roll = (g / 2 * 1e-6 for g in self.case.body)
        if setup == "held":
            fixed = fixed | self.stack[0] | self.stack[1]
            body = 0 * self.high
        elif setup == "free":
            body = mass * (self.lift.T @ self.lift) + pitch * (self.pitch.T @ self.pitch)
        else:
            body = roll * (self.roll.T @ self.roll)
        return fixed, body

    def ties(self, bonded: bool) -> sp.csr_matrix:
        """Joins the layers' touching nodes: across the faces always, along them round the bolts or everywhere."""
        near = np.zeros(self.n, bool)
        for at in self.along:
            for u, r in self.case.bolts[1:]:
                near |= np.hypot(at[0] - u, at[1]) <= r
        r, s = self.case.bolts[0][1], self.case.stack
        for sign in (1, -1):
            near |= np.hypot(self.x[0] - s, self.x[1] - sign * s) <= r
        post = self.names("post")
        at = {}
        for i in range(self.n):
            at.setdefault((*np.round(self.x[:, i], 3), self.comp[i]), []).append(i)
        master = np.arange(self.n)
        for same in at.values():
            first = min(same, key=lambda i: self.layer[i])
            for i in same:
                if i != first and (bonded or self.comp[i] == 2 or near[i] or post[i] or post[first]):
                    master[i] = first
        for _ in range(3):
            master = master[master]
        kept, index = np.unique(master, return_inverse=True)
        return sp.csr_matrix((np.ones(self.n), (np.arange(self.n), index)), shape=(self.n, len(kept)))

    def pull(self, u: np.ndarray, arm: int) -> float:
        """N along the clamp plate's ear, averaged over a stretch between this arm's two bolts."""
        k = next(i for i, y in enumerate(self.case.layers) if y.name == "clamp")
        u0, u1 = self.case.bolts[2][0] - 20.0, self.case.bolts[2][0] - 10.0
        basis = Basis(self.mesh, self.element, intorder=2, elements=np.nonzero(self.region == k)[0])
        rot = turned(-self.case.arms[arm])
        e = np.einsum("ai,bj,ij...->ab...", rot, rot, np.asarray(sym_grad(basis.interpolate(u))))
        c = stiffness(**CARBON, turn=self.case.layers[k].fibres - self.case.arms[arm])
        strain = voigt(e)
        along = sum(c[0, j] * strain[j] for j in range(6))
        at = np.einsum("ai,i...->a...", rot, np.asarray(basis.global_coordinates()))
        inside = (at[0] > u0) & (at[0] < u1) & (np.abs(at[1]) < self.case.width / 2 + 3.0)
        return float(abs((along * basis.dx)[inside].sum()) / (u1 - u0))

    def sort(self, shapes: np.ndarray) -> list[str]:
        """What each mode is: "same" or "other" by the motors' signs, "twist", or "" for one in the plates' plane."""
        up = np.array([np.ravel(m[2] @ shapes) for m in self.moves])
        flat = np.max([np.hypot(*(np.ravel(m[k] @ shapes) for k in (0, 1))) for m in self.moves], axis=0)
        rock = np.array([np.abs(np.ravel(r @ shapes)) for r in self.rock])
        across, along = rock[0::2].max(axis=0), rock[1::2].max(axis=0)
        out = []
        for i in range(shapes.shape[1]):
            if along[i] > 5.0 * across[i]:
                out.append("twist")
            elif np.abs(up[:, i]).max() < flat[i]:
                out.append("")
            else:
                out.append("same" if up[0, i] * up[1, i] > 0 else "other")
        return out

    def solve(self, setup: str, bonded: bool) -> dict:
        """{motion: its row}"""
        fixed, body = self.supports(setup)
        motions = dict(zip(("same", "other"), SETUPS[setup][1:], strict=True))
        tie = self.ties(bonded)
        keep = np.nonzero(tie.T @ fixed.astype(float) == 0)[0]
        k = (tie.T @ self.k @ tie).tocsc()[keep][:, keep]
        k = (k + k.T) / 2
        res = {m: {} for m in motions.values()}
        for high in (False, True):
            m = (tie.T @ (self.m + body + (self.high if high else 0 * self.high)) @ tie).tocsc()[keep][:, keep]
            shifted = (k + 1e2 * m).tocsr()  # the shift makes it regular; 1.6 Hz, so it changes nothing
            shifted.sort_indices()
            solver = pardiso()
            solver.factorize(shifted)

            def solution(b, solver=solver, shifted=shifted):
                return solver.solve(shifted, np.asarray(b, float).ravel())

            lam, shapes = eigsh(k, k=10, M=m, sigma=-1e2, OPinv=LinearOperator(k.shape, solution))
            order = np.argsort(lam)
            hz = np.sqrt(np.clip(lam[order], 0, None)) / (2 * np.pi)
            real = hz > 5.0  # the rest are the whole frame moving freely
            hz = [round(float(v), 1) for v in hz[real]]
            kinds = self.sort(tie[:, keep] @ shapes[:, order][:, real])
            for kind, motion in motions.items():
                first = kinds.index(kind)
                if not high:
                    res[motion]["flat_hz"] = hz[first]
                    continue
                res[motion]["modes_hz"] = [v for v, was in zip(hz, kinds, strict=True) if was == kind]
                if "twist" in kinds:
                    res[motion]["twist_hz"] = hz[kinds.index("twist")]
            if not high:
                solver.free_memory(everything=True)
        for kind, motion in motions.items():
            if motion not in LOADED:
                continue
            force = [1.0, 1.0 if kind == "same" else -1.0]
            if setup == "counter":  # loads that do not turn the frame: each by its motor's distance from the middle
                x = [np.cos(np.radians(a)) for a in self.case.arms]
                force = [np.mean(x) / x[0], -np.mean(x) / x[1]]
            f = sum(n * m[2] for n, m in zip(force, self.moves, strict=True))
            u = np.ravel(tie[:, keep] @ solution((tie.T @ np.ravel(f.toarray()))[keep]))
            turn = float((self.roll @ u)[0]) if setup == "counter" else 0.0
            up = [
                float((m[2] @ u)[0]) - turn * self.case.u_motor * np.cos(np.radians(a))
                for m, a in zip(self.moves, self.case.arms, strict=True)
            ]
            each = [float(n / v) for n, v in zip(force, up, strict=True)]
            res[motion]["k_up_n_mm"] = round(min(each), 1)
            res[motion]["k_up_each"] = [round(v, 1) for v in each]
            res[motion]["pull"] = round(max(self.pull(u, i) / abs(float(n)) for i, n in enumerate(force)), 2)
        solver.free_memory(everything=True)
        return res


def study(name: str, size: float, setups=tuple(SETUPS)) -> dict:
    case = frame(name)
    half, rows = Half(case, size), {}
    for setup in setups:
        for bonded in (False, True):
            for motion, row in half.solve(setup, bonded).items():
                key = f"{motion}/{'bonded' if bonded else 'slip'}"
                rows[key] = row
                print(f"{name} {size:g} mm  {key:21s} {row}", flush=True)
    return {
        "tip_g": case.tip,
        "line_g": case.line,
        "u_motor": round(case.u_motor, 2),
        "arms_deg": [round(a, 2) for a in case.arms],
        "nodes": half.nodes,
        "turn_g_mm2": round(case.turn),
        "body": dict(zip(("mass_g", "turn_g_mm2", "roll_g_mm2"), map(round, case.body), strict=True)),
        "size_mm": size,
        "results": rows,
    }


def fit(name: str, case: dict) -> None:
    """The numbers that layout.py carries."""
    A = import_module(f"{name}.analysis")
    keys = [f"{m}/{h}" for m in A.MOTIONS for h in A.HOLDS]
    rows, extra = [case["results"][k] for k in keys], case["tip_g"] - A.BARE_TIP
    roots = [A.fit_mode(r["modes_hz"][0], case["tip_g"], case["line_g"]) for r in rows]
    print("ARM_ROOT =", tuple(round(r) for r in roots), " # ", ", ".join(keys))
    print("ARM_TWIST_ROOT =", round(min(A.fit_twist(r["twist_hz"], extra) for r in rows), 1))
    print("ARM_PULL =", max(r["pull"] for r in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--frame", default=Path(__file__).resolve().parents[1].name, help="the package to study")
    ap.add_argument("--size", type=float, default=3.0, help="largest element, mm")
    ap.add_argument("--check", type=float, default=4.5, help="a second mesh, to compare (0: none)")
    ap.add_argument("--dry", action="store_true", help="print only, write nothing")
    ap.add_argument("--fit", action="store_true", help="solve nothing: print the springs that the written file gives")
    args = ap.parse_args()
    if args.fit:
        fit(args.frame, json.loads(RESULT.read_text(encoding="utf-8"))["cases"]["v2.0"])
        return
    fine = study(args.frame, args.size)
    fit(args.frame, fine)
    coarse = study(args.frame, args.check, ("held", "counter")) if args.check else None
    if args.dry:
        return
    data = {
        "what": "half model of the frame, see arm_fea.py; stiffness at the motor in N/mm, modes in Hz",
        "solvers": {n: version(n) for n in ("gmsh", "scikit-fem", "pypardiso")},
        "carbon_mpa": CARBON,
        "frame": import_module(f"{args.frame}.analysis").study_inputs(),
        "cases": {"v2.0": fine},
        "mesh_check": {"v2.0": coarse} if coarse else {},
    }
    RESULT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
