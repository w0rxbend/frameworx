"""Screws, heat-set inserts, nuts and hex posts as solids, and the checks that a joint is real: the hole, the
thread, the seat under the head, room for the head, a straight path for the driver, enough thread, and a load
path from every printed part back to the carbon.

A second set of checks (check_joint, check_rattle, check_post, check_clashes) asks whether the joint stays a
joint: closed with no gap in the grip, no plastic between head and thread, a lock on every thread, a nut that
is keyed or can be reached with a socket, posts that cannot turn, and trapped parts that do not rattle.

This module knows nothing about one frame: it is the same file on every Armor Line frame. The joints
themselves (which screw goes where) are declared in fastening.py."""

import weakref
from collections import deque
from dataclasses import dataclass, field, replace
from functools import cached_property, lru_cache
from itertools import combinations
from math import acos, cos, degrees, pi, radians, sin
from statistics import median
from weakref import WeakKeyDictionary

import numpy as np
from build123d import Axis, Circle, Part, Plane, RegularPolygon, Solid, Vector, extrude
from OCP.Bnd import Bnd_Box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_OUT

try:  # the kernel's list of shapes: its name depends on the version
    from OCP.collections import List_TopoDS_Shape as Shapes
except ImportError:
    from OCP.TopTools import TopTools_ListOfShape as Shapes

EPS = 1e-3
CLOSE = 1e-4  # mm by which the boxes round two faces are widened before they are called apart
STEEL = 7.85e-3  # g/mm3
BRASS = 8.5e-3
ALUMINIUM = 2.7e-3
DRIVER_REACH = 45.0  # mm of straight, clear path behind a head for the key
SEAT = 0.6  # share of the ring under a head that must bear on the part
WALL = 0.85  # share of the ring round an insert, a pilot or a thread that must be material
FILL = 0.6  # share of the ring round the shank, head to thread, that the clamped parts must fill
CLOSED = 0.05  # mm of air allowed in a tightened grip
RATTLE = 0.15  # mm a trapped part may move before something stops it
THREAD_MIN = 4.5  # mm of thread in an insert or a post; a bought part's own thread (a motor, a camera) is exempt
KEY_TURN = 12.0  # degrees a nut or a post may turn before its pocket stops it
BALL_TILT = 25.0  # degrees a ball-end key may lean away from the screw's axis
RIGID = ("carbon", "aluminium", "steel", "brass")  # what may stand between a head and its thread: it does not creep


@dataclass(frozen=True)
class Size:
    d: float  # nominal thread
    clear: float  # clearance hole in a printed part (carbon holes are P.D_M3 / P.D_M2)
    heads: dict  # head name -> (diameter, height, driver diameter)
    insert: tuple | None  # heat-set insert: (bore in the print, length, wall round the bore)
    pilot: tuple | None  # self-tapping into a print: (pilot bore, wall round it, least engagement)
    nut: tuple  # nyloc nut: (across flats, height)
    washer: tuple  # (outside diameter, thickness)
    tapped: float  # least engagement in a tapped metal thread
    inserts: dict = field(default_factory=dict)  # longer heat-set inserts, by the name a Screw asks for
    socket: float = 0.0  # outside diameter of the socket that turns the nut
    post: tuple = ()  # female-female hex post: (across flats, tapping bore)


SIZES = {
    "M4": Size(  # only ever through carbon into a nyloc: no insert and no pilot
        d=4.0,
        clear=4.4,
        heads={"button": (7.6, 2.2, 3.5)},
        insert=None,
        pilot=None,
        nut=(7.0, 5.0),
        washer=(9.0, 0.8),
        tapped=4.0,
        socket=10.0,
    ),
    "M3": Size(
        d=3.0,
        clear=3.4,
        heads={"socket": (5.5, 3.0, 3.5), "button": (5.7, 1.65, 3.0)},
        insert=(4.0, 4.0, 1.5),  # M3 x 4 mm long, 4.6 mm knurl: 4.0 mm bore, 1.5 mm of wall round it
        pilot=(2.6, 1.5, 4.0),
        nut=(5.5, 4.0),
        washer=(7.0, 0.5),
        tapped=3.0,
        inserts={"5.7": (4.0, 5.7, 1.5)},  # M3 x 5.7 mm long, same knurl and bore as the short one
        socket=8.0,
        post=(5.5, 2.5),
    ),
    "M2": Size(
        d=2.0,
        clear=2.3,
        heads={"socket": (3.8, 2.0, 2.5), "pan": (4.0, 1.6, 3.0)},
        insert=(3.2, 3.0, 1.3),
        pilot=(1.8, 1.2, 3.0),
        nut=(4.0, 1.6),
        washer=(5.0, 0.3),
        tapped=2.0,
        socket=6.0,
    ),
}
THREADS = ("insert", "self_tap", "tapped", "nut", "device")
# what keeps a thread from backing out, and the kinds of thread it can be used on. Liquid threadlocker is not in
# the list on purpose: it cracks PETG and ASA under load.
LOCKS = {"nyloc": ("nut",), "patch": ("insert", "tapped", "device"), "own": ("device",)}
KEYS = {  # the tool for each head
    ("M4", "button"): "2.5 mm hex key",
    ("M3", "button"): "2.0 mm hex key",
    ("M3", "socket"): "2.5 mm hex key",
    ("M2", "socket"): "1.5 mm hex key",
    ("M2", "pan"): "M2 pan-head driver",
}
NUT_CORNERS = 1.1547  # across corners over across flats
GRADES = {"10.9": (900.0, 1000.0), "A2-70": (450.0, 700.0)}  # a screw's strength class: MPa at yield, and at the end


