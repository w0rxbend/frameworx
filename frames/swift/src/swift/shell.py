"""The body's printed skin above the parting line: a lofted shell that sits on the carbon's upper skin and prints
standing on its rim. The hull below it and the prints round the arms are in covers.py.

The shell is built upward from its rim at Z_MID. A cross-section's outside is a straight skirt over the carbon's edge,
then a drafted side facet, a bevel and a flat top; the loft runs along each facet by itself, so the creases stay crisp.
Its inside is the largest outline that keeps the wall and never leans in faster than 45 deg going up, ending in a flat
ceiling the printer bridges:
    x(z) = min over the heights z2 above z (up to the ceiling) of inset(z2) + (z2 - z)
"""

import copy
from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise
from math import cos, hypot, pi, radians, sin, tan

from build123d import (
    Circle,
    Compound,
    Edge,
    Face,
    Kind,
    Part,
    Plane,
    Pos,
    Shell,
    SlotCenterToCenter,
    Solid,
    Vector,
    Wire,
    extrude,
    offset,
)
from build123d.topology import SkipClean, downcast
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Geom import Geom_BSplineSurface
from OCP.TopLoc import TopLoc_Location

from . import geometry as GEO
from . import params as P

N_PROFILE = 24


# --- fast booleans on the lofted skin ----------------------------------------------------------------
# The top shell's outside runs the whole length of the body: every face of every cutter gets intersected with all of
# it. Two things keep that short: the outside is drawn as patches, so a cutter only meets the patches near it, and the
# cavity, which never touches the outside, is joined to it by its rim instead of subtracted.
PATCH_Y = (-60.0, -40.0, -25.0, -12.0, 0.0, 12.0, 25.0, 40.0, 55.0)


def _sewn(faces) -> Solid:
    sewing = BRepBuilderAPI_Sewing(1e-4)
    for f in faces:
        sewing.Add(f.wrapped)
    sewing.Perform()
    return Solid(Shell(downcast(sewing.SewedShape())))


def _redrawn(loft: Solid, pieces) -> Solid:
    """The loft with each long side drawn again on the surfaces that `pieces` makes of its own (across the section
    is u, along the body v), and its two flat ends on the new edges."""
    sides, ends = [], []
    for f in loft.faces():
        surface = BRep_Tool.Surface_s(f.wrapped)
        if isinstance(surface, Geom_BSplineSurface):
            new = [BRepBuilderAPI_MakeFace(s, 1e-7).Face() for s in pieces(surface.Copy())]
            sides += [Face(s.Oriented(f.wrapped.Orientation())) for s in new]
        else:
            ends.append(surface)
    for surface in ends:
        flat = Plane(surface.Pln())
        edges = [e for s in sides for e in s.edges()]
        rim = [e for e in edges if all(abs(flat.to_local_coords(e @ t).Z) < 1e-5 for t in (0, 0.5, 1))]
        sides.append(Face(BRepBuilderAPI_MakeFace(surface, Wire(rim).wrapped, True).Face()))
    return _sewn(sides)


def lofted(sections: list) -> Solid:
    """A loft through the sections, smooth along the body and straight across each facet: every section is a polygon
    of as many corners, and each of its sides draws one strip with a surface of its own."""
    return _redrawn(Solid.make_loft(sections), lambda surface: [surface])


def patched(loft: Solid) -> Solid:
    """The same solid, its long sides in patches: from one y in PATCH_Y to the next, and those over the crest in two
    halves. Each patch has a surface of its own: a STEP file writes a face's whole surface, however little of it the
    face covers."""

    def patches(surface):
        u0, u1, v0, v1 = surface.Bounds()

        def v_at(y):  # y only grows with v, and is the same all across a section
            a, b = v0, v1
            for _ in range(60):
                m = (a + b) / 2
                a, b = (m, b) if surface.Value(u0, m).Y() < y else (a, m)
            return a

        vs = [v0, *(v_at(y) for y in PATCH_Y), v1]
        across = surface.Value(u0, vs[1]).X() * surface.Value(u1, vs[1]).X() < 0
        us = [u0, (u0 + u1) / 2, u1] if across else [u0, u1]
        out = []
        for a, b in pairwise(us):
            for c, d in pairwise(vs):
                piece = surface.Copy()
                piece.Segment(a, b, c, d)
                out.append(piece)
        return out

    return _redrawn(loft, patches)


