"""The jobs that take a printed part off the aircraft, carried out on the solids: the part goes along its path in steps
of STEP and may touch nothing that is still there. Going on is the same path the other way.

  boot    straight down, its cover off: the cup leaves its rim no room to open
  cover   straight up, the prop off. Its four hooks have to pass both skins, so they are looked at by themselves: both
          faces sloped, the walls within a strain that they may see again and again
  shell   up, a little forward to get its nose past the camera's lens, and up. With the camera at each end of its tilt
          and in between, the covers and boots fitted
  hull    straight down, its four screws out

What a snap has to pass is not a collision: a cover goes past the carbon without its hooks, a boot without its rim."""

from math import acos, asin, cos, degrees, hypot, pi, sin

from build123d import Axis

from . import covers as K
from . import fastening as FS
from . import gear as G
from . import geometry as GEO
from . import params as P
from . import shell as S
from .checks import _common, _near, bites, moved, overlap

Row = tuple[str, bool, str]
STEP = 2.0  # mm between two looks along a path
TILTS = (20.0, 30.0, 45.0)
SHELL_PATH = ((0.0, 0.0, 10.0), (0.0, 3.0, 10.0), (0.0, 3.0, 40.0))
SLOPE = (30.0, 60.0)  # degrees from level: what cams a wall open in either direction
STRAIN_MAX = 1.0  # %: what a wall may see each time a cover goes on or off. Printed PETG, across its layers: assumed
HELD_BY_HAND = 80.0  # N: more than this is not a job for two thumbs
TOUCH = 0.02  # mm3


def steps(path) -> list:
    """The points of a path that starts at rest, STEP apart."""
    out, a = [], (0.0, 0.0, 0.0)
    for b in path:
        n = max(1, round(hypot(*(q - p for p, q in zip(a, b, strict=True))) / STEP))
        out += [tuple(p + (q - p) * i / n for p, q in zip(a, b, strict=True)) for i in range(1, n + 1)]
        a = b
    return out


def met(part, path, others: dict) -> dict:
    """What the part runs into on its way, and where first: {name: ((x, y, z), mm3 there)}."""
    out: dict = {}
    me = part.bounding_box()
    boxes = {n: p.bounding_box() for n, p in others.items()}  # exact ones: most parts are never near

    def near(b, at) -> bool:
        lo, hi = me.min + at, me.max + at
        return all(p < q for p, q in zip((*lo, *b.min), (*b.max, *hi), strict=True))

    for at in steps(path):
        shifted = moved(part, at)
        for name, other in others.items():
            if name not in out and near(boxes[name], at) and bites(shifted, other, TOUCH):
                out[name] = (tuple(round(c, 1) for c in at), round(overlap(shifted, other), 2))
    return out


def rest(*gone: str) -> dict:
    """The aircraft without the parts whose names begin so."""
    return {n: p for n, p in FS.world().items() if not n.startswith(gone)}


def hook_faces(cover, quad: str = P.QUADS[0]) -> list[float]:
    """Degrees from level of every face on a cover that the carbon's edges meet on their way past: those inside the
    walls, below the lower skin."""
    out = []
    dx, dy = P.arm_dir(quad)
    for f in cover.faces():
        c, n = f.center(), f.normal_at()
        u, v = c.X * dx + c.Y * dy, abs(-c.X * dy + c.Y * dx)
        if c.Z < K.Z_LIP + P.GAP and P.STUB < u < P.U_MOTOR - K.R_OUT and v < K.half(u) - 0.05 and abs(n.Z) > 0.02:
            out.append(degrees(acos(min(abs(n.Z), 1.0))))
    return out


def snap_rows(cover=None) -> list[Row]:
    faces = hook_faces(cover or K.cover())
    ups = 4 * len(P.HOOKS["at"])
    ok = len(faces) == ups and all(SLOPE[0] <= a <= SLOPE[1] for a in faces)
    flat = [round(a) for a in faces if not SLOPE[0] <= a <= SLOPE[1]]
    s = P.SNAP
    return [
        (
            "a cover's hooks are sloped both ways: they lead in, and they let go",
            ok,
            f"{len(faces)} of {ups} faces, {min(faces, default=0):.0f} to {max(faces, default=0):.0f} degrees off level"
            + (f"; {flat} are not" if flat else ""),
        ),
        (
            f"a cover snaps on and off by hand, its walls under {STRAIN_MAX:g} % strain",
            s["strain"] <= STRAIN_MAX and max(s["on"], s["off"]) <= HELD_BY_HAND,
            f"{P.HOOKS['reach']:g} mm each side; by the study {s['on']:g} N on, {s['off']:g} N off, {s['strain']:g} %",
        ),
    ]


