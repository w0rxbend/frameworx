"""Every file a builder needs: cut files for the carbon, print files for the skin, assemblies, a manifest."""

import copy
import json
import os
import struct
import subprocess
import tempfile
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import count, product
from math import dist, floor, hypot
from pathlib import Path

from build123d import Compound, ExportDXF, Location, Mesher, Part, Unit, export_step, export_stl
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

from . import accessories as ACC
from . import analysis as AN
from . import arm as A
from . import fastening as FS
from . import gear as G
from . import geometry as GEO
from . import params as P
from .checks import CARBON, PETG, TPU, frame_mass
from .hardware import body

OUT = Path(__file__).resolve().parents[2] / "exports"
FREECAD = os.environ.get("FREECAD_APPRUN", "")


WELDS = (0.0002, 0.0003, 0.001)  # mm: points of neighbouring faces' meshes this close are one point


def welded(points: list, triangles: list, weld: float) -> tuple[list, list]:
    """The mesh with its near-coincident points merged. OCCT meshes face by face, and where two faces meet in a
    sliver their points can miss each other by a micron: a crack that lib3mf refuses. Once merged, such a sliver may
    be left as two triangles back to back, which cancel out."""
    cells: dict[tuple, list] = defaultdict(list)
    steps = tuple(product((0, 1, -1), repeat=3))
    keep, index = [], []
    for p in points:
        c = tuple(floor(v / weld) for v in p)
        near = (n for i, j, k in steps for n in cells.get((c[0] + i, c[1] + j, c[2] + k), ()))
        n = next((n for n in near if dist(keep[n], p) <= weld), None)
        if n is None:
            n = len(keep)
            keep.append(p)
            cells[c].append(n)
        index.append(n)
    out: dict[tuple, list] = {}
    for t in triangles:
        a, b, c = (index[i] for i in t)
        if len({a, b, c}) < 3:
            continue
        a, b, c = min((a, b, c), (b, c, a), (c, a, b))  # the same triangle always reads the same way
        if out.get((a, c, b)):
            out[(a, c, b)].pop()
        else:
            out.setdefault((a, b, c), []).append([a, b, c])
    return keep, [t for same in out.values() for t in same]


FLAT = 0.000001  # mm: a triangle this low has no area
SLIVER = 0.00002  # mm: a triangle lower than this is turned away
TOUCH = 0.001  # mm: how far the surface may move where two sheets that share an edge are parted
MESHES = ((0.01, 0.1), (0.007, 0.07), (0.005, 0.05), (0.015, 0.15), (0.02, 0.2))  # chord, mm, and angle, rad
VOLUME_TOL = 0.01  # how far a mesh's volume may be off the solid's: 0.02 mm of chord alone takes 1.5 % off a thin skin


def _height(a, b, c) -> tuple[float, int, float]:
    """A triangle's height over its longest side, which corner stands opposite that side, and its length."""
    sides = (dist(b, c), dist(c, a), dist(a, b))
    k = sides.index(max(sides))
    return hypot(*_cross(a, b, a, c)) / (sides[k] or 1.0), k, sides[k]


def _cross(a, b, c, d) -> tuple[float, float, float]:
    """The cross product of a-b and c-d."""
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = d[0] - c[0], d[1] - c[1], d[2] - c[2]
    return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx


def _normal(a, b, c) -> tuple:
    n = _cross(a, b, a, c)
    return tuple(v / hypot(*n) for v in n)


def mended(points: list, triangles: list) -> list:
    """The mesh without its flat triangles. A flat one has a corner on its own longest side: the triangle across that
    side is cut in two at the corner, and the flat one is gone. No point moves."""
    tris: dict[int, tuple] = {}
    owners, heap, turns = defaultdict(set), [], 0
    number = count()

    def add(t):
        i = next(number)
        tris[i] = t
        for k in range(3):
            owners[(t[k], t[(k + 1) % 3])].add(i)
        height, _k, longest = _height(*(points[p] for p in t))
        if height <= SLIVER:
            heappush(heap, (-longest, i))

    def drop(i):
        t = tris.pop(i)
        for k in range(3):
            owners[(t[k], t[(k + 1) % 3])].discard(i)

    for t in triangles:
        add(tuple(t))
    while heap and turns < 100000:
        i, turns = heappop(heap)[1], turns + 1
        if i not in tris:
            continue
        t = tris[i]
        height, k, longest = _height(*(points[p] for p in t))
        b, c, a = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
        across = owners[(a, c)]
        if not across:
            continue
        j = next((j for j in across if b in tris[j]), min(across))
        d = next(p for p in tris[j] if p not in (a, c))
        if d != b:  # only for the better, or two thin ones would be turned to and fro for ever
            now = (round(min(height, _height(*(points[p] for p in tris[j]))[0]), 8), -longest)
            then = min(_height(*(points[p] for p in t))[0] for t in ((a, b, d), (b, c, d)))
            if (round(then, 8), -dist(points[b], points[d])) <= now:
                continue
        drop(i)
        drop(j)
        if d != b:  # two flat ones back to back just go
            add((a, b, d))
            add((b, c, d))
    return [list(t) for t in tris.values()]


