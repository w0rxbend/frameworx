"""How stiff the arm's root really is: a 3D finite-element study of one quarter of the frame.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 \
        python studies/arm_fea.py            (from frames/griffin; gmsh also needs the system's libGLU)

It writes arm_fea.json beside itself, and leaves the cases there that it did not solve: those of v1.2, the frame
before this one, were solved while its geometry was still here. Not part of `griffin check`: the solvers are not
among the frame's dependencies. analysis.py carries the root springs fitted to that file, and a test holds the two
together.

The model. One arm with its quarter of every plate, cut along the aircraft's two planes of symmetry; quadratic
tetrahedra; each plate an orthotropic 0/90 laminate with its fibres where the cut file puts them. The motor, the
prop and what the pad carries are a mass spread over the pad, with a moment of inertia against the pad's rocking
because motor and prop stand above it; the shroud and the wires are a mass along the arm. Both loads are the most
that analysis.py allows. The layers never part. How well they hold together sideways is not known, so both ends are
solved:

  slip    layers tied to each other only round the bolts
  bonded  layers tied over their whole faces, as if the preload held everywhere

A bolted sandwich lies between the two. How the four arms move decides what the cut planes do, and what the
middle of the aircraft does:

  in_phase       all four arms up together, the centre held at the stack bolts
  opposed        one diagonal pair up, the other down: the plates twist between them and the body stays still
  in_phase_free  as in_phase, with the body as a mass on the stack bolts instead of a hold
  rocking_free   the two nose arms up, the two tail arms down, the body turning against them (left against right
                 is the same with a body that turns more easily, and so lies higher)
  rocking_held   the same with a body that cannot turn at all. No aircraft does this: it is the far limit

analysis.py uses the first two. The free cases are here to show that they lie above the opposed one. The body's mass
and its inertia come from the masses in gear.py and the parts on the aircraft, with the heaviest pack.

For every case: the modes, which of them is the arm twisting about its own axis (`twist_hz`), the stiffness, the first
mode with the motor's height left out (`flat_hz`: v1.2 was only solved that way), and `pull`, the newtons that run
along the clamp plate between the two arm bolts for one newton up at the motor.

What it leaves out: bolt preload, friction, damping, the prop's gyroscopics and the printed parts' stiffness. The
elastic constants are assumed, not measured: a tap test decides."""

import argparse
import json
import os
import tempfile
from dataclasses import dataclass
from importlib.metadata import files, version
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from build123d import Rot, export_brep
from scipy.sparse.linalg import LinearOperator, eigsh
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, MeshTet, asm
from skfem.helpers import dot, sym_grad

RESULT = Path(__file__).with_suffix(".json")
CARBON = {"e": 60_000.0, "e3": 8_000.0, "g12": 4_500.0, "g13": 3_500.0, "nu12": 0.05, "nu13": 0.3}  # MPa, assumed
ALUMINIUM = {"e": 70_000.0, "e3": 70_000.0, "g12": 26_900.0, "g13": 26_900.0, "nu12": 0.3, "nu13": 0.3}
RHO = {"carbon": 1.55e-9, "aluminium": 2.7e-9}  # t/mm3
MOTIONS = {  # per cut plane: +1 mirror, -1 counter-mirror; then what the centre does
    "in_phase": (1, 1, "held"),
    "opposed": (-1, -1, "still"),
    "in_phase_free": (1, 1, "free"),
    "rocking_free": (1, -1, "free"),
    "rocking_held": (1, -1, "held"),
}
PAIRS = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]  # Voigt order


@dataclass
class Layer:
    name: str
    solid: object  # in the arm's own axes
    fibres: float  # degrees from the arm
    material: str = "carbon"


@dataclass
class Case:
    label: str
    layers: list  # the arm first
    u_motor: float
    bolts: list  # (u, radius tied round it): the stack bolt first
    tip: float  # g on the pad
    line: float  # g along the arm
    turn: float  # g mm2 of the pad's load, against rocking about any axis across the motor's
    body: tuple  # g on the stack's bolts, and g mm2 nose up and down


# ---- the frame ------------------------------------------------------------------------------------------------
def _quarter(face, z0, z1):
    from griffin.shapes import prism, rect

    return Rot(0, 0, -45) * prism(face & rect(0, 0, 220, 220), z0, z1)


def v2() -> Case:
    from griffin import aircraft as X
    from griffin import analysis as A
    from griffin import carbon as C
    from griffin import gear as G
    from griffin import layout as L
    from griffin.shapes import cyl, prism

    layers = [Layer("arm", prism(C.arm_outline(), L.Z_ARM, L.Z_CLAMP), 0.0)]
    for name in ("floor", "clamp", "core", "deck"):
        p = C.PLATES[name]()
        layers.append(Layer(name, _quarter(p.face, p.z, p.z + p.thickness), p.weave - 45.0))
    layers.append(Layer("post", cyl(L.U_BOLT, 0, L.Z_FLOOR, L.Z_DECK, 5.0), 0.0, "aluminium"))
    bolts = [(L.STACK / 2 * 2**0.5, 4.3), (L.U_BOLT, 4.3), (L.U_BOLT2, 5.0)]
    tip = A.BARE_TIP + A.TIP_EXTRA_MAX
    body = max((X.body_turn(pack) for pack in G.PACKS), key=lambda b: b[1])
    return Case("v2.0", layers, L.U_MOTOR, bolts, tip, A.LINE_MAX, A.tip_turn(A.TIP_EXTRA_MAX), body)


