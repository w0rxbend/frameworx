# Hawk 7"

**A 7-inch cinema deadcat in a titanium-silver studio shell: front props pushed wide and out of the way, a
pad for an action camera on the nose, teal accents, four ski legs, and the Armor Line's replaceable 6 mm
arms clamped in a carbon sandwich underneath.**

![Hawk 7", assembled, from the front](exports/renders/hero.png)

Hawk is the Armor Line's camera ship. It flies the FPV camera in the nose and carries an action camera on top
of it, so the layout is a deadcat: the front motors sit wider than the rear ones. Every check passes:
skeleton **41/41**, printed parts **13/13** (each **7/7**), no clashes between printed parts, stance
**1/1**. Tests: **16 passed**.

A hawk hangs in the wind and watches. That is the job description.

## At a glance

| | |
|---|---|
| Class | 7" cinema carrier, deadcat layout, part of the Armor Line |
| Layout | deadcat: front motors at (±118, 97), rear at (±105.5, −110) |
| Wheelbase | 304.6 mm (front-right to rear-left) |
| Props | 7" (177.8 mm), 29.6 mm between the closest tips; the nearest disc stays 3.5 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3 (ESC 46 × 44.5, FC 42 × 40) |
| Skeleton | 2.5 mm bottom plate + four replaceable 6 mm arms + 2 mm clamp plate, 2 mm deck on six M3 standoffs |
| Arms | tapered 25 mm at the clamp to 15 mm at the motor; 859 N up and 2152 N sideways before the carbon gives |
| Carbon mass | 200.7 g carbon (bottom 32.9 + clamp 14.3 + deck 11.1 + arms 2 × 36.0 + 2 × 35.2) + 7.3 g aluminium standoffs |
| Printed shell | 13 part designs, 24 pieces (22 in the assembly), ≤ 186.3 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), one SMA, one lollipop on the tail pod |
| Navigation | M10 GPS in the tail pod |
| Cameras | analog 19-22 mm FPV camera in the nose (20-45° tilt) + an action camera up to 38 × 26 × 30 mm on top |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four TPU ski legs; the belly rides 16.0 mm above the ground |
| Checks | skeleton 41/41, printed parts 13/13 (7/7 each), no clashes, stance 1/1, pytest 16 passed |

## What it is

- Layout **deadcat**, wheelbase **304.6 mm**, props **7"** (closest tips **29.6 mm** apart), motors
  **2806.5 / 2807** (slots for 16 × 16 and 19 × 19 M3).
- Skeleton: a **2.5 mm** bottom plate, four replaceable **6 mm** arms (front and rear are different plates,
  their roots each stop 1 mm short of the centre lines), a **2.0 mm** clamp plate and a **2.0 mm** deck on
  six M3 standoffs.
- Arm strength (Euler-Bernoulli beam, E = 60 GPa, 600 MPa): **859 N** up, **2152 N** sideways, stiffness
  **53.4 N/mm**, first bending mode **143 Hz**, with **16.6 g** of free arm out past the clamp.
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in the
  tail tray, a **19-22 mm** camera (20-45° tilt, TPU shims for 19 mm included), a Ø13 × 27 capacitor, the
  **SMA lollipop** outside every prop disc, an **M10 GPS**, an **action camera** on the nose pad, and a 6S
  LiPo or 6S2P 21700 pack on the deck.

## The idea behind the style

A cinema rig should look like a camera, not a race car: calm, metallic, precise. No particular product was
copied, only the studio-equipment character.

- **Titanium silver, graphite, one teal line.** The shell and arm fairings are silver, the belly tub and the
  motor bumpers graphite, and a teal accent strip runs along each flank.
- **A two-tier section.** Every fuselage section runs a vertical lower wall to 45 % of its height, steps in to
  90 % of the width at 56 %, rises as a second near-vertical wall to 84 % (at 88 % of the width), then bevels
  into the crown. Read from the side, it is a body with a shelf: the lower tier wraps the electronics, the
  upper tier carries the deck.
- **72.4 mm wide, 166.4 mm long, 35.5 mm tall** from the waist seam to the deck. The crown runs flat over
  the deck, then the nose drops 9 mm over 23 mm and dives to the tip around the camera window.
- **A deadcat for the camera's sake.** The front motors sit 12.5 mm further out than the rear ones and the
  rear ones 13 mm further back than the front ones: the classic way to push the front props out to the sides
  of the camera's view. The camera's field of view is not modelled, so how much prop you still see depends on
  your lens and tilt.
- **Everything that wants sky lives in the tail pod:** the M10 GPS in a pocket on top, the SMA raked back 35°.
- **Ski legs.** Each motor stands on a tapered TPU pylon with a ski sole, aligned with the direction of
  flight. The belly rides 16 mm up (Blizzard rides at 14 mm, Fastback at 12.4).

