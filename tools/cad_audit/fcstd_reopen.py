"""Standalone FreeCAD worker that reopens a .FCStd file and validates every Part::Feature solid.

Executed inside the native FreeCAD AppRun runtime:
    AppRun freecadcmd tools/cad_audit/fcstd_reopen.py <fcstd_path> <result_json_path>
    xvfb-run -a ... AppRun freecad tools/cad_audit/fcstd_reopen.py <fcstd_path> <result_json_path>
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any


def inspect_document(fcstd_path: str) -> dict[str, Any]:
    """Open a .FCStd file in FreeCAD, recompute it, and inspect every Part::Feature leaf."""
    import FreeCAD as App

    doc = App.openDocument(fcstd_path)
    try:
        doc.recompute()
        groups: list[str] = []
        null_objects: list[str] = []
        invalid_objects: list[str] = []
        zero_volume_objects: list[str] = []
        part_objects = 0
        total_volume_mm3 = 0.0

        for obj in doc.Objects:
            type_id = getattr(obj, "TypeId", "")
            if type_id == "App::DocumentObjectGroup" or obj.isDerivedFrom("App::DocumentObjectGroup"):
                groups.append(obj.Name)
                continue
            if not (type_id == "Part::Feature" or obj.isDerivedFrom("Part::Feature")):
                continue

            part_objects += 1
            shape = getattr(obj, "Shape", None)
            if shape is None or shape.isNull():
                null_objects.append(obj.Name)
                continue
            if not shape.isValid():
                invalid_objects.append(obj.Name)
            solids = getattr(shape, "Solids", ())
            vol = float(getattr(shape, "Volume", 0.0))
            if len(solids) < 1 or vol <= 0.0:
                zero_volume_objects.append(obj.Name)
            else:
                total_volume_mm3 += vol

        return {
            "fcstd_path": fcstd_path,
            "document_name": doc.Name,
            "total_objects": len(doc.Objects),
            "part_objects": part_objects,
            "groups": groups,
            "null_objects": null_objects,
            "invalid_objects": invalid_objects,
            "zero_volume_objects": zero_volume_objects,
            "total_volume_mm3": round(total_volume_mm3, 3),
            "gui": bool(getattr(App, "GuiUp", False)),
            "ok": not (null_objects or invalid_objects or zero_volume_objects) and part_objects > 0,
        }
    finally:
        App.closeDocument(doc.Name)


def _run_from_argv() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("usage: fcstd_reopen.py <fcstd_path> <result_json_path>")
    fcstd_path, result_json_path = sys.argv[-2], sys.argv[-1]
    out_path = Path(result_json_path)
    try:
        report = inspect_document(fcstd_path)
    except Exception as exc:
        report = {
            "fcstd_path": fcstd_path,
            "error": f"{type(exc).__name__}: {exc}",
            "ok": False,
        }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    os._exit(0)


# FreeCAD executes scripts with __name__ set to the file stem ("fcstd_reopen"), not "__main__".
if __name__ in ("__main__", Path(__file__).stem):
    _run_from_argv()
