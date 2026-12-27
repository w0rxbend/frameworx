"""exports/: what a CNC shop, a printer and FreeCAD need, all from the same model.

cnc/          each carbon part: DXF (cut outline, mm), STEP, STL
print/        each printed part on its bed face: STL, 3MF, STEP
assembly/     the frame and the complete quad: STEP, STL; the FreeCAD document
manifest.json masses, bolts, standoffs, checks, how closely the model follows the tracing
"""

import json
import os
import subprocess
import tempfile
from copy import deepcopy
from pathlib import Path

import ezdxf
from build123d import Compound, ExportDXF, Unit, export_brep
from stinger import design
from stinger.accessories.kit import lay_on_bed
from stinger.export import ASSEMBLY_ANG, ASSEMBLY_LIN, DENSITY, TPU_DENSITY, write_3mf, write_step, write_stl
from stinger.freecad import SCRIPT

from tigerbeetle import accessories as A
from tigerbeetle import checks as C
from tigerbeetle import equipment as E
from tigerbeetle import fastening
from tigerbeetle import frame as F
from tigerbeetle import model as M
from tigerbeetle.measure import area, volume


def file_stem(name: str) -> str:
    sheet = F.SHEETS[name]()
    return f"{name}_{sheet.thickness:g}mm" + (f"_x{sheet.count}" if sheet.count > 1 else "")


def write_dxf(name: str, path: Path) -> None:
    previous = ezdxf.options.write_fixed_meta_data_for_testing
    ezdxf.options.write_fixed_meta_data_for_testing = True
    try:
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_layer("CUT")
        dxf.add_shape(F.SHEETS[name]().face(), layer="CUT")
        dxf.write(path)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = previous


CUT_SHEETS = ("Carbon", "Polycarbonate")  # inserts cut from sheet, not printed: they also get a DXF


def write_flat_dxf(part, path: Path) -> None:
    """DXF of a flat part lying on the bed: the outline of its face on Z = 0."""
    face = max((f for f in part.faces() if abs(f.center().Z) < 1e-4 and f.normal_at().Z < -0.999), key=area)
    previous = ezdxf.options.write_fixed_meta_data_for_testing
    ezdxf.options.write_fixed_meta_data_for_testing = True
    try:
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_layer("CUT")
        dxf.add_shape(face, layer="CUT")
        dxf.write(path)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = previous


def _bbox(shape) -> list[float]:
    bb = shape.bounding_box()
    return [round(v, 2) for v in (bb.size.X, bb.size.Y, bb.size.Z)]


def freecad_items() -> list[dict]:
    colors = design.colors()
    out = []
    for name, (part, material) in F.build().items():
        out.append(
            {
                "name": name,
                "group": "Standoffs" if material == F.ALUMINIUM else "Carbon",
                "part": part,
                "color": colors[material],
                "transparency": 0,
                "visible": True,
            }
        )
    for acc in A.build_all():
        for i, part in enumerate((acc.part, *acc.instances)):
            out.append(
                {
                    "name": acc.name if i == 0 else f"{acc.name}_{i + 1}",
                    "group": "Printed parts",
                    "part": part,
                    "color": colors[acc.color],
                    "transparency": 0,
                    "visible": acc.in_assembly,
                }
            )
    for name, (part, color, opacity) in E.build().items():
        out.append(
            {
                "name": name,
                "group": "Equipment (reference only)",
                "part": part,
                "color": colors[color],
                "transparency": 70 if opacity < 1 else 0,
                "visible": not name.startswith(("prop_", "battery")),
            }
        )
    return out


def write_document(path: Path, cmd: list[str]) -> dict:
    todo = freecad_items()
    with tempfile.TemporaryDirectory() as tmp:
        job = {"out": str(path.resolve()), "items": [], "document": design.DOCUMENT}
        for item in todo:
            brep = Path(tmp) / f"{item['name']}.brep"
            assert export_brep(item["part"], brep), brep
            job["items"].append({**{k: v for k, v in item.items() if k != "part"}, "brep": str(brep)})
        job["result"] = str(Path(tmp) / "result.json")
        (Path(tmp) / "job.json").write_text(json.dumps(job))
        script = Path(tmp) / "build.py"
        script.write_text(f"JOB = {str(Path(tmp) / 'job.json')!r}\n" + SCRIPT)
        for old in path.parent.glob(f"{path.stem}.FC*"):
            old.unlink()
        # as in the engine: Qt must not try GLX on a virtual display (the SCRIPT skips the thumbnail)
        env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
        res = subprocess.run([*cmd, str(script)], capture_output=True, text=True, timeout=900, env=env)
        done = Path(job["result"])
        if not done.exists():
            raise RuntimeError(f"FreeCAD did not report back (exit {res.returncode}): {res.stderr[-1500:]}")
        result = json.loads(done.read_text())
    assert "error" not in result and result["features"] == len(todo) and not result["invalid"], result
    return {"file": f"assembly/{path.name}", **result}


def placed() -> dict:
    """The printed parts of the assembly where they sit, under the names the FreeCAD document has."""
    return {
        a.name if i == 0 else f"{a.name}_{i + 1}": p for a in A.assembly() for i, p in enumerate((a.part, *a.instances))
    }


def assembled(parts: dict, label: str) -> Compound:
    """The parts where they already are, each under its own name. They are full copies: a part belongs to one
    compound only, so a second compound would take it out of the first, and a STEP file keeps one name for all
    the copies that share a shape."""
    children = []
    for name, part in parts.items():
        child = deepcopy(part)
        child.label = name
        children.append(child)
    return Compound(children=children, label=label)


