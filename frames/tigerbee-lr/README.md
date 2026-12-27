# Tigerbee 7" LR — long range in the Tiger Beetle style

**Twenty minutes at part throttle, a GPS that looks over the battery, and arms that stay quiet at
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
| Gear | 30.5 stack, VTX on 20 / 30.5, 19 or 22 mm camera, battery up to 46 × 110 × 46 (6S LiPo, about 2600 mAh), GPS on a mast, receiver T antenna on an arm |
| Props | tips 44.9 mm apart, side to side and front to rear alike |
| Carbon | **229 g** (limit 270 g), plus 9.5 g of standoffs |
| Printed kit | 20 parts, ≈ 96 g of print in the assembly |
| Checks | 63/63 frame checks; 29/29 on the dressed quad (joints, screws, crash line, power parts); every one of the 20 printed parts passes its own checks; no clashes |

## The idea: a Tiger Beetle that goes the distance

Taken from the Tiger Beetle: the nose with its two ears and a bump between them, the tail standing on
two little feet with a notch, the long top deck with a fork for the camera and chevron windows down
its length, and the diamond window at the end of each arm past the motor. The accent here is a warmer
yellow-gold.

What changed, and why:

| | Tiger Beetle | Tigerbee 7" LR |
|---|---|---|
| GPS | on the deck, next to the VTX and the carbon | on a mast 60 mm above the top plate, over and behind the battery |
| Antennas | one SMA on the tail | the VTX's SMA on the tail + the receiver's T antenna on a rear arm, a hand's width apart |
| Arms | 5 mm, different angles front and rear | 8 mm, a true X; first frequency above cruise revs |
| Floor | two plates that overlap | a full-length sandwich |

A true X flies the same in every direction, which is what a cruiser wants. The 8 mm arms are held 70 mm
out by the sandwich floor, the GPS rides a mast above the noise and the battery, the receiver's antenna sits on a rear
arm and the VTX antenna at the tail.

## Hardware it is sized for

