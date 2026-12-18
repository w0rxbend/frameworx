"""raptor check | export | render | all | analyse  (the Stinger engine, building this design)."""

from pathlib import Path

from stinger.__main__ import main as engine_main

import raptor  # noqa: F401, I001 - configures the engine; must come before any other engine import

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    engine_main(root=ROOT, prog="raptor")


if __name__ == "__main__":
    main()
