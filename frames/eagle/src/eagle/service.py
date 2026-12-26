"""Can a job really be done on the finished aircraft, and what does it cost? Every task (a USB plug, a motor, an
arm, the stack) is declared as steps: these screws out, these parts off along this path. The engine carries the
steps out on the solids and proves each of them: the key and the socket reach every screw in the state the
aircraft is in by then, nothing still holds a part that leaves, and it leaves without touching anything. Then
it counts: screws, loose nuts, plugs, solder joints, pieces, tools.

It also casts the FPV camera's view through the finished aircraft (check_fov).

And it looks at the outside from all round for openings that nobody declared (leaks).

This module knows nothing about one frame: it is the same file on every Armor Line frame. The tasks themselves
are declared next to the screws: an arm's in arm_module.py, the body's in aircraft.py."""

from dataclasses import dataclass, field, replace
from math import ceil, cos, dist, radians, sin, tan

import numpy as np
from build123d import Axis

from .hardware import KEYS, SIZES, body, driver, keep, nut_faces, nut_hex, nut_socket, overlap, stopped

Row = tuple[str, bool, str]
TOUCH = 0.05  # mm3 of overlap that counts as running into something
PITCH = 2.0  # mm between the positions tried along a path: walls over 1 mm cannot step over each other
SCREW = "screw:"  # a fitted screw's name in the engine's world


@dataclass(frozen=True)
class Move:
    """Where a part is on its way out: turned `turn` degrees about an axis (a point and a direction) of the
    fitted position, then shifted."""

    shift: tuple = (0.0, 0.0, 0.0)
    turn: float = 0.0
    about: tuple = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))


@dataclass(frozen=True)
class Step:
    """One thing the owner does. A name means the part called exactly that, or else all that start with it."""

    what: str
    undo: tuple = ()  # screws taken out (or loosened: it costs the same)
    off: tuple = ()  # parts that leave as one body, with every screw that joins only them
    path: tuple = ()  # the way out: Move, or a plain (x, y, z) shift from the fitted position, one after another
    snaps: tuple = ()  # (name prefix, mm): what the body may rub against, and over how many mm from the start
    unplug: int = 0  # connectors pulled
    solder: int = 0  # joints unsoldered
    clear: tuple = ()  # (name, solid): room that must be free once the step is done: a plug, fingers


@dataclass(frozen=True)
class Task:
    name: str
    title: str
    steps: tuple
    limit: int | None = None  # the most screws it may take; None reports without judging
    note: str = ""


@dataclass
class Result:
    task: Task
    screws: list = field(default_factory=list)
    loose_nuts: int = 0
    plugs: int = 0
    solder: int = 0
    pieces: list = field(default_factory=list)
    tools: set = field(default_factory=set)
    problems: list = field(default_factory=list)  # (step, kind, text), kind one of KINDS

    @property
    def count(self) -> int:
        return len(self.screws)

    @property
    def ok(self) -> bool:
        return not self.problems and (self.task.limit is None or self.count <= self.task.limit)

    def summary(self) -> str:
        out = [f"{self.count} screws"]
        for n, what in ((self.loose_nuts, "loose nuts"), (self.plugs, "plugs"), (self.solder, "solder joints")):
            if n:
                out.append(f"{n} {what}")
        return ", ".join([*out, f"{len(self.pieces)} pieces off", f"{len(self.tools)} tools"])


KINDS = ("declared", "driver", "nut", "held", "path", "room")


def _named(patterns, names) -> set:
    """The names a declaration means: the exact name if there is one, otherwise every name that starts with it."""
    out = set()
    for p in patterns:
        out |= {p} if p in names else {n for n in names if n.startswith(p)}
    return out


