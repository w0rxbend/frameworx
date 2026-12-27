"""Per-frame CAD verification worker executed inside a frame's locked uv virtualenv.

Usage:
    frames/<slug>/.venv/bin/python tools/cad_audit/frame_worker.py <frame_dir> <package> --output <result.json>
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, pairwise
from pathlib import Path
from typing import Any

import assembly_match
import cut_match
import mesh_checks

CARBON_DEFAULT = 1.55e-3
PETG_DEFAULT = 1.27e-3
TPU_DEFAULT = 1.21e-3
POLYCARBONATE = 1.2e-3
OVERLAP_EPS = 1e-3
DXF_SNAP_MM = 0.01
DXF_DEGEN_EPS = 1e-6
DXF_FLAT_MM = 0.005  # how far a curve of a cut file may leave the polygon it is measured as
SHEET_MATERIALS = ("Carbon", "Polycarbonate")  # accessories cut from sheet: they have a cut file as well


def _try_import(name: str) -> Any | None:
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # Only swallow when the requested frame submodule itself does not exist.
        if exc.name == name or (exc.name and name.startswith(exc.name)):
            return None
        raise


def _resolve(package: str, engine: str, names: tuple[str, ...], attr: str) -> Any | None:
    """The first module of the frame, or of the engine it is built on, that has `attr`. A design on the Stinger engine
    keeps its plates and accessories in the engine's modules; importing the design has configured them by then."""
    importlib.import_module(package)
    for pkg in dict.fromkeys((package, engine)):
        for name in names:
            module = _try_import(f"{pkg}.{name}")
            if module is not None and hasattr(module, attr):
                return module
    return None


def _engine_of(package: str, meta: dict[str, Any]) -> str:
    """frame.json names the engine's package, or says "standalone" (or "engine", for the engine itself)."""
    engine = meta.get("engine") or "standalone"
    return package if engine in ("standalone", "engine") else engine


@dataclass(frozen=True)
class LivePlate:
    """A cut part of a frame that has no geometry.PLATES, in the shape the checks expect of a plate."""

    face: Any
    thickness: float
    count: int
    stem: str
    body: Any

    def solid(self) -> Any:
        return self.body


def _sheet_plates(module: Any) -> dict[str, LivePlate]:
    """The plates of a frame.py with SHEETS, a name -> maker table: the Stinger engine's, and Tiger Beetle's own.
    A sheet draws its face when asked, and its file says how many of it there are only when it is more than one."""
    out = {}
    for name, make in getattr(module, "SHEETS", {}).items():
        sheet = make()
        copies = f"_x{sheet.count}" if sheet.count > 1 else ""
        stem = f"{name}_{sheet.thickness:g}mm{copies}"
        out[name] = LivePlate(sheet.face(), sheet.thickness, sheet.count, stem, sheet.solid())
    return out


def _insert_plates(acc_items: list[Any], bedded: dict[str, Any]) -> dict[str, LivePlate]:
    """File stem -> plate, for the accessories that are cut from sheet: their cut file shows the face they lie on."""
    out = {}
    for item in acc_items:
        if not item.material.startswith(SHEET_MATERIALS):
            continue
        body = bedded[item.name]
        down = [f for f in body.faces() if abs(f.center().Z) < 1e-4 and f.normal_at().Z < -0.999]
        if down:
            face, thickness = max(down, key=_area), round(float(body.bounding_box().size.Z), 3)
            stem = f"{item.name}_{thickness:g}mm"
            out[stem] = LivePlate(face, thickness, item.qty, stem, body)
    return out


def _area(face: Any) -> float:
    """mm2, integrated until it settles: the usual area is far off on a face with one long spline for an outline."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps

    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face.wrapped, props, 1e-6)
    return abs(float(props.Mass()))


def _face_loops(face: Any) -> list[cut_match.Loop]:
    """The outline and the openings of a live plate, as the file ought to have them."""
    from build123d import Face

    out = []
    for wire in face.wires():
        bb = wire.bounding_box()
        out.append(cut_match.Loop((bb.min.X, bb.min.Y), (bb.max.X, bb.max.Y), _area(Face(wire))))
    return out


def _file_loops(modelspace: Any) -> list[cut_match.Loop]:
    """The closed loops of a cut file, from its curves drawn as fine polygons."""
    from ezdxf import path

    loops, chains = [], []
    for ent in modelspace:
        if ent.dxftype() not in ("LINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE", "LWPOLYLINE", "POLYLINE"):
            continue
        points = [(p.x, p.y) for p in path.make_path(ent).flattening(DXF_FLAT_MM)]
        if len(points) < 2:
            continue
        shut = ent.dxftype() != "LINE" and math.dist(points[0], points[-1]) <= DXF_SNAP_MM
        if shut and sum(math.dist(a, b) for a, b in pairwise(points)) > 2 * DXF_SNAP_MM:
            loops.append(cut_match.loop_of(points))
        else:
            chains.append(points)
    return loops + cut_match.join(chains, DXF_SNAP_MM)


def _cut_face(plate: Any) -> Any:
    """What the cut file shows: a plate may be turned on the sheet, away from how it sits on the aircraft."""
    return plate.cut_face if hasattr(plate, "cut_face") else plate.face


def _plate_stem(key: str, plate: Any) -> str:
    return plate.stem if hasattr(plate, "stem") else f"{key}_{plate.thickness:g}mm_x{plate.count}"


def _bbox_max_diff_2d(
    min_x: float,
    min_y: float,
    max_x: float,
    max_y: float,
    ref_bb: Any,
) -> float:
    return max(
        abs(min_x - ref_bb.min.X),
        abs(min_y - ref_bb.min.Y),
        abs(max_x - ref_bb.max.X),
        abs(max_y - ref_bb.max.Y),
    )


def _bbox_max_diff_3d(bb_a: Any, bb_b: Any) -> float:
    return max(
        abs(bb_a.min.X - bb_b.min.X),
        abs(bb_a.max.X - bb_b.max.X),
        abs(bb_a.min.Y - bb_b.min.Y),
        abs(bb_a.max.Y - bb_b.max.Y),
        abs(bb_a.min.Z - bb_b.min.Z),
        abs(bb_a.max.Z - bb_b.max.Z),
    )


def _parse_first_number(text: str, unit_re: str) -> float | None:
    m = re.search(rf"(\d+(?:\.\d+)?)\s*{unit_re}", text)
    return float(m.group(1)) if m else None


def _parse_last_number(text: str, unit_re: str) -> float | None:
    matches = re.findall(rf"(\d+(?:\.\d+)?)\s*{unit_re}", text)
    return float(matches[-1]) if matches else None


def _build_plate_lookup(geo: Any, sheets: Any, manifest: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (by_key, by_stem) maps of live Plate objects from geometry.PLATES, or from frame.SHEETS without it."""
    by_key: dict[str, Any] = {}
    by_stem: dict[str, Any] = {}
    if geo is not None and hasattr(geo, "PLATES"):
        live = {key: make() for key, make in geo.PLATES.items()}
    else:
        live = _sheet_plates(sheets)
    for key, plate in live.items():
        by_key[key] = plate
        by_stem[_plate_stem(key, plate)] = plate
    for row in manifest.get("carbon", ()):
        part = row.get("part")
        stem = row.get("file")
        if part in by_key and stem:
            by_stem[stem] = by_key[part]
    return by_key, by_stem