def _flat_at(part: Part, z: float) -> list:
    return [f for f in part.faces() if f.bounding_box().size.Z < 1e-6 and abs(f.center().Z - z) < 1e-6]


def _one_face(faces: list) -> Face:
    if len(faces) > 1:
        faces = faces[0].fuse(*faces[1:]).clean().faces()
    if len(faces) != 1:
        raise ValueError(f"{len(faces)} faces where one was expected")
    return faces[0]


def hollowed(outer: Part, inner: Part, levels: tuple) -> Solid:
    """`outer` less `inner`, for an inner solid that touches the outer one only in the planes z = levels."""
    drop, rims = [], []
    for z in levels:
        out_faces, in_faces = _flat_at(outer, z), _flat_at(inner, z)
        drop += out_faces + in_faces
        a, b = _one_face(out_faces), _one_face(in_faces)
        rims.append(Face(a.outer_wire(), [*a.inner_wires(), b.outer_wire()]))
    return _sewn([f for f in (*outer.faces(), *inner.faces()) if not any(f.is_same(d) for d in drop)] + rims)


SPECK = 1e-6  # mm2: a face smaller than this is a fault of the kernel


def trimmed(piece, tools: list) -> Part:
    """`piece` less the tools. The kernel can answer such a cut with nothing at all: then the tools go one by one."""
    for way in (tools, tools[::-1]):
        for steps in ([way], [[t] for t in way]):
            out = piece
            for step in steps:
                out = out - step
            if out is not None and 0.02 * piece.volume < out.volume < 1.001 * piece.volume:
                return out
    raise RuntimeError("the kernel cannot trim a piece of the skin")


def meshes(part) -> bool:
    """Whether every face can be meshed: one that cannot leaves a hole in the print file, or no file."""
    probe = copy.deepcopy(part)
    BRepMesh_IncrementalMesh(probe.wrapped, 0.1, False, 0.3, True)
    return all(BRep_Tool.Triangulation_s(f.wrapped, TopLoc_Location()) is not None for f in probe.faces())


def joined(part, piece) -> Part:
    """`part` with `piece` fused on. The kernel now and then loses most of a big shell in such a union, or leaves a face
    without area that no mesher can mesh, and says nothing. So both are looked for, and a union that fails is done again
    with a wider tolerance."""
    for tol in (None, 1e-5, 1e-4, 5e-4, 1e-3):
        out = part.fuse(piece, tol=tol)
        out = Part(Compound(out.solids()).wrapped) if hasattr(out, "solids") else Part(Compound(list(out)).wrapped)
        kept = 0.995 * part.volume < out.volume < 1.005 * (part.volume + piece.volume)
        if kept and len(out.solids()) == 1 and min(f.area for f in out.faces()) > SPECK and meshes(out):
            return out
    raise RuntimeError("the kernel cannot join two pieces of the skin")


# --- one cross-section -----------------------------------------------------------------------------
def facet_corners(b: float, zt: float, z_flat=None) -> list:
    """The corners of the right half of a section, half b wide and zt high: rim, skirt's top, shoulder, bevel's top, the
    crest's middle; cut flat at z_flat if given."""
    za = P.Z_MID + P.SKIRT
    h = max(zt - za, 0.01)
    z2 = za + P.FACET_SHOULDER * h
    x2 = b - tan(radians(P.FACET_DRAFT)) * (z2 - za)
    x3 = P.FACET_FLAT * b
    if z_flat is not None and zt > z_flat:
        x3, zt = x2 + (x3 - x2) * (z_flat - z2) / (zt - z2), z_flat
    return [(b, P.Z_MID), (b, za), (x2, z2), (x3, zt), (0.0, zt)]


def outer_profile(b: float, zt: float, z_flat=None, step: float = 0.5) -> list:
    """The same outline, rim to crest, in pieces of at most `step`: so the inset of the corners follows the true normals
    closely."""
    corners = facet_corners(b, zt, z_flat)
    out = [corners[0]]
    for (x0, z0), (x1, z1) in pairwise(corners):
        k = max(1, int(hypot(x1 - x0, z1 - z0) / step + 0.999))
        out += [(x0 + (x1 - x0) * i / k, z0 + (z1 - z0) * i / k) for i in range(1, k + 1)]
    return out


