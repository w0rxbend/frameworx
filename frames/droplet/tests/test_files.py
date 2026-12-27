"""What Droplet writes: meshes without holes, lean STEP files, every part where it sits."""

import pytest

from droplet import geometry as GEO
from droplet import params as P


def test_a_cracked_mesh_is_welded_shut_and_a_real_hole_is_not():
    from droplet.export import closed, welded

    corners = [(0.0, 0.0, 0.0), (9.0, 0.0, 0.0), (0.0, 9.0, 0.0), (0.0, 0.0, 9.0), (0.0, 0.0, 9.001)]
    cracked = [[0, 2, 1], [0, 1, 3], [1, 2, 4], [0, 3, 2]]  # the third face misses its corner by a micron
    assert not closed(cracked)
    assert closed(welded(corners, cracked, 0.002)[1])
    assert not closed(welded(corners, cracked[:3], 0.002)[1])


def test_a_crack_of_three_edges_is_filled_and_a_hole_is_not():
    from droplet.export import closed, filled

    for height, shut in (
        (0.001, True),
        (0.1, False),
    ):  # a point that one face has on its edge and its neighbour has not
        points = [(0.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, 8.0, 0.0), (0.0, 0.0, 8.0), (3.0, 0.0, height)]
        tris = [[0, 2, 1], [0, 4, 3], [4, 1, 3], [1, 2, 3], [0, 3, 2]]
        assert not closed(tris)
        assert closed(filled(points, tris)) is shut


def test_flat_triangles_and_shared_edges_are_mended():
    from droplet.export import FLAT, _height, closed, mended, mesh_volume, parted, welded

    # a corner cube whose floor has a corner on its own edge: 0-4-1 is a triangle without area
    points = [(0.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, 8.0, 0.0), (0.0, 0.0, 8.0), (3.0, 0.0, 0.0)]
    tris = [[0, 2, 1], [0, 1, 4], [0, 4, 3], [4, 1, 3], [1, 2, 3], [0, 3, 2]]
    assert closed(tris)
    assert min(_height(*(points[p] for p in t))[0] for t in tris) <= FLAT
    out = mended(points, tris)
    assert closed(out)
    assert min(_height(*(points[p] for p in t))[0] for t in out) > 1.0
    assert mesh_volume(points, out) == pytest.approx(8**3 / 6)

    # two wedges that touch along one edge, 0-1: four triangles meet there
    points = [(0, 0, 0), (0, 0, 9), (5, -2, 4), (5, 2, 4), (-5, -2, 4), (-5, 2, 4)]
    wedge = [[0, 2, 1], [0, 3, 2], [1, 2, 3], [0, 1, 3]]
    other = [[0, 1, 4], [0, 4, 5], [1, 5, 4], [0, 5, 1]]
    assert closed(wedge) and closed(other)
    assert not closed(wedge + other)
    assert parted(points, wedge + other) == [list(t) for t in wedge + other]  # parting them would move the surface

    # three points in one row of cells: the second must be found by the third
    assert len(welded([(0.0, 0.0, 0.0), (0.9, 0.9, 0.0), (0.95, 0.95, 0.0)], [], 1.0)[0]) == 2


def test_a_fold_goes_and_the_rest_stays():
    from droplet.export import closed, unfolded

    solid = [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]]
    assert unfolded(solid) == solid
    folded = [*solid, [0, 1, 2], [1, 0, 2]]
    assert not closed(folded)
    left = unfolded(folded)
    assert closed(left)
    assert len(left) == 4


def test_the_assembly_file_keeps_every_part_where_it_sits():
    from droplet.export import together

    whole, parts = together(GEO.parts()).bounding_box(), [p.bounding_box() for p in GEO.parts().values()]
    assert whole.max.Z == pytest.approx(P.Z_FLAT)
    assert whole.min.X == pytest.approx(min(b.min.X for b in parts))
    assert [round(c.bounding_box().min.Z, 3) for c in together(GEO.parts()).children] == [
        round(b.min.Z, 3) for b in parts
    ]


