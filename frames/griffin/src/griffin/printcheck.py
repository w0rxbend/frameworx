"""Can it be printed? Every design lies on the bed as it is exported, and is judged on its triangles: the first layer,
flat ceilings, steep overhangs, thin walls, and then layer by layer. Shared: it knows no frame."""

import copy
from dataclasses import dataclass, field

import numpy as np
from build123d import Location, Part, Rot

Row = tuple[str, bool, str]
BED = 220.0  # mm, the side of the bed
BED_MIN = 60.0  # mm2 of first layer
THIN, THIN_SHARE = 0.9, 0.06  # mm, and the share of the surface that may have less behind it: tips and edges


def lay_on_bed(solid: Part, turn: Location) -> Part:
    """The part turned to its print face and put on the middle of the bed."""
    out = turn * solid
    bb = out.bounding_box()
    return out.translate((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z))


@dataclass(frozen=True)
class Print:
    """One design: how it lies on the bed, and what its shape may ask of the printer without supports."""

    name: str
    solid: Part  # as it is drawn
    material: str
    qty: int
    bridges: float  # mm2 of flat ceiling it may have
    overhang: float  # mm2 steeper than 50 degrees
    note: str  # how it lies
    turn: Location = field(default_factory=Rot)  # from the drawing to the bed

    @property
    def part(self) -> Part:
        """As it lies on the bed: what is checked is what is exported."""
        return lay_on_bed(self.solid, self.turn)


def mesh(part, tol: float = 0.08, angular: float = 0.3):
    v, t = copy.deepcopy(part).tessellate(tol, angular)
    return np.array([(p.X, p.Y, p.Z) for p in v]), np.array(t, dtype=int)