def _positions(path, corners=()) -> list[tuple[float, Move]]:
    """The path filled in every PITCH mm, with the distance travelled so far. `corners` are points of the moving
    body: a turn counts as the arc of the one furthest from its axis."""
    way = [m if isinstance(m, Move) else Move(shift=tuple(m)) for m in path]
    here = Move(about=way[0].about) if way else Move()
    out, gone = [], 0.0
    for m in way:
        (px, py, pz), (dx, dy, dz) = m.about
        arm = max(
            (float(np.linalg.norm(np.cross((x - px, y - py, z - pz), (dx, dy, dz)))) for x, y, z in corners),
            default=0.0,
        )
        way_mm = dist(here.shift, m.shift) + radians(abs(m.turn - here.turn)) * arm
        n = max(1, ceil(way_mm / PITCH - 1e-9))
        for i in range(1, n + 1):
            f = i / n
            shift = tuple(a + (b - a) * f for a, b in zip(here.shift, m.shift, strict=True))
            at = Move(shift, here.turn + (m.turn - here.turn) * f, m.about)
            out.append((gone + way_mm * f, at))
        gone += way_mm
        here = m
    return out


def _moved(part, m: Move):
    out = part.rotate(Axis(*m.about), m.turn) if m.turn else part
    return out.translate(m.shift)


def _triangles(part, tol: float = 0.05, angular: float = 0.2) -> np.ndarray:
    """A solid's surface, worked out once: nobody may write into it."""

    def cut() -> np.ndarray:
        v, t = part.tessellate(tol, angular)
        return np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t, dtype=int)]

    return keep(part, ("triangles", tol, angular), cut)


def _apart(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """For pairs of triangles (n x 3 x 3 each): does a plane keep the two apart? Touching counts as apart."""
    ea, eb = np.roll(a, -1, axis=1) - a, np.roll(b, -1, axis=1) - b
    axes = [np.cross(ea[:, 0], ea[:, 1]), np.cross(eb[:, 0], eb[:, 1])]
    axes += [np.cross(ea[:, i], eb[:, j]) for i in range(3) for j in range(3)]
    axes += [np.cross(axes[k], e[:, i]) for k, e in ((0, ea), (1, eb)) for i in range(3)]  # for flat pairs
    out = np.zeros(len(a), bool)
    for x in axes:
        size = np.linalg.norm(x, axis=1)
        x = x / np.where(size > 1e-9, size, 1.0)[:, None]
        pa, pb = np.einsum("nij,nj->ni", a, x), np.einsum("nij,nj->ni", b, x)
        out |= (size > 1e-9) & ((pa.max(1) <= pb.min(1) + 1e-5) | (pb.max(1) <= pa.min(1) + 1e-5))
    return out


class Skin:
    """A solid's surface as triangles: a quick answer to whether two parts can overlap at all, so that the exact
    intersection is only computed where they do. Curved faces are followed to 0.05 mm."""

    def __init__(self, tris: np.ndarray, seeds: np.ndarray):
        self.tris, self.seeds = tris, seeds  # seeds: one point of every separate solid
        self.lo, self.hi = tris.min(axis=1), tris.max(axis=1)
        self.min, self.max = self.lo.min(axis=0), self.hi.max(axis=0)

    @classmethod
    def of(cls, part) -> "Skin":
        def cut() -> Skin:
            solids = [_triangles(s) for s in part.solids()]
            return cls(np.concatenate(solids), np.array([t[0].mean(axis=0) for t in solids]))

        return keep(part, "skin", cut)

    def corners(self) -> list:
        return [
            (x, y, z)
            for x in (self.min[0], self.max[0])
            for y in (self.min[1], self.max[1])
            for z in (self.min[2], self.max[2])
        ]

    def moved(self, m: Move) -> "Skin":
        def go(p):
            if m.turn:
                o, k = np.array(m.about[0], float), np.array(m.about[1], float)
                k, a, r = k / np.linalg.norm(k), radians(m.turn), p - o
                p = o + r * cos(a) + np.cross(k, r) * sin(a) + (r @ k)[..., None] * k * (1 - cos(a))
            return p + np.array(m.shift, float)

        return Skin(go(self.tris), go(self.seeds))

    def holds(self, points: np.ndarray) -> bool:
        """Is one of these points inside this closed skin?"""
        points = points[np.all((points > self.min) & (points < self.max), axis=1)]
        d = np.array([0.5377, 0.2718, 0.7981])  # no plane or edge of a part runs this way
        return any(self._crossings(p, d) % 2 for p in points)

    def _crossings(self, p, d) -> int:
        a, e1, e2 = self.tris[:, 0], self.tris[:, 1] - self.tris[:, 0], self.tris[:, 2] - self.tris[:, 0]
        h, s = np.cross(d, e2), p - a
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-12
        inv, q = 1.0 / np.where(ok, det, 1.0), np.cross(s, e1)
        u, v, t = (s * h).sum(1) * inv, (q @ d) * inv, (e2 * q).sum(1) * inv
        return int((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)).sum())

    def meets(self, other: "Skin") -> bool:
        """Do the two surfaces cross, or does one part lie inside the other?"""
        if np.any(self.min >= other.max) or np.any(other.min >= self.max):
            return False
        lo, hi = np.maximum(self.min, other.min), np.minimum(self.max, other.max)
        a = np.nonzero(np.all((self.lo <= hi) & (self.hi >= lo), axis=1))[0]
        b = np.nonzero(np.all((other.lo <= hi) & (other.hi >= lo), axis=1))[0]
        for i in range(0, len(a), 512):
            k = a[i : i + 512]
            near = np.all((self.lo[k][:, None] < other.hi[b]) & (self.hi[k][:, None] > other.lo[b]), axis=2)
            x, y = np.nonzero(near)
            for n in range(0, len(x), 50_000):
                if not _apart(self.tris[k[x[n : n + 50_000]]], other.tris[b[y[n : n + 50_000]]]).all():
                    return True
        return self.holds(other.seeds) or other.holds(self.seeds)


