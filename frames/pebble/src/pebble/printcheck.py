"""Can it be printed: measured on the triangle mesh of a part lying on the bed.

bridges()  area of faces looking straight down that are not on the bed (they need a bridge)
overhang() area of faces leaning more than 50 deg from upright (they need support)
thinnest() share of the surface with less than a given thickness of material behind it,
           found by shooting a ray inwards from sample points
"""

import copy

import numpy as np


def mesh(part, tol: float = 0.08, angular: float = 0.3):
    # a fresh copy: OCCT keeps a shape's first triangulation, so a later, finer call would reuse it
    v, t = copy.deepcopy(part).tessellate(tol, angular)
    return np.array([(p.X, p.Y, p.Z) for p in v]), np.array(t, dtype=int)


def _normals(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    a = np.linalg.norm(n, axis=1)
    ok = a > 1e-12
    n[ok] /= a[ok][:, None]
    return n, a / 2


def down_faces(part, limit_deg: float = 50.0) -> tuple[float, float]:
    """(bridge area, overhang area) in mm2."""
    v, t = mesh(part)
    n, area = _normals(v, t)
    lifted = v[t][:, :, 2].min(axis=1) > 0.3
    flat = (n[:, 2] < -0.985) & lifted
    steep = (n[:, 2] < -np.sin(np.radians(limit_deg))) & ~flat & lifted
    return float(area[flat].sum()), float(area[steep].sum())


def thinnest(part, wall: float, samples: int = 40000, seed: int = 3) -> float:
    """Share of the surface with less than `wall` of material behind it. With 40,000 rays a share of 6 % is good to
    0.12 % (one sigma); with 1,200 it was good to 0.7 %, and the same shell passed or failed with its triangulation."""
    v, t = mesh(part, 0.05, 0.08)  # fine: on thin curved shells coarse chords read as thin walls
    n, area = _normals(v, t)
    keep = area > 1e-6
    t, n, area = t[keep], n[keep], area[keep]
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(t), size=samples, p=area / area.sum())
    w = rng.dirichlet((2, 2, 2), size=len(pick))
    o = (v[t[pick, 0]] * w[:, :1] + v[t[pick, 1]] * w[:, 1:2] + v[t[pick, 2]] * w[:, 2:]) - n[pick] * 1e-4
    d = -n[pick]
    a, e1, e2 = v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]
    low, high = v[t].min(axis=1), v[t].max(axis=1)
    # the rays go block by block, each block only against the triangles that come within `wall` of it
    _cells, block = np.unique(np.floor(o / 4.0).astype(int), axis=0, return_inverse=True)
    order = np.argsort(block.ravel(), kind="stable")
    thin = 0
    for rays in np.split(order, np.flatnonzero(np.diff(block.ravel()[order])) + 1):
        near = (low <= o[rays].max(axis=0) + wall).all(axis=1) & (high >= o[rays].min(axis=0) - wall).all(axis=1)
        A, E1, E2 = a[near], e1[near], e2[near]
        for i in range(0, len(rays), 48):
            oo, dd = o[rays[i : i + 48], None], d[rays[i : i + 48], None]
            p = np.cross(dd, E2[None])
            det = (E1[None] * p).sum(-1)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = oo - A[None]
            uu = (s * p).sum(-1) * inv
            q = np.cross(s, E1[None])
            vv = (dd * q).sum(-1) * inv
            tt = (E2[None] * q).sum(-1) * inv
            hit = ok & (uu >= -1e-9) & (vv >= -1e-9) & (uu + vv <= 1 + 1e-9) & (tt > 0.02) & (tt < wall)
            thin += int(hit.any(axis=1).sum())
    return thin / samples
