"""STL (binary/ASCII) and 3MF mesh loaders plus watertight 2-manifold verification.

Uses numpy when available (inside frame virtual environments) and falls back to the Python
standard library so repo-level unit tests stay fast and dependency-free.
"""

from __future__ import annotations

import math
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import numpy as np
except ImportError:  # pragma: no cover - exercised under system Python
    np = None  # type: ignore[assignment]

Vec3 = tuple[float, float, float]
Tri = tuple[Vec3, Vec3, Vec3]

_UNIT_TO_MM: dict[str, float] = {
    "millimeter": 1.0,
    "centimeter": 10.0,
    "meter": 1000.0,
    "micron": 0.001,
    "inch": 25.4,
    "foot": 304.8,
}

_IDENTITY_3X4: tuple[float, ...] = (
    1.0,
    0.0,
    0.0,
    0.0,
    1.0,
    0.0,
    0.0,
    0.0,
    1.0,
    0.0,
    0.0,
    0.0,
)


@dataclass(frozen=True)
class MeshReport:
    triangle_count: int
    vertex_count: int
    degenerate_triangles: int
    boundary_edges: int
    non_manifold_edges: int
    inverted_edges: int
    signed_volume_mm3: float
    bbox_min: Vec3
    bbox_max: Vec3
    size_mm: Vec3
    is_watertight_manifold: bool
    issues: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "triangle_count": self.triangle_count,
            "vertex_count": self.vertex_count,
            "degenerate_triangles": self.degenerate_triangles,
            "boundary_edges": self.boundary_edges,
            "non_manifold_edges": self.non_manifold_edges,
            "inverted_edges": self.inverted_edges,
            "signed_volume_mm3": round(self.signed_volume_mm3, 3),
            "bbox_min": [round(v, 4) for v in self.bbox_min],
            "bbox_max": [round(v, 4) for v in self.bbox_max],
            "size_mm": [round(v, 4) for v in self.size_mm],
            "is_watertight_manifold": self.is_watertight_manifold,
            "issues": list(self.issues),
        }


def _is_binary_stl(data: bytes) -> bool:
    if len(data) < 84:
        return False
    tri_count = struct.unpack_from("<I", data, 80)[0]
    if 84 + tri_count * 50 != len(data):
        return False
    # Guard against a tiny ASCII file whose length happens to equal 84 + 50 * N.
    if data[:5].lower() == b"solid" and b"endsolid" in data[-256:].lower():
        try:
            data.decode("ascii")
            return False
        except UnicodeDecodeError:
            return True
    return True


def parse_stl_bytes(data: bytes) -> list[Tri]:
    """Parse binary or ASCII STL bytes into a list of ((x,y,z), (x,y,z), (x,y,z)) triangles."""
    if _is_binary_stl(data):
        tri_count = struct.unpack_from("<I", data, 80)[0]
        tris: list[Tri] = []
        unpack = struct.Struct("<12fH").iter_unpack
        for row in unpack(data[84 : 84 + tri_count * 50]):
            tris.append(((row[3], row[4], row[5]), (row[6], row[7], row[8]), (row[9], row[10], row[11])))
        return tris

    text = data.decode("utf-8", errors="strict")
    tris = []
    verts: list[Vec3] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        low = line.lower()
        if low.startswith("vertex "):
            parts = line.split()
            if len(parts) != 4:
                raise ValueError(f"malformed ASCII STL vertex line: {line!r}")
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            if len(verts) == 3:
                tris.append((verts[0], verts[1], verts[2]))
                verts.clear()
        elif low.startswith("endfacet") and verts:
            raise ValueError(f"incomplete ASCII STL facet with {len(verts)} vertex(es)")
    if verts:
        raise ValueError(f"truncated ASCII STL with {len(verts)} trailing vertex(es)")
    return tris


def _parse_stl_numpy(data: bytes) -> Any:
    """Fast numpy loader for binary STL; falls back to parse_stl_bytes for ASCII."""
    if np is not None and _is_binary_stl(data):
        tri_count = struct.unpack_from("<I", data, 80)[0]
        dt = np.dtype([("n", "<3f4"), ("v", "<3f4", (3,)), ("attr", "<u2")])
        arr = np.frombuffer(data, dtype=dt, offset=84, count=tri_count)
        return arr["v"].astype(np.float64)
    tris = parse_stl_bytes(data)
    if np is not None:
        return np.asarray(tris, dtype=np.float64).reshape(-1, 3, 3) if tris else np.empty((0, 3, 3), dtype=np.float64)
    return tris