def facets(place, corners: list, z_bottom: float) -> Wire:
    """A closed polygon through the corners of a right half and their mirror images, its foot at z_bottom."""
    half = [(corners[0][0], z_bottom), *corners[1:-1]]  # the crest's middle lies on the flat top: no corner there
    pts = [place(x, z) for x, z in half] + [place(-x, z) for x, z in reversed(half)]
    return Wire.make_polygon(pts, close=True)


def _inset(prof: list, t: float) -> list:
    out = []
    for i in range(1, len(prof) - 1):
        (xa, za), (xb, zb) = prof[i - 1], prof[i + 1]
        dx, dz = xb - xa, zb - za
        n = hypot(dx, dz)
        if n < 1e-9:
            continue
        x, z = prof[i]
        out.append((x - t * dz / n, z + t * dx / n))
    return out


def _limit(inset: list, zq: float) -> float:
    best = None
    for (x0, z0), (x1, z1) in zip(inset, inset[1:], strict=False):
        if min(z0, z1) <= zq <= max(z0, z1) and z1 != z0:
            x = x0 + (x1 - x0) * (zq - z0) / (z1 - z0)
            best = x if best is None else min(best, x)
    if best is None:
        best = inset[0][0] if zq < inset[0][1] else -1.0
    return best


def raw_ceiling(prof: list, t: float, bridge_half: float) -> float:
    """The highest flat ceiling at most 2 * bridge_half wide (in a narrow section, 60 % of its width)."""
    inset = _inset(prof, t)
    want = min(bridge_half, 0.6 * _limit(inset, P.Z_MID))
    z = P.Z_MID
    while _limit(inset, z + 0.25) >= want:
        z += 0.25
    return z - 0.3


def inner_profile(prof: list, t: float, ceiling: float) -> list:
    inset = _inset(prof, t)
    zs = [P.Z_MID - 1.0 + k * 0.25 for k in range(int((ceiling - P.Z_MID + 1.0) / 0.25) + 1)]
    lim = [_limit(inset, z) for z in zs]
    out = []
    for i, z in enumerate(zs):
        x = min(lim[j] + (zs[j] - z) for j in range(i, len(zs)))
        if x <= 0:
            x0, z0 = out[-1]
            out.append((0.0, z0 + x0))
            return out
        out.append((x, z))
    out.append((0.0, out[-1][1]))
    return out


def _resample(pts: list, n: int) -> list:
    d = [0.0]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:], strict=False):
        d.append(d[-1] + hypot(x1 - x0, z1 - z0))
    out, j = [], 0
    for k in range(n):
        s = d[-1] * k / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        t = (s - d[j]) / (d[j + 1] - d[j]) if d[j + 1] > d[j] else 0
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out


def section(place, half: list, z_bottom: float) -> Wire:
    """A closed section through an inner half profile and its mirror; place(x, z) -> 3D point. A flat ceiling keeps its
    corners sharp."""
    if half[-1][1] == half[-2][1]:
        right = [place(x, z) for x, z in _resample(half[:-1], N_PROFILE - 1)] + [place(0.0, half[-1][1])]
        left = [place(-x, z) for x, z in reversed(_resample(half[:-1], N_PROFILE - 1))]
        rb, lb = place(half[0][0], z_bottom), place(-half[0][0], z_bottom)
        edges = [Edge.make_spline(right[:-1]), Edge.make_line(right[-2], left[0]), Edge.make_spline(left)]
    else:
        pts = _resample(half, N_PROFILE)
        right = [place(x, z) for x, z in pts[:-1]] + [place(0.0, pts[-1][1])]
        left = [place(-x, z) for x, z in reversed(pts[:-1])]
        rb, lb = place(pts[0][0], z_bottom), place(-pts[0][0], z_bottom)
        edges = [Edge.make_spline(right), Edge.make_spline([right[-1], *left])]
    first, last = edges[0].start_point(), edges[-1].end_point()
    if (first - rb).length > 1e-6:
        edges = [Edge.make_line(rb, first), *edges]
    if (last - lb).length > 1e-6:
        edges = [*edges, Edge.make_line(last, lb)]
    return Wire([*edges, Edge.make_line(lb, rb)])


def stations(y0: float, y1: float, n: int = 22) -> list:
    return [y0 + (y1 - y0) * (1 - cos(pi * k / (n - 1))) / 2 for k in range(n)]