@dataclass(frozen=True)
class Screw:
    """One screw. `at` is the seat (where the underside of the head meets the first clamped part), `axis` the
    unit vector from the head into the thread, `grip` the distance from the seat to where the thread starts
    (the insert's mouth, the standoff's face, the nut, the pilot)."""

    name: str
    size: str
    head: str
    length: float
    at: tuple
    axis: tuple
    grip: float
    clamps: tuple  # names of the parts the shank passes through, in order from the head
    into: str  # the part that takes the thread, or "nut"
    thread: str  # one of THREADS
    span: float = 0.0  # part of the grip that crosses open air on purpose (a pin under an arm)
    covered_by: tuple = ()  # name prefixes of parts that go on after this screw and may hide its head
    bench: bool = False  # driven on the bench, before the sub-assembly meets the frame
    washer: bool = False
    alt: bool = False  # an alternative position of another screw (a second motor pattern): checked, not counted
    note: str = ""
    insert: str = ""  # a longer insert, by its name in Size.inserts
    lock: str = ""  # what keeps it from backing out: one of LOCKS
    structural: bool = True  # it carries preload; False only for a bought part's own trim screws (a camera's)
    nut_turn: float = 0.0  # how a keyed nut's hexagon is turned about the axis, degrees
    second_nut: float = 0.0  # seat to the face of a second nut further up the same screw (a stack bolt's)
    carries: tuple = ()  # what that second nut holds down, in order: the boards
    approach: tuple = ()  # unit vector from the head to the hand when a ball-end key comes in at an angle
    grade: str = ""  # the strength class it must be bought in: one of GRADES, or "" where any steel screw will do

    @property
    def engagement(self) -> float:
        return self.length - self.grip

    @property
    def members(self) -> tuple:
        """Every part this screw joins."""
        return tuple(n for n in (*self.clamps, self.into, *self.carries) if n != "nut")


PAST_NUT = 0.5  # mm of thread that must stand out of a second nut: boards and grommets are never as thick as drawn


@dataclass(frozen=True)
class Post:
    """A female-female hex post between two faces: one screw into each end. `at` is the centre of its first
    face, `axis` the unit vector to the second, `turn` how its hexagon is turned about that axis (degrees)."""

    name: str
    size: str
    at: tuple
    axis: tuple
    length: float
    turn: float = 0.0


@dataclass(frozen=True)
class Capture:
    """Parts trapped by shape. `parts` move as one body, together with the screws that only join them to
    each other; shaken `play` mm either way along each of `frame`'s three directions, the body must run into
    something in `by` (name prefixes)."""

    name: str
    parts: tuple
    by: tuple
    frame: tuple = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    play: float = 0.6
    # name prefixes of TPU parts drawn with an interference fit, which stops the rattle. None by default: it is
    # here for a sibling whose soft part is held by its squeeze alone
    squeeze: tuple = ()


@dataclass(frozen=True)
class Bond:
    """A glued face: `part` sits on `to`, pressed along `normal` (pointing from the part into `to`)."""

    name: str
    part: str
    to: str
    normal: tuple = (0.0, 0.0, -1.0)
    area_min: float = 400.0
    glue: str = "contact adhesive or 3M VHB"


class Known:
    """What the checks ask of a solid again and again, worked out once: its box, a box for every face, a point on every
    closed shell, and what else a caller has it `keep`. All of it is exact and belongs to one shape in one place."""

    def __init__(self, part):
        self.shape = part.wrapped
        self.place = self.shape.Location()
        self.met: WeakKeyDictionary[Known, float] = WeakKeyDictionary()  # the overlap with others, once it is known
        self.kept: dict = {}
        self._part = weakref.ref(part)

    def piece(self, low: tuple, high: tuple):
        """The shape, or from the second time on what of it lies in this box."""
        if self.faces.shape[1] < MANY or np.all(self.box[0] >= low) and np.all(self.box[1] <= high):
            return self.shape
        key = ("piece", low, high)
        if key not in self.kept:
            self.kept[key] = None
            return self.shape
        if self.kept[key] is None:
            tile = Solid.make_box(*(b - a for a, b in zip(low, high, strict=True))).translate(low)
            cut = _intersect(self.shape, tile.wrapped)
            self.kept[key] = cut if BRepCheck_Analyzer(cut).IsValid() else self.shape
        return self.kept[key]

    def fits(self, part) -> bool:
        return part.wrapped is self.shape and self.shape.Location().IsEqual(self.place)

    @cached_property
    def box(self) -> np.ndarray:
        """Its lowest and its highest corner."""
        box = self._part().bounding_box()
        return np.array([[*box.min], [*box.max]])

    @cached_property
    def faces(self) -> np.ndarray:
        """(2, n, 3): the lowest and the highest corners of a box round every face, none of them too small."""
        out = []
        for f in self._part().faces():
            box = Bnd_Box()
            BRepBndLib.Add_s(f.wrapped, box, False)
            out.append([(p.X(), p.Y(), p.Z()) for p in (box.CornerMin(), box.CornerMax())])
        return np.array(out).reshape(-1, 2, 3).transpose(1, 0, 2)

    @cached_property
    def points(self) -> list:
        """One point of every shell."""
        return [Vector(s.vertices()[0]).to_pnt() for s in self._part().shells()]

    @cached_property
    def solids(self) -> list:
        return [BRepClass3d_SolidClassifier(s.wrapped) for s in self._part().solids()]

    def holds(self, points) -> bool:
        """Is one of these points inside or on it?"""
        lo, hi = self.box[0] - CLOSE, self.box[1] + CLOSE
        points = [p for p in points if all(a <= c <= b for a, c, b in zip(lo, (p.X(), p.Y(), p.Z()), hi, strict=True))]
        for solid in self.solids:
            for p in points:
                solid.Perform(p, 1e-7)
                if solid.State() != TopAbs_OUT:
                    return True
        return False