def load_stl(path: Path) -> list[Tri]:
    """Load an STL file as a list of triangles."""
    return parse_stl_bytes(path.read_bytes())


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _parse_transform(text: str | None) -> tuple[float, ...]:
    if not text:
        return _IDENTITY_3X4
    vals = tuple(float(tok) for tok in text.split())
    if len(vals) != 12:
        raise ValueError(f"3MF transform must have 12 floats, got {len(vals)}")
    return vals


def _compose_3mf_transforms(parent: tuple[float, ...], child: tuple[float, ...]) -> tuple[float, ...]:
    """Compose two 3MF 3x4 affine transforms (row-vector convention: p' = p * child * parent)."""
    # 3MF stores a 4x3 matrix row-major: rows 0..2 are linear part, row 3 is translation.
    # Extending with column [0, 0, 0, 1]^T gives M = [[L], [t]], and p * M_child * M_parent.
    c = child
    p = parent
    out: list[float] = []
    for r in range(3):
        c0, c1, c2 = c[3 * r], c[3 * r + 1], c[3 * r + 2]
        for col in range(3):
            out.append(c0 * p[col] + c1 * p[3 + col] + c2 * p[6 + col])
    tx, ty, tz = c[9], c[10], c[11]
    for col in range(3):
        out.append(tx * p[col] + ty * p[3 + col] + tz * p[6 + col] + p[9 + col])
    return tuple(out)


def _transform_det(m: tuple[float, ...]) -> float:
    return m[0] * (m[4] * m[8] - m[5] * m[7]) - m[1] * (m[3] * m[8] - m[5] * m[6]) + m[2] * (m[3] * m[7] - m[4] * m[6])


def _apply_transform(v: Vec3, m: tuple[float, ...], scale: float) -> Vec3:
    x, y, z = v
    return (
        (x * m[0] + y * m[3] + z * m[6] + m[9]) * scale,
        (x * m[1] + y * m[4] + z * m[7] + m[10]) * scale,
        (x * m[2] + y * m[5] + z * m[8] + m[11]) * scale,
    )


def parse_3mf_bytes(data: bytes) -> list[Tri]:
    """Parse a 3MF ZIP archive's 3D/3dmodel.model into mm-scaled triangles."""
    import io

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        model_member = next((n for n in zf.namelist() if n.lower() == "3d/3dmodel.model"), None)
        if model_member is None:
            raise ValueError("3MF archive is missing 3D/3dmodel.model")
        xml_bytes = zf.read(model_member)

    root = ET.fromstring(xml_bytes)  # noqa: S314 - local CAD export archive, never untrusted network XML
    unit = root.attrib.get("unit", "millimeter").lower()
    if unit not in _UNIT_TO_MM:
        raise ValueError(f"unsupported 3MF unit {unit!r}")
    scale = _UNIT_TO_MM[unit]

    meshes: dict[str, tuple[list[Vec3], list[tuple[int, int, int]]]] = {}
    components: dict[str, list[tuple[str, tuple[float, ...]]]] = {}
    build_items: list[tuple[str, tuple[float, ...]]] = []

    for child in root:
        ctag = _local_tag(child.tag)
        if ctag == "resources":
            for obj in child:
                if _local_tag(obj.tag) != "object":
                    continue
                oid = obj.attrib.get("id")
                if not oid:
                    continue
                for sub in obj:
                    stag = _local_tag(sub.tag)
                    if stag == "mesh":
                        verts: list[Vec3] = []
                        tris_idx: list[tuple[int, int, int]] = []
                        for mpart in sub:
                            mtag = _local_tag(mpart.tag)
                            if mtag == "vertices":
                                for v in mpart:
                                    if _local_tag(v.tag) == "vertex":
                                        verts.append((float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])))
                            elif mtag == "triangles":
                                for t in mpart:
                                    if _local_tag(t.tag) == "triangle":
                                        tris_idx.append((int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])))
                        meshes[oid] = (verts, tris_idx)
                    elif stag == "components":
                        comp_list: list[tuple[str, tuple[float, ...]]] = []
                        for comp in sub:
                            if _local_tag(comp.tag) == "component":
                                xform = _parse_transform(comp.attrib.get("transform"))
                                comp_list.append((comp.attrib["objectid"], xform))
                        components[oid] = comp_list
        elif ctag == "build":
            for item in child:
                if _local_tag(item.tag) == "item":
                    build_items.append((item.attrib["objectid"], _parse_transform(item.attrib.get("transform"))))

    if not build_items:
        build_items = [(oid, _IDENTITY_3X4) for oid in meshes]

    out: list[Tri] = []

    def emit(oid: str, xform: tuple[float, ...], depth: int = 0) -> None:
        if depth > 32:
            raise ValueError("3MF component hierarchy exceeds depth limit")
        if oid in meshes:
            verts, tris_idx = meshes[oid]
            tverts = [_apply_transform(v, xform, scale) for v in verts]
            flip = _transform_det(xform) < 0.0
            for i0, i1, i2 in tris_idx:
                if flip:
                    out.append((tverts[i0], tverts[i2], tverts[i1]))
                else:
                    out.append((tverts[i0], tverts[i1], tverts[i2]))
        if oid in components:
            for cid, cxform in components[oid]:
                emit(cid, _compose_3mf_transforms(xform, cxform), depth + 1)

    for oid, xform in build_items:
        emit(oid, xform)
    return out