def _build_print_lookup(acc: Any) -> tuple[list[Any], dict[str, Any]]:
    """Return (accessories_list, name -> bedded Part)."""
    if acc is None or not hasattr(acc, "build_all"):
        return [], {}
    items = list(acc.build_all())
    # some frames keep it in accessories/base.py, the Stinger engine and Tiger Beetle on the module itself
    lay_on_bed = getattr(getattr(acc, "base", None), "lay_on_bed", None) or getattr(acc, "lay_on_bed", None)
    bedded: dict[str, Any] = {}
    for item in items:
        if lay_on_bed is not None:
            bedded[item.name] = lay_on_bed(item.part, item.bed)
        else:
            bedded[item.name] = item.part
    return items, bedded


def _bed_frame_parts(geo: Any, exports: Path, bedded: dict[str, Any]) -> dict[str, Any]:
    """The parts of the frame itself that are printed (an all-printed frame has no plates), lying as they print."""
    folder = exports / "print" / "step"
    if geo is None or not hasattr(geo, "parts") or not folder.exists():
        return {}
    stems = {p.stem for p in folder.glob("*.step")} - bedded.keys()
    if not stems:
        return {}
    out = {}
    for name, part in geo.parts().items():
        if name in stems:
            low = part.bounding_box().min.Z
            out[name] = geo.bedded(name, part) if hasattr(geo, "bedded") else part.translate((0, 0, -low))
    return out


def _snap_node(nodes: list[tuple[float, float]], pt: tuple[float, float]) -> int:
    for idx, (nx, ny) in enumerate(nodes):
        if math.hypot(pt[0] - nx, pt[1] - ny) <= DXF_SNAP_MM:
            return idx
    nodes.append(pt)
    return len(nodes) - 1


def _cuts_carbon(plates_by_key: dict[str, Any], geo: Any, manifest: dict[str, Any], exports: Path) -> bool:
    """A frame has no cut files only if nothing says otherwise: not the code, the manifest or the folder."""
    declared = plates_by_key or getattr(geo, "SHEETS", None) or getattr(geo, "PLATES", None)
    return bool(declared or not manifest or manifest.get("carbon") or (exports / "cnc").exists())