def unfolded(triangles: list) -> list:
    """The mesh without its folds: two triangles back to back on the same three points enclose nothing."""
    waiting, gone = defaultdict(list), set()
    for i, (p, q, r) in enumerate(triangles):
        a, b, c = min((p, q, r), (q, r, p), (r, p, q))
        if waiting[(a, c, b)]:
            gone |= {i, waiting[(a, c, b)].pop()}
        else:
            waiting[(a, b, c)].append(i)
    return [t for i, t in enumerate(triangles) if i not in gone]


def parted(points: list, triangles: list) -> list:
    """The mesh with two sheets that share an edge parted: where a face is so thin that its two long sides are one,
    four triangles meet there. In one of the sheets the edge is turned to join the other two corners."""
    tris = [tuple(t) for t in triangles]
    for _ in range(20):
        owners = defaultdict(list)
        for i, t in enumerate(tris):
            for k in range(3):
                owners[(t[k], t[(k + 1) % 3])].append(i)
        busy: set[int] = set()
        for a, b in [e for e, o in owners.items() if len(o) > 1 and e[0] < e[1]]:
            best = None
            for i, j in product(owners[(a, b)], owners.get((b, a), ())):
                x, y = (next(p for p in tris[n] if p not in (a, b)) for n in (i, j))
                if x == y or busy & {i, j} or (x, y) in owners or (y, x) in owners:
                    continue
                turned = (a, y, x), (y, b, x)
                if min(_height(*(points[p] for p in t))[0] for t in turned) <= SLIVER:
                    continue
                gap = _gap(*(points[p] for p in (a, b, x, y)))
                if gap <= TOUCH and (best is None or gap < best[0]):
                    best = gap, i, j, turned
            if best:
                _gap_mm, i, j, (tris[i], tris[j]) = best
                busy |= {i, j}
        if not busy:
            break
    return [list(t) for t in tris]


CRACK = 0.003  # mm: how high a triangle may be that closes a crack; a real hole is wider


def filled(points: list, triangles: list) -> list:
    """The mesh with its last cracks closed: where one face's edge has a point that its neighbour's has not, a hole of
    three edges is left, thousandths of a millimetre high. One more triangle fills it."""
    edges = {(t[i], t[(i + 1) % 3]) for t in triangles for i in range(3)}
    after = {b: a for a, b in edges if (b, a) not in edges}  # along each open edge, against its triangle's own way
    more = []
    for a, b in after.items():
        c = after.get(b)
        if c is not None and after.get(c) == a and a == min(a, b, c):
            if FLAT < _height(points[a], points[b], points[c])[0] <= CRACK:
                more.append([a, b, c])
    return triangles + more


def _gap(a, b, x, y) -> float:
    """How far apart the lines a-b and x-y pass."""
    n = _cross(a, b, x, y)
    return abs(sum(k * (q - p) for k, p, q in zip(n, a, x, strict=True))) / (hypot(*n) or 1e-12)


def closed(triangles: list) -> bool:
    """Whether the mesh is watertight: every edge is used by two triangles, once each way."""
    edges = Counter((t[i], t[(i + 1) % 3]) for t in triangles for i in range(3))
    return all(n == 1 and edges.get((b, a)) == 1 for (a, b), n in edges.items())


def exact_volume(shape) -> float:
    """Volume, mm3, integrated to 0.01 %: OCCT's default is up to 0.2 % out on the top shell's trimmed faces."""
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, g, 1e-4, False, False)
    return g.Mass()


def mesh_volume(points: list, triangles: list) -> float:
    total = 0.0
    for t in triangles:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (points[p] for p in t)
        total += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
    return total / 6


def fault(points: list, triangles: list, volume: float) -> str:
    """What is wrong with a mesh of a solid this big; empty when nothing is."""
    if not closed(triangles):
        return "open edges, or edges with more than two triangles"
    if any(_height(*(points[p] for p in t))[0] <= FLAT for t in triangles):
        return "a triangle without area"
    off = mesh_volume(points, triangles) / volume - 1
    return f"volume {100 * off:+.2f} %" if abs(off) > VOLUME_TOL else ""


