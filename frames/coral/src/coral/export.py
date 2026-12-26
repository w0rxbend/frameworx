"""Every file a builder needs: print files for every part (laid on the bed), assemblies, a manifest."""

import json
import os
import subprocess
import tempfile
from copy import deepcopy
from pathlib import Path

from build123d import Compound, Part, export_step, export_stl

from coral import accessories as ACC
from coral import analysis as AN
from coral import checks as CH
from coral import gear as G
from coral import geometry as GEO
from coral import params as P
from coral.printmesh import CHORD, TURN, mesh_finely, solid_mesh, write_3mf, write_stl

OUT = Path(__file__).resolve().parents[2] / "exports"
FREECAD = os.environ.get("FREECAD_APPRUN", "")


def _solid_files(part: Part, stem: Path, three_mf: Path | None = None):
    stem.parent.mkdir(parents=True, exist_ok=True)
    export_step(part, str(stem.with_suffix(".step")))
    if three_mf is None:
        mesh_finely(part)
        export_stl(part, str(stem.with_suffix(".stl")), tolerance=CHORD, angular_tolerance=TURN)
        return
    # a print: both files hold the same mesh, checked for whatever a slicer would stumble over
    mesh = solid_mesh(part)
    write_stl(*mesh, stem.with_suffix(".stl"))
    three_mf.parent.mkdir(parents=True, exist_ok=True)
    write_3mf(*mesh, three_mf)


def frame_files() -> list[dict]:
    """The two structural prints, in PA-CF, each lying as it prints: the unibody upside down."""
    rows = []
    for name, part in GEO.parts().items():
        bedded = GEO.bedded(name, part)
        _solid_files(bedded, OUT / "print" / "step" / name, OUT / "print" / "3mf" / f"{name}.3mf")
        (OUT / "print" / "stl").mkdir(parents=True, exist_ok=True)
        os.replace(OUT / "print" / "step" / f"{name}.stl", OUT / "print" / "stl" / f"{name}.stl")
        bb = bedded.bounding_box()
        rows.append(
            {
                "part": name,
                "material": "PA-CF (PETG-CF works, ~30 % softer; see README)",
                "volume_cm3": round(part.volume / 1000, 2),
                "mass_g_solid": round(part.volume * CH.DENSITY, 1),
                "size_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
                "orientation": "as exported: "
                + ("upside down, on the flat top (deck, arms, motor pads)" if name == "unibody" else "flat"),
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
                "size_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
                "hardware": acc.hardware,
                "notes": acc.notes,
                "in_assembly": acc.in_assembly,
            }
        )
    return rows


def assembled(parts: dict[str, Part]) -> Compound:
    """The parts where they already are, each under its own name. They are full copies: a STEP file keeps one name for
    all the copies that share a shape, and a part put into a compound would remember it."""
    children = []
    for name, part in parts.items():
        child = deepcopy(part)
        child.label = name
        children.append(child)
    return Compound(children=children)


def assemblies() -> dict[str, Path]:
    frame = GEO.parts()
    acc = {}
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            acc[a.name if i == 0 else f"{a.name}_{i + 1}"] = p
    gear = {n: p for n, (p, _c, _o) in G.build().items()}
    out = OUT / "assembly"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, parts in (("coral_frame", frame), ("coral_complete", {**frame, **acc, **gear})):
        _solid_files(assembled(parts), out / name)
        files[name] = out / f"{name}.step"
    # one STEP per part for the FreeCAD document
    tmp = Path(tempfile.mkdtemp(prefix="coral_parts_"))
    groups = {"frame": frame, "accessories": acc, "gear": gear}
    index = []
    for g, parts in groups.items():
        for n, p in parts.items():
            f = tmp / f"{g}__{n}.step"
            export_step(p, str(f))
            index.append({"group": g, "name": n, "file": str(f), "color": _color(g, n)})
    (tmp / "index.json").write_text(json.dumps(index))
    files["index"] = tmp / "index.json"
    return files


def _color(group: str, name: str):
    from coral.render import PALETTE

    if group == "frame":
        return PALETTE["pacf"]
    if group == "accessories":
        a = next((x for x in ACC.build_all() if name.startswith(x.name)), None)
        return PALETTE[a.color] if a else PALETTE["tpu"]
    for key in ("motor", "prop", "battery", "camera", "xt60"):
        if name.startswith(key):
            return PALETTE[key]
    return PALETTE["pcb"]


