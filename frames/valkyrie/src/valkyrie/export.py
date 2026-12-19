"""Every file a builder needs for Valkyrie 7": cut files for the carbon, print files for the shell, assemblies,
the arm study and a manifest with the numbers."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from build123d import Compound, ExportDXF, Mesher, Part, Unit, export_step, export_stl

from valkyrie import accessories as ACC
from valkyrie import analysis as AN
from valkyrie import gear as G
from valkyrie import geometry as GEO
from valkyrie import params as P
from valkyrie.checks import CARBON, PETG, TPU

OUT = Path(__file__).resolve().parents[2] / "exports"
FREECAD = os.environ.get("FREECAD_APPRUN", "")
NAME = 'Valkyrie 7"'
STYLE = "Sci-Fi Winged Interceptor"
DOCUMENT = "Valkyrie"
FCSTD = "Valkyrie-7inch.FCStd"


def with_ext(stem: Path, ext: str) -> Path:
    """`stem` plus an extension. Path.with_suffix would eat the '.5mm_x1' of a 6.5 mm plate's name."""
    return stem.with_name(stem.name + ext)


def _solid_files(part: Part, stem: Path, three_mf: Path | None = None):
    stem.parent.mkdir(parents=True, exist_ok=True)
    export_step(part, str(with_ext(stem, ".step")))
    export_stl(part, str(with_ext(stem, ".stl")), tolerance=0.04, angular_tolerance=0.25)
    if three_mf is not None:
        three_mf.parent.mkdir(parents=True, exist_ok=True)
        # OCCT's mesher now and then leaves a broken triangle that lib3mf refuses: try finer, then coarser
        for lin, ang in ((0.04, 0.25), (0.02, 0.15), (0.08, 0.35)):
            m = Mesher(unit=Unit.MM)
            try:
                m.add_shape(part, linear_deflection=lin, angular_deflection=ang)
            except RuntimeError:
                continue
            m.write(str(three_mf))
            break
        else:
            raise RuntimeError(f"no valid 3mf mesh for {three_mf.name}")


def cut_files() -> list[dict]:
    rows = []
    for key, make in GEO.PLATES.items():
        plate = make()
        stem = OUT / "cnc" / f"{key}_{plate.thickness:g}mm_x{plate.count}"
        stem.parent.mkdir(parents=True, exist_ok=True)
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(plate.face)
        dxf.write(str(with_ext(stem, ".dxf")))
        _solid_files(plate.solid(), stem)
        area = plate.face.area
        rows.append(
            {
                "part": key,
                "file": stem.name,
                "thickness": plate.thickness,
                "qty": plate.count,
                "area_mm2": round(area, 1),
                "mass_g": round(area * plate.thickness * CARBON, 1),
            }
        )
    return rows


def print_files() -> list[dict]:
    rows = []
    for acc in ACC.build_all():
        bedded = ACC.base.lay_on_bed(acc.part, acc.bed)
        _solid_files(bedded, OUT / "print" / "step" / acc.name, OUT / "print" / "3mf" / f"{acc.name}.3mf")
        (OUT / "print" / "stl").mkdir(parents=True, exist_ok=True)
        os.replace(OUT / "print" / "step" / f"{acc.name}.stl", OUT / "print" / "stl" / f"{acc.name}.stl")
        bb = bedded.bounding_box()
        rows.append(
            {
                "part": acc.name,
                "title": acc.title,
                "qty": acc.qty,
                "material": acc.material,
                "volume_cm3": round(acc.part.volume / 1000, 2),
                "mass_g_solid": round(acc.part.volume * (TPU if acc.material.startswith("TPU") else PETG), 1),
                "size_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
                "hardware": acc.hardware,
                "notes": acc.notes,
                "in_assembly": acc.in_assembly,
            }
        )
    return rows


def assemblies() -> dict[str, Path]:
    frame = GEO.parts()
    acc = {}
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            acc[a.name if i == 0 else f"{a.name}_{i + 1}"] = p
    out = OUT / "assembly"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, parts in (("valkyrie_frame", frame), ("valkyrie_complete", {**frame, **acc})):
        comp = Compound(children=[p.moved(p.location) for p in parts.values()])
        _solid_files(comp, out / name)
        files[name] = out / f"{name}.step"
    if FREECAD and Path(FREECAD).exists():
        # one STEP per part for the FreeCAD document
        gear = {n: p for n, (p, _c, _o) in G.build().items()}
        tmp = Path(tempfile.mkdtemp(prefix="valkyrie_parts_"))
        index = []
        for g, parts in (("frame", frame), ("accessories", acc), ("gear", gear)):
            for n, p in parts.items():
                f = tmp / f"{g}__{n}.step"
                export_step(p, str(f))
                index.append({"group": g, "name": n, "file": str(f), "color": _color(g, n)})
        (tmp / "index.json").write_text(json.dumps(index), encoding="utf-8")
        files["index"] = tmp / "index.json"
    return files


def _color(group: str, name: str):
    from valkyrie.render import PALETTE

    if group == "frame":
        return PALETTE["aluminium" if name.startswith("standoff") else "carbon"]
    if group == "accessories":
        a = next((x for x in ACC.build_all() if name.startswith(x.name)), None)
        return PALETTE[a.color] if a else PALETTE["shell"]
    colors = {n: c for n, (_p, c, _o) in G.build().items()}
    return PALETTE[colors.get(name, "pcb")]