def sound_mesh(part: Part) -> tuple[list, list]:
    """The part's mesh, for its STL and its 3MF alike: watertight, no triangle without area, the solid's volume.
    Its points are as an STL holds them, so what passes here is what the file says."""
    volume, faults = exact_volume(part), []
    for (lin, ang), weld in product(MESHES, WELDS):
        points, triangles = Mesher._mesh_shape(copy.deepcopy(part), lin, ang)
        points, triangles = welded([struct.unpack("<3f", struct.pack("<3f", *p)) for p in points], triangles, weld)
        triangles = filled(points, parted(points, unfolded(mended(points, triangles))))
        if not (wrong := fault(points, triangles, volume)):
            return points, triangles
        faults.append(f"{lin}/{ang}/{weld}: {wrong}")
    raise RuntimeError("no sound mesh: " + "; ".join(faults))


def _write_stl(points: list, triangles: list, path: Path):
    """A binary STL."""
    with path.open("wb") as f:
        f.write(path.stem.encode("ascii").ljust(80)[:80] + struct.pack("<I", len(triangles)))
        for t in triangles:
            f.write(struct.pack("<12fH", *_normal(*(points[p] for p in t)), *(v for p in t for v in points[p]), 0))


def _write_3mf(points: list, triangles: list, path: Path):
    m = Mesher(unit=Unit.MM)
    mesh = m.model.AddMeshObject()
    mesh.SetGeometry(*Mesher._create_3mf_mesh(points, triangles))
    if not mesh.IsValid():
        raise RuntimeError(f"no valid 3mf mesh for {path.name}")
    mesh.SetName(path.stem)
    m.model.AddBuildItem(mesh, m.wrapper.GetIdentityTransform())
    m.write(str(path))


def named(stem: Path, kind: str) -> Path:
    """The file of this kind: not Path.with_suffix, which takes the end of "1.5mm" for a suffix and drops it."""
    return stem.with_name(f"{stem.name}.{kind}")


def _solid_files(part: Part, stem: Path, three_mf: Path | None = None):
    stem.parent.mkdir(parents=True, exist_ok=True)
    export_step(part, str(named(stem, "step")))
    mesh = sound_mesh(part)
    _write_stl(*mesh, named(stem, "stl"))
    if three_mf is not None:
        three_mf.parent.mkdir(parents=True, exist_ok=True)
        _write_3mf(*mesh, three_mf)


