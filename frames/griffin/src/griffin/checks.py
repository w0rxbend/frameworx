"""Everything the frame promises, in the order it is built up. The `check` command prints every line, and one failure
fails the whole. Shared: the checks themselves stand beside what they check, in carbon.py, arm_module.py,
analysis.py, aircraft.py, printcheck.py and fastening.py."""

from collections.abc import Callable

from . import accessories as ACC
from . import aircraft as X
from . import arm_module as M
from . import carbon as C
from . import fastening as F

Row = tuple[str, bool, str]


def list_rows() -> list[Row]:
    """The lists that a builder orders and prints from, against the model."""
    hits, pressed = ACC.pairs()
    names = {d.name for d in X.prints()}
    mine = set(ACC.placed())
    drawn = {n for n in X.world() if n.startswith((*X.BODY_PRINTS, "shroud_", "boot_"))}
    odd = sorted(mine ^ drawn)
    return [
        F.hardware_row(),
        ("every print on the aircraft is on the print list", not odd, ", ".join(odd) or f"{len(names)} designs"),
        ("no two prints on the list run into each other", not hits, str(hits or f"{len(pressed)} pairs press")),
    ]


SECTIONS: dict[str, Callable[[], list[Row]]] = {
    "the carbon skeleton": C.checks,
    "the arms: shroud, boot, bolts, stiffness": lambda: M.checks(X.world()),
    "the whole aircraft": X.checks,
    "the lists": list_rows,
}


def every_check() -> dict[str, list[Row]]:
    return {name: run() for name, run in SECTIONS.items()}


def report(rows: list[Row]) -> bool:
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:66s} {detail}")
    return all(ok for _n, ok, _d in rows)