| | |
|---|---|
| Flight stack | SpeedyBee F405 V3/V4 + BLS 4-in-1 class, 30.5 × 30.5 M3 |
| VTX | analog, 20 × 20 or 30.5 × 30.5 M3, rear bay |
| FPV camera | 19 mm micro (a 22 mm mini mount is a variant) |
| Motor | 2806.5 class: 34.5 mm can, four M3 on a 19 mm circle, 11 mm bore (55 g at the arm tip with a 7" prop and screws) |
| Battery | envelope 46 × 110 × 46 mm: a 6S LiPo of about 2600 mAh, at an assumed 250 Wh/l. No 6S pack of 21700 cells: the box takes four of them, not six |
| GPS | 25 × 25 × 8 mm tray: covers the common 18–25 mm modules (M8N / M10 class) |
| Receiver | T antenna on the rear right arm |
| Power | an XT60 socket at the foot of the mast, a 12.5 × 30 mm capacitor on the deck |

> [!NOTE]
> The gear sizes are typical envelopes, not specific products. Measure yours against
> `exports/manifest.json` (`equipment`) before you order carbon.

## The arm: the calculation

Beam model (`stinger.structure`): the free part of the arm, a motor with its prop on the end.

| Option | Mass, g | Load at the allowable, vertical / side, N | First frequency, Hz |
|---|---|---|---|
| 6 mm, 22→12, bolt at 56 | 7.6 | 1101 / 3501 | 274 |
| 7 mm, 20→12, bolt at 60 | 7.6 | 1443 / 3890 | 365 |
| **8 mm, 20→12, bolt at 62 (chosen)** | 9.3 | 1941 / 4779 | 462 |

The chosen arm in 3D FEA (orthotropic 0/90 carbon, clamped under the legs of the skins):

| | |
|---|---|
| Vertical load to 600 MPa | **1715 N** |
| Side load to 600 MPa | **4504 N** |
| Stiffness, vertical / side | 374 / 1238 N/mm |
| First natural frequency | **384 Hz** (≈ 23 000 rpm) |
| Arm mass | 33.5 g |

![Stress in the arm under a vertical tip load](exports/analysis/stress_vertical.png)

The beam model overestimates the frequency by about 15 % (it cannot see the compliance of the clamp),
so the absolute numbers come from the FEA. 600 MPa is a cautious limit for 0/90 cloth **along the
fibres**: cut the arms along the fibres.

**The motor holes were wrong until December 2026.** Makers print "19 x 19", and that is the diameter of the screws'
circle written twice, not the side of a square. The older arm had its holes 13.4 mm from the motor's axis; they belong
9.5 mm from it, so no motor would have bolted on. **Do not cut an arm from an older download.** The motor pad was
drawn again round the right circle (15 mm in radius, it was 18.5), and one arm lost 3.8 g. The checks
put the motors of this class on it from their makers' drawings; nobody has held a real one against it yet. The story and
the list of motors are in [Stinger's README](../stinger/README.md#where-the-motor-screws-go).

## What the checks say

`tigerbee-lr check` runs 63 frame checks, every printed part's own list, and then 29 checks on the quad with
its kit and its screws on. As measured on the
current model:

- every bolt passes every layer it crosses: stack, inner and outer arm bolts, standoff and core bolts;
- every joint that holds a carbon or printed part is measured with its screw in, the camera's two side screws included:
  thread, length, the seat of the head, a straight path for the driver; no two screws share a place, and no bolt hole is
  left empty (not in the model: the VTX's screws, the action camera's thumbscrew, the antennas' own nuts);
- nothing printed lies in the clamp of an arm bolt, and each of the four arms slides out once its two bolts are undone and the stack
  bolts are slack;
- the camera's lens stays 6.9 mm (19 mm camera) or 4.4 mm (22 mm) behind the line from the nose shoe to the top plate's
  fork, at the worst tilt; 3 mm is the least allowed;
- fingers fit round the battery's plug: a 24 × 22 × 15 mm box is clear, with 5.0 mm more to the nearest part;
- the body stays 2.5 mm outside every prop disc; prop tips are 44.9 mm apart;
- the ESC, the FC, a 20 × 20 and a 30.5 VTX, the camera across 15–45° of tilt, the 22 mm mini camera
  and the 46 × 110 × 46 battery all fit;
- the narrowest carbon web is 2.10 mm (on the arm; the limit is 2 mm) and no inside corner is tighter
  than R1;
- 229.4 g of carbon against a 270 g limit;
- the GPS sees over the battery: seen along the frame, the pack hides none of the sky above the horizon (15° at most is allowed). The module's tray is 60 mm above the
  top plate, higher than the 46 mm pack on its pad.

Sizing details the long-range gear asked for: the arm guards' lips clear a 26 mm motor foot (22 mm on
the five-inch frames), the wire clips sit 105 mm out along the arm, and the receiver's antenna
clip sits 88 mm out, past the sandwich's edge at 70 mm.

## The printed kit

![All printed parts](exports/renders/accessories.png)

**Side panels, six variants:** the skirt with gills (the one in the assembly), and five that clip onto
the stack standoffs instead of it: honeycomb, armor with raised tiger stripes, **composite** (a TPU
frame + a 1.5 mm carbon insert with the stripes cut out, `cnc/panel_insert_carbon_1.5mm.dxf`) and
**LED** (the same frame + clear 1.5 mm polycarbonate with a 5 mm LED strip behind it,
`cnc/panel_insert_clear_1.5mm.dxf`).

**GPS mast and XT60 socket:** the GPS module 60 mm above the top plate, at the tail. A GPS hears the satellites badly
next to a video transmitter, an ESC or carbon. An earlier mast ended 40 mm up, below the top of the pack in front of it,
which hid about 27° of sky; this one looks over it. The mast is a square tube with the module's lead inside. Behind
its foot sits the battery socket. The part prints standing, without supports, on two M3×10 in place of the rear top-plate
screws; the module sits in the tray on foam tape. A tall TPU mast sways a little: it is stiffened by its square section,
but how much the GPS moves in flight has not been measured.

| Part | Material | Qty | Mass, g | Size, mm |
|---|---|---|---|---|
| `skirt_right` — Skirt (side panel), right | TPU 95A | 1 | 7.1 | 18 × 167 × 30 |
| `skirt_left` — Skirt (side panel), left | TPU 95A | 1 | 7.1 | 18 × 167 × 30 |
| `panel_honeycomb` — Side panel, honeycomb *(variant)* | TPU 95A | 2 | 3.8 | 7 × 62 × 30 |
| `panel_armor` — Side panel, armor *(variant)* | TPU 95A | 2 | 4.6 | 8 × 62 × 30 |
| `panel_frame` — Composite side panel, TPU frame *(variant)* | TPU 95A | 2 | 3.8 | 30 × 62 × 7 |
| `panel_insert_carbon` — Composite side panel, carbon insert (CNC) *(variant)* | Carbon 1.5 mm | 2 | 1.8 | 21 × 43 × 2 |
| `panel_insert_clear` — LED side panel, clear insert (CNC or laser) *(variant)* | Polycarbonate 1.5 mm | 2 | 1.6 | 21 × 43 × 2 |
| `nut_keeper` — Stack-nut keeper | PETG | 1 | 2.9 | 42 × 42 × 2 |
| `camera_mount_19` — Camera mount, micro 19 mm | TPU 95A | 1 | 4.6 | 40 × 18 × 22 |
| `camera_mount_22` — Camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 4.1 | 40 × 18 × 22 |
| `cap_saddle` — Capacitor saddle (12.5 × 30 mm can) | TPU 95A | 1 | 2.2 | 17 × 34 × 7 |
| `nose_shoe` — Nose shoe (bumper) | TPU 95A | 1 | 9.9 | 54 × 37 × 17 |
| `arm_guard` — Arm guard | TPU 95A | 4 | 3.3 | 34 × 34 × 11 |
| `tail_mount` — Tail mount: VTX antenna (SMA) | TPU 95A | 1 | 4.4 | 40 × 16 × 22 |
| `foot` — Foot | TPU 95A | 4 | 0.7 | 14 × 14 × 6 |
| `battery_pad` — Battery pad | TPU 95A | 1 | 7.6 | 46 × 110 × 2 |
| `antenna_clip` — Receiver antenna clip (T antenna) | TPU 95A | 1 | 1.8 | 28 × 28 × 9 |
| `wire_clip` — Motor-wire clip | TPU 95A | 4 | 0.6 | 20 × 20 × 6 |
| `gopro_mount` — Action-camera mount (GoPro prongs) | TPU 95A | 1 | 9.1 | 42 × 29 × 23 |
| `gps_mast` — GPS mast and XT60 socket | TPU 95A | 1 | 20.4 | 41 × 37 × 60 |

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

**Prints:** TPU 95A, 0.4 mm nozzle; the nut keeper is PETG, solid. Each part is exported lying on its bed face (`print/stl`,
`print/3mf`, `print/step`); print the GPS mast standing. The two side-panel inserts are cut from sheet
rather than printed.

## Assembly notes

The full bill of materials is in `exports/manifest.json` (`bom`). It is for the quad with every part of the assembly
fitted; the code works the lengths out from the joints it checks:

| Item | Qty | Where |
|---|---|---|
| M3 × 30 mm round standoff, OD 5 | 8 | front, stack front, stack rear, rear |
| M3 × 35 button head + M3 nut | 4 | stack bolts: through the 11.5 mm floor, nut on the deck in the nut keeper, then the stack |
| M3 × 20 button head + nyloc | 4 | outer arm bolts, from below through the feet, nut on the deck |
| M3 × 18 button head | 6 | inner arm bolts, from below into the stack standoffs; front standoffs, from below through the nose shoe |
| M3 × 16 button head | 2 | rear standoffs, from below |
| M3 × 10 button head | 4 | action-camera mount, front, into the standoffs; tail part and top plate into the rear standoffs |
| M3 × 10 button head + nyloc | 2 | action-camera mount, rear, nut under the top plate |
| M3 × 8 button head | 4 | top plate into the standoffs |
| M3 × 12 | 16 | motors, four on a 19 mm circle: check your motor's thread depth |
| M2 × 5 pan head | 2 | camera, through the cheeks of its mount |
| 2.5 mm zip tie | 2 | the capacitor; round the XT60 socket |
| aluminium spacer, OD 6 / ID 3.2 × 2 mm | 4 | outer arm bolts, from below through the feet, nut on the deck |
| steel washer, 9 mm × 0.8 (DIN 9021 M3) | 4 | outer arm bolts, from below through the feet, nut on the deck |

- **Feet.** Push the 2 mm aluminium sleeve through each foot, lay the 9 mm washer on it and run the outer arm bolt
  through both. Never fit a foot without its sleeve: TPU creeps under a bolt head and the arm works loose.
- **Stack nuts.** Plain nuts, with the `nut_keeper` ring round them, before the ESC goes on: no spanner reaches them later.
- **Changing an arm.** The stack bolts clamp the arm roots as well, through open slots. Undo the arm's own two bolts,
  slacken the four stack bolts half a turn from below, slide the arm out. The stack stays where it is.
- **Power.** Solder the battery lead to the XT60, push the plug down into its socket at the tail, pull a 2.5 mm zip
  tie tight round the socket, in its groove, and add a drop of CA glue. The capacitor lies in `cap_saddle`, on the deck ahead of the ESC, under a zip tie.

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
`stinger/accessories/tiger_*.py`. This frame's dimensions are in `src/tigerbee_lr/__init__.py`; the
GPS mast is the engine's `gps_mast`.

## A check that changed

The feet used to be checked for "TPU under the screw head, at least 1.5 mm". That asked for the fault: TPU creeps, the
arm bolt goes slack and the arm rocks. The rule is now the opposite, no polymer in the clamp of an arm bolt, with a metal
sleeve through the foot; the engine's tests take the sleeve out and expect the check to fail. The old parts list
also gave bolts that, with the feet on, ended 1.5 mm short of filling their nylocs; lengths are now computed.

The mast changed three more, when the battery socket moved to its foot:

| Check | Before | Now | Why |
|---|---|---|---|
| bridges in `gps_mast` | 12 mm² allowed | 22 mm² allowed (20 measured) | the roof over the exit of the module's lead at the foot of the hollow column; short, but print one before you rely on it |
| "behind the battery" | the tray's Y between two loose bounds, 60 mm apart | the pack may slide 5 mm aft and still clears the mast | the old bounds let the tray stand under the pack |
| "GPS high above the electronics" | the tray at least 35 mm above the top plate | the pack hides at most 15° of sky (0° measured), and the mast's stiffness is at least 2 N/mm (2.7 estimated) | the old mast passed at 40 mm with 27° of sky hidden behind the pack |

The tests lower the mast, move the pack onto it and make it too tall, and expect each of these to fail.

The rules that changed with the engine (the GPS mast and its limit, the hand round the plug, the holder against its
connector, the driver and the battery pad, all four arms, the camera's side screws) are listed with their reasons in
[Stinger's README](../stinger/README.md#checks-that-changed).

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
- Joints are checked as geometry: torque, thread-lock and creep over time have not been measured.
- A thin pole can still pass between the prongs of the camera fork, 23 mm apart, and find the lens. The prongs are in the
  picture of a wide lens: at 30° of tilt their tips stand 46.2° off its axis (the props 34.5°), so a camera that sees
  more than about 92° across has them in view.
- The camera fork in a crash: one prong carries 149 N up or down and 790 N sideways at its tip, a static bending
  estimate for the carbon alone. A crash is an impact, and that has not been calculated. TPU caps for the tips were
  dropped: they are wider than the carbon, fill more of the picture and need a fixing of their own.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on it.
- The FEA models a single arm, rigidly clamped; the real frequency will be a little lower.
- The equipment sizes (stack, VTX, camera, battery) are typical envelopes, not specific products.
- **Twenty minutes is the aim, not a result.** A 6S pack of 2600 mAh holds 58 Wh. Four fifths of that over twenty minutes
  is 139 W on average, and nobody has calculated or measured what this frame draws.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