def assemblies() -> dict[str, Compound]:
    """File name -> what it holds: the bare frame, and the frame with its printed kit."""
    contents = {"tigerbeetle_frame": F.parts(), "tigerbeetle_complete": {**F.parts(), **placed()}}
    return {stem: assembled(parts, stem) for stem, parts in contents.items()}


def _density(material: str) -> float:
    if material.startswith("Carbon"):
        return C.CARBON_DENSITY
    if material.startswith("Polycarbonate"):
        return 1.2e-3
    return DENSITY.get(material, TPU_DENSITY)


def export_all(out: Path, freecad_cmd: list[str] | None = None) -> dict:
    for sub in ("cnc", "print/stl", "print/3mf", "print/step", "assembly"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    rows = C.frame_checks()
    acc_rows = {a.name: A.check(a) for a in A.build_all()}
    joint_rows = fastening.checks()
    clashes = A.clashes()
    set_clashes = {name: A.clashes(A.fitted(name)) for name in A.SETS}
    set_joints = {name: fastening.set_checks(name) for name in A.SETS}
    passed = all(r[1] for r in rows) and all(r[1] for rs in acc_rows.values() for r in rs) and not clashes
    passed = passed and all(r[1] for r in joint_rows)
    passed = passed and not any(set_clashes.values()) and all(r[1] for rs in set_joints.values() for r in rs)
    manifest: dict = {
        "name": design.NAME,
        "units": "mm",
        "source": "references/Scan_1.jpeg and Scan_2.jpeg: the owner's parts traced on A4 at 300 dpi",
        "note": "a measured reconstruction of a commercial frame; not affiliated with or endorsed by the maker "
        "of the Tiger Beetle frame",
        "datum": "origin = centre of the 30.5 stack; +X right, +Y front (camera), +Z up; "
        "Z = 0 underside of the bottom plate",
        "stack_up_z": {
            "plate_bottom": [M.Z_BOTTOM, M.Z_ARM],
            "arms": [M.Z_ARM, M.Z_CAMERA],
            "plate_camera": [M.Z_CAMERA, M.Z_CAMERA + M.T_PLATE],
            "plate_top": [M.Z_TOP, M.Z_TOP + M.T_PLATE],
        },
        "motors": {k: [round(v[0], 2), round(v[1], 2)] for k, v in F.motors().items()},
        "standoffs": {
            k: {"xy": [round(v[0], 2), round(v[1], 2)], "z0": v[2], "height": v[3]} for k, v in F.standoffs().items()
        },
        "bolts": {
            g: {"xy": [round(m[0][1].x, 2), round(m[0][1].y, 2)], "plates": {n: h.d for n, h in m}}
            for g, m in M.bolts().items()
        },
        "carbon": [],
        "accessories": [],
        "protection_sets": {k: list(v) for k, v in A.SETS.items()},
        "checks": {
            "frame": [list(r) for r in rows],
            "joints": [list(r) for r in joint_rows],
            "clashes": clashes,
            "set_clashes": set_clashes,
            "set_joints": {k: [list(r) for r in v] for k, v in set_joints.items()},
        },
        "all_checks_passed": passed,
    }
    for name, make in F.SHEETS.items():
        sheet, stem = make(), file_stem(name)
        write_dxf(name, out / "cnc" / f"{stem}.dxf")
        solid = sheet.solid()
        write_step(solid, out / "cnc" / f"{stem}.step")
        write_stl(solid, out / "cnc" / f"{stem}.stl")
        manifest["carbon"].append(
            {
                "part": name,
                "qty": sheet.count,
                "thickness_mm": sheet.thickness,
                "mass_g_each": round(volume(solid) * C.CARBON_DENSITY, 1),
                "size": _bbox(solid),
                "file": f"cnc/{stem}.dxf",
            }
        )
    for acc in A.build_all():
        printed = lay_on_bed(acc.part, acc.bed)
        write_stl(printed, out / "print" / "stl" / f"{acc.name}.stl")
        write_3mf(printed, out / "print" / "3mf" / f"{acc.name}.3mf")
        write_step(printed, out / "print" / "step" / f"{acc.name}.step")
        if acc.material.startswith(CUT_SHEETS):
            write_flat_dxf(printed, out / "cnc" / f"{acc.name}_{acc.material.split()[-2]}mm.dxf")
        manifest["accessories"].append(
            {
                "name": acc.name,
                "title": acc.title,
                "material": acc.material,
                "qty": acc.qty,
                "mass_g_each": round(volume(acc.part) * _density(acc.material), 1),
                "print_size": _bbox(printed),
                "in_assembly": acc.in_assembly,
                "hardware": acc.hardware,
                "notes": acc.notes,
                "checks": [list(r) for r in acc_rows[acc.name]],
            }
        )
    for stem, shape in assemblies().items():
        write_step(shape, out / "assembly" / f"{stem}.step")
        write_stl(shape, out / "assembly" / f"{stem}.stl", ASSEMBLY_LIN, ASSEMBLY_ANG)
    manifest["mass_g"] = {k: round(v, 1) for k, v in C.masses().items()}  # not from the rounded masses of the parts
    if freecad_cmd:
        manifest["freecad"] = write_document(out / "assembly" / f"{design.DOCUMENT}.FCStd", freecad_cmd)
    # numpy scalars (a check computed with numpy) become plain numbers
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, default=lambda o: o.item()) + "\n")
    return manifest
