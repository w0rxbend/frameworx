# Stinger 5"

**The one that started it all: a 225 mm bee-striped five-inch whose code grew up into the engine that eight other frames run on.**

![Stinger 5", assembled](exports/renders/hero.png)

Stinger is a wide-X 5-inch FPV frame in a scalloped "bee" style, plus a full kit of TPU accessories. It is sized for a
**SpeedyBee F405 stack (30.5 x 30.5)**, an **analog VTX** and a **19 mm micro camera** (a 22 mm mini variant is
included). It was the first frame of the collection, and its Python package, `stinger`, is also
**the Stinger engine**: the checks, exports and renders that Hornet, Dart, Orb, Raptor and the Tiger Line build on.

- Want the same hard points with more attitude? [Hornet](../hornet/) is the stylish sibling.
- Want the same electronics in a frame sized by calculation? [Dart](../dart/) runs on this engine too.

Every render (each part on its own, each part in its place) is collected in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is verified by calculation (see [What the checks cover](#what-the-checks-cover)),
> but nobody has cut this frame or flown it yet. Before you order carbon, print the plates in PLA and test-fit your
> electronics.

## At a glance

| | |
|---|---|
| Layout | wide-X, **225 mm** wheelbase, motors at (±88, ±70.1) mm |
| Props | up to 5.1"; 46.5 mm between blade tips side to side, 10.6 mm front to rear |
| Carbon | 5 distinct parts, **116 g**: 3 plates, arm x4, brace x2 |
| Standoffs | 4 x M3x28 (stack) + 4 x M3x35 (nose and tail), 5 mm round, 10 g |
| Motors | 22xx / 23xx, 16 x 16 mm M3 pattern |
| Stack bay | 28 mm tall; a 45.6 x 44 mm ESC fits between the standoffs |
| Battery | 6S 1100-1300 mAh class, up to 38 x 78 x 40 mm, strapped on top |
| TPU | 12 kinds of parts, full installed set about 61 g |
| Checks | 56/56 frame checks, every accessory passes its own, no clashes |

## What it is, and why it looks like a bee

The plates are drawn with scallops: every bolt gets a round lobe of carbon, and the edge between two lobes dips inward
in a concave arc, like the segments of a bee's body. The plates carry ladders of chevron windows, and the bottom plate
ends in a pointed tail. That tail is the **stinger**, and it is what the frame is named after: it sits under the
antenna mount and takes the knocks when the tail meets the ground.

The style is not just paint. A scallop removes carbon where it carries nothing and keeps a full ring of material round
every hole, so the plates are light without a single carbon web under 2.5 mm.

## Hardware it is sized for

| What | Where | How it mounts |
|---|---|---|
| SpeedyBee F405 V3/V4 stack + 4-in-1 ESC | centre, on the mid plate | 30.5 x 30.5, M3x30 bolts from below through the whole sandwich |
| Analog VTX | rear bay, on the bottom plate | 20 x 20 **and** 30.5 x 30.5 holes, 3.2 mm |
| 19 mm camera (or 22 mm) | front bay | TPU mount on the front standoffs, 15-45 degree tilt |
| Receiver | front bay, between the stack and the camera | double-sided tape |
| Battery | on the top plate | four slots for a 20 mm strap, TPU pad |
| VTX antenna (SMA) + ELRS T antenna | tail | TPU mount on the rear standoffs |

Electronics sizes come from published specifications: ESC 45.6 x 44 mm, FC 41.6 x 39.4 mm, stack height 18.3 mm,
TX800 VTX 28 x 28 mm. The camera, the GPS module (22 x 20 mm) and the capacitor (10 mm can) are parameters, because
there is no single standard for them.

## How the frame works

![The carbon parts](exports/renders/cut_sheet.png)

Left to right: bottom plate, top plate, mid plate, arm, brace.

- **A sandwich.** The roots of the four arms are clamped between the bottom plate (2.5 mm) and the mid plate (2 mm).
- **An arm comes out without touching the stack.** Each arm is held by two bolts of its own; the stack bolt passes
  through an open slot in the root. Undo two bolts and slide the arm out along its axis.
- **All four arms are the same part.** The left arm is the right arm flipped over.
- **The roots butt against each other** along the X and Y axes (0.2 mm gap), so a hit on one arm is partly taken by
  its neighbours.
- **Braces** tie the lugs of the front and rear arm on each side together and stop an arm from twisting in its root.
  Each brace has two holes in the middle for a landing skid.
- **The stinger** is the tail of the bottom plate. It lies under the antenna mount and takes the ground strikes.

![The bare frame, exploded](exports/renders/frame_exploded.png)

### Heights (Z from the underside of the bottom plate)

| Layer | Z, mm |
|---|---|
| Bottom plate | 0 - 2.5 |
| Arms | 2.5 - 7.5 |
| Mid plate | 7.5 - 9.5 |
| Stack standoffs (28 mm) | 9.5 - 37.5 |
| Nose and tail standoffs (35 mm) | 2.5 - 37.5 |
| Top plate | 37.5 - 39.5 |

## What to order

### Carbon (CNC)

Files are in [`exports/cnc/`](exports/cnc): DXF (millimetres, only arcs and lines, no splines), STEP and STL.

| Part | Qty | Thickness, mm | Size, mm | Mass, g |
|---|---|---|---|---|
| `plate_bottom_2.5mm` | 1 | 2.5 | 89 x 166 | 29.2 |
| `plate_top_2mm` | 1 | 2.0 | 66 x 154 | 16.3 |
| `plate_mid_2mm` | 1 | 2.0 | 89 x 77 | 8.7 |
| `arm_5mm_x4` | 4 | 5.0 | 128 x 32 | 14.6 |
| `brace_2mm_x2` | 2 | 2.0 | 9 x 82 | 1.8 |

Every inside corner has a radius of at least 1 mm (a 2 mm router bit), and every carbon web is at least 2.5 mm.
M3 holes are 3.2 mm. No chamfers needed.

### Hardware

| What | Qty | Where |
|---|---|---|
| M3x28 standoff, 5 mm round | 4 | stack corners, on the mid plate |
| M3x35 standoff, 5 mm round | 4 | nose and tail, on the bottom plate |
| M3x30 + nut (comes with the stack) | 4 | stack bolts, through the 9.5 mm sandwich |
| M3x16 button head | 4 | inner arm bolts, from below into the 28 mm standoffs |
| M3x14 button head + nyloc | 4 | outer arm bolts, nut on the mid plate |
| M3x8 button head | 12 | standoffs from below (4) and from above (8) |
| M3x12 button head + nyloc | 4 | braces to the arm lugs |
| M3x8 | 16 | motors (16 x 16 mm pattern) |

## Printed accessories (TPU)

![The printed kit](exports/renders/accessories.png)

Files are in [`exports/print/`](exports/print): STL, 3MF and STEP, already **in print orientation**. No part needs
supports.

| Part | Qty | Mass, g | How it mounts |
|---|---|---|---|
| `side_panel_left/right`: honeycomb side panels | 1 each | 6.0 | snap onto the four standoffs from outside; come off with the quad assembled |
| `camera_mount_19` / `_22`: camera mount | 1 | 5.7 / 5.1 | sleeves over the front standoffs; the camera on its own M2 screws |
| `nose_bumper`: nose bumper | 1 | 3.0 | M3x8 + nut through the nose hole |
| `arm_guard`: arm-tip guard | 4 | 2.9 | stretches over the arm, keys onto the motor screw heads |
| `tail_mount`: VTX antenna (SMA, 40 degrees) and T antenna | 1 | 5.7 | sleeves over the rear standoffs |
| `gopro_mount`: action-camera mount | 1 | 9.1 | 2 x M3x12 into the front standoffs, 2 x M3x10 + nuts |
| `gps_mount`: GPS tray, 22 x 20 mm | 1 | 2.7 | 2 x M3x12 instead of the rear top-plate screws |
| `xt60_mount`: XT60 holder | 1 | 2.5 | the same screws as the GPS tray: fit **one or the other** |
| `battery_pad`: battery pad | 1 | 3.8 | two pegs drop into the top plate's chevrons |
| `cap_holder`: saddle for a 10 mm capacitor | 1 | 0.7 | zip tie through the bottom plate's chevrons |
| `wire_clip`: motor-wire clip | 4 | 0.5 | snaps onto the arm |
| `brace_skid`: landing skid | 2 | 2.4 | 2 x M3x10 + nuts into the brace holes |

![Rear view](exports/renders/complete_rear.png)

### Printing notes

- TPU 95A, 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 25-40 % infill.
- Walls in the models are at least 1.6 mm. Holes are modelled with 0.2 mm of allowance for TPU shrinkage.
- The side panels print **top edge down** (the file is already flipped).
- Print one wire clip and one side panel first: they tell you whether your TPU grips a 5 mm standoff and the arm.
  Too tight or too loose? Change `FIT` / `CLIP_BORE` in [`accessories/kit.py`](src/stinger/accessories/kit.py).

## Assembly

1. Bottom plate, then the 4 arms, then the mid plate. Insert the stack bolts (M3x30) and the outer arm bolts.
2. Screw the inner arm bolts into the 28 mm standoffs. Tighten everything in a cross pattern.
3. The 35 mm standoffs go on the nose and the tail. Slide `camera_mount` and `tail_mount` over them.
4. Stack, VTX, camera, wiring. Braces onto the arm lugs.
5. Top plate. The side panels snap on last.

> [!CAUTION]
> Props off whenever the quad is on the bench with a battery plugged in. Charge and store LiPos with care, and fly
> where your local rules allow it.

## What the checks cover

`uv run stinger check` measures all of this on the exact geometry, not by eye:

- no two frame parts intersect; every bolt passes through all of its layers;
- the body and every accessory stay at least 2.5 mm outside the 5.1" prop discs;
- the ESC, the FC, both VTX sizes, the camera over its whole tilt range and the battery touch nothing;
- carbon webs are at least 2 mm, corner radii at least 1 mm;
- every accessory is one solid, cuts into neither the frame nor the electronics, rests on a flat face, prints without
  supports and has no walls thinner than 0.9 mm;
- the accessories, installed together, do not intersect each other.

### What is not verified, and where the assumptions are

- **Strength was not designed by calculation.** The sections were taken from typical 5" frames (a 5 mm arm, 15 mm wide
  at the root, 11 mm at the neck). See [Strength, measured afterwards](#strength-measured-afterwards) for what the
  engine's analysis says about it now.
- **TPU fits** depend on the printer and the filament, hence the test print above.
- **USB.** The window in the side panels sits on the centre of the stack, at the height of the FC board. If the
  connector on your F405 revision is elsewhere, change `GATE_Y` in
  [`accessories/side_panel.py`](src/stinger/accessories/side_panel.py).
- **Motor screws** are standard M3x8: the arm guard does not sit under the screw heads, so the thread engagement in the
  motor does not change.

### Strength, measured afterwards

When [Dart](../dart/) was designed, the engine gained a beam model (`stinger.structure`) and a finite-element check
(`stinger.fea`), and Stinger's arm became the baseline everything else is compared against. `uv run stinger analyse`
gives, for one 14.6 g arm against a 600 MPa allowable (raw numbers in
[`exports/analysis/analysis.json`](exports/analysis/analysis.json)):

| | Beam model | FEA (3D, orthotropic carbon) |
|---|---|---|
| Vertical load at the allowable | 581 N | **597 N** |
| Side load at the allowable | 1510 N | **1514 N** |
| Vertical stiffness | 139 N/mm | **119 N/mm** |
| Side stiffness | 830 N/mm | **580 N/mm** |
| First natural frequency (40 g at the tip) | 296 Hz | **251 Hz** |

![Stress under a vertical load](exports/analysis/stress_vertical.png)

These are comparisons, not datasheet values: the real plate can be weaker or stronger than 600 MPa, and nothing has
been broken on a test rig. Dart's README shows what sizing by calculation buys against these numbers.

## The Stinger engine

The `stinger` package is two things at once: the Stinger 5" design, and the engine that builds, checks, exports and
renders a frame. A sibling design depends on it as a path dependency (`stinger = { path = "../stinger" }`), imports it,
swaps in its own numbers and parts, and gets every check, every export format and every render for free.

### What is in it

| Module | What it does |
|---|---|
| [`params.py`](src/stinger/params.py) | every input dimension, and everything derived from it (motor positions, Z stack-up, standoff list) |
| [`outline.py`](src/stinger/outline.py) | 2D outlines from arcs and lines only: lobes, scallops, chevrons, slots |
| [`frame.py`](src/stinger/frame.py) | the carbon `Sheet`s (one 2D face, used for both the DXF and the solid), the standoffs, the assembled frame |
| [`equipment.py`](src/stinger/equipment.py) | stand-in models of the electronics, motors, props and battery that the checks test against |
| [`checks.py`](src/stinger/checks.py) | interference, bolt-bore probes, prop keep-out, web width, corner radius, mass |
| [`accessories/`](src/stinger/accessories/) | the printed kit; `kit.py` holds the shared fits and print rules, `check()` the checks every printed part must pass |
| [`meshcheck.py`](src/stinger/meshcheck.py) | printability: overhang and bridge area, thin-wall ray probes |
| [`structure.py`](src/stinger/structure.py), [`fea.py`](src/stinger/fea.py) | arm sizing: a fast beam model and a 3D finite-element check |
| [`export.py`](src/stinger/export.py), [`freecad.py`](src/stinger/freecad.py) | DXF, STEP, STL, 3MF, assemblies, the manifest, and a FreeCAD document built by FreeCAD itself |
| [`render.py`](src/stinger/render.py), [`previews.py`](src/stinger/previews.py) | VTK renders and the generated `GALLERY.md` |
| [`tiger.py`](src/stinger/tiger.py), `accessories/tiger_*.py` | carbon and printed parts in the Tiger Beetle style, for the Tiger Line |
| [`__main__.py`](src/stinger/__main__.py) | the CLI; `main(root, prog)` is reused by every sibling |

### How a design configures it

A sibling package does all of its configuration on import, before anything is built:

| Hook | What a design sets |
|---|---|
| `params.configure(**inputs)` | other input dimensions (wheelbase, plate thicknesses, standoff height, hard points, an arm width law); it must run before any other engine module is imported, because they read the values on import |
| `design.NAME`, `SLUG`, `DOCUMENT` | the name in the manifest, the file-name stem, the FreeCAD document name |
| `design.EXTRA_COLORS`, `design.COLOR_OF` | palette overrides (an `accent` colour, say) and per-part colours |
| `design.BOM`, `design.EQUIPMENT` | its own bill of materials, and manifest lines about what it carries |
| `design.MASS_LIMIT`, `design.TIP_MASS` | the frame-mass check limit, and the mass at the arm tip for the analysis |
| `design.EXTRA_RENDERS` | more overview images |
| `frame.SHEETS`, `frame.EXTRA` | its own carbon profiles, and extra parts such as cores or pucks |
| `checks.EXTRA_BOLTS` | more bolt axes to probe through every layer |
| `accessories.MODULES` | the printed kit: engine parts by name, its own by dotted path |
| `equipment` constants | motor size, prop thickness, battery size and position |
| `tiger.STYLE`, `tiger.ARM` | Tiger-style plates and arms |

A design's `__main__.py` is a few lines: import the design, then call `stinger.__main__.main(root=..., prog=...)`.

### Who runs on it

| Frame | How it uses the engine |
|---|---|
| [Hornet 5"](../hornet/) | the same dimensions; replaces the carbon profiles and the printed kit |
| [Dart 5"](../dart/) | its own dimensions from a calculation, a sandwich floor with cores, its own kit |
| [Orb 7"](../orb/) | 7-inch dimensions, round profiles, a cargo payload, its own kit |
| [Raptor 7"](../raptor/) | 7-inch dimensions, a computer-vision payload with a servo turret, its own kit |
| [Tiger Beetle 7"](../tiger-beetle/) | its own geometry (a measured reconstruction); the engine's renders, exports and print rules |
| [Tigerbee 5"](../tigerbee/), [Tigerbee 7" LR](../tigerbee-lr/), [Tiger Beetle V2 6" HD](../tiger-beetle-v2/) | their own dimensions, Tiger-style parts from `stinger.tiger` and `accessories/tiger_*` |

Tiger Beetle is a measured reconstruction of a third-party frame; the Tigerbees and the V2 are new designs in its
style. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

Because the engine is shared, a change here reaches nine frames. Run their checks and tests after you touch it.

## Rebuild it

Every dimension lives in [`src/stinger/params.py`](src/stinger/params.py). Change a number and everything rebuilds.

```sh
cd frames/stinger
uv sync                                  # Python 3.12, build123d 0.11
uv run stinger check                     # every check
FREECAD_CMD=/path/to/FreeCAD uv run stinger export   # exports/ (the .FCStd only if FreeCAD is found)
uv run stinger analyse                   # beam model + FEA of the arm (needs libGLU: apt install libglu1-mesa)
xvfb-run -a uv run stinger render        # exports/renders/ and GALLERY.md
uv run pytest -q
```

`export` looks for FreeCAD in `$FREECAD_CMD`, then for `freecad` / `freecadcmd` on the `PATH`. The GUI binary on a
virtual display (`FREECAD_CMD="xvfb-run -a freecad"`) writes the document with colours; the console binary writes the
same solids without them. Without a display, `render` re-runs itself under `xvfb-run`. FreeCAD itself draws nothing, so the
engine starts it with `QT_XCB_GL_INTEGRATION=none` (an AppImage build can abort when Xvfb offers it no GLX) and saves
the document without a thumbnail, which would only be a placeholder icon.

Some ideas: `T_BOTTOM = 3.0` for a thicker bottom plate; `STACK_STANDOFF_H = 25` for a lower body (the nose and tail
standoffs become 32 mm); `MOTOR_X` for a wider or narrower X on the same wheelbase.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Stinger-5inch.FCStd (FreeCAD), stinger_frame.step/.stl, stinger_complete.step/.stl
  analysis/       analysis.json and the stress plots of the arm
  renders/        overview images, parts/ (every part on its own), installed/ (every printed part in place)
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
src/stinger/      the model and the engine (build123d)
```

`Stinger-5inch.FCStd` opens in FreeCAD 1.x with the groups Carbon, Standoffs, TPU accessories and Equipment. It is a
model to look at and measure; the code is the source of truth.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
