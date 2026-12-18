"""hornet check | export | render | all  (the Stinger engine, building this design)."""

from pathlib import Path

from stinger.__main__ import main as engine_main

import hornet  # noqa: F401 - registers the design

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    engine_main(root=ROOT, prog="hornet")


if __name__ == "__main__":
    main()
