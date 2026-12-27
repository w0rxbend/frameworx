"""How stiff the arms' roots really are, and how the whole frame rings: a 3D finite-element study.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 \
        python studies/arm_fea.py            (from frames/orb; gmsh also needs the system's libGLU)

The method is that of the Armor Line (frames/griffin/studies/arm_fea.py), as frames/raptor has it. It writes
arm_fea.json beside itself and leaves the cases there that it did not solve: those of v1, the frame before this one,
were solved while its geometry was still here. Not part of `orb check`: the solvers are not among the frame's
dependencies. analysis.py carries the root springs fitted to that file, and a test holds the two together.

The quarter model is for the arms. One arm with its quarter of every plate, puck and standoff, cut along the two planes
of symmetry through the stack; quadratic tetrahedra; each plate an orthotropic 0/90 laminate with its fibres where the
cut file puts them. The front and the rear of the deck and of the top plate differ, so each is solved as a frame of its
own that is the same at both ends. The motor, the prop and what the pad carries are a mass spread over the pad, with a
moment of inertia against the pad's rocking because motor and prop stand above it; the wires and the clip are a mass
along the arm. How well the layers hold together is not known, so three cases are solved:

  parted  layers tied to each other only within TIE_R of a bolt; everywhere else they may slide and lift off, and as no
          contact is modelled they may also sink into each other. Every check in analysis.py goes by this case
  slip    the same, but they stay in touch over their whole faces and only slide
  bonded  layers tied over their whole faces, as if the preload held everywhere

A bolted sandwich, whose layers can lift off but not sink in, lies between the first and the last, as far as TIE_R is
right. A bolt's clamp spreads by about 30 degrees into the plate under its head, which makes 3.9 to 5.8 mm for the four
seats of an arm's bolts; `tie_check` holds what other radii would give. How the four arms move decides what the cut
planes do:

  in_phase  all four arms up together, the centre held at the stack bolts
  opposed   one diagonal pair up, the other down: the plates twist between them and the body stays still

Of the modes found, `arm_hz` is the lowest in which an arm bends and `twist_hz` the lowest in which it twists.

The half model is for the pack, the load and what stands on the ends of the plates. The quarter's mirrors hold the
middle of the frame still, and there is no pack on it. So the right half of the frame is solved as it is, nose and tail
and two arms, cut only at X = 0 (a mirror for the motions that are the same on both sides, a counter-mirror for those
that are opposite), free in the air, and with everything on board where it sits: `analysis.ABOARD`, a pack, and a load
or none. The pack is a mass spread over the top plate under it, the load one spread over the belly between the cargo
plate's bolts. It is solved with layers that part and with layers that slip. Every mode is listed with the place that
moves most in it.

`pull` is the newtons that run along each plate over the arm, between its two bolts, for one newton up at the motor.

The plane model is for a side load. The arm alone in plane stress, pushed sideways at its motor screws and held by its
two bolts: the most that each newton at the motor puts into it between them, along the fibres and in shear.

What it leaves out: bolt preload, friction, damping, the pack's own stiffness, how high the things on board stand over
the plates (but for the motors), the prop's gyroscopics and the printed parts' stiffness. The elastic constants are
assumed, not measured: a tap test decides."""

import argparse
import json
import os
import tempfile
from importlib.metadata import files, version
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from build123d import Plane, export_brep
from scipy.sparse.linalg import LinearOperator, eigsh, spsolve
from skfem import Basis, BilinearForm, ElementTetP2, ElementTriP2, ElementVector, MeshTet, MeshTri, asm
from skfem.helpers import dot, sym_grad

import orb  # noqa: F401 - configures the engine; must come before any other engine import

# isort: split
from stinger import equipment as E
from stinger import fastening
from stinger import frame as F
from stinger import params as P

