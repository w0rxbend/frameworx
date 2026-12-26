"""Every file a builder needs: cut files for the carbon, print files, assemblies (STEP, STL and a FreeCAD document,
screws included), the arm study, and a manifest with the numbers, the hardware list and every joint. The folders are
emptied first, so they hold what this code makes and nothing else. Shared: the names come from params.py."""

import json
import os
import shutil
import subprocess
import tempfile
from copy import deepcopy
from pathlib import Path

from build123d import Compound, ExportDXF, Mesher, Part, Unit, export_step, export_stl

from . import accessories as ACC
from . import aircraft as X
from . import arm_module as M
from . import bay as B
from . import carbon as C
from . import fastening as F
from . import gear as G
from . import layout as L
from . import params as P
from .hardware import body
from .service import table

OUT = Path(__file__).resolve().parents[2] / "exports"
FREECAD = os.environ.get("FREECAD_APPRUN", "")
NAME = f'{P.LABEL} 7"'
FCSTD = f"{P.LABEL}-7inch.FCStd"


def _with(stem: Path, ext: str) -> Path:
    # not Path.with_suffix: a stem like "bottom_plate_2.5mm_x1" would lose ".5mm_x1"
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
    """One file per plate, turned so that the sheet's fibres run along the drawing's X and Y."""
    shutil.rmtree(OUT / "cnc", ignore_errors=True)
    rows = []
    for key, make in C.PLATES.items():
        plate = make()
        stem = OUT / "cnc" / plate.stem
        stem.parent.mkdir(parents=True, exist_ok=True)
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(plate.cut_face)
        dxf.write(str(_with(stem, ".dxf")))
        _solid_files(plate.solid(), stem)
        rows.append(
            {
                "part": key,
                "file": stem.name,
                "thickness": plate.thickness,
                "qty": plate.count,
                "area_mm2": round(plate.face.area, 1),
                "mass_g": round(plate.mass, 1),
            }
        )
    return rows


def print_files() -> list[dict]:
    shutil.rmtree(OUT / "print", ignore_errors=True)
    rows = []
    (OUT / "print" / "stl").mkdir(parents=True)
    for acc in ACC.build_all():
        bedded = acc.design.part  # the very solid that printcheck.py judged
        _solid_files(bedded, OUT / "print" / "step" / acc.name, OUT / "print" / "3mf" / f"{acc.name}.3mf")
        os.replace(OUT / "print" / "step" / f"{acc.name}.stl", OUT / "print" / "stl" / f"{acc.name}.stl")
        size = bedded.bounding_box().size
        rows.append(
            {
                "part": acc.name,
                "title": acc.title,
                "qty": acc.qty,
                "material": acc.material,
                "volume_cm3": round(bedded.volume / 1000, 2),
                "mass_g_solid": round(bedded.volume * M.RHO_PRINT[acc.material], 1),
                "size_mm": [round(size.X, 1), round(size.Y, 1), round(size.Z, 1)],
                "print_face": acc.design.note,
                "held_by": acc.hardware,
                "notes": acc.notes,
                "in_assembly": acc.in_assembly,
            }
        )
    return rows


def screw_solids() -> dict:
    """The screws that are bought and fitted (one motor pattern, not both), as solids for the assembly."""
    return {s.name.replace("/", "_"): body(s) for s in F.screws() if not s.alt}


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
    shutil.rmtree(OUT / "assembly", ignore_errors=True)
    frame, acc = C.parts(), ACC.placed()
    gear = {n: p for n, (p, _c, _o) in G.build().items()} | G.props() | G.straps() | B.ties()
    hardware = screw_solids()
    out = OUT / "assembly"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, parts in ((f"{P.SLUG}_frame", frame), (f"{P.SLUG}_complete", {**frame, **acc, **hardware})):
        _solid_files(assembled(parts), out / name)
        files[name] = out / f"{name}.step"
    # one STEP per part for the FreeCAD document
    tmp = Path(tempfile.mkdtemp(prefix=f"{P.SLUG}_parts_"))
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
    from .render import PALETTE

    if group == "frame":
        return PALETTE["aluminium" if name.startswith("post") else "carbon"]
    if group == "accessories":
        return PALETTE[next(a.color for a in ACC.build_all() if name in a.placed())]
    if group == "hardware":
        return PALETTE["hardware"]
    gear = G.build()
    return PALETTE[gear[name][1] if name in gear else "prop" if name.startswith("prop") else "soft"]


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
        P.LABEL,
    ]
    # The GUI is only needed for the view colours; nothing is drawn. Without GL integration Qt never asks the
    # virtual display for GLX, which the AppImage's bundled Qt cannot always get from Xvfb ("Could not
    # initialize GLX", then an abort).
    env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
    result.unlink(missing_ok=True)
    run = subprocess.run(cmd, timeout=900, capture_output=True, env=env)
    if result.exists():
        return json.loads(result.read_text(encoding="utf-8"))
    tail = run.stderr.decode(errors="replace").strip().splitlines()[-1:] if run.stderr else []
    return {"error": "FreeCAD wrote no result", "exit": run.returncode, "stderr": tail}


