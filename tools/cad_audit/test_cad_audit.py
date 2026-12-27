"""Unit tests for tools/cad_audit: mesh loaders, watertight 2-manifold checks, and where assembly solids lie.

Standard library only, but for the tests that write real STEP files: they need build123d, which every frame's virtual
environment has, and are skipped where there is none.
"""

from __future__ import annotations

import importlib.util
import io
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import assembly_match
import audit
import cut_match
import frame_worker
import mesh_checks
from assembly_match import SolidRow

HERE = Path(__file__).resolve().parent


def python_with_build123d() -> str | None:
    if importlib.util.find_spec("build123d"):
        return sys.executable
    return next((str(p) for p in sorted(HERE.parents[1].glob("frames/*/.venv/bin/python"))), None)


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

    def test_a_stated_carbon_mass_is_held_against_the_cut_file(self) -> None:
        verts, faces = make_box_triangles(0.0, 0.0, 0.0, 100.0, 50.0, 2.0)  # 10 000 mm3, 15.5 g
        tris = [[verts[k] for k in f] for f in faces]
        with tempfile.TemporaryDirectory() as tmp:
            body = b"".join(struct.pack("<12fH", 0, 0, 0, *(x for p in t for x in p), 0) for t in tris)
            (Path(tmp) / "plate_2mm.stl").write_bytes(bytes(80) + struct.pack("<I", len(tris)) + body)

            def errs(**row) -> list[str]:
                return mesh_checks.check_carbon_masses(Path(tmp), [{"part": "plate", **row}], 1.55e-3)

            self.assertEqual(errs(mass_g=15.5, file="plate_2mm"), [])
            self.assertEqual(errs(mass_g_each=15.6, files=["cnc/plate_2mm.dxf", "cnc/plate_2mm.stl"]), [])
            self.assertEqual(len(errs(mass_g_each=18.6, file="cnc/plate_2mm.dxf")), 1)  # a fifth too heavy
            self.assertEqual(len(errs(mass_g=14.0, file="plate_2mm")), 1)


def block(name: str, at: tuple[float, float, float], size: tuple[float, float, float] = (10.0, 20.0, 5.0)) -> SolidRow:
    """A box with its lowest corner at `at`."""
    centre = tuple(a + s / 2 for a, s in zip(at, size, strict=True))
    high = tuple(a + s for a, s in zip(at, size, strict=True))
    return SolidRow(name, size[0] * size[1] * size[2], centre, at, high)


class TestAssemblyMatch(unittest.TestCase):
    live = (
        block("floor", (0.0, 0.0, 0.0), (80.0, 60.0, 2.0)),
        block("arm_left", (-40.0, 30.0, 2.0)),
        block("arm_right", (30.0, 30.0, 2.0)),
    )

    def test_the_same_solids_in_any_order_match(self) -> None:
        rep = assembly_match.compare(self.live, self.live[::-1])
        self.assertEqual((rep.matched, rep.issues), (3, ()))

    def test_a_part_moved_twice_fails_though_every_volume_is_right(self) -> None:
        twice = (*self.live[:2], block("", (60.0, 60.0, 4.0)))
        self.assertEqual(sum(r.volume for r in twice), sum(r.volume for r in self.live))
        rep = assembly_match.compare(self.live, twice)
        self.assertEqual(rep.matched, 2)
        self.assertEqual(len(rep.issues), 1)
        self.assertIn("arm_right: out of place by", rep.issues[0])

    def test_a_part_turned_on_the_spot_fails(self) -> None:
        arm = self.live[1]
        x, y, z = arm.centre
        turned = replace(arm, low=(x - 10.0, y - 5.0, z - 2.5), high=(x + 10.0, y + 5.0, z + 2.5))
        rep = assembly_match.compare(self.live, (self.live[0], turned, self.live[2]))
        self.assertIn("arm_left: out of place by 5.00 mm", rep.issues)

    def test_two_copies_in_one_place_do_not_stand_for_two_parts(self) -> None:
        rep = assembly_match.compare(self.live, (*self.live[:2], self.live[1]))
        self.assertEqual(rep.matched, 2)
        self.assertEqual(len(rep.issues), 1)

    def test_missing_and_extra_solids_fail(self) -> None:
        self.assertEqual(assembly_match.compare(self.live, self.live[:2]).issues, ("arm_right: not in the file",))
        rep = assembly_match.compare(self.live, (*self.live, block("", (0.0, 0.0, 50.0), (3.0, 3.0, 3.0))))
        self.assertEqual(len(rep.issues), 1)
        self.assertIn("is no part of the code", rep.issues[0])