def _check_dxf(exports: Path, plates_by_stem: dict[str, Any]) -> tuple[dict[str, Any], dict[str, int]]:
    import ezdxf
    import ezdxf.bbox

    cnc_dir = exports / "cnc"
    dxf_files = sorted(cnc_dir.glob("*.dxf")) if cnc_dir.exists() else []
    results: list[dict[str, Any]] = []
    loops_by_stem: dict[str, int] = {}
    all_ok = bool(dxf_files)

    for path in dxf_files:
        issues: list[str] = []
        try:
            doc = ezdxf.readfile(str(path))
            msp = doc.modelspace()
        except Exception as exc:
            all_ok = False
            results.append({"file": path.name, "ok": False, "issues": [f"parse error: {exc}"]})
            continue

        entity_count = len(msp)
        if entity_count == 0:
            issues.append("0 entities in modelspace")

        direct_closed = 0
        degenerate = 0
        open_segments: list[tuple[tuple[float, float], tuple[float, float]]] = []

        for ent in msp:
            etype = ent.dxftype()
            if etype == "CIRCLE":
                if float(ent.dxf.radius) <= DXF_DEGEN_EPS:
                    degenerate += 1
                else:
                    direct_closed += 1
            elif etype == "ELLIPSE":
                maj = ent.dxf.major_axis
                if math.hypot(maj.x, maj.y) <= DXF_DEGEN_EPS:
                    degenerate += 1
                else:
                    span = abs(float(ent.dxf.end_param) - float(ent.dxf.start_param))
                    if span >= 2.0 * math.pi - 1e-4:
                        direct_closed += 1
                    else:
                        sp, ep = ent.start_point, ent.end_point
                        open_segments.append(((sp.x, sp.y), (ep.x, ep.y)))
            elif etype == "LINE":
                sp, ep = ent.dxf.start, ent.dxf.end
                if math.hypot(ep.x - sp.x, ep.y - sp.y) <= DXF_DEGEN_EPS:
                    degenerate += 1
                else:
                    open_segments.append(((sp.x, sp.y), (ep.x, ep.y)))
            elif etype == "ARC":
                sp, ep = ent.start_point, ent.end_point
                sweep = (float(ent.dxf.end_angle) - float(ent.dxf.start_angle)) % 360.0
                if float(ent.dxf.radius) <= DXF_DEGEN_EPS or sweep <= DXF_DEGEN_EPS:
                    degenerate += 1
                else:
                    open_segments.append(((sp.x, sp.y), (ep.x, ep.y)))
            elif etype == "LWPOLYLINE":
                pts = [(float(p[0]), float(p[1])) for p in ent.get_points("xy")]
                if len(pts) < 2:
                    degenerate += 1
                    continue
                for a, b in pairwise(pts):
                    if math.hypot(b[0] - a[0], b[1] - a[1]) <= DXF_DEGEN_EPS:
                        degenerate += 1
                is_closed = bool(ent.closed) or (
                    len(pts) >= 3 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= DXF_SNAP_MM
                )
                if is_closed:
                    direct_closed += 1
                else:
                    open_segments.append((pts[0], pts[-1]))
            elif etype == "POLYLINE":
                pts = [(float(v.dxf.location.x), float(v.dxf.location.y)) for v in ent.vertices]
                if len(pts) < 2:
                    degenerate += 1
                    continue
                for a, b in pairwise(pts):
                    if math.hypot(b[0] - a[0], b[1] - a[1]) <= DXF_DEGEN_EPS:
                        degenerate += 1
                is_closed = bool(ent.is_closed) or (
                    len(pts) >= 3 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= DXF_SNAP_MM
                )
                if is_closed:
                    direct_closed += 1
                else:
                    open_segments.append((pts[0], pts[-1]))
            elif etype == "SPLINE":
                pts = [(float(p.x), float(p.y)) for p in ent.flattening(0.05)]
                length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in pairwise(pts))
                if len(pts) < 2 or length <= DXF_DEGEN_EPS:
                    degenerate += 1
                elif bool(ent.closed) or math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= DXF_SNAP_MM:
                    direct_closed += 1
                else:
                    open_segments.append((pts[0], pts[-1]))

        # Snap open curve endpoints within DXF_SNAP_MM to test loop closure.
        nodes: list[tuple[float, float]] = []
        adj: dict[int, list[int]] = defaultdict(list)

        for p0, p1 in open_segments:
            u = _snap_node(nodes, p0)
            v = _snap_node(nodes, p1)
            adj[u].append(v)
            adj[v].append(u)

        open_vertices = sum(1 for nbrs in adj.values() if len(nbrs) % 2 != 0)
        seen: set[int] = set()
        graph_loops = 0
        for u in adj:
            if u in seen:
                continue
            graph_loops += 1
            stack = [u]
            while stack:
                cur = stack.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                stack.extend(adj[cur])

        closed_loops = direct_closed + graph_loops
        loops_by_stem[path.stem] = closed_loops

        if degenerate > 0:
            issues.append(f"{degenerate} zero-length/degenerate entity(ies)")
        if open_vertices > 0:
            issues.append(f"{open_vertices} open (odd-degree) loop endpoint(s)")

        bbox_diff_mm: float | None = None
        ext = ezdxf.bbox.extents(msp)
        if not ext.has_data:
            issues.append("DXF has empty bounding box")
        else:
            plate = plates_by_stem.get(path.stem)
            if plate is not None:
                pbb = _cut_face(plate).bounding_box()
                bbox_diff_mm = round(
                    _bbox_max_diff_2d(ext.extmin.x, ext.extmin.y, ext.extmax.x, ext.extmax.y, pbb),
                    4,
                )
                if bbox_diff_mm > 0.5:
                    issues.append(f"bbox diff {bbox_diff_mm:.3f} mm > 0.5 mm vs the live plate")
                issues.extend(cut_match.compare(_face_loops(_cut_face(plate)), _file_loops(msp)))

        ok = not issues
        all_ok = all_ok and ok
        results.append(
            {
                "file": path.name,
                "entities": entity_count,
                "closed_loops": closed_loops,
                "degenerate": degenerate,
                "open_vertices": open_vertices,
                "bbox_diff_mm": bbox_diff_mm,
                "compared": path.stem in plates_by_stem,
                "ok": ok,
                "issues": issues,
            }
        )

    summary = {
        "ok": all_ok,
        "count": len(results),
        "failed": sum(1 for r in results if not r["ok"]),
        "files": results,
    }
    if not dxf_files:
        summary["issues"] = ["no exports/cnc/*.dxf files found"]
    return summary, loops_by_stem


def _printed_in_place(acc: Any) -> dict[str, Any]:
    """Every printed piece of the assembled aircraft, by name."""
    if acc is None:
        return {}
    if hasattr(acc, "placed"):
        return dict(acc.placed())
    if not hasattr(acc, "assembly"):
        return {}
    return {
        a.name if i == 0 else f"{a.name}_{i + 1}": part
        for a in acc.assembly()
        for i, part in enumerate((a.part, *a.instances))
    }


def _converged(shape: Any) -> tuple[float, tuple[float, float, float]]:
    """Volume and centre of mass, integrated until they settle.

    The kernel's usual volume samples each face at a fixed number of points. On a flat face with a long spline for an
    outline that can be wrong by half, and by another amount after a STEP round trip of the very same face. This takes
    up to a minute for a large free-form skin, so it is used only where two usual volumes disagree.
    """
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps

    props = GProp_GProps()
    if BRepGProp.VolumePropertiesGK_s(shape.wrapped, props, 1e-4, False, True, True, False, False) < 0:
        raise RuntimeError("the kernel could not integrate the volume")
    c = props.CentreOfMass()
    return float(props.Mass()), (c.X(), c.Y(), c.Z())


def _solids(parts: dict[str, Any]) -> list[tuple[str, Any]]:
    out = []
    for name, part in parts.items():
        solids = part.solids()
        out.extend((name if len(solids) == 1 else f"{name} [{i + 1}]", s) for i, s in enumerate(solids))
    return out


def _solid_row(name: str, solid: Any, converged: bool = False) -> assembly_match.SolidRow:
    from build123d import CenterOf

    if converged:
        volume, centre = _converged(solid)
    else:
        volume, centre = float(solid.volume), tuple(solid.center(CenterOf.MASS))
    bb = solid.bounding_box()
    return assembly_match.SolidRow(name, volume, centre, tuple(bb.min), tuple(bb.max))


