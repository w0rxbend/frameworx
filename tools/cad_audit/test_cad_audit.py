"""Fast stdlib unit tests for tools/cad_audit mesh loaders and watertight 2-manifold checks."""

from __future__ import annotations

import io
import struct
import unittest
import zipfile

import mesh_checks


def make_box_triangles(
    x0: float = 0.0,
    y0: float = 0.0,
    z0: float = 0.0,
    x1: float = 10.0,
    y1: float = 10.0,
    z1: float = 10.0,
) -> tuple[list[mesh_checks.Vec3], list[tuple[int, int, int]]]:
    """Return outward-wound (vertices, triangle_indices) for an axis-aligned box."""
    verts: list[mesh_checks.Vec3] = [
        (x0, y0, z0),  # 0
        (x1, y0, z0),  # 1
        (x1, y1, z0),  # 2
        (x0, y1, z0),  # 3
        (x0, y0, z1),  # 4
        (x1, y0, z1),  # 5
        (x1, y1, z1),  # 6
        (x0, y1, z1),  # 7
    ]
    # Counter-clockwise when viewed from outside each face.
    faces = [
        (0, 2, 1),  # -Z
        (0, 3, 2),
        (4, 5, 6),  # +Z
        (4, 6, 7),
        (0, 1, 5),  # -Y
        (0, 5, 4),
        (2, 3, 7),  # +Y
        (2, 7, 6),
        (0, 4, 7),  # -X
        (0, 7, 3),
        (1, 2, 6),  # +X
        (1, 6, 5),
    ]
    return verts, faces


def box_tris(
    x0: float = 0.0,
    y0: float = 0.0,
    z0: float = 0.0,
    x1: float = 10.0,
    y1: float = 10.0,
    z1: float = 10.0,
) -> list[mesh_checks.Tri]:
    verts, faces = make_box_triangles(x0, y0, z0, x1, y1, z1)
    return [(verts[a], verts[b], verts[c]) for a, b, c in faces]


def encode_binary_stl(tris: list[mesh_checks.Tri], header: bytes = b"frameworx test cube") -> bytes:
    buf = bytearray(header.ljust(80, b"\x00")[:80])
    buf += struct.pack("<I", len(tris))
    for v0, v1, v2 in tris:
        buf += struct.pack("<12fH", 0.0, 0.0, 0.0, *v0, *v1, *v2, 0)
    return bytes(buf)


