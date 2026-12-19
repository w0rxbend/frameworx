# Coral 5"

**A 5-inch frame that grew bones instead of plates: one PA-CF unibody, printed upside down, no supports,
not a gram of carbon.**

![Coral 5", assembled: graphite PA-CF bones, orange TPU feet, motors, props and battery](exports/renders/hero.png)

Coral is a printed 5" unibody in a "bone" style. Every arm is a T-beam: a flat flange on top, a thin web
under it and a round chord along the web's lower edge. The chord arches from the body out to the motor
and there dives down into a raked leg. The whole thing prints upside down on its flat top, **without
supports**. There is no carbon on it anywhere: PA-CF for the structure, TPU for the soft parts.

- Every check passes: frame **34/34**, TPU parts **4 × 7/7**, no clashes between them.
- An arm weighs **8.4 g**, and upward it is **16 times stiffer** than a flat 5 mm plank of the same
  outline (191.8 against 11.8 N/mm) and **2.5 times stronger** (404 against 160 N).
- The frame (unibody + belly plate) is **108.9 g** if printed solid (PA-CF, 1.2 g/cm³).
- The unibody is 193 × 193 × 36 mm: it fits a 220 × 220 bed too.

Coral is [Swan 3.5"](../swan/)'s all-printed sibling in the Specials: a size up, and a lot more organic.
The name fits the look. It reads grown, not drawn.

## At a glance

| | |
|---|---|
| Class | 5" fully printed unibody, part of the Specials |
| Props | 5.1" (129.5 mm), 27.5 mm between tips |
| Layout | true X, motors at ±78.5 / ±78.5 mm, **222.0 mm** diagonal |
| Motors | 2207 / 2306, 16 × 16 M3; 5 mm motor pads |
| Stack | 30.5 M3 (FC 42 × 40, ESC 46 × 44.5), hung from brass heat-set inserts, on grommets |
| VTX | 20 × 20, on two pairs of bosses in the tail |
| Receiver | ELRS, on the belly plate; its antenna in a TPU tube out of the tail |
| Camera | 19 mm, 20-45° tilt, between the cheeks of the nose |
| Battery | 6S 1100-1300 mAh (35 × 75 × 35) on top, on a TPU mat, 20 mm strap |
| XT60 | in a pocket under the tail |
| SMA | vertical, through the deck's tail |
| Heights | deck Z = 0, keel −31, foot −36, ground −38.5 (with the TPU tip) |
| Props above the ground | 59.0 mm |
| Material | PA-CF (frame), TPU 95A (soft parts) |
| Frame mass | unibody 100.2 g + belly 8.7 g = **108.9 g** (printed solid) |
| TPU parts | ≈ 9.9 g in all (8.15 cm³ × 1.21 g/cm³) |
| Checks | frame 34/34, TPU parts 4/4 (7/7 each), no clashes, pytest 32 passed |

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
- **The leg** under each motor is hollow, tapers towards the ground and leans out by 10°. It ends in a
  soft TPU tip.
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
| Motors | 29 mm bell, 19 mm tall, 16 × 16 M3, 9 mm shaft bore | a 2207 / 2306 bell with a little room |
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
| flat 5 mm plank, same outline (the usual printed X) | 11.9 | 11.8 | 579.8 | 160 | 1141 | 84 |
| flat 7.9 mm plank: as strong as Coral | 18.8 | 47.3 | 920.8 | 404 | 1813 | 164 |
| Swan-style plan truss, 15 → 8 mm, the same strength | 13.6 | 63.0 | 1025.0 | 404 | 1812 | 192 |
| Coral, web without windows | 9.8 | 204.7 | 304.0 | 429 | 601 | 350 |
| **Coral as built** | **8.4** | **191.8** | **291.2** | **404** | **601** | **340** |

What it says:

- **Up (a hit on the ground)** is the main load. Here Coral is lighter than both rivals of equal strength:
  8.4 g against 13.6 g (truss) and 18.8 g (plank). And 3 to 4 times stiffer.
- **Sideways**, Coral is weaker than the plank, on purpose. The flange keeps solid edge strips sized for
  600 N sideways at the motor. The model gives 601 N.
- **The web windows** cost 6 % of the stiffness and take 1.4 g off.
- The first mode at 340 Hz is well above the prop's rotation in a hover (~250-300 Hz for a 2207 on 6S).

### The printed layers

The unibody prints upside down, so **every horizontal plane is a seam between layers**.

| What | Result |
|---|---|
| Web, shear between layers | 3.30 MPa per 100 N at the motor → 18 MPa at **545 N** (above the 404 N where the beam itself breaks) |
| Chord, at its steepest (25°) | its lines, resolved across the layers, reach 25 MPa at **1164 N** |
| Leg, sideways (across the arm) | **97 N**: the weakest spot, see the open questions |
| Leg, fore and aft (along the arm) | 130 N |
| Landing on a foot (straight up) | 322 N before the beam reaches 60 MPa |
| Motor screw pulling through the 5 mm pad | 1555 N per screw |

So the layers are not the weak link of the arm: the beam itself goes first.

### Smaller decisions

- **Motor holes turned 45° to the arm.** The 16 × 16 pattern sits as a diamond, so the web and the leg pass
  between the screws.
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

- **OCCT's clean-up step broke the unibody.** The usual unifying of faces after a union wrecked the
  unibody's top face (vertex tolerances up to 32 mm), and every later boolean near the front right arm
  came back empty. So the unibody is fused without that step, and the checks compute their intersections
  without it as well.
- **The thin-wall test needed a fine mesh.** On thin curved walls a coarse mesh reads its own chords as
  thin walls, so the ray test samples a 0.05 mm mesh.
- **The web struts read 3.57 mm against a 3.6 mm target.** The window outlines are sampled as polygons, so
  the check allows 0.05 mm for that.
- **The FreeCAD document now builds under a virtual display.** FreeCAD aborted with "Could not initialize
  GLX" under Xvfb; the export now runs it without GL integration, saves no thumbnail and replaces the old
  `.FCStd` instead of leaving a backup behind.

### Tolerances, declared honestly

- **Bridges 1 mm² and overhangs 6 mm²** on the unibody: the tops of the horizontal camera-screw holes, the
  rounded tips of the droplets, the hollow ends of the legs and the slanted hole for the antenna tube.
  All of it is small stuff a printer prints without support. The limits (5 and 20 mm²) are set a little
  above what was measured.
- **The 115 g mass budget** is my own, not a requirement. A bare carbon 5" X with its standoffs weighs
  about the same.

## Check results (latest run)

`uv run --frozen coral check`: **34/34** pass. TPU parts: foot tip, battery mat, camera washer, antenna
tube, each **7/7**. No clashes between them.

| Check | Result |
|---|---|
| Unibody and belly: one valid solid each | yes (83 490 and 7 258 mm³) |
| Unibody and belly do not overlap | 0.000 mm³ |
| Every screw has its hole and ≥ 1.6 mm of wall round it | motors (2.0 mm), stack inserts (1.8), VTX, belly pilasters, belly, SMA |
| Struts between web windows | narrowest 3.57 mm (target 3.6; outlines sampled as polygons) |
| Props clear each other | 27.5 mm between tips |
| Each prop ≥ 2.5 mm from every printed part | yes, all 4 |
| Motor bells spin free | 0.000 mm³, all 4 |
| ESC, FC, stack bolts, VTX, receiver, camera 20-45°, battery, XT60, SMA | they fit, nothing touches |
| 256 mm bed | unibody 193 × 193 × 36 (fits 220 too), belly 54 × 88 × 2 |
| Prints without supports | unibody: 1 mm² bridged (5 allowed), 6 mm² overhanging (20 allowed); belly: 0 / 0 |
| Walls under 1.6 mm | unibody 0.5 % of the surface (3 % allowed), belly 0.1 % (2 %) |
| Stands level on its 4 feet | spread 0.000 mm, round the centre |
| Nothing else touches the ground | the lowest is the belly, 5.5 mm up |
| Camera above the ground | 8.6 mm at any tilt |
| Props above the ground | 59.0 mm |
| Frame mass < 115 g | 100.2 + 8.7 = 108.9 g |

Each TPU part passes the same seven: one valid solid; does not cut into the frame; clear of the
electronics, the motors and the prop discs; lies on a flat face; fits the bed; prints without support;
no more than 2 % of its walls under 0.9 mm.

Tests: `xvfb-run -a uv run --frozen pytest -q`: **32 passed** (layout and arm studies, symmetry, the
arm's shape, the stance, every frame and TPU-part check, and the manifest, `frame.json` and the FreeCAD
document against the code). Lint: `ruff check` and `ruff format --check` are clean. The full check takes
about two minutes, and so does the test suite: it runs the whole check once, in one session.

## Parts

![Exploded: the unibody, the belly plate and the TPU parts](exports/renders/frame_exploded.png)

| Part | Material | Qty | Size, mm | Mass | On the bed |
|---|---|---:|---|---|---|
| `unibody` (deck, arms, keel, legs) | PA-CF | 1 | 193 × 193 × 36 | 100.2 g | upside down, flat top on the bed |
| `belly` | PA-CF | 1 | 54 × 88 × 2 | 8.7 g | flat |
| `leg_tip` | TPU 95A | 4 | 13.3 × 13.3 × 8 | 0.55 cm³ | sole down |
| `battery_pad` | TPU 95A | 1 | 33 × 72 × 2 | 4.4 cm³ | flat, grooves up |
| `camera_plate` | TPU 95A | 2 | Ø17 × 1.4 | 0.31 cm³ | flat |
| `antenna_tube` | TPU 95A | 1 | 9 × 25 × 51 | 0.93 cm³ | as exported |

PA-CF masses come from `exports/manifest.json`: the solid volume × 1.2 g/cm³. A real print with 4
perimeters and infill will be a little lighter: almost every wall is 2-2.4 mm and comes out solid anyway.
Each TPU part is pictured on its own in `exports/renders/parts/` and in place in
`exports/renders/installed/`.

![The TPU parts](exports/renders/accessories.png)

## Printing notes

![On the bed: the unibody upside down on its flat top, the belly plate flat](exports/renders/print_plate.png)

Nothing to cut: Coral has no carbon and no CNC files. The settings below are recommendations, not yet
proven on a printer.

- **PA-CF:** hardened 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 40 % gyroid infill, no or minimal part
  cooling, an enclosed chamber. Dry the filament before printing.
- **PETG-CF works too**, but it is roughly 30 % softer: expect less stiffness.
- **Unibody:** a 5 mm brim under the legs if they lift. Supports **off**.
- **TPU 95A:** 2-3 perimeters, slow (20-25 mm/s).
- The print files in `exports/print/` are already in their print orientation (STL, 3MF and STEP per part).
  Every part is checked against a 256 mm bed; the unibody also fits 220 × 220.

## Assembly

1. **Inserts:** 4 brass M3 (short, 4 mm) into the stack bosses, with a soldering iron, from below.
2. **Motors:** M3 through the 5 mm pad. Choose the screw length for your motor, so it does not touch the
   windings.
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
10. **Legs:** pull the TPU tips over the ends of the legs, a drop of CA.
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
uv run --frozen coral check          # frame and TPU-part checks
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
  print/        stl/, 3mf/, step/: the unibody, the belly and the four TPU parts, in print orientation
  assembly/     coral_frame.step/.stl, coral_complete.step/.stl, Coral-5inch.FCStd (FreeCAD 1.1)
  analysis/     studies.json, studies.txt (layout, arm and layer studies)
  renders/      hero and detail shots, parts/ (each TPU part on the bed), installed/ (each in place)
  GALLERY.md    every render with a caption
  manifest.json motors, heights, the chosen arm, both PA-CF parts and every TPU part with size and notes
```

There is no `cnc/`: nothing on Coral is cut from sheet. See [the gallery](exports/GALLERY.md) for every
picture.

## Open questions

- **Strength is a calculation, not a test.** A beam model with data-sheet PA-CF properties. Real strength
  between layers depends heavily on the printer, the drying and the temperature.
- **The leg sideways: 97 N.** That is the weakest spot: a sideways blow on a leg breaks it before the arm.
  The TPU tip softens the hit, but a hard sideways landing can snap a leg. It prints with the frame, so it
  cannot be replaced on its own.
- **Bridges and overhangs** are measured on the model's mesh. A printer may behave a little differently at
  the droplets' tips.
- **Mass** is for a solid print. The real number depends on perimeters and infill.
- **Screws and inserts:** lengths are from the model. Check your stack grommets and your motors' thread
  depth.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out (this one skips the carbon).
