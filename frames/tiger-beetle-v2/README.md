# Tiger Beetle V2 6" HD — built for digital video

**A tall rear bay for a digital air unit, a 20 mm HD camera up front, two antennas splayed at the tail,
and props kept out of a 150° view.**

A six-inch for a digital HD video system, in the style of the
[Tiger Beetle 7" reconstruction](../tiger-beetle/), and the owner's own new design. Digital systems ask
for their own things from a frame: a tall rear bay for the video transmitter with its fan, a mount for a
20 mm HD camera, two antennas well apart at the tail, and props outside a wide-angle field of view. The
V2 name once belonged to an early attempt at redrawing the Tiger Beetle by hand; that attempt is
retired, and this is a new frame from a blank page.

> [!NOTE]
> Tiger Beetle V2 is an original design *in the style of* a commercial frame.
> Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

![Tiger Beetle V2 6" HD, fully assembled](exports/renders/hero.png)

> [!NOTE]
> **Status.** A CAD model on the same engine as the rest of the repository's frames: every geometry
> check and every test passes, and the arm is sized by a beam model and checked with FEA. Nothing has
> been cut, printed or flown yet.

Every image lives in the [gallery](exports/GALLERY.md).

## At a glance

| | |
|---|---|
| Layout | wide X, **265 mm** wheelbase, 6" props (pushed out to the sides, out of the HD camera's view) |
| Arms | **6 mm**, 20 mm wide where they leave the sandwich, 12 mm at the motor; bolt at 46 mm |
| Floor | a sandwich: 2 + 1.5 mm skins with the arms and the nose and tail rims between them |
| Standoffs | 8 identical M3×30 (a VTX with a fan is taller than an analog one) |
| Gear | 30.5 stack; digital VTX up to 36 × 36 × 15 mm on 30.5 / 20; 20 mm HD camera (19 and 22 mm mounts too); two antennas |
| Props | tips 57.6 mm apart side to side, 9.2 mm front to rear |
| Carbon | **173 g** (limit 175 g), plus 9.5 g of standoffs |
| Printed kit | 18 parts, ≈ 64 g of print in the assembly |
| Checks | 59/59 frame checks; every one of the 18 printed parts passes its own checks; no clashes |

## The idea: the Tiger Beetle, re-cut for HD

Taken from the Tiger Beetle: the nose with its two ears and a bump between them, the tail standing on
two little feet with a notch, the long top deck with a fork for the camera and chevron windows down
its length, and the diamond window at the end of each arm past the motor. The accent is a cool cyan.

What changed, and why:

| | Tiger Beetle | Tiger Beetle V2 6" HD |
|---|---|---|
| VTX bay | low, for an analog VTX | 30 mm tall, 30.5 and 20 mm holes, a window for the fan |
| Camera | a mount for a 19 mm analog camera | 20 mm HD by default, 19 and 22 mm mounts as variants |
| Antennas | one SMA | two tubes 70° apart, leaning back: clear of the props and the side panels |
| Layout and floor | different arm angles, two plates that overlap | a wide X, a full-length sandwich |

The X is wide because an HD camera sees about 150°: the props have to move out to the sides to stay out
of the picture. The floor is a sandwich (as on Dart), and the 6 mm arms are sized for a six-inch motor.

## Hardware it is sized for

| | |
|---|---|
| Flight stack | SpeedyBee F405 V3/V4 + BLS 4-in-1 class, 30.5 × 30.5 M3 |
| VTX | digital HD air unit up to 36 × 36 × 15 mm with its fan, on 30.5 or 20 mm holes, rear bay |
| Camera | HD camera 20 mm wide on the front mount (19 and 22 mm mounts too) |
| Motor | 2507 class, 31 mm can (48 g at the arm tip with a 6" prop and screws) |
| Battery | envelope 40 × 95 × 40 mm: 6S 1500–2200 mAh, behind the action-camera mount |
| Antennas | two, on the twin antenna mount at the tail |

> [!NOTE]
> The gear sizes are typical envelopes, not specific products. Measure yours against
> `exports/manifest.json` (`equipment`) before you order carbon.

## The arm: the calculation

Beam model (`stinger.structure`): the free part of the arm, a motor with its prop on the end.

| Option | Mass, g | Load at the allowable, vertical / side, N | First frequency, Hz |
|---|---|---|---|
| 6 mm, 18→11, bolt at 40 | 5.9 | 998 / 2927 | 314 |
| **6 mm, 20→12, bolt at 46 (chosen)** | 5.5 | 1238 / 3865 | 392 |
| 7 mm, 18→11, bolt at 46 | 5.8 | 1522 / 3725 | 472 |

The two alternatives come from the design study; the chosen row is what `tigerbeetle-v2 analyse`
reports for the model as it stands.

The chosen arm in 3D FEA (orthotropic 0/90 carbon, clamped under the legs of the skins):

| | |
|---|---|
| Vertical load to 600 MPa | **1091 N** |
| Side load to 600 MPa | **3409 N** |
| Stiffness, vertical / side | 232 / 1252 N/mm |
| First natural frequency | **317 Hz** (≈ 19 000 rpm) |
| Arm mass | 23.7 g |

![Stress in the arm under a vertical tip load](exports/analysis/stress_vertical.png)

The first natural frequency by FEA is **317 Hz**, about 19 000 rpm. That is above a six-inch motor's
revs in a hover, but the margin is thinner than on the other frames. If you fly hard with a heavy HD
camera, the 7 mm arm (row 3) buys about a fifth more in the beam model (472 vs 392 Hz, 1522 vs 1238 N
vertical).

The beam model overestimates the frequency by about 15 % (it cannot see the compliance of the clamp),
so the absolute numbers come from the FEA. 600 MPa is a cautious limit for 0/90 cloth **along the
fibres**: cut the arms along the fibres.

## What the checks say

`tigerbeetle-v2 check` runs 59 frame checks and then every printed part's own list. As measured on the
current model:

- every bolt passes every layer it crosses: stack, inner and outer arm bolts, standoff and core bolts;
- the body stays 2.5 mm outside every prop disc; prop tips are 57.6 mm apart side to side and 9.2 mm
  front to rear;
- the ESC, the FC, a 20 × 20 and a 30.5 VTX, the camera across 15–45° of tilt, the 22 mm mini camera
  and the battery all fit;
- the narrowest carbon web is 2.75 mm (on the top plate; the limit is 2 mm) and no inside corner is
  tighter than R1;
- 173.4 g of carbon against a 175 g limit: the tightest budget of the three new Tiger Line designs.

**Found and fixed for this release: the twin antenna mount.** In the first export its two tubes stood
straight up: a line-wrapping slip had swallowed the two rotations into a comment, so the code said
"leaning 35° out and 35° back" while the solid did no such thing. The rotations are back in code; the
tubes now lean as designed, and the mount still passes every one of its checks (one solid, clear of
the frame, the electronics and the props, no supports, no walls too thin) with no clash against any
other installed part. Its print grew from 40 × 15 × 28 mm and 5.7 g to 40 × 23 × 25 mm and 6.0 g.

## The printed kit

![All printed parts](exports/renders/accessories.png)

**Side panels, six variants:** the skirt with gills (the one in the assembly), and five that clip onto
the stack standoffs instead of it: honeycomb, armor with raised tiger stripes, **composite** (a TPU
frame + a 1.5 mm carbon insert with the stripes cut out, `cnc/panel_insert_carbon_1.5mm.dxf`) and
**LED** (the same frame + clear 1.5 mm polycarbonate with a 5 mm LED strip behind it,
`cnc/panel_insert_clear_1.5mm.dxf`).

**Twin antenna mount:** two sleeves on the rear standoffs and a wall between them carry two tubes that
lean out to the sides and back, so the antennas' patterns cover each other's blind spot. The pigtails
run up the tubes. Slide it over the rear standoffs before the top plate goes on, then push each
antenna's base into a tube.

**HD camera mount:** the engine's camera mount sized for a 20 mm digital camera (the common width of
the digital systems' HD cameras). It replaces the 19 mm mount, which stays as a variant.

| Part | Material | Qty | Mass, g | Size, mm |
|---|---|---|---|---|
| `skirt_right` — Skirt (side panel), right | TPU 95A | 1 | 6.6 | 20 × 149 × 30 |
| `skirt_left` — Skirt (side panel), left | TPU 95A | 1 | 6.6 | 20 × 149 × 30 |
| `panel_honeycomb` — Side panel, honeycomb *(variant)* | TPU 95A | 2 | 3.7 | 7 × 58 × 30 |
| `panel_armor` — Side panel, armor *(variant)* | TPU 95A | 2 | 4.4 | 8 × 58 × 30 |
| `panel_frame` — Composite side panel, TPU frame *(variant)* | TPU 95A | 2 | 3.7 | 30 × 58 × 7 |
| `panel_insert_carbon` — Composite side panel, carbon insert (CNC) *(variant)* | Carbon 1.5 mm | 2 | 1.7 | 21 × 39 × 2 |
| `panel_insert_clear` — LED side panel, clear insert (CNC or laser) *(variant)* | Polycarbonate 1.5 mm | 2 | 1.5 | 21 × 39 × 2 |
| `camera_mount_hd20` — HD camera mount, 20 mm | TPU 95A | 1 | 4.5 | 40 × 18 × 22 |
| `camera_mount_19` — Camera mount, micro 19 mm *(variant)* | TPU 95A | 1 | 4.6 | 40 × 18 × 22 |
| `camera_mount_22` — Camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 4.1 | 40 × 18 × 22 |
| `nose_shoe` — Nose shoe (bumper) | TPU 95A | 1 | 6.0 | 53 × 33 × 15 |
| `arm_guard` — Arm guard | TPU 95A | 4 | 3.4 | 36 × 39 × 9 |
| `twin_antenna` — Twin antenna mount | TPU 95A | 1 | 6.0 | 40 × 23 × 25 |
| `foot` — Foot | TPU 95A | 4 | 0.6 | 13 × 13 × 4 |
| `battery_pad` — Battery pad | TPU 95A | 1 | 6.4 | 40 × 95 × 2 |
| `wire_clip` — Motor-wire clip | TPU 95A | 4 | 0.7 | 22 × 24 × 6 |
| `gopro_mount` — Action-camera mount (GoPro prongs) | TPU 95A | 1 | 9.1 | 42 × 29 × 23 |
| `xt60_mount` — XT60 holder *(variant)* | TPU 95A | 1 | 2.4 | 41 × 14 × 12 |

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
| M3 × 30 mm round standoff, OD 5 | 8 | all eight on the deck |
| M3 × 30 (with the stack) + M3 nut | 4 | stack bolts through the 9.5 mm floor |
| M3 × 18 button head | 8 | inner arm bolts and nose/tail bolts, from below into the standoffs |
| M3 × 14 button head + nyloc | 4 | outer arm bolts |
| M3 × 8 button head | 8 | top plate into the standoffs |
| M3 × 10 | 16 | motors: check your motor's thread depth |

Props off on the bench, always; a digital air unit gets hot on the desk without airflow, so keep bench
sessions short. Balance-charge your packs, never leave them charging unattended,
and know your local rules before the first flight.

## Rebuild it

```bash
cd frames/tiger-beetle-v2
uv sync
uv run tigerbeetle-v2 check     # every check
uv run tigerbeetle-v2 analyse   # beam model + FEA (needs libGLU)
uv run tigerbeetle-v2 all       # exports/: DXF, STEP, STL, 3MF, FreeCAD, renders, gallery
uv run pytest
```

The FreeCAD document is written when FreeCAD is found (a `freecad` / `freecadcmd` binary on the `PATH`,
or `FREECAD_CMD`, e.g. `FREECAD_CMD="xvfb-run -a freecad"` for colours); `--no-freecad` skips it.
Rendering needs a display; run it under `xvfb-run -a` on a headless machine.

> [!TIP]
> Headless box? Point `FREECAD_CMD` at FreeCAD's GUI binary (an extracted AppImage's `AppRun` works) and
> run the export under `xvfb-run -a`. The exporter starts FreeCAD with `QT_XCB_GL_INTEGRATION=none` and
> saves the document without a thumbnail: a bundled Qt cannot always get GLX from Xvfb and would abort.

The Tiger Beetle style (the outlines of the floor, the deck and the arm) is a shared module of the
[Stinger engine](../stinger/), `stinger/tiger.py`; the family's accessories are
`stinger/accessories/tiger_*.py`. This frame's dimensions are in `src/tigerbeetle_v2/__init__.py`; its
own parts are `src/tigerbeetle_v2/accessories/hd_camera.py` and `twin_antenna.py`.

## Map of the exports

| Path | What |
|---|---|
| `exports/cnc/` | each carbon part as DXF, STEP and STL, plus the DXFs of the side-panel inserts |
| `exports/print/stl`, `print/3mf`, `print/step` | each printed part, lying on its bed face |
| `exports/assembly/` | `tigerbeetle_v2_frame` and `tigerbeetle_v2_complete` as STEP and STL; `TigerBeetle-V2-6inch-HD.FCStd` |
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
