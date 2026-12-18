# Pearl 5"

**Pebble's sequel, tailored to the gear: a 2.5 W VTX with a fan, a night camera, two receiver antennas,
a fat capacitor, and not a single visible screw.**

![Pearl 5", assembled, from the front](exports/renders/hero.png)

A 5" frame in "gadget" style: a carbon skeleton inside, and outside a seamless white skin with a single
parting line. It is the successor to [Pebble 5"](../pebble/), but where Pebble was sized for typical
5" parts, Pearl is built around specific hardware:

- **SpeedyBee 30.5 stack**: the FC and the 4-in-1 ESC;
- **Rush Tank Max Solo**: a 2.5 W analogue VTX with a fan;
- **Foxeer Cat 3 Micro**: a 19 mm night camera;
- **an ELRS receiver with two antennas**;
- **the VTX's SMA pigtail and antenna**;
- **a big capacitor for the ESC**.

Every picture in the [gallery](exports/GALLERY.md) is rendered straight from the code.

## At a glance

| | |
|---|---|
| Props | 5.1" (129.5 mm), 36.7 mm between tips |
| Wheelbase | 235 mm, true X |
| Motors | 2207 / 2306, 16 x 16 M3 |
| Skeleton | 5 mm plate and a 2 mm deck on four standoffs that pass through the stack |
| Arms | tapered 20 -> 12 mm, fully stressed |
| Carbon | 99.8 g, plus 4.3 g of aluminium standoffs |
| Skin | PETG/ASA 80 g + TPU 28 g (108.8 g at most, if printed solid) |
| Stack | SpeedyBee F405 V4 / BLS 55A class, 30.5 M3 |
| Video | Rush Tank Max Solo in the tail, Foxeer Cat 3 Micro at 20-45° tilt |
| Battery | 6S 1100-1300 mAh (35 x 75 x 35) on the deck |
| Print bed | every part fits a 180 x 180 bed |
| Verified | 23/23 frame checks, 12/12 printed parts (7/7 each), 8 tests |

## What is new compared with Pebble

| | Pebble | Pearl |
|---|---|---|
| Hardware | typical envelopes | specific models (see below) |
| VTX | "lite" digital, 25 x 25 | Rush Tank Max Solo in a tray, a grille over its fan |
| Antennas | advice: keep them "inside" | an SMA boss in the tail + 2 TPU receiver tubes at an angle |
| Capacitor | none | a place and a cradle for 12.5 x 25 mm |
| Visible screws | the deck + 2 camera screws | **none**: a mat covers the deck, the camera goes in before the shell |
| Render surfaces | noticeably faceted | a finer mesh, smooth |
| Wheelbase | 225 mm | 235 mm (a wider body for the 46 mm ESC) |

![The tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan](exports/renders/tail.png)

## The hardware it is sized for

Every envelope comes from a published size, grown a little.

| Part | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 x 40 x 8 | SpeedyBee F405 V4: 41.6 x 39.4 x 7.8, 30.5 | high |
| 4-in-1 ESC | 46 x 44.5 x 8.5 | SpeedyBee BLS 55A: 45.6 x 44 x 8.1 | high |
| Rush Tank Max Solo | 25 x 41 x 12 | seller: ~40 x 24 x 10.5, 15 g; plus the fan | **medium** |
| Foxeer Cat 3 Micro | 19 x 19, M12 2.1 mm lens | several sellers: 19 x 19, 10.7 g | high |
| ELRS receiver | 18 x 13 x 4 | typical | medium |
| Capacitor | 13 dia. x 27 | 1000 µF 35 V or 680 µF 50 V, 12.5 dia. x 25 | high |

> [!IMPORTANT]
> **There is no "SpeedyBee F407" that I could find.** SpeedyBee makes only F405 boards (V4, V5, Mini,
> AIO). The model takes a 30.5 stack of the F405 V4 / BLS 55A class, the largest of them. A 20 x 20 Mini
> would fit too, but there is no mount for it. Running something else? The envelopes live in
> `src/pearl/gear.py`: change them and let the checks tell you whether it still fits.

**Rush Tank Max Solo:** I found no official drawings, so the size comes from a seller. It has no standard
mounting holes, so it lies in a printed tray held by four M2 screws and a strap. The tray follows the
taper of the tail. **Test-fit your own VTX before you print.**

## How it works

- **The parting line is the middle of the plate.** The upper parts sit on it from above, the lower ones
  from below, and the carbon's edge hides under skirts on both sides. The skin covers the edge of the
  plate at 1029 of 1056 sample points; the rest are the 0.3 mm seams between parts.
- **The 30.5 stack carries the deck.** The Rush Tank fills the whole tail, so the deck's four standoffs
  pass through the stack's holes (in the FC's and ESC's rubber grommets).
- **VTX:** in the tail, its MMCX end towards the SMA. Below it there is a slot in the plate, above it a
  grille of 23 holes of 2.2 mm: air for its fan.
- **SMA:** a 12 mm boss stands 3 mm proud of the tail, raked 22° upwards, with a 6.6 mm bore for the
  connector's nut.
- **Receiver antennas:** two TPU tubes leave the tail upwards and backwards, splayed apart. They cross
  the prop plane closer to the centre than the prop discs reach, and end above the props.
- **Capacitor:** it lies across the frame in front of the stack, in a cradle, held by a zip tie.
- **Camera:** in its cradle on the nose, 20-45° tilt. The side screws go in before the shell does, so
  the nose carries no screw at all.
- **It stands on five points:** the belly pad and the four feet share one plane.

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

![Exploded: the skin lifts off up and down from the parting line](exports/renders/frame_exploded.png)

### The idea behind the style

The same thinking as Pebble: a phone case in two halves. The carbon plate is the phone's frame, the
skin is two shells that meet in the middle of its thickness. Pearl pushes it further: no fasteners on
show, the antennas leave the shell through a purpose-made SMA boss and two tubes, and the render
mesh is fine enough that the curves read as curves.

## The parts

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG/ASA | 1 | standing on its rim |
| `shell_belly` | PETG/ASA | 1 | sole-down |
| `sleeve_top`, `sleeve_bottom` | PETG/ASA | 4 + 4 | standing on their rims |
| `pod_top`, `pod_foot` | PETG/ASA | 4 + 4 | on its rim / foot-down |
| `camera_cradle` | PETG | 1 | flat |
| `vtx_tray` | PETG | 1 | flat |
| `cap_cradle` | PETG | 1 | flat |
| `belly_pad` | TPU 95A | 1 | flat |
| `battery_pad` | TPU 95A | 1 | upside down (the pockets for the deck's screws face up) |
| `rx_tube` | TPU 95A | 2 | tip-down |

![Every printed part](exports/renders/accessories.png)

## Design decisions, and why

### Why a 235 mm wheelbase

The wider body (a 46 mm ESC) needs a longer wheelbase: the prop discs must stay off the shell's
outline.

| Wheelbase | Prop tip gap | Shell to prop disc |
|---:|---:|---:|
| 225 | 29.6 | -3.4 (overlaps) |
| 230 | 33.1 | -1.1 (overlaps) |
| **235** | **36.7** | **+1.1** |
| 240 | 40.2 | +3.4 |

### The arms

The plate is 5 mm carbon; each arm narrows from 20 to 12 mm along with the bending moment: 8.5 g,
621 N upwards (the same as a full 20 mm arm), 1493 N sideways (the full 20 mm arm: 2484 N). The full
table is in [`exports/analysis/studies.txt`](exports/analysis/studies.txt). The model is an
Euler-Bernoulli beam, E = 60 GPa, 600 MPa. Not verified by a physical test.

## What the checks found, and what they hold it to

- Skeleton: **23/23** (`uv run --frozen pearl check`). The check covers:
  - the bolts;
  - the props;
  - the FC, ESC, receiver, Rush Tank, the camera at 20-45°, the battery and the capacitor;
  - carbon webs of at least 2.5 mm;
  - mass under 105 g.
- Printed parts: **12/12**, each passing 7/7:
  - it does not cut into the carbon and stays clear of the electronics and the prop discs;
  - it prints without supports within its declared limits;
  - its walls.
- The printed parts do not intersect each other.
- The skin covers the edge of the plate: 1029/1056 points.
- The body shells' side walls, measured by exact line cuts: top 1.31 mm, belly 1.30 mm.
- Tests: **8 passed** (`xvfb-run -a uv run --frozen pytest -q`). Lint: `ruff` is clean.

The declared print limits, honestly:

- **Top shell:** bridges up to 2000 mm² (the ceiling terraces), overhang up to 230 mm². The overhang
  comes from the upper edges of the camera window, the grille holes and the SMA boss.
- **Receiver tubes:** they print tip-down, so the collar is a small ring of overhang.

## Printing and cutting

- **Carbon:** the 5 mm plate and the 2 mm deck, both in `exports/cnc/` as DXF (for the cutter) plus
  STEP and STL. See the [cut sheet](exports/renders/cut_sheet.png).
- **Skin:** PETG or ASA, one colour, for the shells, sleeves, cups and feet; PETG for the camera
  cradle, the VTX tray and the capacitor cradle; TPU 95A for the belly pad, battery mat and receiver
  tubes.
- Every file in `exports/print/` is already laid on the bed in its print orientation, as STL, 3MF and
  STEP. Every part fits a 180 x 180 bed.
- Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle.
- The belly pad (19 g of TPU) and the mat (8 g) print fine at 20-30 % infill.

## Assembly

1. Motors onto the plate. The camera and capacitor cradles and the VTX tray: M2 screws up through the
   plate.
2. The deck's standoffs through the stack (ESC and FC on rubber grommets). Capacitor into its cradle,
   zip tie. VTX into its tray, strap.
3. The camera into its cradle, and its side screws **now** (you cannot reach them later).
4. From below: the feet, the lower sleeves, the belly, the pad (glued).
5. The SMA pigtail through the boss in the tail, nut on the outside. The receiver's antennas into the
   tubes, the tubes into the tail.
6. From above: the cups, the upper sleeves (motor wires into the channel), the top. The deck onto the
   standoffs. The mat onto the deck: it covers the deck's screws.

> [!CAUTION]
> Props off whenever you work on the bench. Never power a 2.5 W VTX without an antenna, and never at
> full power on the ground. Treat LiPo packs with respect, and check your local rules (video power
> included) before you fly.

## Rebuild it

Everything is regenerated from the Python in `src/pearl/`:

```bash
uv sync
uv run --frozen pearl check      # skeleton, printed parts, skin
uv run --frozen pearl analyse    # wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run --frozen pearl export   # without the variable: everything but the .FCStd
xvfb-run -a uv run --frozen pearl render
uv run --frozen pearl all
xvfb-run -a uv run --frozen pytest -q
```

## What is in `exports/`

```
exports/
  cnc/        DXF + STEP + STL of the plate (5 mm) and the deck (2 mm)
  print/      stl/, 3mf/, step/: every printed part, laid out in its print orientation
  assembly/   pearl_frame.*, pearl_complete.*, Pearl-5inch.FCStd (FreeCAD 1.1)
  analysis/   studies.json / .txt
  renders/    every picture
  GALLERY.md  the picture gallery
  manifest.json
```

## Honest caveats

- **"SpeedyBee F407":** no such model that I could find; the model takes the F405 V4 / BLS 55A.
- **Rush Tank Max Solo:** the size comes from a seller, not the maker. Test-fit the VTX before printing
  the tray.
- **Mass:** about 213 g with the skin (99.8 + 4.3 + at most 108.8). A typical open 5" weighs
  110-130 g. The pad (19 g of TPU) and the mat (8 g) can be printed at 20-30 % infill.
- **Heat:** a 2.5 W VTX is shut inside the shell. The grille and the slot under it feed its fan, but
  there is no thermal calculation. Do not run 2.5 W on the ground.
- The numbers are statics. Printability is checked geometrically, not on a printer.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd and the
renders): [CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
