# Fastback 7"

**A 7-inch long-range quad with the silhouette of a GT supercar: a low crimson fastback body with side gills,
a pearl-silver chin splitter, a rear wing on twin swept pylons, silver arm fairings, and the Armor Line's
replaceable 6 mm carbon arms clamped in a sandwich underneath, spread wide like a supercar's track.**

![Fastback 7", assembled, from the front](exports/renders/hero.png)

Fastback is the Armor Line's grand tourer. Next to Blizzard and Hawk, the two siblings built from the same
copy of the line's template, it keeps its props furthest from the body, and it is the one wearing a wing. Every check passes: skeleton **39/39**,
printed parts **12/12** (each **7/7**), no clashes between printed parts, stance **1/1**. Tests: **16 passed**.

It is named for the body style: one unbroken roofline from the brow to the tail, no step for a boot.

## At a glance

| | |
|---|---|
| Class | 7" long range, GT-supercar styling, part of the Armor Line |
| Layout | wide X: motors at (±111, ±103), wider than long |
| Wheelbase | 302.9 mm (front-right to rear-left) |
| Props | 7" (177.8 mm), 28.2 mm between the closest tips; the nearest disc stays 6.0 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3 (ESC 46 × 44.5, FC 42 × 40) |
| Skeleton | 2.5 mm bottom plate + four replaceable 6 mm arms + 2 mm clamp plate, 2 mm deck on six M3 standoffs |
| Arms | tapered 25 mm at the clamp to 15 mm at the motor; 870 N up and 2179 N sideways before the carbon gives |
| Carbon mass | 199.7 g carbon (bottom 32.9 + clamp 14.3 + deck 11.1 + arms 2 × 35.6 + 2 × 35.1) + 7.3 g aluminium standoffs |
| Printed shell | 12 part designs, 22 pieces (20 in the assembly), ≤ 184.3 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), one SMA in the wing's turret, one lollipop |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four hollow TPU landing pods; the belly rides 12.4 mm above the ground |
| Checks | skeleton 39/39, printed parts 12/12 (7/7 each), no clashes, stance 1/1, pytest 16 passed |

## What it is

- Layout **wide X**, wheelbase **302.9 mm**, props **7"** (closest tips **28.2 mm** apart), motors
  **2806.5 / 2807** (slots for 16 × 16 and 19 × 19 M3).
- Skeleton: a **2.5 mm** bottom plate, four replaceable **6.0 mm** arms (front and rear are different plates,
  their roots each stop 1 mm short of the centre lines), a **2.0 mm** clamp plate and a **2.0 mm** deck on
  six M3 standoffs.
- Arm strength (Euler-Bernoulli beam, E = 60 GPa, 600 MPa): **870 N** up, **2179 N** sideways, stiffness
  **55.5 N/mm**, first bending mode **146 Hz**, with **16.4 g** of free arm out past the clamp.
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in the
  tail tray, a **19-22 mm** camera (20-45° tilt, TPU shims for 19 mm included), a Ø13 × 27 capacitor, the
  **SMA lollipop** outside every prop disc, and a 6S LiPo or 6S2P 21700 pack on the deck.

## The idea behind the style

A front-engined grand tourer, not a race car with a number on the door. No particular car was copied, only
the character: long, low, red, and a wing that means it.

- **Crimson body, pearl-silver aero.** The fuselage is crimson; everything that works the air (the chin
  splitter, the rear wing, the four arm fairings) is pearl silver; the belly tub and the motor bumpers are
  graphite.
- **A smooth flank, not a stepped one.** Every fuselage section runs a vertical skirt to 22 % of its height,
  then the flank tucks in gently (96 % of the width at 55 % of the height, 86 % at 82 %) before the crown.
  Hawk, on the same template, steps in hard instead; Fastback rolls.
- **The fastback roofline.** The crown runs flat and unbroken from 48 mm ahead of the stack to 62 mm behind
  it, then falls away 19.5 mm over the last 26 mm into a cut tail that carries the wing. The body is 72.4 mm
  wide, 166.4 mm long and 35.5 mm tall from the waist seam to the deck.
- **Gills.** Five louvers on each flank over the ESC and FC, four cooling slots over the VTX in the tail.
- **The chin splitter** is a 53 mm wide, 3.7 mm thick silver plate with two 11 mm cheek fins, reaching
  7.8 mm past the nose and riding at the bottom plate's level, well below the camera window. It is its own
  part, cut clear of the shell, the belly and the carbon.
