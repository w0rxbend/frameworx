# Tigerbee 5" — freestyle in the Tiger Beetle style

**Five inches, the Tiger Beetle's face, none of its bad habits.**

A five-inch freestyle frame that borrows the face of the [Tiger Beetle 7" reconstruction](../tiger-beetle/)
(the ears and bump of its nose, the two little feet of its tail, the long deck with a camera fork and
chevrons, the diamond past the motor) and fixes what that frame gets wrong. It is the owner's own new
design, drawn from a blank page in the style of the reconstructed frame. The name once belonged to an
early attempt at redrawing the Tiger Beetle by hand; that attempt is retired, and the faithful
reconstruction now lives in [tiger-beetle](../tiger-beetle/).

> [!NOTE]
> Tigerbee is an original design *in the style of* a commercial frame.
> Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

![Tigerbee 5", fully assembled](exports/renders/hero.png)

> [!NOTE]
> **Status.** A CAD model on the same engine as the rest of the repository's frames: every geometry
> check and every test passes, and the arm is sized by a beam model and checked with FEA. Nothing has
> been cut, printed or flown yet.

Every image lives in the [gallery](exports/GALLERY.md).

## At a glance

| | |
|---|---|
| Layout | wide X, **225 mm** wheelbase, 5.1" props (pushed out to the sides, out of the camera's view) |
| Arms | **6 mm**, 18 mm wide where they leave the sandwich, 11 mm at the motor; bolt at 40 mm |
| Floor | a sandwich: 2 + 1.5 mm skins with the arms and the nose and tail rims between them |
| Standoffs | 8 identical M3×28 |
| Gear | 30.5 stack, analog VTX on 20 / 30.5 at the rear, 19 or 22 mm camera, GoPro on top |
| Props | tips 46.5 mm apart side to side, 10.6 mm front to rear |
| Carbon | **145 g** (limit 150 g), plus 8.9 g of standoffs |
| Printed kit | 19 parts, ≈ 62 g of print in the assembly |
| Checks | 59/59 frame checks; every one of the 19 printed parts passes its own checks; no clashes |

## The idea: keep the face, fix the bones

Taken from the Tiger Beetle: the nose with its two ears and a bump between them, the tail standing on
two little feet with a notch, the long top deck with a fork for the camera and chevron windows down
its length, and the diamond window at the end of each arm past the motor. The tiger orange is the
accent of the printed kit.

What changed, and why:

| | Tiger Beetle | Tigerbee |
|---|---|---|
| Layout | front and rear arms at different angles (33° and 40°) | the same angle front and rear, a wide X |
| Floor | two plates that overlap only in part | a full-length sandwich: two skins, the arms and the rims between them |
| Arms | 5 mm, width chosen by eye | 6 mm, width following the bending-moment diagram: the same mass, twice the load |
| Standoffs | two lengths on two levels | 8 identical on one deck |

The wide X moves the props out to the sides, away from the camera and the body. The sandwich runs the
full length of the body: two skins with the arms and the two core rims between them, instead of two
plates that only partly overlap.

## Hardware it is sized for

| | |
|---|---|
| Flight stack | SpeedyBee F405 V3/V4 + BLS 4-in-1 class, 30.5 × 30.5 M3 |
| VTX | analog, 20 × 20 or 30.5 × 30.5 M3, rear bay |
| FPV camera | 19 mm micro (a 22 mm mini mount is a variant) |
| Motor | 2207 class (40 g at the arm tip with a 5.1" prop and screws) |
| Battery | envelope 38 × 78 × 40 mm |
| Extras | GoPro-style action camera, GPS tray, XT60 holder, receiver T-antenna clip, VTX SMA mount |

> [!NOTE]
> The gear sizes are typical envelopes, not specific products. Measure yours against
> `exports/manifest.json` (`equipment`) before you order carbon.

## The arm: the calculation

Beam model (`stinger.structure`): the free part of the arm, a motor with its prop on the end.

| Option | Mass, g | Load at the allowable, vertical / side, N | First frequency, Hz |
|---|---|---|---|
| 5 mm, 15→11, bolt at 30 (as on Stinger) | 3.5 | 673 / 2019 | 312 |
| 6 mm, 16→10.5, bolt at 36 (as on Dart) | 3.7 | 1177 / 3091 | 507 |
| **6 mm, 18→11, bolt at 40 (chosen)** | 3.5 | 1437 / 3800 | 604 |

The two alternatives come from the design study; the chosen row is what `tigerbee analyse` reports for
the model as it stands.

The chosen arm in 3D FEA (orthotropic 0/90 carbon, clamped under the legs of the skins):

| | |
|---|---|
| Vertical load to 600 MPa | **1195 N** |
| Side load to 600 MPa | **3130 N** |
| Stiffness, vertical / side | 412 / 1711 N/mm |
| First natural frequency | **457 Hz** (≈ 27 400 rpm) |
| Arm mass | 18.9 g |

![Stress in the arm under a vertical tip load](exports/analysis/stress_vertical.png)

The beam model overestimates the frequency by about 15 % (it cannot see the compliance of the clamp),
so the absolute numbers come from the FEA. 600 MPa is a cautious limit for 0/90 cloth **along the
fibres**: cut the arms along the fibres.

## What the checks say

`tigerbee check` runs 59 frame checks and then every printed part's own list. The highlights, as
measured on the current model:

- every bolt passes every layer it crosses: stack, inner and outer arm bolts, standoff and core bolts;
- the body stays 2.5 mm outside every prop disc; prop tips are 46.5 mm apart side to side and 10.6 mm
  front to rear;
- the ESC, the FC, a 20 × 20 and a 30.5 VTX, the camera across 15–45° of tilt, the 22 mm mini camera
  and the battery all fit;
- the narrowest carbon web is 2.59 mm (on the arm; the limit is 2 mm) and no inside corner is tighter
  than R1, so a 2 mm cutter makes every part;
- 145.4 g of carbon against a 150 g limit.

One thing the checks caught: in this 28 mm bay the 22 mm camera needs a thinner cradle floor than the
engine's 1.6 mm default, so the camera mounts here use 1.2 mm (the same answer as on Dart).

## The printed kit

![All printed parts](exports/renders/accessories.png)

**Side panels, six variants:** the skirt with gills (the one in the assembly), and five that clip onto
the stack standoffs instead of it: honeycomb, armor with raised tiger stripes, **composite** (a TPU
frame + a 1.5 mm carbon insert with the stripes cut out, `cnc/panel_insert_carbon_1.5mm.dxf`) and
**LED** (the same frame + clear 1.5 mm polycarbonate with a 5 mm LED strip behind it,
`cnc/panel_insert_clear_1.5mm.dxf`).

| Part | Material | Qty | Mass, g | Size, mm |
|---|---|---|---|---|
| `skirt_right` — Skirt (side panel), right | TPU 95A | 1 | 5.9 | 21 × 135 × 28 |
| `skirt_left` — Skirt (side panel), left | TPU 95A | 1 | 5.9 | 21 × 135 × 28 |
| `panel_honeycomb` — Side panel, honeycomb *(variant)* | TPU 95A | 2 | 3.6 | 7 × 58 × 28 |
| `panel_armor` — Side panel, armor *(variant)* | TPU 95A | 2 | 4.1 | 8 × 58 × 28 |
| `panel_frame` — Composite side panel, TPU frame *(variant)* | TPU 95A | 2 | 3.6 | 28 × 58 × 7 |
| `panel_insert_carbon` — Composite side panel, carbon insert (CNC) *(variant)* | Carbon 1.5 mm | 2 | 1.6 | 19 × 40 × 2 |
| `panel_insert_clear` — LED side panel, clear insert (CNC or laser) *(variant)* | Polycarbonate 1.5 mm | 2 | 1.3 | 19 × 40 × 2 |
| `camera_mount_19` — Camera mount, micro 19 mm | TPU 95A | 1 | 4.2 | 40 × 18 × 20 |
| `camera_mount_22` — Camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 3.8 | 40 × 18 × 20 |
| `nose_shoe` — Nose shoe (bumper) | TPU 95A | 1 | 6.0 | 53 × 32 × 15 |
| `arm_guard` — Arm guard | TPU 95A | 4 | 3.1 | 34 × 37 × 9 |
| `tail_mount` — Tail mount: VTX antenna (SMA) | TPU 95A | 1 | 3.9 | 38 × 16 × 20 |
| `foot` — Foot | TPU 95A | 4 | 0.6 | 13 × 13 × 4 |
| `battery_pad` — Battery pad | TPU 95A | 1 | 5.1 | 38 × 78 × 2 |
| `antenna_clip` — Receiver antenna clip (T antenna) | TPU 95A | 1 | 1.7 | 26 × 27 × 9 |
| `wire_clip` — Motor-wire clip | TPU 95A | 4 | 0.6 | 20 × 21 × 6 |
| `gopro_mount` — Action-camera mount (GoPro prongs) | TPU 95A | 1 | 9.1 | 42 × 29 × 23 |
| `gps_mount` — GPS tray | TPU 95A | 1 | 2.7 | 39 × 27 × 8 |
| `xt60_mount` — XT60 holder *(variant)* | TPU 95A | 1 | 2.5 | 39 × 16 × 12 |

Every printed part is checked: it does not cut into the frame, does not touch the electronics or the
prop discs, lies on the bed on a flat face, prints without supports and has no walls thinner than
0.9 mm; the installed parts do not overlap each other.

## Printing and cutting

**Carbon to order:**

| Part | Thickness | Qty | File |
|---|---|---|---|
| plate_bottom | 2.0 mm | 1 | `cnc/plate_bottom_2mm.dxf` |
| plate_mid | 1.5 mm | 1 | `cnc/plate_mid_1.5mm.dxf` |
| plate_top | 2.0 mm | 1 | `cnc/plate_top_2mm.dxf` |
| arm | 6.0 mm | 4 | `cnc/arm_6mm_x4.dxf` |
| core_nose | 6.0 mm | 1 | `cnc/core_nose_6mm.dxf` |
| core_tail | 6.0 mm | 1 | `cnc/core_tail_6mm.dxf` |

Every outline is arcs and lines, the smallest radius is 1 mm (a 2 mm cutter), every web is at least
2 mm. Cut the arms along the fibres.

**Prints:** TPU 95A, 0.4 mm nozzle. Each part is exported lying on its bed face (`print/stl`,
`print/3mf`, `print/step`). The two side-panel inserts are cut from sheet rather than printed.

## Assembly notes

The full bill of materials is in `exports/manifest.json` (`bom`):

| Item | Qty | Where |
|---|---|---|
| M3 × 28 mm round standoff, OD 5 | 8 | all eight on the deck |
| M3 × 30 (with the stack) + M3 nut | 4 | stack bolts through the 9.5 mm floor |
| M3 × 18 button head | 8 | inner arm bolts and nose/tail bolts, from below into the standoffs |
| M3 × 14 button head + nyloc | 4 | outer arm bolts |
| M3 × 8 button head | 8 | top plate into the standoffs |
| M3 × 10 | 16 | motors: check your motor's thread depth |

Props off on the bench, always: arm it only when you mean to fly it. Balance-charge your packs, never
leave them charging unattended, and know your local rules before the first flight.

## Rebuild it

```bash
cd frames/tigerbee
uv sync
uv run tigerbee check     # every check
uv run tigerbee analyse   # beam model + FEA (needs libGLU)
uv run tigerbee all       # exports/: DXF, STEP, STL, 3MF, FreeCAD, renders, gallery
uv run pytest
```

The FreeCAD document is written when FreeCAD is found (a `freecad` / `freecadcmd` binary on the `PATH`,
or `FREECAD_CMD`, e.g. `FREECAD_CMD="xvfb-run -a freecad"` for colours); `--no-freecad` skips it.
Rendering uses `xvfb-run` automatically when there is no display.

> [!TIP]
> Headless box? Point `FREECAD_CMD` at FreeCAD's GUI binary (an extracted AppImage's `AppRun` works) and
> run the export under `xvfb-run -a`. The exporter starts FreeCAD with `QT_XCB_GL_INTEGRATION=none` and
> saves the document without a thumbnail: a bundled Qt cannot always get GLX from Xvfb and would abort.

The Tiger Beetle style (the outlines of the floor, the deck and the arm) is a shared module of the
[Stinger engine](../stinger/), `stinger/tiger.py`; the family's accessories are
`stinger/accessories/tiger_*.py`. This frame's dimensions are all in `src/tigerbee/__init__.py`.

## Map of the exports

| Path | What |
|---|---|
| `exports/cnc/` | each carbon part as DXF, STEP and STL, plus the DXFs of the side-panel inserts |
| `exports/print/stl`, `print/3mf`, `print/step` | each printed part, lying on its bed face |
| `exports/assembly/` | `tigerbee_frame` and `tigerbee_complete` as STEP and STL; `Tigerbee-5inch.FCStd` |
| `exports/analysis/` | `analysis.json` (beam model and FEA) and the two stress plots |
| `exports/renders/` | the quad from every side, the bare and exploded frame, the cut sheet, every part alone (`parts/`) and in place (`installed/`) |
| `exports/GALLERY.md` | every render on one page |
| `exports/manifest.json` | masses, equipment, the bill of materials, every check with its measured value |

## What has not been verified

- Nothing has been made yet; the TPU fits use the rules that work on the repository's other frames.
- The FEA models a single arm, rigidly clamped; the real frequency will be a little lower.
- The equipment sizes (stack, VTX, camera, battery) are typical envelopes, not specific products.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
