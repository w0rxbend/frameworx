"""The triangle mesh that is printed: closed, and free of the tiny triangles that a file cannot hold.

The CAD kernel meshes face by face, and where two edges of a face almost meet it leaves triangles with sides far below
a micrometre. A file stores single-precision numbers and a slicer merges points that nearly touch, so such triangles
collapse there and take their neighbours' closed edges with them. Here every side shorter than SHORT is shrunk to a
point first. A shrink that would open the mesh, fold it or join two sheets is refused, and no point travels farther than
DRIFT, which is less than the chord error the mesh is made with. solid_mesh() raises if a flaw is left.
"""

import copy
import heapq
import struct
from pathlib import Path

import numpy as np
from build123d import Mesher, Part, Shape, Unit
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools

CHORD, TURN = 0.02, 0.2  # mm and rad: how far a flat triangle may stray from the curve it stands for
SHORT = 0.005  # mm: a triangle side below this is shrunk to a point
DRIFT = 0.015  # mm: no point ends up farther than this from where the kernel put it
SAME = 1e-4  # mm: points closer than this count as one, as a slicer would see them
EMPTY = 1e-9  # mm2: a triangle below this has no area once it is stored in single precision


def _areas(v: np.ndarray, t: np.ndarray) -> np.ndarray:
    return np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2


def volume(v: np.ndarray, t: np.ndarray) -> float:
    return float(np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6)


def flaws(v: np.ndarray, t: np.ndarray) -> dict[str, int]:
    """What a slicer would stumble over once the points are stored in single precision, by kind; empty for a good mesh:
    triangles with no area or with two corners in one place, and sides that do not belong to exactly two triangles, once
    in each direction."""
    v = np.asarray(v, dtype=np.float32).astype(float)
    _, at = np.unique(np.rint(v / SAME).astype(np.int64), axis=0, return_inverse=True)
    g = at.reshape(-1)[t]
    bad = (g[:, 0] == g[:, 1]) | (g[:, 1] == g[:, 2]) | (g[:, 2] == g[:, 0]) | (_areas(v, t) < EMPTY)
    sides = np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]])
    _, directed = np.unique(sides, axis=0, return_counts=True)
    _, both = np.unique(np.sort(sides, axis=1), axis=0, return_counts=True)
    found = {"empty triangles": bad.sum(), "open sides": (both != 2).sum(), "doubled sides": (directed != 1).sum()}
    return {kind: int(n) for kind, n in found.items() if n}


class _Mesh:
    """A closed mesh that can lose a side or have one turned, and stays closed."""

    def __init__(self, v: np.ndarray, t: np.ndarray):
        self.v = v
        self.tri = {i: tuple(int(k) for k in row) for i, row in enumerate(t)}
        self.at: dict[int, set[int]] = {}  # the triangles around each point
        for i, row in self.tri.items():
            for k in row:
                self.at.setdefault(k, set()).add(i)
        self.moved = np.zeros(len(v))  # how far the points merged into each one have travelled at most

    def around(self, a: int) -> set[int]:
        return {k for i in self.at[a] for k in self.tri[i]} - {a}

    def length(self, a: int, b: int) -> float:
        return float(np.linalg.norm(self.v[a] - self.v[b]))

    def cross(self, row) -> np.ndarray:
        a, b, c = self.v[list(row)]
        return np.cross(b - a, c - a)

    def _put(self, i: int, row: tuple[int, int, int]):
        for k in self.tri.pop(i, ()):
            self.at[k].discard(i)
        self.tri[i] = row
        for k in row:
            self.at[k].add(i)

    def _leaves_the_surface(self, gone: int, kept: int) -> float:
        """How far the surface moves if `gone` goes to `kept`: inf if a triangle would turn over."""
        step, off = self.v[kept] - self.v[gone], 0.0
        for i in self.at[gone] - self.at[kept]:
            row = self.tri[i]
            old = self.cross(row)
            size = np.linalg.norm(old)
            longest = max(self.length(row[k - 1], row[k]) for k in range(3))
            if size < SHORT * longest:  # a sliver: its direction is noise
                continue
            if old @ self.cross([kept if k == gone else k for k in row]) <= 0:
                return np.inf
            off = max(off, abs(step @ old) / size)
        return off

    def shrink(self, a: int, b: int) -> bool:
        """Merge two neighbours into whichever of them disturbs the surface less."""
        shared = self.at[a] & self.at[b]
        # the two ends may have no neighbour in common but the tips of their two triangles, or sheets would be joined
        tips = {k for i in shared for k in self.tri[i]} - {a, b}
        if len(shared) != 2 or self.around(a) & self.around(b) != tips or len(self.around(a) | self.around(b)) < 5:
            return False
        side = self.length(a, b)
        ways = [(self._leaves_the_surface(g, k), g, k) for g, k in ((a, b), (b, a)) if self.moved[g] + side <= DRIFT]
        if not ways or min(ways)[0] == np.inf:
            return False
        _, gone, kept = min(ways)
        self.moved[kept] = max(self.moved[kept], self.moved[gone] + side)
        for i in shared:
            for k in self.tri.pop(i):
                self.at[k].discard(i)
        for i in list(self.at[gone]):
            self._put(i, tuple(kept if k == gone else k for k in self.tri[i]))
        return True

    def turn(self, i: int) -> bool:
        """A needle has its third corner on its longest side: join that corner to the far side's instead."""
        row = self.tri[i]
        a, b, c = max((row[k:] + row[:k] for k in range(3)), key=lambda r: self.length(r[0], r[1]))
        (other,) = (self.at[a] & self.at[b]) - {i}
        (d,) = set(self.tri[other]) - {a, b}
        if c == d or self.at[c] & self.at[d]:
            return False
        new, facing = ((a, d, c), (d, b, c)), self.cross(self.tri[other])
        if any(self.cross(r) @ facing <= 0 or np.linalg.norm(self.cross(r)) / 2 < EMPTY for r in new):
            return False
        self._put(i, new[0])
        self._put(other, new[1])
        return True

    def arrays(self) -> tuple[np.ndarray, np.ndarray]:
        t = np.array([self.tri[i] for i in sorted(self.tri)])
        used, t = np.unique(t, return_inverse=True)
        return self.v[used], t.reshape(-1, 3)