_KNOWN: dict[int, tuple] = {}


def known(part) -> Known:
    """The record of this very object. It is gone with the object, and made anew if the object is moved."""
    ref, found = _KNOWN.get(id(part), (None, None))
    if found is None or ref() is not part or not found.fits(part):
        key = id(part)
        found = Known(part)
        _KNOWN[key] = (weakref.ref(part, lambda gone: _forget(key, gone)), found)
    return found


def _forget(key: int, gone) -> None:
    if key in _KNOWN and _KNOWN[key][0] is gone:
        del _KNOWN[key]


def keep(part, what, make):
    """`make()`, once for this solid and this `what`: something that depends on nothing else."""
    kept = known(part).kept
    if what not in kept:
        kept[what] = make()
    return kept[what]


def _apart(a: Known, b: Known) -> bool:
    """True if no two of their faces come near each other and neither lies inside the other: then they share nothing.
    The kernel need not be asked. False says nothing."""
    (lo, hi), (low, high) = a.faces, b.faces
    near = np.all((lo <= b.box[1] + CLOSE) & (hi >= b.box[0] - CLOSE), axis=1)
    lo, hi = lo[near], hi[near]
    near = np.all((low <= a.box[1] + CLOSE) & (high >= a.box[0] - CLOSE), axis=1)
    low, high = low[near], high[near]
    if len(lo) and len(low) and np.any(np.all((lo[:, None] <= high + CLOSE) & (hi[:, None] >= low - CLOSE), axis=2)):
        return False
    return not a.holds(b.points) and not b.holds(a.points)


def overlap(a, b) -> float:
    """mm3 the two solids share. The kernel is asked once for every pair, and only where two of their faces come near
    each other or one lies in the other. It must not touch the solids it is given: where faces almost coincide it would
    loosen their tolerances, and a part that many checks share would end up invalid. If the kernel fails, so does the
    check that asked: an error is not the same as no overlap."""
    x, y = known(a), known(b)
    if np.any(x.box[1] < y.box[0]) or np.any(y.box[1] < x.box[0]):
        return 0.0
    if y not in x.met:
        x.met[y] = 0.0 if _apart(x, y) else _common(*_near(x, y))
    return x.met[y]


def distance(a, b) -> float:
    """mm of air between two solids, 0 if they meet: what the kernel says of the two as a whole, but asked face by face,
    the pairs with the nearest boxes first, until no box left is nearer than the best answer."""
    x, y = known(a), known(b)
    if x.holds(y.points) or y.holds(x.points):
        return 0.0
    ends = [np.array([[*v.center()] for v in part.vertices()]) for part in (a, b)]
    best = min(float(np.linalg.norm(ends[1] - p, axis=1).min()) for p in ends[0])
    (lo, hi), (low, high) = x.faces, y.faces
    air = np.linalg.norm(np.maximum(0.0, np.maximum(lo[:, None] - high, low - hi[:, None])), axis=2)
    mine, others = a.faces(), b.faces()
    i, j = np.nonzero(air <= best)
    for k in np.argsort(air[i, j], kind="stable"):
        if air[i[k], j[k]] >= best:
            break
        ask = BRepExtrema_DistShapeShape(mine[int(i[k])].wrapped, others[int(j[k])].wrapped)
        if not ask.IsDone():
            raise RuntimeError("the kernel could not measure between two faces")
        best = min(best, ask.Value())
    return best


TILE = 20.0  # mm: the grid that the pieces below are cut on
TILE_AIR = 1.37  # and how far they reach past it: no part has a face there
MANY = 100  # faces, from which on a piece is worth cutting


def _near(a: Known, b: Known) -> list:
    """The two shapes, each cut down to where they can meet if that has been asked for before: most questions come from
    small probes, a dozen round every screw, and the kernel works through every face of a skin each time."""
    low, high = np.maximum(a.box[0], b.box[0]), np.minimum(a.box[1], b.box[1])
    low, high = np.floor(low / TILE) * TILE, np.ceil(high / TILE) * TILE
    return [part.piece(tuple(low - air), tuple(high + air)) for part, air in ((a, TILE_AIR), (b, 2 * TILE_AIR))]


def _common(a, b) -> float:
    found = GProp_GProps()
    BRepGProp.VolumeProperties_s(_intersect(a, b), found)
    return float(found.Mass())


def _intersect(a, b):
    one, other = Shapes(), Shapes()
    one.Append(a)
    other.Append(b)
    ask = BRepAlgoAPI_Common()
    ask.SetArguments(one)
    ask.SetTools(other)
    ask.SetNonDestructive(True)
    ask.SetRunParallel(True)
    ask.Build()
    if not ask.IsDone():
        raise RuntimeError("the kernel could not intersect two solids")
    return ask.Shape()


def rod(origin, axis, s0: float, s1: float, d: float, d_in: float = 0.0) -> Part:
    """A cylinder (or a tube, with `d_in`) along `axis`, from s0 to s1 mm past `origin`. The same object for the same
    numbers: the checks ask with the same probes over and over."""
    return _rod(tuple(origin), tuple(axis), s0, s1, d, d_in)


@lru_cache(maxsize=4096)
def _rod(origin, axis, s0: float, s1: float, d: float, d_in: float) -> Part:
    o = tuple(origin[i] + s0 * axis[i] for i in range(3))
    face = Circle(d / 2) - Circle(d_in / 2) if d_in > 0 else Circle(d / 2)
    return extrude(Plane(origin=o, z_dir=axis) * face, amount=s1 - s0)


