"""How hard an arm's shroud snaps: a 3D finite-element check of the hand formula in arm_module.clip.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 python studies/shroud_clip.py
                                                 (from frames/blizzard; gmsh also needs the system's libGLU)

It writes shroud_clip.json beside itself. Not part of `blizzard check`: the solvers are not among the frame's
dependencies. A test holds the hand formula's strain to this file: the formula must stay the higher of the two.

The model. Half of one shroud, cut along the arm, as an even plastic of PETG_E (assumed); quadratic tetrahedra. Both
lips of the half are pushed outward together by their own reach, as when the shroud is pulled over the arm, and the
block over the outer bolt's nut stands still. Small deflections, no friction, no layers: a print is weaker between
its layers; those run along the bending here, so it does not pull them apart. The strain is the largest anywhere
more than a wall's thickness above the lips, where the push itself is applied."""

import argparse
import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import gmsh
import numpy as np
from build123d import export_brep
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, MeshTet, asm, condense, solve
from skfem.helpers import ddot, eye, sym_grad, trace

from blizzard import arm_module as M
from blizzard import layout as L

RESULT = Path(__file__).with_suffix(".json")
POISSON = 0.36


def mesh(size: float) -> MeshTet:
    part = M.shroud_part() & M.box(0.0, 0.0, -10.0, 200.0, 60.0, 60.0)
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "half.brep"
            export_brep(part, str(f))
            gmsh.model.occ.importShapes(str(f), highestDimOnly=True)
        gmsh.model.occ.synchronize()
        for key, value in (("MeshSizeMax", size), ("MeshSizeMin", 0.3 * size)):
            gmsh.option.setNumber(f"Mesh.{key}", value)
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        index = np.zeros(int(tags.max()) + 1, int)
        index[tags.astype(int)] = np.arange(len(tags))
        cells = index[gmsh.model.mesh.getElements(3)[2][0].astype(int)].reshape(-1, 4)
        used, cells = np.unique(cells, return_inverse=True)
        return MeshTet(xyz.reshape(-1, 3)[used].T, cells.reshape(-1, 4).T)
    finally:
        gmsh.finalize()


def spread(size: float) -> dict:
    """The half shroud with both its lips pushed out by their reach."""
    m = mesh(size)
    basis = Basis(m, ElementVector(ElementTetP2()))
    lam = M.PETG_E * POISSON / ((1 + POISSON) * (1 - 2 * POISSON))
    mu = M.PETG_E / (2 * (1 + POISSON))

    @BilinearForm
    def stiffness(u, v, _w):
        e = sym_grad(u)
        return ddot(lam * eye(trace(e), 3) + 2 * mu * e, sym_grad(v))

    k = asm(stiffness, basis)
    x, y, z = basis.doflocs
    axis = np.arange(basis.N)
    kind = np.empty(basis.N, int)
    for dofs in (basis.nodal_dofs, basis.edge_dofs):
        for i in range(3):
            kind[dofs[i]] = i
    cut = (y < 1e-6) & (kind == 1)
    block = (z < L.Z_FLOOR + M.FIT + 1e-3) & (y < M.BOSS_W / 2 + 0.01) & (x < L.U_BOLT2 + M.BOSS_W / 2)
    tip = np.zeros(basis.N, bool)
    for u0, u1 in M.LIPS:
        half = np.interp(x, (u0, u1), (M.half(u0), M.half(u1)))
        tip |= (abs(y - half + M.LIP) < 0.01) & (x > u0 - 1e-6) & (x < u1 + 1e-6) & (z < L.Z_ARM)
    tip &= kind == 1
    u = np.zeros(basis.N)
    u[tip] = M.LIP
    held = axis[cut | (block & (kind != 1)) | tip]
    u = solve(*condense(k, np.zeros(basis.N), x=u, D=held))
    force = {f"{a:g}-{b:g}": float((k @ u)[tip & (x > a - 1) & (x < b + 1)].sum()) for a, b in M.LIPS}

    e = np.moveaxis(sym_grad(basis.interpolate(u)), (0, 1), (-2, -1))  # element, point, 3, 3
    strain = abs(np.linalg.eigvalsh(e)).max(axis=(-1, -2))
    away = m.p[2][m.t].min(axis=0) > L.Z_ARM + L.SHROUD_WALL
    return {
        "elements": int(m.nelements),
        "strain_pct": round(100 * float(strain[away].max()), 2),
        "force_n": {n: round(f, 1) for n, f in force.items()},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=float, nargs="+", default=[1.6, 1.1])
    sizes = ap.parse_args().size
    runs = {f"{s:g} mm": spread(s) for s in sizes}
    hand = {f"{a:g}-{b:g}": M.clip((a, b)) for a, b in M.LIPS}
    out = {
        "what": "both lips of a side pushed outward by their reach; see shroud_clip.py",
        "input": {"wall_mm": L.SHROUD_WALL, "lip_mm": M.LIP, "e_mpa": M.PETG_E, "poisson": POISSON},
        "solver": {n: version(n) for n in ("gmsh", "scikit-fem")},
        "mesh": runs,
        "hand": {n: {k: round(v, 2) for k, v in h.items()} for n, h in hand.items()},
    }
    RESULT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
