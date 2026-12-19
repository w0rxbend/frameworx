"""Every file a builder needs for Eagle 7": cut files for the carbon, print files for the shell,
assemblies (STEP, STL and a FreeCAD document, screws included), the arm study and a manifest with the
numbers, the hardware list and every joint."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from build123d import Compound, ExportDXF, Mesher, Part, Unit, export_step, export_stl

from eagle import accessories as ACC
from eagle import analysis as AN
from eagle import fastening as F
from eagle import gear as G
from eagle import geometry as GEO
from eagle import params as P
from eagle.checks import CARBON, PETG, TPU
from eagle.hardware import body

OUT = Path(__file__).resolve().parents[2] / "exports"
FREECAD = os.environ.get("FREECAD_APPRUN", "")
SLUG = "eagle"
LABEL = "Eagle"
NAME = 'Eagle 7"'
STYLE = "Deadcat Stealth Fighter"
FCSTD = "Eagle-7inch.FCStd"


def _with(stem: Path, ext: str) -> Path:
    # not Path.with_suffix: a stem like "brace_plate_2.5mm_x1" would lose ".5mm_x1"
    return stem.parent / f"{stem.name}{ext}"


def _solid_files(part: Part, stem: Path, three_mf: Path | None = None):
    stem.parent.mkdir(parents=True, exist_ok=True)
    export_step(part, str(_with(stem, ".step")))
    export_stl(part, str(_with(stem, ".stl")), tolerance=0.04, angular_tolerance=0.25)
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
        qty = plate.count
        stem = OUT / "cnc" / f"{key}_{plate.thickness:g}mm_x{qty}"
        stem.parent.mkdir(parents=True, exist_ok=True)
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(plate.face)
        dxf.write(str(_with(stem, ".dxf")))
        _solid_files(plate.solid(), stem)
        area = plate.face.area
        rows.append(
            {
                "part": key,
                "file": stem.name,
                "thickness": plate.thickness,
                "qty": qty,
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
                "print_face": _face(acc.bed),
                "hardware": acc.hardware,
                "notes": acc.notes,
                "held_by": F.held(acc)[1],
                "goes_on": ACC.base.goes_on(acc)[1].split(":")[0],
                "in_assembly": acc.in_assembly,
            }
        )
    return rows


def _face(bed) -> str:
    """Which face of the part, as it sits on the aircraft, goes on the print bed."""
    names = {(0, 0, -1): "underside", (0, 0, 1): "top", (0, -1, 0): "rear", (0, 1, 0): "front"}
    return names.get(tuple(bed), "outer side" if bed[0] else str(tuple(bed))) + " down"


def screw_solids() -> dict:
    """The screws that are bought and fitted (one motor pattern, not both), as solids for the assembly."""
    return {s.name.replace("/", "_"): body(s) for s in F.screws() if not s.alt}


def assemblies() -> dict[str, Path]:
    frame = GEO.parts()
    acc = {n.replace(":", "_"): p for n, p in ACC.placed().items()}
    gear = {n: p for n, (p, _c, _o) in G.build().items() if not n.startswith("motor_screws")}
    hardware = screw_solids()
    out = OUT / "assembly"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, parts in ((f"{SLUG}_frame", frame), (f"{SLUG}_complete", {**frame, **acc, **hardware})):
        comp = Compound(children=[p.moved(p.location) for p in parts.values()])
        _solid_files(comp, out / name)
        files[name] = out / f"{name}.step"
    # one STEP per part for the FreeCAD document
    tmp = Path(tempfile.mkdtemp(prefix=f"{SLUG}_parts_"))
    index = []
    for g, parts in (("frame", frame), ("accessories", acc), ("hardware", hardware), ("gear", gear)):
        for n, p in parts.items():
            f = tmp / f"{g}__{n}.step"
            export_step(p, str(f))
            index.append({"group": g, "name": n, "file": str(f), "color": _color(g, n)})
    (tmp / "index.json").write_text(json.dumps(index), encoding="utf-8")
    files["index"] = tmp / "index.json"
    return files


def _color(group: str, name: str) -> tuple[float, float, float]:
    from eagle.render import PALETTE

    if group == "frame":
        return PALETTE["aluminium" if name.startswith("standoff") else "carbon"]
    if group == "accessories":
        a = next((x for x in ACC.build_all() if name.startswith(x.name)), None)
        return PALETTE[a.color] if a else PALETTE["shell"]
    if group == "hardware":
        return PALETTE["hardware"]
    gear = G.build()
    return PALETTE[gear[name][1]] if name in gear else PALETTE["pcb"]


SCRIPT = r"""
import json, os, sys
import FreeCAD as App, Part
idx, target, result, label = sys.argv[-4:]
prefs = App.ParamGet("User parameter:BaseApp/Preferences/Document")
keep_thumbnail = prefs.GetBool("SaveThumbnail", True)
prefs.SetBool("SaveThumbnail", False)  # no GL context, so no real preview to store
doc = App.newDocument(label)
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
        if index:
            shutil.rmtree(index.parent, ignore_errors=True)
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
        LABEL,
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
    ok, text = AN.verdict()
    data = {
        "model": "Euler-Bernoulli cantilever: rigid inboard of the hull line, unibody plate and brace ear as one "
        "section out to the outer brace bolt, the unibody arm alone from there to the motor; first mode by "
        "Rayleigh's quotient on the static shape",
        "E_MPa": AN.E,
        "strength_MPa": AN.STRENGTH,
        "target_Hz": AN.TARGET_HZ,
        "prop_band_Hz": list(AN.BAND_HZ),
        "tip_mass_g": AN.tip_mass(),
        "tip_mass_total_g": round(sum(AN.tip_mass().values()), 1),
        "fairing_and_pin_g": round(AN.line_mass(), 1),
        "arms": [r.__dict__ for r in AN.arm_study()],
        "chosen_arm": AN.chosen().__dict__,
        "target_reached": ok,
        "verdict": text,
        "min_tip_gap_mm": round(AN.min_tip_gap(), 1),
        "body_clearance_mm": round(AN.body_clearance(), 1),
    }
    (OUT / "analysis").mkdir(parents=True, exist_ok=True)
    (OUT / "analysis" / "studies.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (OUT / "analysis" / "studies.txt").write_text(AN.tables() + "\n", encoding="utf-8")
    return data


def fastening() -> dict:
    """Every joint, for the manifest: the screws with how each is reached, what is trapped, what is glued."""

    def access(s) -> str:
        if s.bench:
            return "on the bench"
        return "behind " + ", ".join(c.rstrip("_") for c in s.covered_by) if s.covered_by else "open"

    return {
        "screws": [
            {
                "name": s.name,
                "screw": f"{s.size} x {s.length:g} {s.head}",
                "through": list(s.clamps),
                "into": s.into,
                "thread": s.thread,
                "engagement_mm": round(s.engagement, 2),
                "access": access(s),
                "washer": s.washer,
                "alternative_pattern": s.alt,
                "note": s.note,
            }
            for s in F.screws()
        ],
        "trapped": [
            {"name": c.name, "parts": list(c.parts), "by": list(c.by), "play_mm": c.play} for c in F.captures()
        ],
        "glued": [{"name": b.name, "part": b.part, "to": b.to, "glue": b.glue} for b in F.bonds()],
    }


def manifest(cut: list, prints: list) -> dict:
    arm = AN.chosen()
    return {
        "name": NAME,
        "style": STYLE,
        "layout": P.LAYOUT,
        "units": "mm",
        "datum": "origin = centre of the stack; +X right, +Y front, +Z up; Z = 0 underside of the unibody plate",
        "heights_z": {
            "main_plate": [P.Z_BOTTOM, P.Z_CLAMP],
            "brace_plate": [P.Z_CLAMP, P.Z_FLOOR],
            "top_deck": [P.Z_DECK, P.Z_TOP],
            "shell_split": P.Z_SPLIT,
            "belly": P.Z_BELLY,
            "ground": P.Z_GROUND,
        },
        "wheelbase": P.WHEELBASE,
        "prop": {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "min_tip_gap": round(AN.min_tip_gap(), 1)},
        "body_clearance": round(AN.body_clearance(), 1),
        "motors": {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()},
        "arm": {k: round(v, 1) if isinstance(v, float) else v for k, v in arm.__dict__.items()},
        "arm_target_hz": AN.TARGET_HZ,
        "carbon": cut,
        "carbon_mass_g": round(sum(r["mass_g"] * r["qty"] for r in cut), 1),
        "printed": prints,
        "skin_mass_g": round(sum(r["mass_g_solid"] * r["qty"] for r in prints), 1),
        "printed_clashes": ACC.clashes(),
        "hardware": F.hardware(),
        "hardware_mass_g": F.hardware_mass(),
        "fastening": fastening(),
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
