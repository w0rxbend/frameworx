# Raptor 7"

**A brutal, acid-green 7-inch that carries a Raspberry Pi and points a camera straight down at whatever it is hunting.**

![Raptor 7", assembled](exports/renders/hero.png)

Raptor is the fourth frame of the collection, chronologically, and the first one that is not a racer: **a 7-inch
computer-vision carrier**. A wide rounded body with three bays on one deck, a bay of its own for a Raspberry Pi or a
Radxa, and a turret under the nose where a servo tilts a second camera from the horizon to looking **straight down**.
It runs on the [Stinger engine](../stinger/) with its own dimensions.

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is checked automatically (85 frame checks, 37 on the dressed quad and 39 tests), and the arm is
> calculated with a beam model and with finite elements. The frame has not been cut, printed or flown. The strength
> figures are comparisons, not datasheet values (see [What is verified and what is not](#what-is-verified-and-what-is-not)).

Every render (each part on its own, each part in its place) is in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

## At a glance

| | |
|---|---|
| Layout | wide-X, 328 mm wheelbase, 7" props (177.8 mm) |
| Body | 74 x 283 mm, R12 corners, an arrow tail; three bays in a row on one deck |
| Bay height | **35 mm** along the whole length |
| Arms | **8 mm**, 20 mm wide where they leave the sandwich, 12 mm at the motor; a 3 mm brace from front arm to rear arm |
| Floor | two skins (2 + 1.5 mm) with the arms and 8 mm inserts between them |
| Standoffs | **14 identical** M3x35 |
| Carbon | 8 distinct parts, **318 g**, plus 19.5 g of standoffs (heavy: see section 4 and [what is still open](#what-is-verified-and-what-is-not)) |
| Prints | 21 kinds of parts: TPU about 145 g, PETG (the turret and the nut keeper) about 21 g |
| Turret | one axis, **+15 to -90 degrees**, direct drive from a 9 g servo, behind a TPU chin bar |
| Companion computer | 85 x 56 mm boards (Raspberry Pi 3/4/5, Radxa ROCK 3C/4C+/5C) or a Zero-size board (65 x 30 mm) |
| Checks | 85/85 frame checks, 37/37 on the dressed quad (joints, screws, crash line, power parts), every accessory passes its own, no clashes |

## 1. What was asked for, and what came out

| Requirement | Answer |
|---|---|
| Rounded | the body is a rectangle with R12 corners, the top plate has concave sides, and the carbon has no sharp corner anywhere (the smallest radius is 1 mm) |
| Lots of room for the FC and a Radxa / Raspberry Pi | a 98 x 59 x 35 mm rear bay just for the computer, the stack separately in the centre. 12.1 mm stays free above the board for a fan or a HAT |
| Lots of room for the camera and a servo | the computer-vision camera hangs **under the nose** instead of being squeezed into the body: there nothing stops it from moving or from seeing |
| Tilt the camera down | a turret: from +15 degrees above the horizon to -90. It hangs low enough for a 76 degree view to miss the frame all the way down |
| 7 inches | a 328 mm wheelbase, 74 mm between blade tips across and 32 mm along |
| Elegant, aggressive lines | panels with raked "horns" at the front and "fins" at the rear, an arrow tail, arms and braces that close into one triangle |
| Graffiti | "paint drips": slots running down from the top edge of the panels (they are the vents too); the tag **RAPTOR** sunk into the rear panels; a crown in the top plate and a spiked crown on the tail for the antennas; an acid-green accent |
| Brutal, monstrous, solid | 8 mm arms, 14 standoffs, four 45 mm talon legs, "fangs" in the motor pads, claw marks in the braces |

From the four photo references:

1. **An H frame with a faceted body and side rails** -> side braces between the arms as "rails" with graphics.
2. **A racing frame with arrow-shaped arms and triangular cut-outs** -> triangular "fangs" in the motor pads, the arrow
   tail.
3. **A frame with angular TPU panels and a GoPro mount** -> raked panels with slots, a stock action-camera mount on top.
4. **A frame with tall side walls** -> a tall (35 mm) body, closed by panels on both sides.

## 2. Layout

![From above](exports/renders/complete_top.png)

The origin is the centre of the stack. +Y is the nose.

| Bay | Where (Y, mm) | What goes in it |
|---|---|---|
| Nose | +30 to +125 | a 19 or 22 mm FPV camera between the front standoffs; an analog VTX, 20 x 20 or 30.5 x 30.5; about 31 mm of free deck between them (receiver, BEC); a 12.5 x 30 mm capacitor across the deck between the VTX and the ESC; a window in the deck for the camera ribbon and the servo lead |
| Centre | -25 to +25 | the 30.5 x 30.5 stack (SpeedyBee F405 + 4-in-1 ESC). Open at the sides: the motor wires come in here, and the flight controller's USB is reached here |
| Rear | -128 to -30 | the computer on a TPU tray. USB and Ethernet towards the tail, the SD card towards the stack |
| Top | -70 to +70 | a battery up to 46 x 140 mm (6S 3000-4000 mAh, or a 6S2P 21700 pack), an action camera ahead of it; behind it the crown: a GPS on a 40 mm mast, the XT60 socket, the antennas |
| Under the nose | +86 to +125 | the turret with its servo and camera |
| Round the nose | to +131 | the chin bar |

Heights (Z = 0 is the underside of the bottom skin):

| Level | Z, mm |
|---|---|
| Talons on the ground | -45 |
| Lowest point of the turret (at 59 degrees down) | -39.4 |
| Turret tilt axis | -22.5 |
| Bottom skin / arms / deck | 0 to 2 / 2 to 10 / 10 to 11.5 |
| Bays | 11.5 to 46.5 |
| Blades (band, flex included) | 28 to 44 |
| Top plate | 46.5 to 48.5 |

Worth knowing about the computer:

- The board stands on four TPU posts, 5 mm above the deck. There is a window in the deck under it for air.
- The battery lead runs over it to the tail, under the top plate. That is why the bays keep their 35 mm.
- **Power it through the GPIO** (5 V from a BEC). The USB-C and HDMI on a Raspberry Pi face left and are covered by the
  left rear panel; the panel comes off without tools.
- 100 x 72 mm boards (ROCK 5B, Orange Pi 5 Plus, Jetson carriers) **do not fit**: there are 61 mm between the mid
  standoffs.
- The arrow tail lies under the USB plugs and takes the hit that would otherwise land on them.

![Standing on its talons](exports/renders/stance.png)

## 3. The turret

![The turret](exports/renders/turret.png)

Three rigid PETG parts (not TPU: a camera on a soft mount cannot be calibrated):

| Part | What it does |
|---|---|
| **Bracket** | bolts under the nose with three M3 bolts: two are the bolts that already hold the front standoffs, the third takes a nyloc on the deck. The left wall holds the servo, the right cheek the pivot |
| **Cradle** | holds a 25 x 24 mm camera board on four M2 posts. Its left wall slides onto the servo horn, its right wall onto an M3 screw in the cheek |
| **Spacer** | a C-shaped washer on the pivot screw. It takes up the 2 mm of play needed to slide the cradle onto the horn, so it goes on last |

**In a nose-in crash the camera comes last.** The turret used to stand ahead of everything else. Its axis has moved 12 mm
back, and a TPU `chin_bar` now wraps the nose of the floor: it stands 5.7 mm ahead of the vision camera's lens at the
worst tilt, leans on the edge of the carbon, and stays out of the picture. Above, the top plate's fork reaches ahead of
the FPV camera. Its tips are in the picture of a wide lens: at 30 degrees of tilt they stand 46.3 degrees off the FPV
camera's axis (the props 60.1), so a camera that sees more than about 93 degrees across has them in view. They stood at
32.9 until they were set 14 mm further apart.

What the code checks (`raptor check`):

- The cradle with its camera travels **the whole way from +15 to -90 degrees without touching anything**; the smallest
  gap to the bracket is 2.2 mm.
- In a 76 degree (diagonal) field of view there is **no part of the quad** at 0, -45 and -90 degrees: no talons, no
  arms, no motors.
- The turret is always at least 5.6 mm above the ground the talons stand on. (An earlier version of this page said 8.5 mm:
  the check looked only at the end of the travel, and the camera hangs lowest on the way there.)

Limits to know about up front:

- **One axis, no stabilisation.** It tilts the camera; it is not a gimbal. The servo holds the angle but does not damp
  the frame's vibration.
- **Direct drive from a 9 g servo** (SG90 / MG90S class). The servo's gear backlash is the camera's backlash. For
  measurement work, a metal-geared servo is the better choice.
- The cradle is made for a **25 x 24 mm board with 21 x 12.5 mm holes** (Raspberry Pi Camera Module 2 / 3 and
  compatibles). Another camera needs another cradle; the bracket stays.
- The camera sits 11.5 mm right of the frame's centre line, because the servo lies to its left. For calibration that is
  simply a known constant.
- Assembly order: bracket, servo, horn, cradle, pivot screw, spacer. The servo covers the bracket's left bolt, so the
  bracket goes on first. The chin bar hooks round the nose before the front talons, whose bolts hold it.

## 4. Calculation: the arm

### What turned up

The first version was "Dart, only longer": a 6 mm arm, 24 -> 14 mm. Finite elements gave it a first natural frequency
of **203 Hz** with a 62 g motor and prop on the tip. 203 Hz is 12 200 rpm: the middle of a 7-inch motor's throttle,
which is exactly where a camera carrier cruises. The arm would have resonated precisely where it most needs to be calm.

Beam model (`stinger.structure`), the free part of the arm without the motor pad:

| Variant | Mass, g | Load to failure, vertical / side, N | Vertical stiffness, N/mm | Frequency, Hz |
|---|---|---|---|---|
| 6 mm, bolt at 56 mm, 24 -> 14 (first version) | 9.6 | 1100 / 4224 | 140 | 238 |
| 6 mm, bolt at 62 mm, 24 -> 14 | 8.6 | 1191 / 4478 | 178 | 269 |
| 8 mm, bolt at 56 mm, 20 -> 12 | 10.8 | 1630 / 3980 | 278 | 335 |
| **8 mm, bolt at 62 mm, 20 -> 12 (chosen)** | **9.6** | **1765 / 4243** | **354** | **379** |
| 8 mm, bolt at 62 mm, 24 -> 14 | 11.4 | 2118 / 5970 | 422 | 413 |

The chosen variant weighs the same as the first one in its free part, takes the same side load, takes 60 % more
vertical load and is 2.5 times as stiff. The price is a thicker sheet and 4 g per arm (36.5 g against 32.4 g): the root
and the motor pad got thicker as well.

### Finite elements on the real shape

`stinger.fea`: 3D, orthotropic 0/90 carbon (E = 60 GPa, G12 = 4.5 GPa), the arm clamped on both faces under the legs of
the skins, the load put into the walls of the motor-screw holes.

| | 6 mm (first version) | **8 mm (chosen)** |
|---|---|---|
| Vertical load at 600 MPa | 1037 N | **1552 N** |
| Side load at 600 MPa | 3939 N | **3859 N** |
| Stiffness, vertical / side | 120 / 977 N/mm | **292 / 1021 N/mm** |
| First natural frequency (62 g motor) | 203 Hz | **310 Hz** |
| The same in motor speed | 12 200 rpm | **18 600 rpm** |
| Arm mass | 32.4 g | **36.5 g** |

![Stress under a vertical load](exports/analysis/stress_vertical.png)

How to read it:

- **The beam model overestimates the frequency by about 15 %** (238 against 203 Hz for the first version): it does
  not see the compliance of the clamp. So in the beam table, trust the differences between rows, and take the absolute
  numbers from FEA.
- The braces are **not** in the calculation: one arm is computed. They add stiffness in the plane of the frame, so the
  side numbers are a lower bound. A flat brace does almost nothing for the vertical frequency.
- 600 MPa is a cautious limit for a 0/90 weave **along the fibres**. Cut the arms along the fibres; at 45 degrees the
  strength is several times lower.
- A 2807 motor on 6S makes about 20 N of thrust. The static strength margin is huge; the arm is sized by its
  frequency, not by force.

## 5. What to order

### Carbon

| Part | Thickness | Qty | File |
|---|---|---|---|
| Bottom skin | 2 mm | 1 | `cnc/plate_bottom_2mm.dxf` |
| Deck | 1.5 mm | 1 | `cnc/plate_mid_1.5mm.dxf` |
| Top plate | 2 mm | 1 | `cnc/plate_top_2mm.dxf` |
| Arm | **8 mm** | 4 | `cnc/arm_8mm_x4.dxf` |
| Brace | 3 mm | 2 | `cnc/brace_3mm_x2.dxf` |
| Nose insert | 8 mm | 1 | `cnc/core_nose_8mm.dxf` |
| Tail insert | 8 mm | 1 | `cnc/core_tail_8mm.dxf` |
| Puck under a mid standoff | 8 mm | 4 | `cnc/puck_8mm_x4.dxf` |

Four sheet thicknesses: 1.5, 2, 3 and 8 mm. Every outline is arcs and lines only, the narrowest carbon web is 2.29 mm,
the smallest radius 1 mm (a 2 mm router bit).

### Hardware

For the quad with every part of the assembly fitted. The code works the lengths out from the joints it checks.

| What | Qty | Where |
|---|---|---|
| M3 x 35 mm round standoff, OD 5 | 14 | front, stack front, stack rear, rear, nose, mid front, mid rear |
| M3 x 35 button head + M3 nut | 4 | stack bolts: through the 11.5 mm floor, nut on the deck in the nut keeper, then the stack |
| M3 x 20 button head | 4 | front standoffs, from below through the turret bracket, before the servo goes in; nose standoffs, from below through the front talons and the chin bar, before the turret's servo goes in |
| M3 x 20 button head + nyloc | 1 | turret bracket, nut on the deck |
| M3 x 18 button head | 6 | inner arm bolts, from below into the stack standoffs; tail standoffs, from below through the rear talons |
| M3 x 16 button head | 4 | mid front standoffs, from below; mid rear standoffs, from below |
| M3 x 16 button head + nyloc | 8 | outer arm bolts, from below, nut on the deck; braces to the arm lugs |
| M3 x 10 button head | 4 | tail part and top plate into the rear standoffs; action-camera mount, front, into the standoffs |
| M3 x 10 button head + nyloc | 2 | action-camera mount, rear, nut under the top plate |
| M3 x 8 button head | 10 | top plate into the standoffs |
| M3 x 8 button head + nyloc | 2 | companion-computer tray, nut under the deck |
| M3 x 12 | 16 | motors, 19 x 19 mm: check your motor's thread depth |
| M2 x 5 pan head | 2 | camera, through the cheeks of its mount |
| 2.5 mm zip tie | 2 | the capacitor; round the XT60 socket |
| M3x10 | 1 | turret pivot |
| M2.5x6 self-tapping | 4 | computer board |
| M2x5 self-tapping | 4 | camera board |

**Changing an arm.** Any of the four: undo the arm's two bolts and its brace bolt, slacken the four stack bolts half a turn from below (they
clamp the arm roots too, through open slots) and slide the arm out. The stack stays in place: the flat `nut_keeper` ring
holds its nuts, which are under the ESC.

**Not done: a core round the stack bolts.** The four stack bolts still clamp the arm roots, so they have to be slackened for
an arm change. The way out is a core as thick as the arms round those four bolts, with each arm ending on a shallow V
about 9 mm out from the centre and held by its own bolts only. That redraws the floor and the arms and
needs their analysis again; it has not been started.

### What it is sized for

2806.5 / 2807 motors (19 x 19 mm holes, M3), 7" props, a 30.5 x 30.5 stack, a battery up to 46 x 140 x 46 mm.
The estimated all-up weight with a Raspberry Pi 4 and a 6S 3300 mAh battery is **about 1.35 kg** (an estimate, not
weighed).

## 6. Printing

| Part | Material | Qty | Mass each, g | Size on the bed, mm |
|---|---|---|---|---|
| `panel_front_right`: side panel, front right | TPU 95A | 1 | 9.8 | 13 x 109 x 35 |
| `panel_front_left`: side panel, front left | TPU 95A | 1 | 9.8 | 13 x 109 x 35 |
| `panel_rear_right`: side panel, rear right | TPU 95A | 1 | 11.2 | 13 x 129 x 35 |
| `panel_rear_left`: side panel, rear left | TPU 95A | 1 | 11.2 | 13 x 129 x 35 |
| `turret_bracket`: turret bracket | PETG | 1 | 12.1 | 57 x 39 x 29 |
| `turret_cradle`: turret camera cradle | PETG | 1 | 5.5 | 34 x 27 x 18 |
| `turret_spacer`: turret pivot spacer | PETG | 1 | 0.1 | 7 x 9 x 2 |
| `talon_front`: talon (front leg) | TPU 95A | 2 | 6.3 | 28 x 51 x 12 |
| `talon_rear`: talon (rear leg) | TPU 95A | 2 | 6.3 | 26 x 51 x 12 |
| `chin_bar`: chin bar | TPU 95A | 1 | 8.5 | 80 x 29 x 13 |
| `sbc_tray`: companion-computer tray, 58 x 49 mm boards | TPU 95A | 1 | 4.4 | 56 x 67 x 5 |
| `sbc_tray_zero`: companion-computer tray, 58 x 23 mm boards *(variant)* | TPU 95A | 1 | 6.2 | 52 x 67 x 5 |
| `nut_keeper`: stack-nut keeper | PETG | 1 | 2.9 | 42 x 42 x 2 |
| `camera_mount_19`: camera mount, micro 19 mm | TPU 95A | 1 | 5.7 | 40 x 18 x 27 |
| `camera_mount_22`: camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 5.1 | 40 x 18 x 27 |
| `cap_saddle`: capacitor saddle (12.5 x 30 mm can) | TPU 95A | 1 | 2.2 | 34 x 17 x 7 |
| `crown`: crown (GPS mast, XT60 socket and antenna holder) | TPU 95A | 1 | 19.3 | 74 x 45 x 40 |
| `arm_guard`: arm guard | TPU 95A | 4 | 4.3 | 39 x 41 x 11 |
| `battery_pad`: battery pad | TPU 95A | 1 | 10.0 | 46 x 140 x 3 |
| `wire_clip`: motor-wire clip | TPU 95A | 4 | 0.6 | 21 x 21 x 6 |
| `gopro_mount`: action-camera mount (GoPro prongs) | TPU 95A | 1 | 8.5 | 42 x 26 x 23 |

TPU 95A, 0.4 mm nozzle; the turret is PETG or ASA, 4 perimeters; the nut keeper is PETG, solid. Every part rests on the bed on a flat face and prints
without supports, and the code checks that too (the overhang area is measured on the mesh). The talons are springs:
4 perimeters and 40 % infill or more.

The tag on the rear panels was redrawn for the new name: six condensed block letters (6.8 mm wide, 2.4 mm stroke,
15 mm tall) that fit between the tail ring and the mid ring, sunk 0.7 mm into a 2 mm skin.

> [!CAUTION]
> Props off on the bench. Respect 6S LiPos, and check your local rules (and other people's privacy) before you fly a
> camera platform over anything that is not yours.

## 7. Code

The frame runs on the [Stinger engine](../stinger/) with its own dimensions
([`src/raptor/sizing.py`](src/raptor/sizing.py)), carbon profiles ([`profiles.py`](src/raptor/profiles.py)), payload
([`payload.py`](src/raptor/payload.py): the computer, the servo, the camera) and printed parts
([`accessories/`](src/raptor/accessories/)).

```sh
cd frames/raptor
uv sync
uv run raptor check                      # every geometric check
uv run raptor analyse                    # beam model + FEA (needs the system libGLU: apt install libglu1-mesa)
FREECAD_CMD=/path/to/FreeCAD uv run raptor export   # exports/: DXF, STEP, STL, 3MF, FreeCAD
xvfb-run -a uv run raptor render         # renders and the gallery
uv run pytest -q
```

`uv run raptor all` runs the export and then the render in one go. To change the camera board, the turret travel or the
talon height, edit the constants at the top of [`payload.py`](src/raptor/payload.py) and
[`accessories/talon.py`](src/raptor/accessories/talon.py); afterwards `raptor check` tells you whether everything
still clears.

## What is verified and what is not

**Verified by code:** every part is one solid; the parts intersect neither each other nor the electronics; every bolt
passes through all of its layers; the standoffs stand on carbon; the body and every printed part stay 2.5 mm outside
the prop discs; both FPV cameras clear their whole tilt range; the turret clears its whole travel; carbon webs are at
least 2 mm; prints need no supports and have no walls under 0.9 mm.

With the kit and its screws in place: each joint has its thread, its length and a path for the driver; no plastic is in
the clamp of an arm bolt; no two screws share a place; each of the four arms slides out; a 24 x 22 x 15 mm box round the
battery's plug is clear, with 4.2 mm more to the crown; the FPV lens stays 5.6 mm (19 mm camera) or
3.1 mm (22 mm) behind the line from the floor to the fork, 3 mm being the least allowed; the chin bar meets a wall before
the vision camera; the GPS looks over the pack, which hides 9 degrees of sky (15 allowed).

These screws are **not** in the model, only in the parts list: the turret's servo screws and its M3 x 10 pivot, the four
M2 x 5 of the vision camera's board, the four M2.5 x 6 of the computer, the VTX's screws, the action camera's thumbscrew
and the SMA nut.

**Checks that changed:**

| Check | Before | Now | Why |
|---|---|---|---|
| bridges in the crown | 23 mm2 allowed | 24 mm2 allowed (23 measured) | the exit of the GPS lead at the foot of the hollow mast; short, but print one before you rely on it |
| the crown's "GPS pocket" | a line of text that could not fail | the drawn module fits the pocket and at least 20 % of its underside is carried | the old row measured nothing |
| the crown "sits behind the battery" | its front edge against the pack | the pack may slide 5 mm aft and still clears it; it hides at most 15 degrees of sky; the mast does not sway | the old tray passed while it lay in the pack's shadow |
| room for a hand round the plug | only the battery was tested, and it passed with 638 mm3 of the crown in the box | every carbon and printed part and the battery | the tray moved 10 mm forward to clear it |

The tests move the crown back, shorten the mast, offer a module that does not fit, and expect each of these to fail. The
rules that changed with the engine are in [Stinger's README](../stinger/README.md#checks-that-changed).

**Still open: this is a heavy, tall seven.** 318.3 g of carbon and 19.5 g of standoffs, and a bay 35 mm high along the
whole length. The height is there for the computer: its board and plugs, and the battery lead over them with the 8 mm
the check wants, need about 31 mm at the least. The mass is the 8 mm arms (sized by their frequency), a floor 74 x 283 mm
and 14 standoffs, of which six more than the stack and the camera need carry the panels, the talons and the turret.
Lighter plates, a lower nose and fewer standoffs have not been tried; that is a redesign with its own analysis.

**Not verified:**

- Torque, thread-lock and creep in the real joints: they are checked as geometry only. The talons' bolts still press on
  TPU: they hold standoffs, not arms, but check them after the first flights.
- A thin pole can still pass between the fork's prongs, 33 mm apart, or under the chin bar into the turret.
- The camera fork in a crash: one prong carries 281 N up or down and 2256 N sideways at its tip, a static bending
  estimate for the carbon alone. A crash is an impact, and that has not been calculated. TPU caps for the tips were
  dropped: they are wider than the carbon, fill more of the picture and need a fixing of their own.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on it.
- Nothing has been built. The TPU fits (the rings on the standoffs, the talons) follow rules that work for TPU 95A, but
  nobody has measured them on this frame.
- The SG90 servo, the Raspberry Pi and the camera are modelled from their typical drawings. **Servos of this class
  differ by half a millimetre between makers**: measure yours before you print the bracket.
- A 2807 motor's speed at cruise is taken as 9 000-13 000 rpm: a typical estimate, not a measurement.
- The FEA models one arm rigidly clamped in the sandwich; the real clamp is softer, so the real frequency will be a
  little lower than calculated.
- The talons (TPU, 45 mm) are checked only as columns in compression; nobody has tested a hard landing with sideways
  speed on them.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Raptor-7inch.FCStd (FreeCAD), raptor_frame.step/.stl, raptor_complete.step/.stl
  analysis/       analysis.json and the stress plots of the arm
  renders/        overview images (turret and stance included), parts/, installed/
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
