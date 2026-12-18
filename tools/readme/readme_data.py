"""What the README tools read: the frames in lineup order, the four lines, and the repo's real numbers.

Standard library only, so `gen_table.py` runs on a bare runner. `lineup.py` (which needs Pillow) imports
the same module, so the picture and the table can never disagree about order, names or numbers.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "w0rxbend/frameworx"
SITE = "https://w0rxbend.github.io/frameworx"


@dataclass(frozen=True)
class Line:
    key: str  # frame.json "collection"
    name: str
    pitch: str  # one sentence for the README
    short: str  # a few words for the lineup picture
    order: tuple[str, ...]  # the story order inside the line; frames not listed follow by size


LINES = (
    Line(
        "shell",
        "Shell Line",
        "Carbon on the inside, couture on the outside: a carbon skeleton wholly clad in printed shells "
        "that meet on one parting line.",
        "Carbon skeletons, fully clad in printed shells",
        ("pebble", "pearl", "droplet", "stingray", "swift"),
    ),
    Line(
        "stinger",
        "Stinger Line",
        "Five designs on one shared Python engine. The Stinger engine builds the plates, the printed kit, "
        "the checks and the renders; each design brings its own numbers and its own attitude.",
        "Five designs on one shared Python engine",
        ("stinger", "hornet", "dart", "raptor", "orb"),
    ),
    Line(
        "tiger",
        "Tiger Line",
        "A measured reconstruction of a commercial 7-inch frame, traced from the owner's own parts, and three "
        "new designs in its style. The new three are built on the Stinger engine; the reconstruction borrows its "
        "toolkit.",
        "A measured reconstruction and three new designs in its style",
        ("tiger-beetle", "tigerbee", "tiger-beetle-v2", "tigerbee-lr"),
    ),
    Line(
        "specials",
        "Specials",
        "Standalone experiments that refused to fit a family: an all-printed unibody, a supercar body and "
        "box-beam arms.",
        "Standalone experiments",
        ("swan", "apex", "longbow"),
    ),
)

TIGER_NOTE = "Not affiliated with or endorsed by the maker of the Tiger Beetle frame."

_CHECKS = re.compile(r"(\d+)/(\d+) (?:frame|skeleton) checks")
_PRINTED = re.compile(r"(\d+)/(\d+) printed parts")
_SKIN = re.compile(r"(\d+)/(\d+) skin checks")


@dataclass
class Frame:
    slug: str
    meta: dict = field(repr=False)

    @property
    def dir(self) -> Path:
        return ROOT / "frames" / self.slug

    @property
    def display_name(self) -> str:
        return self.meta.get("display_name") or f"{self.meta.get('name', self.slug)} {self.meta.get('size_label', '')}"

    @property
    def verified(self) -> dict:
        v = self.meta.get("verified")
        return v if isinstance(v, dict) else {}

    def _pair(self, pattern: re.Pattern) -> tuple[int, int] | None:
        m = pattern.search(str(self.verified.get("checks", "")))
        return (int(m.group(1)), int(m.group(2))) if m else None

    @property
    def frame_checks(self) -> tuple[int, int] | None:
        """(passed, total) frame checks from frame.json "verified", or None while it is pending."""
        return self._pair(_CHECKS)

    @property
    def printed_parts(self) -> tuple[int, int] | None:
        return self._pair(_PRINTED)

    @property
    def skin_checks(self) -> tuple[int, int] | None:
        return self._pair(_SKIN)

    @property
    def tests(self) -> int:
        t = self.verified.get("tests")
        return t if isinstance(t, int) and not isinstance(t, bool) else 0

    @property
    def is_verified(self) -> bool:
        return self.frame_checks is not None and self.tests > 0


def load_frames(root: Path = ROOT) -> list[Frame]:
    """Every frames/<slug>/frame.json, in lineup order: line by line, then the story order inside a line."""
    frames = []
    for meta_file in sorted((root / "frames").glob("*/frame.json")):
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        frames.append(Frame(meta.get("slug") or meta_file.parent.name, meta))
    line_index = {line.key: i for i, line in enumerate(LINES)}

    def key(f: Frame) -> tuple:
        line = f.meta.get("collection")
        i = line_index.get(line, len(LINES))
        order = LINES[i].order if i < len(LINES) else ()
        pos = order.index(f.slug) if f.slug in order else len(order)
        return (i, pos, float(f.meta.get("size_in") or 0), float(f.meta.get("wheelbase_mm") or 0), f.slug)

    return sorted(frames, key=key)


def by_line(frames: list[Frame]) -> list[tuple[Line, list[Frame]]]:
    out = [(line, [f for f in frames if f.meta.get("collection") == line.key]) for line in LINES]
    stray = [f for f in frames if f.meta.get("collection") not in {line.key for line in LINES}]
    if stray:
        out.append((Line("other", "Other", "Frames without a line yet.", "Other", ()), stray))
    return [(line, fs) for line, fs in out if fs]


def repo_files(root: Path = ROOT, under: str = "frames") -> list[Path]:
    """Files git tracks or would track (untracked but not ignored) under `under`; a plain walk without git."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", under],
            cwd=root,
            capture_output=True,
            check=True,
        ).stdout
        paths = {root / p for p in out.decode("utf-8", "surrogateescape").split("\0") if p}
        return sorted(p for p in paths if p.is_file())
    except (OSError, subprocess.CalledProcessError):
        skip = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules", ".git"}
        found = []
        for dirpath, dirnames, filenames in os.walk(root / under):
            dirnames[:] = [d for d in dirnames if d not in skip]
            found += [Path(dirpath) / name for name in filenames]
        return sorted(found)


@dataclass
class Stats:
    frames: int
    lines: int
    verified_frames: int
    tests: int
    frame_checks: int
    skin_checks: int
    printed_parts: int
    python_lines: int
    export_files: int
    dxf: int
    step: int
    stl: int
    threemf: int
    fcstd: int
    renders: int
    exports_mb: float


def stats(frames: list[Frame], root: Path = ROOT) -> Stats:
    files = repo_files(root)
    exports = [p for p in files if len(p.relative_to(root).parts) > 3 and p.relative_to(root).parts[2] == "exports"]

    def count(*suffixes: str) -> int:
        return sum(1 for p in exports if p.suffix.lower() in suffixes)

    python_lines = 0
    for p in files:
        rel = p.relative_to(root).parts
        if p.suffix == ".py" and len(rel) > 3 and rel[2] == "src":
            python_lines += sum(1 for line in p.read_text(encoding="utf-8").splitlines() if line.strip())

    verified = [f for f in frames if f.is_verified]
    return Stats(
        frames=len(frames),
        lines=len(by_line(frames)),
        verified_frames=len(verified),
        tests=sum(f.tests for f in verified),
        frame_checks=sum(f.frame_checks[1] for f in verified if f.frame_checks),
        skin_checks=sum(f.skin_checks[1] for f in verified if f.skin_checks),
        printed_parts=sum(f.printed_parts[1] for f in verified if f.printed_parts),
        python_lines=python_lines,
        export_files=len(exports),
        dxf=count(".dxf"),
        step=count(".step", ".stp"),
        stl=count(".stl"),
        threemf=count(".3mf"),
        fcstd=count(".fcstd"),
        renders=sum(1 for p in exports if p.suffix.lower() == ".png" and "renders" in p.relative_to(root).parts),
        exports_mb=sum(p.stat().st_size for p in exports) / 1e6,
    )


def number_word(n: int) -> str:
    words = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen"
    words += " seventeen eighteen nineteen twenty"
    parts = words.split()
    return parts[n] if 0 <= n < len(parts) else f"{n:,}"
