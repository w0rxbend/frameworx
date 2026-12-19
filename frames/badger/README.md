# Badger 7"

**A 7-inch rally-raid quad: desert-sand armor with flared fenders, a black TPU bull-bar, tall orange motor
collars, TPU skis, and 8 mm carbon arms, the thickest in the Armor Line. Built for gravel, dust and the
occasional cartwheel.**

![Badger 7", assembled, from the front](exports/renders/hero.png)

Badger is the basher of the [Armor Line](#the-armor-line): a carbon sandwich (a 3 mm floor, four replaceable
8 mm arms, a 2 mm clamp plate) under a sand-coloured PETG/ASA hull whose lower flanks flare out like a
rally car's wheel arches, with orange roll-cage rails beside the battery, a black TPU bull-bar round the
camera window, tall TPU collars round the motors and four TPU skis underneath. Every check passes:
skeleton **38/38**, printed parts **13/13** (each **7/7**), no clashes between printed parts, stance
**1/1**. Tests: **32 passed**.

It is named after the badger: low, broad, armored, and not at all interested in backing down.

## At a glance

| | |
|---|---|
| Class | 7" long range / basher, rally-raid styling, part of the Armor Line |
| Layout | true X, wheelbase 306 mm |
| Props | 7" (177.8 mm), 38.6 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 3 mm carbon floor + four 8 mm carbon arms + 2 mm clamp plate + 2.5 mm deck on six M3 standoffs |
| Arms | fully stressed taper, 22 mm at the clamp to 14 mm at the motor, two M3 bolts each |
| Carbon mass | 248.7 g carbon + 7.5 g aluminium standoffs |
| Printed armor | 13 part designs, 24 pieces (22 in the assembly), ≤ 239.2 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8) in the tail unit, behind the battery |
| Camera | analog 19-22 mm in the nose, 20-45° tilt, behind the bull-bar |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four TPU skis; the belly rides 17.0 mm above the ground |
| Checks | skeleton 38/38, printed parts 13/13 (7/7 each), no clashes, stance 1/1, pytest 32 passed |

## What it is

- **True X**, wheelbase **306 mm**, props **7"** (38.6 mm between tips), motors **2806.5 / 2807** (slots
  for 16 × 16 and 19 × 19 M3).
- A **sandwich**: the 3 mm bottom plate, then four separate **8 mm** arms, then the 2 mm clamp plate. Each
  arm's root is a quarter of the clamp plate and stops 1 mm short of the centre lines, so neighbouring roots
  sit 2 mm apart. Two M3 bolts per arm (one through the stack corner, one 36 mm out along the arm) clamp
  all three layers. Break an arm, undo two bolts, fit a new one.
- A **2.5 mm deck** on six M3 standoffs: four on the 30.5 stack, 28 mm tall from the clamp plate, and two
  more behind the stack that stand on the floor itself.
- The armor is printed: a **top shell** and an **open belly skirt** that meet at a parting line through the
  arms' thickness, four **arm fairings**, four tall **motor collars**, the **tail unit**, two **roof
  rails**, a **bull-bar** and four **landing skis**.
- Inside: the 30.5 stack (ESC 46 × 44.5, FC 42 × 40) with the ELRS receiver on top, the VTX in a tray on the
  floor of the tail bay, the camera (19-22 mm, 20-45° tilt, TPU shims for 19 mm in the kit) in a cradle in
  the nose, a Ø13 × 27 capacitor across the front of the stack. On top: the battery on a TPU pad, the M10
  GPS and the raked SMA in the tail unit, **one** lollipop antenna clear of every prop disc.

## The idea behind the style

A rally-raid truck, the kind that crosses deserts for two weeks: sand paint, wide arches, a bull-bar, a
roof cage, and nothing fragile on the outside.

