# Griffin 7"

**A 7-inch expedition quad in olive exo-armor: a roll cage round the battery, a bull-bar round the camera,
four 7 mm carbon arms you can swap in the field, and legs tall enough to land in the long grass.**

![Griffin 7", assembled, from the front](exports/renders/hero.png)

Griffin is the tactical one of the [Armor Line](#the-armor-line): a carbon sandwich (a 2.5 mm floor, four
replaceable 7 mm arms, a 2.5 mm clamp plate) under a sculpted olive PETG/ASA hull, with orange roll-cage
rails flanking the battery, an orange TPU bull-bar framing the camera window, TPU collars round every motor
and four tall TPU cone legs. Every check passes: skeleton **38/38**, printed parts **13/13** (each
**7/7**), no clashes between printed parts, stance **1/1**. Tests: **32 passed**.

It is named after the griffin: half eagle, half lion, all armor. It is built to be dropped, kicked over
and flown again, not to win a race.

## At a glance

| | |
|---|---|
| Class | 7" long range / expedition, tactical exo-armor styling, part of the Armor Line |
| Layout | true X, wheelbase 306 mm |
| Props | 7" (177.8 mm), 38.6 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2.5 mm carbon floor + four 7 mm carbon arms + 2.5 mm clamp plate + 2.5 mm deck on six M3 standoffs |
| Arms | fully stressed taper, 25 mm at the clamp to 15 mm at the motor, two M3 bolts each |
| Carbon mass | 230.4 g carbon + 7.4 g aluminium standoffs |
| Printed armor | 13 part designs, 24 pieces (22 in the assembly), ≤ 233.9 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8) in the tail unit, behind the battery |
| Camera | analog 19-22 mm in the nose, 20-45° tilt, behind the bull-bar |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four TPU cone legs; the belly rides 23.5 mm above the ground |
| Checks | skeleton 38/38, printed parts 13/13 (7/7 each), no clashes, stance 1/1, pytest 32 passed |

## What it is

- **True X**, wheelbase **306 mm**, props **7"** (38.6 mm between tips), motors **2806.5 / 2807** (slots
  for 16 × 16 and 19 × 19 M3).
- A **sandwich**: the 2.5 mm bottom plate, then four separate **7 mm** arms, then the 2.5 mm clamp plate.
  Each arm's root is a quarter of the clamp plate and stops 1 mm short of the centre lines, so neighbouring
  roots sit 2 mm apart. Two M3 bolts per arm (one through the stack corner, one 36 mm out along the arm)
  clamp all three layers. Break an arm, undo two bolts, fit a new one.
- A **2.5 mm deck** on six M3 standoffs: four on the 30.5 stack, 28 mm tall from the clamp plate, and two
  more behind the stack that stand on the floor itself.
- The armor is printed: a **top shell** and an **open belly skirt** that meet at a parting line through the
  arms' thickness, four **arm fairings**, four **motor collars**, the **tail unit**, two **roof rails**, a
  **bull-bar** and four **landing legs**.
- Inside: the 30.5 stack (ESC 46 × 44.5, FC 42 × 40) with the ELRS receiver on top, the VTX in a tray on the
  floor of the tail bay, the camera (19-22 mm, 20-45° tilt, TPU shims for 19 mm in the kit) in a cradle in
  the nose, a Ø13 × 27 capacitor across the front of the stack. On top: the battery on a TPU pad, the M10
  GPS and the raked SMA in the tail unit, **one** lollipop antenna clear of every prop disc.

## The idea behind the style

Tactical expedition gear: an off-road truck's roll cage and bull-bar, translated to a quad. Olive drab for
the hull, safety orange for the parts that take the hits first.

- **A boxy hull with chamfered shoulders.** The top shell's cross-section runs straight up the sides for
  68 % of its height, then a chamfer cuts in to a flat roof at least 84 % of the half width. Eleven lofted
  stations take it from a 24 mm tail to a 72 mm waist and back to a 23 mm nose.
- **Louvres.** Five vent slots, 2.6 × 9 mm, cut through each flank beside the stack.
- **A roll cage.** Two orange PETG/ASA rails, 18 mm tall and 72 mm long with a window in each, stand on the
  shell's flat roof either side of the battery, 1.1 mm clear of its envelope.
- **A bull-bar.** A TPU frame 34 mm wide and 37 mm tall in front of the nose, its back cut to the hull's
  shape and its front corners stepped. The camera looks through its 24.4 × 28 mm window.
- **Tall legs.** Four TPU cones under the motors, 30 mm tall, so the belly stays 23.5 mm off the ground.
- **Colours** (from the render palette): olive `#57634C` for the shell, fairings and tail unit; orange
  `#F29E14` for the rails, the bull-bar and the motor collars; a darker `#2B2E33` belly skirt; dark grey
  legs, pad and cradles.

