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
| Carbon | 5 distinct parts, **118 g**: 3 plates, arm x4, brace x2 |
| Standoffs | 4 x M3x28 (stack) + 4 x M3x35 (nose and tail), 5 mm round, 10 g |
| Motors | 22xx / 23xx, four M3 on a 16 mm circle |
| Stack bay | 28 mm tall; a 45.6 x 44 mm ESC fits between the standoffs |
| Battery | 6S 1100-1300 mAh class, up to 38 x 78 x 40 mm, strapped on top |
| Printed kit | 13 kinds of parts, full installed set about 73 g (TPU, and one flat PETG ring) |
| Checks | 60/60 frame checks, 33/33 on the dressed quad (joints, screws, crash line), every accessory passes its own, no clashes |

## What it is, and why it looks like a bee

The plates are drawn with scallops: every bolt gets a round lobe of carbon, and the edge between two lobes dips inward
in a concave arc, like the segments of a bee's body. The plates carry ladders of chevron windows, and the bottom plate
ends in a pointed tail. That tail is the **stinger**, and it is what the frame is named after: it sits under the
antenna mount and takes the knocks when the tail meets the ground.

The style is not just paint. A scallop removes carbon where it carries nothing and keeps a full ring of material round
every hole, so the plates are light without a single carbon web under 2.4 mm.

## Hardware it is sized for

| What | Where | How it mounts |
|---|---|---|
| SpeedyBee F405 V3/V4 stack + 4-in-1 ESC | centre, on the mid plate | 30.5 x 30.5, M3x30 bolts from below through the whole sandwich |
| Analog VTX | rear bay, on the bottom plate | 20 x 20 **and** 30.5 x 30.5 holes, 3.2 mm |
| 19 mm camera (or 22 mm) | front bay | TPU mount on the front standoffs, 15-45 degree tilt; the lens stays behind the top plate's fork |
| Receiver | front bay, between the stack and the camera | double-sided tape |
| Battery | on the top plate | four slots for a 20 mm strap, TPU pad |
| VTX antenna (SMA) + ELRS T antenna | tail | TPU mount on the rear standoffs |
| Battery plug (XT60) + GPS | tail of the top plate | one TPU part: the socket points back and up, the GPS stands on a 38 mm mast ahead of it and looks over the battery |
| Capacitor, 10 x 20 mm | front bay, ahead of the ESC | TPU saddle and a zip tie on the bottom plate |

Electronics sizes come from published specifications: ESC 45.6 x 44 mm, FC 41.6 x 39.4 mm, stack height 18.3 mm,
TX800 VTX 28 x 28 mm. The camera, the GPS module (22 x 20 mm), the capacitor (10 x 20 mm can) and the bend of the
battery lead are parameters, because there is no single standard for them.

## How the frame works

![The carbon parts](exports/renders/cut_sheet.png)

Left to right: bottom plate, top plate, mid plate, arm, brace.

- **A sandwich.** The roots of the four arms are clamped between the bottom plate (2.5 mm) and the mid plate (2 mm).
- **An arm comes out with the stack in place.** Each arm has two bolts of its own and one through its brace. The stack
  bolt goes through an open slot in the root and clamps it too. So: undo those three, slacken the four stack bolts half
  a turn from below, and slide the arm out along its axis. The stack nuts sit under the ESC, where no spanner reaches;
  the flat `nut_keeper` ring round them stops them turning.
- **All four arms are the same part.** The left arm is the right arm flipped over.
- **The roots butt against each other** along the X and Y axes (0.2 mm gap), so a hit on one arm is partly taken by
  its neighbours.
- **Braces** tie the lugs of the front and rear arm on each side together and stop an arm from twisting in its root.
  Each brace has two holes in the middle for a landing skid.
- **The camera stands behind the carbon.** The two prongs of the top plate reach ahead of the lens, and the nose bumper
  below does the same. They are not outside the picture: at 30 degrees of tilt the prong tips stand 44.6 degrees off
  the lens's axis (the props 49.9), so a camera that sees more than about 89 degrees across has them in view.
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
| `plate_bottom_2.5mm` | 1 | 2.5 | 106 x 166 | 31.6 |
| `plate_mid_2mm` | 1 | 2.0 | 106 x 91 | 9.6 |
| `plate_top_2mm` | 1 | 2.0 | 66 x 162 | 16.7 |
| `arm_5mm_x4` | 4 | 5.0 | 125 x 30 | 14.2 |
| `brace_2mm_x2` | 2 | 2.0 | 9 x 78 | 1.7 |

