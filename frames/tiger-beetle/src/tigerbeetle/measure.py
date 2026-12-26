"""Volumes and areas that can be trusted on the traced parts.

build123d's `volume` and `area` sample every face at a fixed number of points. A flat face whose edge is one long
spline, which is what a traced outline is, needs far more: the default put the 5 mm arm at 16120 mm3 where its cut
outline holds 13435, and the top plate at 20542 where it holds 13443. The integration here goes on until it settles
to `TOL`; a test holds it against the area of the DXF, measured as a polygon.

Importing this module gives the same measure to the engine's own checks, which intersect these plates with bolts,
rings and discs and read the volume of what is left.
"""

from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from stinger import checks as engine_checks
from stinger import hardware as engine_hardware

TOL = 1e-6  # relative


def volume(shape) -> float:
    """mm3 of a part, or of what a boolean left (nothing at all counts as 0)."""
    if shape is None:
        return 0.0
    return float(sum(_volume(s) for s in shape.solids()))


def _volume(solid) -> float:
    props = GProp_GProps()
    # (shape, result, tolerance, closed solids only, use the spans of the splines, centre of mass, inertia, skip shared)
    if BRepGProp.VolumePropertiesGK_s(solid.wrapped, props, TOL, False, True, False, False, False) < 0:
        raise RuntimeError("the kernel could not integrate this volume")
    return props.Mass()


def area(face) -> float:
    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face.wrapped, props, TOL)
    return float(props.Mass())


def overlap(a, b) -> float:
    """Shared volume of two shapes, 0 when they are apart. Unlike the engine's, a failed boolean is not a pass."""
    p, q = a.bounding_box(), b.bounding_box()
    if any(getattr(p.max, k) < getattr(q.min, k) or getattr(q.max, k) < getattr(p.min, k) for k in "XYZ"):
        return 0.0
    return volume(a & b)


engine_checks.overlap = overlap
engine_hardware.overlap = overlap
