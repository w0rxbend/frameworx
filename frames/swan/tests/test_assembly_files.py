"""The assembly files hold every part where the code has it. The files are read back: a part exported with its own
location applied twice keeps its shape and its volume, and only its place gives it away."""

from pathlib import Path

import numpy as np
import pytest
from build123d import Compound, export_step, import_step, import_stl

from swan import accessories as ACC
from swan import export
from swan import gear as G
from swan import geometry as GEO
from swan.printmesh import CHORD, volume

ASSEMBLY = Path(__file__).resolve().parents[1] / "exports" / "assembly"


def printed() -> dict:
    """Every printed piece on the aircraft, by the name it has in the files."""
    return {
        a.name if i == 0 else f"{a.name}_{i + 1}": part
        for a in ACC.assembly()
        for i, part in enumerate((a.part, *a.instances))
    }


CONTENTS = {
    "swan_frame": GEO.parts,
    "swan_complete": lambda: {**GEO.parts(), **printed(), **{n: p for n, (p, _color, _opacity) in G.build().items()}},
}


def corners(shape) -> tuple:
    bb = shape.bounding_box()
    return (*bb.min, *bb.max)


def misplaced(step: Path, want: dict) -> list[str]:
    """The parts of a STEP file that do not lie where the code has them, by name and by the corners of their box."""
    found = import_step(step)
    got = {child.label: corners(child) for child in found.children}
    assert len(got) == len(found.children)
    return sorted(n for n in got.keys() | want.keys() if got.get(n) != pytest.approx(want.get(n), abs=0.01))


@pytest.mark.parametrize("stem", CONTENTS)
def test_every_part_of_the_step_file_lies_where_the_code_has_it(stem):
    parts = CONTENTS[stem]()
    assert misplaced(ASSEMBLY / f"{stem}.step", {n: corners(p) for n, p in parts.items()}) == []


@pytest.mark.parametrize("stem", CONTENTS)
def test_the_mesh_of_the_assembly_fills_the_same_box(stem):
    boxes = [corners(p) for p in CONTENTS[stem]().values()]
    mesh = corners(import_stl(ASSEMBLY / f"{stem}.stl"))
    short = [mesh[i] - min(b[i] for b in boxes) for i in (0, 1, 2)]
    short += [max(b[i] for b in boxes) - mesh[i] for i in (3, 4, 5)]
    assert min(short) > -0.01 and max(short) < CHORD, short


@pytest.mark.parametrize("stem", CONTENTS)
def test_the_mesh_of_the_assembly_is_as_large_as_its_parts(stem):
    data = (ASSEMBLY / f"{stem}.stl").read_bytes()
    v = np.frombuffer(data, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")], offset=84)["v"]
    size = volume(v.reshape(-1, 3).astype(float), np.arange(3 * len(v)).reshape(-1, 3))
    assert size == pytest.approx(sum(p.volume for p in CONTENTS[stem]().values()), rel=0.005)


def test_an_assembly_that_moves_its_parts_twice_bites(tmp_path):
    parts = {n: printed()[n] for n in ("motor_bumper", "landing_leg", "leg_clamp_2")}
    want = {n: corners(p) for n, p in parts.items()}
    export_step(export.assembled(parts), tmp_path / "good.step")
    assert misplaced(tmp_path / "good.step", want) == []
    twice = Compound(children=[named(p.moved(p.location), n) for n, p in parts.items()])
    export_step(twice, tmp_path / "twice.step")
    assert misplaced(tmp_path / "twice.step", want) == ["landing_leg", "leg_clamp_2"]
    assert {n: corners(p) for n, p in parts.items()} == want  # and the code's own parts have not moved


def named(part, name: str):
    part.label = name
    return part