def hexagon(origin, axis, s0: float, s1: float, flats: float, turn: float = 0.0, d_in: float = 0.0) -> Part:
    """A hexagonal prism (or a tube) along `axis`, `flats` across flats, turned `turn` degrees about it. Like a rod it
    is the same object for the same numbers."""
    return _hexagon(tuple(origin), tuple(axis), s0, s1, flats, turn, d_in)


@lru_cache(maxsize=1024)
def _hexagon(origin, axis, s0: float, s1: float, flats: float, turn: float, d_in: float) -> Part:
    o = tuple(origin[i] + s0 * axis[i] for i in range(3))
    face = RegularPolygon(flats / 2, 6, major_radius=False, rotation=turn)
    return extrude(Plane(origin=o, z_dir=axis) * (face - Circle(d_in / 2) if d_in > 0 else face), amount=s1 - s0)


def insert_of(s: Screw) -> tuple | None:
    """(bore, length, wall) of the heat-set insert this screw goes into."""
    z = SIZES[s.size]
    return z.inserts.get(s.insert) if s.insert else z.insert


def _head(s: Screw) -> tuple[float, float, float]:
    d, h, drv = SIZES[s.size].heads[s.head]
    return d, h, drv


def head(s: Screw, grow: float = 0.0) -> Part:
    d, h, _ = _head(s)
    if s.washer:
        w_d, w_t = SIZES[s.size].washer
        return rod(s.at, s.axis, -w_t - h, -w_t, d + 2 * grow) + rod(s.at, s.axis, -w_t, 0.0, w_d + 2 * grow)
    return rod(s.at, s.axis, -h, 0.0, d + 2 * grow)


def head_top(s: Screw) -> float:
    return _head(s)[1] + (SIZES[s.size].washer[1] if s.washer else 0.0)


def shank(s: Screw, d: float | None = None, s0: float = 0.0, s1: float | None = None) -> Part:
    return rod(s.at, s.axis, s0, s.length if s1 is None else s1, SIZES[s.size].d if d is None else d)


def nut(s: Screw) -> Part:
    """The nut as the cylinder inside its hexagon (a pocket for it is a hexagon of NUT_CORNERS x its flats)."""
    d, h = SIZES[s.size].nut
    return rod(s.at, s.axis, s.grip, s.grip + h, d)


def nut_faces(s: Screw) -> list[float]:
    """Seat to the face of each nut on this screw."""
    return [g for g in (s.grip if s.thread == "nut" else 0.0, s.second_nut) if g > 0]


def nut_hex(s: Screw, face: float) -> Part:
    d, h = SIZES[s.size].nut
    return hexagon(s.at, s.axis, face, face + h, d, s.nut_turn)


def post_body(p: Post) -> Part:
    flats, bore = SIZES[p.size].post
    return hexagon(p.at, p.axis, 0.0, p.length, flats, p.turn, bore)


def post_mass(p: Post) -> float:
    flats, bore = SIZES[p.size].post
    return ALUMINIUM * (0.866 * flats**2 - pi * bore**2 / 4) * p.length


def tilt(s: Screw) -> float:
    """Degrees between the key and the screw's axis."""
    if not s.approach:
        return 0.0
    return degrees(acos(max(-1.0, min(1.0, -sum(a * b for a, b in zip(s.approach, s.axis, strict=True))))))


def driver(s: Screw) -> Part:
    top = head_top(s)
    if s.approach:  # a ball-end key swings about its ball, half way down the head's socket
        ball = tuple(s.at[i] - (top - _head(s)[1] / 2) * s.axis[i] for i in range(3))
        return rod(ball, s.approach, 0.0, DRIVER_REACH, _head(s)[2])
    return rod(s.at, s.axis, -top - DRIVER_REACH, -top - 0.05, _head(s)[2])


def body(s: Screw) -> Part:
    """The screw as it is drawn in the assembly: head, shank, and its nut (or two) if it has one. The same object for
    the same screw."""
    return _body(s)


@lru_cache(maxsize=1024)
def _body(s: Screw) -> Part:
    out = head(s) + shank(s)
    if s.thread == "nut":
        out = out + nut(s)
    if s.second_nut:
        out = out + rod(s.at, s.axis, s.second_nut, s.second_nut + SIZES[s.size].nut[1], SIZES[s.size].nut[0])
    return out


def masses(s: Screw) -> dict:
    """Grams of the screw itself and of what it needs: its insert, its nut, its washer."""
    z = SIZES[s.size]
    d, h, _ = _head(s)
    out = {"screw": STEEL * (pi * z.d**2 / 4 * s.length * 0.82 + pi * d**2 / 4 * h * 0.75)}
    if n := len(nut_faces(s)):
        out["nut"] = n * STEEL * (0.866 * z.nut[0] ** 2 - pi * z.d**2 / 4) * z.nut[1]
    if s.thread == "insert":
        bore, length, _wall = insert_of(s)
        out["insert"] = BRASS * pi / 4 * ((bore + 0.6) ** 2 - z.d**2) * length * 0.8
    if s.washer:
        out["washer"] = STEEL * pi / 4 * (z.washer[0] ** 2 - z.d**2) * z.washer[1]
    return out


def mass(s: Screw) -> float:
    return sum(masses(s).values())


def _share(part, probe) -> float:
    return overlap(part, probe) / probe.volume


def _matches(name: str, prefixes) -> bool:
    return any(name == p or name.startswith(p) for p in prefixes)


