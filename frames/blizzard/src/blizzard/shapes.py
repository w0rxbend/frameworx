"""Plane and solid building blocks that every Armor Line module draws with. Shared, and it knows no frame's sizes."""

from math import hypot

from build123d import (
    Align,
    Box,
    Circle,
    Cylinder,
    Face,
    GeomType,
    Kind,
    Line,
    Part,
    Polygon,
    Pos,
    Sketch,
    Wire,
    extrude,
    offset,
)

MIN_Z = (Align.CENTER, Align.CENTER, Align.MIN)
DUST = 0.05  # mm, the shortest arc worth cutting


def poly(points) -> Sketch:
    pts = [tuple(p) for p in points]
    area2 = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1], strict=True))
    return Polygon(*(pts if area2 > 0 else pts[::-1]), align=None)


def whole(right_half) -> list[tuple[float, float]]:
    """A closed outline from its right half, whose first and last points lie on the centre line."""
    return list(right_half) + [(-x, y) for x, y in reversed(right_half)][1:-1]


def disc(xy, d: float) -> Sketch:
    return Pos(xy[0], xy[1]) * Circle(d / 2)


def rect(x0, y0, x1, y1) -> Sketch:
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def slot(p0, p1, w: float) -> Sketch:
    (x0, y0), (x1, y1) = p0, p1
    n = hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / n * w / 2, (x1 - x0) / n * w / 2
    return (
        poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
        + disc(p0, w)
        + disc(p1, w)
    )


def soften(shape: Sketch, r: float) -> Sketch:
    """Rounds every corner, inner and outer, to r."""
    s = offset(offset(shape, -r, kind=Kind.ARC), r, kind=Kind.ARC)
    return offset(offset(s, r, kind=Kind.ARC), -r, kind=Kind.ARC)


def without_dust(shape: Sketch, short: float = DUST) -> Sketch:
    """The same outline without arcs shorter than `short` between two straight runs: those meet at the arc's middle
    instead. Rounding a finely drawn curve leaves such arcs, and a mesh of one has triangles without any area."""
    face = shape.faces()[0]
    edges = list(face.outer_wire().order_edges())
    n = len(edges)
    straight = [e.geom_type == GeomType.LINE for e in edges]
    dust = [e.length < short and straight[i - 1] and straight[(i + 1) % n] for i, e in enumerate(edges)]
    if not any(dust):
        return shape
    starts = []  # where each edge begins, on the way round
    for i, e in enumerate(edges):
        before = edges[i - 1]
        starts.append(min((e @ 0, e @ 1), key=lambda p: min((p - before @ 0).length, (p - before @ 1).length)))
    for i, e in enumerate(edges):
        if dust[i]:
            starts[i] = starts[(i + 1) % n] = e @ 0.5
    kept = [Line(starts[i], starts[(i + 1) % n]) if straight[i] else e for i, e in enumerate(edges) if not dust[i]]
    return Sketch() + Face(Wire(kept), face.inner_wires())


def cyl(x, y, z0, z1, d) -> Part:
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=MIN_Z)


def box(x0, y0, z0, x1, y1, z1) -> Part:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prism(face, z0: float, z1: float) -> Part:
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)
