#!/usr/bin/env python3
"""3D Parametric Design & CAD Verification Harness for frameworx.

Audits exported CNC, print, assembly, FreeCAD, fastener collision, and metadata freshness
invariants across one or more frames by combining each frame's locked uv environment with
the native FreeCAD AppRun runtime.

    python3 tools/cad_audit/audit.py griffin          # audit one frame
    python3 tools/cad_audit/audit.py --armor          # audit all 10 Armor Line frames
    python3 tools/cad_audit/audit.py --skip-freecad   # audit all frames without FreeCAD reopen
    python3 tools/cad_audit/audit.py griffin --json   # machine-readable JSON output
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORKER = HERE / "frame_worker.py"
FCSTD_REOPEN = HERE / "fcstd_reopen.py"
DEFAULT_FREECAD_APPRUN = Path.home() / ".cache" / "frameworx-freecad" / "squashfs-root" / "AppRun"

WORKER_TIMEOUT_S = 600
SHOWN = 6  # issues printed per file: a plate that was drawn anew differs in every hole

COLLECTION_ORDER = ("shell", "armor", "stinger", "tiger", "specials")


@dataclass(frozen=True)
class FrameInfo:
    slug: str
    path: Path
    package: str
    collection: str


def discover_frames(root: Path = ROOT) -> list[FrameInfo]:
    """Discover all frames under frames/*/frame.json in canonical collection order."""
    found: list[FrameInfo] = []
    frames_dir = root / "frames"
    if not frames_dir.is_dir():
        return found
    for d in sorted(frames_dir.iterdir()):
        meta_file = d / "frame.json"
        if not d.is_dir() or not meta_file.is_file():
            continue
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        slug = meta.get("slug") or d.name
        package = meta.get("package") or slug.replace("-", "_")
        collection = meta.get("collection") or ""
        found.append(FrameInfo(slug=slug, path=d, package=package, collection=collection))

    def sort_key(f: FrameInfo) -> tuple[int, str]:
        rank = COLLECTION_ORDER.index(f.collection) if f.collection in COLLECTION_ORDER else len(COLLECTION_ORDER)
        return (rank, f.slug)

    return sorted(found, key=sort_key)


def resolve_freecad_apprun() -> Path | None:
    env_val = os.environ.get("FREECAD_APPRUN", "").strip()
    if env_val:
        p = Path(env_val).expanduser()
        return p if p.is_file() else None
    return DEFAULT_FREECAD_APPRUN if DEFAULT_FREECAD_APPRUN.is_file() else None


def _run_fcstd_reopen(apprun: Path, fcstd_path: Path, result_path: Path) -> tuple[dict[str, Any] | None, str]:
    env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
    cmd = [str(apprun), "freecadcmd", str(FCSTD_REOPEN), str(fcstd_path), str(result_path)]
    result_path.unlink(missing_ok=True)
    run = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env, check=False)
    if result_path.is_file():
        return json.loads(result_path.read_text(encoding="utf-8")), ""

    # Fallback to GUI binary under xvfb-run when freecadcmd did not emit a report.
    xvfb = shutil.which("xvfb-run")
    if xvfb:
        cmd_gui = [
            xvfb,
            "-a",
            "-s",
            "-screen 0 1280x1024x24",
            str(apprun),
            "freecad",
            str(FCSTD_REOPEN),
            str(fcstd_path),
            str(result_path),
        ]
        result_path.unlink(missing_ok=True)
        run = subprocess.run(cmd_gui, capture_output=True, text=True, timeout=300, env=env, check=False)
        if result_path.is_file():
            return json.loads(result_path.read_text(encoding="utf-8")), ""

    tail = (run.stderr or run.stdout or "").strip().splitlines()[-5:]
    return None, f"FreeCAD exited {run.returncode} with no report: {' | '.join(tail)}"


def check_freecad(frame: FrameInfo, manifest_freecad: dict[str, Any] | None, skip: bool) -> dict[str, Any]:
    if skip:
        return {"ok": True, "skipped": "--skip-freecad specified"}

    asm_dir = frame.path / "exports" / "assembly"
    fcstd_files = sorted(asm_dir.glob("*.FCStd")) if asm_dir.is_dir() else []
    if not fcstd_files:
        if isinstance(manifest_freecad, dict) and "skipped" in manifest_freecad:
            return {"ok": True, "skipped": manifest_freecad["skipped"]}
        return {"ok": False, "issues": ["no exports/assembly/*.FCStd file found"]}

    apprun = resolve_freecad_apprun()
    if apprun is None:
        return {
            "ok": False,
            "issues": [f"FreeCAD AppRun not found at $FREECAD_APPRUN or {DEFAULT_FREECAD_APPRUN}"],
        }

    file_reports: list[dict[str, Any]] = []
    all_ok = True
    with tempfile.TemporaryDirectory(prefix=f"cad_audit_fc_{frame.slug}_") as td:
        for idx, fcstd in enumerate(fcstd_files):
            res_json = Path(td) / f"reopen_{idx}.json"
            data, err = _run_fcstd_reopen(apprun, fcstd, res_json)
            if data is None:
                all_ok = False
                file_reports.append({"file": fcstd.name, "ok": False, "issues": [err]})
                continue

            issues: list[str] = []
            if "error" in data:
                issues.append(str(data["error"]))
            else:
                if data.get("null_objects"):
                    issues.append(f"null shapes: {data['null_objects']}")
                if data.get("invalid_objects"):
                    issues.append(f"invalid shapes: {data['invalid_objects']}")
                if data.get("zero_volume_objects"):
                    issues.append(f"zero-volume solids: {data['zero_volume_objects']}")
                if data.get("part_objects", 0) <= 0:
                    issues.append("0 Part::Feature solids found")

                if isinstance(manifest_freecad, dict):
                    if "objects" in manifest_freecad:
                        expected = int(manifest_freecad["objects"])
                        actual = int(data.get("total_objects", -1))
                        if actual != expected:
                            issues.append(f"object count {actual} != manifest freecad.objects ({expected})")
                    elif "features" in manifest_freecad:
                        expected = int(manifest_freecad["features"])
                        actual = int(data.get("part_objects", -1))
                        if actual != expected:
                            issues.append(f"Part::Feature count {actual} != manifest freecad.features ({expected})")

            ok = not issues
            all_ok = all_ok and ok
            file_reports.append({**data, "file": fcstd.name, "ok": ok, "issues": issues})

    return {
        "ok": all_ok,
        "count": len(file_reports),
        "failed": sum(1 for r in file_reports if not r["ok"]),
        "files": file_reports,
    }


def not_compared(checks: dict[str, Any]) -> dict[str, list[str]]:
    """Section -> its files that open, but that no live part of the code was held against. Nothing is wrong with such a
    file and nothing is known about it either, so neither its section nor its frame may be called a pass."""
    out: dict[str, list[str]] = {}
    for name, data in checks.items():
        files = [f["file"] for f in data.get("files", ()) if f.get("ok") and f.get("compared") is False]
        if files:
            out[name] = files
    plates = checks.get("carbon_and_freshness", {}).get("plates")
    cut = [f["file"] for f in checks.get("dxf", {}).get("files", ())]
    if cut and plates == []:
        out["carbon_and_freshness"] = cut
    return out


def _verdict(ok: bool, left: Any) -> str:
    return "FAIL" if not ok else "SKIP" if left else "PASS"


def audit_one(frame: FrameInfo, *, skip_freecad: bool) -> dict[str, Any]:
    t0 = time.monotonic()
    venv_python = frame.path / ".venv" / "bin" / "python"
    if not venv_python.is_file():
        return {
            "slug": frame.slug,
            "package": frame.package,
            "ok": False,
            "elapsed_s": round(time.monotonic() - t0, 2),
            "error": f"missing frame virtualenv python at {venv_python} (run `just sync {frame.slug}`)",
            "checks": {},
        }

    with tempfile.TemporaryDirectory(prefix=f"cad_audit_{frame.slug}_") as td:
        out_json = Path(td) / "worker.json"
        cmd = [str(venv_python), str(WORKER), str(frame.path), frame.package, "--output", str(out_json)]
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=WORKER_TIMEOUT_S, check=False)
        except subprocess.TimeoutExpired:  # this frame fails, and the others are still audited
            return {
                "slug": frame.slug,
                "package": frame.package,
                "ok": False,
                "elapsed_s": round(time.monotonic() - t0, 2),
                "error": f"frame_worker gave no report within {WORKER_TIMEOUT_S} s",
                "checks": {},
            }
        if not out_json.is_file():
            tail = (run.stderr or run.stdout or "").strip().splitlines()[-10:]
            return {
                "slug": frame.slug,
                "package": frame.package,
                "ok": False,
                "elapsed_s": round(time.monotonic() - t0, 2),
                "error": f"frame_worker exited {run.returncode} with no report: {' | '.join(tail)}",
                "checks": {},
            }
        worker_report = json.loads(out_json.read_text(encoding="utf-8"))

    checks: dict[str, Any] = worker_report.get("checks", {})
    checks["freecad"] = check_freecad(frame, worker_report.get("manifest_freecad"), skip=skip_freecad)

    ordered_checks = {
        k: checks[k]
        for k in ("dxf", "step", "mesh", "freecad", "screw_collisions", "carbon_and_freshness")
        if k in checks
    }
    ok = all(sec.get("ok", False) for sec in ordered_checks.values())
    return {
        "slug": frame.slug,
        "package": frame.package,
        "collection": frame.collection,
        "ok": ok,
        "not_compared": not_compared(ordered_checks),
        "elapsed_s": round(time.monotonic() - t0, 2),
        "checks": ordered_checks,
    }


def _format_check_line(name: str, data: dict[str, Any], left: Sequence[str] = ()) -> list[str]:
    status = _verdict(data.get("ok"), left)
    if "skipped" in data:
        return [f"  SKIP  {name:20s}  {data['skipped']}"]

    detail = ""
    if name in ("dxf", "step", "mesh"):
        total = data.get("count", 0)
        failed = data.get("failed", 0)
        detail = f"{total - failed}/{total} files valid"
        placed = [f["solids_in_place"] for f in data.get("files", ()) if f.get("solids_in_place") is not None]
        if placed:
            detail += f", {sum(placed)} assembly solids in place"
    elif name == "freecad":
        files = data.get("files", [])
        if files and files[0].get("ok"):
            f0 = files[0]
            detail = (
                f"{f0['file']}: {f0['total_objects']} objects ({f0['part_objects']} Part::Feature, "
                f"{len(f0.get('groups', []))} groups, vol={f0['total_volume_mm3']:.0f} mm^3)"
            )
        else:
            detail = "; ".join(data.get("issues", ())) or f"{data.get('failed', 0)}/{data.get('count', 0)} failed"
    elif name == "screw_collisions":
        s2s = len(data.get("screw_to_screw_hits", ()))
        s2g = len(data.get("screw_to_gear_hits", ()))
        detail = (
            f"{data.get('fitted_screws', 0)} fitted screws vs {data.get('obstacles', 0)} obstacles: "
            f"{s2s} screw-screw, {s2g} screw-gear hit(s)"
        )
    elif name == "carbon_and_freshness":
        plates = data.get("plates", [])
        fresh = data.get("freshness", {})
        parts = [f"{len(plates)} plates"]
        if "live_carbon_mass_g" in fresh:
            parts.append(f"carbon {fresh['live_carbon_mass_g']:.1f}g")
        if "live_skin_mass_g" in fresh:
            parts.append(f"skin {fresh['live_skin_mass_g']:.1f}g")
        if "live_hardware_mass_g" in fresh:
            parts.append(f"hw {fresh['live_hardware_mass_g']:.1f}g")
        if "live_arm_freq_hz" in fresh:
            parts.append(f"arm {fresh['live_arm_freq_hz']:.1f}/{fresh['live_arm_torsion_hz']:.1f} Hz")
        if "live_lowest_mode_hz" in fresh:
            parts.append(f"arm {fresh['live_lowest_mode_hz']:.1f} Hz lowest, twist {fresh['live_twist_hz']:.1f} Hz")
        detail = ", ".join(parts)

    lines = [f"  {status}  {name:20s}  {detail}"]
    if left:
        lines.append(f"        - no live part to compare with: {', '.join(left)}")
    if not data.get("ok"):
        for issue in data.get("issues", ()):
            lines.append(f"        - {issue}")
        for frow in data.get("files", ()):
            if not frow.get("ok"):
                issues = frow.get("issues", ())
                for issue in issues[:SHOWN]:
                    lines.append(f"        - {frow.get('file')}: {issue}")
                if len(issues) > SHOWN:
                    lines.append(f"        - {frow.get('file')}: and {len(issues) - SHOWN} more (--json has them all)")
        for hit in data.get("screw_to_screw_hits", ()):
            lines.append(f"        - screw clash: {hit['a']} vs {hit['b']} ({hit['overlap_mm3']} mm^3)")
        for hit in data.get("screw_to_gear_hits", ()):
            lines.append(f"        - gear clash: {hit['screw']} vs {hit['obstacle']} ({hit['overlap_mm3']} mm^3)")
    return lines


def print_human_report(reports: list[dict[str, Any]]) -> None:
    for rep in reports:
        left = rep.get("not_compared", {})
        banner = _verdict(rep["ok"], left)
        print(f"[{banner}] {rep['slug']} ({rep['elapsed_s']:.2f}s)")
        if "error" in rep:
            print(f"  ERROR {rep['error']}")
            continue
        for name, data in rep.get("checks", {}).items():
            for line in _format_check_line(name, data, left.get(name, ())):
                print(line)
    passed = sum(1 for r in reports if r["ok"] and not r.get("not_compared"))
    skipped = sum(1 for r in reports if r["ok"]) - passed
    note = f", {skipped} skipped: files without a live part to compare with" if skipped else ""
    print(f"\nCAD audit summary: {passed}/{len(reports)} frame(s) passed{note}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Run the 3D Parametric Design & CAD Verification Harness.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("slugs", nargs="*", help="Frame slug(s) to audit (default: all frames)")
    ap.add_argument("--armor", action="store_true", help="Audit the 10 Armor Line frames")
    ap.add_argument("--skip-freecad", action="store_true", help="Skip native FreeCAD .FCStd reopen verification")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON report to stdout")
    args = ap.parse_args(argv)

    all_frames = discover_frames()
    by_slug = {f.slug: f for f in all_frames}

    selected: list[FrameInfo] = []
    if args.armor:
        selected.extend(f for f in all_frames if f.collection == "armor")
    if args.slugs:
        unknown = [s for s in args.slugs if s not in by_slug]
        if unknown:
            print(f"unknown frame slug(s): {', '.join(unknown)}", file=sys.stderr)
            return 2
        seen = {f.slug for f in selected}
        for s in args.slugs:
            if s not in seen:
                selected.append(by_slug[s])
                seen.add(s)
    elif not args.armor:
        selected = all_frames

    reports = [audit_one(frame, skip_freecad=args.skip_freecad) for frame in selected]
    all_ok = all(r["ok"] for r in reports)

    if args.as_json:
        print(json.dumps({"ok": all_ok, "frames": reports}, indent=2))
    else:
        print_human_report(reports)

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
