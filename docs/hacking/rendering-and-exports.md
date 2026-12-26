# Rendering and exports

What `export` and `render` write, file by file: the cut files, the print files, the assemblies, the manifest, the FreeCAD document, the renders and the gallery. Also how they stay reproducible, and what to install when you want all of it on a headless machine.

## The `exports/` tree

Every frame writes the same layout:

```
exports/
  cnc/            carbon: <part>_<t>mm[_x<qty>][_weave0].dxf, .step, .stl
  print/
    stl/          every printed part, lying on its print face
    3mf/
    step/
  assembly/
    <slug>_frame.step / .stl       the carbon and standoffs (Armor Line: with its screws)
    <slug>_complete.step / .stl    the frame plus every installed printed part (no gear)
    <Name>-<size>inch.FCStd        the FreeCAD document, if FreeCAD was found
  analysis/       studies or analysis.json, stress plots
  renders/        PNGs: the quad, the frame, the cut sheet, every part alone and in place
  manifest.json   the machine-readable summary
  GALLERY.md      every render on one page
```

The files are committed. A pull request that changes geometry should also change `exports/`, and the diff of `manifest.json` is the quickest review of what moved.

## Cut files

| Format | Written by | Settings |
|---|---|---|
| DXF | the 2D face of each sheet, through ezdxf | millimetres, `LINE`, `ARC`, `CIRCLE` only; ezdxf's random GUIDs and timestamps pinned so a rebuild gives the same bytes |
| STEP | the extruded sheet | millimetres; a fixed timestamp (`2000-01-01T00:00:00`) for the same reason |
| STL | the extruded sheet | linear deflection 0.02 mm, angular 0.1 rad (engine) |

See [Carbon cutting](../guides/carbon-cutting.md) for what to do with them.

## Print files

Every printed part is modelled installed and laid on its print face by the exporter. STL for any slicer, 3MF for slicers that prefer it, STEP for CAD.

The 3MF writer on the clad frames retries when OCCT's mesher leaves a broken triangle on a spline face (Swift's light pipe did, at 0.02 mm). The Shell Line tries five meshes from 0.005 to 0.02 mm of chord and takes the first that is closed and keeps the solid's volume; the Armor Line starts at 0.04 mm, then tries 0.02 and 0.08. Assembly STLs use a coarser mesh (0.05 mm, 0.2 rad on the engine): they are for looking at, not for printing.

## The manifest