def tidy(v: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The same surface without its tiny triangles."""
    m = _Mesh(v, t)
    todo = [(m.length(a, b), a, b) for a in m.at for b in m.around(a) if a < b]
    todo = [row for row in todo if row[0] < SHORT]
    heapq.heapify(todo)
    while todo:
        _, a, b = heapq.heappop(todo)
        if not m.at[a] & m.at[b]:  # one of them is gone
            continue
        near = m.around(a) | m.around(b)
        if m.shrink(a, b):
            kept = a if m.at[a] else b
            for k in near - {a, b}:
                if m.length(kept, k) < SHORT:
                    heapq.heappush(todo, (m.length(kept, k), kept, k))
    for _ in range(4):  # turning one needle can hand its place to the next
        needles = [i for i, row in m.tri.items() if np.linalg.norm(m.cross(row)) / 2 < 10 * EMPTY]
        if not sum(m.turn(i) for i in needles):
            break
    return m.arrays()


def mesh_finely(shape: Shape):
    """Give a shape a triangulation that strays at most CHORD from it, which later exports of the shape read out.

    build123d's own call takes the chord error for a share of each edge's length, which leaves a large curved face
    several times coarser."""
    BRepTools.Clean_s(shape.wrapped)
    BRepMesh_IncrementalMesh(shape.wrapped, CHORD, False, TURN, False)


def solid_mesh(part: Part) -> tuple[np.ndarray, np.ndarray]:
    """Points and triangles of a part, ready to be written."""
    part = copy.deepcopy(part)
    mesh_finely(part)
    points, t = part.tessellate(CHORD, TURN)
    v = np.array([tuple(p) for p in points])
    # each face brings its own copy of the points on its edges
    _, first, at = np.unique(np.rint(v / 1e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    v, t = tidy(v[first], at.reshape(-1)[np.array(t)])
    if left := flaws(v, t):
        raise RuntimeError(f"the print mesh is not clean: {left}")
    return v, t


def write_stl(v: np.ndarray, t: np.ndarray, path: Path):
    rows = np.zeros(len(t), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("extra", "<u2")])
    rows["corners"] = v[t]
    normal = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    rows["normal"] = normal / np.linalg.norm(normal, axis=1)[:, None]
    path.write_bytes(b"binary STL, mm".ljust(80) + struct.pack("<I", len(t)) + rows.tobytes())


def write_3mf(v: np.ndarray, t: np.ndarray, path: Path):
    m = Mesher(unit=Unit.MM)
    mesh = m.model.AddMeshObject()
    mesh.SetGeometry(*Mesher._create_3mf_mesh(v.tolist(), t.tolist()))
    if not mesh.IsManifoldAndOriented():
        raise RuntimeError(f"{path.name}: the 3mf library does not take the mesh for a closed one")
    m.meshes.append(mesh)
    m.model.AddBuildItem(mesh, m.wrapper.GetIdentityTransform())
    m.write(str(path))
