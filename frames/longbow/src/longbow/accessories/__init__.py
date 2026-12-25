"""Longbow's printed parts. Every module exposes build() -> list[Accessory]."""

import importlib
from functools import lru_cache

from longbow.accessories.base import Accessory, check  # noqa: F401
from longbow.checks import overlap

MODULES = (
    "tail_trident",
    "camera_pod",
    "side_fairing",
    "motor_guard",
    "foot",
    "battery_pad",
    "li_ion_tray",
    "gps_mount",
    "gopro_mount",
    "wire_grommet",
)


@lru_cache(maxsize=1)
def build_all() -> tuple:
    out = []
    for m in MODULES:
        for acc in importlib.import_module(f"longbow.accessories.{m}").build():
            acc.part.label = acc.name
            out.append(acc)
    return tuple(out)


def assembly() -> list:
    return [a for a in build_all() if a.in_assembly]


def clashes() -> list:
    placed = []
    for a in assembly():
        placed += [(a.name if i == 0 else f"{a.name}#{i + 1}", p) for i, p in enumerate((a.part, *a.instances))]
    pairs = [(a, b) for i, a in enumerate(placed) for b in placed[i + 1 :]]
    # a part fitted instead of another is checked against everything that stays on
    for a in build_all():
        if not a.in_assembly:
            pairs += [((a.name, a.part), b) for b in placed if b[0].split("#")[0] not in a.replaces]
    return [[na, nb, round(v, 2)] for (na, pa), (nb, pb) in pairs if (v := overlap(pa, pb)) > 1e-3]