def disc(x: float, y: float, d: float) -> cut_match.Loop:
    turn = [2 * pi * i / 90 for i in range(90)]
    return cut_match.loop_of([(x + d / 2 * cos(t), y + d / 2 * sin(t)) for t in turn])


class TestCutMatch(unittest.TestCase):
    outline = ((0.0, 0.0), (80.0, 0.0), (80.0, 40.0), (50.0, 30.0), (30.0, 30.0), (0.0, 40.0))
    plate = (cut_match.loop_of(outline), disc(10, 10, 3.2), disc(70, 10, 3.2), disc(40, 15, 3.2))

    def test_the_same_loops_in_any_order_match(self) -> None:
        self.assertEqual(cut_match.compare(self.plate, self.plate[::-1]), [])

    def test_a_moved_hole_fails_though_box_count_and_area_are_right(self) -> None:
        wrong = (*self.plate[:3], disc(41, 15, 3.2))
        self.assertAlmostEqual(sum(x.area for x in wrong), sum(x.area for x in self.plate))
        issues = cut_match.compare(self.plate, wrong)
        self.assertEqual(len(issues), 2)
        self.assertIn("not in the file: 3.20 x 3.20 mm at (40.00, 15.00)", issues[0])
        self.assertIn("not on the live plate: 3.20 x 3.20 mm at (41.00, 15.00)", issues[1])

    def test_another_waist_in_the_same_box_fails(self) -> None:
        waist = [(x, 28.0 if y == 30.0 else y) for x, y in self.outline]
        self.assertEqual(len(cut_match.compare(self.plate, (cut_match.loop_of(waist), *self.plate[1:]))), 2)

    def test_a_hole_of_another_size_a_missing_one_and_an_extra_one_fail(self) -> None:
        self.assertEqual(len(cut_match.compare(self.plate, (*self.plate[:3], disc(40, 15, 3.0)))), 2)
        self.assertEqual(len(cut_match.compare(self.plate, self.plate[:3])), 1)
        self.assertEqual(len(cut_match.compare(self.plate, (*self.plate, disc(60, 10, 3.2)))), 1)
        self.assertEqual(len(cut_match.compare(self.plate, (*self.plate, self.plate[1]))), 1)  # cut twice

    def test_pieces_are_joined_whichever_way_they_run(self) -> None:
        a, b, c, d, e, f = self.outline
        pieces = [[a, b], [d, c, b], [d, e], [a, f, e]]
        self.assertEqual(cut_match.join(pieces, 0.01), [self.plate[0]])
        self.assertEqual(cut_match.join(pieces[:3], 0.01), [])  # an open outline is no loop

    def test_an_edge_shorter_than_the_joints_is_no_loop_and_breaks_none(self) -> None:
        a, b, *rest = self.outline
        speck = (b[0], b[1] + 0.008)
        found = cut_match.join([[a, b], [b, (80.0, 0.004), speck], [speck, *rest, a]], 0.01)
        self.assertEqual(len(found), 1)
        self.assertEqual(cut_match.compare(self.plate[:1], found), [])


STEP_FILES = """
import json, sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
from build123d import Box, Compound, Pos, Rot, export_step
import frame_worker

frame = {"floor": Box(80, 60, 2), "arm": Pos(30, 20, 5) * Rot(0, 0, 30) * Box(40, 8, 5)}
clip = Pos(-20, 10, 8) * Box(6, 5, 4)
geo = SimpleNamespace(parts=lambda: frame)
item = SimpleNamespace(name="clip", part=clip, instances=(clip.mirror(),))
acc = SimpleNamespace(assembly=lambda: [item])
gear = SimpleNamespace(build=lambda: {"battery": (Pos(0, 0, 40) * Box(30, 70, 25), "grey", 1.0)})
prints = [item.part, *item.instances]
battery = gear.build()["battery"][0]
out = {}
for name, move in (("good", lambda p: p.moved(Pos(0, 0, 0))), ("twice", lambda p: p.moved(p.location))):
    folder = Path(sys.argv[2]) / name / "assembly"
    folder.mkdir(parents=True)
    for kind, parts in (("frame", frame.values()), ("complete", [*frame.values(), *prints, battery])):
        export_step(Compound(children=[move(p) for p in parts]), folder / f"x_{kind}.step")
    out[name] = frame_worker._check_step(folder.parent, {}, {}, geo, acc, None, None, gear)
print("REPORT" + json.dumps(out))
"""