# --- the body shells ---------------------------------------------------------------------------------
def _ypoint(y):
    return lambda x, z: Vector(x, y, z)


def curve(points, y: float) -> float:
    """A smooth line through the points that never overshoots them: a monotone cubic."""
    ys, zs = [p[0] for p in points], [p[1] for p in points]
    y = min(max(y, ys[0]), ys[-1])
    d = [(b - a) / (q - p) for a, b, p, q in zip(zs, zs[1:], ys, ys[1:], strict=False)]
    m = [d[0], *(0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in pairwise(d)), d[-1]]
    i = next(k for k in range(len(d)) if y <= ys[k + 1])
    h = ys[i + 1] - ys[i]
    t = (y - ys[i]) / h
    rise = zs[i] * (1 + 2 * t) * (1 - t) ** 2 + zs[i + 1] * t * t * (3 - 2 * t)
    return rise + h * t * (1 - t) * (m[i] * (1 - t) - m[i + 1] * t)


TIP_WALL = 0.3  # mm more wall at the very tips of nose and tail


@dataclass(frozen=True)
class Body:
    """A shell over the plate's body, built upward from the rim."""

    name: str
    crest: tuple  # (y, z) points
    z_flat: float | None
    ceiling_cap: float
    bridge_half: float = 8.0

    def b(self, y: float, grow: float = 0.0) -> float:
        return GEO.half_width(y, P.GAP + P.T_SHELL + grow)

    def outer(self, y: float, grow: float = 0.0) -> list:
        return outer_profile(self.b(y, grow), curve(self.crest, y) + grow, self.z_flat)

    @property
    def y_range(self):
        ys = [p[1] for p in GEO.body_points()]
        g = P.GAP + P.T_SHELL - 0.05  # just inside the grown tips, as the hull below: the section still has width
        return min(ys) - g, max(ys) + g

    def solid(self, grow: float = 0.0) -> Part:
        y0, y1 = self.y_range
        secs = [
            facets(_ypoint(y), facet_corners(self.b(y, grow), curve(self.crest, y) + grow, self.z_flat), P.Z_MID)
            for y in stations(y0 - grow, y1 + grow, 30)
        ]
        return lofted(secs)

    def lining(self, y: float) -> list:
        """The outline that the cavity is inset from. Across the frame, at nose and tail, a section's own width runs far
        ahead of the wall's, so the inside follows the carbon's true offset; and where the crest falls steeply it is
        lowered, so that the wall keeps its thickness square to the skin."""
        b = max(GEO.half_width(y, P.GAP + 0.04), 0.6) + P.T_SHELL  # 0.04: not on the carbon room's own face
        slope = curve(self.crest, y + 0.5) - curve(self.crest, y - 0.5)
        crest = curve(self.crest, y) - P.T_SHELL * (hypot(1.0, slope) - 1)
        return outer_profile(b, crest, self.z_flat)

    def ceilings(self, ys) -> list:
        return [min(raw_ceiling(self.outer(y), P.T_SHELL, self.bridge_half), self.ceiling_cap) for y in ys]

    @lru_cache  # noqa: B019 - two module-level instances, built once each
    def cavity(self) -> Part:
        """Flat ceilings in terraces 2 mm apart: no ceiling slopes between a bridge and a 45 deg wall."""
        ys0 = [p[1] for p in GEO.body_points()]
        y0, y1 = min(ys0) - P.GAP + TIP_WALL, max(ys0) + P.GAP - TIP_WALL
        ys = stations(y0, y1, 40)
        raw = self.ceilings(ys)
        top = max(raw)
        levels = []
        z = top
        while z > P.Z_MID + 1.0:
            levels.append(z)
            z -= 2.0

        def level(r):  # never above the section's own limit, so every section ends in a flat ceiling
            return max((v for v in levels if v <= r + 1e-9), default=r)

        ceil = [level(r) for r in raw]
        # a step between terraces happens over RISER mm of length: add stations either side of it
        pts = []
        for i, y in enumerate(ys):
            pts.append((y, ceil[i]))
            if i + 1 < len(ys) and ceil[i + 1] != ceil[i]:
                # the higher terrace is only known to be safe at its own station: step right next to it
                if ceil[i] > ceil[i + 1]:
                    pts += [(y + 0.15, ceil[i]), (y + 0.45, ceil[i + 1])]
                else:
                    pts += [(ys[i + 1] - 0.45, ceil[i]), (ys[i + 1] - 0.15, ceil[i + 1])]
        pts.sort()
        secs = []
        for y, c in pts:
            prof = self.lining(y)
            c = min(c, raw_ceiling(prof, P.T_SHELL, self.bridge_half))
            secs.append(section(_ypoint(y), inner_profile(prof, P.T_SHELL, c), P.Z_MID - 1.0))
        return Solid.make_loft(secs, ruled=True)