def check_screw(s: Screw, world: dict) -> list[tuple[str, str]]:
    """What is wrong with one screw, as (kind, text) with kind one of hole, thread, length, seat, head, driver.
    `world` maps every part of the assembled aircraft (carbon, standoffs, printed parts, gear) to its solid."""
    z = SIZES[s.size]
    hd, _hh, _drv = _head(s)
    seat_d = z.washer[0] if s.washer else hd
    named = list(s.members)
    missing = [n for n in named if n not in world]
    if missing or s.thread not in THREADS or (s.into == "nut") != (s.thread == "nut"):
        return [("hole", f"bad declaration: missing {missing}, thread {s.thread!r} into {s.into!r}")]
    if (s.thread == "insert" and insert_of(s) is None) or (s.thread == "self_tap" and z.pilot is None):
        return [("hole", f"bad declaration: there is no {s.size} {s.insert} {s.thread}")]
    if bool(s.second_nut) != bool(s.carries):
        return [("hole", "bad declaration: a second nut and the parts it carries go together")]
    out: list[tuple[str, str]] = []
    ax = s.axis
    if abs(sum(c * c for c in ax) - 1.0) > 1e-6:
        out.append(("hole", "axis is not a unit vector"))

    # the hole: nothing in the shank's way in what it clamps, and those parts fill the grip round it
    core = shank(s, s1=s.grip)
    ring = rod(s.at, ax, 0.0, s.grip, z.clear + 3.0, z.clear + 0.6)
    filled = 0.0
    for n in s.clamps:
        v = overlap(world[n], core)
        if v > EPS:
            out.append(("hole", f"{n}: {v:.2f} mm3 in the shank's way"))
        w = overlap(world[n], ring)
        if w < 0.5:
            out.append(("hole", f"{n}: no wall round the hole"))
        filled += w
    if filled < FILL * ring.volume * (1.0 - s.span / s.grip):
        out.append(("hole", f"the clamped parts fill {100 * filled / ring.volume:.0f}% of the {s.grip:g} mm grip"))
    # nothing else may be in the screw's way
    whole = shank(s)
    for n, p in world.items():
        if n not in named and (v := overlap(p, whole)) > EPS:
            out.append(("hole", f"passes through {n} ({v:.2f} mm3), which is not one of its parts"))

    # the thread
    e = s.engagement
    if s.thread == "insert":
        bore, length, wall = insert_of(s)
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.grip + length, bore - 0.2))) > EPS:
            out.append(("thread", f"{s.into}: no {bore:g} mm bore for the insert ({v:.2f} mm3 in it)"))
        if (v := overlap(tgt, shank(s, s0=s.grip))) > EPS:
            out.append(("thread", f"{s.into}: the screw bottoms out ({v:.2f} mm3)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.grip + length, bore + 2 * wall, bore + 0.2))) < WALL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of a {wall:g} mm wall round the insert"))
        if not 0.7 * length <= e <= length + 3.0:
            out.append(("length", f"{e:.1f} mm in a {length:g} mm insert"))
    elif s.thread == "self_tap":
        pilot, wall, least = z.pilot
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.length + 0.3, pilot - 0.2))) > EPS:
            out.append(("thread", f"{s.into}: no {pilot:g} mm pilot, or too shallow ({v:.2f} mm3 in it)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.length, z.d + 0.2 + 2 * wall, z.d + 0.2))) < WALL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of a {wall:g} mm wall round the pilot"))
        if e < least:
            out.append(("length", f"{e:.1f} mm of thread in plastic, {least:g} mm wanted"))
    elif s.thread == "tapped":
        tgt = world[s.into]
        if (v := overlap(tgt, rod(s.at, ax, s.grip, s.length + 0.3, z.d - 0.7))) > EPS:
            out.append(("thread", f"{s.into}: no bore on the screw's axis ({v:.2f} mm3 in it)"))
        if (f := _share(tgt, rod(s.at, ax, s.grip, s.length, z.d + 1.6, z.d + 0.2))) < WALL:
            out.append(("thread", f"{s.into}: only {100 * f:.0f}% of the thread's wall is there"))
        if e < z.tapped:
            out.append(("length", f"{e:.1f} mm in the thread, {z.tapped:g} mm wanted"))
    elif s.thread == "nut":
        n_d, n_h = z.nut
        k = nut(s)
        hits = {n: round(v, 2) for n, p in world.items() if (v := overlap(p, k)) > EPS}
        if hits:
            out.append(("thread", f"the nut cuts into {hits}"))
        pad = rod(s.at, ax, s.grip - 0.4, s.grip, n_d, z.clear + 0.4)
        if (f := _share(world[s.clamps[-1]], pad)) < SEAT:
            out.append(("thread", f"the nut bears on {100 * f:.0f}% of its face on {s.clamps[-1]}"))
        if e < n_h:
            out.append(("length", f"{e:.1f} mm past the stack, the nut is {n_h:g} mm"))
    else:  # device: a thread in a bought part (a motor, a camera)
        if (f := _share(world[s.into], shank(s, s0=s.grip))) < 0.5:
            out.append(("thread", f"only {100 * f:.0f}% of the thread end is inside {s.into}"))
        if not 2.0 <= e <= 5.0:
            out.append(("length", f"{e:.1f} mm into {s.into}: 2 to 5 mm is what such threads take"))

    if s.second_nut:
        n_d, n_h = z.nut
        k = rod(s.at, ax, s.second_nut, s.second_nut + n_h, n_d)
        hits = {n: round(v, 2) for n, p in world.items() if (v := overlap(p, k)) > EPS}
        if hits:
            out.append(("thread", f"the second nut cuts into {hits}"))
        pad = rod(s.at, ax, s.second_nut - 0.4, s.second_nut, n_d, z.clear + 0.4)
        if (f := _share(world[s.carries[-1]], pad)) < SEAT:
            out.append(("thread", f"the second nut bears on {100 * f:.0f}% of its face on {s.carries[-1]}"))
        if s.second_nut < s.grip + (n_h if s.thread == "nut" else 0.0) or s.length < s.second_nut + n_h + PAST_NUT:
            out.append(("length", f"the second nut at {s.second_nut:g} mm does not fit on a {s.length:g} mm screw"))

    # the seat under the head, and room for the head
    under = rod(s.at, ax, 0.0, 0.4, seat_d, z.clear + 0.4)
    if (f := _share(world[s.clamps[0]], under)) < SEAT:
        out.append(("seat", f"the head bears on {100 * f:.0f}% of its seat on {s.clamps[0]}"))
    room = rod(s.at, ax, -head_top(s), -0.02, seat_d + 0.4)
    hits = {n: round(v, 2) for n, p in world.items() if (v := overlap(p, room)) > EPS}
    if hits:
        out.append(("head", f"no room for the head: {hits}"))

    # the driver
    if (a := tilt(s)) > BALL_TILT + 1e-6:
        out.append(("driver", f"the key leans {a:.0f} deg, a ball end takes {BALL_TILT:g}"))
    key = driver(s)
    if s.bench:
        hits = {n: round(v, 2) for n in named if (v := overlap(world[n], key)) > EPS}
    else:
        hits = {
            n: round(v, 2) for n, p in world.items() if not _matches(n, s.covered_by) and (v := overlap(p, key)) > EPS
        }
    if hits:
        out.append(("driver", f"the driver's path is blocked by {hits}"))
    return out