def load_3mf(path: Path) -> list[Tri]:
    """Load a 3MF file as a list of mm-scaled triangles."""
    return parse_3mf_bytes(path.read_bytes())


def _analyze_numpy(arr: Any, weld_tol: float, area_eps: float) -> MeshReport:
    n = int(arr.shape[0])
    if n == 0:
        return MeshReport(
            triangle_count=0,
            vertex_count=0,
            degenerate_triangles=0,
            boundary_edges=0,
            non_manifold_edges=0,
            inverted_edges=0,
            signed_volume_mm3=0.0,
            bbox_min=(0.0, 0.0, 0.0),
            bbox_max=(0.0, 0.0, 0.0),
            size_mm=(0.0, 0.0, 0.0),
            is_watertight_manifold=False,
            issues=("empty mesh (0 triangles)",),
        )

    e1 = arr[:, 1] - arr[:, 0]
    e2 = arr[:, 2] - arr[:, 0]
    cross = np.cross(e1, e2)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    signed_vol = float(np.einsum("ij,ij->i", arr[:, 0], cross).sum() / 6.0)

    inv_tol = round(1.0 / weld_tol)
    q = np.rint(arr * inv_tol).astype(np.int64)
    uniq_v, inv = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True)
    vertex_count = int(uniq_v.shape[0])
    idx = inv.reshape(-1, 3)

    degen_mask = (areas <= area_eps) | (idx[:, 0] == idx[:, 1]) | (idx[:, 1] == idx[:, 2]) | (idx[:, 2] == idx[:, 0])
    degenerate = int(degen_mask.sum())
    good = idx[~degen_mask]

    if good.shape[0] > 0:
        he = np.vstack([good[:, [0, 1]], good[:, [1, 2]], good[:, [2, 0]]])
        u = np.minimum(he[:, 0], he[:, 1])
        v = np.maximum(he[:, 0], he[:, 1])
        ue = np.stack([u, v], axis=1)
        _, ucnt = np.unique(ue, axis=0, return_counts=True)
        boundary = int((ucnt == 1).sum())
        non_manifold = int((ucnt > 2).sum())

        # Directed half-edge multiplicity: on a count==2 undirected edge, a consistent manifold
        # has (a, b) once and (b, a) once; inverted orientation has (a, b) twice and (b, a) zero times.
        he_keys = he[:, 0] * vertex_count + he[:, 1]
        u_he, d_cnt = np.unique(he_keys, return_counts=True)
        dup_keys = u_he[d_cnt == 2]
        if dup_keys.size > 0:
            rev_keys = (dup_keys % vertex_count) * vertex_count + (dup_keys // vertex_count)
            has_twin = np.isin(rev_keys, u_he)
            inverted = int((~has_twin).sum())
        else:
            inverted = 0
    else:
        boundary = 0
        non_manifold = 0
        inverted = 0

    flat = arr.reshape(-1, 3)
    mn = tuple(float(x) for x in flat.min(axis=0))
    mx = tuple(float(x) for x in flat.max(axis=0))
    return _build_report(
        n,
        vertex_count,
        degenerate,
        boundary,
        non_manifold,
        inverted,
        signed_vol,
        (mn[0], mn[1], mn[2]),
        (mx[0], mx[1], mx[2]),
    )


def _analyze_python(triangles: list[Tri], weld_tol: float, area_eps: float) -> MeshReport:
    n = len(triangles)
    if n == 0:
        return MeshReport(
            triangle_count=0,
            vertex_count=0,
            degenerate_triangles=0,
            boundary_edges=0,
            non_manifold_edges=0,
            inverted_edges=0,
            signed_volume_mm3=0.0,
            bbox_min=(0.0, 0.0, 0.0),
            bbox_max=(0.0, 0.0, 0.0),
            size_mm=(0.0, 0.0, 0.0),
            is_watertight_manifold=False,
            issues=("empty mesh (0 triangles)",),
        )

    inv_tol = round(1.0 / weld_tol)
    vert_map: dict[tuple[int, int, int], int] = {}
    undirected: Counter[tuple[int, int]] = Counter()
    directed: Counter[tuple[int, int]] = Counter()
    degenerate = 0
    vol6 = 0.0

    min_x = min_y = min_z = math.inf
    max_x = max_y = max_z = -math.inf

    for v0, v1, v2 in triangles:
        for x, y, z in (v0, v1, v2):
            if x < min_x:
                min_x = x
            if y < min_y:
                min_y = y
            if z < min_z:
                min_z = z
            if x > max_x:
                max_x = x
            if y > max_y:
                max_y = y
            if z > max_z:
                max_z = z

        e1x, e1y, e1z = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
        e2x, e2y, e2z = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
        cx = e1y * e2z - e1z * e2y
        cy = e1z * e2x - e1x * e2z
        cz = e1x * e2y - e1y * e2x
        area = 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)
        vol6 += v0[0] * cx + v0[1] * cy + v0[2] * cz

        ids: list[int] = []
        for x, y, z in (v0, v1, v2):
            key = (round(x * inv_tol), round(y * inv_tol), round(z * inv_tol))
            vid = vert_map.get(key)
            if vid is None:
                vid = len(vert_map)
                vert_map[key] = vid
            ids.append(vid)

        i0, i1, i2 = ids[0], ids[1], ids[2]
        if area <= area_eps or i0 == i1 or i1 == i2 or i2 == i0:
            degenerate += 1
            continue

        for a, b in ((i0, i1), (i1, i2), (i2, i0)):
            undirected[(a, b) if a < b else (b, a)] += 1
            directed[(a, b)] += 1

    boundary = 0
    non_manifold = 0
    inverted = 0
    for (u, v), cnt in undirected.items():
        if cnt == 1:
            boundary += 1
        elif cnt > 2:
            non_manifold += 1
        elif directed.get((u, v), 0) != 1 or directed.get((v, u), 0) != 1:
            inverted += 1

    return _build_report(
        n,
        len(vert_map),
        degenerate,
        boundary,
        non_manifold,
        inverted,
        vol6 / 6.0,
        (min_x, min_y, min_z),
        (max_x, max_y, max_z),
    )