def flat_half(y: float) -> float:
    """Half width of the top shell's flat top (at Z_FLAT) at y; 0 where the crest is lower."""
    prof = outer_profile(TOP.b(y), curve(TOP.crest, y))
    for (x0, z0), (x1, z1) in zip(prof, prof[1:], strict=False):
        if (z0 - P.Z_FLAT) * (z1 - P.Z_FLAT) <= 0 and z1 != z0:
            return x0 + (x1 - x0) * (P.Z_FLAT - z0) / (z1 - z0)
    return 0.0


TOP = Body("shell_top", tuple(P.CREST), P.Z_FLAT, P.Z_DECK - P.T_SHELL)


# --- the body shells, finished --------------------------------------------------------------------------
@lru_cache
def carbon_room() -> Part:
    """The upper skin and the standoffs, GAP all round: nothing printed on the body may enter it."""
    out = GEO.prism(offset(GEO.outline(), P.GAP, kind=Kind.ARC), P.Z_UPPER - P.GAP, P.Z_PLATE + P.GAP)
    for x, y in P.STANDOFFS:
        out = out + GEO.cyl(x, y, P.Z_PLATE, P.Z_DECK, P.STANDOFF_D + 2 * P.GAP)
    return out


VENTS = (-6.4, -3.2, 0.0, 3.2, 6.4)  # y of each vent slot beside the ESC, both flanks: on the flat between the roots
VENT_Z, VENT = 12.6, (3.4, 2.6)  # the middle's height; height, width


def vent(y: float, grow: float = 0.0, half: float = 40.0) -> Part:
    """A pair of vent slots, one through each flank."""
    h, w = VENT
    face = Plane.YZ * Pos(y, VENT_Z) * SlotCenterToCenter(h - w, w + 2 * grow, rotation=90)
    return extrude(face, amount=half, both=True)


def _crotches() -> list:
    """The shell comes off upward, so nothing of its rim may reach in under the skin. It would, in the four corners
    where the skin's edge runs from the body into an arm in a round: these cut it free there."""
    edge = offset(GEO.outline(), 0.1, kind=Kind.ARC)
    at = [(sx * x, y) for x, y in ((21.5, 43.5), (22.6, -44.5)) for sx in (1, -1)]
    return [GEO.prism(edge & GEO.disc(xy, 4.0), P.Z_MID - 1.0, P.Z_UPPER - P.GAP + 0.1) for xy in at]


@lru_cache
def shell_top() -> Part:
    """The body's upper shell, with the roots of the four arms' limbs grown out of its flanks."""
    from . import covers as K
    from . import gear as G

    deck = GEO.deck_outline()
    rebate = offset(deck, P.GAP, kind=Kind.ARC)
    window = offset(deck, -2.5, kind=Kind.ARC)  # the deck sits on the lip left between the two
    inside = GEO.prism(offset(GEO.body_face(), P.GAP + 0.6, kind=Kind.ARC), -10, 60)
    room = carbon_room()
    mouth, d = sma_axis()
    _y, _rake, bore, boss_d, proud = P.SMA
    with SkipClean():  # merging the patches again would undo what they are for
        hole = TOP.cavity() + [room & inside, GEO.prism(window, P.Z_MID, P.Z_DECK + 1.0)]
        hole = hole & GEO.box(-100, -150, P.Z_MID, 100, 150, P.Z_DECK)
        out = patched(TOP.solid()) - GEO.prism(rebate, P.Z_DECK, 60)
        out = hollowed(out, hole, (P.Z_MID, P.Z_DECK))
        out = out - [room - inside, *K.four(K.passage())]
        for piece in K.four(K.root(upper=True))[::3]:  # the two on the right; the body is the same on the left
            piece = trimmed(
                piece, [TOP.solid(-P.T_SHELL / 2), room]
            )  # it ends inside the wall: no two faces share a place
            out = joined(joined(out, piece), piece.mirror(Plane.YZ))
        out = out - _crotches()
        out = out - G.eye()  # the camera's side screws go in before the shell: no holes on the nose
        # the VTX's SMA bulkhead: a boss proud of the tail, and its bore
        out = out + (along(mouth, d, -4.0, proud, boss_d) - TOP.cavity())
        small = [along(mouth, d, -12.0, proud + 1.0, bore)]
        small += [vent(y) for y in VENTS]
        small += [along(p0, dv, -8.0, 8.0, P.RX_TUBES[2]) for p0, dv in rx_tube_axes()]
        small += [GEO.cyl(x, y, 12.0, 60.0, P.GRILLE[3]) for x, y in grille_holes()]  # over the VTX's fan
        small += [usb_prism(sx, 0.0, -8.0, 8.0) for sx in (1, -1)]
        out = out - small
    return Part(Compound(out.solids()).wrapped)