def shifted(part, step: tuple):
    """The part moved by `step`: the same object each time."""
    return keep(part, ("shifted", step), lambda: part.translate(step))


def _faces(part) -> int:
    return known(part).faces.shape[1]


def pushed(part, step: tuple, other) -> float:
    """mm3 that `part` shares with `other` once it is moved by `step`. The simpler of the two is moved, the other way
    round if it is `other`: what is known of a skin with its thousand faces then stays true."""
    if _faces(part) <= _faces(other):
        return overlap(shifted(part, step), other)
    return overlap(part, shifted(other, tuple(-s for s in step)))


def check_capture(c: Capture, world: dict, screws: list[Screw]) -> list[str]:
    """Directions in which a trapped body can still leave: an empty list is a body that cannot move."""
    missing = [n for n in c.parts if n not in world]
    if missing:
        return [f"unknown part {missing}"]
    group = set(c.parts)
    moving = [world[n] for n in c.parts]
    moving += [body(s) for s in screws if not s.alt and set(s.members) <= group]
    walls = [p for n, p in world.items() if n not in group and _matches(n, c.by)]
    if not walls:
        return [f"nothing matches {c.by}"]
    pairs = sorted(
        ((m, w) for m in moving for w in walls), key=lambda p: _faces(p[0]) * _faces(p[1])
    )  # quick ones first
    rest: dict[int, float] = {}
    loose = []
    for axis, label in zip(c.frame, ("first", "second", "third"), strict=True):
        for sign in (1, -1):
            step = tuple(sign * c.play * a for a in axis)
            hit = 0.0
            for i, (m, w) in enumerate(pairs):
                if hit >= 0.02:
                    break
                if v := pushed(m, step, w):
                    # parts drawn with a squeeze overlap where they sit: only what the shift adds is a stop
                    if i not in rest:
                        rest[i] = overlap(m, w)
                    hit += max(0.0, v - rest[i])
            if hit < 0.02:
                loose.append(f"{'+' if sign > 0 else '-'}{label} axis {tuple(round(a, 2) for a in axis)}")
    return loose


def check_bond(b: Bond, world: dict) -> tuple[bool, float]:
    if b.part not in world or b.to not in world:
        return False, 0.0
    step = tuple(0.1 * n for n in b.normal)
    area = pushed(world[b.part], step, world[b.to]) / 0.1
    return area >= b.area_min, area


def load_paths(roots, screws: list[Screw], captures: list[Capture], bonds: list[Bond], world: dict) -> dict:
    """Breadth-first from the carbon: for every part reached, the chain of joints that holds it, as a list
    of (joint name, part it hangs from)."""
    links: dict[str, list[tuple[str, str]]] = {}

    def link(a: str, b: str, how: str) -> None:
        links.setdefault(a, []).append((b, how))
        links.setdefault(b, []).append((a, how))

    for s in screws:
        if s.alt:
            continue
        members = s.members
        for i, a in enumerate(members):
            for b in members[i + 1 :]:
                link(a, b, s.name)
    for c in captures:
        for p in c.parts:
            for q in c.parts:
                if p < q:
                    link(p, q, c.name)
            for w in world:
                if w not in c.parts and _matches(w, c.by):
                    link(p, w, c.name)
    for b in bonds:
        link(b.part, b.to, b.name)

    paths: dict[str, list[tuple[str, str]]] = {r: [] for r in roots}
    todo = deque(roots)
    while todo:
        a = todo.popleft()
        for b, how in links.get(a, ()):
            if b not in paths:
                paths[b] = [*paths[a], (how, a)]
                todo.append(b)
    return paths


def fixings(part: str, screws: list[Screw], captures: list[Capture], bonds: list[Bond]) -> int:
    """How well a part is held: one per screw, two for a capture or a bond (each fixes it on its own)."""
    n = sum(1 for s in screws if not s.alt and part in s.members)
    n += 2 * sum(1 for c in captures if part in c.parts)
    return n + 2 * sum(1 for b in bonds if b.part == part)


