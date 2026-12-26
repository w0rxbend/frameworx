"""Does every solid of an assembly file lie where the code has it? Standard library only: solids come as numbers.

Volumes cannot answer that. A part exported with its own location applied twice keeps its volume and its shape and
lies somewhere else, and so does a part that lost its location. So each solid is described by its volume, its centre
of mass and the corners of its box, and the solids of the file are paired one to one with the live ones.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import dist

POSITION_TOL = 0.01  # mm, on the centre of mass and every side of the box: a STEP round trip stays within 0.001
VOLUME_REL = 0.005  # and VOLUME_ABS: the limits the audit already has for one part in one file
VOLUME_ABS = 2.0  # mm3


@dataclass(frozen=True)
class SolidRow:
    """One solid: its name (in the code; a file's own names are not relied on) and where it is."""

    name: str
    volume: float
    centre: tuple[float, float, float]
    low: tuple[float, float, float]
    high: tuple[float, float, float]

    def off(self, other: SolidRow) -> float:
        """How far apart two solids are, in mm: the worst of the centre of mass and the six sides of the box."""
        sides = zip((*self.low, *self.high), (*other.low, *other.high), strict=True)
        return max(dist(self.centre, other.centre), *(abs(a - b) for a, b in sides))

    def same_volume(self, other: SolidRow) -> bool:
        diff = abs(self.volume - other.volume)
        return diff <= VOLUME_ABS or diff <= VOLUME_REL * max(abs(self.volume), 1e-9)


@dataclass(frozen=True)
class MatchReport:
    matched: int
    worst_mm: float  # among the solids that match
    issues: tuple[str, ...]
    live_left: tuple[int, ...] = ()  # the solids on either side that found no partner in their place
    found_left: tuple[int, ...] = ()


def compare(live: Sequence[SolidRow], found: Sequence[SolidRow]) -> MatchReport:
    """Pair every live solid with one of the file's. Whatever is left on either side is an issue."""
    near = sorted(
        (off, i, j)
        for i, want in enumerate(live)
        for j, got in enumerate(found)
        if want.same_volume(got) and (off := want.off(got)) <= POSITION_TOL
    )
    pair: dict[int, int] = {}
    taken: set[int] = set()
    worst = 0.0
    for off, i, j in near:
        if i in pair or j in taken:
            continue
        pair[i] = j
        taken.add(j)
        worst = max(worst, off)

    live_left = tuple(i for i in range(len(live)) if i not in pair)
    found_left = tuple(j for j in range(len(found)) if j not in taken)
    issues = []
    for i, want in enumerate(live):
        if i in pair:
            continue
        # only to say what happened to it: the nearest solid of its volume that belongs to nothing else
        same = [(want.off(got), j) for j, got in enumerate(found) if j not in taken and want.same_volume(got)]
        if same:
            off, j = min(same)
            taken.add(j)
            issues.append(f"{want.name}: out of place by {off:.2f} mm")
        else:
            issues.append(f"{want.name}: not in the file")
    for j, got in enumerate(found):
        if j not in taken:
            at = ", ".join(f"{v:.1f}" for v in got.centre)
            issues.append(f"a solid of {got.volume:.1f} mm^3 at ({at}) is no part of the code")
    return MatchReport(len(pair), worst, tuple(issues), live_left, found_left)