Every inside corner has a radius of at least 1 mm (a 2 mm router bit), and every carbon web is at least 2.1 mm.
M3 holes are 3.2 mm. No chamfers needed.

### Hardware

For the quad with every part of the kit fitted, as on the renders. The code works these lengths out from the joints it
checks, so the list, the text of each printed part and the geometry cannot disagree.

| What | Qty | Where |
|---|---|---|
| M3 x 35 mm round standoff, OD 5 | 4 | front, rear |
| M3 x 28 mm round standoff, OD 5 | 4 | stack front, stack rear |
| M3 x 30 button head + M3 nut | 4 | stack bolts: through the 9.5 mm floor, nut on the deck in the nut keeper, then the stack |
| M3 x 16 button head | 4 | inner arm bolts, from below into the stack standoffs |
| M3 x 14 button head + nyloc | 4 | outer arm bolts, from below, nut on the deck |
| M3 x 12 button head + nyloc | 4 | braces to the arm lugs |
| M3 x 10 button head | 4 | action-camera mount, front, into the standoffs; tail part and top plate into the rear standoffs |
| M3 x 10 button head + nyloc | 6 | action-camera mount, rear, nut under the top plate; landing skids to the braces, nut on top |
| M3 x 8 button head | 8 | front standoffs, from below; top plate into the standoffs; rear standoffs, from below |
| M3 x 8 button head + nyloc | 1 | nose bumper, from below, nut on the bottom plate |
| M3 x 8 | 16 | motors, four on a 16 mm circle: check your motor's thread depth |
| M2 x 5 pan head | 2 | camera, through the cheeks of its mount |
| 2.5 mm zip tie | 2 | the capacitor; round the XT60 socket |

## Printed accessories

![The printed kit](exports/renders/accessories.png)

Files are in [`exports/print/`](exports/print): STL, 3MF and STEP, already **in print orientation**. No part needs
supports.

| Part | Qty | Mass, g | How it mounts |
|---|---|---|---|
| `side_panel_left/right`: honeycomb side panels | 1 each | 6.0 | snap onto the four standoffs from outside; come off with the quad assembled |
| `camera_mount_19` / `_22`: camera mount | 1 | 5.7 / 5.1 | sleeves over the front standoffs; the camera on its own M2 screws |
| `nose_bumper`: nose bumper | 1 | 4.3 | M3x8 + nyloc through the nose hole |
| `arm_guard`: arm-tip guard | 4 | 2.2 | stretches over the arm, keys onto the motor screw heads |
| `tail_mount`: VTX antenna (SMA, 40 degrees) and T antenna | 1 | 5.7 | sleeves over the rear standoffs |
| `gopro_mount`: action-camera mount | 1 | 9.1 | 2 x M3x10 into the front standoffs, 2 x M3x10 + nylocs |
| `gps_mast`: XT60 socket and GPS mast, 38 mm tall, 22 x 20 mm tray | 1 | 12.6 | 2 x M3x10 instead of the rear top-plate screws; a zip tie round the socket |
| `xt60_mount`: the same socket without a GPS *(variant)* | 1 | 4.2 | takes the place of `gps_mast` |
| `battery_pad`: battery pad | 1 | 3.8 | two pegs drop into the top plate's chevrons |
| `cap_holder`: saddle for a 10 mm capacitor | 1 | 0.7 | zip tie through the bottom plate's chevrons |
| `nut_keeper`: ring round the four stack nuts, **PETG** | 1 | 2.9 | lies on the mid plate under the ESC |
| `wire_clip`: motor-wire clip | 4 | 0.6 | snaps onto the arm |
| `brace_skid`: landing skid | 2 | 2.4 | 2 x M3x10 + nylocs into the brace holes |

![Rear view](exports/renders/complete_rear.png)

### Printing notes

