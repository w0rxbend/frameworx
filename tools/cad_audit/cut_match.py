"""Does a cut file hold the outline and the openings of the live plate? Standard library only: loops come as numbers.

The box and the number of loops cannot answer that. A plate with one hole moved, or drawn from last week's waist, has
both of them right. So every closed loop of the file is described by its box and the area inside it, and the loops of
the file are paired one to one with those of the plate.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from math import dist

Point = tuple[float, float]

BOX_TOL = 0.05  # mm, on every side of a loop's box
AREA_REL = 0.002
AREA_ABS = 0.5  # mm2: a flattened curve is a little smaller than the curve


@dataclass(frozen=True)
class Loop:
    """One closed curve: its box and the area inside it, whichever way round it runs."""

    low: Point
    high: Point
    area: float

    def off(self, other: Loop) -> float:
        sides = zip((*self.low, *self.high), (*other.low, *other.high), strict=True)
        return max(abs(a - b) for a, b in sides)

    def same_area(self, other: Loop) -> bool:
        return abs(self.area - other.area) <= max(AREA_ABS, AREA_REL * self.area)

    def __str__(self) -> str:
        size = " x ".join(f"{b - a:.2f}" for a, b in zip(self.low, self.high, strict=True))
        at = ", ".join(f"{(a + b) / 2:.2f}" for a, b in zip(self.low, self.high, strict=True))
        return f"{size} mm at ({at})"


def loop_of(points: Sequence[Point]) -> Loop:
    """The loop a polygon stands for; the last point may repeat the first."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    x0, y0 = points[0]  # areas are summed from a corner: far from the origin the products lose digits
    twice = sum((ax - x0) * (by - y0) - (bx - x0) * (ay - y0) for (ax, ay), (bx, by) in pairwise([*points, points[0]]))
    return Loop((min(xs), min(ys)), (max(xs), max(ys)), abs(twice) / 2)


def join(chains: Sequence[Sequence[Point]], snap: float) -> list[Loop]:
    """The closed loops that open pieces make end to end. Pieces that do not close are left out, and so are those that
    are no longer than the joints between the others: they bound nothing."""
    nodes: list[Point] = []

    def node(p: Point) -> int:
        for i, q in enumerate(nodes):
            if dist(p, q) <= snap:
                return i
        nodes.append(p)
        return len(nodes) - 1

    ends = [(node(c[0]), node(c[-1])) for c in chains]
    specks = {
        k for k, (a, b) in enumerate(ends) if a == b and sum(dist(p, q) for p, q in pairwise(chains[k])) <= 2 * snap
    }
    at: dict[int, list[int]] = defaultdict(list)
    for k, (a, b) in enumerate(ends):
        at[a].append(k)
        at[b].append(k)

    loops, used = [], specks
    for k, (start, here) in enumerate(ends):
        if k in used:
            continue
        used.add(k)
        points = list(chains[k])
        while here != start:
            following = next((n for n in at[here] if n not in used), None)
            if following is None:
                break
            used.add(following)
            a, b = ends[following]
            piece = chains[following]
            points.extend(piece[1:] if a == here else piece[-2::-1])
            here = b if a == here else a
        if here == start and len(points) > 2:
            loops.append(loop_of(points))
    return loops


def compare(live: Sequence[Loop], found: Sequence[Loop]) -> list[str]:
    """Pair every loop of the plate with one of the file's. Whatever is left on either side is an issue."""
    near = sorted(
        (off, i, j)
        for i, want in enumerate(live)
        for j, got in enumerate(found)
        if (off := want.off(got)) <= BOX_TOL and want.same_area(got)
    )
    done: set[int] = set()
    taken: set[int] = set()
    for _off, i, j in near:
        if i not in done and j not in taken:
            done.add(i)
            taken.add(j)
    issues = [f"not in the file: {want}, {want.area:.1f} mm^2" for i, want in enumerate(live) if i not in done]
    issues += [f"not on the live plate: {got}, {got.area:.1f} mm^2" for j, got in enumerate(found) if j not in taken]
    return issues
