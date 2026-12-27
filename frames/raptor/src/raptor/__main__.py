"""raptor check | export | render | all | analyse  (the Stinger engine, building this design).

Two things are added to what the engine writes: the manifest says how each carbon part lies on its sheet, and
`analyse` ends with the arm on its supported root (raptor.analysis), because the engine's own figures are those of an
arm with a rigid one."""

import json
import sys
from pathlib import Path

from stinger.__main__ import main as engine_main

import raptor  # noqa: F401, I001 - configures the engine; must come before any other engine import
from raptor import analysis, sizing

ROOT = Path(__file__).resolve().parents[2]


def _folder() -> Path:
    args = sys.argv[1:]
    if "--out" in args:
        return Path(args[args.index("--out") + 1])
    given = [a.split("=", 1)[1] for a in args if a.startswith("--out=")]
    return Path(given[0]) if given else ROOT / "exports"


def _edit(path: Path, change) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def add_weave(manifest: dict) -> None:
    for row in manifest["carbon"]:
        row["weave_deg"] = sizing.WEAVE[row["part"]]
    manifest["weave"] = "weave_deg: the sheet's fibres, in degrees from the X axis of the part's own cut file"


def add_supported_root(result: dict) -> None:
    result["note"] = "beam and fea hold the arm rigidly at the edge of the plates; supported_root is the frame's figure"
    result["supported_root"] = analysis.data()


def main() -> None:
    code = 0
    try:
        engine_main(root=ROOT, prog="raptor")
    except SystemExit as stop:
        code = stop.code
    command = next((a for a in sys.argv[1:] if not a.startswith("-")), "")
    if command in ("export", "all"):
        _edit(_folder() / "manifest.json", add_weave)
    if command == "analyse":
        print(analysis.table())
        _edit(_folder() / "analysis" / "analysis.json", add_supported_root)
    sys.exit(code)


if __name__ == "__main__":
    main()