CASES = {"v2.0": v2}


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
            raise RuntimeError(f"{case.label}: a layer is not one solid in the quarter model")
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
    co, si = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    rot = np.array([[co, -si, 0], [si, co, 0], [0, 0, 1]])
    full = np.einsum("ai,bj,ck,dl,ijkl->abcd", rot, rot, rot, rot, full)
    return np.array([[full[a + b] for b in PAIRS] for a in PAIRS])


def voigt(e):
    return [e[0, 0], e[1, 1], e[2, 2], 2 * e[1, 2], 2 * e[0, 2], 2 * e[0, 1]]


def pardiso():
    """The direct solver. `uv run --with` puts its library where pypardiso does not look, so say where it is."""
    lib = next(f for f in files("mkl") if "mkl_rt" in f.name)
    os.environ.setdefault("PYPARDISO_MKL_RT", str(lib.locate()))
    import pypardiso

    return pypardiso.PyPardisoSolver(mtype=11)


# ---- solution -----------------------------------------------------------------------------------------------------
class Quarter:
    """The assembled quarter: stiffness, mass, and where every unknown sits."""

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
        on_arm = self.layer == 0
        self.pad = on_arm & (np.hypot(self.x[0] - case.u_motor, self.x[1]) < 13.0)
        free = on_arm & (self.x[0] > 70.0) & (self.x[0] < case.u_motor - 17.0)
        extra = np.zeros(self.n)
        for k in range(3):
            for where, grams in ((self.pad, case.tip), (free, case.line)):
                at = where & (self.comp == k)
                extra[at] += grams * 1e-6 / at.sum()
        self.m = self.m + sp.diags(extra)
        # how far the pad rocks, as an average over its points: about the axis across the arm, and about the arm's own
        lifted = np.nonzero(self.pad & (self.comp == 2))[0]
        self.rock = []
        for c in (self.x[0], self.x[1]):
            c = c[lifted] - c[lifted].mean()
            self.rock.append(sp.csr_matrix((c / (c @ c), (np.zeros(len(c), int), lifted)), shape=(1, self.n)))
        self.high = sum(case.turn * 1e-6 * (r.T @ r) for r in self.rock)

    def names(self, *wanted) -> np.ndarray:
        return np.isin(self.layer, [i for i, y in enumerate(self.case.layers) if y.name in wanted])

    def supports(self, motion: str):
        """The two cut planes: a mirror lets a point move in the plane, a counter-mirror only square to it."""
        x, y = self.x[0], self.x[1]
        fixed = np.zeros(self.n, bool)
        rows, cols, vals = [], [], []
        for (nx, ny), sign in zip(((1, -1), (1, 1)), MOTIONS[motion][:2], strict=True):
            on = np.nonzero((np.abs(x * nx + y * ny) < 1e-3) & (self.layer != 0))[0]
            at = {}
            for i in on:
                at.setdefault((*np.round(self.x[:, i], 3), self.layer[i]), {})[self.comp[i]] = i
            held = (nx, ny) if sign > 0 else (-ny, nx)
            for q in at.values():
                if sign < 0:
                    fixed[q[2]] = True
                for i in (0, 1):
                    for j in (0, 1):
                        rows.append(q[i])
                        cols.append(q[j])
                        vals.append(0.5e7 * held[i] * held[j])
        r = self.case.bolts[0][0]
        stack = (self.comp == 2) & (np.hypot(x - r, y) < 3.0) & ~self.names("deck", "top_deck", "post")
        body = np.zeros(self.n)
        centre = MOTIONS[motion][2]
        if centre == "held":
            fixed |= stack
        elif centre == "free":  # a quarter of the body on this bolt; when it turns, by the bolt's distance r/sqrt(2)
            mass, turn = self.case.body
            grams = mass / 4 if motion == "in_phase_free" else turn / 4 / (r * r / 2)
            body[stack] = grams * 1e-6 / stack.sum()
        planes = sp.csr_matrix((vals, (rows, cols)), shape=(self.n, self.n))
        return fixed, planes, sp.diags(body)

    def ties(self, bonded: bool) -> sp.csr_matrix:
        """Joins the layers' touching nodes: across the faces always, along them round the bolts or everywhere."""
        near = np.min([np.hypot(self.x[0] - u, self.x[1]) - r for u, r in self.case.bolts], axis=0) <= 0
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

    def pull(self, u: np.ndarray) -> float:
        """N along the clamp plate, averaged over a stretch between the two arm bolts."""
        k = next(i for i, y in enumerate(self.case.layers) if y.name == "clamp")
        u0, u1 = self.case.bolts[2][0] - 20.0, self.case.bolts[2][0] - 10.0
        basis = Basis(self.mesh, self.element, intorder=2, elements=np.nonzero(self.region == k)[0])
        e = voigt(np.asarray(sym_grad(basis.interpolate(u))))
        c = stiffness(**CARBON, turn=self.case.layers[k].fibres)
        along = sum(c[0, j] * e[j] for j in range(6))
        at = np.asarray(basis.global_coordinates())[0]
        inside = (at > u0) & (at < u1)
        return float(abs((along * basis.dx)[inside].sum()) / (u1 - u0))

    def solve(self, motion: str, bonded: bool) -> dict:
        fixed, planes, body = self.supports(motion)
        tie = self.ties(bonded)
        keep = np.nonzero(tie.T @ fixed.astype(float) == 0)[0]
        k = (tie.T @ (self.k + planes) @ tie).tocsc()[keep][:, keep]
        k = (k + k.T) / 2
        res = {}
        for high in (False, True):
            m = (tie.T @ (self.m + body + (self.high if high else 0 * self.high)) @ tie).tocsc()[keep][:, keep]
            shifted = (k + 1e2 * m).tocsr()  # the shift makes it regular; 1.6 Hz, so it changes nothing
            shifted.sort_indices()
            solver = pardiso()
            solver.factorize(shifted)

            def solution(b, solver=solver, shifted=shifted):
                return solver.solve(shifted, np.asarray(b, float).ravel())

            lam, shapes = eigsh(k, k=4, M=m, sigma=-1e2, OPinv=LinearOperator(k.shape, solution))
            order = np.argsort(lam)
            hz = np.sqrt(np.clip(lam[order], 0, None)) / (2 * np.pi)
            real = hz > 5.0  # the rest are the whole frame moving freely
            if not high:
                res["flat_hz"] = round(float(hz[real][0]), 1)
                solver.free_memory(everything=True)
                continue
            res["modes_hz"] = [round(float(v), 1) for v in hz[real]]
            moved = tie[:, keep] @ shapes[:, order][:, real]
            across, along = (np.abs(r @ moved).ravel() for r in self.rock)
            twisting = np.nonzero(along > 5.0 * across)[0]
            if len(twisting):
                res["twist_hz"] = res["modes_hz"][int(twisting[0])]
        out = {}
        for name, c in (("up", 2), ("side", 1)):
            f = np.zeros(self.n)
            at = self.pad & (self.comp == c)
            f[at] = 1 / at.sum()
            g = (tie.T @ f)[keep]
            x = solution(g)
            out[name] = float(1 / (g @ x))
            if name == "up" and MOTIONS[motion][2] != "free":
                res["k_up_n_mm"] = round(out["up"], 1)
                res["pull"] = round(self.pull(np.asarray(tie[:, keep] @ x).ravel()), 2)
        solver.free_memory(everything=True)
        if motion == "in_phase":  # in every other motion the whole frame can slide or turn in its own plane
            res["k_side_n_mm"] = round(out["side"])
        return res


