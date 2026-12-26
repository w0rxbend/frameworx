"""What the Armor Line shares is one text in every frame. frames/griffin holds the master: whoever changes a shared
module changes it there and copies it, or this test fails in both frames. This file is shared as well."""

from pathlib import Path

import pytest

FRAME = Path(__file__).resolve().parents[1]
MASTER = FRAME.parent / "griffin"
SHARED = """__init__ accessories aircraft analysis arm_module bay carbon checks export fastening gallery gear geometry
hardware printcheck render service shapes""".split()
OWN = "params layout body tail".split()  # every frame draws these for itself
NAMED = "__main__"  # one text but for the frame's name


def source(frame: Path) -> Path:
    return frame / "src" / frame.name


def members() -> list[Path]:
    """The frames this test answers for: its own, and in Griffin every frame that stands on the same arm module."""
    if FRAME.name != MASTER.name:
        return [FRAME]
    return sorted(p.parents[2] for p in FRAME.parent.glob("*/src/*/arm_module.py"))


def different(frame: Path, master: Path) -> list[str]:
    """The shared files of `frame` that are not the master's, byte for byte."""
    ours, theirs = source(frame), source(master)
    out = [n for n in SHARED if (ours / f"{n}.py").read_bytes() != (theirs / f"{n}.py").read_bytes()]
    text = (ours / f"{NAMED}.py").read_text(encoding="utf-8").replace(frame.name, master.name)
    if text != (theirs / f"{NAMED}.py").read_text(encoding="utf-8"):
        out.append(NAMED)
    if (frame / "tests" / Path(__file__).name).read_bytes() != (master / "tests" / Path(__file__).name).read_bytes():
        out.append(Path(__file__).name)
    return out


@pytest.mark.parametrize("frame", members(), ids=lambda p: p.name)
def test_the_shared_modules_are_griffins_byte_for_byte(frame):
    assert different(frame, MASTER) == []


@pytest.mark.parametrize("frame", members(), ids=lambda p: p.name)
def test_every_module_is_either_shared_or_the_frames_own(frame):
    assert {p.stem for p in source(frame).glob("*.py")} == {*SHARED, *OWN, NAMED}


def test_one_changed_byte_bites(tmp_path):
    copy = tmp_path / MASTER.name
    for p in [*source(MASTER).glob("*.py"), MASTER / "tests" / Path(__file__).name]:
        to = copy / p.relative_to(MASTER)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(p.read_bytes())
    assert different(copy, MASTER) == []
    changed = source(copy) / "carbon.py"
    changed.write_bytes(changed.read_bytes() + b"\n")
    assert different(copy, MASTER) == ["carbon"]