def hardware_list(screws: list[Screw], bonds: list[Bond] = (), posts: list[Post] = ()) -> list[dict]:
    """The shopping list: screws by size, head and length, then inserts, nuts, washers and posts."""
    rows: dict[tuple, dict] = {}

    def add(key: tuple, item: str, where: str, grams: float, qty: int = 1) -> None:
        row = rows.setdefault(key, {"item": item, "qty": 0, "mass_g": 0.0, "where": []})
        row["qty"] += qty
        row["mass_g"] += grams
        if where not in row["where"]:
            row["where"].append(where)

    for s in screws:
        if s.alt:
            continue
        where = s.name.split("/")[0]
        z = SIZES[s.size]
        g = masses(s)
        add((0, s.size, s.length, s.head), f"{s.size} x {s.length:g} {s.head} head screw", where, g["screw"])
        if s.thread == "insert":
            bore, length, _wall = insert_of(s)
            item = f"{s.size} heat-set insert, {length:g} mm long ({bore:g} mm bore)"
            add((1, s.size, length), item, where, g["insert"])
        if n := len(nut_faces(s)):
            add((2, s.size), f"{s.size} nyloc nut", where, g["nut"], n)
        if s.washer:
            add((3, s.size), f"{s.size} washer, {z.washer[0]:g} mm", where, g["washer"])
    for b in bonds:
        add((4, b.name), b.glue, b.part, 0.0)
    for p in posts:
        item = f"{p.size} x {p.length:g} hex post, female-female, {SIZES[p.size].post[0]:g} mm flats, aluminium"
        add((5, p.size, p.length), item, p.name.split("/")[0], post_mass(p))
    out = []
    for key in sorted(rows):
        row = rows[key]
        out.append({**row, "mass_g": round(row["mass_g"], 1), "where": ", ".join(row["where"])})
    return out


# ---- does the joint stay a joint? ----------------------------------------------------------------------------


JOINT_KINDS = {
    "closed": f"every grip is closed: no gap over {CLOSED:g} mm between head and thread",
    "creep": "no plastic between the head and the thread of a structural screw",
    "lock": "every thread has a lock",
    "grip": f"at least {THREAD_MIN:g} mm of thread in every insert and post",
    "nut": "every nut is keyed or a socket reaches it",
}


def material_of(name: str, materials: dict) -> str | None:
    """The material of a part, from a {name or name prefix: material} map: the longest prefix wins."""
    best = max((k for k in materials if name.startswith(k)), key=len, default=None)
    return None if best is None else materials[best]


def stopped(solid, at, axis, world: dict, turn: float = KEY_TURN) -> bool:
    """Does something in `world` stop this hexagon within `turn` degrees, whichever way it is turned?"""
    pivot = Axis(at, axis)
    turned = (
        keep(solid, ("turned", tuple(at), tuple(axis), a), lambda a=a: solid.rotate(pivot, a)) for a in (turn, -turn)
    )
    return all(sum(overlap(t, p) for p in world.values()) > 0.05 for t in turned)


def gap_in_grip(s: Screw, world: dict, pins: int = 12) -> float:
    """Millimetres of air between the head and the thread, under the head's ring: the clamped parts are probed
    with thin pins parallel to the shank, and the median pin counts (half the ring must be closed)."""
    z = SIZES[s.size]
    seat_d = z.washer[0] if s.washer else _head(s)[0]
    r = (z.clear / 2 + seat_d / 2) / 2
    reach = s.grip
    if s.thread != "nut":
        reach += 0.4  # and the part with the thread must start where the grip ends
        if s.thread == "insert":
            r = max(r, insert_of(s)[0] / 2 + 0.25)
    names = [n for n in (*s.clamps, s.into) if n != "nut"]
    near = rod(s.at, s.axis, -0.5, reach + 0.5, 2 * r + 1.0)
    touching = [world[n] for n in dict.fromkeys(names) if overlap(world[n], near) > 0]
    cut = lambda p: Part(_intersect(*_near(known(p), known(near))))  # noqa: E731
    local = [keep(p, ("near", id(near)), lambda p=p: (cut(p), near))[0] for p in touching]
    frame = Plane(origin=s.at, z_dir=s.axis)
    gaps = []
    for i in range(pins):
        a = radians(360.0 * i / pins + 7.0)
        o = frame.from_local_coords((r * cos(a), r * sin(a), 0.0))
        pin = rod((o.X, o.Y, o.Z), s.axis, 0.0, reach, 0.3)
        gaps.append(reach * (1.0 - sum(overlap(q, pin) for q in local) / pin.volume))
    return max(0.0, median(gaps))


def check_closed(s: Screw, world: dict) -> list[tuple[str, str]]:
    gap = gap_in_grip(s, world) - s.span
    return [("closed", f"{gap:.2f} mm of air in the grip")] if gap > CLOSED else []


def check_creep(s: Screw, world: dict, materials: dict) -> list[tuple[str, str]]:
    """Plastic in a preloaded grip flows until the preload is gone. A heat-set insert may sit in plastic, but the
    screw must pull its face against something rigid."""
    if not s.structural:
        return []
    out = []
    z = SIZES[s.size]
    seat_d = z.washer[0] if s.washer else _head(s)[0]
    ring = rod(s.at, s.axis, 0.0, s.grip, seat_d, z.clear + 0.1)
    for n, p in world.items():
        m = material_of(n, materials)
        if m not in RIGID and (v := overlap(p, ring)) > 0.05:
            out.append(("creep", f"{n} ({m or 'no material declared'}) is in the preloaded grip ({v:.1f} mm3)"))
    if s.thread == "insert" and not out:
        bore = insert_of(s)[0]
        face = rod(s.at, s.axis, s.grip - 0.2, s.grip, bore + 0.6, z.clear + 0.1)
        if (f := _share(world[s.clamps[-1]], face)) < SEAT:
            out.append(("creep", f"the insert's face bears on {100 * f:.0f}% of its ring on {s.clamps[-1]}"))
    return out


