# Coral 5"

**A 5-inch frame that grew bones instead of plates: one PA-CF unibody, printed upside down, no supports,
not a gram of carbon.**

![Coral 5", assembled: graphite PA-CF bones, orange TPU feet, motors, props and battery](exports/renders/hero.png)

Coral is a printed 5" unibody in a "bone" style. Every arm is a T-beam: a flat flange on top, a thin web
under it and a round chord along the web's lower edge. The chord arches from the body out to the motor
and there dives down into a raked leg with a replaceable foot. The whole thing prints upside down on its flat top, **without
supports**. There is no carbon on it anywhere: PA-CF for the structure, TPU for the soft parts.

- Every check passes: frame **49/49**, small printed parts **5 × 7/7**, no clashes between them.
- An arm weighs **8.6 g**, and upward it is **16 times stiffer** than a flat 5 mm plank of the same
  outline (188.5 against 11.9 N/mm) and **2.5 times stronger** (403 against 160 N).
- The frame (unibody + belly plate) is **109.4 g** if printed solid (PA-CF, 1.2 g/cm³).
- The unibody is 195 × 195 × 31 mm: it fits a 220 × 220 bed too.

Coral is [Swan 3.5"](../swan/)'s all-printed sibling in the Specials: a size up, and a lot more organic.
The name fits the look. It reads grown, not drawn.

## At a glance

| | |
|---|---|
| Class | 5" fully printed unibody, part of the Specials |
| Props | 5.1" (129.5 mm), 27.5 mm between tips |
| Layout | true X, motors at ±78.5 / ±78.5 mm, **222.0 mm** diagonal |
| Motors | 2207 / 2306, four M3 on a 16 mm circle (makers write "16 x 16"); 5 mm motor pads |
| Stack | 30.5 M3 (FC 42 × 40, ESC 46 × 44.5), hung from brass heat-set inserts, on grommets |
| VTX | 20 × 20, on two pairs of bosses in the tail |
| Receiver | ELRS, on the belly plate; its antenna in a TPU tube out of the tail |
| Camera | 19 mm, 20-45° tilt, between the cheeks of the nose |
| Battery | 6S 1100-1300 mAh (35 × 75 × 35) on top, on a TPU mat, 20 mm strap |
| XT60 | in a pocket under the tail |
| SMA | vertical, through the deck's tail |
| Heights | deck Z = 0, keel −31, end of the shins −29.5, foot −36, ground −38.5 (with the TPU tip) |
| Props above the ground | 59.0 mm |
| Material | PA-CF (frame), TPU 95A (soft parts) |
| Frame mass | unibody 100.7 g + belly 8.7 g = **109.4 g** (printed solid) |
| TPU parts | ≈ 9.7 g in all (7.99 cm³ × 1.21 g/cm³) |
| Replaceable feet | ≈ 3.1 g the four (2.60 cm³ × 1.2 g/cm³), not in the frame mass |
| Checks | frame 49/49, small parts 5/5 (7/7 each), no clashes, 73 tests |

## The idea behind the style

Two kinds of frame were the starting point:

1. The usual printed X frame: flat arms, round motor pads, a box for a body, a round camera pod.
2. The "generative" white unibodies: arms that branch like bones, with smooth blends and oval windows,
   and arches running down from the arm roots that turn into beak-like legs under the motors.

Coral takes its form language from the second kind, but every form is derived from a load:

- **The flat flange** on top of each arm narrows from 24 mm at the body to 10.5 mm at the motor, the way
  the bending moment does.
- **The vertical web**, 2.4 mm thick, carries the shear. Its windows are droplets: round at the top, a
  sharp point at the bottom. Upside down on the bed that is an ordinary drop with 50° side walls, so no
  bridge is needed.
- **The chord** along the bottom has a teardrop section (R 2.7 mm, point up, 55° flanks). It arches: lowest
  at the body, where the moment is largest and depth is needed, highest mid-arm, then it dives into the
  leg.
- **The leg** under each motor is solid, tapers towards the ground and leans out by 10°. Its last few
  millimetres are a separate foot with a thin neck, made to break first, inside a soft TPU tip.
- **The keel** (the body) is a smooth outline with 2 mm walls from nose to tail, closed underneath by a
  flat belly plate.

![Side on: droplet-windowed webs over the arched chords](exports/renders/leg.png)

![From above: a true X with leaf-shaped windows in the flanges](exports/renders/frame_top.png)

### Coral and Swan

Both are printed whole, in PA-CF and TPU, with nothing cut from sheet, and Coral reuses Swan's renderer,
print checker, exporter and TPU-part checks. The geometry is its own, and it answers the same question
(what shape should a frame take when the material is a printed polymer?) differently:

| | Swan 3.5" | Coral 5" |
|---|---|---|
| Layout | wide X, 161.8 mm | true X, 222.0 mm |
| Arms | trusses in plan, tall at the body | T-beams: flange, windowed web, arched chord |
| Prints | flat on its floor, plus a canopy on its rim | upside down on its flat top, in one piece |
| Battery | slung underneath | on top, on a TPU mat |
| Stance | on the battery | on four splayed legs with TPU tips |

Coral's own studies put both of Swan's answers to the test at 5" and pick something else: Swan's
nose-channel rule gives the wide X in the layout table below, and a Swan-style truss sized for Coral's
strength is the third row of the arm table.

## The hardware it is sized for

The electronics are modelled as envelopes: published outer sizes of common 5" parts, rounded up, not any
one product (`src/coral/gear.py`). Everything below is clearance-checked against the printed parts.

| What | Envelope the checks use | Notes |
|---|---|---|
| Props | 129.5 mm disc, 2.5 mm keep-out margin | the blades sweep from 20.5 to 29.0 mm above the deck |
| Motors | 29.5 mm bell, 19 mm tall, four M3 on a 16 mm circle, 8 mm shaft bore | the widest bell of [five drawings](#where-the-motor-screws-go) |
| FC | 42 × 40 × 8, 30.5 mounting | F405 V4 class (41.6 × 39.4 × 7.8); hangs under the bosses on grommets |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | BLS 55A class (45.6 × 44 × 8.1), under the FC |
| Stack bolts | four M3, from under the ESC up into the inserts | about 24 mm from the bottom of the ESC to the insert |
| VTX | 29 × 29 × 10, 20 × 20 M2 | analog, or a digital "lite" board with its heat sink |
| Receiver | 18 × 13 × 4 | ELRS, on the belly plate under the VTX |
| Camera | 19 mm micro, lens Ø14 | swept through 20-45° of tilt in 5° steps |
| Battery | 35 × 75 × 35 | 6S 1100-1300 mAh, on a 2 mm TPU mat |
| XT60 | 16.4 × 8.6 × 16.5 pocket | plus the mating plug behind it |
| SMA | Ø8 × 15 bulkhead under the deck | through a Ø6.6 hole, nut on top |

The envelopes are generous on purpose, but they are not measurements of your parts. Check yours against
the numbers above before you print.

### Where the motor screws go

Makers print one number twice, "16 x 16". It is the **diameter** of the circle the four screws stand on, once for each
pair of opposite holes, so each hole is 8 mm from the motor's axis. Up to December 2026 this frame put them on the
corners of a 16 mm square instead, 11.3 mm out, and no motor would have bolted on. **Do not print a unibody from an
older download.**

| | Before | Now |
|---|---|---|
| Motor screws from the axis | 11.3 mm | **8.0 mm**, at 45° to the arm as before |
| Pad | 32 mm across | 26 mm; the feet of the motors read reach 11 mm from the axis |
| Hole under the shaft | 9 mm | 8 mm: 2.4 mm of wall to the screws; the parts that turn there are up to 7.5 mm across |
| Shin, from the motor's axis | 12 mm | 13 mm, so the two heads beside it clear it |
| Frame mass | 113.2 g | 109.4 g |

[`motors.py`](src/coral/motors.py) lists what five motors' drawings give, and [`motorfit.py`](src/coral/motorfit.py)
puts those motors on all four pads: the screws pass, their heads and the motor's foot are carried, 2 mm of plastic
stands round every hole, the shaft's end turns free, the thread is filled without reaching the windings, nothing
touches the bell, the leads have a way out between two screws and the key reaches every head past the web and the shin.
The circle comes from the drawings, never from the frame's own parameters. `tests/test_motors.py` drills the old square
again and sees it refused.

## Design decisions and why

### Why a true X at 27.5 mm: the layout study

Five layouts compared (`uv run --frozen coral analyse`, the first table). Battery clearance runs from the
nearest prop disc to the battery's footprint; inertia is of the four motors in roll, relative to Coral:

| Layout | Diagonal, mm | Tip gap, mm | Battery clear of the discs | Inertia, roll |
|---|---:|---:|---:|---:|
| true X, tip gap 20 | 211.4 | 20.0 | 3.6 mm | 0.91 |
| **true X, tip gap 27.5 (Coral)** | **222.0** | **27.5** | **8.7 mm** | **1.00** |
| true X, tip gap 35 | 232.6 | 35.0 | 14.0 mm | 1.10 |
| wide X (Swan's rule: 15 mm nose channel) | 222.3 | 35 / 20 | 10.0 mm | 1.10 / 0.91 |
| stretched X | 222.3 | 20 / 35 | 7.9 mm | 0.91 / 1.10 |

- **20 mm** is the minimum, but it leaves the battery only 3.6 mm from the prop discs. Not enough.
- **35 mm** means longer arms and +10 % inertia and mass, for almost no gain.
- **Wide or stretched X** puts 20 mm on one side. Unequal axes for no reason (the camera already lives in
  the nose).
- **27.5 mm** sits in the middle of the wanted 25-30 mm, behaves the same in roll and pitch, and keeps the
  battery 8.7 mm clear.

### The arm study

The model is an Euler-Bernoulli beam from the keel wall to the motor. The section is computed as a polygon
at every station (the flange with its windows, the web with its droplets, the teardrop chord). The load
sits on the motor axis.

**Assumptions about PA-CF** (data-sheet class values, not my own measurements):

- modulus in the layer plane 4.2 GPa;
- strength along the lines 60 MPa;
- **across the layers 25 MPa**, shear between layers 18 MPa: the weak spot of any print;
- 40 g at the tip (motor, prop, nut).

| Arm, keel wall to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| flat 5 mm plank, same outline (the usual printed X) | 12.5 | 11.9 | 602.0 | 160 | 1219 | 84 |
| flat 7.9 mm plank: as strong as Coral | 19.8 | 47.4 | 954.8 | 403 | 1933 | 164 |
| Swan-style plan truss, 15 → 8 mm, the same strength | 13.7 | 62.4 | 1048.9 | 403 | 1952 | 191 |
| Coral, web without windows | 10.3 | 204.3 | 315.5 | 430 | 640 | 349 |
| **Coral as built** | **8.6** | **188.5** | **297.2** | **403** | **604** | **337** |

What it says:

- **Up (a hit on the ground)** is the main load. Here Coral is lighter than both rivals of equal strength:
  8.6 g against 13.7 g (truss) and 19.8 g (plank). And 3 to 4 times stiffer.
- **Sideways**, Coral is weaker than the plank, on purpose. The flange keeps solid edge strips sized for
  600 N sideways at the motor. The model gives 604 N.
- **The web windows** cost 8 % of the stiffness and take 1.7 g off.
- The first mode at 337 Hz is 20 200 rpm: above a normal hover, but a 2207 on 6S passes it at high throttle.
  The arm may ring there once per turn of the prop. Balance the props and check the log's spectrum.

### The printed layers

The unibody prints upside down, so **every horizontal plane is a seam between layers**.

| What | Result |
|---|---|
| Web, shear between layers | 3.31 MPa per 100 N at the motor → 18 MPa at **545 N** (above the 403 N where the beam itself breaks) |
| Chord, at its steepest (25°) | its lines, resolved across the layers, reach 25 MPa at **1162 N** |
| Foot, pushed sideways at the ground: its neck breaks | **71 N** across or along the arm, 50 N at 45° between, on purpose: a new foot, not a new frame |
| Leg, pushed sideways: the shin bends across its layers | 154 N across the arm, 165 N along it: 2.2 times the foot |
| Leg, pushed sideways: the foot's spigot splits the socket's mouth | 166 N across, 165 N along: 2.3 times the foot |
| Straight-up landing on one foot: the neck breaks | **213 N** under the middle of the sole, 63 N at the worst spot on its edge |
| Straight-up landing on one foot: the arm reaches 60 MPa | 279 N, 1.3 times the foot |
| Motor screw pulling through the 5 mm pad | 1555 N per screw |

So the layers are not the weak link of the arm: the beam itself goes first. And on the ground the foot goes
before either, sideways or straight up.

**The socket.** A sideways blow makes the spigot a lever: as the neck breaks at 71 N, the spigot pushes 171 N on
the wall at the socket's mouth and 100 N on the opposite wall at its top. The model lets the ring of wall at the
mouth carry that push alone, as thick as its thinnest spot (2.47 mm). It leaves out the help of the shin above, and
it leaves out the stress peaks in the socket's corners.

**A straight landing.** The leg leans, so the ground pushes up outboard of the neck and bends it as well as
pressing on it. The neck stands 0.75 mm inboard of the leg's axis to make more of that: with the neck on the axis
and the sole under the foot's end, a touchdown on the middle of the sole would have overloaded the arm first.

### Smaller decisions

- **Motor holes at 45° to the arm**, on their 16 mm circle, so the web and the leg pass between the screws below the
  pad and the leads between them above it.
- **A V under the motor shaft.** The room for the shaft and its circlip comes to a point, so the printer
  never bridges it.
- **Every hole in an arm is cut on the arm alone**, before the four arms are placed, never on the whole
  unibody. The arms stop 0.4 mm inside the keel wall, so nothing reaches into the stack bay.
- **Pilasters for the belly screws** grow out of the keel wall with a 45° cone on top, so upside down they
  print without a ledge. The front ones lean on the wall, and their pilot holes go through it.
- **The deck over the stack bay** is pocketed from below down to 2.0 mm; the flanges and the rest of the
  deck are 2.6 mm.
- **Wire slots** at each arm's root drop the motor wires straight into the bay.
- **The stack bolts are an obstacle of their own.** Every TPU part is checked against the four M3 bolts
  under the ESC as well as against the boards.

## What the checks found and fixed

- **The motor holes were on a square**, and the check that every screw has its hole took the square from the same
  parameter. See [Where the motor screws go](#where-the-motor-screws-go).
- **OCCT's clean-up step broke the unibody.** The usual unifying of faces after a union wrecked the
  unibody's top face (vertex tolerances up to 32 mm), and every later boolean near the front right arm
  came back empty. The smaller motor pads set the same step off again, 4 mm off at one pad's rim. So the unibody is fused without that step, and the checks compute their intersections
  without it as well.
- **The thin-wall test needed a fine mesh.** On thin curved walls a coarse mesh reads its own chords as
  thin walls, so the ray test samples a 0.05 mm mesh.
- **The web struts read 3.57 mm against a 3.6 mm target.** The window outlines are sampled as polygons, so
  the check allows 0.05 mm for that.
- **The FreeCAD document now builds under a virtual display.** FreeCAD aborted with "Could not initialize
  GLX" under Xvfb; the export now runs it without GL integration, saves no thumbnail and replaces the old
  `.FCStd` instead of leaving a backup behind.

- **The leg was the weakest spot, and it was part of the frame.** It broke at 97 N sideways, and a snapped leg
  meant a new unibody. Now the shin is solid and 12 mm wide at the top instead of 9, and the end of it is a
  foot of its own that breaks first. Five checks cover it, and tests feed them a neck too thick to be a fuse, a
  neck right above the sole, the old narrow shin, a thin-walled socket and a foot without its screw hole, and see
  them fail.
- **The foot's first socket would have split before the foot broke.** It was 7.8 mm deep with 1.56 mm of wall at its
  thinnest, and the study looked only at the shin bending, not at the spigot prising the mouth open. By the model
  above that mouth gives at 33 N, less than half of what the neck takes. The spigot is now 12 mm long and slimmer
  along the arm, the shin is wider at its end and slimmer at its top, and the cross screw moved up to where
  the spigot pushes on neither wall. It costs 0.7 g on the unibody.

Five checks changed with that:

| Before | After | Why |
|---|---|---|
| the unibody's lowest point is the feet, Z −36 | its lowest point is the keel or the shins, and the separate foot reaches Z −36 | the feet left the unibody |
| "nothing else touches the ground" cut the feet off the unibody first | it takes the whole unibody | nothing is left to cut off |
| leg strength was taken at the end of the foot, Z −36 | it is taken at the ground, Z −38.5 | that is where the load arrives |
| the foot's neck against the shin | the neck against the shin and the socket's mouth, across and along the arm separately, still 2 times over | the mouth was the weaker of the two |
| a test compared the arm's straight-up load with the neck's area only | a check of its own: the arm holds 1.3 times what breaks the neck, bending included, with both loads taken at the sole | the leg leans, so the neck bends; the arm's load was taken at the leg's top, 6.8 mm too far in |

### Tolerances, declared honestly

- **Bridges 1 mm² and overhangs 6 mm²** on the unibody: the tops of the horizontal camera-screw holes, the
  rounded tips of the droplets, the cross-screw holes in the legs and the slanted hole for the antenna tube.
  All of it is small stuff a printer prints without support. The limits (5 and 20 mm²) are set a little
  above what was measured.
- **The 115 g mass budget** is my own, not a requirement. A bare carbon 5" X with its standoffs weighs
  about the same.

## Check results (latest run)

`uv run --frozen coral check`: **49/49** pass, 10 of them with makers' motors on the pads. Small parts: foot, foot tip, battery mat, camera washer,
antenna tube, each **7/7**. No clashes between them.

| Check | Result |
|---|---|
| Unibody and belly: one valid solid each | yes (83 919 and 7 258 mm³) |
| Unibody and belly do not overlap | 0.000 mm³ |
| Every screw has its hole and ≥ 1.6 mm of wall round it | motors (2.0 mm), stack inserts (1.8), VTX, belly pilasters, belly, SMA |
| Struts between web windows | narrowest 3.57 mm (target 3.6; outlines sampled as polygons) |
| Props clear each other | 27.5 mm between tips |
| Each prop ≥ 2.5 mm from every printed part | yes, all 4 |
| Motor bells spin free | 0.000 mm³, all 4 |
| ESC, FC, stack bolts, VTX, receiver, camera 20-45°, battery, XT60, SMA | they fit, nothing touches |
| 256 mm bed | unibody 195 × 195 × 31 (fits 220 too), belly 54 × 88 × 2 |
| Prints without supports | unibody: 1 mm² bridged (5 allowed), 6 mm² overhanging (20 allowed); belly: 0 / 0 |
| Walls under 1.6 mm | unibody 1.0 % of the surface (3 % allowed), belly 0.1 % (2 %) |
| A sideways landing breaks the foot, not the leg | the neck at 71 N, the shin at 154 N, the socket's mouth at 165 N: 2.2 times (at least 2) |
| A straight landing breaks the foot, not the arm | the neck at 213 N, the arm at 279 N: 1.3 times (at least 1.3) |
| A broken foot comes out | yes, straight down along the leg once its screw is out |
| One M2×10 holds the foot | yes: its hole is clear, and the foot bears on it |
| Motor screws, head and driver | clear of the legs, all 16 |
| Stands level on its 4 feet | spread 0.000 mm, round the centre |
| Nothing else touches the ground | the lowest is the belly, 5.5 mm up |
| Camera above the ground | 8.6 mm at any tilt |
| Props above the ground | 59.0 mm |
| Frame mass < 115 g | 100.7 + 8.7 = 109.4 g |

Each small part passes the same seven: one valid solid; does not cut into the frame; clear of the
electronics, the motors and the prop discs; lies on a flat face; fits the bed; prints without support;
no more than 2 % of its walls under 0.9 mm.

Tests: `xvfb-run -a uv run --frozen pytest -q`: **73 passed** (layout and arm studies, symmetry, the arm's
shape, the stance, the breakaway foot, every frame and small-part check, and the manifest, `frame.json` and
the FreeCAD document against the code). Lint: `ruff check` and `ruff format --check` are clean. The full
check takes about four minutes, and the test suite up to seven: it runs the whole check once, in one session.

## Parts

![Exploded: the unibody, the belly plate, the replaceable feet and the TPU parts](exports/renders/frame_exploded.png)

| Part | Material | Qty | Size, mm | Mass | On the bed |
|---|---|---:|---|---|---|
| `unibody` (deck, arms, keel, legs) | PA-CF | 1 | 195 × 195 × 31 | 100.7 g | upside down, flat top on the bed |
| `belly` | PA-CF | 1 | 54 × 88 × 2 | 8.7 g | flat |
| `leg_foot` | PA-CF | 4 + spares | 20.9 × 16.3 × 6 | 0.65 cm³ | on its side, solid |
| `leg_tip` | TPU 95A | 4 | 13.1 × 13.1 × 7.3 | 0.51 cm³ | sole down |
| `battery_pad` | TPU 95A | 1 | 33 × 72 × 2 | 4.4 cm³ | flat, grooves up |
| `camera_plate` | TPU 95A | 2 | Ø17 × 1.4 | 0.31 cm³ | flat |
| `antenna_tube` | TPU 95A | 1 | 9 × 25 × 51 | 0.93 cm³ | as exported |

PA-CF masses come from `exports/manifest.json`: the solid volume × 1.2 g/cm³. A real print with 4
perimeters and infill will be a little lighter: almost every wall is 2-2.4 mm and comes out solid anyway.
Each small part is pictured on its own in `exports/renders/parts/` and in place in
`exports/renders/installed/`.

![The small parts: feet and TPU](exports/renders/accessories.png)

## Printing notes

![On the bed: the unibody upside down on its flat top, the belly plate flat](exports/renders/print_plate.png)

Nothing to cut: Coral has no carbon and no CNC files. The settings below are recommendations, not yet
proven on a printer.

- **PA-CF:** hardened 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 40 % gyroid infill, no or minimal part
  cooling, an enclosed chamber. Dry the filament before printing.
- **Feet:** PA-CF, solid, lying on the side as exported, so the lines run along the leg. Print a few spares.
  Standing up they would break between layers, well below the 71 N.
- **PETG-CF works too**, but it is roughly 30 % softer: expect less stiffness.
- **Unibody:** a 5 mm brim under the legs if they lift. Supports **off**.
- **TPU 95A:** 2-3 perimeters, slow (20-25 mm/s).
- The print files in `exports/print/` are already in their print orientation (STL, 3MF and STEP per part).
  Every part is checked against a 256 mm bed; the unibody also fits 220 × 220.

## Assembly

1. **Inserts:** 4 brass M3 (short, 4 mm) into the stack bosses, with a soldering iron, from below.
2. **Motors:** four **M3×8** socket heads each, up through the 5 mm pad, no washer. That puts 3.0 mm of thread in the
   motor; go no deeper than 4. The leads leave towards the body, between two screws, and run along the flange to the
   wire slot at the arm's root.
3. **Stack:** ESC at the bottom, FC above it, on grommets. Four M3 go up from below through the ESC and the
   FC into the inserts (in the model, about 24 mm from the bottom of the ESC to the insert; check your own
   length with your grommets).
4. **VTX 20 × 20:** M2 self-tappers into the bosses with Ø1.8 pilot holes.
5. **Camera:** between the cheeks of the nose, a TPU washer either side, on two M2 side screws. Tilt
   20-45°.
6. **SMA:** through the Ø6.6 hole in the deck's tail, nut on top.
7. **ELRS antenna:** into the TPU tube; the tube goes up from below through the deck's tail, the collar
   stays under the deck.
8. **XT60:** into the pocket under the tail, a zip tie through the two slots.
9. **Receiver** onto the belly plate. **Belly plate** on with six M2 self-tappers into the keel's
   pilasters.
10. **Legs:** push a `leg_foot` up into each shin and drive one M2×10 self-tapper across it, from the side with
    the wider hole. The thin neck goes nearer the body, so the foot leans outward in line with the leg. No glue:
    a broken foot has to come out again. Pull a TPU tip over each foot, a drop of CA; it must stop short of the
    thin neck.
11. **Battery:** mat on the deck, battery on top, a 20 mm strap through the slots beside the keel.

> [!WARNING]
> Props off on the bench, always: 5" props on 6S bite. Charge and store LiPo packs in a fire-safe bag,
> never leave them charging unattended, and retire puffy ones. And check your local rules before the
> first flight.

## Rebuild it

Everything above is generated from the Python in `src/coral/`; the numbers live in
[`src/coral/params.py`](src/coral/params.py). From this directory:

```sh
uv sync --frozen
uv run --frozen coral check          # frame and small-part checks
uv run --frozen coral analyse        # layout, arm and layer studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen coral export   # STEP, STL, 3MF, FCStd, manifest
xvfb-run -a uv run --frozen coral render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
uv run --frozen ruff check . && uv run --frozen ruff format --check .
```

`coral all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  print/        stl/, 3mf/, step/: the unibody, the belly and the five small parts, in print orientation
  assembly/     coral_frame.step/.stl, coral_complete.step/.stl, Coral-5inch.FCStd (FreeCAD 1.1)
  analysis/     studies.json, studies.txt (layout, arm and layer studies)
  renders/      hero and detail shots, parts/ (each small part on the bed), installed/ (each in place)
  GALLERY.md    every render with a caption
  manifest.json motors, heights, the chosen arm, the unibody, the belly and every small part with size and notes
```

There is no `cnc/`: nothing on Coral is cut from sheet. See [the gallery](exports/GALLERY.md) for every
picture.

## Open questions

- **Strength is a calculation, not a test.** A beam model with data-sheet PA-CF properties. Real strength
  between layers depends heavily on the printer, the drying and the temperature.
- **The foot is a fuse on paper.** The model breaks its neck at 71 N, the shin at 154 N and the socket's mouth
  at 165 N, all at the ground. The margin of 2 is there because layer strength varies from print to print; nobody
  has snapped one yet. In a straight-up landing the margin over the arm is thinner, 1.3.
- **The socket's mouth is a hand model.** A stiff spigot, an even ring of wall, printed lines that run round
  the socket. Cracks starting in its corners, and a loose or tight fit, are not in it. Print a leg's end and
  break a foot in it before you trust it.
  A hit higher up, on the leg itself, still loads the unibody, and a leg broken there means a new unibody.
- **Bridges and overhangs** are measured on the model's mesh. A printer may behave a little differently at
  the droplets' tips.
- **Mass** is for a solid print. The real number depends on perimeters and infill.
- **No motor was measured by hand.** The circles and bells are printed on the makers' drawings; feet, recesses and
  heights were scaled off them, to about 0.3 mm. No maker prints how deep a screw may go: 4 mm at most is my own limit,
  1 mm short of the nearest windings drawn. Hold your motor on the printed pad before you solder.
- **Screws and inserts:** lengths are from the model. Check your stack grommets.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out (this one skips the carbon).