class Bench:
    """The assembled aircraft, taken apart task by task. Steps that several tasks share are proven once. `aside`
    names what a hand swings out of the way (a stopped prop's blades): it can be taken off but blocks nothing."""

    def __init__(self, world: dict, screws, bonds=(), aside=("prop_",)):
        self.screws = {s.name: s for s in screws if not s.alt}
        self.world = {**world, **{SCREW + n: body(s) for n, s in self.screws.items()}}
        self.bonds = tuple(bonds)
        self.aside = _named(aside, set(self.world))
        self._proven: dict[Step, list] = {}
        self._skins: dict[str, Skin] = {}

    def run(self, task: Task) -> Result:
        res = Result(task)
        left, fitted = set(self.world), set(self.screws)
        for step in task.steps:
            out, nuts, gone, problems = self._proof(step, left, fitted)
            res.screws += out
            res.loose_nuts += nuts
            res.plugs += step.unplug
            res.solder += step.solder
            res.pieces += [n for n in gone if not n.startswith(SCREW)]
            for n in out:
                s = self.screws[n]
                res.tools.add(KEYS[s.size, s.head])
            if nuts:
                sizes = {self.screws[n].size for n in out if nut_faces(self.screws[n])}
                res.tools |= {f"{SIZES[z].nut[0]:g} mm socket" for z in sizes}
            res.problems += [(step.what, kind, text) for kind, text in problems]
            left -= set(gone) | {SCREW + n for n in out}
            fitted -= set(out)
            for name, solid in step.clear:
                hits = self._hits(solid, left)
                if hits:
                    res.problems.append((step.what, "room", f"no room for {name}: {hits}"))
        return res

    def _skin(self, name: str) -> Skin:
        if name not in self._skins:
            self._skins[name] = Skin.of(self.world[name])
        return self._skins[name]

    def _hits(self, solid, names) -> dict:
        return {n: round(v, 1) for n in sorted(names - self.aside) if (v := overlap(solid, self.world[n])) > TOUCH}

    def _proof(self, step: Step, left: set, fitted: set) -> tuple:
        known = self._proven.setdefault(replace(step, clear=()), [])
        for before, result in known:
            out, _nuts, gone, problems = result
            if before == left:
                return result
            # what worked with more in the way works now, unless a part that held a nut has gone since
            leaving = {*gone, *(SCREW + n for n in out)}
            if not problems and leaving <= left <= before and not any(nut_faces(self.screws[n]) for n in out):
                return result
        known.append((frozenset(left), self._prove(step, left, fitted)))
        return known[-1][1]

    def _prove(self, step: Step, left: set, fitted: set) -> tuple:
        problems: list[tuple[str, str]] = []
        out = sorted(_named(step.undo, fitted))
        for u in step.undo:
            if not _named((u,), fitted):
                problems.append(("declared", f"no fitted screw is called {u}"))
        nuts = 0
        for n in out:
            s = self.screws[n]
            there = left - {SCREW + n}
            if hits := self._hits(driver(s), there):
                problems.append(("driver", f"{n}: the key is blocked by {hits}"))
            others = {k: self.world[k] for k in there}
            for face in nut_faces(s):
                if stopped(nut_hex(s, face), s.at, s.axis, others):
                    continue
                nuts += 1
                if hits := self._hits(nut_socket(s, face), there):
                    problems.append(("nut", f"{n}: the nut can turn and a socket is blocked by {hits}"))

        parts = {n for n in left if not n.startswith(SCREW)}
        group = _named(step.off, parts)
        for o in step.off:
            if not _named((o,), parts):
                problems.append(("declared", f"no part is called {o}"))
        still = fitted - set(out)
        along = {n for n in still if set(self.screws[n].members) <= group}
        for n in sorted(still - along):
            if set(self.screws[n].members) & group:
                problems.append(("held", f"{n} still holds {', '.join(sorted(set(self.screws[n].members) & group))}"))
        for b in self.bonds:
            if (b.part in group) != (b.to in group) and {b.part, b.to} <= left:
                problems.append(("held", f"{b.part} is glued to {b.to}"))
        if group and not step.path:
            problems.append(("declared", f"no way out is given for {', '.join(sorted(group))}"))
        gone = group | {SCREW + n for n in along}
        rest = left - gone - {SCREW + n for n in out}
        skins = {n: self._skin(n) for n in gone}
        corners = [c for s in skins.values() for c in s.corners()]
        blocked: dict = {}
        for gone_mm, at in _positions(step.path, corners):
            free = _named([p for p, mm in step.snaps if gone_mm <= mm], rest) | self.aside
            for n in sorted(gone):
                skin = skins[n].moved(at)
                near = [w for w in sorted(rest - free) if (n, w) not in blocked and skin.meets(self._skin(w))]
                solid = _moved(self.world[n], at) if near else None
                for w in near:
                    if (v := overlap(solid, self.world[w])) > TOUCH:
                        blocked[n, w] = (round(gone_mm, 1), round(v, 1))
        for (n, w), (mm, v) in blocked.items():
            problems.append(("path", f"{n} runs into {w} after {mm:g} mm ({v:g} mm3)"))
        return tuple(out), nuts, tuple(sorted(gone)), tuple(problems)