def analysis() -> dict:
    data = X.study()
    (OUT / "analysis").mkdir(parents=True, exist_ok=True)
    (OUT / "analysis" / "studies.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (OUT / "analysis" / "studies.txt").write_text(X.study_text() + "\n", encoding="utf-8")
    return data


def balance() -> dict:
    """All-up mass and centre of gravity with every pack, from the assumed masses of the gear."""
    out = {}
    for pack in G.PACKS:
        total, at = X.balance(pack)
        out[pack] = {"all_up_g": round(total), "centre_mm": [round(v, 1) for v in at]}
    return out


STUDY_KEYS = ("modes_hz", "twist_hz", "hover_hz", "arm_bolts_class", "f_side_joint", "f_up_joint")
STUDY_KEYS += ("f_up_outer_bolt_gives", "f_up_bare_arm_n")


def manifest(cut: list, prints: list, study: dict) -> dict:
    hits, pressed = ACC.pairs()
    return {
        "name": NAME,
        "style": P.STYLE,
        "layout": P.LAYOUT,
        "units": "mm",
        "datum": "origin = centre of the stack; +X right, +Y front, +Z up; Z = 0 underside of the floor plate",
        "heights_z": {
            "ground": L.Z_GROUND,
            "floor": [0.0, L.Z_ARM],
            "arms": [L.Z_ARM, L.Z_CLAMP],
            "clamp": [L.Z_CLAMP, L.Z_FLOOR],
            "deck": [L.Z_DECK, L.Z_TOP],
            "canopy_roof": L.Z_ROOF,
            "tail_pod_roof": L.Z_POD,
        },
        "wheelbase": P.WHEELBASE,
        "prop": {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "min_tip_gap": round(C.tip_gap(), 1)},
        "motors": {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()},
        "weave": {
            "rule": "the sheet's fibres run along X and Y of every cut file",
            "on_the_aircraft_deg": {n: round(make().weave, 1) for n, make in C.PLATES.items()},
            "off_an_arm_deg": {n: round(v, 1) for n, v in C.weaves().items()},
        },
        **{k: study[k] for k in STUDY_KEYS},
        "carbon": cut,
        "carbon_mass_g": round(C.masses()["carbon"], 1),  # not from the rounded masses of the parts
        "printed": prints,
        "skin_mass_g": round(sum(r["mass_g_solid"] * r["qty"] for r in prints), 1),
        "printed_clashes": hits,
        "printed_pressed_mm3": pressed,
        "hardware": F.hardware(),
        "hardware_mass_g": F.hardware_mass(),
        "frame_mass_g": {k: round(v, 1) for k, v in X.masses().items()},
        "balance": balance(),
        "service": table(X.every_job()),
        "view_blocked_percent": {f"{tilt:g} deg": r["blocked"] for tilt, r in X.view().items()},
        "props_in_view_percent": {f"{tilt:g} deg": v for tilt, v in X.props_seen().items()},
        "fastening": F.joints(),
    }


def export_all() -> dict:
    cut = cut_files()
    prints = print_files()
    files = assemblies()
    m = manifest(cut, prints, analysis())
    m["freecad"] = freecad_document(files["index"])
    (OUT / "manifest.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    return m