SCRIPT = r"""
import json, os, sys
import FreeCAD as App, Part
idx, target, result, title = sys.argv[-4:]
prefs = App.ParamGet("User parameter:BaseApp/Preferences/Document")
keep_thumbnail = prefs.GetBool("SaveThumbnail", True)
prefs.SetBool("SaveThumbnail", False)  # no GL context, so no real preview to store
doc = App.newDocument(title)
doc.Label = title
groups = {}
for row in json.load(open(idx)):
    g = groups.get(row["group"]) or doc.addObject("App::DocumentObjectGroup", row["group"].capitalize())
    groups[row["group"]] = g
    obj = doc.addObject("Part::Feature", row["name"])
    obj.Shape = Part.read(row["file"])
    g.addObject(obj)
    if App.GuiUp:
        obj.ViewObject.ShapeColor = tuple(row["color"])
        if row["name"].startswith("prop"):
            obj.ViewObject.Transparency = 70
doc.recompute()
if os.path.exists(target):  # replace it: no dated .FCBak of the old file left behind
    os.remove(target)
doc.saveAs(target)
prefs.SetBool("SaveThumbnail", keep_thumbnail)
json.dump({"objects": len(doc.Objects), "gui": App.GuiUp}, open(result, "w"))
os._exit(0)
"""


def freecad_document(index: Path | None) -> dict:
    """Build the .FCStd with FreeCAD itself, if FREECAD_APPRUN points at a FreeCAD AppRun."""
    if not index or not FREECAD or not Path(FREECAD).exists():
        return {"skipped": "set FREECAD_APPRUN to a FreeCAD AppRun to build the .FCStd"}
    script = index.parent / "make_fcstd.py"
    script.write_text(SCRIPT, encoding="utf-8")
    target = OUT / "assembly" / FCSTD
    result = index.parent / "result.json"
    # FreeCAD's GUI takes its script arguments from sys.argv; the last four are ours
    cmd = [
        "xvfb-run",
        "-a",
        "-s",
        "-screen 0 1280x1024x24",
        FREECAD,
        "freecad",
        str(script),
        str(index),
        str(target),
        str(result),
        DOCUMENT,
    ]
    # The GUI is only needed for the view colours; nothing is drawn. Without GL integration Qt never asks the
    # virtual display for GLX, which the AppImage's bundled Qt cannot always get from Xvfb ("Could not
    # initialize GLX", then an abort).
    env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
    result.unlink(missing_ok=True)
    try:
        run = subprocess.run(cmd, timeout=900, capture_output=True, env=env)
        if result.exists():
            return json.loads(result.read_text(encoding="utf-8"))
        tail = run.stderr.decode(errors="replace").strip().splitlines()[-1:] if run.stderr else []
        return {"error": "FreeCAD wrote no result", "exit": run.returncode, "stderr": tail}
    finally:
        shutil.rmtree(index.parent, ignore_errors=True)
        for bak in (OUT / "assembly").glob("*.FCBak"):
            bak.unlink()


def analysis() -> dict:
    data = {
        "model": f"Euler-Bernoulli cantilever from the body's edge (u = {P.U_CLAMP:g} mm) to the motor",
        "E_MPa": AN.E,
        "strength_MPa": AN.STRENGTH,
        "tip_mass_g": AN.TIP_MASS,
        "arms": [r.__dict__ for r in AN.arm_study()],
        "chosen_arm": AN.chosen().__dict__,
        "min_tip_gap_mm": round(AN.min_tip_gap(), 1),
    }
    (OUT / "analysis").mkdir(parents=True, exist_ok=True)
    (OUT / "analysis" / "studies.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (OUT / "analysis" / "studies.txt").write_text(AN.tables() + "\n", encoding="utf-8")
    return data


def manifest(cut: list, prints: list) -> dict:
    arm = AN.chosen()
    return {
        "name": NAME,
        "style": STYLE,
        "layout": P.LAYOUT,
        "units": "mm",
        "datum": "origin = centre of the stack; +X right, +Y front, +Z up; Z = 0 underside of the carbon plate",
        "wheelbase": P.WHEELBASE,
        "prop": {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "min_tip_gap": round(AN.min_tip_gap(), 1)},
        "motors": {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()},
        "heights_z": {
            "plate": [P.Z_BOTTOM, P.T_PLATE],
            "parting_line": P.Z_SPLIT,
            "deck": [P.Z_DECK, P.Z_TOP],
            "belly": P.Z_BELLY,
            "ground_legs": P.Z_GROUND,
        },
        "arm": {k: round(v, 1) if isinstance(v, float) else v for k, v in arm.__dict__.items()},
        "carbon": cut,
        "carbon_mass_g": round(sum(r["mass_g"] * r["qty"] for r in cut), 1),
        "printed": prints,
        "skin_mass_g": round(sum(r["mass_g_solid"] * r["qty"] for r in prints), 1),
        "printed_clashes": ACC.clashes(),
    }


def export_all() -> dict:
    cut = cut_files()
    prints = print_files()
    files = assemblies()
    analysis()
    m = manifest(cut, prints)
    m["freecad"] = freecad_document(files.get("index"))
    (OUT / "manifest.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    return m