![The armor on its own, without the electronics](exports/renders/skin.png)

## The Armor Line

Ten durable 7-inch frames share one standalone engine template: params, geometry, gear, shell, accessories,
checks, print checks, analysis, export, render and gallery. It is a fork of the Shell Line code behind
[Swift 7"](../swift/README.md), with the same module layout, the same seven print checks for every printed
part and the same export and render pipeline, rewritten around a carbon sandwich with thick replaceable
arms and lofted armor. Griffin's closest siblings:

- [Badger 7"](../badger/README.md): the same skeleton outline, nose bumper and roof rails, on 8 mm arms
  and a 3 mm floor, with skis instead of legs.
- [Vulcan 7"](../vulcan/README.md): the same 306 mm true X and 7 mm arms, on a 3 mm floor, in cyber-mech
  armor.
- [Mirage 7"](../mirage/README.md): the same body, clamp and deck outlines and the same cone legs, on a
  wide X.

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton and every printed part.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting (SpeedyBee F405 V4 class, as on [Swift 7"](../swift/README.md)) |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the FC |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the floor of the tail bay |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera |
| Capacitor | Ø13 × 27 | lying across the frame in front of the stack, in its own cradle |
| GPS | 25 × 25 × 8 | M10 class, in a pocket on the tail unit |
| VTX antenna | stem 30, head Ø26 × 12 | one lollipop on an SMA raked 35° back |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on the deck, one strap |
| Motor screws | M3 heads Ø5.5 × 3 | under the arm, swept along their slots; the landing gear has a pocket for each |

**Rush Tank Max Solo:** the envelope is a class size, not a manufacturer drawing. **Test-fit your own VTX
before you print the tray.**

## Design decisions and why

- **Thick arms, thin plates.** The arm is where a crash puts its energy, so the arm gets the carbon: 7 mm,
  against 2.5 mm for every plate. The plates only have to hold the arms together.
- **Replaceable arms, clamped, not bonded.** Each arm is its own cut part, held by two M3 bolts through
  floor, arm and clamp plate. Nothing has to be unglued to change one.
- **Front and rear arms are different parts.** The clamp plate reaches 38.5 mm forward but only 35.5 mm
  back, and each arm's root is a quarter of it. The cut list says two front arms and two rear arms; flip one
  of each over for the left side.
- **The arm is a fully stressed taper.** Its width follows the bending moment from 25 mm at the clamp down
  to a 15 mm floor at the motor: exactly as strong upward as a full-width 25 mm arm (1166 N either way) at
  68 % of its mass (see the study below).
- **The floor is the skid plate.** The belly skirt wraps the bottom plate's edge but leaves its middle open
  (a 32 × 132 mm window), so ground hits land on carbon, not on a printed floor.
- **Vents where the heat is.** A 10 mm slot in the bottom plate under the VTX, louvres in both flanks
  beside the stack.
- **The tall stance is a choice.** 23.5 mm of belly clearance costs 30 mm cones (14.0 g of TPU each, if
  solid). In exchange, the camera and the bull-bar stay out of the dirt on landing.

### The arm study

A 7 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor and prop at the tip). k is the tip stiffness, F the tip load at which the arm
reaches its strength, f1 the first bending frequency (from `exports/analysis/studies.txt`):

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 7 mm | 16.0 | 62.2 | 248.8 | 653 | 1306 | 155 |
| uniform 18 mm, 7 mm | 20.5 | 80.0 | 528.7 | 840 | 2160 | 174 |
| uniform 25 mm, 7 mm | 28.5 | 111.1 | 1416.5 | 1166 | 4166 | 202 |
| taper 25 -> 15 mm, 5 mm | 13.8 | 30.7 | 399.5 | 595 | 1788 | 109 |
| **taper 25 -> 15 mm, 7 mm (Griffin)** | **19.4** | **84.1** | **559.3** | **1166** | **2504** | **179** |

The mass here is only the free length of the arm. A whole arm, root and motor pad included, is 41.7 g
(front) or 41.2 g (rear).

## What the checks found and fixed

The honest part. The design passed its own checks when it was written; bringing it into frameworx turned
up problems those checks could not see, and they are fixed:

- **A front arm does not fit a rear corner.** The cut list said "arm_front × 4", but the rear arms' roots
  are shorter than the front ones (the clamp plate is). A front arm flipped into a rear corner would stand
  up to 3 mm proud of the sandwich behind the clamp plate (50.9 mm² of extra carbon) and cut 155.9 mm³
  into the VTX tray. The cut list is now `arm_front_7mm_x2` + `arm_rear_7mm_x2`, the rear arm gets its own
  narrowest-web check (the 38th skeleton check), and the manifest's carbon mass dropped from 231.4 g to
  230.4 g, which now agrees with the 230.5 g the check weighs on the solids.
- **Cut files lost their thickness.** `Path.with_suffix` treated ".5mm_x1" as a file extension, so
  `bottom_plate_2.5mm_x1` was written as `bottom_plate_2.dxf`. Every cut file now carries its full name.
- **No FreeCAD document.** The export never built `Griffin-7inch.FCStd`. It now runs FreeCAD under a
  virtual display with Qt's GL integration off (the AppImage's Qt cannot always get GLX from Xvfb), saves
  no thumbnail, replaces the old file instead of leaving a dated backup, and records FreeCAD's exit code and
  last stderr line in the manifest if it fails. The document has 59 objects in three groups (frame,
  accessories, gear), coloured like the renders.
- **Small stuff:** a leftover of the template generator decided the arm fairings' colour by comparing this
  frame's name with another frame's (always false, so always olive: now it simply says olive); the arm
  study's label carried a stale name; the deprecated `Solid.make_loft` became `Solid.loft` (same geometry).
- **A claim the code does not back:** an earlier description called the nose bumper "hex". It is a
  rectangular frame with stepped front corners, and this README says so.
- **The legs sat on the motor screw heads.** The motor's M3 screws come up through the arm, and their heads
  (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the motor's axis) sat
  inside each leg's top ring: 245.1 mm³ of TPU per corner, which the checks could not see. The heads are now
  modelled (`gear.screw_heads`), so every printed part is checked against them, and each leg carries four head
  pockets. Its top ring grew from 16.5 to 18.6 mm in radius to keep a wall round them, so a leg now weighs
  14.0 g instead of 10.8 g; the pockets' roofs are its only bridges (112 mm², limit 180).

![From below: the open belly skirt and the four cone legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen griffin check`, everything passes:

- **Skeleton 38/38:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it (stack, arm clamps, standoffs, motors); the props clear each other (38.6 mm
  between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the
  ESC, FC, receiver, VTX, the camera's 20-45° sweep, the battery, the capacitor and the GPS all fit; the
  narrowest carbon web is 3.28 mm on the floor, 2.98 mm on the clamp plate, 2.40 mm on the deck and
  3.96 mm on both arms (limit 2.0); mass 230.5 g carbon + 7.4 g standoffs (limit 275 g).
- **Printed parts 13/13**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four legs (all at Z = −28.0), and everything else is at least
  10 mm higher (the lowest is the belly skirt, 23.5 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **32 passed** in about 15 s. They cover the arm study,
  the sandwich stack-up, the mirror symmetry of the skeleton and the armor, the arm cut list, prop and
  antenna clearances, the stance, every check above (one test per printed part), the manifest against the
  code, the export file set (nothing missing, nothing stale), the FreeCAD document's label, the gallery's
  links and this frame's `frame.json`.
- Lint: `ruff check` and `ruff format --check`: clean.

The whole check takes about 15 seconds. A full rebuild (check, analyse, export with FreeCAD, render) took
88 s on a machine busy with a dozen other builds.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the number in
the table. "Measured" is what the latest run found, in the print orientation.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | Prints |
|---|---:|---:|---:|---|
| `fuselage_top` | 2800 / 2299 | 520 / 516 | 9 % / 0.8 % | standing on its rim |
| `belly_tub` | 1500 / 50 | 180 / 0 | 9 % / 1.6 % | sole-down |
| `tail_unit` | 350 / 8 | 220 / 10 | 8 % / 0.6 % | flat base down |
| `arm_fairing` | 2200 / 1052 | 140 / 0 | 8 % / 0.0 % | on its open underside |
| `motor_pod` | 260 / 144 | 60 / 0 | 6 % / 0.1 % | on its lower rim |
| `landing_leg` | 180 / 112 | 240 / 0 | 6 % / 0.0 % | flange-down (upside down) |
| `nose_bumper` | 450 / 0 | 120 / 0 | 6 % / 0.0 % | on its back face |
| `roof_rail` | 120 / 0 | 80 / 0 | 6 % / 0.0 % | on its side |
| `camera_cradle` | 15 / 1 | 15 / 6 | 6 % / 0.0 % | base down |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.4 % | flat |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 2.5 % | base down |
| `cap_cradle` | 60 / 29 | 60 / 0 | 6 % / 2.0 % | base down |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top face down |

The top shell is the one to watch: its roof is a 2299 mm² bridge and its overhang sits 4 mm² under its
limit. Every part fits a 220 mm bed; the largest, the top shell and the belly skirt, are 166 mm long.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (all plates and arms) | **230.4** |
| Standoffs (aluminium, weighed on the solids by the check) | 7.4 |
| Printed armor and TPU, if printed solid (an upper bound) | **≤ 233.9** |

Of the printed mass, PETG/ASA is ≤ 130.9 g and TPU ≤ 103.0 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed parts will be lighter.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 32.9 g |
| `clamp_plate` | 2.5 mm | 1 | 17.8 g |
| `top_deck` | 2.5 mm | 1 | 13.9 g |
| `arm_front` | 7.0 mm | 2 | 41.7 g |
| `arm_rear` | 7.0 mm | 2 | 41.2 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top shell | PETG/ASA, olive | 1 | 38.0 g |
| `belly_tub` | Belly skirt | PETG/ASA, dark | 1 | 17.7 g |
| `tail_unit` | Antenna tail unit (GPS and SMA) | PETG/ASA, olive | 1 | 10.0 g |
| `arm_fairing` | Arm fairing | PETG/ASA, olive | 4 | 12.9 g |
| `motor_pod` | Motor bumper collar | TPU 95A, orange | 4 | 7.8 g |
| `landing_leg` | Landing leg | TPU 95A, dark grey | 4 | 14.0 g |
| `nose_bumper` | Heavy nose bumper (the bull-bar) | TPU 95A, orange | 1 | 4.9 g |
| `roof_rail` | Roll-cage roof rail | PETG/ASA, orange | 2 | 3.9 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.0 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 0.9 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.3 g |

Each part's hardware and notes are in `exports/manifest.json`, and each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: the carbon sandwich and the armor lifted apart](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the plates and arms from `exports/cnc/*.dxf` (the STEP and STL files are the same faces,
  extruded). Two front arms and two rear arms, all 7 mm; flip one of each pair over for the left side. The
  narrowest web anywhere is 2.40 mm (on the deck).
- **Print files** in `exports/print/` are already in their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed.
- **No supports** anywhere: every bridge and overhang is in the table above. Bridges were computed from the
  geometry, not proven on a printer; print the top shell first and look at its roof.
- **Clearances:** the armor keeps 0.35 mm off the carbon and its shell walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shells, fairings, rails, tail unit and cradles; TPU 95A for the motor
  collars, legs, bull-bar, battery pad and camera shims.

## Assembly

1. On the bottom plate: the VTX tray (4× M2 from below) and the camera cradle (2× M2 from below). The two
   rear standoffs stand on the floor.
2. The four arms on the floor, front arms forward. The clamp plate on top, then the eight M3 bolts: four
   through the stack corners, four 36 mm out along the arms.
3. The capacitor cradle on the clamp plate (4× M2), the capacitor in, one zip tie through the tunnel.
4. The stack on its standoffs, the receiver on top. The VTX into its tray, the camera into its cradle with
   the two side screws (a 19 mm camera gets the two shims).
5. Motors on the pads. The belly skirt from below, the top shell from above: they meet through the arms'
   thickness. The arm fairings over the arms, the motor collars over the pads.
6. The deck on its six standoffs, the battery pad on the deck (glued). The tail unit behind it with the GPS
   in its pocket and the SMA through the raked bore. The roof rails on the roof, the bull-bar on the nose.
7. The four legs under the motors.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion
> packs in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX sits inside
> the hull: do not run it at full power on the ground. Check your local rules for long-range and
> beyond-line-of-sight flying before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/griffin/`. From this directory:

```sh
uv sync --frozen
uv run --frozen griffin check        # skeleton, printed parts, stance: about 15 s
uv run --frozen griffin analyse      # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen griffin export   # cut, print, assembly files
xvfb-run -a uv run --frozen griffin render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`griffin all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2.5mm_x1, top_deck_2.5mm_x1,
                arm_front_7mm_x2, arm_rear_7mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 13 printed parts, in their print orientation
  assembly/     griffin_frame.step/.stl, griffin_complete.step/.stl, Griffin-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, cut_sheet.png, accessories.png, parts/ (each printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size and hardware
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **How the armor is held.** The model gives screw holes to the cradles and the VTX tray only. The top
  shell and the belly skirt meet at the parting line without bosses, and the legs, rails, bull-bar and
  tail unit have no holes at all: the model does not say what holds them. Bond, tape or tie them, and
  tell us what worked.
- **Rush Tank Max Solo:** a class envelope, not a drawing. Test-fit it.
- **VTX heat** inside the hull: there is no thermal analysis. Do not run full power on the ground.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction. TPU collars and legs will
  soften a hit; there is no impact analysis.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
