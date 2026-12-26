"""The print files are closed meshes of the parts they stand for, and hold no triangle too small for a file."""

import re
import zipfile
from pathlib import Path

import numpy as np
import pytest
from build123d import import_step

from coral import accessories as ACC
from coral.printmesh import flaws, tidy, volume

PRINT = Path(__file__).resolve().parents[1] / "exports" / "print"
STEMS = sorted(p.stem for p in (PRINT / "step").glob("*.step"))


def welded(corners: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v, t = np.unique(corners.reshape(-1, 3), axis=0, return_inverse=True)
    return v.astype(float), t.reshape(-1, 3)


def read_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
    data = path.read_bytes()
    rows = np.frombuffer(data, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")], offset=84)
    assert len(rows) == int.from_bytes(data[80:84], "little")
    return welded(rows["v"])


def read_3mf(path: Path) -> tuple[np.ndarray, np.ndarray]:
    with zipfile.ZipFile(path) as z:
        text = z.read("3D/3dmodel.model").decode()
    v = re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', text)
    t = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', text)
    return np.array(v, dtype=float), np.array(t, dtype=int)


def test_every_printed_part_has_its_three_files():
    assert set(STEMS) == {"unibody", "belly", *(a.name for a in ACC.build_all())}
    for folder in ("stl", "3mf"):
        assert sorted(p.stem for p in (PRINT / folder).iterdir()) == STEMS


@pytest.mark.parametrize("stem", STEMS)
def test_the_print_mesh_is_closed_and_as_large_as_the_part(stem):
    solid = import_step(PRINT / "step" / f"{stem}.step")
    for v, t in (read_stl(PRINT / "stl" / f"{stem}.stl"), read_3mf(PRINT / "3mf" / f"{stem}.3mf")):
        assert flaws(v, t) == {}
        assert volume(v, t) == pytest.approx(solid.volume, rel=0.005)


CUBE = np.array([(x, y, z) for x in (0.0, 1.0) for y in (0.0, 1.0) for z in (0.0, 1.0)])
SKIN = np.array(
    [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1)]
    + [(2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
)


def split(at: tuple[float, float, float]) -> tuple[np.ndarray, np.ndarray]:
    """The cube with one more point on its edge from corner 0 to corner 1."""
    t = [r for r in SKIN.tolist() if r not in ([0, 1, 3], [0, 5, 1])]
    return np.vstack([CUBE, at]), np.array([*t, (0, 8, 3), (8, 1, 3), (0, 5, 8), (8, 5, 1)])


def test_flaws_bite():
    assert flaws(CUBE, SKIN) == {} and volume(CUBE, SKIN) == pytest.approx(1.0)
    assert flaws(CUBE, SKIN[1:]) == {"open sides": 3}
    assert flaws(CUBE, np.vstack([SKIN[0, ::-1], SKIN[1:]])) == {"doubled sides": 3}
    assert "empty triangles" in flaws(*split((0.0, 0.0, 0.00001)))


def test_a_side_too_short_for_a_file_is_shrunk_away():
    v, t = split((0.0, 0.0, 0.00001))
    v, t = tidy(v, t)
    assert (len(v), len(t)) == (8, 12)
    assert flaws(v, t) == {} and volume(v, t) == pytest.approx(1.0, abs=1e-4)


def test_a_needle_is_turned_away():
    # the corner of a flat triangle on the middle of its longest side: no side is short, and it has no area
    v = np.vstack([CUBE, (0.0, 0.5, 0.5)])
    t = [r for r in SKIN.tolist() if r not in ([0, 1, 3], [0, 3, 2])]
    t = np.array([*t, (0, 1, 3), (0, 3, 8), (0, 8, 2), (8, 3, 2)])
    assert flaws(v, t) == {"empty triangles": 1}
    v, t = tidy(v, t)
    assert flaws(v, t) == {} and len(t) == 14 and volume(v, t) == pytest.approx(1.0)