def _normals(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    a = np.linalg.norm(n, axis=1)
    ok = a > 1e-12
    n[ok] /= a[ok][:, None]
    return n, a / 2


def down_faces(part, limit_deg: float = 50.0) -> tuple[float, float]:
    """(bridge area, overhang area) in mm2."""
    v, t = mesh(part)
    n, area = _normals(v, t)
    lifted = v[t][:, :, 2].min(axis=1) > 0.3
    flat = (n[:, 2] < -0.985) & lifted
    steep = (n[:, 2] < -np.sin(np.radians(limit_deg))) & ~flat & lifted
    return float(area[flat].sum()), float(area[steep].sum())


def thinnest(part, wall: float, samples: int = 2000, seed: int = 3) -> float:
    """Share of surface with less than `wall` of material behind it (AABB-pruned Möller-Trumbore). The points are
    spread evenly over the area, so that a small or simple part gives the same answer however it is meshed."""
    v, t = mesh(part, 0.06, 0.12)
    n, area = _normals(v, t)
    keep = area > 1e-6
    t, n, area = t[keep], n[keep], area[keep]
    rng = np.random.default_rng(seed)
    pick = np.searchsorted(np.cumsum(area) / area.sum(), (np.arange(samples) + rng.random(samples)) / samples)
    pick = np.minimum(pick, len(t) - 1)
    w = rng.dirichlet((2, 2, 2), size=len(pick))
    o = (v[t[pick, 0]] * w[:, :1] + v[t[pick, 1]] * w[:, 1:2] + v[t[pick, 2]] * w[:, 2:]) - n[pick] * 1e-4
    d = -n[pick]
    a, e1, e2 = v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]
    # triangle AABBs for fast ray filtering
    tris = v[t]
    tmin_box = tris.min(axis=1)
    tmax_box = tris.max(axis=1)
    best = np.full(len(pick), np.inf)
    for i in range(0, len(pick), 32):
        oo = o[i : i + 32]
        dd = d[i : i + 32]
        # prune triangles outside a generous slab along ray batch bounding box
        rmin = np.minimum(oo, oo + dd * (wall * 2.5)).min(axis=0) - 0.5
        rmax = np.maximum(oo, oo + dd * (wall * 2.5)).max(axis=0) + 0.5
        cand = np.all((tmax_box >= rmin) & (tmin_box <= rmax), axis=1)
        if not np.any(cand):
            continue
        aa, ee1, ee2 = a[cand][None], e1[cand][None], e2[cand][None]
        p = np.cross(dd[:, None], ee2)
        det = (ee1 * p).sum(-1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = oo[:, None] - aa
        uu = (s * p).sum(-1) * inv
        q = np.cross(s, ee1)
        vv = (dd[:, None] * q).sum(-1) * inv
        tt = (ee2 * q).sum(-1) * inv
        hit = ok & (uu >= -1e-9) & (vv >= -1e-9) & (uu + vv <= 1 + 1e-9) & (tt > 0.02)
        best[i : i + 32] = np.where(hit, tt, np.inf).min(axis=1)
    return float((best < wall).mean())  # a ray that met nothing near has more than `wall` before it


# ---- layer by layer ----------------------------------------------------------------------------------------------
LAYER = 0.2
PIXEL = 0.1
LIP_MAX = 1.1  # mm a layer may reach past the one below without being held at both ends
SLOPE = 0.2  # mm a layer steps forward on a 45 degree slope
FLOAT_MAX = 1.0  # mm2 that may start in mid-air or hang from one side: less than one dab of a 0.4 mm nozzle
BRIDGE_MAX = {"PETG/ASA": 12.0, "TPU 95A": 8.0}  # mm between two supports


def slices(part, layer: float = LAYER, pixel: float = PIXEL):
    """The layers of a part that lies on the bed, bottom up: (height of the layer's middle, picture)."""
    v, t = mesh(part, 0.02, 0.15)
    tris = v[t]
    low, high = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
    x0, y0 = low[0] - 5 * pixel, low[1] - 5 * pixel
    cols, rows = (int((high[i] - low[i]) / pixel) + 11 for i in (0, 1))
    z0, z1 = tris[:, :, 2].min(axis=1), tris[:, :, 2].max(axis=1)
    for k in range(int((high[2] - low[2]) / layer + 0.5)):
        z = low[2] + (k + 0.5) * layer + 1.7e-5  # never exactly in a vertex or a flat face
        tri = tris[(z0 < z) & (z1 > z)]
        above = tri[:, :, 2] > z
        ends = []
        for i in range(3):  # each edge that crosses the plane
            a, b = tri[:, i], tri[:, (i + 1) % 3]
            cut = above[:, i] != above[:, (i + 1) % 3]
            f = np.where(cut, (z - a[:, 2]) / np.where(cut, b[:, 2] - a[:, 2], 1.0), 0.0)[:, None]
            ends.append((cut, a[:, :2] + f * (b[:, :2] - a[:, :2])))
        p, q = np.zeros((len(tri), 2)), np.zeros((len(tri), 2))
        taken = np.zeros(len(tri), bool)
        for cut, at in ends:
            p[cut & ~taken] = at[cut & ~taken]
            q[cut & taken] = at[cut & taken]
            taken |= cut
        p, q = ((s - (x0, y0)) / pixel - 0.5 for s in (p, q))
        lo, hi = np.minimum(p[:, 1], q[:, 1]), np.maximum(p[:, 1], q[:, 1])
        first, last = np.ceil(lo).astype(int), np.ceil(hi).astype(int)  # rows from `first` up to, not with, `last`
        n = last - first
        seg = np.repeat(np.arange(len(p)), n)
        row = first[seg] + np.arange(len(seg)) - np.repeat(np.cumsum(n) - n, n)
        x = p[seg, 0] + (row - p[seg, 1]) / (q[seg, 1] - p[seg, 1]) * (q[seg, 0] - p[seg, 0])
        col = np.ceil(x).astype(int)
        turns = np.bincount(row * cols + col, minlength=rows * cols).reshape(rows, cols)
        yield z - low[2], np.cumsum(turns, axis=1) % 2 == 1


def _bridge(at, now, below, limit: float) -> tuple[float, float]:
    """(share of the pixels `at` that hang between two supports, the longest such span in mm), in the one direction
    that suits the patch best. An end counts as held within SLOPE of the layer below: a bridge in a sloping wall steps
    forward as the wall itself does."""
    best = (-1.0, 0.0)
    reach = int((limit * 2.5) / PIXEL)
    steps = np.arange(1, reach + 1)
    for a in np.radians(np.arange(0.0, 180.0, 15.0)):
        held, span = np.ones(len(at), bool), np.zeros(len(at))
        for s in (1, -1):
            r = np.rint(at[:, :1] + s * steps * np.sin(a)).astype(int)
            c = np.rint(at[:, 1:] + s * steps * np.cos(a)).astype(int)
            inside = (r >= 0) & (c >= 0) & (r < now.shape[0]) & (c < now.shape[1])
            r, c = np.where(inside, r, 0), np.where(inside, c, 0)
            stop = ~inside | below[r, c] | ~now[r, c]  # the first pixel that is supported, or air
            i = stop.argmax(axis=1)
            k = np.arange(len(at))
            held &= stop[k, i] & inside[k, i] & below[r[k, i], c[k, i]]
            span += (i + 1) * PIXEL + SLOPE
        found = (float(held.mean()), float(span[held].max()) if held.any() else 0.0)
        if (round(found[0], 2), -found[1]) > (round(best[0], 2), -best[1]):
            best = found
    return best


def layers(part, material: str = "PETG/ASA") -> dict:
    """Print the part in thought, 0.2 mm at a time: {"floats": patches that start in mid-air, "bridges": the ones
    between two supports, "hanging": the ones held from one side only and longer than LIP_MAX}, each as (height,
    mm2, mm, (x, y)). A slope steeper than 45 degrees never shows up here: down_faces measures those."""
    from scipy import ndimage as nd

    limit, slope = BRIDGE_MAX[material], round(SLOPE / PIXEL)
    out = {"floats": [], "bridges": [], "hanging": []}
    below = None
    xy0 = part.bounding_box().min
    where = lambda p: tuple(round(float(o + (q - 5) * PIXEL), 1) for o, q in ((xy0.X, p[1]), (xy0.Y, p[0])))  # noqa: E731
    for z, now in slices(part):
        if below is not None:
            new = now & ~below
            far = new & ~nd.binary_dilation(below, iterations=3)
            if far.any():
                patches, _n = nd.label(now, np.ones((3, 3)))
                for i in np.unique(patches[far]):
                    p = patches == i
                    if not (p & below).any() and (area := float(p.sum()) * PIXEL**2) > FLOAT_MAX:
                        out["floats"].append((round(z, 1), round(area, 1), 0.0, where(np.argwhere(p).mean(axis=0))))
                far &= nd.distance_transform_edt(~below) * PIXEL > LIP_MAX + PIXEL
                patches, n = nd.label(new, np.ones((3, 3)))
                for i in np.unique(patches[far]):
                    at = np.argwhere(far & (patches == i))
                    area = len(at) * PIXEL**2
                    pick = at[:: max(1, len(at) // 300)]
                    share, span = _bridge(pick, now, nd.binary_dilation(below, iterations=slope), limit)
                    mid = where(at.mean(axis=0))
                    if (1.0 - share) * area > FLOAT_MAX:
                        out["hanging"].append((round(z, 1), round((1.0 - share) * area, 1), 0.0, mid))
                    elif share > 0:
                        out["bridges"].append((round(z, 1), round(area, 1), round(span, 1), mid))
        below = now
    return out


def layer_row(name: str, part, material: str) -> Row:
    """One line for the report: nothing starts in mid-air, nothing hangs, every bridge is short enough."""
    found = layers(part, material)
    limit = BRIDGE_MAX[material]
    longest = max((b[2] for b in found["bridges"]), default=0.0)
    ok = not found["floats"] and not found["hanging"] and longest <= limit
    text = f"longest bridge {longest:g} mm (limit {limit:g})"
    for kind, what in (("floats", "starts in mid-air"), ("hanging", "hangs from one side")):
        text += "".join(f"; {a:g} mm2 {what} at height {z:g}, {at}" for z, a, _s, at in found[kind])
    text += "".join(f"; {s:g} mm bridge at height {z:g}, {at}" for z, _a, s, at in found["bridges"] if s > limit)
    return f"{name}: every {LAYER:g} mm layer lies on the one below", ok, text


def print_row(p: Print) -> Row:
    """One line for the report: one solid that fits the bed, holds on to it, and needs no supports."""
    part = p.part
    size = part.bounding_box().size
    solids = len(part.solids())
    bed = sum(f.area for f in part.faces() if f.bounding_box().max.Z < 1e-4)
    flat, steep = down_faces(part)
    thin = thinnest(part, THIN)
    sound = solids == 1 and part.is_valid and max(size.X, size.Y) <= BED
    ok = sound and bed >= BED_MIN and flat <= p.bridges and steep <= p.overhang and thin <= THIN_SHARE
    text = f"{p.note}, {solids} solid(s), {size.X:.0f} x {size.Y:.0f} x {size.Z:.0f} mm, {bed:.0f} mm2 on the bed; "
    text += f"ceilings {flat:.0f} mm2 (limit {p.bridges:g}), steeper than 50 deg {steep:.0f} mm2 "
    text += f"(limit {p.overhang:g}), {100 * thin:.1f} % under {THIN:g} mm"
    return f"{p.name}: prints in one piece on a {BED:g} mm bed, without supports", ok, text


def rows(designs: list[Print]) -> list[Row]:
    out = []
    for p in designs:
        out += [print_row(p), layer_row(p.name, p.part, p.material)]
    return out