# --- the USB windows -----------------------------------------------------------------------------------
def usb_plane(sx: int) -> Plane:
    """On the shell's flank at the USB window's middle, looking straight out of it; x runs along the frame."""
    zc = P.USB[2]
    prof = [(x, z) for x, z in TOP.outer(0.0) if abs(z - zc) < P.USB[1] / 2]
    (x0, z0), (x1, z1) = prof[0], prof[-1]
    n = hypot(x1 - x0, z1 - z0)
    x = x0 + (x1 - x0) * (zc - z0) / (z1 - z0)
    return Plane(origin=(sx * x, 0, zc), x_dir=(0, sx, 0), z_dir=(sx * (z1 - z0) / n, 0, (x0 - x1) / n))


def usb_prism(sx: int, grow: float, s0: float, s1: float) -> Part:
    """The window's stadium, grow bigger all round, from s0 to s1 along its axis (0 is the flank's outside)."""
    length, h, _z = P.USB
    plane = usb_plane(sx)
    face = SlotCenterToCenter(length - h, h + 2 * grow)
    return extrude(plane.offset(s0) * face, amount=s1 - s0)


@lru_cache
def usb_plug(sx: int) -> Part:
    """A TPU cap for a USB window: a flange outside, a tongue through the wall and a bead at each end behind it."""
    plane, half = usb_plane(sx), P.USB[0] / 2
    flange = usb_prism(sx, 1.5, -2.0, 1.4) - TOP.solid(0.05)
    tongue = usb_prism(sx, -0.15, -P.T_SHELL - 1.4, 0.6)
    beads = extrude(plane.offset(-P.T_SHELL - 1.4) * GEO.rect(-half - 0.5, -1.6, half + 0.5, 1.6), amount=1.1)
    return flange + tongue + beads


def along(p0, d, s0: float, s1: float, dia: float) -> Part:
    """A cylinder of diameter dia on the line p0 + s d, from s0 to s1."""
    o = tuple(p0[i] + s0 * d[i] for i in range(3))
    return extrude(Plane(origin=o, z_dir=d) * Circle(dia / 2), amount=s1 - s0)


def surface_z(y: float, x: float) -> float:
    """Height of the top shell's outside at (x, y), before it is cut flat."""
    prof = TOP.outer(y)
    for (x0, z0), (x1, z1) in zip(prof, prof[1:], strict=False):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return prof[-1][1]


def sma_axis():
    y, rake, *_ = P.SMA
    r = radians(rake)
    return (0.0, y, surface_z(y, 0.0)), (0.0, -cos(r), sin(r))


def rx_tube_axes() -> list:
    (x, y), (dx, dy, dz), _bore = P.RX_TUBES
    n = (dx * dx + dy * dy + dz * dz) ** 0.5
    out = []
    for sx in (1, -1):
        out.append(((sx * x, y, surface_z(y, x)), (sx * dx / n, dy / n, dz / n)))
    return out


def grille_holes() -> list:
    y0, y1, w, _d, pitch = P.GRILLE
    out, row, y = [], 0, y0
    while y <= y1 + 1e-9:
        x = -w + (pitch / 2 if row % 2 else 0.0)
        while x <= w + 1e-9:
            out.append((x, y))
            x += pitch
        y += pitch * 0.866
        row += 1
    return out
