"""The engine's capacitor saddle, on Raptor's floor: ahead of the clamp plate, across the bay, close to the ESC."""

from dataclasses import replace
from math import hypot

from stinger import equipment as E
from stinger import frame as F
from stinger.accessories import cap_saddle
from stinger.accessories.kit import Accessory


def build() -> list[Accessory]:
    (acc,) = cap_saddle.build()
    floor = [(h.x, h.y) for h in F.SHEETS["plate_bottom"]().holes]
    found = all(any(hypot(hx - tx, hy - ty) < 0.01 for hx, hy in floor) for tx, ty in E.CAP_TIES)
    # the engine looks for the tie's holes in the clamp plate; here the can lies on the floor
    mine = [r for r in acc.checks if not r[0].startswith("a deck hole")]
    assert len(mine) == len(acc.checks) - 1
    mine.append(("a hole in the floor for the zip tie on each side", found, f"at {E.CAP_TIES}"))
    return [replace(acc, checks=mine, notes=acc.notes.replace("deck holes", "holes in the floor"))]
