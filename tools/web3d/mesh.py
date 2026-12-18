"""Stage 1, inside the frame's own venv: capture the hero assembly and triangulate every part.

    cd frames/<slug> && uv run --frozen --no-sync python ../../tools/web3d/mesh.py --out <cache>/<slug>

Writes <out>/mesh.npz (per part: positions, normals, triangles, in the frame's CAD coordinates:
millimetres, Z up, nose towards +Y) and <out>/pieces.json (names, palette colours, opacity,
materials, the frame's own exploded-view lift). Stage 2 (compose.py) turns that into glTF.

Triangulation is face by face with OpenCascade's mesher, so CAD edges stay crisp (vertices are
split between faces) while normals inside a face come from the true surface: curved shells shade
smoothly even at a coarse, web-sized triangle count.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from capture import capture  # noqa: E402


def _static(cls, name: str):
    """OCP 7.x spells static methods `Name_s`, OCP 8 plain `Name`: the frames pin either."""
    return getattr(cls, f"{name}_s", None) or getattr(cls, name)


def triangulate(shape, linear: float, angular: float):
    """(positions Nx3, normals Nx3, triangles Mx3) of a TopoDS_Shape, faces meshed one by one."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepLib import BRepLib_ToolTriangulatedShape
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRepTools import BRepTools
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS

    face_of = _static(TopoDS, "Face")
    triangulation = _static(BRep_Tool, "Triangulation")
    normals_of = _static(BRepLib_ToolTriangulatedShape, "ComputeNormals")
    _static(BRepTools, "Clean")(shape)  # drop any finer mesh a check left behind: the web gets its own
    BRepMesh_IncrementalMesh(shape, linear, False, angular, True)
    P, N, T = [], [], []
    offset = 0
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = face_of(exp.Current())
        exp.Next()
        loc = TopLoc_Location()
        poly = triangulation(face, loc)
        if poly is None or poly.NbTriangles() == 0:
            continue
        n = poly.NbNodes()
        pts = np.array([(q.X(), q.Y(), q.Z()) for q in (poly.Node(i) for i in range(1, n + 1))], dtype=np.float64)
        tri = np.array([(t.Value(1), t.Value(2), t.Value(3)) for t in poly.Triangles()], dtype=np.int64) - 1
        try:
            normals_of(face, poly)
            nrm = np.array([(d.X(), d.Y(), d.Z()) for d in (poly.Normal(i) for i in range(1, n + 1))])
        except Exception:  # noqa: BLE001 - fall back to averaged triangle normals below
            nrm = np.zeros_like(pts)
        trsf = loc.Transformation()
        m = np.array([[trsf.Value(r, c) for c in range(1, 5)] for r in range(1, 4)])
        rot, move = m[:, :3], m[:, 3]
        pts = pts @ rot.T + move
        nrm = nrm @ rot.T
        if face.Orientation() == TopAbs_REVERSED:
            tri = tri[:, [0, 2, 1]]
        if np.linalg.det(rot) < 0:
            tri = tri[:, [0, 2, 1]]
        # geometric normals: drop degenerate triangles, and make the surface normals agree with the winding
        a, b, c = pts[tri[:, 0]], pts[tri[:, 1]], pts[tri[:, 2]]
        fn = np.cross(b - a, c - a)
        area = np.linalg.norm(fn, axis=1)
        keep = area > 1e-12
        tri, fn = tri[keep], fn[keep]
        if len(tri) == 0:
            continue
        acc = np.zeros_like(pts)
        for k in range(3):
            np.add.at(acc, tri[:, k], fn)
        ln = np.linalg.norm(nrm, axis=1)
        bad = ~np.isfinite(ln) | (ln < 0.5)
        nrm[bad] = acc[bad]
        if np.sum(np.einsum("ij,ij->i", nrm, acc)) < 0:
            nrm = -nrm
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        P.append(pts)
        N.append(nrm)
        T.append(tri + offset)
        offset += len(pts)
    if not P:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    return np.concatenate(P), np.concatenate(N), np.concatenate(T)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--linear", type=float, default=0.08, help="mm: chord deviation of the triangulation")
    ap.add_argument("--angular", type=float, default=0.35, help="rad: angle between neighbouring facets")
    args = ap.parse_args()

    t0 = time.time()
    meta, pieces, palette = capture(Path.cwd())
    t1 = time.time()
    print(f"[web3d] {meta['slug']}: {len(pieces)} parts captured in {t1 - t0:.0f} s", flush=True)
    arrays: dict[str, np.ndarray] = {}
    rows = []
    for i, pc in enumerate(pieces):
        # small parts get a finer chord so screws and holes keep their shape; big shells a coarser one
        bb = pc.part.bounding_box()
        size = max(bb.size.X, bb.size.Y, bb.size.Z)
        lin = min(max(args.linear, size * 4e-4), 0.25)
        pos, nrm, tri = triangulate(pc.part.wrapped, lin, args.angular)
        arrays[f"p{i}"] = pos.astype(np.float32)
        arrays[f"n{i}"] = nrm.astype(np.float32)
        arrays[f"t{i}"] = tri.astype(np.uint32)
        rows.append(
            {
                "name": pc.name,
                "color": pc.color,
                "rgb": [round(c, 4) for c in pc.rgb],
                "opacity": pc.opacity,
                "group": pc.group,
                "material": pc.material,
                "lift": pc.lift,
                "bbox": [[bb.min.X, bb.min.Y, bb.min.Z], [bb.max.X, bb.max.Y, bb.max.Z]],
                "triangles": int(len(tri)),
                "vertices": int(len(pos)),
                "volume": float(getattr(pc.part, "volume", 0.0) or 0.0),
            }
        )
    args.out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out / "mesh.npz", **arrays)
    doc = {
        "frame": meta,
        "palette": {k: list(v) for k, v in palette.items()},
        "pieces": rows,
        "tessellation": {"linear_mm": args.linear, "angular_rad": args.angular},
        "coordinates": "CAD: millimetres, Z up, nose towards +Y",
    }
    (args.out / "pieces.json").write_text(json.dumps(doc, indent=1) + "\n")
    tris = sum(r["triangles"] for r in rows)
    print(f"[web3d] {meta['slug']}: {tris} triangles in {time.time() - t1:.0f} s -> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