TRACED_PART = """
import json, sys
from math import cos, pi, sin
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
from build123d import Compound, Plane, Pos, Spline, export_step, extrude, make_face
import frame_worker

# a wavy outline as one spline: the kernel's usual volume is wrong, and wrong by something else once read back
turns = [2 * pi * i / 40 for i in range(40)]
face = make_face(Spline(*[((60 + 3 * sin(23 * t)) * cos(t), (12 + 1.5 * sin(17 * t)) * sin(t)) for t in turns],
                        periodic=True)).face()
edge = face.outer_wire().edges()[0]
p = [edge.position_at(i / 6000) for i in range(6000)]
polygon = abs(sum(a.X * b.Y - a.Y * b.X for a, b in zip(p, p[1:] + p[:1]))) / 2 * 5
plate = Pos(0, 40, 0) * extrude(face, 5).mirror(Plane.YZ)
geo = SimpleNamespace(parts=lambda: {"plate": plate})


def issues(name, part):
    folder = Path(sys.argv[2]) / name
    (folder / "assembly").mkdir(parents=True)
    (folder / "print" / "step").mkdir(parents=True)
    export_step(part, folder / "print" / "step" / "plate.step")
    export_step(Compound(children=[part]), folder / "assembly" / "x_frame.step")
    rep = frame_worker._check_step(folder, {}, {"plate": plate}, geo, None, None, None)
    return {r["category"]: r["issues"] for r in rep["files"]}


same = issues("same", plate.moved(Pos(0, 0, 0)))
moved = issues("moved", plate.moved(Pos(1, 0, 0)))
thin = issues("thin", Pos(0, 40, 0) * extrude(face, 4.9).mirror(Plane.YZ))
out = {"polygon": polygon, "usual": plate.volume, "volume": frame_worker._converged(plate)[0]}
out |= {"same": same["assembly"], "one": same["print"], "moved": moved["assembly"]}
out |= {"thinner": thin["assembly"], "one_thinner": thin["print"]}
print("REPORT" + json.dumps(out))
"""


CUT_FILES = """
import json, sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
from build123d import Circle, ExportDXF, Pos, Rectangle, Unit, extrude
import frame_worker


def face(hole=(20, 0), waist=0.0):
    return (Rectangle(80, 40) - Pos(0, 20) * Rectangle(20, 10 + waist) - Pos(*hole) * Circle(1.6)).face()


sheet = SimpleNamespace(thickness=2.0, count=1, face=face, solid=lambda: extrude(face(), 2.0))
plate = SimpleNamespace(thickness=2.0, count=1, face=face(), solid=sheet.solid)
insert = SimpleNamespace(name="insert", material="Carbon 1.5 mm", qty=2, part=extrude(face(), 1.5), bed=None)
sources = {
    "PLATES": (SimpleNamespace(PLATES={"deck": lambda: plate}), None),
    "SHEETS": (None, SimpleNamespace(SHEETS={"deck": lambda: sheet})),
    "nothing": (None, None),
}
files = {"good": face(), "moved": face(hole=(21, 0)), "waist": face(waist=1.0)}
out = {}
for name, shape in files.items():
    folder = Path(sys.argv[2]) / name
    (folder / "cnc").mkdir(parents=True)
    for stem in ("deck_2mm_x1" if name != "good" else "deck_2mm", "insert_1.5mm"):
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(shape)
        dxf.write(folder / "cnc" / f"{stem}.dxf")
    for source, (geo, sheets) in sources.items():
        manifest = {"carbon": [{"part": "deck", "file": p.stem} for p in folder.glob("cnc/deck*.dxf")]}
        by_key, by_stem = frame_worker._build_plate_lookup(geo, sheets, manifest)
        if source != "nothing":
            by_stem |= frame_worker._insert_plates([insert], {"insert": insert.part})
        rep, loops = frame_worker._check_dxf(folder, by_stem)
        carbon = frame_worker._check_carbon_and_freshness(
            folder, folder, manifest, {}, by_key, loops, [], None, None, None, None, None)
        out[f"{name} {source}"] = {"dxf": rep, "carbon_and_freshness": carbon}
print("REPORT" + json.dumps(out))
"""