def rows(results: list[Result]) -> list[Row]:
    """One line a task: passes when every step is proven and the screw count is within its limit."""
    out = []
    for r in results:
        limit = "" if r.task.limit is None else f" (limit {r.task.limit})"
        detail = r.summary() + limit
        if r.problems:
            detail += "; " + "; ".join(f"{step}: {text}" for step, _kind, text in r.problems)
        out.append((r.task.title, r.ok, detail))
    return out


def table(results: list[Result]) -> list[dict]:
    """The same for the manifest and the README."""
    return [
        {
            "task": r.task.name,
            "title": r.task.title,
            "screws": r.count,
            "loose_nuts": r.loose_nuts,
            "plugs": r.plugs,
            "solder_joints": r.solder,
            "pieces": len(r.pieces),
            "tools": sorted(r.tools),
            "steps": [s.what for s in r.task.steps],
            "note": r.task.note,
        }
        for r in results
    ]


# ---- the FPV camera's view ---------------------------------------------------------------------------------


FOV = (110.0, 85.0)  # degrees across and up: a 2.1 mm class lens, assumed rectilinear
FOV_RAYS = (31, 23)
FOV_TILTS = (20.0, 30.0, 45.0)


def cast(tris: np.ndarray, origin: np.ndarray, rays: np.ndarray, near: float = 0.1) -> np.ndarray:
    """Which rays from `origin` meet a triangle further than `near` mm away."""
    out = np.zeros(len(rays), bool)
    if not len(tris):
        return out
    a, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    s = origin - a
    q = np.cross(s, e1)
    t0 = (e2 * q).sum(1)
    for i, d in enumerate(rays):
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-9
        inv = 1.0 / np.where(ok, det, 1.0)
        u, v = (s * h).sum(1) * inv, (q @ d) * inv
        out[i] = bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t0 * inv > near)).any())
    return out