`exports/manifest.json` records dimensions, motor positions, stack-up heights, every carbon part with its mass and files, every printed part with its material, size, mass, hardware and notes, the bill of materials (engine frames, Shell Line, Armor Line), check results, and the FreeCAD result. Its keys are described in [Parametric design](../concepts/parametric-design.md#the-manifest).

Masses are computed from volumes: carbon 1.55 g/cm³, aluminium 2.7, PETG 1.27, TPU 1.21, polycarbonate 1.2, PA-CF 1.2 (Swan, Coral). Printed masses are for a solid print, so they are upper bounds.

## The FreeCAD document

The `.FCStd` is for people who want to open the quad in a CAD program, measure things, hide parts or make a drawing. **It is an output, never a source.** Edit the Python, not the document.

FreeCAD is driven as a subprocess, so it is never a Python dependency. Each solid is handed over as an exact BREP file and becomes a `Part::Feature` in its installed position.

| | Engine frames, Tiger Beetle | Standalone frames |
|---|---|---|
| Finds FreeCAD via | `FREECAD_CMD` (shell-split), else `freecad`, `FreeCAD`, `freecadcmd` or `FreeCADCmd` on the `PATH` | `FREECAD_APPRUN`, which must point at an existing FreeCAD AppImage `AppRun` |
| Runs | the command you gave, with the build script | `xvfb-run -a -s "-screen 0 1280x1024x24" $FREECAD_APPRUN freecad <script> ...` |
| Groups | Carbon, Standoffs, TPU accessories, Equipment (reference only) | Frame, Accessories, Gear |
| Timeout | 900 s | 900 s |
| Manifest records | `{"file", "gui", "features", "invalid"}` | `{"objects", "gui"}` or `{"skipped": "set FREECAD_APPRUN ..."}` |
| To skip it | `--no-freecad`, or have no FreeCAD | leave `FREECAD_APPRUN` unset |

Notes from the engine's `freecad.py` (the standalone exporters do the same where it applies):

- **Colours need the GUI.** FreeCAD keeps colours in its view providers, which only exist when the GUI is up. Run the GUI binary on a virtual display to get them; the console binary writes the same solids without colours.
- **Qt and Xvfb.** FreeCAD is started with `QT_XCB_GL_INTEGRATION=none`, because an AppImage's bundled Qt cannot always get GLX from Xvfb and aborts. The document is saved without a thumbnail for the same reason. Every standalone exporter sets both too.
- **The document is re-opened and checked** after saving: the manifest's `features` is the number of solids found in it and `invalid` lists any that are null or invalid.
- **Equipment is hidden by default** where it would get in the way (props, battery), and semi-transparent where it is a reference volume.

### Setting it up with an AppImage

```sh
# once: unpack the AppImage somewhere stable
./FreeCAD_*.AppImage --appimage-extract
mv squashfs-root ~/.cache/frameworx-freecad/squashfs-root

# standalone frames
FREECAD_APPRUN=~/.cache/frameworx-freecad/squashfs-root/AppRun uv run --frozen swift export

# engine frames: the AppRun dispatches to the binary named by its first argument
FREECAD_CMD="xvfb-run -a $HOME/.cache/frameworx-freecad/squashfs-root/AppRun freecad" uv run --frozen dart export
```

`just export <slug>` does both for you when an AppRun exists at `~/.cache/frameworx-freecad/squashfs-root/AppRun` (or wherever `FREECAD_APPRUN` points).

## Renders

Renders are VTK, off-screen, from the same solids as the exports. Two families of renderer, the same idea:

| | Engine frames | Standalone frames |
|---|---|---|
| Code | `stinger/render.py`, `stinger/previews.py` | `<package>/render.py`, `<package>/gallery.py` |
| Display | re-runs itself under `xvfb-run -a -s "-screen 0 1600x1200x24"` when `DISPLAY` is unset | needs a display: wrap it in `xvfb-run -a` |
| Standard views | `hero`, `complete_rear`, `complete_side`, `complete_top`, `nose`, `frame`, `frame_top`, `frame_exploded`, `cut_sheet`, `accessories` | mostly the same set, plus frame-specific views (Swift: `belly`, `low`, `light_bar`, `pod`, `skin`, `tail`, `xray`; the Armor Line: `belly`, `low`, `skin`, `tail`, `xray`, `fastening`, `fastening_under`; Coral: `belly`, `low`, `frame_low`, `leg`, `unibody`, `print_plate`, `tail`, and no `cut_sheet`, since it has no carbon) |
| Per part | `renders/parts/<name>.png` (every carbon and printed part), `renders/installed/<name>.png` (each printed part in place, the rest in carbon grey) | `renders/parts/<name>.png` for each printed part (the carbon is in `cut_sheet`); `renders/installed/<name>.png` on the Shell Line, Swan, Coral, Apex and Longbow, not on the Armor Line |

A design adds its own hero shots through `design.EXTRA_RENDERS` on the engine, or in its gallery module on standalone frames. Tiger Beetle also draws the model back over both scans (`overlay_scan_1.png`, `overlay_scan_2.png`) and prints the fit numbers.

`GALLERY.md` is written alongside: every render, captioned, grouped as the quad, the arm analysis, carbon parts and printed parts. It is the fastest way to review a change visually on GitHub.

## Web models

The microsite's 3D viewer uses compressed glTF models, `site/public/models/<slug>.glb` with a `<slug>.json` beside it (units, bounding box, triangle count, parts with their exploded-view offsets, a camera). They are built from the exports by the tools in `tools/web3d/` (`just web3d [slugs]`). When a model is missing, the site falls back to the hero render.

## Release zips

`tools/release/package.sh <slug>` (or `just release-zip <slug>`) writes `dist/<slug>-exports.zip` and `dist/SHA256SUMS`. Each zip unpacks into `<slug>/` and contains the frame's `exports/`, `README.md`, `frame.json`, `LICENSE` and `LICENSE-HARDWARE`. Only files git knows about go in (no editor backups, no FreeCAD lock files), entries are sorted, and timestamps are pinned to the commit time, so the same commit gives the same bytes. Every archive is integrity-tested and run through the English guard before it is listed. More in [CI/CD](../project/ci-cd.md#releases).

## Headless checklist

On a fresh Ubuntu machine, these system packages are what CI installs for VTK, gmsh and the virtual display:

```sh
sudo apt-get install -y --no-install-recommends \
  xvfb xauth libgl1 libglx-mesa0 libgl1-mesa-dri libegl1 libglu1-mesa \
  libx11-6 libxext6 libxrender1 libxcursor1 libxfixes3 libxft2 libxinerama1 \
  libfontconfig1 libexpat1 libgomp1 fonts-dejavu-core
```

Then `uv sync --frozen` in the frame and you can check, test, export and render without a monitor.