- TPU 95A, 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 25-40 % infill. The nut keeper is PETG, solid.
- Walls in the models are at least 1.6 mm. Holes are modelled with 0.2 mm of allowance for TPU shrinkage.
- The side panels print **top edge down** (the file is already flipped).
- Print one wire clip and one side panel first: they tell you whether your TPU grips a 5 mm standoff and the arm.
  Too tight or too loose? Change `FIT` / `CLIP_BORE` in [`accessories/kit.py`](src/stinger/accessories/kit.py).

## Assembly

1. Bottom plate, then the 4 arms, then the mid plate. Insert the stack bolts (M3x30, plain nuts: a nyloc is too tall to
   go under the ESC) and the outer arm bolts. Lay the nut keeper round the four stack nuts.
2. Screw the inner arm bolts into the 28 mm standoffs. Tighten everything in a cross pattern.
3. The 35 mm standoffs go on the nose and the tail. Slide `camera_mount` and `tail_mount` over them.
4. Stack, VTX, camera, wiring. The capacitor goes into its saddle ahead of the ESC. Braces onto the arm lugs.
5. Solder the battery lead to the XT60, push the plug down into the socket of `gps_mast` until it stands on the floor
   of the pocket. Unplugging pulls it upwards: pull a 2.5 mm zip tie tight round the socket, in its groove, and add a
   drop of CA glue. The GPS module goes into the tray on foam tape, its lead down inside the mast.
6. Top plate, then the tail part and the action-camera mount on its screws. The side panels snap on last.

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

Then it dresses the quad with the installed kit and its screws, and runs 33 more checks. The screws are every one that
holds a carbon or printed part, the motors' and the camera's own two. Not in the model: the VTX's screws, the thumbscrew
of the action camera and the nut of the SMA socket.

- each joint is measured with the screw in it: the hole, the thread, the length against the grip, the seat under the
  head, and a straight path for the driver at the moment the joint is done up;
- **no plastic in the clamp of an arm bolt.** TPU creeps under a bolt head, the bolt goes slack and the arm rocks. A
  printed part may ride on such a bolt only round a metal sleeve;
- no two screws share a place, no bolt hole is left without a screw, and no screw head is what the quad stands on;
- each of the four arms really slides out once the bolts named above are undone and the stack bolts are slack;
- the lens stays at least 3 mm behind the line from the floor's bumper to the top plate's fork, at every tilt;
- the prong tips stay at least 42 degrees off the lens's axis, and one prong carries at least 50 N at its tip (a beam
  estimate: 149 N up or down, 790 N sideways);
- the battery hides at most 15 degrees of sky from the GPS: 11 measured, along the frame;
- a 24 x 22 x 15 mm box round the battery's plug, for the fingers, is clear of every part;
- there is a place for the XT60, its lead and the capacitor, and nothing else is in it.

### What is not verified, and where the assumptions are

