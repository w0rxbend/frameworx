# Raptor 7"

**A brutal, acid-green 7-inch that carries a Raspberry Pi and points a camera straight down at whatever it is hunting.**

![Raptor 7", assembled](exports/renders/hero.png)

Raptor is the fourth frame of the collection, chronologically, and the first one that is not a racer: **a 7-inch
computer-vision carrier**. One floor from nose to tail with three bays on it, a bay of its own for a Raspberry Pi or a
Radxa, and a turret under the nose where a servo tilts a second camera from the horizon to looking **straight down**.
It runs on the [Stinger engine](../stinger/) with its own dimensions.

> [!IMPORTANT]
> **Status: a CAD model.** The geometry is checked automatically (68 frame checks, 52 on the dressed quad and 51
> tests), and the arms, the nose and the tail are calculated with finite elements on the roots they really have. The
> frame has not been cut, printed or flown. The strength figures are comparisons, not datasheet values (see [What is
> verified and what is not](#what-is-verified-and-what-is-not)).

Every render (each part on its own, each part in its place) is in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

## At a glance

| | |
|---|---|
| Layout | wide-X, 328 mm wheelbase, 7" props (177.8 mm) |
| Body | one floor plate, 74 x 267 mm, from square jaws to a blunt arrow tail; three bays in a row on it |
| Bay height | **35 mm** nose and tail, 23 mm over the stack |
| Frame height | **39.5 mm**, floor to top plate (it was 48.5) |
| Arms | **10 mm**, 17 mm wide where they leave the plates, 9.8 mm at the motor; two bolts each |
| What holds them | a 2.5 mm floor and a 2 mm clamp plate, 10 mm apart, over a core that stays on the stack bolts |
| Standoffs | **12**: 8 of M3x35 on the floor, 4 of M3x23 on the clamp plate |
| Carbon | 5 distinct parts, **265 g** (265.1; it was 318), plus 15 g of standoffs |
| Lowest arm mode | **185 Hz** on its supported root; a hover turns the props at 137 to 161 Hz |
| Whole frame, loaded | one mode at **81 Hz** (the tail), the next at **180 Hz**; nothing between |
| Prints | 20 kinds of parts: TPU about 123 g, PETG (the turret) about 16 g |
| Turret | one axis, **+15 to -90 degrees**, direct drive from a 9 g servo, behind a TPU chin bar |
| Companion computer | 85 x 56 mm boards (Raspberry Pi 3/4/5, Radxa ROCK 3C/4C+/5C) or a Zero-size board (65 x 30 mm) |
| Checks | 68/68 frame checks, 52/52 on the dressed quad (joints, screws, modes, crash line, power parts, room for the gear), every accessory passes its own, no clashes |

## 1. What was asked for, and what came out

| Requirement | Answer |
|---|---|
| Rounded | the jaws have R12 corners, the top plate is waisted, the legs flow into the body, and the carbon has no sharp corner anywhere (the smallest radius is 1 mm) |
| Lots of room for the FC and a Radxa / Raspberry Pi | a rear bay 35 mm high and 66 mm wide just for the computer, the stack separately in the centre. 12.1 mm stays free above the board for a fan or a HAT |
| Lots of room for the camera and a servo | the computer-vision camera hangs **under the nose** instead of being squeezed into the body: there nothing stops it from moving or from seeing |
| Tilt the camera down | a turret: from +15 degrees above the horizon to -90. It hangs low enough for a 76 degree view to miss the frame all the way down |
| 7 inches | a 328 mm wheelbase, 74 mm between blade tips across and 32 mm along |
| Elegant, aggressive lines | panels with raked "horns" at the front and "fins" at the rear, an arrow tail, a head and a neck in plan, four slim limbs that end in claws |
| Graffiti | "paint drips": slots running down from the top edge of the panels (they are the vents too); the tag **RAPTOR** sunk into the rear panels; a crown in the top plate and a spiked crown on the tail for the antennas; an acid-green accent |
| Brutal, monstrous, solid | 10 mm arms, four 45 mm talon legs, motor pads with four claws, feathers cut down the back |

From the four photo references:

1. **An H frame with a faceted body and side rails** -> under the computer the floor is two rails.
2. **A racing frame with arrow-shaped arms and triangular cut-outs** -> the clamp plate's four arrow-shaped legs, the
   arrow tail.
3. **A frame with angular TPU panels and a GoPro mount** -> raked panels with slots, a stock action-camera mount on top.
4. **A frame with tall side walls** -> a tall (35 mm) body, closed by panels on both sides.

## 2. Layout

![From above](exports/renders/complete_top.png)

The origin is the centre of the stack. +Y is the nose.

| Bay | Where (Y, mm) | What goes in it |
|---|---|---|
| Nose | +31 to +118 | a 19 or 22 mm FPV camera between the front standoffs; an analog VTX, 20 x 20 or 30.5 x 30.5; a 12.5 x 30 mm capacitor across the floor between the VTX and the ESC; a window in the floor for the camera ribbon and the servo lead |
| Centre | -25 to +25 | the 30.5 x 30.5 stack (SpeedyBee F405 + 4-in-1 ESC). Open at the sides: the motor wires come in here, and the flight controller's USB is reached here |
| Rear | -129 to -41 | the computer on a TPU tray. USB and Ethernet towards the tail, the SD card towards the stack |
| Top | -70 to +70 | a battery up to 46 x 140 mm (a 6S 3000-4000 mAh LiPo; the 46 mm box has no room for a 6S2P pack of 21700 cells), an action camera ahead of it; behind it the crown: a GPS on a 40 mm mast, the XT60 socket, the antennas |
| Under the nose | +79 to +118 | the turret with its servo and camera |
| Round the nose | to +127 | the chin bar |

Heights (Z = 0 is the underside of the floor):

| Level | Z, mm |
|---|---|
| Talons on the ground | -45 |
| Lowest point of the turret (at 59 degrees down) | -39.4 |
| Turret tilt axis | -22.5 |
| Floor / arms and core / clamp plate | 0 to 2.5 / 2.5 to 12.5 / 12.5 to 14.5 |
| Bays, nose and tail / over the stack | 2.5 to 37.5 / 14.5 to 37.5 |
| Blades (band, flex included) | 28 to 44 |
| Top plate | 37.5 to 39.5 |

Worth knowing about the computer:

- The board stands on four TPU posts, 5 mm above the floor, which is open under it for air.
- The battery lead runs over it to the tail, under the top plate. That is why the bays keep their 35 mm.
- **Power it through the GPIO** (5 V from a BEC). The USB-C and HDMI on a Raspberry Pi face left and are covered by the
  left rear panel; the panel comes off without tools: 12 mm straight out, then up. The front ones go 16 mm out. Turn
  the blades away first.
- 100 x 72 mm boards (ROCK 5B, Orange Pi 5 Plus, Jetson carriers) **do not fit**: the floor is 66 mm wide and the panels
  stand about 62 mm apart.
- The arrow tail lies under the USB plugs and takes the hit that would otherwise land on them.

![Standing on its talons](exports/renders/stance.png)

## 3. The turret

![The turret](exports/renders/turret.png)

Three rigid PETG parts (not TPU: a camera on a soft mount cannot be calibrated):

| Part | What it does |
|---|---|
| **Bracket** | bolts under the nose with three M3 bolts: two are the bolts that already hold the front standoffs, the third takes a nyloc on the floor. The left wall holds the servo, the right cheek the pivot |
| **Cradle** | holds a 25 x 24 mm camera board on four M2 posts. Its left wall slides onto the servo horn, its right wall onto an M3 screw in the cheek |
| **Spacer** | a C-shaped washer on the pivot screw. It takes up the 2 mm of play needed to slide the cradle onto the horn, so it goes on last |

**In a nose-in crash the camera comes last.** A TPU `chin_bar` wraps the nose of the floor: it stands 8.7 mm ahead of
the vision camera's lens at the worst tilt, leans on the edge of the carbon, and stays out of the picture. Above, the
top plate's fork reaches ahead of the FPV camera. Its tips are in the picture of a wide lens: at 30 degrees of tilt they
stand 46.3 degrees off the FPV camera's axis (the props 53.9), so a camera that sees more than about 93 degrees across
has them in view.

What the code checks (`raptor check`):

- The cradle with its camera travels **the whole way from +15 to -90 degrees without touching anything**; the smallest
  gap to the bracket is 2.2 mm.
- In a 76 degree (diagonal) field of view there is **no part of the quad** at 0, -45 and -90 degrees: no talons, no
  arms, no motors.
- The turret is always at least 5.6 mm above the ground the talons stand on; it hangs lowest at 59
  degrees down, on the way to looking straight down.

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
- The loaded nose rings at 181 Hz by the study in section 4, 12 % above the props' hover band. **A 100 g action camera on
  the top mount pulls it down to 167 Hz**, 4 % above the band and inside the 10 % the checks keep free: for measurement
  work, fly without one.

## 4. Calculation: the arms and what holds them

### What was wrong

The frame before this one carried 318.3 g of carbon and 19.5 g of standoffs. Its page said that the first mode of an arm
was at 310 Hz. That figure belongs to an arm in a rigid vice. The frame is not one: the plates between the four arms
bend and twist, and a study of a quarter of the whole frame puts the old arms at **96 Hz**, well under the props' speed
in a hover. This is where its grams were and what they did:

| Part | Then, g | Now, g | What it carries |
|---|---|---|---|
| Arms, 4 | 145.9 (8 mm) | 121.6 (10 mm) | the motors. Bent between the two plates, which sat too close together |
| Floor | 44.6 (2 mm) | 69.2 (2.5 mm) | the bottom half of every arm's root, the turret, the computer. Now 2.5 mm, the only long plate below |
| Deck, now the clamp plate | 45.5 (1.5 mm) | 26.4 (2 mm) | the top half of the roots. It carried nothing in the nose and the tail, so it ends there |
| Top plate | 45.2 (2 mm) | 36.7 (2 mm) | the battery, the fork, the upper half of a stiff nose |
| Side braces, 2 | 13.9 | none | fore-and-aft load only; a thicker outer bolt set further out takes it |
| Nose and tail inserts, 4 pucks | 23.2 | none | filled the gap between two skins; with one floor there is no gap |
| Core round the stack bolts | none | 11.2 (10 mm) | the stack bolts' clamp load, so that an arm swap leaves the stack alone |
| **Carbon** | **318.3** | **265.1** | |
| Standoffs | 19.5 (14) | 14.8 (12) | two pairs held only panels, one pair the front talons; the ones in the nose now tie the floor to the top plate |

The height went the same way. The bays used to stand on a sandwich 11.5 mm thick; now they stand on the floor. They are
as high as before, and the frame is 9 mm lower.

**The motor holes were wrong until December 2026.** Makers print "19 x 19", and that is the diameter of the screws'
circle written twice, not the side of a square. The older arm had its holes 13.4 mm from the motor's axis; they belong
9.5 mm from it, so no motor would have bolted on. **Do not cut an arm from an older download.** The motor pad was
drawn again round the right circle (14.5 mm in radius, it was 18.4), and one arm lost 1.1 g. The checks
put the motors of this class on it from their makers' drawings; nobody has held a real one against it yet. The story and
the list of motors are in [Stinger's README](../stinger/README.md#where-the-motor-screws-go).

The pad's four lobes now carry the whole foot of a 28xx motor, which reaches 13 mm. The bells of
these motors turn 16.5 to 17.6 mm from the axis and the guard round the lobes ends at 16.3: it takes a knock for the
carbon, not for the bell. On the wider pad it stood outside the bell.

### The method

It is the Armor Line's (see [Griffin](../griffin/README.md)), with one model more.
[`studies/arm_fea.py`](studies/arm_fea.py) solves the frame in 3D twice.

**A quarter of it, for the arms:** an arm, its share of every plate, core and standoff, the motor's mass standing above
the pad. The arms move together or one diagonal pair against the other; the layers slip between their bolts or hold
everywhere. [`analysis.py`](src/raptor/analysis.py) fits a spring at each arm's root to those eight results.

**Half of it, for the nose and the tail:** the frame as it is, cut only down the middle, free in the air, with everything
on board where it sits: the turret, the talons, the electronics, the prints, and a 480 or 620 g pack spread over the top
plate. The quarter will not do here. Its mirrors hold the middle still and keep the top plate from sliding over the
floor, and that flattered the nose: an earlier version of this page gave it 191 Hz where the loaded half frame has 154.

`raptor check` compares both with the hover band, 137 to 161 Hz for 1406 to 1546 g all up. A test holds the study, the
springs and today's plates together, another looks at every mode of the loaded half frame.

| Same method, loads and mesh (5 mm), layers slipping | Before | Now |
|---|---|---|
| Lowest arm mode, one diagonal against the other | 96.1 Hz | **186.2 Hz** |
| Lowest arm mode, all four together | 120.8 Hz | **192.0 Hz** |
| Stiffness at the motor, up, one diagonal against the other | 36.0 N/mm | **126.3 N/mm** |
| An arm's twist | 232.8 Hz | 241.4 Hz |
| Stiffness at the motor, sideways | 883 N/mm | 296 N/mm |

On the finer 4 mm mesh the lowest arm mode is 184.9 Hz, 15 % above the top of the hover band; 10 % is the least the
check allows.

| The whole frame with everything on board and a 620 g pack | Before (5 mm mesh) | Now (4 mm) |
|---|---|---|
| The tail with the computer, the crown and the plug | 135 Hz | **81 Hz** |
| The arms, both sides alike | 141 Hz | none of their own below the nose |
| The arms and the tail, the two sides against each other | 96 Hz | **180.3 Hz** |
| The nose with the turret | 177 Hz | **180.6 Hz** |
| Modes less than 10 % from the hover band, or in it | 2 | **none** |

With the lighter pack the tail is at 81.1 Hz and the next mode at 182.4 Hz. Two things got worse, and that is the price
of the grams. Sideways the arms are less than a third as stiff without the braces (with all arms together the
fourth mode, which goes by its stiffness is the first sideways one, is 302 Hz). And the computer's bay is far softer: its
mode went from the foot of the hover band to 41 % below it. The props pass through it on the way up to a hover, and it is
no place for a camera that has to hold still.

**The margin is thin:** the lowest of these modes is 4 Hz above the line the check draws. The model leaves out what
stiffens (the pack itself, the panels) and what softens (the height of the pack and the GPS over the plates, play in the
holes).

What bought the stiffness, from variants of this frame run through the same study at 5 mm:

- **10 mm arms.** Not for the arms' own sake, they are slimmer than before: the two plates lie further apart.
- **The weave along the arms.** Cut the floor, the clamp plate and the core from sheets turned by **45 degrees**. With
  the floor at 0 degrees an early version of this frame lost 25 Hz.
- **No hole in the middle of the plates.** On an earlier version a 22 mm window in the clamp plate cost 18 Hz and saved
  2 g.
- **Three pairs of standoffs in the nose.** They make a box of the floor and the top plate. The third pair, half-way
  between the stack's and the neck's, took the loaded nose from 154 to 167 Hz for 3 g.
- **A nose 7 mm shorter**, and no windows in the top plate where it carries the rear half of the pack: without them that
  stretch went from 180 to 194 Hz.

### What breaks an arm

By hand, with the outer bolt an M4 and both arm bolts of class 10.9, bearing strength 300 MPa, bolt heads free to tilt:

| Load at the motor | Before | Now |
|---|---|---|
| Up, until the plates at the stack bolts are used up | 230 N | **408 N** |
| Sideways, until the first thing gives | 986 N, the arm beside its slot; braces not counted | **2030 N**, the outer bolt's joint |

The upward figure counts on the holes giving a little: by the study's forces the outer bolt's holes start to give at
**366 N**, and the joint carries more after that. A brace shared a side load between two arms, so with them the old
frame could take at most twice its figure, 1972 N: about what one arm now takes alone.

Sideways the arm works hardest where nobody sees it. Between its two bolts it carries one and a half times what the motor
feels, and it does so past its own lightening holes. A long slot there leaves two thin rails that bend: that is what
broke the old arm first, and a draft of this one at about 1000 N, unnoticed because only the bolts were counted. Now
there are three round holes with walls between them, and the sum counts them:

| The arm itself, sideways at the motor | By hand | By finite elements in the plane |
|---|---|---|
| its rails beside a hole, at 600 MPa | 2383 N | 2514 N |
| the walls between two holes, at 90 MPa of shear | 2100 N | 2098 N |
| at the outer bolt, at 600 MPa | 3764 N | |

The walls' two figures are not independent: how far the shear peaks above its mean, 1.3 times, is read from the finite
elements.

Outside the plates the bare arm is far from its limit: 2127 N up and 3763 N sideways at 600 MPa in the engine's own
finite elements, which hold it rigidly at the edge of the plates.

![Stress under a vertical load](exports/analysis/stress_vertical.png)

How to read all this:

- 60 GPa, 600 MPa in bending, 300 MPa in bearing and 90 MPa in shear are assumed for a woven 0/90 plate, not measured on
  one. **A tap test on a built frame decides**: hang the frame without its pack, tap a motor and the nose, record it. The
  study expects 84 Hz from the tail, 186 Hz from the arms and 195 Hz from the nose.
- Only the hover is kept clear. In a fast cruise the props pass through the arms' modes, as on any
  7-inch frame: turn on the flight controller's RPM filter.
- 265 g is 17 % less than before. Taking more off is possible, but not at this frequency: on an earlier version each
  gram out of the arms and their roots cost between 0.4 and 1.3 Hz, and the margin is 4 Hz.

## 5. What to order

### Carbon

| Part | Thickness | Qty | Weave | File |
|---|---|---|---|---|
| Floor | 2.5 mm | 1 | **45 degrees** | `cnc/plate_bottom_2.5mm.dxf` |
| Clamp plate | 2 mm | 1 | **45 degrees** | `cnc/plate_mid_2mm.dxf` |
| Top plate | 2 mm | 1 | 0 degrees | `cnc/plate_top_2mm.dxf` |
| Arm | 10 mm | 4 | 0 degrees, along the arm | `cnc/arm_10mm_x4.dxf` |
| Core | 10 mm | 1 | **45 degrees** | `cnc/core_10mm.dxf` |

Three sheet thicknesses: 2, 2.5 and 10 mm. **Tell the shop about the weave**: it is not in the DXF. The angle is
measured from the X axis of the file, and the manifest repeats it. Cut the arms and the core from the same sheet: the
core has to be as thick as the arms. Every outline is arcs and lines only, the narrowest carbon web is 2.1 mm, the
smallest radius 1 mm (a 2 mm router bit).

### Hardware

For the quad with every part of the assembly fitted. The code works the lengths out from the joints it checks.

| What | Qty | Where |
|---|---|---|
| M3 x 35 mm round standoff, OD 5 | 8 | front, rear, neck, shoulder |
| M3 x 23 mm round standoff, OD 5 | 4 | stack front, stack rear |
| M3 x 35 button head + M3 nut | 4 | stack bolts: through floor, core and clamp plate, 14.5 mm, then the stack |
| M3 x 22 button head, class 10.9 | 4 | inner arm bolts, from below into the stack standoffs |
| M3 x 12 button head + nyloc | 2 | front talons and the chin bar, from below, nut on the floor, before the turret's servo goes in |
| M3 x 10 button head | 10 | front standoffs, from below through the turret bracket, before the servo goes in; tail standoffs, from below through the rear talons; tail part and top plate into the rear standoffs; action-camera mount, front, into the standoffs; action-camera mount, rear, into the standoffs |
| M3 x 10 button head + nyloc | 3 | turret bracket, nut on the floor; companion-computer tray, nut under the floor |
| M3 x 8 button head | 10 | top plate into the standoffs; neck and shoulder standoffs, from below |
| M3 x 14 | 16 | motors, four on a 19 mm circle: check your motor's thread depth |
| M4 x 22 button head, class 10.9 + nyloc | 4 | outer arm bolts, from below, nut on the clamp plate |
| M2 x 5 pan head | 2 | camera, through the cheeks of its mount |
| 2.5 mm zip tie | 2 | the capacitor; round the XT60 socket |
| M3x10 | 1 | turret pivot |
| M2.5x6 self-tapping | 4 | computer board |
| M2x5 self-tapping | 4 | camera board |

**Changing an arm.** Any of the four: undo its two bolts from below and slide it out. That is all. The stack bolts clamp
the core, not the arms, so they stay tight and the stack is not touched; the side panels stay on. (`raptor check` words
this row as the engine does, "and the stack bolts slackened"; here no arm reaches them.)

### What it is sized for

2806.5 / 2807 motors (four M3 on a 19 mm circle), 7" props, a 30.5 x 30.5 stack, a battery up to 46 x 140 x 46 mm. The all-up
weight is taken as **1406 g** with a 6S 3000 mAh pack and **1546 g** with 4000 mAh: the frame and the prints as
modelled, solid, the rest assumed ([`analysis.py`](src/raptor/analysis.py) lists it). Nothing has been weighed.

## 6. Printing

| Part | Material | Qty | Mass each, g | Size on the bed, mm |
|---|---|---|---|---|
| `panel_front_right`: side panel, front right | TPU 95A | 1 | 6.1 | 21 x 102 x 35 |
| `panel_front_left`: side panel, front left | TPU 95A | 1 | 6.1 | 21 x 102 x 35 |
| `panel_rear_right`: side panel, rear right | TPU 95A | 1 | 8.8 | 8 x 134 x 35 |
| `panel_rear_left`: side panel, rear left | TPU 95A | 1 | 8.8 | 8 x 134 x 35 |
| `turret_bracket`: turret bracket | PETG | 1 | 10.6 | 57 x 38 x 29 |
| `turret_cradle`: turret camera cradle | PETG | 1 | 5.5 | 34 x 27 x 18 |
| `turret_spacer`: turret pivot spacer | PETG | 1 | 0.1 | 7 x 9 x 2 |
| `talon_front`: talon (front leg) | TPU 95A | 2 | 5.4 | 28 x 51 x 12 |
| `talon_rear`: talon (rear leg) | TPU 95A | 2 | 5.4 | 26 x 51 x 12 |
| `chin_bar`: chin bar | TPU 95A | 1 | 6.4 | 80 x 32 x 8 |
| `sbc_tray`: companion-computer tray, 58 x 49 mm boards | TPU 95A | 1 | 4.4 | 56 x 67 x 5 |
| `sbc_tray_zero`: companion-computer tray, 58 x 23 mm boards *(variant)* | TPU 95A | 1 | 6.2 | 52 x 67 x 5 |
| `camera_mount_19`: camera mount, micro 19 mm | TPU 95A | 1 | 5.7 | 40 x 18 x 27 |
| `camera_mount_22`: camera mount, mini 22 mm *(variant)* | TPU 95A | 1 | 5.1 | 40 x 18 x 27 |
| `cap_saddle`: capacitor saddle (12.5 x 30 mm can) | TPU 95A | 1 | 2.2 | 34 x 17 x 7 |
| `crown`: crown (GPS mast, XT60 socket and antenna holder) | TPU 95A | 1 | 19.0 | 66 x 45 x 40 |
| `arm_guard`: arm guard | TPU 95A | 4 | 2.6 | 33 x 33 x 13 |
| `battery_pad`: battery pad | TPU 95A | 1 | 10.0 | 46 x 140 x 3 |
| `wire_clip`: motor-wire clip | TPU 95A | 4 | 0.7 | 22 x 22 x 6 |
| `gopro_mount`: action-camera mount (GoPro prongs) | TPU 95A | 1 | 11.0 | 53 x 37 x 23 |

TPU 95A, 0.4 mm nozzle; the turret is PETG or ASA, 4 perimeters. Every part rests on the bed on a flat face and prints
without supports, and the code checks that too (the overhang area is measured on the mesh). The talons are springs:
4 perimeters and 40 % infill or more.

The tag on the rear panels is six condensed block letters (6.8 mm wide, 2.4 mm stroke, 15 mm tall), sunk 0.6 mm into a
1.8 mm skin.

> [!CAUTION]
> Props off on the bench. Respect 6S LiPos, and check your local rules (and other people's privacy) before you fly a
> camera platform over anything that is not yours.

## 7. Code

The frame runs on the [Stinger engine](../stinger/) with its own dimensions
([`src/raptor/sizing.py`](src/raptor/sizing.py)), carbon profiles ([`profiles.py`](src/raptor/profiles.py)), payload
([`payload.py`](src/raptor/payload.py): the computer, the servo, the camera), M4 arm bolts
([`bolts.py`](src/raptor/bolts.py)) and printed parts
([`accessories/`](src/raptor/accessories/)).

```sh
cd frames/raptor
uv sync
uv run raptor check                      # every geometric check
uv run raptor analyse                    # the bare arm, then the arms on their real roots (needs libGLU: apt install libglu1-mesa)
FREECAD_CMD=/path/to/FreeCAD uv run raptor export   # exports/: DXF, STEP, STL, 3MF, FreeCAD
xvfb-run -a uv run raptor render         # renders and the gallery
uv run pytest -q
```

The study of the roots takes about a quarter of an hour and brings its own solvers; the command is at the top of
[`studies/arm_fea.py`](studies/arm_fea.py). Run it after any change to the carbon, then copy the springs and
modes it prints into `analysis.py`: a test fails until you do.

`uv run raptor all` runs the export and then the render in one go. To change the camera board, the turret travel or the
talon height, edit the constants at the top of [`payload.py`](src/raptor/payload.py) and
[`accessories/talon.py`](src/raptor/accessories/talon.py); afterwards `raptor check` tells you whether everything
still clears.

## What is verified and what is not

**Verified by code:** every part is one solid; the parts intersect neither each other nor the electronics, the capacitor
and the servo included, and the capacitor lies 1.15 mm off the nearest cut edge and lifts straight out; every bolt
passes through all of its layers; the standoffs stand on carbon; the body and every printed part stay 2.5 mm outside
the prop discs; both FPV cameras clear their whole tilt range; the turret clears its whole travel; carbon webs are at
least 2 mm; prints need no supports and have no walls under 0.9 mm.

With the kit and its screws in place: each joint has its thread, its length and a path for the driver; no plastic is in
the clamp of an arm bolt; no two screws share a place; each of the four arms slides out; each of the four side panels
comes off sideways past the talons, the clamp plate and every screw; a 24 x 22 x 15 mm box round the
battery's plug is clear, with 4.2 mm more to the crown; the FPV lens stays 5.6 mm (19 mm camera) or 3.1 mm (22 mm)
behind the line from the floor to the fork, 3 mm being the least allowed; the chin bar meets a wall before the vision
camera; the GPS looks over the pack, which hides 8 degrees of sky (15 allowed). No mode of the loaded
frame lies in the hover band or within 10 % of it, and an arm and its joint take 400 N up and 2000 N sideways, all by
the sums and the study of section 4.

These screws are **not** in the model, only in the parts list: the turret's servo screws and its M3 x 10 pivot, the four
M2 x 5 of the vision camera's board, the four M2.5 x 6 of the computer, the VTX's screws, the action camera's thumbscrew
and the SMA nut.

**Checks that changed:**

| Check | Before | Now | Why |
|---|---|---|---|
| bridges in the crown | 23 mm2 allowed | 24 mm2 allowed (23 measured) | the exit of the GPS lead at the foot of the hollow mast; short, but print one before you rely on it |
| the crown's "GPS pocket" | a line of text that could not fail | the drawn module fits the pocket and at least 20 % of its underside is carried | the old row measured nothing |
| the crown "sits behind the battery" | its front edge against the pack | the pack may slide 5 mm aft and still clears it; it hides at most 15 degrees of sky; the mast does not sway | the old tray passed while it lay in the pack's shadow |
| the first arm mode | above 330 Hz in a beam with a rigid root | the lowest of eight modes on the root the study finds, 10 % above the hover band | the old figure described an arm in a vice, not in this frame |
| the arm's joint | the bare arm's strength only | 400 N up and 2000 N sideways at the motor, by the bolts, the plates and the arm between its bolts | the joint gives way long before the arm outside it |
| nose and tail | not looked at | every mode of the loaded half frame at least 10 % from the hover band | one floor instead of a sandwich |
| room for the gear | the stack, the VTX, the FPV camera and the battery against the bare carbon | every piece of gear against every plate, print and screw; the capacitor 1 mm off the carbon, and out through the top | in a draft the clamp plate cut into the capacitor, and no check saw it |
| the side panels | not moved | each one is taken off the way its note says | in the same draft the rear talons' lips held them |
| number of frame checks | 85 | 68, plus eighteen new rows on the dressed quad | no rule was dropped: there are fewer plates, standoffs and bolts to apply them to |
| carbon | under 320 g | under 270 g | 15 % less than the frame before is 270.6 g |
| the capacitor's zip-tie holes | looked for in the middle plate | looked for in the floor | the capacitor lies on the floor now |
| the arm guard's lip | all round a round pad | over the tips of the pad's four lobes, 0.5 mm clear of the motor's foot and under its bell | the pad has lobes |
| room for a hand round the plug | only the battery was tested, and it passed with 638 mm3 of the crown in the box | every carbon and printed part and the battery | the tray moved 10 mm forward to clear it |

The tests move the crown and the capacitor back, shorten the mast, offer a module that does not fit, lift a talon's lip,
put the slot back into the arm, and expect each of these to fail. The rules that changed with the engine are in [Stinger's README](../stinger/README.md#checks-that-changed).

**Still open:**

- 265 g is lighter, not light: a 7-inch frame without a computer, a turret and landing legs weighs a good deal less. The
  weight now sits in the arms and their roots, and there it buys frequency.
- The nose has room above the hover band for the vision camera, not for an action camera on top (167 Hz with 100 g).
- The whole frame clears the 10 % line by 4 Hz, in a model whose constants are assumed. One tap test is worth more.
- The bays are still 35 mm high, for the computer's plugs and the battery lead over them.

**Not verified:**

- Torque, thread-lock and creep in the real joints: they are checked as geometry only. The talons' bolts still press on
  TPU: they hold no arm, but check them after the first flights.
- A thin pole can still pass between the fork's prongs, about 35 mm apart, or under the chin bar into the turret.
- The camera fork in a crash: one prong carries 181 N up or down and 1203 N sideways at its tip (281 and 2256 N before
  the top plate was slimmed; the check wants 50), a static bending estimate for the carbon alone. A crash is an impact,
  and that has not been calculated. TPU caps for the tips were dropped: they are wider than the carbon, fill more of the
  picture and need a fixing of their own.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on
  it.
- Nothing has been built. The TPU fits (the rings on the standoffs, the talons) follow rules that work for TPU 95A, but
  nobody has measured them on this frame.
- The SG90 servo, the Raspberry Pi and the camera are modelled from their typical drawings. **Servos of this class
  differ by half a millimetre between makers**: measure yours before you print the bracket.
- The hover band rests on an assumed thrust coefficient of 0.12 to 0.15 and on the assumed masses in `analysis.py`.
- The study's elastic constants, the way the layers hold together and the bearing strength are assumptions. It leaves
  out preload, friction, damping, the stiffness of the pack and of the prints, and how high the things on board stand over
  the plates; only the motors and props have their height.
- Whether an arm slides out with the core still clamped depends on the sheet: an arm thicker than the core stays
  pinched.
- 10 mm sheet and the 45 degree cut are ordinary, but not every shop stocks the one or expects the other: ask first.
- The talons (TPU, 45 mm) have no strength calculation at all, and their shanks are slotted now to save weight. Nobody has
  tested a hard landing on them.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Raptor-7inch.FCStd (FreeCAD), raptor_frame.step/.stl, raptor_complete.step/.stl
  analysis/       analysis.json (the bare arm, the arms on their real roots, the whole frame) and the stress plots of the bare arm
  renders/        overview images (turret and stance included), parts/, installed/
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
