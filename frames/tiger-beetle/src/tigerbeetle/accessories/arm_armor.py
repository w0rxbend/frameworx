"""Arm protectors: two TPU covers for the long, bare part of each arm, between the motor and the root.

  arm_armor   from above: a roof over the motor wires and a wall down both edges of the arm. It does
              the wire clip's job along the whole beam, so it replaces the clip.
  arm_skid    from below: a floor under the arm and a wall up both edges, for hard landings. The
              wires stay in the open on top of the arm.

Both snap over the arm with short hooks on the far face. The traced arm is not quite symmetric about
its axis (by 0.2 mm or so), so the covers are drawn symmetric round the wider side: one print then fits
all four arms.
"""

from functools import lru_cache

import numpy as np
from build123d import Plane
from stinger.accessories.kit import FIT, WALL, Accessory, Row, box, poly, prism

from tigerbeetle import frame as F
from tigerbeetle import model as M
from tigerbeetle.accessories.wire_clip import TUNNEL
from tigerbeetle.measure import overlap

U0, U1 = 24.0, 92.0  # from behind the motor to just short of the root, mm from the motor centre
STEP = 4.0
HOOK, HOOK_T, HOOK_LEN = 1.4, 1.5, 9.0
FLOOR_T = 2.0
SLOT_W, SLOT_LEAN, SLOT_PITCH = 2.4, 4.0, 8.0
QUADS = ("front_right", "front_left", "rear_right", "rear_left")


def _edges(xs) -> tuple[np.ndarray, np.ndarray]:
    """The lowest and highest y of the arm's outline at each station x (arm frame): where its edges cross it."""
    p = M.arms()["front_right"][1].outline
    q = np.roll(p, -1, axis=0)
    lo, hi = [], []
    for x in xs:
        cross = (p[:, 0] > x) != (q[:, 0] > x)
        a, b = p[cross], q[cross]
        y = a[:, 1] + (x - a[:, 0]) * (b[:, 1] - a[:, 1]) / (b[:, 0] - a[:, 0])
        lo.append(y.min())
        hi.append(y.max())
    return np.array(lo), np.array(hi)


@lru_cache(maxsize=1)
def half_widths() -> tuple[float, list[tuple[float, float]], float]:
    """(centre line y, [(x, half width with its fit)], the most slack the symmetric shape adds on one side)."""
    fine = np.arange(U0 - STEP, U1 + STEP + 0.1, 0.5)
    lo, hi = _edges(fine)
    mid = float((lo + hi).mean() / 2)
    need = np.maximum(hi - mid, mid - lo)
    slack = float((need - np.minimum(hi - mid, mid - lo)).max())
    xs = np.linspace(U0, U1, int((U1 - U0) / STEP) + 1)
    return mid, [(float(x), float(need[np.abs(fine - x) <= STEP].max()) + FIT) for x in xs], slack


def plan(half, grow: float = 0.0):
    return poly([(x, -h - grow) for x, h in half] + [(x, h + grow) for x, h in reversed(half)])


def _hooks(half, z0: float, z1: float):
    """Three pairs of hooks reaching HOOK over the arm's far face; the rest of that face stays open."""
    ring = prism(plan(half) - plan(half, -HOOK), z0, z1)
    stations = (U0 + HOOK_LEN / 2, (U0 + U1) / 2, U1 - HOOK_LEN / 2)
    keep = [box(x - HOOK_LEN / 2, -30, z0, x + HOOK_LEN / 2, 30, z1) for x in stations]
    return [ring & k for k in keep]


def _slots(reach: float, pitch: float):
    """Slanted slots across the cover, the same lean as the top plate's chevrons."""
    n = int((U1 - U0 - 10.0) / pitch)
    first = (U0 + U1) / 2 - (n - 1) * pitch / 2
    out = []
    for k in range(n):
        x, a, b = first + k * pitch, SLOT_W / 2, SLOT_LEAN / 2
        out.append(poly([(x - a - b, -reach), (x + a - b, -reach), (x + a + b, reach), (x - a + b, reach)], 0.8))
    return out