def cut_files() -> list[dict]:
    rows = []
    for key, make in GEO.PLATES.items():
        plate = make()
        stem = OUT / "cnc" / plate.stem
        stem.parent.mkdir(parents=True, exist_ok=True)
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(plate.cut_face)
        dxf.write(str(named(stem, "dxf")))
        _solid_files(plate.solid(), stem)
        area = plate.face.area
        rows.append(
            {
                "part": key,
                "file": stem.name,
                "thickness": plate.thickness,
                "qty": plate.count,
                "area_mm2": round(area, 1),
                "mass_g": round(area * plate.thickness * CARBON, 2),
                "weave": "fibres along the drawing's X axis",
                "cut_length_mm": round(plate.cut_length),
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


def together(parts: dict) -> Compound:
    """The parts in one compound, each a copy, where it sits in the model."""
    return Compound(children=[p.moved(Location()) for p in parts.values()])


def assemblies() -> dict[str, Path]:
    frame = GEO.parts()
    acc = {n.replace(":", "_"): p for n, p in ACC.placed().items()}
    screws = {"screw_" + s.name.replace("/", "_").replace(".", "_"): body(s) for s in FS.screws() if not s.alt}
    gear = {n: p for n, (p, _c, _o) in G.build().items()}
    out = OUT / "assembly"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, parts in (("droplet_frame", frame), ("droplet_complete", {**frame, **acc, **screws})):
        comp = together(parts)
        # to look at, not to print: touching parts share faces, so the STL is not one closed mesh
        export_step(comp, str(out / f"{name}.step"))
        export_stl(comp, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.2)
        files[name] = out / f"{name}.step"
    # one STEP per part for the FreeCAD document
    tmp = Path(tempfile.mkdtemp(prefix="droplet_parts_"))
    groups = {"frame": frame, "accessories": acc, "hardware": screws, "gear": gear}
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
    from .render import PALETTE

    if group == "frame":
        steel = name.startswith(("stack_nut", "stack_shim"))
        return PALETTE["carbon" if name in GEO.PLATES or name.startswith("web_") else "steel" if steel else "aluminium"]
    if group == "hardware":
        return PALETTE["steel"]
    if group == "accessories":
        a = next((x for x in ACC.build_all() if name.startswith(x.name)), None)
        return PALETTE[a.color] if a else PALETTE["shell"]
    for key in ("motor", "prop", "battery", "camera"):
        if name.startswith(key):
            return PALETTE[key]
    if name == "lollipop":
        return PALETTE["camera"]
    return PALETTE["pcb"]


SCRIPT = r"""
import json, os, sys
import FreeCAD as App, Part
idx, target, result = sys.argv[-3:]
prefs = App.ParamGet("User parameter:BaseApp/Preferences/Document")
keep_thumbnail = prefs.GetBool("SaveThumbnail", True)
prefs.SetBool("SaveThumbnail", False)  # no GL context, so no real preview to store
doc = App.newDocument("Droplet")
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
if os.path.exists(target):  # replace it: no dated .FCBak of the old file left behind
    os.remove(target)
doc.saveAs(target)
prefs.SetBool("SaveThumbnail", keep_thumbnail)
json.dump({"objects": len(doc.Objects), "gui": App.GuiUp}, open(result, "w"))
os._exit(0)
"""


def freecad_document(index: Path) -> dict:
    """Build Droplet-7inch.FCStd with FreeCAD itself, if FREECAD_APPRUN points at a FreeCAD AppRun."""
    if not FREECAD or not Path(FREECAD).exists():
        return {"skipped": "set FREECAD_APPRUN to a FreeCAD AppRun to build the .FCStd"}
    script = index.parent / "make_fcstd.py"
    script.write_text(SCRIPT)
    target = OUT / "assembly" / "Droplet-7inch.FCStd"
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
    # The GUI is only needed for the view colours; nothing is drawn. Without GL integration Qt never asks the
    # virtual display for GLX, which the AppImage's bundled Qt cannot always get from Xvfb ("Could not
    # initialize GLX", then an abort).
    env = {**os.environ, "QT_XCB_GL_INTEGRATION": os.environ.get("QT_XCB_GL_INTEGRATION", "none")}
    result.unlink(missing_ok=True)
    run = subprocess.run(cmd, timeout=900, capture_output=True, env=env)
    if result.exists():
        return json.loads(result.read_text())
    tail = run.stderr.decode(errors="replace").strip().splitlines()[-1:] if run.stderr else []
    return {"error": "FreeCAD wrote no result", "exit": run.returncode, "stderr": tail}


def manifest(cut: list, prints: list) -> dict:
    study = AN.study()
    mass = frame_mass()
    lowest = min(study["modes_hz"].values())
    return {
        "name": "Droplet 7-inch",
        "units": "mm",
        "datum": "origin = centre of the stack; +X right, +Y front, +Z up; Z = 5 the top of the upper skin, "
        "which the stack stands on",
        "wheelbase": P.WHEELBASE,
        "prop": {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "tip_gap": round(P.WHEELBASE / 2**0.5 - P.PROP_D, 1)},
        "motors": {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()},
        "heights_z": {
            "lower_skin": [P.Z_BOX, P.Z_WEB],
            "upper_skin": [P.Z_UPPER, P.Z_PLATE],
            "parting_line": P.Z_MID,
            "deck": [P.Z_DECK, P.Z_FLAT],
            "ground": P.Z_GROUND,
        },
        "modes_hz": study["modes_hz"],
        "twist_hz": study["twist_hz"],
        "arm_gate": A.mode_ok(lowest, study["hover_frame_g"])[1],
        "carbon": cut,
        "carbon_mass_g": round(sum(r["mass_g"] * r["qty"] for r in cut), 1),
        "glue_mass_g": round(mass["glue"], 1),
        "frame_mass_g": round(mass["frame"], 1),
        "hardware": FS.hardware(),
        "hardware_mass_g": FS.hardware_mass(),
        "printed": prints,
        "skin_mass_g": round(sum(r["mass_g_solid"] * r["qty"] for r in prints), 1),
        "printed_clashes": ACC.clashes(),
    }


def analysis() -> dict:
    data = {
        "model": "a beam on root springs fitted to the 3D study; prop discs against the shell's footprint",
        "E_MPa": A.E,
        "strength_MPa": A.SIGMA,
        **AN.study(),
        "wheelbase": [r.__dict__ for r in AN.wheelbase_study()],
    }
    (OUT / "analysis").mkdir(parents=True, exist_ok=True)
    (OUT / "analysis" / "studies.json").write_text(json.dumps(data, indent=1))
    (OUT / "analysis" / "studies.txt").write_text(AN.tables() + "\n")
    return data


def swept() -> None:
    """The files of parts that are gone go too."""
    for sub in ("cnc", "print/step", "print/3mf", "print/stl"):
        for f in (OUT / sub).glob("*.*"):
            f.unlink()


def export_all() -> dict:
    swept()
    cut = cut_files()
    prints = print_files()
    files = assemblies()
    analysis()
    m = manifest(cut, prints)
    m["freecad"] = freecad_document(files["index"])
    (OUT / "manifest.json").write_text(json.dumps(m, indent=1))
    return m
