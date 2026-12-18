# Tigerbee 7" LR — long range in the Tiger Beetle style

**Twenty minutes at part throttle, a GPS with its own view of the sky, and arms that stay quiet at
cruise.**

A seven-inch long-range frame in the style of the [Tiger Beetle 7" reconstruction](../tiger-beetle/),
and the owner's own new design. Long range means twenty minutes at part throttle, so what matters is
that the arms do not resonate at cruise revs, that the GPS hears the sky and not the video transmitter,
and that both radio links have their antennas in the clear. The name once belonged to an early attempt
at redrawing the Tiger Beetle by hand; that attempt is retired, and this is a new frame from a blank
page.

> [!NOTE]
> Tigerbee 7" LR is an original design *in the style of* a commercial frame.
> Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

![Tigerbee 7" LR, fully assembled](exports/renders/hero.png)

> [!NOTE]
> **Status.** A CAD model on the same engine as the rest of the repository's frames: every geometry
> check and every test passes, and the arm is sized by a beam model and checked with FEA. Nothing has
> been cut, printed or flown yet.

Every image lives in the [gallery](exports/GALLERY.md).

## At a glance

| | |
|---|---|
| Layout | **true X**, **315 mm** wheelbase, 7" props (on a seven-inch the motors sit far enough out for a true X) |
| Arms | **8 mm** in the sandwich, 20 mm wide where they leave it, 12 mm at the motor; bolt at 62 mm, and the floor holds the first 70 mm |
| Floor | a sandwich: 2 + 1.5 mm skins with the arms and the nose and tail rims between them |
| Standoffs | 8 identical M3×30 |
| Gear | 30.5 stack, VTX on 20 / 30.5, 19 or 22 mm camera, battery up to 46 × 110 × 46 (6S LiPo or 6S1P 21700), GPS on a mast, receiver T antenna on an arm |
| Props | tips 44.9 mm apart, side to side and front to rear alike |
| Carbon | **244 g** (limit 270 g), plus 9.5 g of standoffs |
| Printed kit | 18 parts, ≈ 84 g of print in the assembly |
| Checks | 59/59 frame checks; every one of the 18 printed parts passes its own checks; no clashes |

## The idea: a Tiger Beetle that goes the distance

Taken from the Tiger Beetle: the nose with its two ears and a bump between them, the tail standing on
two little feet with a notch, the long top deck with a fork for the camera and chevron windows down
its length, and the diamond window at the end of each arm past the motor. The accent here is a warmer
yellow-gold.

What changed, and why:

| | Tiger Beetle | Tigerbee 7" LR |
|---|---|---|
| GPS | on the deck, next to the VTX and the carbon | on a mast 40 mm above the deck, behind the battery |
| Antennas | one SMA on the tail | the VTX's SMA on the tail + the receiver's T antenna on a rear arm, a hand's width apart |
| Arms | 5 mm, different angles front and rear | 8 mm, a true X; first frequency above cruise revs |
| Floor | two plates that overlap | a full-length sandwich |

A true X flies the same in every direction, which is what a cruiser wants. The 8 mm arms are held 70 mm
out by the sandwich floor, the GPS rides a mast above the noise, the receiver's antenna sits on a rear
arm and the VTX antenna at the tail.

## Hardware it is sized for

| | |
|---|---|
| Flight stack | SpeedyBee F405 V3/V4 + BLS 4-in-1 class, 30.5 × 30.5 M3 |
| VTX | analog, 20 × 20 or 30.5 × 30.5 M3, rear bay |
| FPV camera | 19 mm micro (a 22 mm mini mount is a variant) |
| Motor | 2806.5 class: 34.5 mm can, 19 × 19 M3 pattern, 8 mm bore (55 g at the arm tip with a 7" prop and screws) |
| Battery | envelope 46 × 110 × 46 mm: 6S 3000–4000 mAh LiPo, or 6S1P 21700 Li-ion |
| GPS | 25 × 25 × 8 mm tray: covers the common 18–25 mm modules (M8N / M10 class) |
| Receiver | T antenna on the rear right arm |

> [!NOTE]
> The gear sizes are typical envelopes, not specific products. Measure yours against
> `exports/manifest.json` (`equipment`) before you order carbon.

## The arm: the calculation

Beam model (`stinger.structure`): the free part of the arm, a motor with its prop on the end.

| Option | Mass, g | Load at the allowable, vertical / side, N | First frequency, Hz |
|---|---|---|---|
| 6 mm, 22→12, bolt at 56 | 7.6 | 1101 / 3501 | 274 |
| 7 mm, 20→12, bolt at 60 | 7.6 | 1443 / 3890 | 365 |
| **8 mm, 20→12, bolt at 62 (chosen)** | 8.3 | 1941 / 4531 | 466 |

The chosen arm in 3D FEA (orthotropic 0/90 carbon, clamped under the legs of the skins):

| | |
|---|---|
| Vertical load to 600 MPa | **1676 N** |
| Side load to 600 MPa | **4035 N** |
| Stiffness, vertical / side | 368 / 1216 N/mm |
| First natural frequency | **365 Hz** (≈ 21 900 rpm) |
| Arm mass | 37.3 g |

![Stress in the arm under a vertical tip load](exports/analysis/stress_vertical.png)

The beam model overestimates the frequency by about 15 % (it cannot see the compliance of the clamp),
so the absolute numbers come from the FEA. 600 MPa is a cautious limit for 0/90 cloth **along the
fibres**: cut the arms along the fibres.

## What the checks say

`tigerbee-lr check` runs 59 frame checks and then every printed part's own list. As measured on the
current model:

- every bolt passes every layer it crosses: stack, inner and outer arm bolts, standoff and core bolts;
- the body stays 2.5 mm outside every prop disc; prop tips are 44.9 mm apart;
- the ESC, the FC, a 20 × 20 and a 30.5 VTX, the camera across 15–45° of tilt, the 22 mm mini camera
  and the 46 × 110 × 46 battery all fit;
- the narrowest carbon web is 2.70 mm (on the arm; the limit is 2 mm) and no inside corner is tighter
  than R1;
- 244.2 g of carbon against a 270 g limit;
- the GPS mast's own checks: the tray top is 40 mm above the top plate (at least 35 required), the tray
  sits behind the battery, and its 40° flare prints standing.

Sizing details the long-range gear asked for: the arm guards' lips clear a 34.6 mm motor base (the
engine's default is 28.4 mm), the wire clips sit 112 mm out along the arm, and the receiver's antenna
clip sits 88 mm out, past the sandwich's edge at 70 mm.

## The printed kit

![All printed parts](exports/renders/accessories.png)

**Side panels, six variants:** the skirt with gills (the one in the assembly), and five that clip onto
the stack standoffs instead of it: honeycomb, armor with raised tiger stripes, **composite** (a TPU
frame + a 1.5 mm carbon insert with the stripes cut out, `cnc/panel_insert_carbon_1.5mm.dxf`) and
**LED** (the same frame + clear 1.5 mm polycarbonate with a 5 mm LED strip behind it,
`cnc/panel_insert_clear_1.5mm.dxf`).

**GPS mast:** the GPS module 40 mm above the top plate, at the tail. A GPS hears the satellites badly
next to a video transmitter, an ESC or carbon; raised on a mast behind the battery it sees open sky and
sits as far from the noise as the frame allows. The mast flares at 40° up to the tray, so the whole
part prints standing, without supports. It replaces the two rear top-plate screws (2 × M3×12); the
module sits in the tray on foam tape with its lead down the front slot.

| Part | Material | Qty | Mass, g | Size, mm |
|---|---|---|---|---|
| `skirt_right` — Skirt (side panel), right | TPU 95A | 1 | 7.1 | 18 × 167 × 30 |
| `skirt_left` — Skirt (side panel), left | TPU 95A | 1 | 7.1 | 18 × 167 × 30 |
| `panel_honeycomb` — Side panel, honeycomb *(variant)* | TPU 95A | 2 | 3.8 | 7 × 62 × 30 |
| `panel_armor` — Side panel, armor *(variant)* | TPU 95A | 2 | 4.6 | 8 × 62 × 30 |
| `panel_frame` — Composite side panel, TPU frame *(variant)* | TPU 95A | 2 | 3.8 | 30 × 62 × 7 |
| `panel_insert_carbon` — Composite side panel, carbon insert (CNC) *(variant)* | Carbon 1.5 mm | 2 | 1.8 | 21 × 43 × 2 |
| `panel_insert_clear` — LED side panel, clear insert (CNC or laser) *(variant)* | Polycarbonate 1.5 mm | 2 | 1.6 | 21 × 43 × 2 |
| `camera_mount_19` — Camera mount, micro 19 mm | TPU 95A | 1 | 4.6 | 40 × 18 × 22 |
| `camera_mount_22` — Camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 4.1 | 40 × 18 × 22 |
| `nose_shoe` — Nose shoe (bumper) | TPU 95A | 1 | 6.8 | 52 × 34 × 17 |
| `arm_guard` — Arm guard | TPU 95A | 4 | 4.3 | 40 × 40 × 11 |
| `tail_mount` — Tail mount: VTX antenna (SMA) | TPU 95A | 1 | 4.4 | 40 × 16 × 22 |
| `foot` — Foot | TPU 95A | 4 | 0.6 | 13 × 13 × 4 |
| `battery_pad` — Battery pad | TPU 95A | 1 | 7.6 | 46 × 110 × 2 |
| `antenna_clip` — Receiver antenna clip (T antenna) | TPU 95A | 1 | 1.8 | 28 × 28 × 9 |
| `wire_clip` — Motor-wire clip | TPU 95A | 4 | 0.6 | 20 × 20 × 6 |
| `gopro_mount` — Action-camera mount (GoPro prongs) | TPU 95A | 1 | 9.1 | 42 × 29 × 23 |
| `gps_mast` — GPS mast | TPU 95A | 1 | 13.2 | 41 × 29 × 40 |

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
| arm | 8.0 mm | 4 | `cnc/arm_8mm_x4.dxf` |
| core_nose | 8.0 mm | 1 | `cnc/core_nose_8mm.dxf` |
| core_tail | 8.0 mm | 1 | `cnc/core_tail_8mm.dxf` |

Every outline is arcs and lines, the smallest radius is 1 mm (a 2 mm cutter), every web is at least
2 mm. Cut the arms along the fibres.

**Prints:** TPU 95A, 0.4 mm nozzle. Each part is exported lying on its bed face (`print/stl`,
`print/3mf`, `print/step`); print the GPS mast standing. The two side-panel inserts are cut from sheet
rather than printed.

## Assembly notes

The full bill of materials is in `exports/manifest.json` (`bom`):

| Item | Qty | Where |
|---|---|---|
| M3 × 30 mm round standoff, OD 5 | 8 | all eight on the deck |
| M3 × 30 (with the stack) + M3 nut | 4 | stack bolts through the 11.5 mm floor |
| M3 × 18 button head | 8 | inner arm bolts and nose/tail bolts, from below into the standoffs |
| M3 × 16 button head + nyloc | 4 | outer arm bolts |
| M3 × 8 button head | 8 | top plate into the standoffs |
| M3 × 12 | 16 | motors: check your motor's thread depth |

Props off on the bench, always. Long range means big packs: balance-charge them, never leave them
charging unattended, and store Li-ion and LiPo at storage voltage. Know your local rules on range and
line of sight before you go looking for the horizon.

## Rebuild it

```bash
cd frames/tigerbee-lr
uv sync
uv run tigerbee-lr check     # every check
uv run tigerbee-lr analyse   # beam model + FEA (needs libGLU)
uv run tigerbee-lr all       # exports/: DXF, STEP, STL, 3MF, FreeCAD, renders, gallery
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
`stinger/accessories/tiger_*.py`. This frame's dimensions are in `src/tigerbee_lr/__init__.py`, and the
GPS mast in `src/tigerbee_lr/accessories/gps_mast.py`.

## Map of the exports

| Path | What |
|---|---|
| `exports/cnc/` | each carbon part as DXF, STEP and STL, plus the DXFs of the side-panel inserts |
| `exports/print/stl`, `print/3mf`, `print/step` | each printed part, lying on its bed face |
| `exports/assembly/` | `tigerbee_lr_frame` and `tigerbee_lr_complete` as STEP and STL; `Tigerbee-7inch-LR.FCStd` |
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