class TestCutFiles(unittest.TestCase):
    @unittest.skipUnless(python_with_build123d(), "no Python with build123d (run `just sync`)")
    def test_a_wrong_cut_file_fails_and_one_without_a_live_plate_is_no_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [python_with_build123d(), "-B", "-c", CUT_FILES, str(HERE), tmp]
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        got = json.loads(run.stdout.split("REPORT")[-1])
        for source in ("PLATES", "SHEETS"):
            good = got[f"good {source}"]
            self.assertTrue(good["dxf"]["ok"], good)
            self.assertTrue(good["carbon_and_freshness"]["ok"], good)
            self.assertEqual(audit.not_compared(good), {})
            for wrong in ("moved", "waist"):
                rows = got[f"{wrong} {source}"]["dxf"]["files"]
                self.assertEqual(len(rows), 2)
                for row in rows:  # the plate, and the insert that is listed with the prints
                    self.assertEqual((row["bbox_diff_mm"], row["closed_loops"]), (0.0, 2))  # these say nothing
                    self.assertEqual((row["ok"], len(row["issues"])), (False, 2), row)
        alone = got["moved nothing"]
        self.assertTrue(alone["dxf"]["ok"])
        self.assertEqual(set(audit.not_compared(alone)), {"dxf", "carbon_and_freshness"})
        self.assertEqual(audit.not_compared(alone)["dxf"], ["deck_2mm_x1.dxf", "insert_1.5mm.dxf"])

    def test_a_plate_without_a_cut_file_fails(self) -> None:
        plate = SimpleNamespace(thickness=2.0, count=1, face=mock.MagicMock())
        plate.face.faces.return_value = [plate.face]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(frame_worker, "_area", return_value=9.0):
            args = (Path(tmp), Path(tmp), {}, {}, {"deck": plate}, {}, [], None, None, None, None, None)
            report = frame_worker._check_carbon_and_freshness(*args)
        self.assertEqual(report["issues"], ["plate deck: no cut file deck_2mm_x1.dxf"])


