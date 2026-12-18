# Orb 7"

**A round, barrel-bodied 7-inch cargo hauler that keeps its payload in the one spot no propeller blows on.**

![Orb 7", assembled](exports/renders/hero.png)

Orb is the fifth frame of the collection, chronologically, and the first one built to carry things: **a 7-inch cargo
quad**. A round drum of a body, the load slung under the belly in the only zone no rotor blows on, tall legs, a bumper
all the way round, and holes for everything common, from a 30.5 mm stack to a Raspberry Pi Zero or a Radxa Zero. It
runs on the [Stinger engine](../stinger/) with its own dimensions.

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is checked automatically (80 frame checks and 25 tests), the arm is
> calculated with a beam model and with finite elements, and the aerodynamic numbers come from geometry and momentum
> theory. Nothing has been cut, printed or flown yet (see [What is verified and what is not](#what-is-verified-and-what-is-not)).

Every render (each part on its own, each part in its place) is in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

## At a glance

| | |
|---|---|
| Layout | **a true X** (every arm at 45 degrees), 354 mm wheelbase, 7" props |
| Body | a 160 mm disc; the side panels turn it into a 170 mm barrel; 35 mm tall bays |
| Cargo | a 96 mm plate under the belly: 21 captive M3 nuts on a 15 mm grid, slots for two straps, a servo release |
| Legs | 4 x 60 mm: a load up to 90 x 90 x 45 mm lands on the legs, not on itself |
| Arms | **8 mm**, 20 -> 12 mm wide; the base holds the first 83 mm of each one |
| Standoffs | **14 identical** M3x35, eight of them round the rim |
| Carbon | 5 distinct parts, **301 g** |
| Prints | 13 kinds of parts: TPU about 201 g, PETG (the cargo plate) about 33 g |
| Companion computer | a Zero-size 65 x 30 mm board (Raspberry Pi Zero / Zero 2 W, Radxa Zero / Zero 3W / 3E) |
| Props over carbon | **4.9 %** of the working disc area |
| Checks | 80/80 frame checks, every accessory passes its own, no clashes |

## 1. What was asked for, and what came out

| Requirement | Answer |
|---|---|
| Round shapes | Every carbon outline is arcs and lines; the base and the top plate are circles. The side panels are solids of revolution round the frame's axis |
| Like the sketch | A round base, X arms that run in under the circle, a camera cut-out at the front between two standoffs, "gills" over the side bays |
| Made for cargo | A true X: the load hangs exactly under the centre of thrust, and the frame is the same from every side. A plate with nuts, straps, a release, tall legs |
| Every accessory | Side panels (4), a rim bumper (4 segments), legs (4), motor guards (4), a cargo plate, a release, a computer tray, a GPS and antenna holder, a camera mount (19 and 22 mm), a battery pad, wire clips |
| Lots of holes | Deck: VTX 20 x 20, 30.5 x 30.5 and 20 x 20 in each side bay, the computer tray. Top: accessory holes, strap slots. Plate: 21 nuts |
| Radxa and Raspberry Pi Zero SBCs | a separate full-width rear bay; the board lies across it on a soft TPU tray |
| Futuristic, in the spirit of Star Wars | a light-grey barrel hull, one orange marking colour, panel lines (a groove round the equator, the outline of a hatch), round ports in the top plate, "gills". Shape and details are Orb's own: a style, not a copy of any particular ship |
| Aerodynamics | section 2 |

## 2. Aerodynamics

For a cargo quad what matters is not the drag of the body but **what lies under the propellers**. Everything under a
disc brakes the flow that should have made thrust, and that costs energy every second.

| What | Number | How it was obtained |
|---|---|---|
| Share of the working disc area over carbon | **4.9 %** | area of the arm and the base finger under the propeller ring (without the 40 mm hub) / ring area, `orb/aero.py` |
| Zone no propeller blows on | a circle of **R 88.1 mm** | 177 mm (motor circle) - 88.9 mm (prop radius) |
| Gap between a blade tip and the widest point of the hull | **3.1 mm** | R 88.1 - R 85.0 |
| Frontal area | **103 cm2** from any side | base with bumper + barrel + battery |
| Body drag at 15 m/s | **1.1 N** | Cd about 0.8 (a bluff body), an estimate |

What follows from that in the design:

- **The load stays inside R 88 mm.** A 90 x 90 mm box, the 96 mm plate, the release: all inside. The load is not in
  the downwash and does not eat thrust.
- **Legs only under the arms.** An arm already shadows that strip of the disc, so a leg adds almost nothing.
- **Motor wires run along the arm**, clipped to it, and enter the body through a gate in the lower edge of the panel.
- **A barrel, not a drum.** The panels lean in by 40 degrees top and bottom: prop wash and oncoming air flow round an
  edge instead of hitting a flat wall. Honestly, at cargo speeds the body drag is small (1.1 N at 15 m/s against 4-6 N
  of thrust from one motor at hover), so the barrel is more about panel stiffness and printing without supports than
  about speed.

Hover power (momentum theory, propeller figure of merit 0.6, motor and ESC efficiency 0.8):

| All-up mass | Ideal | Expected electrical | Hover on 6S 3300 mAh (80 % of capacity) |
|---|---|---|---|
| 1.5 kg | 114 W | 238 W | about 15 min |
| 2.0 kg | 176 W | 367 W | about 10 min |
| 2.5 kg | 246 W | 513 W | about 7 min |

The frame itself with electronics and a battery weighs about 1.5 kg (an estimate: carbon 301 g, standoffs 20 g, prints
234 g, motors and props about 260 g, electronics about 130 g, battery about 520 g), so the rows are: no load, +0.5 kg
and +1 kg. This is a comparative estimate, not a promise: the real number depends on the prop, the motor and the wind.
`uv run python -m orb.aero` prints these figures.

## 3. Cargo

![From below](exports/renders/belly.png)

**The plate** (PETG, 96 x 4 mm) bolts on from below with four bolts into the stack standoffs: the same holes that hold
the arms. The M3 nuts drop into their pockets before the plate goes on, and are then held between the plate and the
base.

- **A 15 mm grid** for brackets, boxes, holders.
- **A 30.5 mm square in the middle**: anything made for a stack mount fits there, a second camera, a lidar, an LED
  module.
- **Four slots** for two crossed straps, for soft loads.

**The release** (a separate variant, not shown in the assembly) is two jaws on a 3 mm steel pin. The load's ring hangs
between the jaws on the pin, and a 9 g servo pulls the pin out. The jaws carry the load and the servo only moves the
pin, so a small one is enough. The servo's travel (±35 degrees) pulls the pin 12.6 mm; letting go takes 8.0 mm.

**The legs** are 60 mm, TPU, each on the two outer bolts of its arm. A 90 x 90 x 45 mm box under the plate stays
9 mm above the ground.

**How much it can carry has not been calculated**: neither the strength of the PETG plate nor the motors' thrust is
checked in this model. If you assume a typical 1.5 kg or so of maximum thrust per 2807 motor with a 7" prop on 6S
(check your motor's data sheet) and a 2:1 thrust margin, the all-up mass comes out at up to about 3 kg, which is a
load of roughly 1-1.5 kg. Start with 300-500 g.

## 4. Layout

![From above](exports/renders/complete_top.png)

The origin is the centre of the stack; +Y is the nose.

| Bay | Where | What goes in it |
|---|---|---|
| Nose | between the camera standoffs and the nose pair | a 19 or 22 mm FPV camera (15-45 degree tilt), a 20 x 20 VTX behind it |
| Side (2) | under the gills | 30.5 x 30.5 and 20 x 20 holes in each: a 30.5 VTX, the receiver, a BEC, sensors (GPS only on top: carbon blocks the signal) |
| Centre | the 30.5 x 30.5 stack | SpeedyBee F405 + 4-in-1 ESC |
| Rear | full width | a Zero-size computer on a TPU tray, 25 mm of free space above it |
| Top | lengthwise | a 6S battery up to 46 x 132 mm; GPS and antenna holder behind it |
| Under the belly | the R 88 circle | the cargo |

Heights (Z = 0 is the underside of the bottom skin): legs -60, cargo plate -6 to -2, base 0 to 11.5, bays 11.5 to
46.5, blades 28 to 44, top plate 46.5 to 48.5.

![Standing on its legs](exports/renders/stance.png)

## 5. Calculation: the arm

The arm is the same section already calculated for [Raptor](../raptor/) (8 mm, 20 -> 12 mm): with a 62 g motor and
prop on a 7-inch, a 6 mm arm would resonate at mid throttle. Here the base holds the arm with a finger out to 83 mm,
so the free length is 72.4 mm.

| | Beam model | FEA (3D, orthotropic carbon) |
|---|---|---|
| Vertical load at 600 MPa | 1767 N | **1612 N** |
| Side load at 600 MPa | 4247 N | **4050 N** |
| Vertical stiffness | 356 N/mm | **286 N/mm** |
| First natural frequency (62 g motor) | 380 Hz | **307 Hz** (about 18 400 rpm) |
| Arm mass | | 37.4 g |

![Stress under a vertical load](exports/analysis/stress_vertical.png)

- The beam model overestimates the frequency by about 15 %: it does not see the compliance of the clamp. Take the
  absolute numbers from FEA.
- 600 MPa is a cautious limit for a 0/90 weave **along the fibres**. Cut the arms along the fibres.
- A motor's thrust at hover is 4-6 N, at full throttle around 15 N. The arm is sized by its frequency, not its
  strength.

## 6. What to order

### Carbon

| Part | Thickness | Qty | File |
|---|---|---|---|
| Bottom skin | 2 mm | 1 | `cnc/plate_bottom_2mm.dxf` |
| Deck | 1.5 mm | 1 | `cnc/plate_mid_1.5mm.dxf` |
| Top plate | 2 mm | 1 | `cnc/plate_top_2mm.dxf` |
| Arm | **8 mm** | 4 | `cnc/arm_8mm_x4.dxf` |
| Puck under a standoff | 8 mm | 10 | `cnc/puck_8mm_x10.dxf` (or ten M3 x 8 mm spacers) |

The narrowest carbon web is 2.96 mm, the smallest radius 1 mm (a 2 mm router bit).

### Hardware

| What | Qty | Where |
|---|---|---|
| M3x35 standoff, round, 5 mm | 14 | all on the deck |
| M3x35 + nut | 4 | stack bolts through the 11.5 mm base |
| M3x22 button head | 4 | inner arm bolts, through the cargo plate (M3x16 without the plate) |
| M3x18 | 8 | the rim standoffs, through the bumper |
| M3x16 | 2 | camera standoffs |
| M3x20 + nyloc | 8 | the two outer bolts of each arm, nut in the leg |
| M3x8 | 14 | top plate |
| M3x12 | 16 | motors: the arm is 8 mm, **check your motor's thread depth** |
| M3 nut | 21 | cargo plate |
| M3x6 + nut | 2 | computer tray |
| M2.5x6 self-tapping | 4 | computer board |

Sized for 2806.5 / 2807 motors (19 x 19 mm), 7" props, a 30.5 mm stack, a 6S battery up to 46 x 132 x 46 mm.

## 7. Printing

| Part | Material | Qty | Mass each, g | Size on the bed, mm |
|---|---|---|---|---|
| `hull_a`: hull panel A (front right, rear left) | TPU 95A | 2 | 12.2 | 70 x 82 x 35 |
| `hull_b`: hull panel B (front left, rear right) | TPU 95A | 2 | 12.2 | 70 x 82 x 35 |
| `bumper`: rim bumper | TPU 95A | 4 | 9.1 | 96 x 29 x 13 |
| `leg`: landing leg | TPU 95A | 4 | 18.1 | 44 x 64 x 16 |
| `cargo_plate`: cargo plate | PETG | 1 | 33.1 | 96 x 96 x 6 |
| `cargo_hook`: cargo release (servo hook) *(variant)* | PETG | 1 | 14.1 | 57 x 39 x 29 |
| `sbc_tray`: companion-computer tray (Zero size) | TPU 95A | 1 | 3.6 | 67 x 32 x 5 |
| `camera_mount_19`: camera mount, micro 19 mm | TPU 95A | 1 | 5.7 | 40 x 18 x 27 |
| `camera_mount_22`: camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 5.1 | 40 x 18 x 27 |
| `perch`: perch (GPS tray and antenna holder) | TPU 95A | 1 | 4.1 | 49 x 34 x 19 |
| `arm_guard`: arm guard | TPU 95A | 4 | 4.3 | 40 x 40 x 11 |
| `battery_pad`: battery pad | TPU 95A | 1 | 10.1 | 46 x 132 x 3 |
| `wire_clip`: motor-wire clip | TPU 95A | 4 | 0.7 | 22 x 22 x 6 |

TPU 95A, 0.4 mm nozzle. The cargo plate and the release are PETG or ASA, 4 perimeters, 40 % infill. Every part rests
on the bed on a flat face and prints without supports: the code checks that. The side panels print standing up, the
way they stand on the deck: 40 degrees of lean is the limit a printer takes without supports.

> [!CAUTION]
> Props off on the bench. A 7-inch with a load is a lot of energy: check the release before every flight, never fly
> loads over people, and follow your local rules on payloads and drops. Treat 6S LiPos with care.

## 8. Code

The frame runs on the [Stinger engine](../stinger/) with its own dimensions ([`src/orb/sizing.py`](src/orb/sizing.py)),
profiles ([`profiles.py`](src/orb/profiles.py)), payload ([`payload.py`](src/orb/payload.py)), aerodynamic estimates
([`aero.py`](src/orb/aero.py)) and printed parts ([`accessories/`](src/orb/accessories/)).

```sh
cd frames/orb
uv sync
uv run orb check                      # every geometric check
uv run orb analyse                    # beam model + FEA (needs libGLU: apt install libglu1-mesa)
uv run python -m orb.aero             # the aerodynamic figures
FREECAD_CMD=/path/to/FreeCAD uv run orb export   # exports/: DXF, STEP, STL, 3MF, FreeCAD
xvfb-run -a uv run orb render         # renders and the gallery
uv run pytest -q
```

`uv run orb all` runs the export and then the render in one go.

## What is verified and what is not

**Verified by code:** every part is one solid; nothing intersects; every bolt passes through all of its layers; the
standoffs stand on carbon; the body and the printed parts stay 2.5 mm outside the prop discs; no propeller is over the
body or the load; both FPV cameras clear their tilt range; a 90 x 90 x 45 mm load clears the legs; the release servo's
travel pulls the pin; carbon webs are at least 2 mm; prints need no supports and have no walls under 0.9 mm.

**Not verified:**

- Nothing has been built. The TPU fits (the rings on the standoffs, the nuts in the legs) follow rules that work for
  TPU 95A.
- Payload capacity: neither the strength of the PETG plate nor the motors' thrust was calculated. The figure in
  section 3 is an estimate from typical data.
- Aerodynamics is geometry and momentum theory, no CFD and no wind tunnel. It compares variants well; the absolute
  numbers are approximate.
- The SG90 servo and the Zero-size boards are modelled from typical drawings: measure yours.
- The FEA models one arm rigidly clamped in the base; the real clamp is softer, so the frequency will be a little lower.
- The legs are checked only for height and position; nobody has modelled a hard landing with a load on them.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Orb-7inch.FCStd (FreeCAD), orb_frame.step/.stl, orb_complete.step/.stl
  analysis/       analysis.json and the stress plots of the arm
  renders/        overview images (belly and stance included), parts/, installed/
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