def cover_top() -> float:
    """Top of the plain cover's roof over the arm's underside (arm frame)."""
    return M.T_ARM + FIT + TUNNEL[1] + WALL


def mount_cover(body, half):
    """Any solid drawn round the arm -> a cover that snaps on from above: room for the arm, a tunnel for the
    three motor wires, an open underside with three pairs of hooks. Drawn round y = 0; see `place_cover`."""
    top, tw = M.T_ARM + FIT, TUNNEL[0] / 2
    body -= prism(plan(half), -30, top)
    body -= box(U0 - 1, -tw, top - 1, U1 + 1, tw, top + TUNNEL[1])
    for h in _hooks(half, -HOOK_T, -FIT):
        body += h
    return body.clean()


def _armor(half):
    top = M.T_ARM + FIT
    part = mount_cover(prism(plan(half, WALL), -HOOK_T, cover_top()), half)
    for s in _slots(TUNNEL[0] / 2 - 0.6, SLOT_PITCH):
        part -= prism(s, top, cover_top() + 1)
    return part.clean()


def _skid(half):
    top = M.T_ARM + FIT
    part = prism(plan(half, WALL), -FIT - FLOOR_T, top + HOOK_T)
    part -= prism(plan(half), -FIT, top + HOOK_T + 1)
    for s in _slots(3.4, 2 * SLOT_PITCH):  # half as many: they only let the sand and water out
        part -= prism(s, -FIT - FLOOR_T - 1, 0)
    for h in _hooks(half, top, top + HOOK_T):
        part += h
    return part.clean()


def one_print(local, mid: float) -> Row:
    """The printed part itself, not its mirror image, on an arm that is turned over (the left ones)."""
    v = max(
        overlap(local.translate((0, mid, 0)), F.arm_solid()),
        overlap(local.translate((0, -mid, 0)), F.arm_solid().mirror(Plane.XZ)),
    )
    return ("one print fits all four arms", v < 1e-3, f"{v:.3f} mm3 cut into the arm, either face up")


def place_cover(local, mid: float) -> dict:
    """The same print on each arm: a left arm is a right one turned over, the cover stays the right way up."""
    out = {}
    for quad in QUADS:
        turned = M.arms()[quad.replace("left", "right")][0].mirror != ("left" in quad)
        own = local.mirror(Plane.XZ) if turned else local  # on_arm mirrors it back
        out[quad] = F.on_arm(own.translate((0, mid, 0)), quad)
    return out


def build() -> list[Accessory]:
    mid, half, slack = half_widths()
    fit = ("follows the traced arm", slack < 1.0, f"at most {slack:.2f} mm of extra play on the narrower side")
    length = ("covers the bare beam", U1 - U0 > 60, f"{U1 - U0:g} mm, {U0:g} to {U1:g} mm from the motor")
    out = []
    for name, title, local, bed, color, notes in (
        (
            "arm_armor",
            "Arm armor with a wire tunnel",
            _armor(half),
            (0, 0, 1),
            "accent",
            "Lay the motor wires on the arm, then press it down from above until the hooks snap under. "
            "It replaces the wire clip; use this or the arm skid, not both.",
        ),
        (
            "arm_skid",
            "Arm skid (underside protector)",
            _skid(half),
            (0, 0, -1),
            "tpu",
            "Press it on from below until the hooks snap over the arm. It takes the wire clip's place; "
            "tape the wires down between the hooks.",
        ),
    ):
        placed = place_cover(local, mid)
        out.append(
            Accessory(
                name,
                title,
                placed["front_right"],
                bed=bed,
                qty=4,
                instances=tuple(placed[q] for q in QUADS[1:]),
                in_assembly=False,
                checks=[fit, length, one_print(local, mid)],
                ceilings=6 * HOOK * HOOK_LEN + 10.0,  # the hooks: 1.4 mm cantilevers
                color=color,
                notes=notes,
            )
        )
    return out