def _build_report(
    triangle_count: int,
    vertex_count: int,
    degenerate: int,
    boundary: int,
    non_manifold: int,
    inverted: int,
    signed_vol: float,
    bbox_min: Vec3,
    bbox_max: Vec3,
) -> MeshReport:
    size = (bbox_max[0] - bbox_min[0], bbox_max[1] - bbox_min[1], bbox_max[2] - bbox_min[2])
    issues: list[str] = []
    if degenerate > 0:
        issues.append(f"{degenerate} degenerate triangle(s)")
    if boundary > 0:
        issues.append(f"{boundary} boundary (open) edge(s)")
    if non_manifold > 0:
        issues.append(f"{non_manifold} non-manifold edge(s)")
    if inverted > 0:
        issues.append(f"{inverted} inverted-orientation edge pair(s)")
    if signed_vol <= 0.0:
        issues.append(f"non-positive signed volume ({signed_vol:.3f} mm^3)")

    ok = triangle_count > 0 and not issues
    return MeshReport(
        triangle_count=triangle_count,
        vertex_count=vertex_count,
        degenerate_triangles=degenerate,
        boundary_edges=boundary,
        non_manifold_edges=non_manifold,
        inverted_edges=inverted,
        signed_volume_mm3=signed_vol,
        bbox_min=bbox_min,
        bbox_max=bbox_max,
        size_mm=size,
        is_watertight_manifold=ok,
        issues=tuple(issues),
    )