RESULT = Path(__file__).with_suffix(".json")
CARBON = {"e": 60_000.0, "e3": 8_000.0, "g12": 4_500.0, "g13": 3_500.0, "nu12": 0.05, "nu13": 0.3}  # MPa, assumed
ALUMINIUM = {"e": 70_000.0, "e3": 70_000.0, "g12": 26_900.0, "g13": 26_900.0, "nu12": 0.3, "nu13": 0.3}
RHO = {"carbon": 1.55e-9, "aluminium": 2.7e-9}  # t/mm3
MOTIONS = {"in_phase": 1, "opposed": -1}  # +1: both cut planes are mirrors; -1: both are counter-mirrors
PAIRS = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]  # Voigt order
HOLDS = ("parted", "slip", "bonded")
TIE_R = 4.5  # mm round a bolt: where layers that part or slip still hold together
TIE_CHECK = (3.5, 6.0)  # and what else it might be


class Quarter:
    """One quarter of the frame, `end` = front or rear, turned so that its arm is the front right one."""

    def __init__(self, end: str, size: float, load: dict, weave: dict):
        self.load = load
        self.layers, self.arm = self._layers(end, weave), 0
        self.bolts = self._bolts(end)
        self.arms = [(0, P.MOTORS["front_right"], P.ARM_DIR)]
        self._assemble(*self._tetrahedra(size))

    @staticmethod
    def _layers(end: str, weave: dict) -> list[tuple]:
        """(name, solid, material, degrees of its fibres from X), the arm first."""
        quarter = E.box(0.0, -250.0 if end == "half" else 0.0, -50.0, 250.0, 250.0, 100.0)
        out = []
        for name, (part, material) in F.build().items():
            solid = part.mirror(Plane.XZ) if end == "rear" else part
            cut = solid & quarter
            if cut is None or not cut.solids() or cut.volume < 1.0:
                continue
            along = -P.ARM_ANGLE if end == "half" and "rear" in name else P.ARM_ANGLE
            fibres = along if name.startswith("arm_") else weave.get(name.rsplit("_", 1)[0], weave.get(name, 0))
            for s in cut.solids():
                out.append((name, s, material, fibres))
        return sorted(out, key=lambda y: not y[0].startswith("arm_"))

    @staticmethod
    def _bolts(end: str) -> list[tuple[float, float]]:
        s = -1.0 if end == "rear" else 1.0
        axes = {
            (round(x, 3), round(s * y, 3))
            for j in fastening.frame_joints()
            if abs(j.axis[2]) > 0.99 and j.name != "motor"
            for x, y, _z in j.at
        }
        return [(x, y) for x, y in axes if x > -0.1 and y > 0]

    def _tetrahedra(self, size: float):
        """Points, tetrahedra and each one's layer: the layers' touching faces share their nodes."""
        gmsh.initialize()
        try:
            gmsh.option.setNumber("General.Terminal", 0)
            occ = gmsh.model.occ
            with tempfile.TemporaryDirectory() as tmp:
                vols = []
                for i, (_n, solid, _m, _w) in enumerate(self.layers):
                    f = Path(tmp) / f"{i}.brep"
                    export_brep(solid, str(f))
                    vols.append(occ.importShapes(str(f), highestDimOnly=True))
            _out, parts = occ.fragment(vols[0], [v for vs in vols[1:] for v in vs])
            occ.synchronize()
            if any(len(vs) != 1 for vs in vols) or any(len(p) != 1 for p in parts):
                raise RuntimeError("a layer is not one solid in the model")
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

    def _assemble(self, p, t, r) -> None:
        points, cells, offset = [], [], 0  # every layer gets nodes of its own, tied again later
        for k in range(len(self.layers)):
            used = np.unique(t[r == k])
            index = np.zeros(len(p), int)
            index[used] = np.arange(len(used))
            points.append(p[used])
            cells.append(index[t[r == k]] + offset)
            offset += len(used)
        mesh = MeshTet(np.vstack(points).T.copy(), np.vstack(cells).T.copy())
        self.region = region = np.sort(r)
        self.element = element = ElementVector(ElementTetP2())
        self.mesh = mesh
        basis = Basis(mesh, element, intorder=4)
        self.nodes, self.x, self.n = offset, basis.doflocs, basis.N
        self.comp, self.layer = np.zeros(self.n, int), np.zeros(self.n, int)
        for k in range(3):
            self.comp[basis.nodal_dofs[k]] = k
            self.comp[basis.edge_dofs[k]] = k
        self.k = self.m = sp.csr_matrix((self.n, self.n))
        for i, (_n, _s, material, fibres) in enumerate(self.layers):
            part = Basis(mesh, element, intorder=4, elements=np.nonzero(region == i)[0])
            self.layer[np.unique(part.element_dofs)] = i
            c = stiffness(**(CARBON if material == "carbon" else ALUMINIUM), turn=fibres)
            rho = RHO[material]

            def inertia(u, v, _w, rho=rho):
                return rho * dot(u, v)

            self.k = self.k + self._bending(np.nonzero(region == i)[0], c)
            self.m = self.m + asm(BilinearForm(inertia), part)
        faces = np.minimum(np.abs(self.x[2] - P.Z_ARM), np.abs(self.x[2] - P.Z_MID)) < 1e-3
        self.pads, self.rock = [], []
        for layer, (mx, my), (c, d) in self.arms:
            on_arm = self.layer == layer
            dx, dy = self.x[0] - mx, self.x[1] - my
            along, across = dx * c + dy * d, -dx * d + dy * c
            pad = on_arm & (np.hypot(dx, dy) < 13.0)
            free = on_arm & (along > P.arm_edge_u() - P.ARM_LEN) & (along < -17.0)
            self.m = self.m + self.spread(pad, self.load["tip_g"]) + self.spread(free, self.load["line_g"])
            lifted = np.nonzero(pad & (self.comp == 2) & faces)[0]
            lifted = lifted[:: max(1, len(lifted) // 300)]  # enough to tell how it rocks, and the matrix stays sparse
            for v in (along, across):  # how far the pad rocks: about the axis across the arm, and about the arm's own
                v = v[lifted] - v[lifted].mean()
                self.rock.append(sp.csr_matrix((v / (v @ v), (np.zeros(len(v), int), lifted)), shape=(1, self.n)))
            self.pads.append(pad)
        self.pad = self.pads[0]
        self.m = self.m + sum(self.load["turn_g_mm2"] * 1e-6 * (r.T @ r) for r in self.rock)
        self.across = np.array([-P.ARM_DIR[1], P.ARM_DIR[0]])

    def spread(self, where: np.ndarray, grams: float) -> sp.csr_matrix:
        """The mass matrix of `grams` spread evenly over these nodes."""
        extra = np.zeros(self.n)
        for k in range(3):
            at = where & (self.comp == k)
            extra[at] = grams * 1e-6 / at.sum()
        return sp.diags(extra).tocsr()

    def _bending(self, elements: np.ndarray, c: np.ndarray, at_once: int = 5000) -> sp.csr_matrix:
        """The stiffness matrix of these elements, a few thousand at a time."""
        out = sp.csr_matrix((self.n, self.n))
        for start in range(0, len(elements), at_once):
            part = Basis(self.mesh, self.element, intorder=2, elements=elements[start : start + at_once])
            strain = np.array(
                [voigt(np.asarray(sym_grad(phi[0]))) for phi in part.basis]
            )  # shape, Voigt, element, point
            local = np.einsum("aieq,ij,bjeq,eq->eab", strain, c, strain, part.dx, optimize=True)
            dofs = part.element_dofs.T
            rows = np.repeat(dofs, dofs.shape[1], axis=1).ravel()
            columns = np.tile(dofs, (1, dofs.shape[1])).ravel()
            out = out + sp.csr_matrix((local.ravel(), (rows, columns)), shape=out.shape)
        return out

    def names(self, prefix) -> np.ndarray:
        return np.isin(self.layer, [i for i, y in enumerate(self.layers) if y[0].startswith(prefix)])

    def supports(self, motion: str) -> np.ndarray:
        """The two cut planes: a mirror lets a point move in the plane, a counter-mirror only square to it."""
        fixed = np.zeros(self.n, bool)
        for k in (0, 1):
            on = (np.abs(self.x[k]) < 1e-3) & (self.layer != self.arm)
            fixed |= on & ((self.comp == k) if MOTIONS[motion] > 0 else (self.comp != k))
        if motion == "in_phase":
            s = np.hypot(self.x[0] - P.S[0], self.x[1] - P.S[1]) < 3.0
            fixed |= s & (self.comp == 2) & ~self.names(("plate_top", "standoff"))
        return fixed

    def ties(self, hold: str, radius: float = TIE_R) -> sp.csr_matrix:
        """Joins the layers' touching nodes: round the bolts always, elsewhere as `hold` says."""
        near = np.min([np.hypot(self.x[0] - x, self.x[1] - y) for x, y in self.bolts], axis=0) <= radius
        whole = {"parted": np.zeros(self.n, bool), "slip": self.comp == 2, "bonded": np.ones(self.n, bool)}[hold]
        post = self.names("standoff")
        at = {}
        for i in range(self.n):
            at.setdefault((*np.round(self.x[:, i], 3), self.comp[i]), []).append(i)
        master = np.arange(self.n)
        for same in at.values():
            first = min(same, key=lambda i: self.layer[i])
            for i in same:
                if i != first and (whole[i] or near[i] or post[i] or post[first]):
                    master[i] = first
        for _ in range(3):
            master = master[master]
        kept, index = np.unique(master, return_inverse=True)
        return sp.csr_matrix((np.ones(self.n), (np.arange(self.n), index)), shape=(self.n, len(kept)))

    def pull(self, u: np.ndarray) -> float:
        """N along each of the two plates over the arm, averaged over a stretch between its bolts: the larger."""
        u0, u1 = P.ARM_BOLT_U[1] - 20.0, P.ARM_BOLT_U[1] - 10.0
        out = []
        for name in ("plate_bottom", "plate_mid"):
            k = next(i for i, y in enumerate(self.layers) if y[0] == name)
            basis = Basis(self.mesh, self.element, intorder=2, elements=np.nonzero(self.region == k)[0])
            e = voigt(np.asarray(sym_grad(basis.interpolate(u))))
            s = np.einsum("ij,jkl->ikl", stiffness(**CARBON, turn=self.layers[k][3]), np.array(e))
            c, d = P.ARM_DIR
            along = s[0] * c * c + s[1] * d * d + 2 * s[5] * c * d
            x = np.asarray(basis.global_coordinates())
            at = (x[0] - P.S[0]) * c + (x[1] - P.S[1]) * d
            off = np.abs(-(x[0] - P.S[0]) * d + (x[1] - P.S[1]) * c)
            inside = (at > u0) & (at < u1) & (off < P.LEG_R + 2.0)
            out.append(float(abs((along * basis.dx)[inside].sum()) / (u1 - u0)))
        return max(out)

    def eigen(self, tie, keep, mass, count: int):
        """The lowest modes, and the factorised matrix, still to be freed."""
        k = (tie.T @ self.k @ tie).tocsc()[keep][:, keep]
        m = (tie.T @ mass @ tie).tocsc()[keep][:, keep]
        k = (k + k.T) / 2
        shifted = (k + 1e2 * m).tocsr()  # the shift makes it regular; 1.6 Hz, so it changes nothing
        shifted.sort_indices()
        solver = pardiso()
        solver.factorize(shifted)
        back = LinearOperator(k.shape, lambda b: solver.solve(shifted, np.asarray(b, float).ravel()))
        return *eigsh(k, k=count, M=m, sigma=-1e2, OPinv=back), solver, shifted

    def solve(self, motion: str, hold: str, radius: float = TIE_R) -> dict:
        tie = self.ties(hold, radius)
        keep = np.nonzero(tie.T @ self.supports(motion).astype(float) == 0)[0]
        lam, shapes, solver, shifted = self.eigen(tie, keep, self.m, 6)

        def solution(b):
            return solver.solve(shifted, np.asarray(b, float).ravel())

        order = np.argsort(lam)
        hz = np.sqrt(np.clip(lam[order], 0, None)) / (2 * np.pi)
        real = hz > 5.0  # the rest are the whole frame moving freely
        res = {"modes_hz": [round(float(v), 1) for v in hz[real]]}
        moved = tie[:, keep] @ shapes[:, order][:, real]
        across, along = (np.abs(r @ moved).ravel() for r in self.rock)
        twists = along > 5.0 * across
        pad = np.abs(moved[self.pad & (self.comp == 2)]).max(axis=0)
        arms = pad > 0.5 * np.abs(moved[self.comp == 2]).max(axis=0)  # not a mode of a plate alone
        for name, which in (("arm_hz", ~twists & arms), ("twist_hz", twists)):
            if which.any():
                res[name] = res["modes_hz"][int(np.nonzero(which)[0][0])]
        f = np.zeros(self.n)
        at = self.pad & (self.comp == 2)
        f[at] = 1 / at.sum()
        g = (tie.T @ f)[keep]
        x = solution(g)
        res["k_up_n_mm"] = round(float(1 / (g @ x)), 1)
        res["pull"] = round(self.pull(np.asarray(tie[:, keep] @ x).ravel()), 2)
        if motion == "in_phase":  # in the other the whole frame can turn in its own plane
            f = np.zeros(self.n)
            for c in (0, 1):
                at = self.pad & (self.comp == c)
                f[at] = self.across[c] / at.sum()
            g = (tie.T @ f)[keep]
            res["k_side_n_mm"] = round(float(1 / (g @ solution(g))))
        solver.free_memory(everything=True)
        return res


class Half(Quarter):
    """The right half of the frame with everything on board, free in the air."""

    def __init__(self, size: float, load: dict, weave: dict):
        self.load = load
        self.layers = self._layers("half", weave)
        self.bolts = sorted({(x, s * y) for e, s in (("front", 1), ("rear", -1)) for x, y in self._bolts(e)})
        c, d = P.ARM_DIR
        ways = {"arm_front_right": (c, d), "arm_rear_right": (c, -d)}
        self.arms = [(i, P.MOTORS[y[0][4:]], ways[y[0]]) for i, y in enumerate(self.layers[:2])]
        self._assemble(*self._tetrahedra(size))
        self.tie = {hold: self.ties(hold) for hold in ("parted", "slip")}
        x, y, _z = self.x
        plate = np.logical_or.reduce([self.names(f"plate_{k}") for k in ("bottom", "mid", "top")])
        self.places = {
            "nose": plate & (y > 62.0),
            "tail": plate & (y < -62.0),
            "pack": self.names("plate_top") & (np.abs(y) <= 62.0),
            "middle": plate & ~self.names("plate_top") & (np.hypot(x, y) < 75.0) & (np.abs(y) <= 62.0),
            "arms": np.logical_or.reduce(self.pads),
        }

    def aboard(self, items: list) -> sp.csr_matrix:
        """The mass of [what, layer, [from y, to y], as far as x, grams of the pair or the whole] on this half."""
        out = sp.csr_matrix((self.n, self.n))
        for what, layer, (y0, y1), x1, grams in items:
            at = self.names(layer) & (self.x[1] >= y0) & (self.x[1] <= y1) & (self.x[0] <= x1)
            if not at.any():
                raise RuntimeError(f"nothing carries the {what}")
            out = out + self.spread(at, grams / 2)
        return out

    def modes(self, items: list, same: bool, hold: str, count: int = 14) -> list:
        """[Hz, the place that moves most] of each mode, `same`: left and right move alike, otherwise oppositely."""
        tie = self.tie[hold]
        cut = (np.abs(self.x[0]) < 1e-3) & ~self.names("arm_")
        fixed = cut & ((self.comp == 0) if same else (self.comp != 0))
        keep = np.nonzero(tie.T @ fixed.astype(float) == 0)[0]
        lam, shapes, solver, _k = self.eigen(tie, keep, self.m + self.aboard(items), count)
        solver.free_memory(everything=True)
        out = []
        for i in np.argsort(lam):
            hz = float(np.sqrt(max(lam[i], 0.0)) / (2 * np.pi))
            if hz > 5.0:  # the rest are the whole frame moving freely
                u = np.abs(tie[:, keep] @ shapes[:, i])
                most = {name: u[at].max() for name, at in self.places.items()}
                out.append([round(hz, 1), max(most, key=most.get)])
        return out


def side_arm(size: float = 0.5) -> dict:
    """MPa in the arm between its two bolts for one newton sideways at the motor, in plane stress: the greatest along
    the fibres, and the greatest shear. The bolts push on the half of their holes that faces them."""
    (u0, u1), length, t = P.ARM_BOLT_U, P.ARM_LEN, P.T_ARM
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "arm.brep"
            export_brep(F.SHEETS["arm"]().face(), str(f))
            gmsh.model.occ.importShapes(str(f))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", size)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 30)
        gmsh.model.mesh.generate(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        cells = gmsh.model.mesh.getElementsByType(2)[1].astype(int)
    finally:
        gmsh.finalize()
    index = np.zeros(int(tags.max()) + 1, int)
    index[tags.astype(int)] = np.arange(len(tags))
    used, cells = np.unique(index[cells], return_inverse=True)
    mesh = MeshTri(xyz.reshape(-1, 3)[used, :2].T.copy(), cells.reshape(-1, 3).T.copy())
    basis = Basis(mesh, ElementVector(ElementTriP2()), intorder=4)
    q, nu, g = CARBON["e"] / (1 - CARBON["nu12"] ** 2), CARBON["nu12"], CARBON["g12"]

    def stress(u):
        e = sym_grad(u)
        return q * (e[0, 0] + nu * e[1, 1]), q * (e[1, 1] + nu * e[0, 0]), 2 * g * e[0, 1]

    def bend(u, v, _w):
        (a, b, c), e = stress(u), sym_grad(v)
        return t * (a * e[0, 0] + b * e[1, 1] + 2 * c * e[0, 1])

    k, m = asm(BilinearForm(bend), basis), asm(BilinearForm(lambda u, v, _w: dot(u, v)), basis)
    x, y = basis.doflocs
    across = np.zeros(basis.N, bool)
    across[basis.nodal_dofs[1]] = across[basis.facet_dofs[1]] = True
    load = np.zeros(basis.N)
    for u, d, force in ((u1, 4.3, -(length - u0) / (u1 - u0)), (u0, P.D_M3, (length - u1) / (u1 - u0))):
        on = (np.abs(np.hypot(x - u, y) - d / 2) < 0.02) & across
        push = np.where(on, np.clip(np.sign(force) * y, 0, None), 0)
        load += force * push / push.sum()
    screws = np.array(F.motor_bolts((length, 0.0)))
    near = np.min([np.hypot(x - a, y - b) for a, b in screws], axis=0) < P.D_M3 / 2 + P.MOTOR_SLOT
    load += np.where(near & across, 1 / (near & across).sum(), 0)
    moved = basis.interpolate(spsolve((k + 1e-6 * m).tocsc(), load))  # soft springs hold it where it floats
    along, _across, shear = (np.abs(np.asarray(s)) for s in stress(moved))
    at = np.asarray(basis.global_coordinates())[0]
    between = (at > u0 + 4.0) & (at < u1 - 4.0)
    most = {"along_mpa_per_n": along, "shear_mpa_per_n": shear}
    return {name: round(float(s[between].max()), 4) for name, s in most.items()}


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


def study(size: float, load: dict, weave: dict, ends=("front", "rear"), motions=tuple(MOTIONS), holds=HOLDS) -> dict:
    out = {**load, "weave_deg": weave, "size_mm": size, "results": {}}
    for end in ends:
        q = Quarter(end, size, load, weave)
        out[f"nodes_{end}"] = q.nodes
        for motion in motions:
            for hold in holds:
                key = f"{end}/{motion}/{hold}"
                out["results"][key] = q.solve(motion, hold)
                print(f"{size:g} mm  {key:24s} {out['results'][key]}", flush=True)
    return out


def tie_check(size: float, load: dict, weave: dict) -> dict:
    """The lowest arm mode with layers that part, tied within other radii of the bolts."""
    q, out = Quarter("front", size, load, weave), {}
    for radius in sorted((TIE_R, *TIE_CHECK)):
        out[f"{radius:g} mm"] = q.solve("opposed", "parted", radius)["arm_hz"]
        print(f"{size:g} mm  front/opposed/parted, tied within {radius:g} mm: {out[f'{radius:g} mm']} Hz", flush=True)
    return {"size_mm": size, "what": "Hz, front/opposed/parted", "results": out}


def whole(size: float, load: dict, weave: dict, cases: dict) -> dict:
    """{hold: the modes of the whole frame, for each {name: what is on board}}."""
    half = Half(size, load, weave)
    out = {}
    for hold in half.tie:
        out[hold] = {"size_mm": size, "nodes": half.nodes, "results": {}}
        for name, items in cases.items():
            for same in (True, False):
                key = f"{name}/{'alike' if same else 'opposite'}"
                out[hold]["results"][key] = half.modes(items, same, hold)
                print(f"{size:g} mm  {hold:7s} {key:36s} {out[hold]['results'][key]}", flush=True)
    return out


def main():
    from orb import analysis as A
    from orb import sizing

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--size", type=float, default=4.0, help="largest element, mm")
    ap.add_argument("--whole", type=float, default=5.0, help="largest element of the half model, mm (3.5 GB at 5)")
    ap.add_argument("--check", type=float, default=5.0, help="a second mesh, to compare")
    ap.add_argument("--dry", action="store_true", help="print only, write nothing")
    args = ap.parse_args()
    inputs = A.study_inputs()
    case = study(args.size, inputs["load"], sizing.WEAVE)
    flown = {name: A.aboard(A.PACK_G, g) for name, g in A.LOADS.items()}
    flown = whole(args.whole, inputs["load"], sizing.WEAVE, flown)
    tied = tie_check(args.check, inputs["load"], sizing.WEAVE)
    side = side_arm()
    print("side load, arm between its bolts", side)
    other = study(args.check, inputs["load"], sizing.WEAVE, holds=HOLDS[:2])
    fitted = [round(A.fit_mode(case["results"]["/".join(c)]["arm_hz"]), 1) for c in A.CASES]
    print("ROOT", fitted)
    print("TWIST_ROOT", round(A.fit_twist(min(r["twist_hz"] for r in case["results"].values())), 1))
    lo, hi = A.hover_band()
    found = [(hz, place) for modes in flown["parted"]["results"].values() for hz, place in modes]
    print("WHOLE below", max((m for m in found if m[0] < (lo + hi) / 2), default=None), end="  ")
    print("next", min(m for m in found if m[0] > (lo + hi) / 2))
    print("PULL", max(r["pull"] for r in case["results"].values()))
    if args.dry:
        return
    old = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.exists() else {}
    data = {
        "what": "quarter, half and plane models of the frame, see arm_fea.py; stiffness in N/mm, modes in Hz",
        "solvers": {n: version(n) for n in ("gmsh", "scikit-fem", "pypardiso")},
        "carbon_mpa": CARBON,
        "frame": inputs,
        "cases": {"v1": old["cases"]["v1"], "v2": case} if old else {"v2": case},
        "whole": flown,
        "tie_check": tied,
        "side_arm": side,
        "mesh_check": other,
    }
    RESULT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