![The titanium-silver shell, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
other envelope.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; the same envelope Swift uses for an F405 V4 class board |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the bottom plate behind the clamp plate |
| FPV camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Action camera | 38 × 26 × 30 | on a TPU pad on the nose; a box, not any particular product: measure yours |
| Capacitor | Ø13 × 27 | across the frame, in a cradle on the clamp plate ahead of the stack |
| GPS | 25 × 25 × 8 | an M10 module in the tail pod's top pocket |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the tail pod's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 heads Ø5.5 × 3 | under the arm, swept along their slots; the landing gear has a pocket for each |

**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope comes from a seller's
listing, not a manufacturer drawing.

## Design decisions and why

- **Replaceable arms in a sandwich.** Four separate 6 mm arms, each clamped between the 2.5 mm bottom plate
  and the 2 mm clamp plate by two M3 bolts: one through the 30.5 stack, one dedicated bolt 36 mm out along
  the arm. A crash costs an arm, not a frame.
- **Two arm shapes, the same length.** On a deadcat the front and rear arms point in different directions,
  so they are different plates (`arm_front`, `arm_rear`, two of each; the left-hand ones are the same plates
  turned over). The two still come out almost exactly as long (152.8 and 152.4 mm), so one arm study
  covers both.
- **The arm is a stress-matched taper.** Full 25 mm width out to the clamp's edge, then a straight taper to
  15 mm: as strong upward as a full-width 25 mm arm (859 N either way) at two thirds of its mass (16.6 g
  against 24.4 g).
- **A 28 mm bay** between the clamp plate and the deck for the stack; the VTX sits lower, on the bottom plate
  behind the clamp plate.
- **Everything hangs off one seam.** The fuselage stands on the waist seam (Z = 5.0), the belly tub closes up
  to 0.35 mm below it; each shell prints standing on that rim or on its sole.
- **The action camera rides 1 mm ahead of the battery.** Its pad lies 0.35 mm above the deck plane, over the
  front of the crown where the nose starts to fall, and the camera's back face clears the 85 mm battery
  envelope by 1 mm (see the fixes below).

### The props and the body

Hawk is not on a round true-X grid, so there is no wheelbase sweep; the study measures the layout it has
(from `exports/analysis/studies.txt`): the closest prop tips are **29.6 mm** apart (the front and rear prop on
each side; the limit is 25), and slicing the fuselage at the props' height band puts the nearest disc
**3.5 mm** off the shell (the limit is 2.5).

### The arm study

A 6 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor, prop and bumper at the tip). k is the tip stiffness, F the tip load at which the
arm reaches its strength, f1 the first bending frequency:

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6 mm | 13.6 | 39.5 | 214.9 | 481 | 1123 | 124 |
| uniform 18 mm, 6 mm | 17.5 | 50.7 | 456.6 | 619 | 1856 | 139 |
| uniform 25 mm, 6 mm | 24.4 | 70.5 | 1223.4 | 859 | 3580 | 162 |
| taper 25 -> 15 mm, 5 mm | 13.8 | 30.9 | 402.6 | 597 | 1793 | 109 |
| **taper 25 -> 15 mm, 6 mm (Hawk)** | **16.6** | **53.4** | **483.1** | **859** | **2152** | **143** |

## What the checks found and fixed

The honest part. The v1.1 pass added two checks and found real problems:

- **The action camera sat 4.5 mm inside the battery.** Nothing checked the electronics against each other,
  and the 38 × 26 × 30 action-camera envelope overlapped the front of the 85 mm battery envelope by 5130 mm³.
  A new skeleton check, "electronics, battery and motors clear each other", now runs on Hawk, Blizzard and
  Fastback. On Hawk it failed, so the action camera and its pad moved 5.5 mm forward; the camera's back face
  now clears the battery by 1 mm.
- **The "shoe" was a pad all along.** Its code drew two side cheeks, but the camera pocket cut them away
  completely; what printed was always a 34 × 17.5 × 4.6 mm TPU riser. The code and the docs now say pad
  (same geometry, same 3.3 g).
- **The bottom plate's files had the wrong name.** The manifest promised `bottom_plate_2.5mm_x1`, but
  `Path.with_suffix` read ".5mm_x1" as a file extension and wrote `bottom_plate_2.dxf`. Suffixes are now
  appended, and a test checks that every file the manifest names exists.
- **Arms by special case.** Hawk already cut its front and rear arms separately, but only because the exporter
  special-cased deadcats. The geometry now declares two plates of each for every layout (on Blizzard and
  Fastback the rear arms were simply missing from the cut files), and a new check proves every arm on the
  quad is one of the cut files.