- **Flared fenders.** The top shell's cross-section starts at 104 % of the station's half width at the
  bottom, bulges to 106 % a third of the way up, then steps in to 96 % and runs straight to a chamfered roof.
  That bulge along the lower flanks reads as wheel-arch extensions and makes the hull 76.7 mm wide (the same
  stations give Griffin 7" 72.4 mm).
- **Tall motor collars.** TPU rings round each motor bell that rise 13.5 mm above the arm (Griffin's
  rise 10.5 mm), open only where the arm comes in.
- **A black bull-bar.** A TPU frame 34 mm wide and 37.5 mm tall in front of the nose, its back cut to the
  hull's shape and its front corners stepped. The camera looks through its 24.4 × 28.5 mm window.
- **A roof cage.** Two orange PETG/ASA rails, 18 mm tall and 72 mm long with a window in each, on the
  shell's flat roof either side of the battery, 1.1 mm clear of its envelope.
- **Skis, not legs.** Four TPU skis, 48 mm long and 19 mm wide, run fore and aft under the motors, with a
  ramp at each end so a skid landing slides instead of digging in.
- **Louvres.** Five vent slots, 2.6 × 9 mm, cut through each flank beside the stack.
- **Colours** (from the render palette): sand `#C2AD85` for the shell, fairings and tail unit; orange
  `#E65C1A` for the rails and the motor collars; near-black `#262629` for the bull-bar and the belly skirt;
  dark grey skis, pad and cradles.

![The armor on its own, without the electronics](exports/renders/skin.png)

## The Armor Line

Ten durable 7-inch frames share one standalone engine template: params, geometry, gear, shell, accessories,
checks, print checks, analysis, export, render and gallery. It is a fork of the Shell Line code behind
[Swift 7"](../swift/README.md), with the same module layout, the same seven print checks for every printed
part and the same export and render pipeline, rewritten around a carbon sandwich with thick replaceable
arms and lofted armor. Badger's closest siblings:

- [Griffin 7"](../griffin/README.md): the same skeleton outline, nose bumper and roof rails, on 7 mm arms
  and a 2.5 mm floor, standing on tall cone legs.
- [Vulcan 7"](../vulcan/README.md): the same 3 mm floor and the same TPU skis, on 7 mm arms, in cyber-mech
  armor.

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

- **The carbon goes where the crashes go.** 8 mm arms and a 3 mm floor: the floor is the skid plate and the
  arms take the hits. The clamp plate only has to hold the arms down, so it is 2 mm.
- **Replaceable arms, clamped, not bonded.** Each arm is its own cut part, held by two M3 bolts through
  floor, arm and clamp plate.
- **Front and rear arms are different parts.** The clamp plate reaches 38.5 mm forward but only 35.5 mm
  back, and each arm's root is a quarter of it. The cut list says two front arms and two rear arms; flip one
  of each over for the left side.
- **The arm is a fully stressed taper.** Its width follows the bending moment from 22 mm at the clamp down
  to a 14 mm floor at the motor: exactly as strong upward as a full-width 22 mm arm (1341 N either way) at
  70 % of its mass (see the study below). It is also stiffer than the Griffin, Mirage and Vulcan arms:
  112.4 N/mm up, first bending mode at 206 Hz.
- **The floor is the skid plate.** The belly skirt wraps the bottom plate's edge but leaves its middle open
  (a 32 × 132 mm window), so ground hits land on 3 mm of carbon, not on a printed floor.
- **Skis for rough ground.** A ski spreads a landing along a 34 mm flat sole (48 mm overall) instead of a
  ring, and its ramped ends let it skid instead of dig in. Each one has an arched tunnel through its middle
  and a Ø23 mm pocket on top that seats under the motor.
- **Vents where the heat is.** A 10 mm slot in the bottom plate under the VTX, louvres in both flanks
  beside the stack.

### The arm study

An 8 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor and prop at the tip). k is the tip stiffness, F the tip load at which the arm
reaches its strength, f1 the first bending frequency (from `exports/analysis/studies.txt`):

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 8 mm | 18.2 | 92.8 | 284.3 | 853 | 1493 | 188 |
| uniform 18 mm, 8 mm | 23.4 | 119.4 | 604.2 | 1097 | 2468 | 211 |
| uniform 22 mm, 8 mm | 28.6 | 145.9 | 1103.2 | 1341 | 3687 | 232 |
| taper 22 -> 14 mm, 5 mm | 12.6 | 27.4 | 292.7 | 524 | 1467 | 103 |
| **taper 22 -> 14 mm, 8 mm (Badger)** | **20.1** | **112.4** | **468.3** | **1341** | **2347** | **206** |

The mass here is only the free length of the arm. A whole arm, root and motor pad included, is 45.6 g
(front) or 44.9 g (rear).

## What the checks found and fixed

The honest part. The design passed its own checks when it was written; bringing it into frameworx turned
up problems those checks could not see, and they are fixed:

- **A front arm does not fit a rear corner.** The cut list said "arm_front × 4", but the rear arms' roots
  are shorter than the front ones (the clamp plate is). A front arm flipped into a rear corner would stand
  up to 3 mm proud of the sandwich behind the clamp plate (56.3 mm² of extra carbon) and cut 167.0 mm³
  into the VTX tray. The cut list is now `arm_front_8mm_x2` + `arm_rear_8mm_x2`, the rear arm gets its own
  narrowest-web check (the 38th skeleton check), and the manifest's carbon mass dropped from 250.1 g to
  248.7 g, which now agrees with the 248.5 g the check weighs on the solids.
- **Cut files lost their thickness.** `Path.with_suffix` treated ".5mm_x1" as a file extension, so
  `top_deck_2.5mm_x1` was written as `top_deck_2.dxf`. Every cut file now carries its full name.
- **No FreeCAD document.** The export never built `Badger-7inch.FCStd`. It now runs FreeCAD under a
  virtual display with Qt's GL integration off (the AppImage's Qt cannot always get GLX from Xvfb), saves
  no thumbnail, replaces the old file instead of leaving a dated backup, and records FreeCAD's exit code and
  last stderr line in the manifest if it fails. The document has 59 objects in three groups (frame,
  accessories, gear), coloured like the renders.
- **Small stuff:** a leftover of the template generator decided the arm fairings' colour by comparing this
  frame's name with another frame's (always false, so always sand: now it simply says sand); the arm
  study's label carried a stale name; the deprecated `Solid.make_loft` became `Solid.loft` (same geometry).
- **A claim the code does not back:** an earlier description promised "360-degree motor rings". The
  collars are open where the arm comes in (they have to be), so this README calls them collars.
- **The skis sat on the motor screw heads.** The round 23 mm pocket on top of each ski did not reach the
  motor's M3 screw heads (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the
  motor's axis): 83.8 mm³ of TPU per ski overlapped them, which the checks could not see. The heads are now
  modelled (`gear.screw_heads`), so every printed part is checked against them, and every ski carries a pocket
  for each head (12.4 g instead of 12.5 g).

![From below: the open belly skirt and the four TPU skis](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen badger check`, everything passes:

- **Skeleton 38/38:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it (stack, arm clamps, standoffs, motors); the props clear each other (38.6 mm
  between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the
  ESC, FC, receiver, VTX, the camera's 20-45° sweep, the battery, the capacitor and the GPS all fit; the
  narrowest carbon web is 3.28 mm on the floor, 2.98 mm on the clamp plate, 2.40 mm on the deck and
  3.96 mm on both arms (limit 2.0); mass 248.5 g carbon + 7.5 g standoffs (limit 290 g).
- **Printed parts 13/13**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four skis (all at Z = −22.0), and everything else is at least
  10 mm higher (the lowest is the belly skirt, 17.0 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **32 passed** in about 15 s. They cover the arm study,
  the sandwich stack-up, the mirror symmetry of the skeleton and the armor, the arm cut list, prop and
  antenna clearances, the stance, every check above (one test per printed part), the manifest against the
  code, the export file set (nothing missing, nothing stale), the FreeCAD document's label, the gallery's
  links and this frame's `frame.json`.
- Lint: `ruff check` and `ruff format --check`: clean.

The whole check takes about 15 seconds. A full rebuild (check, analyse, export with FreeCAD, render) took
89 s on a machine busy with a dozen other builds.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the number in
the table. "Measured" is what the latest run found, in the print orientation.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | Prints |
|---|---:|---:|---:|---|
| `fuselage_top` | 2800 / 2267 | 520 / 516 | 9 % / 1.4 % | standing on its rim |
| `belly_tub` | 1500 / 50 | 180 / 0 | 9 % / 1.4 % | sole-down |
| `tail_unit` | 350 / 8 | 220 / 10 | 8 % / 0.6 % | flat base down |
| `arm_fairing` | 2200 / 953 | 140 / 0 | 8 % / 0.0 % | on its open underside |
| `motor_pod` | 260 / 146 | 60 / 0 | 6 % / 0.4 % | on its lower rim |
| `landing_leg` (ski) | 200 / 17 | 120 / 13 | 6 % / 0.5 % | on its side, profile flat |
| `nose_bumper` | 450 / 0 | 120 / 0 | 6 % / 0.0 % | on its back face |
| `roof_rail` | 120 / 0 | 80 / 0 | 6 % / 0.0 % | on its side |
| `camera_cradle` | 15 / 1 | 15 / 6 | 6 % / 0.0 % | base down |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.3 % | flat |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 2.5 % | base down |
| `cap_cradle` | 60 / 29 | 60 / 0 | 6 % / 2.0 % | base down |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top face down |

The top shell is the one to watch: its roof is a 2267 mm² bridge and its overhang sits 4 mm² under its
limit. Every part fits a 220 mm bed; the largest, the top shell and the belly skirt, are 166 mm long.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (all plates and arms) | **248.7** |
| Standoffs (aluminium, weighed on the solids by the check) | 7.5 |
| Printed armor and TPU, if printed solid (an upper bound) | **≤ 239.2** |

Of the printed mass, PETG/ASA is ≤ 131.8 g and TPU ≤ 107.4 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed parts will be lighter.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 3.0 mm | 1 | 39.5 g |
| `clamp_plate` | 2.0 mm | 1 | 14.3 g |
| `top_deck` | 2.5 mm | 1 | 13.9 g |
| `arm_front` | 8.0 mm | 2 | 45.6 g |
| `arm_rear` | 8.0 mm | 2 | 44.9 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top shell | PETG/ASA, sand | 1 | 39.2 g |
| `belly_tub` | Belly skirt | PETG/ASA, near-black | 1 | 18.6 g |
| `tail_unit` | Antenna tail unit (GPS and SMA) | PETG/ASA, sand | 1 | 10.0 g |
| `arm_fairing` | Arm fairing | PETG/ASA, sand | 4 | 12.6 g |
| `motor_pod` | Motor bumper collar | TPU 95A, orange | 4 | 10.5 g |
| `landing_leg` | Landing ski | TPU 95A, dark grey | 4 | 12.4 g |
| `nose_bumper` | Heavy nose bumper (the bull-bar) | TPU 95A, near-black | 1 | 4.9 g |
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
  extruded). Two front arms and two rear arms, all 8 mm; flip one of each pair over for the left side. The
  narrowest web anywhere is 2.40 mm (on the deck). 8 mm carbon is a serious cut: check that your supplier
  stocks it and can hold the motor slots.
- **Print files** in `exports/print/` are already in their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed.
- **No supports** anywhere: every bridge and overhang is in the table above. Bridges were computed from the
  geometry, not proven on a printer; print the top shell first and look at its roof.
- **Clearances:** the armor keeps 0.35 mm off the carbon and its shell walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shells, fairings, rails, tail unit and cradles; TPU 95A for the motor
  collars, skis, bull-bar, battery pad and camera shims.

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
7. The four skis under the motors, pointing fore and aft.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive, and a basher invites you to fly
> where there is stuff to hit. Charge and store LiPo and Li-ion packs in a fire-safe bag, never leave them
> charging unattended, and retire puffy ones (and any pack that has been through a hard crash). The VTX sits
> inside the hull: do not run it at full power on the ground. Check your local rules before you go looking
> for the horizon.

## Rebuild it

Everything is generated from the Python in `src/badger/`. From this directory:

```sh
uv sync --frozen
uv run --frozen badger check         # skeleton, printed parts, stance: about 15 s
uv run --frozen badger analyse       # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen badger export   # cut, print, assembly files
xvfb-run -a uv run --frozen badger render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`badger all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_3mm_x1, clamp_plate_2mm_x1, top_deck_2.5mm_x1,
                arm_front_8mm_x2, arm_rear_8mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 13 printed parts, in their print orientation
  assembly/     badger_frame.step/.stl, badger_complete.step/.stl, Badger-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, cut_sheet.png, accessories.png, parts/ (each printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size and hardware
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **How the armor is held.** The model gives screw holes to the cradles and the VTX tray only. The top
  shell and the belly skirt meet at the parting line without bosses, and the skis, rails, bull-bar and tail
  unit have no holes at all: the model does not say what holds them. Bond, tape or tie them, and tell us
  what worked.
- **Rush Tank Max Solo:** a class envelope, not a drawing. Test-fit it.
- **VTX heat** inside the hull: there is no thermal analysis. Do not run full power on the ground.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction. The TPU collars and skis
  will soften a hit; there is no impact analysis.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