def _compare_solids(live: list[tuple[str, Any]], found: list[tuple[str, Any]]) -> tuple[Any, float, float]:
    """Pair the solids of a file with the live ones; also the volume of either side. Solids without a partner are
    measured again, more exactly, before they are called wrong; a file with too few or too many is wrong either way."""
    a, b = [_solid_row(*s) for s in live], [_solid_row(*s) for s in found]
    rep = assembly_match.compare(a, b)
    if rep.issues and len(live) == len(found):
        for i in rep.live_left:
            a[i] = _solid_row(*live[i], converged=True)
        for j in rep.found_left:
            b[j] = _solid_row(*found[j], converged=True)
        again = assembly_match.compare([a[i] for i in rep.live_left], [b[j] for j in rep.found_left])
        rep = assembly_match.MatchReport(rep.matched + again.matched, max(rep.worst_mm, again.worst_mm), again.issues)
    return rep, sum(r.volume for r in a), sum(r.volume for r in b)


def _live_assemblies(geo: Any, acc: Any, gear: Any, fastening: Any, hardware: Any) -> dict[str, list[dict[str, Any]]]:
    """What each assembly file must hold: "frame" and "complete", each a list of the contents that are allowed.

    A frame with accessories.placed() exports its fitted screws and leaves the electronics out. The older frames have
    no screws in the file, and their electronics are in it as a whole or not at all.
    """
    if geo is None or not hasattr(geo, "parts"):
        return {}
    # the groups keep apart what has the same name in two of them: an export that merges the names loses a part
    frame = dict(geo.parts())
    complete = {**frame, **{f"print {n}": p for n, p in _printed_in_place(acc).items()}}
    allowed = [complete]
    if acc is None or hasattr(acc, "placed"):
        if hasattr(fastening, "screws") and hasattr(hardware, "body"):
            screws = {f"screw {s.name}": hardware.body(s) for s in fastening.screws() if not s.alt}
            allowed = [{**complete, **screws}]
    elif hasattr(gear, "build"):
        electronics = {f"gear {n}": e[0] if isinstance(e, tuple) else e for n, e in gear.build().items()}
        allowed.append({**complete, **electronics})
    return {"frame": [frame], "complete": allowed}


def _check_step(
    exports: Path,
    plates_by_stem: dict[str, Any],
    bedded_by_name: dict[str, Any],
    geo: Any,
    acc: Any,
    fastening: Any,
    hardware: Any,
    gear: Any = None,
) -> dict[str, Any]:
    from build123d import import_step

    results: list[dict[str, Any]] = []
    all_ok = True

    def check_single(path: Path, category: str, live_solid: Any | None) -> None:
        nonlocal all_ok
        issues: list[str] = []
        try:
            imp = import_step(str(path))
            solids = imp.solids()
        except Exception as exc:
            all_ok = False
            results.append(
                {
                    "file": str(path.relative_to(exports)),
                    "category": category,
                    "ok": False,
                    "issues": [str(exc)],
                }
            )
            return

        if len(solids) != 1:
            issues.append(f"expected 1 solid, got {len(solids)}")
        invalid = sum(1 for s in solids if not s.is_valid)
        if invalid > 0:
            issues.append(f"{invalid} invalid solid(s)")

        imp_vol = float(sum(s.volume for s in solids))
        vol_diff_pct: float | None = None
        bbox_diff_mm: float | None = None
        if live_solid is not None and len(solids) == 1:
            live_vol = float(live_solid.volume)
            abs_diff = abs(imp_vol - live_vol)
            rel_diff = abs_diff / max(abs(live_vol), 1e-9)
            if abs_diff > 2.0 and rel_diff > 0.005:
                imp_vol, live_vol = _converged(solids[0])[0], _converged(live_solid)[0]
                abs_diff = abs(imp_vol - live_vol)
                rel_diff = abs_diff / max(abs(live_vol), 1e-9)
            vol_diff_pct = round(rel_diff * 100.0, 4)
            if abs_diff > 2.0 and rel_diff > 0.005:
                issues.append(f"volume diff {abs_diff:.2f} mm^3 ({vol_diff_pct:.3f}%) exceeds 0.5% / 2.0 mm^3")
            bbox_diff_mm = round(_bbox_max_diff_3d(solids[0].bounding_box(), live_solid.bounding_box()), 4)
            if bbox_diff_mm > 0.25:
                issues.append(f"bbox diff {bbox_diff_mm:.4f} mm > 0.25 mm")

        ok = not issues
        all_ok = all_ok and ok
        results.append(
            {
                "file": str(path.relative_to(exports)),
                "category": category,
                "solids": len(solids),
                "volume_mm3": round(imp_vol, 2),
                "vol_diff_pct": vol_diff_pct,
                "bbox_diff_mm": bbox_diff_mm,
                "compared": live_solid is not None,
                "ok": ok,
                "issues": issues,
            }
        )

    cnc_dir = exports / "cnc"
    if cnc_dir.exists():
        for path in sorted(cnc_dir.glob("*.step")):
            plate = plates_by_stem.get(path.stem)
            check_single(path, "cnc", plate.solid() if plate is not None else None)

    print_step_dir = exports / "print" / "step"
    if print_step_dir.exists():
        for path in sorted(print_step_dir.glob("*.step")):
            check_single(path, "print", bedded_by_name.get(path.stem))

    # Assembly STEP files (*_frame.step and *_complete.step)
    asm_dir = exports / "assembly"
    live = {
        kind: [_solids(parts) for parts in allowed]
        for kind, allowed in _live_assemblies(geo, acc, gear, fastening, hardware).items()
    }

    if asm_dir.exists():
        for path in sorted(asm_dir.glob("*.step")):
            if not (path.name.endswith("_frame.step") or path.name.endswith("_complete.step")):
                continue
            issues: list[str] = []
            try:
                imp = import_step(str(path))
                solids = imp.solids()
            except Exception as exc:
                all_ok = False
                results.append(
                    {"file": str(path.relative_to(exports)), "category": "assembly", "ok": False, "issues": [str(exc)]}
                )
                continue

            if not solids:
                issues.append("0 solids in assembly STEP")
            invalid = sum(1 for s in solids if not s.is_valid)
            if invalid > 0:
                issues.append(f"{invalid} invalid solid(s)")
            imp_vol = float(sum(s.volume for s in solids))
            allowed = live.get("frame" if path.name.endswith("_frame.step") else "complete", [])
            vol_diff_pct: float | None = None
            position: assembly_match.MatchReport | None = None
            if allowed:
                # the contents with the nearest number of solids; every one of them must then be there, and in place
                expected = min(allowed, key=lambda rows: abs(len(rows) - len(solids)))
                position, expected_vol, imp_vol = _compare_solids(expected, _solids({path.stem: imp}))
                rel_diff = abs(imp_vol - expected_vol) / max(expected_vol, 1e-9)
                vol_diff_pct = round(rel_diff * 100.0, 4)
                if rel_diff > 0.005:
                    issues.append(f"assembly volume diff {vol_diff_pct:.3f}% > 0.5%")
                issues.extend(position.issues)

            ok = not issues
            all_ok = all_ok and ok
            results.append(
                {
                    "file": str(path.relative_to(exports)),
                    "category": "assembly",
                    "solids": len(solids),
                    "volume_mm3": round(imp_vol, 2),
                    "vol_diff_pct": vol_diff_pct,
                    "solids_in_place": position.matched if position is not None else None,
                    "position_diff_mm": round(position.worst_mm, 4) if position is not None else None,
                    "compared": bool(allowed),
                    "ok": ok,
                    "issues": issues,
                }
            )

    if not results:
        all_ok = False
    return {
        "ok": all_ok,
        "count": len(results),
        "failed": sum(1 for r in results if not r["ok"]),
        "files": results,
    }


