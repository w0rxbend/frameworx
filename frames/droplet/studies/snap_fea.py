"""What it takes to push a cover on and to pull it off, and how firmly the loose hull holds together: a solid model of
the two prints, linear, in printed PETG with an assumed modulus.

    uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 python studies/snap_fea.py

The carbon's edge meets a hook on a 45 degree face, with friction. The study finds the force on the roof at which all
four hooks stand open by their reach, the worst strain then, and how far 10 N push the top edge of the hull's flank
when only its four screw bosses are held. Copy the line it prints into src/droplet/params.py: a test holds the two
together."""

import json
import tempfile
from math import sqrt
from pathlib import Path

import gmsh
import numpy as np
import scipy.sparse as sp
from build123d import export_step
from scipy.sparse.linalg import splu
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, MeshTet
from skfem.helpers import ddot, div, sym_grad

from droplet import covers as K
from droplet import params as P

E, NU = 1900.0, 0.38  # MPa: printed PETG, assumed
FRICTION = 0.3  # PETG on the carbon's edge, assumed
MU, LA = E / 2 / (1 + NU), E * NU / (1 + NU) / (1 - 2 * NU)
AXIAL = (1 + FRICTION) / (1 - FRICTION)  # N along the push for each N that opens a wall, on a 45 degree face


@BilinearForm
def stiffness(u, v, _w):
    return 2 * MU * ddot(sym_grad(u), sym_grad(v)) + LA * div(u) * div(v)


class Solid:
    def __init__(self, part, axis: tuple = (1.0, 0.0), fine: float = 0.8):
        with tempfile.TemporaryDirectory() as d:
            export_step(part, Path(d) / "part.step")
            gmsh.initialize()
            gmsh.option.setNumber("General.Terminal", 0)
            gmsh.model.occ.importShapes(str(Path(d) / "part.step"))
        gmsh.model.occ.synchronize()
        for k, v in {"MeshSizeMax": 2.6, "MeshSizeMin": fine, "MeshSizeFromCurvature": 6, "Algorithm": 5}.items():
            gmsh.option.setNumber("Mesh." + k, v)
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        index = np.zeros(int(tags.max()) + 1, int)
        index[tags.astype(int)] = np.arange(len(tags))
        points = xyz.reshape(-1, 3)
        tets = index[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1, 4)
        gmsh.finalize()
        used = np.unique(tets)
        renum = np.zeros(len(points), int)
        renum[used] = np.arange(len(used))
        points, tets = points[used], renum[tets]
        c, s = axis
        p = np.c_[points[:, 0] * c + points[:, 1] * s, -points[:, 0] * s + points[:, 1] * c, points[:, 2]]
        a, b, d, e = (p[tets[:, i]] for i in range(4))
        volume = np.abs(np.einsum("ij,ij->i", b - a, np.cross(d - a, e - a))) / 6
        tets = tets[volume > 1e-6]
        self.centre = p[tets].mean(1)
        self.basis = Basis(MeshTet(p.T.copy(), tets.T.copy()), ElementVector(ElementTetP2()), intorder=2)
        self.k = stiffness.assemble(self.basis).tocsr() + 1e-5 * sp.eye(self.basis.N, format="csr")
        self.x = self.basis.doflocs
        self.axis = np.zeros(self.basis.N, int)
        for i in range(3):
            self.axis[self.basis.nodal_dofs[i]] = i
            self.axis[self.basis.edge_dofs[i]] = i

    def solve(self, load, held):
        free = np.nonzero(~held)[0]
        u = np.zeros(self.basis.N)
        how = {"permc_spec": "MMD_AT_PLUS_A", "options": {"SymmetricMode": True}, "diag_pivot_thresh": 0.0}
        u[free] = splu(self.k[free][:, free].tocsc(), **how).solve(load[free])
        return u

    def strain(self, u):
        """The largest principal strain of each element."""
        g = self.basis.interpolate(u).grad
        e = (0.5 * (g + np.swapaxes(g, 0, 1))).mean(-1).transpose(2, 0, 1)
        return np.linalg.eigvalsh(e)[:, 2]


def snap() -> tuple:
    c = Solid(K.cover(), (1 / sqrt(2), 1 / sqrt(2)))
    u, v, z = c.x
    reach = P.HOOKS["reach"]
    tips = []  # the hooks' upright tips, by side and by hook
    for u0, u1 in P.HOOKS["at"]:
        for s in (1, -1):
            inner = np.array([K.half(x) for x in (u0, u1)]) - P.GAP - reach
            tip = np.abs(s * v - np.interp(u, (u0, u1), inner)) < 0.02
            tips.append((s, tip & (u > u0 - 0.1) & (u < u1 + 0.1) & (z < K.Z_LIP - 0.5)))
    held = (z > 9.0) & (u > 60.0) & (u < 116.0)  # a hand on the roof
    out = {}
    for name, sign in (("on", 1.0), ("off", -1.0)):
        load = np.zeros(c.basis.N)
        for s, tip in tips:
            for axis, f in ((1, s * 1.0), (2, sign * AXIAL)):
                at = np.nonzero(tip & (c.axis == axis))[0]
                load[at] += f / len(at)
        moved = c.solve(load, held)
        opened = [s * moved[tip & (c.axis == 1)].mean() for s, tip in tips]
        k = reach / min(opened)  # N that open each wall when the stiffest hook lets go
        strain = np.sort(c.strain(moved) * k)
        out[name] = (len(tips) * AXIAL * k, 100 * strain[int(0.999 * len(strain))], 100 * strain[-1])
        newton, most, worst = out[name]
        print(f"{name}: {newton:.0f} N on the roof; hooks open {min(opened) * k:.2f} to {max(opened) * k:.2f} mm")
        print(f"    strain {most:.2f} % (99.9 % of the part), {worst:.2f} % at the worst point")
    return out


def flank(force: float = 10.0) -> tuple:
    h = Solid(K.hull())
    x, y, z = h.x
    held = np.zeros(h.basis.N, bool)
    for a, b in P.HULL_SCREWS:
        held |= (np.hypot(x - a, y - b) < K.BOSS_D / 2 + 0.1) & (z > P.HULL_SEAT - 0.1)
    at = np.nonzero((np.abs(y) < 4.0) & (z > 1.5) & (x > 0) & (h.axis == 0))[0]
    load = np.zeros(h.basis.N)
    load[at] = force / len(at)
    u = h.solve(load, held)
    e = np.sort(h.strain(u))
    way, strain = float(np.abs(u[at]).max()), 100 * e[int(0.999 * len(e))]
    print(f"hull: {force:g} N on a flank's top edge push it {way:.1f} mm; strain {strain:.2f} %")
    return way, strain


if __name__ == "__main__":
    s = snap()
    f = flank()
    line = {
        "on": round(s["on"][0]),
        "off": round(s["off"][0]),
        "strain": round(max(s["on"][2], s["off"][2]), 2),
        "flank": round(f[0], 1),
    }
    belongs = {"hooks": P.HOOKS, "side": P.SIDE, "cover_mm3": K.cover().volume, "hull_mm3": K.hull().volume}
    out = Path(__file__).with_suffix(".json")
    out.write_text(json.dumps({"snap": line, "belongs_to": belongs}, indent=1) + "\n", encoding="utf-8")
    print("SNAP =", json.dumps(line))