def study(names, size: float, motions=tuple(MOTIONS)) -> dict:
    out = {}
    for name in names:
        case = CASES[name]()
        q = Quarter(case, size)
        rows = {}
        for motion in motions:
            for bonded in (False, True):
                key = f"{motion}/{'bonded' if bonded else 'slip'}"
                rows[key] = q.solve(motion, bonded)
                print(f"{name} {size:g} mm  {key:21s} {rows[key]}", flush=True)
        out[name] = {"tip_g": case.tip, "line_g": case.line, "u_motor": round(case.u_motor, 2), "nodes": q.nodes}
        out[name] |= {
            "turn_g_mm2": round(case.turn),
            "body": {"mass_g": round(case.body[0]), "turn_g_mm2": round(case.body[1])},
        }
        out[name] |= {"size_mm": size, "results": rows}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cases", nargs="*", default=list(CASES), help="which frames: " + ", ".join(CASES))
    ap.add_argument("--size", type=float, default=3.0, help="largest element, mm")
    ap.add_argument("--check", type=float, default=4.5, help="a second mesh of v2.0, to compare (0: none)")
    ap.add_argument("--dry", action="store_true", help="print only, write nothing")
    args = ap.parse_args()
    cases = study(args.cases, args.size)
    other = study(["v2.0"], args.check, ("in_phase", "opposed")) if args.check and "v2.0" in args.cases else {}
    if args.dry:
        return
    from griffin import analysis as A

    old = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.exists() else {}
    data = {
        "what": "quarter model of the frame, see arm_fea.py; stiffness at the motor in N/mm, modes in Hz",
        "solvers": {n: version(n) for n in ("gmsh", "scikit-fem", "pypardiso")},
        "carbon_mpa": CARBON,
        "frame": A.study_inputs(),
        "cases": old.get("cases", {}) | cases,
        "mesh_check": old.get("mesh_check", {}) | other,
    }
    RESULT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