- **Strength was not designed by calculation at first.** The 5 mm section came from typical 5" frames. The analysis came
  later and changed the arm once: see [Strength, measured afterwards](#strength-measured-afterwards).
- **The GPS mast is TPU.** Its stiffness is an estimate (10.5 N/mm at the tray), and how much it moves in flight has not
  been measured. The 11 degrees of hidden sky are worked out for the largest battery, 40 mm tall.
- **How hard the plug can be pulled is unproven.** The XT60 is held by its pocket, a zip tie and CA glue. Print one and
  pull on it before you fly.
- **The camera fork in a crash.** The 149 N are a static bending estimate for the 2 mm carbon alone. A crash is an impact,
  and nothing here says a prong survives one. TPU caps for the tips were considered and dropped: they are wider than
  the carbon, fill more of the picture and need a fixing of their own.
- **A thin pole can still find the lens.** It can pass between the two prongs, which stand 23 mm apart (20 before: they
  were moved out of the picture a little). The line above is about walls, ground and branches wider than the gap.
- **Fasteners are checked as geometry.** Torque, thread-lock and creep over time have not been measured.
- **TPU fits** depend on the printer and the filament, hence the test print above.
- **USB.** The window in the side panels sits on the centre of the stack, at the height of the FC board. If the
  connector on your F405 revision is elsewhere, change `GATE_Y` in
  [`accessories/side_panel.py`](src/stinger/accessories/side_panel.py).
- **Motor screws** are standard M3x8 and reach 3.0 mm past the mount face. The arm guard does not sit under their heads.
- **Motors were read, not measured.** The pad is drilled and checked from makers' drawings, some dimensions scaled off
  them to about 0.3 mm (see [Where the motor screws go](#where-the-motor-screws-go)). No maker prints how deep a screw
  may go. Hold your motor against the DXF before you order.

### Where the motor screws go

Makers print one number twice, "16 x 16". It is the **diameter** of the circle the four M3 stand on, once for each pair
of opposite holes, so each hole is 8 mm from the motor's axis. Up to December 2026 this frame drilled the corners of a
16 mm square instead, 11.3 mm out, and no motor would have bolted on. **Do not cut an arm from an older download.**

The pad was drawn again around the right circle:

| | Before | Now |
|---|---|---|
| Motor screws from the axis | 11.3 mm | **8.0 mm** |
| Pad radius | 16 mm | 13 mm; the feet of the motors read reach 11 |
| Hole under the shaft | 6 mm | 8 mm; the parts that turn there are up to 7.5 mm across |
| Slots | 1.0 mm longer than wide | 0.6 mm, so the whole head stays on carbon |
| One arm | 16.0 g | 14.2 g |

[`motor_data.py`](src/stinger/motor_data.py) lists what fourteen makers' drawings give, and
[`motors.py`](src/stinger/motors.py) puts every motor of the frame's class on the pad: the screws pass, their heads and
the motor's foot bear on carbon, the shaft's end turns free, the thread is filled without reaching the windings, the
bell clears every print, and the wires have a way out. These rows take the circle from the drawings, never from the
frame's own parameters. `tests/test_motors.py` drills the old square again and expects them to fail.

A few old motors have two different circles, 16 and 19 mm. They do not fit; none of the 2207 or 2306 motors read is one.

### Strength, measured afterwards

When [Dart](../dart/) was designed, the engine gained a beam model (`stinger.structure`) and a finite-element check
(`stinger.fea`), and Stinger's arm became the baseline. The baseline came out weak: 597 N and 251 Hz, about 15 000 rpm,
in the middle of a five-inch motor's range. So the arm was redrawn at the same 5 mm: its outer bolt moved from 30 to
40 mm along the arm, which shortens the free length, and it is now widest (18 mm) where the plates let go of it. The
smaller motor pad took off another 1.8 g later, and that is the arm in the last column.
`uv run stinger analyse` gives, for one arm against a 600 MPa allowable (raw numbers in
[`exports/analysis/analysis.json`](exports/analysis/analysis.json)):

| | First arm, FEA | Beam model | **FEA now** (3D, orthotropic carbon) |
|---|---|---|---|
| Mass | 14.6 g | | 14.2 g |
| Vertical load at the allowable | 597 N | 998 N | **908 N** |
| Side load at the allowable | 1514 N | 3328 N | **2832 N** |
| Vertical stiffness | 119 N/mm | 331 N/mm | **251 N/mm** |
| Side stiffness | 580 N/mm | 2942 N/mm | **1420 N/mm** |
| First natural frequency (40 g at the tip) | 251 Hz | 457 Hz | **374 Hz** (about 22400 rpm) |

![Stress under a vertical load](exports/analysis/stress_vertical.png)

These are comparisons, not datasheet values: the real plate can be weaker or stronger than 600 MPa, and nothing has
been broken on a test rig. The analysis assumes a rigid clamp at the plates: that is why the checks insist on metal under
every arm-bolt head. Dart's README shows what sizing by calculation from the start buys.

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
| [`motor_data.py`](src/stinger/motor_data.py), [`motors.py`](src/stinger/motors.py) | the mounting of real motors from their makers' drawings, and the checks that put them on the pad |
| [`joints.py`](src/stinger/joints.py) | what a screwed joint is, and how long its screw has to be; the one source of the parts list |
| [`hardware.py`](src/stinger/hardware.py) | one screw against the whole aircraft: hole, thread, length, seat, driver path. Taken over from the Armor Line |
| [`fastening.py`](src/stinger/fastening.py) | every joint of the frame as dressed, and the rules on top: no plastic in an arm clamp, no shared places, no orphan holes, an arm that comes out |
| [`dressed.py`](src/stinger/dressed.py) | the checks on the quad with its kit: the joints, the lens behind the crash line, the fork in the picture and its strength, the GPS's view of the sky, the hand on the battery plug |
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
| `design.EQUIPMENT` | manifest lines about what it carries (the bill of materials is worked out from the joints) |
| `design.GPS_MASK_LIMIT`, `design.FORK_ANGLE`, `design.PRONG_LOAD`, `design.FRAGILE`, `design.DRESSED_CHECKS` | how much sky the pack may hide from the GPS; how near the lens's axis the camera fork may come, and the load a prong must carry; parts that must not be counted on to shield the camera; its own checks on the dressed quad |
| `fastening.EXTRA_JOINTS`, `Accessory.joints` | screws a design or a printed part adds, or takes over from the frame |
| `design.MASS_LIMIT`, `design.TIP_MASS` | the frame-mass check limit, and the mass at the arm tip for the analysis |
| `design.MOTORS` | the motor classes the frame takes; every drawing of those classes is tried on its pad |
| `design.EXTRA_RENDERS` | more overview images |
| `frame.SHEETS`, `frame.EXTRA` | its own carbon profiles, and extra parts such as cores or pucks |
| `checks.EXTRA_BOLTS` | more bolt axes to probe through every layer |
| `accessories.MODULES` | the printed kit: engine parts by name, its own by dotted path |
| `equipment` constants | motor size, prop thickness, battery size and position; the capacitor, the XT60 and its lead |
| `tiger.STYLE`, `tiger.ARM` | Tiger-style plates and arms |

A design's `__main__.py` is a few lines: import the design, then call `stinger.__main__.main(root=..., prog=...)`.

### Checks that changed

| Check | Before | Now | Why |
|---|---|---|---|
| `foot`: TPU under the bolt head | at least 1.5 mm of TPU between the head and the carbon | no polymer at all between the head and the carbon, on any bolt that clamps an arm; the foot hangs on a metal sleeve and a washer | the old check asked for the fault: TPU creeps and the arm works loose |
| screw lengths in the parts list | typed by hand | computed from the grip and the nut, then measured on the solid | Tigerbee LR's list gave bolts too short for their nylocs once its feet were on; Orb's list and its cargo plate named different bolts |
| the GPS and the battery | the tray's own rows "tray sits behind the battery" and "pocket" (the second could not fail); about 70 degrees of sky hidden, no limit | a mast (`gps_mast` replaces `gps_mount` on Stinger, Hornet, Dart and Tigerbee); at most 15 degrees hidden, the pack may slide 5 mm aft, the drawn module fits its pocket and has a ledge under it, the mast does not sway | the old rows measured the tray, not what the GPS sees |
| `xt60_mount`: "wires drop behind the top plate" | the Y of one opening against the plate's edge | the drawn plug and its lead cut into no carbon part, and 40 % of the connector's face is carried | the socket now leans back, so one Y says nothing; the solids do |
| room for a hand round the plug | only the battery was tested | the whole box against every carbon and printed part and the battery, with the clearance printed | Raptor's mast stood in the box and the row passed |
| a holder and the gear it holds | never compared | at most 0.5 mm3 shared | the solder cups of the XT60 cut 10.4 mm3 into their holder on seven frames |
| what a driver may pass through | any part whose name began with "battery" | the battery itself, not the battery pad | a pad closed over a screw went unseen |
| motor holes | on the corners of a square, and no check asked a motor | on the makers' circle, eight new rows and one renamed parameter, `MOTOR_CIRCLE_D` (a diameter) | "16 x 16" was read as the side of a square; no motor bolted on |
| `arm_guard`: the lip | clear of a "28.4 mm motor base" | clear of the motor's foot (22 mm), under its bell, and the guard stands further out than the bell | 28 mm is the turning bell, not the foot |
| an arm slides out | the front right one | all four | a print behind another arm went unseen |
| the camera's side screws | text | joints, measured like the others | Hornet's jaws and Tiger Beetle's sleeves walled them in; both now have ports for the driver |

`tests/test_fastening.py` breaks each new rule on purpose and expects the check to fail.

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