# ---- openings in the skin ------------------------------------------------------------------------------------------
LOOK = [(0, 0, 1), (1, 0, 0), (0, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (1, -1, 1)]  # from the right: it is symmetric
LOOK += [(0, -1, 0), (0, -1, 1)]  # and from behind
LOOK_UNDER = (0, -1, -1)  # from behind and below
LOOK_PIXEL = 0.2
LOOK_DEEP = 1.0  # mm behind the outside before a pixel counts as an opening


def depth_map(tris: np.ndarray, d, frame: tuple) -> np.ndarray:
    """How far each pixel's first surface lies towards an eye that looks from `d`: -inf where there is none. `frame` is
    (x0, y0, columns, rows) in the picture's own plane."""
    d = np.array(d, float) / np.linalg.norm(d)
    x = np.cross((0.0, 1.0, 0.0) if abs(d[2]) > 0.9 else (0.0, 0.0, 1.0), d)
    x = x / np.linalg.norm(x)
    p = tris @ np.stack([x, np.cross(d, x), d], axis=1)
    x0, y0, cols, rows = frame
    out = np.full((rows, cols), -np.inf)
    q = (p[:, :, :2] - (x0, y0)) / LOOK_PIXEL
    lo, hi = np.ceil(q.min(axis=1)).astype(int), np.floor(q.max(axis=1)).astype(int)
    lo, hi = np.maximum(lo, 0), np.minimum(hi, (cols - 1, rows - 1))
    a, b, c = q[:, 0], q[:, 1], q[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    for i in np.nonzero(np.all(hi >= lo, axis=1) & (np.abs(area) > 1e-9))[0]:
        u, v = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1), np.arange(lo[i, 1], hi[i, 1] + 1))
        w1 = ((u - a[i, 0]) * (c[i, 1] - a[i, 1]) - (v - a[i, 1]) * (c[i, 0] - a[i, 0])) / area[i]
        w2 = ((b[i, 0] - a[i, 0]) * (v - a[i, 1]) - (b[i, 1] - a[i, 1]) * (u - a[i, 0])) / area[i]
        inside = (w1 >= -1e-9) & (w2 >= -1e-9) & (w1 + w2 <= 1 + 1e-9)
        deep = p[i, 0, 2] + w1 * (p[i, 1, 2] - p[i, 0, 2]) + w2 * (p[i, 2, 2] - p[i, 0, 2])
        part = out[lo[i, 1] : hi[i, 1] + 1, lo[i, 0] : hi[i, 0] + 1]
        part[inside] = np.maximum(part[inside], deep[inside])
    return out