SCRIPT = r"""
import json, os, sys
import FreeCAD as App, Part
idx, target, result = sys.argv[-3:]
# no GL on a virtual display, so a thumbnail would only be a blank square: leave it out
prefs = App.ParamGet("User parameter:BaseApp/Preferences/Document")
thumb = prefs.GetBool("SaveThumbnail", True)
prefs.SetBool("SaveThumbnail", False)
doc = App.newDocument("Coral")
groups = {}
for row in json.load(open(idx)):
    g = groups.get(row["group"]) or doc.addObject("App::DocumentObjectGroup", row["group"].capitalize())
    groups[row["group"]] = g
    shape = Part.read(row["file"])
    obj = doc.addObject("Part::Feature", row["name"])
    obj.Shape = shape
    g.addObject(obj)
    if App.GuiUp:
        obj.ViewObject.ShapeColor = tuple(row["color"])
        if row["name"].startswith("prop"):
            obj.ViewObject.Transparency = 70
doc.recompute()
if os.path.exists(target):  # replace, do not leave a dated .FCBak of the old file behind
    os.remove(target)
doc.saveAs(target)
prefs.SetBool("SaveThumbnail", thumb)
json.dump({"objects": len(doc.Objects), "gui": App.GuiUp}, open(result, "w"))
os._exit(0)
"""


def freecad_document(index: Path) -> dict:
    """Build Coral-5inch.FCStd with FreeCAD itself, if FREECAD_APPRUN points at a FreeCAD AppRun."""
    if not FREECAD or not Path(FREECAD).exists():
        return {"skipped": "set FREECAD_APPRUN to a FreeCAD AppRun to build the .FCStd"}
    script = index.parent / "make_fcstd.py"
    script.write_text(SCRIPT)
    target = OUT / "assembly" / "Coral-5inch.FCStd"
    result = index.parent / "result.json"
    # FreeCAD's GUI takes its script arguments from sys.argv; the last three are ours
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
    ]
    # The GUI is only needed for the view colours; nothing is drawn. Without GL integration Qt never
    # asks the virtual display for GLX, which the AppImage's bundled Qt cannot always get from Xvfb.
    env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
    result.unlink(missing_ok=True)
    run = subprocess.run(cmd, timeout=900, capture_output=True, env=env)
    if result.exists():
        return json.loads(result.read_text())
    tail = run.stderr.decode(errors="replace").strip().splitlines()[-1:] if run.stderr else []
    return {"error": "FreeCAD wrote no result", "exit": run.returncode, "stderr": tail}


def manifest(frame: list, prints: list) -> dict:
    arm = AN.chosen()
    return {
        "name": "Coral 5-inch",
        "units": "mm",
        "datum": "origin = centre of the stack; +X right, +Y front, +Z up; Z = 0 the flat top of the unibody",
        "layout": "true X",
        "motors": {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()},
        "diagonal": round(P.DIAGONAL, 1),
        "prop": {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "tip_gap": round(2 * P.Y_M - P.PROP_D, 1)},
        "heights_z": {
            "deck_top": 0.0,
            "keel_bottom": P.Z_KEEL,
            "shin_end": P.Z_SPLIT,
            "foot": P.Z_FOOT,
            "ground": P.Z_GROUND,
        },
        "arm": {k: round(v, 1) if isinstance(v, float) else v for k, v in arm.__dict__.items()},
        "frame": frame,
        "frame_mass_g": round(sum(r["mass_g_solid"] for r in frame), 1),
        "printed": prints,
        "accessory_clashes": ACC.clashes(),
    }


def analysis() -> dict:
    data = {
        "model": "Euler-Bernoulli cantilever from the keel wall to the motor pad; motor layout by prop discs",
        "E_MPa": AN.E,
        "strength_MPa": AN.STRENGTH,
        "strength_across_layers_MPa": P.STRENGTH_Z,
        "layer_shear_MPa": P.SHEAR_Z,
        "density_g_cm3": AN.RHO * 1000,
        "tip_mass_g": AN.TIP_MASS,
        "arms": [r.__dict__ for r in AN.arm_study()],
        "layout": [r.__dict__ for r in AN.layout_study()],
        "chosen_arm": AN.chosen().__dict__,
        "layers": AN.layer_checks().__dict__,
    }
    (OUT / "analysis").mkdir(parents=True, exist_ok=True)
    (OUT / "analysis" / "studies.json").write_text(json.dumps(data, indent=1))
    (OUT / "analysis" / "studies.txt").write_text(AN.tables() + "\n")
    return data


def export_all() -> dict:
    frame = frame_files()
    prints = print_files()
    files = assemblies()
    analysis()
    m = manifest(frame, prints)
    m["freecad"] = freecad_document(files["index"])
    (OUT / "manifest.json").write_text(json.dumps(m, indent=1))
    return m