class TestAssemblyFiles(unittest.TestCase):
    @unittest.skipUnless(python_with_build123d(), "no Python with build123d (run `just sync`)")
    def test_a_step_file_with_its_parts_moved_twice_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [python_with_build123d(), "-B", "-c", STEP_FILES, str(HERE), tmp]
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout.split("REPORT")[-1])
        self.assertTrue(report["good"]["ok"], report["good"])
        self.assertEqual({r["file"]: r["solids_in_place"] for r in report["good"]["files"]}, self.placed(5, 2))
        self.assertFalse(report["twice"]["ok"])
        for row in report["twice"]["files"]:
            self.assertEqual(row["vol_diff_pct"], 0.0)  # the volumes say nothing
            self.assertTrue(any(i.startswith("arm: out of place by") for i in row["issues"]), row)
        self.assertEqual({r["file"]: r["solids_in_place"] for r in report["twice"]["files"]}, self.placed(1, 1))

    @staticmethod
    def placed(complete: int, frame: int) -> dict[str, int]:
        return {"assembly/x_complete.step": complete, "assembly/x_frame.step": frame}

    @unittest.skipUnless(python_with_build123d(), "no Python with build123d (run `just sync`)")
    def test_solids_are_measured_again_before_they_are_called_wrong(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [python_with_build123d(), "-B", "-c", TRACED_PART, str(HERE), tmp]
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        got = json.loads(run.stdout.split("REPORT")[-1])
        self.assertLess(abs(got["volume"] / got["polygon"] - 1), 0.001)
        self.assertGreater(abs(got["usual"] / got["polygon"] - 1), 0.005)  # or this proves nothing
        self.assertEqual(got["same"], [])
        self.assertEqual(got["one"], [])
        self.assertTrue(got["moved"] and "out of place by 1.00 mm" in got["moved"][0], got["moved"])
        self.assertTrue(got["thinner"])
        self.assertTrue(got["one_thinner"])


class TestFrameWorker(unittest.TestCase):
    def test_cut_face_and_stem_come_from_the_plate_where_it_has_them(self) -> None:
        plain = SimpleNamespace(face="as flown", thickness=2.0, count=1)
        turned = SimpleNamespace(face="as flown", cut_face="as cut", stem="arm_8mm_x4_weave0", thickness=8.0, count=4)
        self.assertEqual(frame_worker._cut_face(plain), "as flown")
        self.assertEqual(frame_worker._plate_stem("deck", plain), "deck_2mm_x1")
        self.assertEqual(frame_worker._cut_face(turned), "as cut")
        self.assertEqual(frame_worker._plate_stem("arm", turned), "arm_8mm_x4_weave0")

    def test_m4_holes_count_as_bolt_holes(self) -> None:
        params, carbon = SimpleNamespace(D_M2=2.2, D_M3=3.2), SimpleNamespace(D_M3=3.2, D_M4=4.2)
        self.assertEqual(frame_worker._bolt_holes(params, carbon), [2.2, 3.2, 4.2])
        self.assertEqual(frame_worker._bolt_holes(params, None), [2.2, 3.2])

    def test_lay_on_bed_is_found_on_the_module_itself(self) -> None:
        item = SimpleNamespace(name="clip", part="in place", bed="down")
        lay = {"lay_on_bed": lambda part, bed: f"{part}, {bed}"}
        for acc in (SimpleNamespace(**lay), SimpleNamespace(base=SimpleNamespace(**lay))):
            acc.build_all = lambda: [item]
            self.assertEqual(frame_worker._build_print_lookup(acc)[1], {"clip": "in place, down"})

    def test_printed_parts_of_the_frame_itself_are_compared_lying_on_the_bed(self) -> None:
        class Part(SimpleNamespace):
            def bounding_box(self):
                return SimpleNamespace(min=SimpleNamespace(Z=self.z))

            def translate(self, by):
                return Part(z=self.z + by[2])

        geo = SimpleNamespace(parts=lambda: {"canopy": Part(z=12.0), "standoff": Part(z=3.0)})
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(frame_worker._bed_frame_parts(geo, Path(tmp), {}), {})
            folder = Path(tmp) / "print" / "step"
            folder.mkdir(parents=True)
            for name in ("canopy", "clip"):
                (folder / f"{name}.step").touch()
            self.assertEqual(frame_worker._bed_frame_parts(geo, Path(tmp), {"clip": 1}), {"canopy": Part(z=0.0)})
            geo.bedded = lambda name, part: f"{name} turned over"
            self.assertEqual(frame_worker._bed_frame_parts(geo, Path(tmp), {}), {"canopy": "canopy turned over"})

    def test_only_a_frame_without_carbon_may_go_without_cut_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            exports = Path(tmp)
            self.assertFalse(frame_worker._cuts_carbon({}, None, {"frame": [1]}, exports))
            self.assertTrue(frame_worker._cuts_carbon({}, None, {}, exports))  # no manifest: nothing says so
            self.assertTrue(frame_worker._cuts_carbon({}, None, {"carbon": [1]}, exports))
            self.assertTrue(frame_worker._cuts_carbon({"arm": 1}, None, {"frame": [1]}, exports))
            self.assertTrue(frame_worker._cuts_carbon({}, SimpleNamespace(SHEETS={"arm": 1}), {"frame": [1]}, exports))
            (exports / "cnc").mkdir()
            self.assertTrue(frame_worker._cuts_carbon({}, None, {"frame": [1]}, exports))

    def test_electronics_are_allowed_only_without_placed_and_screws_only_with_it(self) -> None:
        geo = SimpleNamespace(parts=lambda: {"floor": 1})
        gear = SimpleNamespace(build=lambda: {"battery": (3, "grey", 1.0)})
        fast = SimpleNamespace(
            screws=lambda: [SimpleNamespace(name="a", alt=False), SimpleNamespace(name="b", alt=True)]
        )
        hard = SimpleNamespace(body=lambda s: 4)
        clip = SimpleNamespace(name="clip", part=2, instances=(5,))
        old = SimpleNamespace(assembly=lambda: [clip])
        new = SimpleNamespace(assembly=lambda: [clip], placed=lambda: {"clip": 2, "clip_2": 5})
        prints = {"floor": 1, "print clip": 2, "print clip_2": 5}
        live = frame_worker._live_assemblies(geo, old, gear, fast, hard)
        self.assertEqual(live, {"frame": [{"floor": 1}], "complete": [prints, {**prints, "gear battery": 3}]})
        live = frame_worker._live_assemblies(geo, new, gear, fast, hard)
        self.assertEqual(live["complete"], [{**prints, "screw a": 4}])

    def test_modes_are_compared_with_the_files_and_held_to_the_frames_own_gate(self) -> None:
        analysis = SimpleNamespace(TWIST_MIN=250.0, mode_ok=lambda hz, grams: (hz >= 175.0, f"{hz:.0f} Hz"))
        study = {"modes_hz": {"in phase": 184.0, "opposed": 178.1}, "twist_hz": 262.6, "hover_frame_g": 450.0}

        def issues(live=study, manifest=study, studies=study, spec="178 Hz, limit 175 Hz") -> list[str]:
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "studies.json"
                path.write_text(json.dumps(studies), encoding="utf-8")
                return frame_worker._modes_freshness(live, analysis, manifest, path, spec)[1]

        old = {**study, "modes_hz": {"in phase": 184.0, "opposed": 170.0}}
        self.assertEqual(issues(), [])
        self.assertEqual(len(issues(manifest=old)), 1)
        self.assertEqual(len(issues(studies=old)), 1)
        self.assertEqual(len(issues(manifest={})), 3)  # two modes and the twist are not in it
        self.assertEqual(len(issues(spec="190 Hz")), 1)
        self.assertTrue(any("gate" in i for i in issues(live=old, manifest=old, studies=old, spec="170 Hz")))
        slack = {**study, "twist_hz": 240.0}
        self.assertEqual(len(issues(live=slack, manifest=slack, studies=slack)), 1)


class TestAudit(unittest.TestCase):
    def test_a_frame_that_takes_too_long_fails_and_does_not_end_the_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            python = Path(tmp) / ".venv" / "bin" / "python"
            python.parent.mkdir(parents=True)
            python.touch()
            frame = audit.FrameInfo("x", Path(tmp), "x", "specials")
            with mock.patch.object(audit.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)):
                report = audit.audit_one(frame, skip_freecad=True)
        self.assertFalse(report["ok"])
        self.assertIn("no report within", report["error"])

    def test_a_cut_file_that_was_compared_with_nothing_is_a_skip_not_a_pass(self) -> None:
        def printed(ok: bool, compared: bool, plates: list) -> tuple[str, dict]:
            files = [{"file": "deck_2mm.dxf", "ok": ok, "compared": compared, "issues": []}]
            checks = {
                "dxf": {"ok": ok, "count": 1, "failed": int(not ok), "files": files},
                "carbon_and_freshness": {"ok": True, "plates": plates, "freshness": {}, "issues": []},
            }
            left = audit.not_compared(checks)
            out = io.StringIO()
            with redirect_stdout(out):
                audit.print_human_report(
                    [{"slug": "x", "ok": ok, "elapsed_s": 1.0, "checks": checks, "not_compared": left}]
                )
            return out.getvalue(), left

        text, left = printed(True, True, [{"part": "deck"}])
        self.assertEqual(left, {})
        self.assertIn("[PASS] x", text)
        self.assertIn("1/1 frame(s) passed\n", text)
        text, left = printed(True, False, [])
        self.assertEqual(set(left), {"dxf", "carbon_and_freshness"})
        self.assertIn("[SKIP] x", text)
        self.assertEqual(text.count("  SKIP  "), 2)
        self.assertNotIn("PASS", text)
        self.assertIn("0/1 frame(s) passed, 1 skipped", text)
        self.assertIn("no live part to compare with: deck_2mm.dxf", text)
        self.assertIn("[FAIL] x", printed(False, False, [])[0])  # a fault is never hidden behind a skip


if __name__ == "__main__":
    unittest.main()