- **The rear wing** stands on two swept-back pylons behind the battery: a 68 × 16 × 4 mm plank 19 mm above
  the deck, with 3 mm end plates (70 mm across them). Its centre turret carries the SMA, raked back 35°; from
  12 mm up the antenna's axis onward, nothing of the wing comes within 15 mm of it. The plank's underside sits
  22.9 mm above the top of the props' height band.
- **Wide X.** Every motor sits further out (111 mm) than forward or back (103 mm), which gives the
  largest body clearance of the three: 6.0 mm between the nearest prop disc and the fuselage.

![The crimson GT body, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
other envelope.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; the same envelope Swift uses for an F405 V4 class board |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the bottom plate behind the clamp plate |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Capacitor | Ø13 × 27 | across the frame, in a cradle on the clamp plate ahead of the stack |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the wing turret's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 heads Ø5.5 × 3 | under the arm, swept along their slots; the landing gear has a pocket for each |

No GPS on this one: Fastback is the plain long-range variant of the template (Blizzard and Hawk carry an M10).
**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope comes from a seller's
listing, not a manufacturer drawing.

## Design decisions and why

- **Replaceable arms in a sandwich.** Four separate 6 mm arms, each clamped between the 2.5 mm bottom plate
  and the 2 mm clamp plate by two M3 bolts: one through the 30.5 stack, one dedicated bolt 36 mm out along
  the arm. A crash costs an arm, not a frame.
- **Two arm plates.** The motors are symmetric front to back, but the clamp plate is not (it reaches 38.5 mm
  forward and 35.5 mm back), so the rear arms have a shorter root: `arm_front` and `arm_rear`, two of each,
  the left-hand ones being the same plates turned over.
- **The arm is a stress-matched taper.** Full 25 mm width out to the clamp's edge, then a straight taper to
  15 mm: as strong upward as a full-width 25 mm arm (870 N either way) at two thirds of its mass (16.4 g
  against 24.0 g).
- **A 28 mm bay** between the clamp plate and the deck for the stack; the VTX sits lower, on the bottom plate
  behind the clamp plate.
- **Everything hangs off one seam.** The fuselage stands on the waist seam (Z = 5.0), the belly tub closes up
  to 0.35 mm below it; each shell prints standing on that rim or on its sole.
- **Landing pods, not legs.** Each motor stands on a hollow, flared TPU pod (Ø27 mm at the foot, Ø37.2 mm
  at the top, with a pocket for each of the motor's four screw heads) that prints standing on its 289 mm²
  foot ring with no bridges and no overhangs.

### The props and the body

Fastback is not on a round true-X grid, so there is no wheelbase sweep; the study measures the layout it has
(from `exports/analysis/studies.txt`): the closest prop tips are **28.2 mm** apart (the front and rear prop on
each side; the limit is 25), and slicing the fuselage at the props' height band puts the nearest disc
**6.0 mm** off the shell (the limit is 2.5).

### The arm study

A 6 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor, prop and bumper at the tip). k is the tip stiffness, F the tip load at which the
arm reaches its strength, f1 the first bending frequency:

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6 mm | 13.5 | 41.0 | 223.2 | 487 | 1137 | 126 |
| uniform 18 mm, 6 mm | 17.3 | 52.7 | 474.4 | 627 | 1880 | 142 |
| uniform 25 mm, 6 mm | 24.0 | 73.2 | 1271.1 | 870 | 3626 | 165 |
| taper 25 -> 15 mm, 5 mm | 13.6 | 32.1 | 418.3 | 604 | 1816 | 112 |
| **taper 25 -> 15 mm, 6 mm (Fastback)** | **16.4** | **55.5** | **501.9** | **870** | **2179** | **146** |

## What the checks found and fixed

The honest part. The v1.1 pass went looking for trouble, found real problems and added two checks:

- **The rear arms were never cut.** The exporter wrote one arm file, `arm_front_6mm_x4`: four copies of the
  front arm. The rear arms have a shorter root (56.4 mm² less carbon), and a front arm turned round into a
  rear slot pokes up to 3 mm further back, straight into the VTX tray (134 mm³ of overlap). Now there are two
  cut files, `arm_front_6mm_x2` and `arm_rear_6mm_x2`, and a new skeleton check proves that every arm on the
  quad is one of the cut files. The manifest's carbon mass drops from 200.7 g to 199.7 g accordingly.
- **The bottom plate's files had the wrong name.** The manifest promised `bottom_plate_2.5mm_x1`, but
  `Path.with_suffix` read ".5mm_x1" as a file extension and wrote `bottom_plate_2.dxf`. Suffixes are now
  appended, and a test checks that every file the manifest names exists.
- **No FreeCAD document.** The old exports shipped without one: the export only built the `.FCStd` when FreeCAD
  was configured, and FreeCAD under Xvfb can abort with "Could not initialize GLX". The v1.0 fix is ported (no
  GL integration, no thumbnail, the old file removed before saving, exit code and stderr in the manifest on
  failure). `Fastback-7inch.FCStd` now ships, grouped and coloured, licensed CERN-OHL-S-2.0 in its own
  metadata.
- **Gear against gear.** Nothing used to check the electronics against each other; a new check does (it caught
  an action camera sitting inside Hawk's battery). Fastback was already clean.
- **Template leftovers.** The arm fairings' colour was picked by `"accent" if "fastback" in ("fastback",)`,
  the gallery's explode table listed parts from sibling frames, and unused imports hid behind `noqa`. All gone;
  the geometry is unchanged.
- **The landing pods sat on the motor screw heads.** The motor's M3 screws come up through the arm, and their
  heads (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the motor's axis) sat
  inside each pod's top: 274.2 mm³ of TPU per corner, which the checks could not see. The heads are now
  modelled (`gear.screw_heads`), so every printed part is checked against them, and each pod carries four head
  pockets. Its top grew from 16.8 to 18.6 mm in radius to keep a wall round them (as on Comet), so a pod now
  weighs 11.0 g instead of 9.1 g. It prints sole-down, so the pockets open upward and bridge nothing.

![From below: the belly tub and the four landing pods](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen fastback check`, everything passes:

- **Skeleton 39/39:** every part is one valid solid and no two overlap; every bolt (stack, clamp, standoffs,
  motors) has its hole with a wall round it; the props clear each other (28.2 mm between the closest tips) and
  the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, FC, receiver,
  VTX, the camera's 20-45° sweep, the battery and the capacitor all fit the skeleton and clear each other;
  each arm is one of the cut files; the narrowest carbon webs are 3.28 mm (bottom plate), 2.98 mm (clamp
  plate), 2.40 mm (deck) and 3.96 mm (both arms), against a 2.0 mm limit; the skeleton weighs 199.7 g of
  carbon plus 7.3 g of standoffs (limit 245 g).
- **Printed parts 12/12**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs (plus 2.5 mm); lies on a flat face; fits a 220 mm bed; prints
  without supports within its declared limits; no more than its allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four pods (Z = −16.0) and everything else is at least 10 mm higher;
  the lowest is the belly, 12.4 mm up.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **16 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

On this machine the full check takes about 20 seconds, the test suite about 15, the export (with FreeCAD)
about 20 and the renders about 45.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows 5 mm² over) and what share
of its surface may read thinner than 0.9 mm. Measured values from the latest run:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 1953 (2800) | 308 (520) | 0.8 % (9 %) |
| `belly_tub` | 50 (1500) | 0 (180) | 1.4 % (9 %) |
| `tail_unit` | 937 (1600) | 35 (520) | 0.0 % (8 %) |
| `arm_fairing` | 1035 (2200) | 0 (140) | 0.0 % (8 %) |
| `motor_pod` | 144 (260) | 0 (60) | 0.8 % (6 %) |
| `landing_leg` | 0 (180) | 0 (120) | 0.0 % (6 %) |
| `front_splitter` | 0 (120) | 0 (120) | 0.6 % (6 %) |
| `camera_cradle` | 1 (15) | 6 (15) | 0.0 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 2.5 % (6 %) |
| `cap_cradle` | 29 (60) | 0 (60) | 2.0 % (6 %) |
| `camera_shim`, `battery_pad` | 0 (0) | 0 (0) | ≤ 0.9 % (6 %) |

The limits are the Armor template's defaults and generous; the measured column is the one to read. The
wing's 937 mm² are the plank spanning its two pylons: print the wing upright, as exported, and watch that
bridge. The fuselage's are the flat ceilings of its inner bays, the arm fairings' the roof of the wire
channel.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (bottom 2.5 mm + 4 arms 6 mm + clamp 2 mm + deck 2 mm) | 199.7 |
| Standoffs (6 × aluminium M3) | 7.3 |
| Printed shell and TPU, if printed solid | ≤ 184.3 |

Of the printed mass, PETG/ASA is ≤ 107.8 g and TPU ≤ 76.5 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 32.9 g |
| `clamp_plate` | 2.0 mm | 1 | 14.3 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 6.0 mm | 2 | 35.6 g |
| `arm_rear` | 6.0 mm | 2 | 35.1 g |

## Parts

| Part | What it is | Material | Qty | Mass each, solid | Prints |
|---|---|---|---:|---:|---|
| `fuselage_top` | upper fuselage | PETG/ASA, crimson | 1 | 35.0 g | standing on its bottom rim |
| `belly_tub` | belly tub | PETG/ASA, graphite | 1 | 16.7 g | sole-down |
| `tail_unit` | rear wing with SMA turret | PETG/ASA, pearl silver | 1 | 14.0 g | upright, on its base |
| `arm_fairing` | arm cover with wire channel | PETG/ASA, pearl silver | 4 | 8.3 g | on its rim |
| `motor_pod` | motor bumper | TPU 95A, graphite | 4 | 5.4 g | on its rim |
| `landing_leg` | landing pod | TPU 95A, black | 4 | 11.0 g | standing on its foot ring |
| `front_splitter` | chin splitter | PETG/ASA, pearl silver | 1 | 3.2 g | flat |
| `camera_cradle` | camera cradle | PETG/ASA | 1 | 1.9 g | flat |
| `camera_shim` | shim for a 19 mm camera | TPU 95A | 2 | 0.3 g | on its face (only for 19 mm cameras) |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g | flat |
| `cap_cradle` | capacitor cradle | PETG/ASA | 1 | 0.9 g | flat |
| `battery_pad` | battery pad | TPU 95A | 1 | 10.3 g | flat |

Every part's notes are in `exports/manifest.json`; each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: the body lifted off the sandwich](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 2.5 mm bottom plate, the 2 mm clamp plate, the 2 mm deck, two front arms and two rear
  arms (6 mm) from `exports/cnc/*.dxf`. The STEP and STL files are the same faces, extruded. The left-hand
  arms are the same plates turned over. Front and rear arms look alike but are not interchangeable: label
  them.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 220 mm bed (the fuselage is 166 mm long).
- **Fit:** every printed part keeps 0.35 mm off the carbon; the case walls are 1.8 mm.
- **No supports** anywhere: every bridge and overhang is in the table above, computed from the geometry, not
  proven on a printer. Print the wing first.
- **Materials:** PETG or ASA for the body, the aero parts and the brackets, TPU 95A for the bumpers, pods,
  pads and shims.

## Assembly

1. Bottom plate down. Camera cradle (2 × M2) and VTX tray (4 × M2) go on from below.
2. Lay the four arms in, roots together, front plates at the front. Clamp plate on top; the four stack bolts
   and the four arm bolts clamp the sandwich.
3. Stack standoffs on the clamp plate, rear standoffs on the bottom plate. ESC, FC, receiver. Capacitor into
   its cradle on the clamp plate (4 × M2), zip tie through the tunnel.
4. VTX into its tray. Camera into its cradle (a 19 mm camera with the two shims), side screws M2.
5. Slide each TPU bumper up over its motor pad from below (its notch takes the arm), motor on top. Each
   landing pod goes under its motor.
6. Belly tub from below, the splitter under the nose, then the arm fairings (wires into the channels) and the
   fuselage from above. Deck on the standoffs, battery pad on the deck.
7. The SMA through the wing's turret, the wing onto the tail behind the battery.

The model seats the pods, fairings, splitter, body and wing with clearance but does not model how they are
held: plan on a drop of glue, a zip tie or double-sided tape, and test it before you fly.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo (and Li-ion)
> packs in a fire-safe bag, never charge unattended, retire puffy ones. The VTX lives in a closed tail bay:
> do not run it at full power on the ground. The wing is styling, not downforce: fly it like any other 7-inch,
> and check your local rules before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/fastback/`. From this directory:

```sh
uv sync --frozen
uv run --frozen fastback check          # skeleton, printed parts, stance: about 20 seconds
uv run --frozen fastback analyse        # tip gap, body clearance and the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen fastback export   # cut, print, assembly files
xvfb-run -a uv run --frozen fastback render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`fastback all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_6mm_x2,
                arm_rear_6mm_x2: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     fastback_frame.step/.stl, fastback_complete.step/.stl, Fastback-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, parts/ (each part on the bed), accessories.png (all of them)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon and printed parts with mass and size
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **The wing's bridge:** 937 mm² under the plank, computed, not printed. If your printer sags it, print the
  plank face-down and glue it to the pylons.
- **Rush Tank Max Solo:** the envelope comes from a seller's listing. Test-fit it.
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **The arms** are statics (an Euler-Bernoulli beam), not a crash test.
- **Fasteners** for the pods, fairings, splitter, body and wing are not modelled.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
