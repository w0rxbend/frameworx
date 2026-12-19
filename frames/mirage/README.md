# Mirage 7"

**A 7-inch long-range cruiser in pearl, sky blue and gold: a wide-X carbon sandwich under a smooth ivory
hull, two sky-blue panniers along the flanks, a gold bridge on the tail for the GPS and the antenna, and
less carbon than any of its closest siblings.**

![Mirage 7", assembled, from the front](exports/renders/hero.png)

Mirage is the cruiser of the [Armor Line](#the-armor-line): a carbon sandwich (a 2.5 mm floor, four
replaceable 6.5 mm arms, a 2 mm clamp plate) on a 311.3 mm wide X, under a pearl-ivory PETG/ASA hull with
blade-shaped arm fairings, sky-blue side panniers and belly skirt, gold motor collars and a gold dorsal
bridge for the GPS and the SMA. It stands on four TPU cone legs. Every check passes: skeleton **38/38**,
printed parts **12/12** (each **7/7**), no clashes between printed parts, stance **1/1**. Tests: **31
passed**.

The name is the horizon trick: on a long straight flight the far end keeps moving away. Mirage is the one
in the line built for chasing it, not for crashing into things.

## At a glance

| | |
|---|---|
| Class | 7" long range, cruiser styling, part of the Armor Line |
| Layout | wide X, wheelbase 311.3 mm: motors 228 mm apart side to side, 212 mm front to back |
| Props | 7" (177.8 mm), 34.2 mm between tips front to back (50.2 mm side to side), skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2.5 mm carbon floor + four 6.5 mm carbon arms + 2 mm clamp plate + 2 mm deck on six M3 standoffs |
| Arms | fully stressed taper, 26 mm at the clamp to 15 mm at the motor, two M3 bolts each |
| Carbon mass | 216.3 g carbon + 7.4 g aluminium standoffs |
| Printed armor | 12 part designs, 23 pieces (21 in the assembly), ≤ 198.6 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8) on the dorsal bridge, behind the battery |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four TPU cone legs; the belly rides 22.0 mm above the ground |
| Checks | skeleton 38/38, printed parts 12/12 (7/7 each), no clashes, stance 1/1, pytest 31 passed |

## What it is

- **Wide X**, wheelbase **311.3 mm**, props **7"**, motors **2806.5 / 2807** (slots for 16 × 16 and
  19 × 19 M3). The motors sit at ±114 mm across and ±106 mm fore and aft.
- A **sandwich**: the 2.5 mm bottom plate, then four separate **6.5 mm** arms, then the 2 mm clamp plate.
  Each arm's root is a quarter of the clamp plate and stops 1 mm short of the centre lines, so neighbouring
  roots sit 2 mm apart. Two M3 bolts per arm (one through the stack corner, one 36 mm out along the arm)
  clamp all three layers. Break an arm, undo two bolts, fit a new one.
- A **2 mm deck** on six M3 standoffs: four on the 30.5 stack, 28 mm tall from the clamp plate, and two
  more behind the stack that stand on the floor itself.
- The armor is printed: a **top shell** and an **open belly skirt** that meet at a parting line through the
  arms' thickness, four blade-shaped **arm fairings**, four **motor collars**, the **dorsal tail bridge**, two
  **side panniers** and four **landing legs**.
- Inside: the 30.5 stack (ESC 46 × 44.5, FC 42 × 40) with the ELRS receiver on top, the VTX in a tray on the
  floor of the tail bay, the camera (19-22 mm, 20-45° tilt, TPU shims for 19 mm in the kit) in a cradle in
  the nose, a Ø13 × 27 capacitor across the front of the stack. On top: the battery on a TPU pad, the M10
  GPS and the raked SMA on the tail bridge, **one** lollipop antenna clear of every prop disc.

## The idea behind the style

A long-haul cruiser: a smooth pale hull, a touch of colour low down, gold trim. Calm, not tactical.

- **A soft hull.** The top shell's cross-section bulges to 104 % of the station's half width a third of the
  way up, eases back to 98 % at two thirds, then rounds in to a roof that narrows with the stations
  (between 54 % and 88 % of the half width). No vertical walls, and no 84 % floor under the roof's width
  like the boxier siblings.
- **Twin side panniers.** Two sky-blue lofted pods, 52 mm long, 7 mm thick and 13.5 mm tall, tapered at
  both ends, sit low on the flanks either side of the stack. With the blue belly skirt under them they read
  as a catamaran's twin hulls.
- **Blade fairings.** The arm fairings narrow to 56 % of their width at the top (the true-X siblings keep
  78 %), start that taper lower (58 % of their height against 70 %) and stand 1 mm lower: a blade, not a
  box.
