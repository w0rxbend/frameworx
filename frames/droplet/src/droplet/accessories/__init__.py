"""Droplet's printed parts. Every module exposes build() -> list[Accessory]."""

import importlib
from functools import lru_cache

from ..checks import overlap
from .base import Accessory, check  # noqa: F401

MODULES = ("shells", "camera_cradle", "pads", "antennas", "cap_cradle")


@lru_cache(maxsize=1)
def build_all() -> tuple:
    out = []
    for m in MODULES:
        for acc in importlib.import_module(f".{m}", __name__).build():
            acc.part.label = acc.name
            out.append(acc)
    return tuple(out)


def assembly() -> list:
    return [a for a in build_all() if a.in_assembly]


def grams(a: Accessory) -> float:
    """One piece, printed solid: an upper bound."""
    from ..checks import PETG, TPU

    return a.part.volume * (TPU if a.material.startswith("TPU") else PETG)


def placed() -> dict:
    """Every printed piece of the assembled aircraft by name."""
    return {name: part for a in assembly() for name, part in a.placed().items()}


@lru_cache(maxsize=1)
def clashes() -> tuple:
    placed_ = list(placed().items())
    return tuple(
        (na, nb, round(v, 2))
        for i, (na, pa) in enumerate(placed_)
        for nb, pb in placed_[i + 1 :]
        if (v := overlap(pa, pb)) > 1e-3
    )