- **No FreeCAD document.** The old exports shipped without one: the export only built the `.FCStd` when FreeCAD
  was configured, and FreeCAD under Xvfb can abort with "Could not initialize GLX". The v1.0 fix is ported (no
  GL integration, no thumbnail, the old file removed before saving, exit code and stderr in the manifest on
  failure). `Hawk-7inch.FCStd` now ships, grouped and coloured, licensed CERN-OHL-S-2.0 in its own metadata.
- **Template leftovers.** The action camera was called by a brand name in the code (the envelope is not that
  product), the gallery's explode table listed parts from sibling frames, and the package description promised
  "twin skis" on a quad that stands on four. All gone.
- **The skis sat on the motor screw heads.** The round 23 mm pocket on top of each ski did not reach the
  motor's M3 screw heads (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the
  motor's axis): 85 to 87 mm³ of TPU per ski overlapped them, which the checks could not see. The heads are
  now modelled (`gear.screw_heads`), so every printed part is checked against them, and every ski carries a
  pocket for each head (11.6 g instead of 11.7 g).

![From below: the belly tub and the four ski legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen hawk check`, everything passes:

- **Skeleton 41/41:** every part is one valid solid and no two overlap; every bolt (stack, clamp, standoffs,
  motors) has its hole with a wall round it; the props clear each other (29.6 mm between the closest tips) and
  the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, FC, receiver,
  VTX, the camera's 20-45° sweep, the battery, the capacitor, the GPS and the action camera all fit the
  skeleton and clear each other; each arm is one of the cut files; the narrowest carbon webs are 3.28 mm
  (bottom plate), 2.98 mm (clamp plate), 2.40 mm (deck) and 3.96 mm (both arms), against a 2.0 mm limit; the
  skeleton weighs 200.8 g of carbon plus 7.3 g of standoffs (limit 250 g; measured on the solids, so it
  differs from the manifest's 200.7 g by rounding).
- **Printed parts 13/13**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs (plus 2.5 mm); lies on a flat face; fits a 220 mm bed; prints
  without supports within its declared limits; no more than its allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four ski legs (Z = −20.0) and everything else is at least 10 mm
  higher; the lowest is the belly, 16.0 mm up.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **16 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

On this machine the full check takes about 20 seconds, the test suite about 15, the export (with FreeCAD)
about 25 and the renders about 40.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows 5 mm² over) and what share
of its surface may read thinner than 0.9 mm. Measured values from the latest run:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 1937 (2800) | 308 (520) | 0.4 % (9 %) |
| `belly_tub` | 51 (1500) | 0 (180) | 1.1 % (9 %) |
| `tail_unit` | 2 (350) | 10 (220) | 0.1 % (8 %) |
| `arm_fairing` | 1057 (2200) | 0 (140) | 0.0 % (8 %) |
| `motor_pod` | 144 (260) | 0 (60) | 0.6 % (6 %) |
| `landing_leg` | 18 (200) | 13 (120) | 0.6 % (6 %) |
| `action_shoe` | 0 (120) | 0 (80) | 0.0 % (6 %) |
| `side_accent` | 0 (0) | 0 (0) | 0.0 % (6 %) |
| `camera_cradle` | 1 (15) | 6 (15) | 0.0 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 2.5 % (6 %) |
| `cap_cradle` | 29 (60) | 0 (60) | 2.0 % (6 %) |
| `camera_shim`, `battery_pad` | 0 (0) | 0 (0) | ≤ 0.9 % (6 %) |

The limits are the Armor template's defaults and generous; the measured column is the one to read. The
fuselage's bridges are the flat ceilings of its inner bays, the arm fairings' the roof of the wire channel.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (bottom 2.5 mm + 4 arms 6 mm + clamp 2 mm + deck 2 mm) | 200.7 |
| Standoffs (6 × aluminium M3) | 7.3 |
| Printed shell and TPU, if printed solid | ≤ 186.3 |

Of the printed mass, PETG/ASA is ≤ 104.1 g and TPU ≤ 82.2 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 32.9 g |
| `clamp_plate` | 2.0 mm | 1 | 14.3 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 6.0 mm | 2 | 36.0 g |
| `arm_rear` | 6.0 mm | 2 | 35.2 g |

## Parts

| Part | What it is | Material | Qty | Mass each, solid | Prints |
|---|---|---|---:|---:|---|
| `fuselage_top` | upper fuselage | PETG/ASA, titanium silver | 1 | 34.9 g | standing on its bottom rim |
| `belly_tub` | belly tub | PETG/ASA, graphite | 1 | 17.2 g | sole-down |
| `tail_unit` | tail pod (GPS + SMA) | PETG/ASA, titanium silver | 1 | 11.3 g | on its base |
| `arm_fairing` | arm cover with wire channel | PETG/ASA, titanium silver | 4 | 8.4 g | on its rim |
| `motor_pod` | motor bumper | TPU 95A, graphite | 4 | 5.4 g | on its rim |
| `landing_leg` | ski landing leg | TPU 95A, black | 4 | 11.6 g | on its side |
| `action_shoe` | action-camera pad | TPU 95A, graphite | 1 | 3.3 g | flat |
| `side_accent` | side accent strip | PETG/ASA, teal | 2 | 0.7 g | flat |
| `camera_cradle` | camera cradle | PETG/ASA | 1 | 1.9 g | flat |
| `camera_shim` | shim for a 19 mm camera | TPU 95A | 2 | 0.3 g | on its face (only for 19 mm cameras) |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g | flat |
| `cap_cradle` | capacitor cradle | PETG/ASA | 1 | 0.9 g | flat |
| `battery_pad` | battery pad | TPU 95A | 1 | 10.3 g | flat |

Every part's notes are in `exports/manifest.json`; each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: the shell lifted off the sandwich](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 2.5 mm bottom plate, the 2 mm clamp plate, the 2 mm deck, two front arms and two rear
  arms (6 mm) from `exports/cnc/*.dxf`. The STEP and STL files are the same faces, extruded. The left-hand
  arms are the same plates turned over. Front and rear arms are not interchangeable: label them.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 220 mm bed (the fuselage is 166 mm long).
- **Fit:** every printed part keeps 0.35 mm off the carbon; the case walls are 1.8 mm.
- **No supports** anywhere: every bridge and overhang is in the table above, computed from the geometry, not
  proven on a printer. Print one `arm_fairing` first and look at the channel's roof.
- **Materials:** PETG or ASA for the shell and the brackets, TPU 95A for the bumpers, legs, pads and shims.

## Assembly

1. Bottom plate down. Camera cradle (2 × M2) and VTX tray (4 × M2) go on from below.
2. Lay the four arms in, roots together, front plates at the front. Clamp plate on top; the four stack bolts
   and the four arm bolts clamp the sandwich.
3. Stack standoffs on the clamp plate, rear standoffs on the bottom plate. ESC, FC, receiver. Capacitor into
   its cradle on the clamp plate (4 × M2), zip tie through the tunnel.
4. VTX into its tray. Camera into its cradle (a 19 mm camera with the two shims), side screws M2.
5. Slide each TPU bumper up over its motor pad from below (its notch takes the arm), motor on top. Each ski
   leg goes under its pad, around the motor screw heads.
6. Belly tub from below, then the arm fairings (wires into the channels), the fuselage from above and the
   teal strips onto the flanks. Deck on the standoffs, battery pad on the deck.
7. GPS into the tail pod's pocket, the SMA through the pod, pod onto the tail behind the battery. The
   action-camera pad on the nose crown, the camera strapped onto it.

The model seats the legs, fairings, case, strips, tail pod and camera pad with clearance but does not model
how they are held: plan on a drop of glue, a zip tie or double-sided tape, and test it before you fly.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive, and a deadcat's front props sit
> wide, right where your hands go when you carry it. Charge and store LiPo (and Li-ion) packs in a fire-safe
> bag, never charge unattended, retire puffy ones. Strap the action camera down properly: a 7-inch quad
> shrugging off a camera at height is everyone's problem. Check your local rules before filming over people
> or property.

## Rebuild it

Everything is generated from the Python in `src/hawk/`. From this directory:

```sh
uv sync --frozen
uv run --frozen hawk check          # skeleton, printed parts, stance: about 20 seconds
uv run --frozen hawk analyse        # tip gap, body clearance and the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen hawk export   # cut, print, assembly files
xvfb-run -a uv run --frozen hawk render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`hawk all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export still
writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_6mm_x2,
                arm_rear_6mm_x2: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     hawk_frame.step/.stl, hawk_complete.step/.stl, Hawk-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, parts/ (each part on the bed), accessories.png (all of them)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon and printed parts with mass and size
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Props in view:** the deadcat pushes the front props out sideways, but the camera's field of view is not
  modelled. Check your own footage.
- **Action camera:** a 38 × 26 × 30 mm box. Measure yours; anything longer front to back needs the pad moved.
- **Rush Tank Max Solo:** the envelope comes from a seller's listing. Test-fit it.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **The arms** are statics (an Euler-Bernoulli beam), not a crash test.
- **Fasteners** for the legs, fairings, case, strips, tail pod and camera pad are not modelled.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