@pytest.mark.parametrize("name", ["shell_top", "hull", "cover", "boot"])
def test_the_skin_makes_small_sound_files(name, tmp_path):
    import struct

    from droplet import accessories as ACC
    from droplet.export import FLAT, _height, _solid_files, closed, exact_volume, mesh_volume

    top = next(a.part for a in ACC.build_all() if a.name == name)
    _solid_files(top, tmp_path / "top", tmp_path / "top.3mf")
    assert (
        tmp_path / "top.step"
    ).stat().st_size < 25e6  # the top shell was once a hundred: every patch wrote out the whole surface
    data = (tmp_path / "top.stl").read_bytes()
    rows = [r[3:12] for r in struct.iter_unpack("<12fH", data[84:])]
    corners = [tuple(r[k : k + 3]) for r in rows for k in (0, 3, 6)]
    index = {p: i for i, p in enumerate(dict.fromkeys(corners))}
    points, triangles = list(index), [[index[p] for p in corners[k : k + 3]] for k in range(0, len(corners), 3)]
    assert len(rows) == struct.unpack_from("<I", data, 80)[0]
    assert closed(triangles)
    assert min(_height(*(points[p] for p in t))[0] for t in triangles) > FLAT
    assert mesh_volume(points, triangles) == pytest.approx(exact_volume(top), rel=0.01)
    assert top.volume == pytest.approx(exact_volume(top), rel=0.005)  # the masses are worked out from this one


def test_the_loft_drops_knots_and_keeps_its_shape(monkeypatch):
    from OCP.BRep import BRep_Tool

    from droplet import shell as S

    def crest(solid):
        surfaces = [BRep_Tool.Surface_s(f.wrapped) for f in solid.faces()]
        return max((s for s in surfaces if hasattr(s, "NbUPoles")), key=lambda s: s.NbUPoles())

    lean = crest(S.TOP.solid())
    monkeypatch.setattr(S, "lofted", S.Solid.make_loft)
    full = crest(S.TOP.solid())
    assert lean.NbUPoles() < full.NbUPoles() / 4
    u0, u1, v0, v1 = full.Bounds()
    at = [(u0 + (u1 - u0) * i / 400, v0 + (v1 - v0) * j / 40) for i in range(401) for j in range(41)]
    assert max(full.Value(u, v).Distance(lean.Value(u, v)) for u, v in at) < 0.002


def test_the_patches_are_the_same_solid():
    from OCP.BRep import BRep_Tool

    from droplet import shell as S
    from droplet.export import exact_volume

    whole = S.TOP.solid()
    patched = S.patched(whole)
    assert patched.is_valid and len(patched.faces()) > 50
    assert exact_volume(patched) == pytest.approx(exact_volume(whole), rel=1e-4)

    def poles(solid):
        surfaces = [BRep_Tool.Surface_s(f.wrapped) for f in solid.faces()]
        return sum(s.NbUPoles() * s.NbVPoles() for s in surfaces if hasattr(s, "NbUPoles"))

    assert poles(patched) < 3 * poles(whole)  # each patch has only its own piece of the surface


def test_every_cut_file_carries_its_whole_name():
    """The lower skin is 1.5 mm thick: the point in its name is not the start of a suffix."""
    from pathlib import Path

    folder = Path(__file__).parents[1] / "exports" / "cnc"
    want = {f"{make().stem}.{kind}" for make in GEO.PLATES.values() for kind in ("dxf", "step", "stl")}
    assert {f.name for f in folder.iterdir()} == want
    assert "lower_skin_1.5mm_x1_weave0.dxf" in want


def test_no_exported_file_is_over_the_repositorys_limit():
    from pathlib import Path

    files = [f for f in (Path(__file__).parents[1] / "exports").rglob("*") if f.is_file()]
    assert files
    assert max(f.stat().st_size for f in files) < 50e6