def leaks(skin: list, closed: list, openings: list, looks=LOOK) -> dict:
    """Where one can look into a skin through anything but its declared openings. `skin` is every part that closes it,
    `closed` the outside it should have as full blocks, `openings` the solids that were cut out of it on purpose:
    {direction: (mm2, (x, y, z) of the largest place)}. An opening counts once a pixel in it has only opening round it:
    0.4 mm wide or more."""
    from scipy import ndimage as nd

    own, block = (np.concatenate([_triangles(p) for p in parts]) for parts in (skin, closed))
    holes = [_triangles(p) for p in openings]
    out = {}
    for d in looks:
        n = np.array(d, float) / np.linalg.norm(d)
        x = np.cross((0.0, 1.0, 0.0) if abs(n[2]) > 0.9 else (0.0, 0.0, 1.0), n)
        x = x / np.linalg.norm(x)
        y = np.cross(n, x)
        flat = block.reshape(-1, 3) @ np.stack([x, y], axis=1)
        x0, y0 = flat.min(axis=0) - 1.0
        frame = (x0, y0, *(np.ceil((flat.max(axis=0) + 1.0 - (x0, y0)) / LOOK_PIXEL).astype(int)))
        want = depth_map(block, n, frame)
        declared = np.zeros(want.shape, bool)
        for h in holes:
            near, far = depth_map(h, n, frame), -depth_map(h - 2 * (h @ n)[..., None] * n, n, frame)
            declared |= (near > want - 0.05) & (far < want + 0.05)  # it goes through the outside here, not past it
        open_ = np.isfinite(want) & ~nd.binary_dilation(declared, iterations=2)
        open_ &= depth_map(own, n, frame) < want - LOOK_DEEP
        open_ = nd.binary_opening(open_, np.ones((2, 2)))
        if open_.any():
            patches, k = nd.label(open_)
            sizes = nd.sum(open_, patches, range(1, k + 1))
            r, c = np.argwhere(patches == 1 + int(np.argmax(sizes))).mean(axis=0).round().astype(int)
            at = (x0 + c * LOOK_PIXEL) * x + (y0 + r * LOOK_PIXEL) * y + want[r, c] * n
            out[tuple(d)] = (round(float(sizes.sum()) * LOOK_PIXEL**2, 1), tuple(round(float(v), 1) for v in at))
    return out


def check_fov(solids: dict, pivot, reach: float, tilts=FOV_TILTS, view=FOV, rays=FOV_RAYS) -> dict:
    """Share of the picture that parts of the aircraft hide, for each tilt: {tilt: {"blocked": %, "centre": is
    the lens axis blocked, "by": {part: %}}}. The lens' pupil is `reach` mm ahead of the tilt `pivot`; `solids`
    is everything but the camera itself and the spinning props."""
    tris = {n: _triangles(p) for n, p in solids.items()}
    half = [tan(radians(a / 2)) for a in view]
    xs, ys = (np.linspace(-1.0, 1.0, n) for n in rays)
    out = {}
    for tilt in tilts:
        a = radians(tilt)
        ahead, up, side = np.array((0.0, cos(a), sin(a))), np.array((0.0, -sin(a), cos(a))), np.array((1.0, 0.0, 0.0))
        eye = np.array(pivot, float) + reach * ahead
        d = np.array([ahead + x * half[0] * side + y * half[1] * up for x in xs for y in ys])
        d = np.vstack([d, ahead]) / np.linalg.norm(np.vstack([d, ahead]), axis=1)[:, None]
        # only triangles that are not wholly outside one side of the view can be met
        walls = [ahead] + [half[0] * ahead + s * side for s in (1, -1)] + [half[1] * ahead + s * up for s in (1, -1)]
        by, seen = {}, np.zeros(len(d), bool)
        for n, t in tris.items():
            keep = np.all([((t - eye) @ w).max(axis=1) > 0 for w in walls], axis=0)
            hit = cast(t[keep], eye, d)
            seen |= hit
            if hit[:-1].any():
                by[n] = round(100.0 * float(hit[:-1].mean()), 1)
        out[tilt] = {"blocked": round(100.0 * float(seen[:-1].mean()), 1), "centre": bool(seen[-1]), "by": by}
    return out


def fov_rows(view: dict, limit: float | None = None) -> list[Row]:
    """`limit` is the largest share that may be hidden, in percent; None reports without judging."""
    out = []
    for tilt, r in view.items():
        ok = limit is None or (r["blocked"] <= limit and not r["centre"])
        by = ", ".join(f"{n} {v:g}%" for n, v in r["by"].items()) or "nothing"
        axis = ", and the lens axis is blocked" if r["centre"] else ""
        out.append((f"FPV view at {tilt:g} deg", ok, f"{r['blocked']:g}% hidden by {by}{axis}"))
    return out