- **Slim gold collars** round the motors, rising 8.2 mm above the arm (Griffin's rise 10.5 mm).
- **A gold dorsal bridge** on the tail: a 30.8 × 31.2 mm deck with the GPS pocket in its roof and a narrow
  turret behind it for the SMA, raked 35° back.
- **Louvres.** Five vent slots, 2.6 × 9 mm, cut through each flank beside the stack.
- **Colours** (from the render palette): pearl ivory `#F2F0E6` for the shell and fairings; sky blue
  `#1F85DB` for the panniers and the belly skirt; gold `#F5C724` for the tail bridge and the motor collars;
  slate `#333D4C` for the legs, pad and cradles.

![The armor on its own, without the electronics](exports/renders/skin.png)

## The Armor Line

Ten durable 7-inch frames share one standalone engine template: params, geometry, gear, shell, accessories,
checks, print checks, analysis, export, render and gallery. It is a fork of the Shell Line code behind
[Swift 7"](../swift/README.md), with the same module layout, the same seven print checks for every printed
part and the same export and render pipeline, rewritten around a carbon sandwich with thick replaceable
arms and lofted armor. Mirage's closest siblings:

- [Griffin 7"](../griffin/README.md): the same body, clamp and deck outlines and the same cone legs, on a
  true X with 7 mm arms.
- [Vulcan 7"](../vulcan/README.md): the same 26 mm arm root and the same idea of parts bolted to the flanks
  (gill strakes there, panniers here), on a true X.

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
| GPS | 25 × 25 × 8 | M10 class, in the pocket on the tail bridge |
| VTX antenna | stem 30, head Ø26 × 12 | one lollipop on an SMA raked 35° back |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on the deck, one strap |
| Motor screws | M3 heads Ø5.5 × 3 | under the arm, swept along their slots; the landing gear has a pocket for each |

**Rush Tank Max Solo:** the envelope is a class size, not a manufacturer drawing. **Test-fit your own VTX
before you print the tray.**

## Design decisions and why

- **A wide X.** The motors move out sideways (±114 mm) and in fore and aft (±106 mm). That puts the front
  props further apart either side of the nose, the usual reason for a wide X on a camera quad. The price is
  the front-to-back tip gap: 34.2 mm, against 38.6 mm on the true-X siblings (the limit is 25).
- **Lighter carbon for a cruiser.** 6.5 mm arms, a 2 mm clamp plate and a 2 mm deck: 216.3 g of carbon,
  lighter than Griffin, Badger or Vulcan. Each arm still takes 1020 N at the tip before it reaches its
  strength.
- **Replaceable arms, clamped, not bonded.** Each arm is its own cut part, held by two M3 bolts through
  floor, arm and clamp plate.
- **Front and rear arms are different parts.** The clamp plate reaches 38.5 mm forward but only 35.5 mm
  back, and each arm's root is a quarter of it. The cut list says two front arms and two rear arms; flip one
  of each over for the left side.
- **The arm is a fully stressed taper.** Its width follows the bending moment from 26 mm at the clamp down
  to a 15 mm floor at the motor: exactly as strong upward as a full-width 26 mm arm (1020 N either way) at
  67 % of its mass (see the study below).
- **The floor is the skid plate.** The belly skirt wraps the bottom plate's edge but leaves its middle open
  (a 32 × 132 mm window), so ground hits land on carbon, not on a printed floor.
- **Vents where the heat is.** A 10 mm slot in the bottom plate under the VTX, louvres in both flanks
  beside the stack.

### The arm study

A 6.5 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor and prop at the tip). k is the tip stiffness, F the tip load at which the arm
reaches its strength, f1 the first bending frequency (from `exports/analysis/studies.txt`):

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6.5 mm | 15.2 | 46.2 | 214.4 | 549 | 1183 | 134 |
| uniform 18 mm, 6.5 mm | 19.5 | 59.4 | 455.6 | 706 | 1956 | 150 |
| uniform 26 mm, 6.5 mm | 28.2 | 85.8 | 1373.0 | 1020 | 4081 | 178 |
| taper 26 -> 15 mm, 5 mm | 14.5 | 29.3 | 398.5 | 604 | 1813 | 106 |
| **taper 26 -> 15 mm, 6.5 mm (Mirage)** | **18.8** | **64.3** | **518.1** | **1020** | **2356** | **157** |

The mass here is only the free length of the arm. A whole arm, root and motor pad included, is 39.8 g
(front) or 39.2 g (rear).

## What the checks found and fixed

The honest part. The design passed its own checks when it was written; bringing it into frameworx turned
up problems those checks could not see, and they are fixed:

- **A front arm does not fit a rear corner.** The cut list said "arm_front × 4", but the rear arms' roots
  are shorter than the front ones (the clamp plate is). A front arm flipped into a rear corner would stand
  up to 3 mm proud of the sandwich behind the clamp plate (54.4 mm² of extra carbon) and cut 144.8 mm³
  into the VTX tray. The cut list is now `arm_front_6.5mm_x2` + `arm_rear_6.5mm_x2`, the rear arm gets its
  own narrowest-web check (the 38th skeleton check), and the manifest's carbon mass dropped from 217.5 g to
  216.3 g, which now agrees with the 216.2 g the check weighs on the solids.
- **Cut files lost their thickness.** `Path.with_suffix` treated ".5mm_x4" as a file extension, so
  `arm_front_6.5mm_x4` was written as `arm_front_6.dxf` (and `bottom_plate_2.5mm_x1` as
  `bottom_plate_2.dxf`). Every cut file now carries its full name.
- **No FreeCAD document.** The export never built `Mirage-7inch.FCStd`. It now runs FreeCAD under a
  virtual display with Qt's GL integration off (the AppImage's Qt cannot always get GLX from Xvfb), saves
  no thumbnail, replaces the old file instead of leaving a dated backup, and records FreeCAD's exit code and
  last stderr line in the manifest if it fails. The document has 58 objects in three groups (frame,
  accessories, gear), coloured like the renders.
- **Small stuff:** a leftover of the template generator decided the arm fairings' colour by comparing this
  frame's name with another frame's (always false, so always pearl: now it simply says pearl); the arm
  study's label carried a stale name; the deprecated `Solid.make_loft` became `Solid.loft` (same geometry).
- **A word the code does not back:** the tail bridge's comment calls the hollow under it an "airflow
  tunnel". It is an 18 × 18 × 4.5 mm pocket closed on all four sides, so no air flows through it; it saves
  a little plastic and costs a 324 mm² bridge (see the print limits).
- **The legs sat on the motor screw heads.** The motor's M3 screws come up through the arm, and their heads
  (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the motor's axis) sat
  inside each leg's top ring: 245.1 mm³ of TPU per corner, which the checks could not see. The heads are now
  modelled (`gear.screw_heads`), so every printed part is checked against them, and each leg carries four head
  pockets. Its top ring grew from 16.5 to 18.6 mm in radius to keep a wall round them, so a leg now weighs
  13.0 g instead of 10.1 g; the pockets' roofs are its only bridges (112 mm², limit 180).

![From below: the sky-blue belly skirt and the four cone legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen mirage check`, everything passes:

- **Skeleton 38/38:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it (stack, arm clamps, standoffs, motors); the props clear each other (34.2 mm
  between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the
  ESC, FC, receiver, VTX, the camera's 20-45° sweep, the battery, the capacitor and the GPS all fit; the
  narrowest carbon web is 3.28 mm on the floor, 2.98 mm on the clamp plate, 2.40 mm on the deck and
  3.96 mm on both arms (limit 2.0); mass 216.2 g carbon + 7.4 g standoffs (limit 265 g).
- **Printed parts 12/12**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four legs (all at Z = −26.0), and everything else is at least
  10 mm higher (the lowest is the belly skirt, 22.0 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **31 passed** in about 15 s. They cover the arm study,
  the sandwich stack-up, the wide-X motor layout, the mirror symmetry of the skeleton and the armor, the
  arm cut list, prop and antenna clearances, the stance, every check above (one test per printed part), the
  manifest against the code, the export file set (nothing missing, nothing stale), the FreeCAD document's
  label, the gallery's links and this frame's `frame.json`.
- Lint: `ruff check` and `ruff format --check`: clean.

The whole check takes about 15 seconds. A full rebuild (check, analyse, export with FreeCAD, render) took
91 s on a machine busy with a dozen other builds.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the number in
the table. "Measured" is what the latest run found, in the print orientation.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | Prints |
|---|---:|---:|---:|---|
| `fuselage_top` | 2800 / 1944 | 520 / 308 | 9 % / 0.6 % | standing on its rim |
| `belly_tub` | 1500 / 50 | 180 / 0 | 9 % / 1.5 % | sole-down |
| `tail_unit` | 350 / 324 | 220 / 10 | 8 % / 0.1 % | flat base down |
| `arm_fairing` | 2200 / 1133 | 140 / 0 | 8 % / 0.0 % | on its open underside |
| `motor_pod` | 260 / 144 | 60 / 0 | 6 % / 0.8 % | on its lower rim |
| `landing_leg` | 180 / 112 | 240 / 0 | 6 % / 0.0 % | flange-down (upside down) |
| `side_accent` | 120 / 0 | 260 / 0 | 6 % / 0.8 % | on its inner face |
| `camera_cradle` | 15 / 1 | 15 / 6 | 6 % / 0.0 % | base down |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 1.0 % | flat |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 2.5 % | base down |
| `cap_cradle` | 60 / 29 | 60 / 0 | 6 % / 2.0 % | base down |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top face down |

The ones to watch: the top shell's roof is a 1944 mm² bridge, and the tail bridge's hidden pocket is a
324 mm² bridge, 26 mm² under its limit. Every part fits a 220 mm bed; the largest, the top shell and the
belly skirt, are 166 mm long.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (all plates and arms) | **216.3** |
| Standoffs (aluminium, weighed on the solids by the check) | 7.4 |
| Printed armor and TPU, if printed solid (an upper bound) | **≤ 198.6** |

Of the printed mass, PETG/ASA is ≤ 113.3 g and TPU ≤ 85.3 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed parts will be lighter.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 32.9 g |
| `clamp_plate` | 2.0 mm | 1 | 14.3 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 6.5 mm | 2 | 39.8 g |
| `arm_rear` | 6.5 mm | 2 | 39.2 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top shell | PETG/ASA, pearl | 1 | 36.4 g |
| `belly_tub` | Belly skirt | PETG/ASA, sky blue | 1 | 17.2 g |
| `tail_unit` | Antenna tail unit (the dorsal bridge: GPS and SMA) | PETG/ASA, gold | 1 | 9.6 g |
| `arm_fairing` | Arm fairing | PETG/ASA, pearl | 4 | 9.0 g |
| `motor_pod` | Motor bumper collar | TPU 95A, gold | 4 | 5.6 g |
| `landing_leg` | Landing leg | TPU 95A, slate | 4 | 13.0 g |
| `side_accent` | Aero side pannier | PETG/ASA, sky blue | 2 | 4.2 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 1.9 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 0.9 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.3 g |

Each part's hardware and notes are in `exports/manifest.json`, and each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: the carbon sandwich and the armor lifted apart](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the plates and arms from `exports/cnc/*.dxf` (the STEP and STL files are the same faces,
  extruded). Two front arms and two rear arms, all 6.5 mm; flip one of each pair over for the left side.
  The narrowest web anywhere is 2.40 mm (on the deck). 6.5 mm is not a stock thickness everywhere: ask
  your supplier before you commit.
- **Print files** in `exports/print/` are already in their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed.
- **No supports** anywhere: every bridge and overhang is in the table above. Bridges were computed from the
  geometry, not proven on a printer; print the top shell and the tail bridge first and look at them.
- **Clearances:** the armor keeps 0.35 mm off the carbon and its shell walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shells, fairings, panniers, tail bridge and cradles; TPU 95A for the
  motor collars, legs, battery pad and camera shims.

## Assembly

1. On the bottom plate: the VTX tray (4× M2 from below) and the camera cradle (2× M2 from below). The two
   rear standoffs stand on the floor.
2. The four arms on the floor, front arms forward. The clamp plate on top, then the eight M3 bolts: four
   through the stack corners, four 36 mm out along the arms.
3. The capacitor cradle on the clamp plate (4× M2), the capacitor in, one zip tie through the tunnel.
4. The stack on its standoffs, the receiver on top. The VTX into its tray, the camera into its cradle with
   the two side screws (a 19 mm camera gets the two shims).
5. Motors on the pads. The belly skirt from below, the top shell from above: they meet through the arms'
   thickness. The arm fairings over the arms, the motor collars over the pads, the panniers on the flanks.
6. The deck on its six standoffs, the battery pad on the deck (glued). The tail bridge behind it with the
   GPS in its pocket and the SMA through the raked bore.
7. The four legs under the motors.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion
> packs in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX sits inside
> the hull: do not run it at full power on the ground. A long-range cruiser is exactly the quad that tempts
> you past line of sight: check your local rules first.

## Rebuild it

Everything is generated from the Python in `src/mirage/`. From this directory:

```sh
uv sync --frozen
uv run --frozen mirage check         # skeleton, printed parts, stance: about 15 s
uv run --frozen mirage analyse       # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen mirage export   # cut, print, assembly files
xvfb-run -a uv run --frozen mirage render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`mirage all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1,
                arm_front_6.5mm_x2, arm_rear_6.5mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 12 printed parts, in their print orientation
  assembly/     mirage_frame.step/.stl, mirage_complete.step/.stl, Mirage-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, cut_sheet.png, accessories.png, parts/ (each printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size and hardware
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **How the armor is held.** The model gives screw holes to the cradles and the VTX tray only. The top
  shell and the belly skirt meet at the parting line without bosses, and the legs, panniers and tail
  bridge have no holes at all: the model does not say what holds them. Bond, tape or tie them, and tell us
  what worked.
- **Rush Tank Max Solo:** a class envelope, not a drawing. Test-fit it.
- **VTX heat** inside the hull: there is no thermal analysis. Do not run full power on the ground.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction. There is no impact
  analysis.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