def check_lock(s: Screw) -> list[tuple[str, str]]:
    if s.lock not in LOCKS:
        return [("lock", f"no lock (lock={s.lock!r})")]
    if s.thread not in LOCKS[s.lock]:
        return [("lock", f"a {s.lock} lock does not work on a {s.thread} thread")]
    return []


def check_grip(s: Screw) -> list[tuple[str, str]]:
    if s.thread in ("insert", "tapped", "self_tap") and s.engagement < THREAD_MIN - 1e-6:
        return [("grip", f"{s.engagement:.1f} mm of thread, {THREAD_MIN:g} mm wanted")]
    return []


def nut_socket(s: Screw, face: float) -> Part:
    """The socket over a nut, and the straight way in for it."""
    z = SIZES[s.size]
    return rod(s.at, s.axis, face + 0.3, face + z.nut[1] + DRIVER_REACH, z.socket)


def check_nut_access(s: Screw, world: dict) -> list[tuple[str, str]]:
    """Each nut is either held by a pocket that stops it turning, or a socket can come straight at it. Parts in
    `covered_by` are off by then."""
    out = []
    for face in nut_faces(s):
        k = nut_hex(s, face)
        if any(overlap(p, k) > 0.05 for p in world.values()):
            out.append(("nut", f"the nut at {face:g} mm does not fit its pocket"))
            continue
        if stopped(k, s.at, s.axis, world):
            continue
        way = nut_socket(s, face)
        hits = {
            n: round(v, 1) for n, p in world.items() if not _matches(n, s.covered_by) and (v := overlap(p, way)) > EPS
        }
        if hits:
            out.append(("nut", f"the nut at {face:g} mm can turn, and a socket is blocked by {hits}"))
    return out


def check_joint(s: Screw, world: dict, materials: dict) -> list[tuple[str, str]]:
    """What check_screw does not ask, as (kind, text) with kind one of JOINT_KINDS."""
    if missing := [n for n in s.members if n not in world]:
        return [("closed", f"bad declaration: missing {missing}")]
    return [
        *check_closed(s, world),
        *check_creep(s, world, materials),
        *check_lock(s),
        *check_grip(s),
        *check_nut_access(s, world),
    ]


def check_post(p: Post, world: dict, screws: list[Screw]) -> list[str]:
    """A post bears on a face at each end, cannot turn while its screws are driven, and its screws do not meet."""
    out = []
    flats, bore = SIZES[p.size].post
    solid = post_body(p)
    rest = {n: q for n, q in world.items() if n != p.name}
    if cuts := {n: round(v, 2) for n, q in rest.items() if (v := overlap(q, solid)) > EPS}:
        out.append(f"cuts into {cuts}")
    face = 0.866 * flats**2 - pi * bore**2 / 4
    for end, sign in (("first", -1), ("second", 1)):
        moved = shifted(solid, tuple(sign * CLOSED * a for a in p.axis))
        area = sum(overlap(q, moved) - overlap(q, solid) for q in rest.values()) / CLOSED
        if area < SEAT * face:
            out.append(f"its {end} face bears on {100 * area / face:.0f}% of its area")
    if not stopped(solid, p.at, p.axis, rest):
        out.append("nothing stops it turning")
    into = [s for s in screws if not s.alt and s.into == p.name]
    if len(into) != 2:
        out.append(f"{len(into)} screws in it, a post takes one at each end")
    if (used := sum(s.engagement for s in into)) > p.length - 1.0:
        out.append(f"its screws meet inside: {used:g} mm of thread in {p.length:g} mm")
    return out


def check_rattle(c: Capture, world: dict, screws: list[Screw], materials: dict, play: float = RATTLE) -> list[str]:
    """Directions in which a trapped part can still shake by `play` mm. A TPU part named in `squeeze` settles it,
    but only if it really is drawn with an interference fit."""
    loose = check_capture(replace(c, play=play), world, screws)
    if not loose or not c.squeeze:
        return loose
    group = [n for n in c.parts if n in world]
    walls = [n for n in world if n not in group and _matches(n, c.by)]
    press = 0.0
    for a in group:
        for b in walls:
            if any(_matches(n, c.squeeze) and "TPU" in (material_of(n, materials) or "") for n in (a, b)):
                press += overlap(world[a], world[b])
    return [] if press > 0.5 else [*loose, f"the squeeze by {', '.join(c.squeeze)} presses on nothing"]


def check_clashes(screws: list[Screw], posts: list[Post] = ()) -> dict:
    """Fitted fasteners that run into each other: heads, shanks, nuts, inserts and posts, pair by pair."""
    solids = {}
    for s in screws:
        if not s.alt:
            solids[s.name] = body(s)
            if s.thread == "insert":
                bore, length, _wall = insert_of(s)
                solids[s.name] += rod(s.at, s.axis, s.grip, s.grip + length, bore + 0.6)
    mates = {(s.name, s.into) for s in screws}
    solids.update({p.name: post_body(p) for p in posts})
    return {
        (a, b): round(v, 2)
        for (a, x), (b, y) in combinations(solids.items(), 2)
        if (a, b) not in mates and (v := overlap(x, y)) > EPS
    }
