# Orb 7"

**A low, round-bodied 7-inch cargo hauler that keeps its payload in the one spot no propeller blows on.**

![Orb 7", assembled](exports/renders/hero.png)

Orb is the fifth frame of the collection, chronologically, and the first one built to carry things: **a 7-inch cargo
quad**. A low dome of a body, the load slung under the belly in the only zone no rotor blows on, tall legs, a soft rim
all the way round, and holes for everything common, from a 30.5 mm stack to a Raspberry Pi Zero or a Radxa Zero. It
runs on the [Stinger engine](../stinger/) with its own dimensions.

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is checked automatically (67 frame checks, 44 on the dressed quad and 55
> tests), and the arms are calculated with finite elements on the roots they really have, with and without a load. The
> frame has not been cut, printed or flown. The strength figures are comparisons, not datasheet values (see [What is
> verified and what is not](#what-is-verified-and-what-is-not)).

Every render (each part on its own, each part in its place) is in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

## At a glance

| | |
|---|---|
| Layout | **a true X** (every arm at 45 degrees), 341 mm wheelbase, 7" props |
| Body | a 150 mm deck; the shell round it is a dome, 158 mm across at the rim, which bows out by 4 mm at the nose and the tail; 25 mm tall bays |
| Frame height | **45 mm**, belly to top plate (it was 48.5) |
| Cargo | a 96 mm plate under the belly: 21 M3 nuts clicked into a 15 mm grid, slots for two straps, a servo release |
| Legs | 4 x 60 mm: a load up to 90 x 90 x 45 mm lands on the legs, not on itself |
| Arms | **12 mm** thick, 14.2 mm wide where they leave the plates, 8 mm at the motor; two bolts each |
| What holds them | a 4 mm belly, cut as a cross, and the 2.5 mm deck, 12 mm apart |
| Standoffs | **10 identical** M3x25 |
| Carbon | 5 distinct parts, **250.5 g** (it was 302.2), plus 9.9 g of standoffs |
| Lowest mode | **212 Hz**, on the roots the arms really have; a hover turns the props at 138 to 184 Hz, from no load to 600 g |
| Prints | 15 kinds of parts: TPU about 136 g, PETG (cargo plate, two nut keepers) about 41 g |
| Companion computer | a Zero-size 65 x 30 mm board (Raspberry Pi Zero / Zero 2 W, Radxa Zero / Zero 3W / 3E) |
| Props over carbon | **3.7 %** of the working disc area |
| Checks | 67/67 frame checks, 44/44 on the dressed quad (joints, screws, modes, jobs, crash line, power parts), every accessory passes its own, no clashes |

## 1. What was asked for, and what came out

| Requirement | Answer |
|---|---|
| Round shapes | Every carbon outline is arcs and lines; the deck is a circle, the top plate a circle that runs out into a fork. The shell is a solid of revolution round the frame's axis |
| Like the sketch | A round base, X arms that run in under the circle, a camera cut-out at the front between two standoffs, "gills" over the side bays |
| Made for cargo | A true X: the load hangs exactly under the centre of thrust, and the frame is the same from every side. A plate with nuts, straps, a release, tall legs |
| Every accessory | A shell with a rim that takes knocks (4 quarters), legs (4), motor guards (4), a cargo plate, a release, a computer tray, a tail block for the battery plug, the GPS and the antennas, a camera mount (19 and 22 mm), a battery pad, wire clips |
| Lots of holes | Deck: VTX 20 x 20, 30.5 x 30.5 and 20 x 20 in each side bay, the computer tray. Top: strap slots, gills, ports. Plate: 21 nuts |
| Radxa and Raspberry Pi Zero SBCs | a separate full-width rear bay; the board lies across it on a soft TPU tray |
| Futuristic, in the spirit of Star Wars | a light-grey dome over a dark cross of arms, one orange marking colour, panel lines, "gills", a gate over each arm. Shape and details are Orb's own: a style, not a copy of any particular ship |
| Aerodynamics | section 2 |

## 2. Aerodynamics

For a cargo quad what matters is not the drag of the body but **what lies under the propellers**. Everything under a
disc brakes the flow that should have made thrust, and that costs energy every second.

| What | Number | How it was obtained |
|---|---|---|
| Share of the working disc area over carbon | **3.7 %** (it was 4.9) | area of the arm and the deck's finger under the propeller ring (without the 40 mm hub) / ring area, `orb/aero.py` |
| Zone no propeller blows on | a circle of **R 81.6 mm** | 170.5 mm (motor circle) - 88.9 mm (prop radius) |
| Gap between a blade tip and the rim, in plan | **2.6 mm** | the rim is also 16 mm below the blades; where they turn the dome has leant in |
| Area seen from the nose | **90 cm2**, or **131 cm2** with the largest load | arms' roots + shell + top plate + battery, and a 90 x 45 mm box; not the legs, the motors, the free arms and the perch. From the side it is more: there the pack shows its length |
| Drag of those at 15 m/s | **1.0 N**, or **1.4 N** with the load | Cd about 0.8 (a bluff body), an estimate |

What follows from that in the design:

- **The load stays inside R 82 mm.** A 90 x 90 mm box, the 96 mm plate, the release: all inside. The load is not in
  the downwash and does not eat thrust.
- **Legs only under the arms.** An arm already shadows that strip of the disc, so a leg adds almost nothing.
- **Motor wires run along the arm**, clipped to it, and enter the body through a gate in the rim.
- **A dome, not a drum.** Honestly, at cargo speeds the body drag is small (1.0 N at 15 m/s, 1.4 N with the load,
  against 3.5 to 5.0 N of thrust from one motor in a hover), so the shape is more about stiffness, weight and printing
  without supports than about speed.

Hover power (momentum theory, propeller figure of merit 0.6, motor and ESC efficiency 0.8):

| All-up mass | Ideal | Expected electrical | Hover on 6S 3300 mAh (80 % of capacity) |
|---|---|---|---|
| 1.5 kg | 114 W | 238 W | about 15 min |
| 2.0 kg | 176 W | 367 W | about 10 min |
| 2.5 kg | 246 W | 513 W | about 7 min |

With its electronics and a 520 g pack the quad weighs **1432 g** (the frame, the prints and the screws as modelled,
498 g together; motors, props, electronics and pack assumed, `orb/analysis.py` lists them). So the rows are close to:
no load, +500 g and +1 kg. This is a comparative estimate, not a promise: the real number depends on the prop, the motor
and the wind. `uv run python -m orb.aero` prints these figures.

## 3. Cargo

![From below](exports/renders/belly.png)

**The plate** (PETG, 96 x 4 mm) goes on from below, on **four bolts of its own**. They hold nothing else: the plate comes
off without touching an arm, and an arm comes out without touching the plate. Their nylocs sit in the four feet of a printed
keeper that fills the gap between the belly and the deck: each has carbon under it and a roof over it, so it can neither
lift, turn nor fall out, and one key from below is enough, also with the frame on its back. The 21 nuts of the grid click
into the plate from above, each under three small tabs. The belly is a cross and does not cover them all, so the plate
holds them without it.

- **A 15 mm grid** for brackets, boxes, holders.
- **A 30.5 mm square in the middle**: anything made for a stack mount fits there, a second camera, a lidar, an LED
  module.
- **Four slots** for two crossed straps, for soft loads.

**The release** (a separate variant, not shown in the assembly) is two jaws on a 3 mm steel pin. The load's ring hangs
between the jaws on the pin, and a 9 g servo pulls the pin out. The jaws carry the load and the servo only moves the
pin, so a small one is enough. The servo's travel (±35 degrees) pulls the pin 12.6 mm; letting go takes 8.0 mm.

**The legs** are 60 mm, TPU, 11.5 g each. Each hangs on one bolt, the outer one of its arm, and a peg in the belly keeps
it from turning. The bolt clamps through an aluminium sleeve, and a wide washer above the nyloc carries the leg. A 90 x 90
x 45 mm box under the plate stays 9 mm above the ground.

**How much it can carry** has two halves, and only one of them is calculated:

- **What the arms allow: 600 g.** The more a quad weighs, the faster its props turn in a hover, and the closer they come to
  the lowest frequency of the frame. Up to 600 g of load a hover stays at least 10 % below it; the study puts the limit at
  about 789 g (section 5). A heavier load can still be flown, but it may hum.
- **What the plate, the motors and the battery allow is not calculated**: neither the strength of the PETG plate nor the
  motors' thrust is checked in this model. If you assume a typical 1.5 kg or so of maximum thrust per 2807 motor with a
  7" prop on 6S (check your motor's data sheet) and a 2:1 thrust margin, the all-up mass comes out at up to about 3 kg.
  Start with 300-500 g.

## 4. Layout

![From above](exports/renders/complete_top.png)

The origin is the centre of the stack; +Y is the nose.

| Bay | Where | What goes in it |
|---|---|---|
| Nose | between the two camera standoffs | a 19 or 22 mm FPV camera (15-45 degree tilt), a 20 x 20 VTX behind it |
| Side (2) | under the gills | 30.5 x 30.5 and 20 x 20 holes in each: a 30.5 VTX, the receiver, a BEC, sensors (GPS only on top: carbon blocks the signal) |
| Centre | the 30.5 x 30.5 stack | SpeedyBee F405 + 4-in-1 ESC |
| Rear | full width | a Zero-size computer on a TPU tray, 15 mm of free space above it |
| Side, front right | beside the VTX | a 12.5 x 30 mm capacitor in its saddle, 7 mm from the ESC |
| Top | lengthwise | a 6S battery up to 46 x 132 mm |
| Tail | behind the battery | one block: the XT60 socket facing straight back, the GPS tray on a 25 mm riser over it, the VTX antenna beside the plug, two tubes for the receiver's antenna |
| Under the belly | the R 82 circle | the cargo |

Heights (Z = 0 is the underside of the belly):

| Level | Z, mm |
|---|---|
| Feet on the ground | -60 |
| Cargo plate | -6 to -2 |
| Belly / arms / deck | 0 to 4 / 4 to 16 / 16 to 18.5 |
| Bays | 18.5 to 43.5 |
| Blades (band, flex included) | 33 to 49 |
| Top plate | 43.5 to 45 |

![Standing on its legs](exports/renders/stance.png)

A bay of 25 mm is lower than a tilted 22 mm camera is high. Its tail dips into a window in the deck, and its lens rises
between the prongs of the top plate. Those prongs reach ahead of the lens, so a wall or a branch meets carbon first. Their
tips are in the picture of a wide lens: at 30 degrees of tilt they stand 45.0 degrees off the axis. The props come in
sooner, at 33.5 (they were at 38.1: the arms are shorter and the blades turn level with the lens now).

**The jobs**, each carried out on the solids by `orb check`:

| Job | What comes off |
|---|---|
| Changing an arm | two bolts: an M3 from below, an M4 from above, which also frees the leg. The cargo plate, the shell and the stack stay on, and no stack bolt is slackened. (`orb check` words one row as the engine does, "and the stack bolts slackened"; here no arm reaches them.) |
| Taking the cargo plate off | four M3 from below |
| Opening a quarter of the shell | no screw. First turn that arm's propeller so that no blade points at the body, best with one blade straight away from it: a blade within 35 degrees of the line from the motor to the body is in the way. Then press the two latches from below, pull the quarter out along the arm, lift it |

## 5. Calculation: the arms and what holds them

### What was wrong

The frame before this one carried 302.2 g of carbon and 19.5 g of standoffs, and its page gave its arm a first mode of
331 Hz. That figure belongs to an arm in a rigid vice. The frame is not one: the plates between the four arms bend, and a
study of a quarter of the whole frame puts the old arms at **92 Hz**. This is where its grams and its height were, and
what they did:

| Part | Then, g | Now, g | What it carries |
|---|---|---|---|
| Arms, 4 | 149.7 (8 mm) | 114.0 (12 mm) | the motors. Then each ran on to the middle, past the stack bolts, where the plates do the work; now it ends 30 mm short of them |
| Lower plate | 46.1 (2 mm) | 46.4 (4 mm) | half of every arm's root, and the cargo. It was a whole disc with four openings; now it is a cross and nothing else |
| Deck | 48.2 (1.5 mm) | 62.2 (2.5 mm) | the other half of the roots, and every board. The plate that works twice |
| Top plate | 50.3 (2 mm) | 22.8 (1.5 mm) | the battery and the fork. It was as wide as the body; now the shell leans in to meet it |
| Pucks | 8.0 (10) | 5.2 (4) | the stack bolts' clamp load. The other six filled the gap under standoffs that stood on both plates |
| **Carbon** | **302.2** | **250.5** | **17.1 % less** |
| Standoffs | 19.5 (14 x 35 mm) | 9.9 (10 x 25 mm) | the top plate. Eight stood round the rim and carried only the hull and the bumper |
| Printed parts, as fitted | 254 | 176 | hull and bumper were eight prints of 85 g; the shell is four of 9.7 g |

| Height, mm | Then | Now | What sets it |
|---|---|---|---|
| Lower plate, arms, deck | 11.5 | 18.5 | the arms ring on the distance between the two plates: the one place where height buys stiffness |
| Bay | 35 | 25 | the stack (18.3) and its nuts, and 15 mm over the computer for the battery lead |
| Top plate | 2 | 1.5 | the pack between ten standoffs |
| **Belly to top plate** | **48.5** | **45** | |

**The motor holes were wrong until December 2026.** Makers print "19 x 19", and that is the diameter of the screws'
circle written twice, not the side of a square. The older arm had its holes 13.4 mm from the motor's axis; they belong
9.5 mm from it, so no motor would have bolted on. **Do not cut an arm from an older download.** The motor pad was
drawn again round the right circle (14.5 mm in radius, it was 18.4), and one arm lost 1.5 g. The checks
put the motors of this class on it from their makers' drawings; nobody has held a real one against it yet. The story and
the list of motors are in [Stinger's README](../stinger/README.md#where-the-motor-screws-go).

The pad's four lobes now carry the whole foot of a 28xx motor, which reaches 13 mm. The bells of
these motors turn 16.5 to 17.6 mm from the axis and the guard round the lobes ends at 16.3: it takes a knock for the
carbon, not for the bell. On the wider pad it stood outside the bell.

### The method

It is the Armor Line's (see [Griffin](../griffin/README.md)), with one model more.
[`studies/arm_fea.py`](studies/arm_fea.py) solves the frame in 3D twice.

**A quarter of it, for the arms:** an arm, its share of every plate, puck and standoff, the motor's mass standing above the
pad. The arms move together or one diagonal pair against the other. How well the plates and the arm hold together is not
known, so each case is solved three times: with layers tied only round the bolts, within 4.5 mm, and free to slide and to
**part** everywhere else; with layers that slide but stay in touch; and with layers that hold everywhere.
[`analysis.py`](src/orb/analysis.py) fits a spring at each arm's root to those twelve results, and the check takes the
lowest.

**Half of it, for everything else:** the frame as it is, cut only down the middle, free in the air, with everything on board
where it sits: the electronics, the prints, a 520 g pack spread over the top plate, and no load, 300 g or 600 g under the
belly. It is solved with layers that part and with layers that slide; the check takes the first.

`orb check` compares both with the hover band: **138 to 184 Hz**, from 1432 g without a load to 2032 g with 600 g.
A test holds the study, the springs and today's plates together, another looks at every mode of the loaded half frame.

| Same method, loads and mesh (5 mm), layers free to part | Before | Now |
|---|---|---|
| Lowest arm mode, one diagonal against the other | 92.5 Hz | **219.5 Hz** |
| Lowest arm mode, all four together | 121.2 Hz | **228.7 Hz** |
| Stiffness at the motor, up, one diagonal against the other | 32.2 N/mm | **179.8 N/mm** |
| An arm's twist | 215.5 Hz | 227.2 Hz |
| Stiffness at the motor, sideways | 363 N/mm | 245 N/mm |

On the finer 4 mm mesh the lowest arm mode is 217.4 Hz; with layers that only slide it is 223.2 Hz, with layers that
hold everywhere 234.6 Hz. **Sideways the arms are a third softer than before**: they are slimmer, and they no longer
reach into the middle. That is the price of the grams.

| The whole frame with everything on board (5 mm mesh) | No load | 300 g | 600 g |
|---|---|---|---|
| Layers free to part, the two sides alike | 214.8 Hz (pack) | 214.3 Hz (pack) | 213.8 Hz (pack) |
| Layers free to part, the two sides against each other | 212.8 Hz (arms) | 212.3 Hz (arms) | 211.8 Hz (arms) |
| Layers that slide, the lower of the two | 220.0 Hz (arms) | 219.5 Hz (arms) | 219.1 Hz (arms) |

**The lowest of all is 212 Hz**, 15 % above the top of the hover band; 10 % is the least the check allows. The line
is reached at 789 g of load. Layers that never part would seem to allow 945 g; nothing here counts on that.

**How far round a bolt the layers hold is an assumption**, and it matters. A bolt's clamp spreads by about 30 degrees into
the plate under its head, which makes 3.9 to 5.8 mm for the four seats of an arm's bolts; the study uses 4.5. The lowest
arm mode of the quarter came out at 204.3 Hz with 3.5 mm, 213.5 Hz with 4.5 and 223.2 Hz with 6, before the motor pad
was made smaller (it is 219.5 Hz with 4.5 now). If a bolt holds no further than 3.5 mm and the whole frame loses the same
9 Hz, the load that keeps the tenth falls to about 600 g.

The model leaves out what stiffens (the pack itself, the shell) and what softens (the height of the pack over the plates,
play in the holes).

What bought the stiffness, from variants of this frame run through the same study at 5 mm (each figure belongs to an earlier
draft with layers that slide, so compare them with each other only):

- **Thick, slim arms.** From 10 mm arms 17 mm wide to 12 mm arms 14 mm wide: 168 to 192 Hz for 8 g more. Not for the arms'
  own sake: the two plates lie further apart. 14 mm arms would add another 19 Hz for 10 g, but few shops stock the sheet.
- **Arms that end early.** Cut 20 mm shorter at the root, the four arms lost 20 g and 3 Hz.
- **A thick cross instead of a disc.** At the same weight a 4 mm belly with a narrow waist beat a 3 mm one with a wide waist
  by 7 Hz.
- **A thicker deck.** From 2 to 2.5 mm: 207 to 218 Hz for 13 g.
- **Two standoffs beside the pack.** With eight, the pack bounced on the top plate at 166 Hz, in the middle of the hover
  band. The pair at the ESC's sides took that to 270 Hz, and then the top plate could be 1.5 mm.

### What breaks an arm

By hand, with the outer bolt an M4 and both arm bolts of class 10.9, bearing strength 300 MPa, bolt heads free to tilt:

| Load at the motor | Before | Now |
|---|---|---|
| Up, until the plates at the stack bolts are used up | 290 N | **547 N** |
| Sideways, until the first thing gives | 1164 N, the arm beside its slot | **2101 N**, the inner bolt's joint |

By the study's forces the outer bolt's holes start to give at 548 N upwards, about where the plates do.

Sideways the arm works hardest where nobody sees it: between its two bolts it carries 1.6 times what the motor feels, and it
does so past its own lightening holes. The old arm had a long slot there, which left two thin rails. Now there are two
round holes with a wall between them:

| The arm itself, sideways at the motor | By hand | By finite elements in the plane |
|---|---|---|
| its rails beside a hole, at 600 MPa | 2626 N | 2883 N |
| the wall between the two holes, at 90 MPa of shear | 2346 N | 2148 N |
| at the outer bolt, at 600 MPa | 3382 N | |

Outside the plates the bare arm is far from its limit: 2684 N up and 3408 N sideways at 600 MPa in the engine's own finite
elements, which hold it rigidly at the edge of the plates. The bare arm of the frame before took 1686 N up and 4108 N
sideways: it was wider. Sideways neither figure is reached, because the joint goes first.

![Stress under a vertical load](exports/analysis/stress_vertical.png)

How to read all this:

- 60 GPa, 600 MPa in bending, 300 MPa in bearing and 90 MPa in shear are assumed for a woven 0/90 plate, not measured on
  one. **A tap test on a built frame decides**: hang the quad, tap a motor, record it.
- Only the hover is kept clear. In a fast cruise the props pass through the arms' modes, as on any 7-inch frame: turn on
  the flight controller's RPM filter.
- 250.5 g is 17.1 % less than before. More is possible, but not at this frequency: in the drafts each gram out of the
  belly, the deck or the arms' width cost between 0.4 and 0.9 Hz.

## 6. What to order

### Carbon

| Part | Thickness | Qty | Weave | File |
|---|---|---|---|---|
| Belly | 4 mm | 1 | **45 degrees** | `cnc/plate_bottom_4mm.dxf` |
| Deck | 2.5 mm | 1 | **45 degrees** | `cnc/plate_mid_2.5mm.dxf` |
| Top plate | 1.5 mm | 1 | 0 degrees | `cnc/plate_top_1.5mm.dxf` |
| Arm | **12 mm** | 4 | 0 degrees, along the arm | `cnc/arm_12mm_x4.dxf` |
| Puck round a stack bolt | 12 mm | 4 | any | `cnc/puck_12mm_x4.dxf` (or four M3 x 12 mm spacers) |

Four sheet thicknesses: 1.5, 2.5, 4 and 12 mm. **Tell the shop about the weave**: it is not in the DXF. The angle is
measured from the X axis of the file, and the manifest repeats it. Cut the arms and the pucks from the same sheet. Every
outline is arcs and lines only, the narrowest carbon web is 2.10 mm, the smallest radius 1.6 mm.

### Hardware

For the quad with every part of the assembly fitted. The code works the lengths out from the joints it checks.

| What | Qty | Where |
|---|---|---|
| M3 x 25 mm round standoff, OD 5 | 10 | front, stack front, stack rear, rear, middle |
| M3 x 40 button head + M3 nut | 4 | stack bolts: through belly, puck and deck, 18.5 mm, then the stack |
| M3 x 25 button head, class 10.9 | 4 | inner arm bolts, from below into the stack standoffs |
| M3 x 14 button head + nyloc | 4 | cargo plate, from below, nut on the belly in its keeper |
| M3 x 10 button head | 2 | tail part and top plate into the rear standoffs |
| M3 x 10 button head + nyloc | 2 | companion-computer tray, nut under the deck |
| M3 x 8 button head | 6 | camera standoffs, from under the deck; rear standoffs, from under the deck; middle standoffs, from under the deck |
| M3 x 6 button head | 8 | top plate into the standoffs |
| M3 x 16 | 16 | motors, four on a 19 mm circle: check your motor's thread depth |
| M4 x 30 button head, class 10.9 + nyloc | 4 | outer arm bolts, from the deck down into the legs |
| M2 x 5 pan head | 2 | camera, through the cheeks of its mount |
| aluminium spacer, OD 7 / ID 4.3 x 2.4 mm | 4 | outer arm bolts, from the deck down into the legs |
| steel washer, 12 mm x 1 (DIN 9021 M4) | 4 | outer arm bolts, from the deck down into the legs |
| M3 nut | 21 | cargo plate |
| M2.5x6 self-tapping | 4 | computer board |

Sized for 2806.5 / 2807 motors (four M3 on a 19 mm circle), 7" props, a 30.5 mm stack, a 6S battery up to 46 x 132 x 46 mm.

## 7. Printing

| Part | Material | Qty | Mass each, g | Size on the bed, mm |
|---|---|---|---|---|
| `shell_a`: shell quarter A (front right, rear left) | TPU 95A | 2 | 9.7 | 79 x 83 x 29 |
| `shell_b`: shell quarter B (front left, rear right) | TPU 95A | 2 | 9.7 | 79 x 83 x 29 |
| `leg`: landing leg | TPU 95A | 4 | 11.5 | 44 x 63 x 15 |
| `cargo_plate`: cargo plate | PETG | 1 | 33.2 | 96 x 96 x 6 |
| `cargo_keeper`: cargo-nut keeper | PETG | 1 | 4.7 | 57 x 57 x 12 |
| `cargo_hook`: cargo release (servo hook) *(variant)* | PETG | 1 | 14.1 | 57 x 39 x 29 |
| `sbc_tray`: companion-computer tray (Zero size) | TPU 95A | 1 | 3.6 | 67 x 32 x 5 |
| `nut_keeper`: stack-nut keeper | PETG | 1 | 2.9 | 42 x 42 x 2 |
| `camera_mount_19`: camera mount, micro 19 mm | TPU 95A | 1 | 4.6 | 44 x 18 x 25 |
| `camera_mount_22`: camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 4.4 | 44 x 18 x 25 |
| `cap_saddle`: capacitor saddle (12.5 x 30 mm can) | TPU 95A | 1 | 2.2 | 17 x 34 x 7 |
| `perch`: perch (XT60 socket, GPS tray and antenna holder) | TPU 95A | 1 | 14.7 | 50 x 34 x 44 |
| `arm_guard`: arm guard | TPU 95A | 4 | 2.2 | 33 x 33 x 14 |
| `battery_pad`: battery pad | TPU 95A | 1 | 14.0 | 46 x 126 x 4 |
| `wire_clip`: motor-wire clip | TPU 95A | 4 | 0.6 | 22 x 22 x 6 |

TPU 95A, 0.4 mm nozzle. The cargo plate and the release are PETG or ASA, 4 perimeters, 40 % infill; the two nut keepers are
PETG, solid. Every part rests on the bed on a flat face and prints without supports: the code checks that. The quarters
of the shell print standing on their rim, with a brim: 45 degrees of lean is the most they have.

> [!CAUTION]
> Props off on the bench. A 7-inch with a load is a lot of energy: check the release before every flight, never fly
> loads over people, and follow your local rules on payloads and drops. Treat 6S LiPos with care.

## 8. Code

The frame runs on the [Stinger engine](../stinger/) with its own dimensions ([`src/orb/sizing.py`](src/orb/sizing.py)),
profiles ([`profiles.py`](src/orb/profiles.py)), arm bolts ([`bolts.py`](src/orb/bolts.py)), payload
([`payload.py`](src/orb/payload.py)), modes and joints ([`analysis.py`](src/orb/analysis.py)), jobs
([`fit.py`](src/orb/fit.py)), aerodynamic estimates ([`aero.py`](src/orb/aero.py)) and printed parts
([`accessories/`](src/orb/accessories/)).

```sh
cd frames/orb
uv sync
uv run orb check                      # every geometric check
uv run orb analyse                    # the bare arm, then the arms on their real roots (needs libGLU: apt install libglu1-mesa)
uv run python -m orb.aero             # the aerodynamic figures
FREECAD_CMD=/path/to/FreeCAD uv run orb export   # exports/: DXF, STEP, STL, 3MF, FreeCAD
xvfb-run -a uv run orb render         # renders and the gallery
uv run pytest -q
```

The study of the roots takes about a quarter of an hour and brings its own solvers; the command is at the top of
[`studies/arm_fea.py`](studies/arm_fea.py). Run it after any change to the carbon, then copy the springs and modes it prints
into `analysis.py`: a test fails until you do. `uv run orb all` runs the export and then the render in one go.

## What is verified and what is not

**Verified by code:** every part is one solid; nothing intersects; every bolt passes through all of its layers; the
standoffs stand on carbon; the body and the printed parts stay 2.5 mm outside the prop discs; no propeller is over the
body or the load; both FPV cameras clear their tilt range, the plates, the VTX and the pack; a 90 x 90 x 45 mm load clears
the legs; the release servo's travel pulls the pin; carbon webs are at least 2 mm; prints need no supports and have no
walls under 0.9 mm.

With the kit and its screws in place: each joint has its thread, its length and a path for the driver; no plastic is in the
clamp of an arm bolt; no two screws share a place; every piece of gear has its place to itself; each of the four arms, each
quarter of the shell and the cargo plate come off the way section 4 says; the FPV lens stays 6.8 mm (19 mm camera) or
4.3 mm (22 mm) behind the line from the rim to the fork, 3 mm being the least allowed; the battery plug, its lead and
the capacitor have their places; the pack hides 13 degrees of sky from the GPS (15 allowed). The plug lies flat behind the
perch, so the box kept clear for the fingers is 24 x 22 x 12 mm here, 3 mm shorter than on the other frames; 1.1 mm more
to the perch. No mode of the frame, loaded or not, lies in the hover band or within 10 % of it, and an arm and its joint take
400 N up and 2000 N sideways, all by the sums and the study of section 5.

These screws are **not** in the model, only in the parts list: the four M2.5 x 6 of the computer board, the servo's own on
the cargo release, the VTX's, and the SMA nut.

**Checks that changed:**

| Check | Before | Now | Why |
|---|---|---|---|
| the arm's first mode | 330 Hz in a beam with a rigid root (test) | the same test, and the lowest of twelve modes on the root the study finds, its layers free to part, and every mode of the loaded half frame, 10 % above the hover band | the old figure described an arm in a vice, not in this frame |
| the arm's joint | the bare arm's strength only, 1500 N up and 3500 N sideways (test) | the same two (the slimmer arm takes 3384 and 3819 N in the same beam), and 400 N up and 2000 N sideways by the bolts, the plates and the arm between its bolts | the joint gives way long before the arm outside it |
| a leg "stands under its arm" | not wider than the arm at its inner bolt | not wider than the finger of the plates above it, 15 mm | the arms are 14.2 mm now, and the finger is what shadows the leg |
| carbon | under 330 g | under 256.8 g | 15 % less than the frame before is 256.9 g |
| the cargo nuts | that there are at least 20 | the same, and that each of the 21, lifted by 1 to 2.6 mm, is stopped by the plate alone; that the keeper and the nylocs in it cannot move with the frame on its back | the belly leaves four of them uncovered |
| the shell | that it comes off with the blades left out | the same, and that it passes its own propeller with one blade turned outwards; no edge under 0.15 mm | the way out crosses the disc |
| blade band | Z 28 to 44 | Z 33 to 49 | the motors stand 6 mm higher; the band is 17 to 33 mm above their feet, and was 18 to 34 |
| the camera mount | clear of the camera | the camera also clears the plates, the VTX and the pack, with 0.3 mm all round | the bay is 10 mm lower |
| the jobs | an arm slides out | an arm, a quarter of the shell and the cargo plate come off with everything else in place | they are promises of this page |
| every piece of gear | against the bare carbon | against every plate, print, screw and each other | the bays are lower |
| the battery pad's "covers the battery footprint" | a line that could not fail | the straps go down beside the pack, not under it | the old row measured nothing. The pad now ends 5 mm short of the pack's front, behind the camera |
| bridges in the perch | 426 mm2 allowed (421 measured) | the same | the roof of the XT60's pocket; print one before you rely on it |
| number of frame checks | 80 | 67, and 44 rows on the dressed quad instead of 29 | no rule was dropped: there are fewer pucks and standoffs to apply them to |

The tests drop the top plate, take the latches' bite away, push the capacitor into the dome, put a slot into the arm and a
puck in its way, close the pad over a screw, cut the tabs off the cargo plate's pockets, lower the keeper's ring and turn a
blade towards the body, and expect each of these to fail.

**Still open:**

- 250.5 g is lighter, not light: a 7-inch frame without a cargo plate, legs and a round deck weighs a good deal less. The
  grams now sit in the arms and their roots, and there they buy frequency.
- The frame is only 3.5 mm lower. The bay went from 35 to 25 mm, and the arms' roots took 7 of those 10 back.
- The camera fork is weaker up and down than before: one prong carries 147 N at its tip (206 before; the check wants 50)
  and 1438 N sideways (1045), a static bending estimate for the carbon alone. That is the thinner top plate.
- The margin over the hover band is 15 % with 600 g, in a model whose constants are assumed, the radius round each
  bolt within which the layers hold above all (section 5). One tap test is worth more.

**Not verified:**

- Nothing has been built. The TPU fits (the groove on the deck's edge, the latches, the pegs, the nuts in the legs) follow
  rules that work for TPU 95A, but nobody has tried how hard a quarter of the shell is to pull off by accident.
- The tabs that hold the 21 cargo nuts stand 0.3 mm into their pockets. Whether that clicks or needs a pull with a screw
  depends on the printer: try one pocket first.
- 12 mm sheet and the 45 degree cut are ordinary, but not every shop stocks the one or expects the other: ask first.
- Torque, thread-lock and creep in the real joints: they are checked as geometry only. A thin pole can still pass between
  the fork's prongs, 33 mm apart. A crash is an impact, and that has not been calculated.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on it.
- Payload capacity: neither the strength of the PETG plate nor the motors' thrust was calculated.
- Aerodynamics is geometry and momentum theory, no CFD and no wind tunnel. It compares variants well; the absolute
  numbers are approximate.
- The SG90 servo and the Zero-size boards are modelled from typical drawings: measure yours.
- The hover band rests on an assumed thrust coefficient of 0.12 to 0.15 and on the assumed masses in `analysis.py`. The
  study's elastic constants, the 4.5 mm round each bolt within which the layers hold together, and the bearing strength
  are assumptions too.
- How much the GPS moves in flight on its riser. The stiffness is an estimate.
- The legs are checked only for height and position. They are 6 g lighter each and hang on one bolt instead of two; nobody
  has modelled a hard landing with a load on them.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Orb-7inch.FCStd (FreeCAD), orb_frame.step/.stl, orb_complete.step/.stl
  analysis/       analysis.json (the bare arm, the arms on their real roots, the whole frame) and the stress plots of the bare arm
  renders/        overview images (belly and stance included), parts/, installed/
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