def encode_ascii_stl(tris: list[mesh_checks.Tri], name: str = "cube") -> bytes:
    lines = [f"solid {name}"]
    for v0, v1, v2 in tris:
        lines.append("  facet normal 0 0 0")
        lines.append("    outer loop")
        for x, y, z in (v0, v1, v2):
            lines.append(f"      vertex {x:.6g} {y:.6g} {z:.6g}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append(f"endsolid {name}")
    return ("\n".join(lines) + "\n").encode("ascii")


def encode_3mf(
    verts: list[mesh_checks.Vec3],
    faces: list[tuple[int, int, int]],
    *,
    unit: str = "millimeter",
    use_component: bool = False,
    transform: str | None = None,
) -> bytes:
    v_xml = "\n".join(f'          <vertex x="{x}" y="{y}" z="{z}" />' for x, y, z in verts)
    t_xml = "\n".join(f'          <triangle v1="{a}" v2="{b}" v3="{c}" />' for a, b, c in faces)
    xform_attr = f' transform="{transform}"' if transform else ""
    if use_component:
        objects_xml = f"""
    <object id="1" type="model">
      <mesh>
        <vertices>
{v_xml}
        </vertices>
        <triangles>
{t_xml}
        </triangles>
      </mesh>
    </object>
    <object id="2" type="model">
      <components>
        <component objectid="1"{xform_attr} />
      </components>
    </object>"""
        build_item = '<item objectid="2" />'
    else:
        objects_xml = f"""
    <object id="1" type="model">
      <mesh>
        <vertices>
{v_xml}
        </vertices>
        <triangles>
{t_xml}
        </triangles>
      </mesh>
    </object>"""
        build_item = f'<item objectid="1"{xform_attr} />'

    model_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<model unit="{unit}" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <resources>{objects_xml}
  </resources>
  <build>
    {build_item}
  </build>
</model>
"""
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("3D/3dmodel.model", model_xml.encode("utf-8"))
    return bio.getvalue()


class TestMeshChecks(unittest.TestCase):
    def test_binary_stl_cube_valid(self) -> None:
        tris = mesh_checks.parse_stl_bytes(encode_binary_stl(box_tris()))
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertEqual(rep.triangle_count, 12)
        self.assertEqual(rep.vertex_count, 8)
        self.assertEqual(rep.degenerate_triangles, 0)
        self.assertEqual(rep.boundary_edges, 0)
        self.assertEqual(rep.non_manifold_edges, 0)
        self.assertEqual(rep.inverted_edges, 0)
        self.assertAlmostEqual(rep.signed_volume_mm3, 1000.0, places=5)
        self.assertEqual(rep.bbox_min, (0.0, 0.0, 0.0))
        self.assertEqual(rep.bbox_max, (10.0, 10.0, 10.0))

    def test_binary_stl_header_starting_with_solid(self) -> None:
        raw = encode_binary_stl(box_tris(), header=b"solid binary header should not confuse parser")
        tris = mesh_checks.parse_stl_bytes(raw)
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertAlmostEqual(rep.signed_volume_mm3, 1000.0, places=5)

    def test_ascii_stl_cube_valid(self) -> None:
        tris = mesh_checks.parse_stl_bytes(encode_ascii_stl(box_tris()))
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertEqual(rep.triangle_count, 12)
        self.assertAlmostEqual(rep.signed_volume_mm3, 1000.0, places=5)

    def test_missing_face_open_hole_fails(self) -> None:
        # Remove the two triangles of the -Z face, leaving 4 boundary edges.
        tris = box_tris()[2:]
        rep = mesh_checks.analyze_mesh(tris)
        self.assertFalse(rep.is_watertight_manifold)
        self.assertEqual(rep.boundary_edges, 4)
        self.assertEqual(rep.non_manifold_edges, 0)
        self.assertEqual(rep.inverted_edges, 0)

    def test_flipped_triangle_normal_fails(self) -> None:
        tris = box_tris()
        a, b, c = tris[0]
        tris[0] = (a, c, b)
        rep = mesh_checks.analyze_mesh(tris)
        self.assertFalse(rep.is_watertight_manifold)
        self.assertEqual(rep.boundary_edges, 0)
        self.assertEqual(rep.non_manifold_edges, 0)
        self.assertEqual(rep.inverted_edges, 3)

    def test_non_manifold_shared_edge_fails(self) -> None:
        tris = box_tris()
        # Extra fin triangle sharing edge (0, 0, 0)-(10, 0, 0) creates a 3-face non-manifold edge.
        tris.append(((0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (5.0, -5.0, -5.0)))
        rep = mesh_checks.analyze_mesh(tris)
        self.assertFalse(rep.is_watertight_manifold)
        self.assertGreaterEqual(rep.non_manifold_edges, 1)

    def test_degenerate_zero_area_triangle_fails(self) -> None:
        tris = box_tris()
        tris.append(((0.0, 0.0, 0.0), (5.0, 0.0, 0.0), (10.0, 0.0, 0.0)))
        rep = mesh_checks.analyze_mesh(tris)
        self.assertFalse(rep.is_watertight_manifold)
        self.assertEqual(rep.degenerate_triangles, 1)

    def test_inside_out_cube_negative_volume_fails(self) -> None:
        tris = [(a, c, b) for a, b, c in box_tris()]
        rep = mesh_checks.analyze_mesh(tris)
        self.assertFalse(rep.is_watertight_manifold)
        self.assertEqual(rep.boundary_edges, 0)
        self.assertEqual(rep.inverted_edges, 0)
        self.assertAlmostEqual(rep.signed_volume_mm3, -1000.0, places=5)

    def test_signed_volume_translation_invariance(self) -> None:
        tris = box_tris(100.0, -50.0, 25.0, 112.0, -45.0, 33.0)
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertAlmostEqual(rep.signed_volume_mm3, 12.0 * 5.0 * 8.0, places=5)

    def test_3mf_xml_cube_valid(self) -> None:
        verts, faces = make_box_triangles(0.0, 0.0, 0.0, 10.0, 20.0, 5.0)
        tris = mesh_checks.parse_3mf_bytes(encode_3mf(verts, faces))
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertEqual(rep.triangle_count, 12)
        self.assertAlmostEqual(rep.signed_volume_mm3, 1000.0, places=5)

    def test_3mf_unit_scaling_component_and_reflection(self) -> None:
        # 1 cm x 2 cm x 3 cm box = 6000 mm^3; mirror across X and translate +5 cm in X.
        verts, faces = make_box_triangles(0.0, 0.0, 0.0, 1.0, 2.0, 3.0)
        raw = encode_3mf(
            verts,
            faces,
            unit="centimeter",
            use_component=True,
            transform="-1 0 0 0 1 0 0 0 1 5 0 0",
        )
        tris = mesh_checks.parse_3mf_bytes(raw)
        rep = mesh_checks.analyze_mesh(tris)
        self.assertTrue(rep.is_watertight_manifold)
        self.assertAlmostEqual(rep.signed_volume_mm3, 6000.0, places=4)
        self.assertAlmostEqual(rep.bbox_min[0], 40.0, places=4)
        self.assertAlmostEqual(rep.bbox_max[0], 50.0, places=4)

    def test_print_bed_and_volume_helpers(self) -> None:
        rep_ok = mesh_checks.analyze_mesh(box_tris(0.0, 0.0, 0.02, 50.0, 60.0, 15.0))
        self.assertEqual(mesh_checks.check_print_bed(rep_ok), [])

        rep_bad = mesh_checks.analyze_mesh(box_tris(0.0, 0.0, 0.5, 250.0, 60.0, 15.0))
        bed_errs = mesh_checks.check_print_bed(rep_bad)
        self.assertEqual(len(bed_errs), 2)

        ok, _, _ = mesh_checks.check_volume_match(1010.0, 1000.0)
        self.assertTrue(ok)
        ok_small, _, _ = mesh_checks.check_volume_match(14.0, 10.0)
        self.assertTrue(ok_small)
        bad, _, _ = mesh_checks.check_volume_match(1050.0, 1000.0)
        self.assertFalse(bad)


if __name__ == "__main__":
    unittest.main()