def analyze_mesh(
    triangles: list[Tri] | Any,
    *,
    weld_tol: float = 1e-4,
    area_eps: float = 1e-10,
    use_numpy: bool | None = None,
) -> MeshReport:
    """Inspect a triangle mesh for watertightness, 2-manifoldness, winding, and volume."""
    want_np = (np is not None) if use_numpy is None else (use_numpy and np is not None)
    if want_np:
        arr = (
            triangles
            if isinstance(triangles, np.ndarray)
            else (
                np.asarray(triangles, dtype=np.float64).reshape(-1, 3, 3)
                if triangles
                else np.empty((0, 3, 3), dtype=np.float64)
            )
        )
        return _analyze_numpy(arr, weld_tol=weld_tol, area_eps=area_eps)
    if np is not None and isinstance(triangles, np.ndarray):
        triangles = [
            (
                (float(t[0, 0]), float(t[0, 1]), float(t[0, 2])),
                (float(t[1, 0]), float(t[1, 1]), float(t[1, 2])),
                (float(t[2, 0]), float(t[2, 1]), float(t[2, 2])),
            )
            for t in triangles
        ]
    return _analyze_python(triangles, weld_tol=weld_tol, area_eps=area_eps)


def analyze_stl_file(path: Path, *, weld_tol: float = 1e-4) -> MeshReport:
    """Load and analyze a binary or ASCII STL file."""
    data = path.read_bytes()
    if np is not None:
        return analyze_mesh(_parse_stl_numpy(data), weld_tol=weld_tol, use_numpy=True)
    return analyze_mesh(parse_stl_bytes(data), weld_tol=weld_tol, use_numpy=False)


def analyze_3mf_file(path: Path, *, weld_tol: float = 1e-4) -> MeshReport:
    """Load and analyze a 3MF archive."""
    tris = load_3mf(path)
    return analyze_mesh(tris, weld_tol=weld_tol)


def check_volume_match(
    mesh_vol: float,
    brep_vol: float,
    *,
    rel_tol: float = 0.015,
    abs_tol: float = 5.0,
) -> tuple[bool, float, float]:
    """Compare mesh signed volume to B-Rep volume. Returns (ok, abs_diff, rel_diff)."""
    abs_diff = abs(mesh_vol - brep_vol)
    rel_diff = abs_diff / max(abs(brep_vol), 1e-9)
    ok = abs_diff <= abs_tol or rel_diff <= rel_tol
    return ok, abs_diff, rel_diff


def check_carbon_masses(cnc: Path, rows: Iterable[dict[str, Any]], density: float) -> list[str]:
    """Hold the mass the manifest states for each cut part against the mesh of its cut file, in g and g/mm3.

    The masses come from the CAD kernel's volume, which can be far off on a face with a traced outline; a mesh cannot.
    """
    errs: list[str] = []
    for row in rows:
        grams = row.get("mass_g", row.get("mass_g_each"))
        names = row.get("files") or [row.get("file") or ""]
        stem = re.sub(r"\.(dxf|step|stl)$", "", str(names[0]).rsplit("/", 1)[-1])
        path = cnc / f"{stem}.stl"
        if grams is None or not stem or not path.is_file():
            continue
        real = analyze_stl_file(path).signed_volume_mm3 * density
        ok, _, rel = check_volume_match(real / density, float(grams) / density)
        if not ok and abs(real - float(grams)) > 0.06:  # the manifest rounds to 0.1 g
            errs.append(
                f"manifest carbon {row.get('part')}: {grams} g, but its cut file holds {real:.1f} g ({rel:.1%})"
            )
    return errs


def check_print_bed(
    report: MeshReport,
    *,
    z_tol: float = 0.08,
    bed_xy: float = 220.0,
) -> list[str]:
    """Verify a printed part mesh sits on Z = 0 +- z_tol and fits within bed_xy."""
    errs: list[str] = []
    if abs(report.bbox_min[2]) > z_tol:
        errs.append(f"min Z is {report.bbox_min[2]:.4f} mm (expected 0.0 +- {z_tol:g} mm)")
    if report.size_mm[0] > bed_xy or report.size_mm[1] > bed_xy:
        errs.append(f"XY footprint {report.size_mm[0]:.1f} x {report.size_mm[1]:.1f} mm exceeds {bed_xy:g} mm bed")
    return errs