def _check_meshes(
    exports: Path,
    plates_by_stem: dict[str, Any],
    bedded_by_name: dict[str, Any],
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    all_ok = True

    def inspect_mesh(path: Path, category: str, live_solid: Any | None, is_print: bool) -> None:
        nonlocal all_ok
        issues: list[str] = []
        try:
            rep = (
                mesh_checks.analyze_stl_file(path)
                if path.suffix.lower() == ".stl"
                else mesh_checks.analyze_3mf_file(path)
            )
        except Exception as exc:
            all_ok = False
            results.append(
                {"file": str(path.relative_to(exports)), "category": category, "ok": False, "issues": [str(exc)]}
            )
            return

        issues.extend(rep.issues)
        vol_diff_pct: float | None = None
        if live_solid is not None:
            brep_vol = float(live_solid.volume)
            vol_ok, abs_diff, rel_diff = mesh_checks.check_volume_match(rep.signed_volume_mm3, brep_vol)
            if not vol_ok:
                brep_vol = _converged(live_solid)[0]
                vol_ok, abs_diff, rel_diff = mesh_checks.check_volume_match(rep.signed_volume_mm3, brep_vol)
            vol_diff_pct = round(rel_diff * 100.0, 4)
            if not vol_ok:
                issues.append(
                    f"mesh volume {rep.signed_volume_mm3:.1f} vs B-Rep {brep_vol:.1f} mm^3 "
                    f"(diff {abs_diff:.1f} mm^3 / {vol_diff_pct:.2f}% > 1.5% & 5.0 mm^3)"
                )
        if is_print:
            issues.extend(mesh_checks.check_print_bed(rep, z_tol=0.08, bed_xy=220.0))

        ok = not issues
        all_ok = all_ok and ok
        row = rep.to_dict()
        row.update(
            {
                "file": str(path.relative_to(exports)),
                "category": category,
                "vol_diff_pct": vol_diff_pct,
                "compared": live_solid is not None,
                "ok": ok,
                "issues": issues,
            }
        )
        results.append(row)

    cnc_dir = exports / "cnc"
    if cnc_dir.exists():
        for path in sorted(cnc_dir.glob("*.stl")):
            plate = plates_by_stem.get(path.stem)
            inspect_mesh(path, "cnc_stl", plate.solid() if plate is not None else None, is_print=False)

    print_stl_dir = exports / "print" / "stl"
    if print_stl_dir.exists():
        for path in sorted(print_stl_dir.glob("*.stl")):
            inspect_mesh(path, "print_stl", bedded_by_name.get(path.stem), is_print=True)

    print_3mf_dir = exports / "print" / "3mf"
    if print_3mf_dir.exists():
        for path in sorted(print_3mf_dir.glob("*.3mf")):
            inspect_mesh(path, "print_3mf", bedded_by_name.get(path.stem), is_print=True)

    if not results:
        all_ok = False
    return {
        "ok": all_ok,
        "count": len(results),
        "failed": sum(1 for r in results if not r["ok"]),
        "files": results,
    }


def _check_screw_collisions(fastening: Any, hardware: Any, gear: Any, params: Any) -> dict[str, Any]:
    if fastening is None or hardware is None or not hasattr(fastening, "screws") or not hasattr(hardware, "body"):
        return {"ok": True, "skipped": "frame has no fastening.py + hardware.py"}

    fitted = [(s, hardware.body(s)) for s in fastening.screws() if not s.alt]
    overlap = hardware.overlap

    screw_hits: list[dict[str, Any]] = []
    for (sa, ba), (sb, bb) in combinations(fitted, 2):
        vol = overlap(ba, bb)
        if vol > OVERLAP_EPS:
            screw_hits.append({"a": sa.name, "b": sb.name, "overlap_mm3": round(vol, 3)})

    obstacles: dict[str, Any] = {}
    if gear is not None and hasattr(gear, "build"):
        for name, entry in gear.build().items():
            solid = entry[0] if isinstance(entry, tuple) else entry
            if name.startswith(("motor_screws", "camera", "prop_")):
                continue
            obstacles[name] = solid
        if hasattr(gear, "camera_sweep"):
            obstacles["camera"] = gear.camera_sweep()
        elif "camera" in gear.build():
            entry = gear.build()["camera"]
            obstacles["camera"] = entry[0] if isinstance(entry, tuple) else entry
        if params is not None and hasattr(params, "MOTORS") and hasattr(gear, "keepout"):
            for quad, xy in params.MOTORS.items():
                obstacles[f"prop_{quad}"] = gear.keepout(xy)
        else:
            for name, entry in gear.build().items():
                if name.startswith("prop_"):
                    obstacles[name] = entry[0] if isinstance(entry, tuple) else entry

    gear_hits: list[dict[str, Any]] = []
    for s, b in fitted:
        for gname, gsolid in obstacles.items():
            if s.thread == "device" and gname == s.into:
                continue
            vol = overlap(b, gsolid)
            if vol > OVERLAP_EPS:
                gear_hits.append({"screw": s.name, "obstacle": gname, "overlap_mm3": round(vol, 3)})

    ok = not screw_hits and not gear_hits
    return {
        "ok": ok,
        "fitted_screws": len(fitted),
        "obstacles": len(obstacles),
        "screw_to_screw_hits": screw_hits,
        "screw_to_gear_hits": gear_hits,
    }


def _bolt_holes(*modules: Any) -> list[float]:
    """The diameters of the frame's bolt holes, M2 to M4, from whichever of its modules names them."""
    return sorted({float(getattr(m, a)) for m in modules for a in ("D_M2", "D_M3", "D_M4") if hasattr(m, a)})


def _print_density(material: str, petg: float, tpu: float) -> float:
    """g / mm3 of a printed part, or of an insert that is cut from sheet and listed with the prints."""
    if material.startswith("Carbon"):
        return CARBON_DEFAULT
    if material.startswith("Polycarbonate"):
        return POLYCARBONATE
    return tpu if material.startswith("TPU") else petg


def _modes_freshness(
    study: dict[str, Any],
    analysis: Any,
    manifest: dict[str, Any],
    studies_path: Path,
    spec_mode: Any,
) -> tuple[dict[str, Any], list[str]]:
    """The arms of a frame that gives a table of modes (modes_hz) and a hover band instead of one frequency."""
    issues: list[str] = []
    modes = {name: float(hz) for name, hz in study["modes_hz"].items()}
    lowest = min(modes.values())
    live = {**{f"modes_hz {n}": hz for n, hz in modes.items()}, "twist_hz": float(study["twist_hz"])}
    gate_ok, gate_text = analysis.mode_ok(lowest, study["hover_frame_g"])
    if not gate_ok:
        issues.append(f"live lowest arm mode fails the frame's own gate: {gate_text}")
    if live["twist_hz"] < float(analysis.TWIST_MIN):
        issues.append(f"live twist_hz={live['twist_hz']:.1f} Hz < {float(analysis.TWIST_MIN):g} Hz")

    sources = {"manifest": manifest}
    if studies_path.exists():
        sources["studies.json"] = json.loads(studies_path.read_text(encoding="utf-8"))
    else:
        issues.append("missing exports/analysis/studies.json")
    for where, data in sources.items():
        said = {f"modes_hz {n}": float(hz) for n, hz in (data.get("modes_hz") or {}).items()}
        if "twist_hz" in data:
            said["twist_hz"] = float(data["twist_hz"])
        for name in sorted(live.keys() | said.keys()):
            a, b = said.get(name), live.get(name)
            if a is None or b is None or abs(a - b) > 0.5:
                issues.append(f"{where} {name}={a} disagrees with live {b} Hz")
    if isinstance(spec_mode, str):
        f_mode = _parse_first_number(spec_mode, "Hz")
        if f_mode is not None and abs(f_mode - lowest) > 1.0:
            issues.append(f"frame.json Arm first mode={f_mode:g} Hz disagrees with live {lowest:.1f} Hz")
    fresh = {"live_modes_hz": modes, "live_lowest_mode_hz": round(lowest, 2), "live_twist_hz": live["twist_hz"]}
    return fresh, issues


def _check_carbon_and_freshness(
    frame_dir: Path,
    exports: Path,
    manifest: dict[str, Any],
    meta: dict[str, Any],
    plates_by_key: dict[str, Any],
    dxf_loops_by_stem: dict[str, int],
    acc_items: list[Any],
    params: Any,
    checks: Any,
    analysis: Any,
    acc: Any,
    fastening: Any,
    carbon: Any = None,
    study: dict[str, Any] | None = None,
) -> dict[str, Any]:
    issues: list[str] = []
    plate_rows: list[dict[str, Any]] = []

    if params is not None and hasattr(params, "TAIL_HOLES"):
        issues.append("params.py still defines orphan TAIL_HOLES attribute")

    screw_pts = (
        [(s.at[0], s.at[1]) for s in fastening.screws()]
        if fastening is not None and hasattr(fastening, "screws")
        else []
    )
    bolt_ds = _bolt_holes(params, carbon)
    files_by_part = {row.get("part"): row.get("file") for row in manifest.get("carbon") or ()}

    for key, plate in plates_by_key.items():
        p_issues: list[str] = []
        face = plate.face
        if not face.is_valid:
            p_issues.append("face is invalid")
        faces = face.faces()
        if len(faces) != 1:
            p_issues.append(f"expected 1 planar face, got {len(faces)}")
        area = sum(_area(f) for f in faces)
        if area <= 0.0:
            p_issues.append(f"non-positive area ({area})")

        cut_faces = _cut_face(plate).faces()
        inner_count = len(cut_faces[0].inner_wires()) if cut_faces else 0
        stem = _plate_stem(key, plate)
        dxf_loops = dxf_loops_by_stem.get(stem, dxf_loops_by_stem.get(files_by_part.get(key)))
        if dxf_loops is None:
            p_issues.append(f"no cut file {stem}.dxf")
        elif inner_count != dxf_loops - 1:
            p_issues.append(f"inner_wires={inner_count} != dxf_loops - 1 ({dxf_loops - 1})")

        orphan_holes: list[list[float]] = []
        if faces and screw_pts and bolt_ds:
            for wire in faces[0].inner_wires():
                wbb = wire.bounding_box()
                if len(wire.edges()) == 1 and abs(wbb.size.X - wbb.size.Y) < 0.05:
                    diam = float(wbb.size.X)
                    if any(abs(diam - bd) < 0.25 for bd in bolt_ds):
                        cx, cy = float(wbb.center().X), float(wbb.center().Y)
                        if not any(math.hypot(cx - sx, cy - sy) < 0.5 for sx, sy in screw_pts):
                            orphan_holes.append([round(cx, 2), round(cy, 2), round(diam, 2)])
            if orphan_holes:
                p_issues.append(f"orphan bolt hole(s) with no matching screw: {orphan_holes}")

        if p_issues:
            issues.extend(f"plate {key}: {msg}" for msg in p_issues)
        plate_rows.append(
            {
                "part": key,
                "area_mm2": round(area, 1),
                "inner_wires": inner_count,
                "dxf_loops": dxf_loops,
                "orphan_bolt_holes": orphan_holes,
                "ok": not p_issues,
            }
        )

    freshness: dict[str, Any] = {}

    # Carbon mass freshness
    carbon_density = float(getattr(checks, "CARBON", CARBON_DEFAULT)) if checks is not None else CARBON_DEFAULT
    live_carbon_g: float | None = None
    if checks is not None and hasattr(checks, "carbon_mass"):
        cm = checks.carbon_mass()
        live_carbon_g = float(cm[0] if isinstance(cm, tuple) else cm)
    elif plates_by_key:
        live_carbon_g = sum(
            sum(_area(f) for f in p.face.faces()) * p.thickness * carbon_density * p.count
            for p in plates_by_key.values()
        )

    if live_carbon_g is not None:
        freshness["live_carbon_mass_g"] = round(live_carbon_g, 2)
        m_carbon = manifest.get("carbon_mass_g", (manifest.get("mass_g") or {}).get("carbon"))
        if m_carbon is not None:
            m_carbon = float(m_carbon)
            freshness["manifest_carbon_mass_g"] = m_carbon
            if abs(m_carbon - live_carbon_g) > 0.5:
                issues.append(f"manifest carbon_mass_g={m_carbon} differs from live {live_carbon_g:.2f} g (> 0.5 g)")
        specs = meta.get("specs", {})
        spec_carbon = specs.get("Carbon mass", specs.get("Carbon"))
        if isinstance(spec_carbon, str):
            f_carbon = _parse_first_number(spec_carbon, "g")
            if f_carbon is not None and abs(f_carbon - live_carbon_g) > 0.5:
                issues.append(f"frame.json Carbon mass={f_carbon} differs from live {live_carbon_g:.2f} g (> 0.5 g)")

    rows = manifest.get("carbon")
    if isinstance(rows, list):
        issues.extend(mesh_checks.check_carbon_masses(exports / "cnc", rows, carbon_density))

    # Skin mass freshness
    petg_density = float(getattr(checks, "PETG", PETG_DEFAULT)) if checks is not None else PETG_DEFAULT
    tpu_density = float(getattr(checks, "TPU", TPU_DEFAULT)) if checks is not None else TPU_DEFAULT
    if acc_items:
        live_skin_g = round(
            sum(
                round(float(a.part.volume) * _print_density(a.material, petg_density, tpu_density), 1) * a.qty
                for a in acc_items
            ),
            1,
        )
        freshness["live_skin_mass_g"] = live_skin_g
        if "skin_mass_g" in manifest:
            m_skin = float(manifest["skin_mass_g"])
            freshness["manifest_skin_mass_g"] = m_skin
            if abs(m_skin - live_skin_g) > 0.5:
                issues.append(f"manifest skin_mass_g={m_skin} differs from live {live_skin_g:.1f} g (> 0.5 g)")
        spec_skin = meta.get("specs", {}).get("Printed shell")
        if isinstance(spec_skin, str):
            f_skin = _parse_last_number(spec_skin, "g")
            if f_skin is not None and abs(f_skin - live_skin_g) > 0.5:
                issues.append(f"frame.json Printed shell mass={f_skin} differs from live {live_skin_g:.1f} g (> 0.5 g)")

    # Hardware mass freshness (exact)
    if fastening is not None and hasattr(fastening, "hardware_mass"):
        live_hw_g = float(fastening.hardware_mass())
        freshness["live_hardware_mass_g"] = live_hw_g
        if "hardware_mass_g" in manifest:
            m_hw = float(manifest["hardware_mass_g"])
            freshness["manifest_hardware_mass_g"] = m_hw
            if m_hw != live_hw_g:
                issues.append(f"manifest hardware_mass_g={m_hw} != live {live_hw_g} g (must match exactly)")
        spec_hw = meta.get("specs", {}).get("Hardware")
        if isinstance(spec_hw, str):
            f_hw = _parse_last_number(spec_hw, "g")
            if f_hw is not None and f_hw != live_hw_g:
                issues.append(f"frame.json Hardware mass={f_hw} != live {live_hw_g} g (must match exactly)")

    # Printed clashes
    if manifest.get("printed_clashes"):
        issues.append(f"manifest printed_clashes is non-empty: {manifest['printed_clashes']}")
    if acc is not None and hasattr(acc, "clashes"):
        live_clashes = acc.clashes()
        freshness["live_printed_clashes"] = live_clashes
        if live_clashes:
            issues.append(f"live printed clashes detected: {live_clashes}")

    # Arm frequency / torsion & studies.json freshness
    if analysis is not None and hasattr(analysis, "TARGET_HZ") and hasattr(analysis, "chosen"):
        target_hz = float(analysis.TARGET_HZ)
        arm = analysis.chosen()
        live_freq = float(arm.freq)
        live_torsion = float(arm.torsion)
        freshness["target_hz"] = target_hz
        freshness["live_arm_freq_hz"] = round(live_freq, 2)
        freshness["live_arm_torsion_hz"] = round(live_torsion, 2)
        if live_freq < target_hz:
            issues.append(f"live arm.freq={live_freq:.1f} Hz < target {target_hz:g} Hz")
        if live_torsion < target_hz:
            issues.append(f"live arm.torsion={live_torsion:.1f} Hz < target {target_hz:g} Hz")

        m_arm = manifest.get("arm")
        if isinstance(m_arm, dict):
            mf = float(m_arm.get("freq", 0.0))
            mt = float(m_arm.get("torsion", 0.0))
            if mf < target_hz or abs(mf - live_freq) > 0.5:
                issues.append(
                    f"manifest arm.freq={mf} disagrees with live {live_freq:.1f} Hz / target {target_hz:g} Hz"
                )
            if mt < target_hz or abs(mt - live_torsion) > 0.5:
                issues.append(
                    f"manifest arm.torsion={mt} disagrees with live {live_torsion:.1f} Hz / target {target_hz:g} Hz"
                )

        studies_path = exports / "analysis" / "studies.json"
        if studies_path.exists():
            studies = json.loads(studies_path.read_text(encoding="utf-8"))
            s_arm = studies.get("chosen_arm", {})
            sf = float(s_arm.get("freq", 0.0))
            st = float(s_arm.get("torsion", 0.0))
            if not studies.get("target_reached", False):
                issues.append("studies.json target_reached is not True")
            if sf < target_hz or abs(sf - live_freq) > 0.5:
                issues.append(f"studies.json chosen_arm.freq={sf:.1f} disagrees with live {live_freq:.1f} Hz")
            if st < target_hz or abs(st - live_torsion) > 0.5:
                issues.append(f"studies.json chosen_arm.torsion={st:.1f} disagrees with live {live_torsion:.1f} Hz")
        else:
            issues.append("missing exports/analysis/studies.json")

        spec_mode = meta.get("specs", {}).get("Arm first mode")
        if isinstance(spec_mode, str):
            f_mode = _parse_first_number(spec_mode, "Hz")
            if f_mode is not None and (f_mode < target_hz or abs(f_mode - live_freq) > 1.0):
                issues.append(f"frame.json Arm first mode={f_mode:g} Hz disagrees with live {live_freq:.1f} Hz")

    elif study is not None and "modes_hz" in study:
        spec_mode = meta.get("specs", {}).get("Arm first mode")
        fresh, stale = _modes_freshness(study, analysis, manifest, exports / "analysis" / "studies.json", spec_mode)
        freshness.update(fresh)
        issues.extend(stale)
    elif "modes_hz" in manifest:
        issues.append("manifest has modes_hz, but the code gives no live study to compare them with")

    if (
        params is not None
        and hasattr(params, "WHEELBASE")
        and "wheelbase_mm" in meta
        and abs(float(meta["wheelbase_mm"]) - float(params.WHEELBASE)) > 0.1
    ):
        issues.append(f"frame.json wheelbase_mm={meta['wheelbase_mm']} != params.WHEELBASE={params.WHEELBASE}")

    return {
        "ok": not issues,
        "plates": plate_rows,
        "freshness": freshness,
        "issues": issues,
        "frame_dir": str(frame_dir),
    }


def audit_frame(frame_dir: Path, package: str) -> dict[str, Any]:
    exports = frame_dir / "exports"
    manifest_path = exports / "manifest.json"
    meta_path = frame_dir / "frame.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    params = _try_import(f"{package}.params")
    engine = _engine_of(package, meta)
    geo = _resolve(package, engine, ("geometry", "frame"), "parts")
    acc = _resolve(package, engine, ("accessories",), "build_all")
    gear = _try_import(f"{package}.gear")
    checks = _try_import(f"{package}.checks")
    analysis = _try_import(f"{package}.analysis")
    fastening = _try_import(f"{package}.fastening")
    hardware = _try_import(f"{package}.hardware")

    carbon = _try_import(f"{package}.carbon")
    aircraft = _try_import(f"{package}.aircraft")
    study = aircraft.study() if hasattr(aircraft, "study") else None

    # plate factories live in geometry.py; a frame.py that stands in for it may mean something else by PLATES, and has
    # its cut parts in SHEETS
    sheets = _resolve(package, engine, ("frame",), "SHEETS")
    plates_by_key, plates_by_stem = _build_plate_lookup(_try_import(f"{package}.geometry"), sheets, manifest)
    acc_items, bedded_by_name = _build_print_lookup(acc)
    plates_by_stem = {**_insert_plates(acc_items, bedded_by_name), **plates_by_stem}
    bedded_by_name |= _bed_frame_parts(geo, exports, bedded_by_name)

    if _cuts_carbon(plates_by_key, geo, manifest, exports):
        dxf_res, dxf_loops = _check_dxf(exports, plates_by_stem)
    else:
        dxf_res, dxf_loops = {"ok": True, "skipped": "no part of the frame is cut from sheet"}, {}
    step_res = _check_step(exports, plates_by_stem, bedded_by_name, geo, acc, fastening, hardware, gear)
    mesh_res = _check_meshes(exports, plates_by_stem, bedded_by_name)
    screw_res = _check_screw_collisions(fastening, hardware, gear, params)
    carbon_res = _check_carbon_and_freshness(
        frame_dir,
        exports,
        manifest,
        meta,
        plates_by_key,
        dxf_loops,
        acc_items,
        params,
        checks,
        analysis,
        acc,
        fastening,
        carbon,
        study,
    )

    sections = {
        "dxf": dxf_res,
        "step": step_res,
        "mesh": mesh_res,
        "screw_collisions": screw_res,
        "carbon_and_freshness": carbon_res,
    }
    return {
        "slug": frame_dir.name,
        "package": package,
        "ok": all(sec.get("ok", False) for sec in sections.values()),
        "manifest_freecad": manifest.get("freecad"),
        "checks": sections,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("frame_dir", type=Path)
    ap.add_argument("package")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args(argv)
    report = audit_frame(args.frame_dir.resolve(), args.package)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