def path_rows() -> list[Row]:
    q = P.QUADS[0]
    jobs = [
        ("a boot goes on and off from below, its cover off", K.boot(rim=0.0), ((0.0, 0.0, -12.0),),
         rest("boot:" + q, "cover:" + q)),
        ("a cover goes on and off from above, over its boot and motor", K.cover(hooked=False),
         ((0.0, 0.0, P.MOTOR_H + 28.0),), rest("cover:" + q, "prop_" + q)),
        ("the hull goes on and off from below", K.hull(), ((0.0, 0.0, -24.0),),
         rest("hull", "light_pipe", "led")),
    ]  # fmt: skip
    on = ("shell_top", "usb_plug", "rx_tube", "lollipop")  # it takes these along; the SMA's pigtail is undone last
    first = ("deck", "battery", "lead_grommet", "lead", "xt60", "prop_")
    same = ("cover:front_left", "cover:rear_left")  # the shell and the covers are the same on the left
    shell = FS.world()["shell_top"]
    name = f"the top shell goes on and off over boards, covers and a camera at {TILTS[0]:g} degrees"
    jobs.append((name, shell, SHELL_PATH, rest(*on, *first, *same) | {"camera": G.camera(TILTS[0])}))
    for tilt in TILTS[1:]:
        jobs.append((f"and past a camera at {tilt:g} degrees too", shell, SHELL_PATH, {"camera": G.camera(tilt)}))
    out = []
    for name, part, path, others in jobs:
        hits = met(part, path, others)
        way = ", then ".join(_say(a, b) for a, b in zip(((0.0, 0.0, 0.0), *path), path, strict=False))
        out.append((name, not hits, str(hits) if hits else way))
    return out


def _say(a: tuple, b: tuple) -> str:
    dy, dz = b[1] - a[1], b[2] - a[2]
    said = [f"{abs(dz):g} mm {'up' if dz > 0 else 'down'}"] if dz else []
    return " and ".join(said + ([f"{abs(dy):g} forward"] if dy else []))


def recess_rows(hull=None) -> list[Row]:
    """Whether the hull's sole closes round each of its screws' recesses, from the bed up."""
    part = hull or K.hull()
    share = []
    for x, y in P.HULL_SCREWS:
        ring = GEO.cyl(x, y, P.Z_RIM + 0.02, P.HULL_SEAT, K.HEAD_D + 1.2) - GEO.cyl(
            x, y, P.Z_RIM - 1.0, 0.0, K.HEAD_D + 0.1
        )
        share.append(_common(part, ring) / ring.volume)
    return [
        (
            "the hull closes round its screws' recesses, from the sole up",
            min(share) >= 0.99,
            ", ".join(f"{100 * s:.0f} %" for s in share) + " of a 0.55 mm wall is there",
        )
    ]


SEAM_STEP = 0.15  # mm: the step that a skin sold as one pebble may show


def _top_at(part, x: float, y: float) -> float:
    """The part's highest point over (x, y)."""
    probe = (x - 0.1, y - 0.1, -50.0, x + 0.1, y + 0.1, 80.0)
    line = Axis((x, y, 60.0), (0, 0, -1))
    return max(p.Z for b in _near(part, probe) for p, _n in b.find_intersection_points(line))


def seam_steps(body, cover, quad: str) -> list[float]:
    """How much higher the cover stands than the body's root at the seam: square across its arc, each side's outside
    carried on by its own slope to the middle of the gap."""
    u0, r = K.SEAM[0] + K.SEAM[1], K.SEAM[1]
    out = []
    for v in (-14.0, -13.0, -12.0, -10.0, -6.0, 0.0, 6.0, 10.0, 12.0, 13.0, 14.0):
        a = asin(v / r)
        at = {}
        for d in (0.25, 0.5, -0.25, -0.5):
            x, y = P.on_arm(quad, u0 - (r + d) * cos(a), (r + d) * sin(a))
            at[d] = _top_at(body if d > 0 else cover, x, y)
        ends = [2 * at[s * 0.25] - at[s * 0.5] for s in (-1, 1)]
        out.append(ends[0] - ends[1])
    return out


def seam_rows(body=None, covers: dict | None = None) -> list[Row]:
    w = FS.world()
    worst = {q: max(seam_steps(body or w["shell_top"], (covers or w)[f"cover:{q}"], q), key=abs) for q in P.QUADS}
    return [
        (
            f"the covers meet the body's roots flush, within {SEAM_STEP:g} mm",
            max(abs(s) for s in worst.values()) <= SEAM_STEP,
            ", ".join(f"{q} {s:+.2f}" for q, s in worst.items()) + " mm at worst, eleven places across each seam",
        )
    ]


def vent_rows() -> list[Row]:
    """The vents stay on the flat flank: none runs into the swelling of an arm's root."""
    flank = min(x for x, z in S.TOP.outer(0.0) if z <= S.VENT_Z) - 0.1
    inside = GEO.box(-flank, -20.0, 0.0, flank, 20.0, 40.0)
    roots = K.four(K.root(upper=True))
    cut = sum(overlap(S.vent(y, 0.4) - inside, r) for y in S.VENTS for r in roots)
    h, w = S.VENT
    area = 2 * len(S.VENTS) * (w * (h - w) + pi * w * w / 4)
    return [
        (
            "the vents on the flanks stay clear of the arms' roots",
            cut <= TOUCH,
            f"{2 * len(S.VENTS)} slots, {area:.0f} mm2" if cut <= TOUCH else f"{cut:.1f} mm3 of a root in the way",
        )
    ]


def service_checks() -> list[Row]:
    return snap_rows() + path_rows() + seam_rows() + recess_rows() + vent_rows()
