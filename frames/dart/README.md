# Dart 5"

**A five-inch that did the maths first: arms sized by a beam model, checked by finite elements, and not a gram added for looks.**

![Dart 5", assembled](exports/renders/hero.png)

No bugs this time. Dart is straight lines, one fillet radius and one cut-out motif, and its arm and floor dimensions
do not come from "what everybody uses": they come from a calculation. Chronologically it is the third frame of the
collection, and it runs on the [Stinger engine](../stinger/) with its own numbers.

The electronics are Stinger's: a **SpeedyBee F405** stack, an **analog VTX**, a 19 or 22 mm camera.

Every render (each part on its own, each part in its place) is collected in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is verified, and the arm is calculated with a beam model and with finite
> elements. The frame has not been cut, and nothing has been broken on a test rig: the strength figures are
> comparisons, not datasheet values (see [What this means, and what it does not](#what-this-means-and-what-it-does-not)).

## At a glance

| | |
|---|---|
| Layout | wide-X, 225 mm wheelbase, props up to 5.1" |
| Arms | **6 mm**, widest (16 mm) where they leave the sandwich, 10.5 mm at the motor |
| Floor | **two thin skins** (2 + 1.5 mm) with the arms between them, instead of one thick plate |
| Standoffs | **8 identical** M3x28, all standing on one level |
| Carbon | 6 distinct parts, 128 g |
| Printed kit | 15 kinds of parts, full installed set about 76 g (TPU, and one flat PETG ring) |
| Against Stinger's first arm | vertical load **+83 %**, side load **+108 %**, first natural frequency **251 -> 414 Hz**, +1 g per arm |
| Against Stinger's arm of today | vertical load +20 %, side load +11 %, 374 -> 414 Hz (section 2) |
| Checks | 63/63 frame checks, 30/30 on the dressed quad (joints, screws, crash line), every accessory passes its own, no clashes |

## 1. Research

What I found out before drawing a single line.

| Question | What I found | What I took from it |
|---|---|---|
| How is the Nazgul Evoque F5 V2 built? | 6 mm arms, a 3 mm bottom plate, a 225 mm wheelbase, a long narrow body with side panels | 6 mm arms, a narrow straight body, side panels |
| What breaks first? | The arms. The trend is narrower but thicker: less weight and a higher frame resonance | thickness (6 mm) instead of width |
| How should the arms be held? | Arms clamped between two plates are stiffer than a one-piece "unibody" and damp vibration through friction | a sandwich, and not only in the centre but along the whole body |
| Where does stress concentrate? | At sharp corners; round cut-outs are better | not a single sharp corner, and no cut-outs in the free part of the arm |
| Which carbon? | 0/90 weave: along the fibres a modulus of about 60 GPa and a flexural strength of 600-880 MPa; at 45 degrees, several times less | 60 GPa and a cautious 600 MPa in the calculation; **cut the arms along the fibres** |

Sources: [iFlight Nazgul Evoque F5 V2](https://www.racedayquads.com/products/iflight-nazgul-evoque-f5x-v2-5-frame-kit-w-led-side-plates),
[the specifications on iFlight's site](https://iflight-rc.eu/en/products/nazgul-evoque-f5-v2-frame-kit),
[Oscar Liang's guide to frames](https://oscarliang.com/fpv-drone-frames/),
[Toray T300 data](https://www.toraycma.com/wp-content/uploads/T300-Technical-Data-Sheet-1.pdf),
[a 3K twill data sheet](https://customisedcomposites.squarespace.com/s/Technical-data-sheet-Veneer.pdf).

## 2. Calculation

### The model in one paragraph

The arm is a cantilever from the edge of the sandwich to the motor. Two load cases act on its tip: **vertical**
(thrust, a hard landing, a hit from above or below) and **side**, in the plane of the frame (an arm flown into a
branch or a gate). For each one the code computes the peak stress, the stiffness, the natural frequency with the
motor on the tip, and **the energy the arm absorbs before it fails**. A crash is an energy event, not a force, so that
last number is the one that says how hard a hit the arm survives.

### Step 1. Beam model: which section to take

Compared with Stinger's arm as it was then (5 mm, 13 -> 11 mm, outer bolt at 30 mm), over the free part of the arm
without the motor pad:

| Variant | Mass | Load to failure, vertical / side | Stiffness | Frequency |
|---|---|---|---|---|
| 5 mm, just longer sandwich "legs" | -16 % | +9 % / +6 % | +39 % | +18 % |
| 6 mm, 12 -> 10 mm | -4 % | +49 % / +15 % | +127 % | +51 % |
| 6 mm, 14 -> 9.5 mm | +2 % | +74 % / +56 % | +149 % | +58 % |
| 6 mm, 16 -> 9 mm | +14 % | +99 % / +104 % | +181 % | +68 % |

Three conclusions:

1. **Thickness pays more than width.** At the same mass, 6 mm against 5 mm is one and a half times as strong
   vertically and more than twice as stiff.
2. **A taper pays more than a straight bar.** The bending moment falls from the sandwich to the motor; material that
   stands where the moment is small is dead weight.
3. **Longer sandwich "legs" are almost free.** The outer arm bolt moved from 30 to 36 mm: the free length drops from
   55.9 to 49.1 mm, and every stress drops by a tenth.

### Step 2. Finite elements: a check on the real shape

The real 3D arm, quadratic tetrahedra of 1.6 mm, an orthotropic material (fibres along and across the arm). The part
under the plates is clamped on both faces, and the force goes into the walls of the four motor-screw holes.

FEA found what the beam model missed: under a side hit the weak spot was **not the root but the 9 mm neck in front of
the motor**, at 0.25 MPa per newton by FEA, against 0.19 near the sandwich by the beam estimate. The neck was widened
to 10.5 mm, and now the most loaded spot has moved to the middle of the free part:

![Side load](exports/analysis/stress_side.png)

*Side load at the failure limit, as a share of the allowable stress. Both edges are loaded evenly from the sandwich to
the neck: all of the material is working.*

![Vertical load](exports/analysis/stress_vertical.png)

*Vertical load: the peak is at the edge of the sandwich, exactly where the arm is widest.*

### Result

Dart against the Stinger arm it was measured by, computed by the same code on the same mesh. Stinger has since had its
arm redrawn after these results; the last column is that arm. Both frames have had a smaller motor pad since (below).

| | Stinger, first arm | **Dart** | Change | Stinger today |
|---|---|---|---|---|
| Arm mass | 14.6 g | 15.6 g | +7 % | 14.2 g |
| Vertical load to failure | 597 N | **1092 N** | +83 % | 908 N |
| Side load to failure | 1514 N | **3146 N** | +108 % | 2832 N |
| Vertical stiffness | 119 N/mm | **309 N/mm** | +160 % | 251 N/mm |
| Side stiffness | 580 N/mm | **1188 N/mm** | +105 % | 1432 N/mm |
| First natural frequency | 251 Hz | **414 Hz** | +65 % | 374 Hz |
| Energy to failure, vertical | 1.50 J | 1.93 J | +28 % | 1.65 J |
| Energy to failure, side | 1.98 J | 4.16 J | +110 % | 2.80 J |

The raw numbers are in [`exports/analysis/analysis.json`](exports/analysis/analysis.json).

**The motor holes were wrong until December 2026.** Makers print "16 x 16", and that is the diameter of the screws'
circle written twice, not the side of a square. The older arm had its holes 11.3 mm from the motor's axis; they belong
8 mm from it, so no motor would have bolted on. **Do not cut an arm from an older download.** The motor pad was
drawn again round the right circle (13 mm in radius, it was 16), and one arm lost 2.0 g. The checks
put the motors of this class on it from their makers' drawings; nobody has held a real one against it yet. The story and
the list of motors are in [Stinger's README](../stinger/README.md#where-the-motor-screws-go).

### What this means, and what it does not

- **The relative numbers are solid.** "83 % stronger than Stinger's first arm" compares two shapes by one method on one mesh.
- **The absolute ones are not.** 1092 N is for an allowable stress of 600 MPa. A real plate can manage 450 MPa or
  850 MPa: it depends on the fibre, the resin and the lay-up. Nothing has been tested.
- **Peaks at the edge of the clamp** are an artefact of the perfectly rigid clamp in the model. That is why the stress
  is taken as the level exceeded by only 0.5 % of the volume.
- **Only the arm is calculated.** Plates, bolted joints, fatigue and delamination were not.
- **Fibre direction is critical.** An arm cut at 45 degrees to the weave will be several times weaker than these
  numbers.

## 3. How the frame is built

![The carbon parts](exports/renders/cut_sheet.png)

Left to right: bottom skin, top plate, deck (the upper skin), arm, nose core and tail core.

### A sandwich floor

Instead of one 3 mm plate, two thin ones (2 mm below, 1.5 mm above), 6 mm apart. Between them:

- in the centre, the roots of the four arms;
- in the nose and the tail, **cores**: 6 mm frames cut from the same sheet as the arms.

Everything is bolted through. Why:

- **Stiffness.** The second moment of area of two separated skins (3.5 mm of carbon in total) is about 20 times that
  of a single 3 mm plate. That is a calculated upper bound: a bolted joint delivers only part of it, because the skins
  slip a little against each other. How much exactly has not been measured.
- **The nose.** The front edge is not two thin edges but a solid 9.5 mm slab: two skins with the core between them.
- **A flat deck.** The stack, the VTX and the camera stand on one level, and all eight standoffs are the same.

The bottom skin is open under both bays: less weight, and the VTX screws are reachable from below.

### The arm

![The frame](exports/renders/frame.png)

- The shape is a spear: it widens to the edge of the sandwich (16 mm), then tapers straight to a 10.5 mm neck.
- The free part has no hole and no cut-out at all.
- Both bolts and the stack-bolt slot lie on the arm's axis: in side bending that is the neutral line, so the holes
  barely weaken the section.
- An arm comes out with the stack in place. It has two bolts of its own, and the stack bolt clamps its root too, through
  an open slot. Undo the two, slacken the four stack bolts half a turn from below, slide the arm out. The stack nuts are
  under the ESC, out of reach; the flat `nut_keeper` ring stops them turning.
- The roots butt against each other.
- Nothing but metal and carbon is in the clamp of an arm bolt: the feet hang on theirs round an aluminium sleeve.
- Four 4.6 mm holes between the motor screws take a little out of each arm, where the carbon carries almost nothing.

### Heights

| Layer | Z, mm |
|---|---|
| Bottom skin | 0 - 2 |
| Arms and cores | 2 - 8 |
| Deck | 8 - 9.5 |
| Standoffs (28 mm) | 9.5 - 37.5 |
| Top plate | 37.5 - 39.5 |

## 4. What to order

### Carbon

Files are in [`exports/cnc/`](exports/cnc): DXF (millimetres, only arcs and lines), STEP and STL.

| Part | Qty | Thickness, mm | Size, mm | Mass, g |
|---|---|---|---|---|
| `plate_bottom_2mm` | 1 | 2.0 | 100 x 163 | 20.7 |
| `plate_mid_1.5mm` (the deck) | 1 | 1.5 | 100 x 163 | 19.6 |
| `plate_top_2mm` | 1 | 2.0 | 66 x 162 | 17.7 |
| `arm_6mm_x4` | 4 | 6.0 | 125 x 26 | 15.6 |
| `core_nose_6mm` | 1 | 6.0 | 48 x 30 | 4.0 |
| `core_tail_6mm` | 1 | 6.0 | 48 x 22 | 3.4 |

> [!IMPORTANT]
> **Tell the shop: lay the arms out along the fibres of the weave.** Inside radii are at least 1 mm, carbon webs at
> least 2.1 mm.

### Hardware

For the quad with every part of the kit fitted. The code works the lengths out from the joints it checks.

| What | Qty | Where |
|---|---|---|
| M3 x 28 mm round standoff, OD 5 | 8 | front, stack front, stack rear, rear |
| M3 x 30 button head + M3 nut | 4 | stack bolts: through the 9.5 mm floor, nut on the deck in the nut keeper, then the stack |
| M3 x 18 button head + nyloc | 4 | outer arm bolts, from below through the feet, nut on the deck |
| M3 x 16 button head | 6 | inner arm bolts, from below into the stack standoffs; front standoffs, from below through the nose shoe |
| M3 x 14 button head | 2 | rear standoffs, from below |
| M3 x 10 button head | 4 | action-camera mount, front, into the standoffs; tail part and top plate into the rear standoffs |
| M3 x 10 button head + nyloc | 2 | action-camera mount, rear, nut under the top plate |
| M3 x 8 button head | 4 | top plate into the standoffs |
| M3 x 10 | 16 | motors, four on a 16 mm circle. The arm is 6 mm: M3x8 leaves only 2 mm of thread in the motor. **Check your motor's thread depth** |
| M2 x 5 pan head | 2 | camera, through the cheeks of its mount |
| 2.5 mm zip tie | 2 | the capacitor; round the XT60 socket |
| aluminium spacer, OD 6 / ID 3.2 x 2 mm | 4 | outer arm bolts, from below through the feet, nut on the deck |
| steel washer, 9 mm x 0.8 (DIN 9021 M3) | 4 | outer arm bolts, from below through the feet, nut on the deck |

## 5. Printed parts

![The printed kit](exports/renders/accessories.png)

Files are in [`exports/print/`](exports/print), already in print orientation, no supports.

| Part | Qty | Mass, g | What it is |
|---|---|---|---|
| `skirt_left/right` | 1 each | 5.9 | side panels with upright "gills" (8 slots, 3 mm); snap onto the four standoffs from outside |
| `camera_mount_19` / `_22` | 1 | 4.2 / 3.8 | camera mount on the front standoffs, 15-45 degree tilt |
| `nose_shoe` | 1 | 9.4 | nose bumper: a floor and a wall round the edge of the floor, on the two front bolts |
| `arm_guard` | 4 | 2.3 | arm-tip guard; the motor screws bear on carbon, not on TPU |
| `tail_mount` | 1 | 3.9 | the VTX antenna's SMA at 40 degrees |
| `antenna_clip` | 1 | 1.5 | the receiver's T antenna on the rear right arm, away from the VTX antenna |
| `foot` | 4 | 0.7 | feet under the tips of the sandwich legs: the lowest points, so the quad stands level. Each goes on its bolt with a 2 mm aluminium sleeve and a 9 mm washer |
| `battery_pad` | 1 | 4.7 | battery pad, four pegs in the top plate's slots |
| `cap_saddle` | 1 | 1.2 | the 10 x 20 mm capacitor on the deck ahead of the ESC, held by a zip tie |
| `nut_keeper` | 1 | 2.9 | **PETG**: a flat ring round the four stack nuts, under the ESC |
| `wire_clip` | 4 | 0.6 | motor-wire clips |
| `gopro_mount` | 1 | 9.1 | action-camera mount |
| `gps_mast` **or** `xt60_mount` | 1 | 12.6 / 4.2 | the XT60 socket on the tail of the top plate, with a GPS on a 38 mm mast ahead of it or without one |

Print: TPU 95A, 0.4 mm nozzle, 0.2 mm layers, 4 perimeters. The side panels print top edge down. The nut keeper is
PETG, solid. The XT60 goes into its socket from above; a 2.5 mm zip
tie round the socket, in its groove, and a drop of CA glue hold it.

![Rear view](exports/renders/complete_rear.png)

The bays are 7 mm shorter than Stinger's (every standoff is 28 mm, all of them on the deck), so the engine's camera
mount is built here with a thinner, 1.2 mm cradle floor: a 22 mm camera needs it.

> [!CAUTION]
> Props off on the bench, LiPos charged and stored with care, and fly where your local rules allow it.

## 6. Code

Dart runs on the Stinger engine but with its own dimensions: the `dart` package calls `params.configure()` and supplies
its own profiles and parts list. So all 63 geometric checks of the engine apply here too, and its 30 checks on the dressed quad.

```sh
cd frames/dart
uv sync
uv run dart check                     # geometry: bolts, props, electronics, webs, printing
uv run dart analyse                   # the arm calculation: beam model + FEA
FREECAD_CMD=/path/to/FreeCAD uv run dart export   # exports/ (the .FCStd only if FreeCAD is found)
xvfb-run -a uv run dart render        # exports/renders/ and GALLERY.md
uv run pytest -q
```

FEA needs `gmsh` and `scikit-fem` (installed by `uv sync`) and the system library `libGLU`
(`apt install libglu1-mesa`). Without them, `analyse` computes the beam model only.

Want another section? Change the numbers in [`src/dart/sizing.py`](src/dart/sizing.py) and run `analyse`.

## What is verified and what is not

**Verified:** no parts intersect; every bolt passes through all of its layers; the body and the accessories stay at
least 2.5 mm outside the prop discs; the stack, both VTX sizes, the 19 and 22 mm cameras over their whole tilt range,
and the battery all fit; every printed part rests on the bed and prints without supports. With the kit and its
screws in place (all that hold a carbon or printed part, the motors' and the camera's own two; not the VTX's, the action
camera's thumbscrew or the SMA nut): each joint has its thread, its length and a path for the driver; no plastic is
clamped by an arm bolt; each of the four arms slides out; the camera's lens stays at least 3 mm behind the line from the
nose shoe to the top plate's fork; the battery hides 11 degrees of sky from the GPS (15 allowed); fingers fit round the
battery's plug.

**Not verified:** everything in [What this means, and what it does not](#what-this-means-and-what-it-does-not); TPU fits
on your printer; the USB position on your particular flight-controller revision (`GATE_Y` in the side panel); the torque
a real joint holds. More on the front and the tail:

- A thin pole can still pass between the prongs of the fork, 23 mm apart, and find the lens. The prongs are not outside
  the picture either: at 30 degrees of tilt their tips stand 47.2 degrees off the lens's axis (the props 51.9), so a
  camera that sees more than about 94 degrees across has them in view.
- The camera fork in a crash: one prong carries 149 N up or down and 790 N sideways at its tip, a static bending
  estimate for the carbon alone. A crash is an impact, and that has not been calculated. TPU caps for the tips were
  dropped: they are wider than the carbon, fill more of the picture and need a fixing of their own.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on it.
- How much the GPS mast moves in flight. Its stiffness is an estimate.

**A check that changed.** The feet used to be checked for "TPU under the screw head, at least 1.5 mm". That asked for the
fault: TPU creeps, the arm bolt goes slack and the arm rocks. The rule is now the opposite, no polymer in the clamp of an
arm bolt, and the engine's tests take the sleeve out and expect it to fail.

The rules that changed with the engine (the GPS mast and its limit, the hand round the plug, the holder against its
connector, the driver and the battery pad, all four arms, the camera's side screws) are listed with their reasons in
[Stinger's README](../stinger/README.md#checks-that-changed).

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Dart-5inch.FCStd (FreeCAD), dart_frame.step/.stl, dart_complete.step/.stl
  analysis/       analysis.json and the stress plots of the arm
  renders/        overview images, parts/ (every part on its own), installed/ (every printed part in place)
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
