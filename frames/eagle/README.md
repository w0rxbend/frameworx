# Eagle 7"

**A 7-inch deadcat in a stealth-fighter suit: a graphite shell with a knife-edge chine, twin canted V-fins, gold
trim, and under it all one 6.5 mm slab of carbon that is the body and the arms at once.**

![Eagle 7", assembled, from the front](exports/renders/hero.png)

Eagle is the stealth fighter of the frameworx **Armor Line**: ten durable 7-inch frames that share one engine template and
wear very different printed armor. Most of the line clamps replaceable arms in a carbon sandwich; Eagle, with
[Comet 7"](../comet/) and [Valkyrie 7"](../valkyrie/), is one of the three **unibody** members, and the heaviest
of them: the thickest plate, the thickest deck, the strongest arms. Every check passes: skeleton **29/29**,
printed parts **13/13** (each **7/7**), no clashes between printed parts, stance **1/1**. Tests: **18 passed**.

## At a glance

| | |
|---|---|
| Class | 7" long range, stealth deadcat, part of the Armor Line |
| Layout | deadcat: front motors at ±118 / +96 mm, rear motors at ±105.5 / −110 mm |
| Wheelbase | 304 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 28.6 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per bolt takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3 (sized for a 42 × 40 FC over a 46 × 44.5 4-in-1 ESC) |
| Skeleton | one 6.5 mm carbon plate (body, four tapered arms, 38 mm motor pads) + a 2.5 mm deck on six standoffs |
| Arms | fully stressed taper, 26 mm at the body to 15 mm at the motor, 1032 N up at the tip |
| Carbon mass | 205.8 g carbon (plate 191.9 + deck 13.9) + 6.9 g aluminium standoffs |
| Printed shell | 13 part designs, 23 pieces (21 in the assembly), ≤ 173.1 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four raked TPU landing claws; the belly rides 18.2 mm above the ground |
| Checks | skeleton 29/29, printed parts 13/13 (7/7 each), no clashes, stance 1/1, pytest 18 passed |

## What it is

- Layout **deadcat**, wheelbase **304 mm**, props **7"** (the tightest tip gap is **28.6 mm**, between the front
  and rear prop on each side), motors **2806.5 / 2807** on M3 slots for 16 × 16 and 19 × 19.
- Skeleton: a monolithic **6.5 mm** plate (the body, four tapered arms and the motor pads in one piece) plus a
  **2.5 mm** deck on **six M3 standoffs**: four through the 30.5 stack and two either side of the VTX, 29 mm tall.
- Arm strength (Euler-Bernoulli beam, E = 60 GPa, 600 MPa): **1032 N** up and **2384 N** sideways at the motor,
  **66.6 N/mm** stiffness, a first bending mode at **159 Hz**, for **18.6 g** of free arm.
- Inside: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in a
  printed tray in the tail bay, a **19-22 mm** camera (20-45° tilt; TPU shims for a 19 mm camera are in the kit),
  a Ø13 × 27 capacitor, a **SMA lollipop** that stays clear of every prop disc, and the battery on the deck.
- The shell is printed. It parts on the plate's mid-plane (Z = 3.25 mm): the top shell comes down to it, the
  belly tub comes up to it, and the carbon's edge disappears between them.

## The idea behind the style

Eagle is drawn like a fifth-generation fighter: flat planes, one hard crease down each flank, canted tails, and
paint you are not supposed to see on radar. The gold is there because subtlety only goes so far.

- **The chine.** Every section of the top shell runs: a straight skirt over the plate's edge (up to 4 mm, at most
  a fifth of the height), then a flare **7 % outward** to a sharp chine at 44 % of the height, then one straight
  facet in to a narrow crown. The chine makes the shell 77.5 mm wide where the plain skirt is 72.4.
- **The V-tail.** Two fins on the deck's tail cant outward by 11 mm over their 21 mm height and sweep back;
  between them a turret carries the SMA, raked 35° back.
- **Faceted arm covers.** Each arm wears a gable-ridge cover: two roof facets rising to a narrow flat ridge, a
  quarter of the cover's width.
- **Gold trim.** A strake with four gills on each flank and the four TPU motor bumpers. The strakes stand
  0.35 mm off the shell, so they print on their own and come in a mirrored pair.
- **Deadcat.** The front motors sit 236 mm apart and the rear ones 211 mm, and the front pair sits 14 mm closer
  to the centre than the rear pair. Spreading the front props wide is the usual way to push them
  toward the edge of the camera's view; there is no field-of-view check in the code, so call that intent, not
  proof.
- **Colour:** graphite for the top shell, the tail and the arm covers, a near-black belly tub, gold for the
  strakes and the motor bumpers, near-black TPU for the landing claws and pads.

![The shell without the electronics](exports/renders/skin.png)

![From behind: the twin V-fins round the SMA turret](exports/renders/complete_rear.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton and every printed part.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting, on the stack standoffs |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the FC |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray in the tail bay |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera |
| Capacitor | Ø13 × 27 | lying across the frame in its own cradle |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on an SMA raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on a 2.6 mm TPU pad |
| Motor screws | M3 heads Ø5.5 × 3 | under the plate, swept along their slots (new in this run) |

No GPS and no action-camera mount on this one: the template has switches for both, and Eagle keeps them off.
**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope is a class, not a drawing.

## Design decisions and why

- **One plate, arms included, and a thick one.** A unibody plate has no arm joints to work loose and no clamp to
  crack. Eagle spends 6.5 mm on it (Comet and Valkyrie make do with 6) and a 2.5 mm deck, for the strongest arms
  of the three. The bill comes due in a crash: a broken arm means a new 274 × 244 mm plate.
- **The arm is a fully stressed taper.** Its width follows the bending moment from 26 mm at the body to 15 mm at
  the motor. It is exactly as strong upward as a full-width 26 mm arm (1032 N) at two thirds of the mass (18.6 g
  against 27.9 g, see the study below).
- **Everything hangs off one parting line.** The top shell sits on the plate's mid-plane from above, the belly
  tub from below, each cut round the carbon with a 0.35 mm gap and printed standing on that rim.
- **The deck comes up through the roof.** The top shell is cut round the deck's outline, so the deck is the roof
  under the battery and the shell never carries the battery's load.
- **Tall stance, TPU feet.** The landing claws are eight-sided TPU cups, raked 4.5 mm outward at the foot, and
  carry the belly 18.2 mm clear of the ground, the most of the three unibody frames. Their tops flare to 22.5 mm
  and pocket the motor's M3 heads (see below for why). The TPU motor bumpers are the beefiest of the
  three: 2.6 mm thick (2.2 on Comet and Valkyrie) and 17 mm tall.
- **Front and rear arm covers.** The deadcat's front arms reach 152.1 mm and the rear ones 152.4 mm, so the arm
  covers come as a front pair and a rear pair, each its own print file.

### The arm study

A 6.5 mm arm as a cantilever from the body's edge (u = 46 mm from the centre) to the motor: Euler-Bernoulli,
woven carbon, E 60 GPa, 600 MPa, 62 g of motor and prop at the tip. k is the tip stiffness, F the tip load at
which the arm reaches its strength, f1 the first bending frequency (from `exports/analysis/studies.txt`):

| Arm, body to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6.5 mm | 15.0 | 47.9 | 222.0 | 556 | 1197 | 136 |
| uniform 18 mm, 6.5 mm | 19.3 | 61.5 | 471.9 | 715 | 1979 | 153 |
| uniform 26 mm, 6.5 mm | 27.9 | 88.9 | 1422.1 | 1032 | 4129 | 181 |
| taper 26 -> 15 mm, 5 mm | 14.3 | 30.3 | 412.8 | 611 | 1834 | 108 |
| **taper 26 -> 15 mm, 6.5 mm (Eagle)** | **18.6** | **66.6** | **536.6** | **1032** | **2384** | **159** |

## What the checks found and fixed

The honest part. The frame arrived passing its own checks, and the checks were too polite. This run made them
meaner and fixed what they then found:

- **The landing claws sat on the motor screws.** Nothing modelled the heads of the four M3 screws that hold each
  motor, and every claw's rim filled the space they need: **180-183 mm³** of TPU per corner against the heads
  swept along their slots. The heads are now part of the gear (Ø5.5 × 3 mm, both bolt patterns), so every
  printed part is checked against them; the claws got four head pockets and a wider top (octagon radius
  15.5 -> 22.5 mm) to keep a wall round the pockets. 7/7 again, 7.8 g each instead of 5.2 g.
- **One arm cover printed four times, for arms of two lengths.** The rear arms are 0.3 mm longer than the front
  ones, so the front cover was a little short at the back. There is now a front file and a rear file, two of
  each, and a test that fails if a "print it four times" part is not really the same part at every corner.
- **The plate's cut file was misnamed.** `Path.with_suffix` treated `.5mm_x1` as a file suffix, so the 6.5 mm
  plate came out as `main_plate_6.dxf` (and the deck as `top_deck_2.dxf`), while the manifest pointed at
  `main_plate_6.5mm_x1`, a file that did not exist. The names are built explicitly now:
  `main_plate_6.5mm_x1.dxf`, `top_deck_2.5mm_x1.dxf`, and the stale files are gone.
- **The FreeCAD document was never built.** The manifest said "skipped". The export now runs FreeCAD under Xvfb
  with Qt's GL integration off, saves no thumbnail, replaces the old file instead of leaving a `.FCBak`, and
  writes FreeCAD's exit code and last error line into the manifest if it ever fails again. Result:
  `Eagle-7inch.FCStd`, 52 objects in three groups (frame, accessories, gear).
- **Template leftovers.** A colour switch keyed on another frame's name, a deprecated loft call, a style label
  that borrowed another frameworx frame's name, a "wheelbase study" that was only ever a tip-gap figure:
  cleaned up. Same geometry.

![From below: the belly tub and the four raked landing claws](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen eagle check`, everything passes:

- **Skeleton 29/29:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole with
  a wall round it (stack, standoffs, motors); the props clear each other (28.6 mm between tips) and the skeleton
  stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, the FC, the receiver, the VTX
  in the tail bay, the camera's 20-45° sweep, the battery and the capacitor all fit; the narrowest carbon web is
  3.28 mm on the plate and 2.40 mm on the deck (limit 2.0); mass 205.8 g carbon + 6.9 g standoffs (limit 225 g).
- **Printed parts 13/13**, each **7/7**: one valid solid; does not cut into the carbon; clear of the electronics,
  the motors, the motor screws and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four landing claws (all at Z = −22.0), and everything else is at least
  10 mm higher (the lowest is the belly tub, 18.2 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **18 passed** in about 20 s.
- Lint: `ruff check` and `ruff format --check`: clean.

The whole check takes about 20 s, the export about 20 s and the renders under a minute on a busy 16-core
desktop. The Armor Line is light on purpose: simple lofts, few booleans.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the declared
number. The measured values are well inside:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 2097 (2800) | 318 (520) | 2.1 % (9 %) |
| `belly_tub` | 0 (1500) | 0 (180) | 1.6 % (9 %) |
| `tail_unit` | 0 (350) | 24 (520) | 0.3 % (8 %) |
| `arm_fairing_front` | 1065 (2200) | 0 (140) | 3.6 % (8 %) |
| `arm_fairing_rear` | 1070 (2200) | 0 (140) | 3.6 % (8 %) |
| `motor_pod` | 145 (260) | 0 (60) | 0.5 % (6 %) |
| `landing_leg` | 0 (180) | 0 (240) | 1.6 % (6 %) |
| `side_accent` | 0 (80) | 0 (80) | 0.7 % (6 %) |
| `camera_cradle` | 1 (15) | 6 (15) | 0.0 % (6 %) |
| `camera_shim` | 0 (0) | 0 (0) | 0.9 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 2.5 % (6 %) |
| `cap_cradle` | 29 (60) | 0 (60) | 2.0 % (6 %) |
| `battery_pad` | 0 (0) | 0 (0) | 0.0 % (6 %) |

The big bridges are ceilings: the top shell's roof inside, the arm cover's wire tunnel (it prints open side down),
the ring of the motor bumper over the pad. The thin-wall share is a ray test, and it reads the cut edges of holes
as thin; the limits for the shells are looser for that reason.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (plate 191.9 + deck 13.9) | 205.8 |
| Standoffs (aluminium) | 6.9 |
| Shell and TPU, if printed solid | ≤ 173.1 |

Of that, PETG/ASA is ≤ 100.8 g and TPU ≤ 72.3 g (including the two camera shims, which are not in the assembly).
At a real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `main_plate` | 6.5 mm | 1 | 191.9 g |
| `top_deck` | 2.5 mm | 1 | 13.9 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top fuselage shell (the chined stealth body) | PETG/ASA, graphite | 1 | 35.0 g |
| `belly_tub` | Belly tub | PETG/ASA, near-black | 1 | 15.4 g |
| `tail_unit` | Antenna tail unit (V-fins + SMA turret) | PETG/ASA, graphite | 1 | 9.7 g |
| `arm_fairing_front` | Arm fairing, front | PETG/ASA, graphite | 2 | 8.0 g |
| `arm_fairing_rear` | Arm fairing, rear | PETG/ASA, graphite | 2 | 8.0 g |
| `motor_pod` | Motor bumper collar | TPU 95A, gold | 4 | 7.6 g |
| `landing_leg` | Landing leg (claw) | TPU 95A, near-black | 4 | 7.8 g |
| `side_accent` | Side accent strake (right; mirror it for the left) | PETG/ASA, gold | 2 | 1.7 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 1.5 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.2 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 0.9 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.3 g |

Every part's hardware and notes are in `exports/manifest.json`, and each one is pictured on the bed in
`exports/renders/parts/`. The motor bumpers and the landing claws are one file each, printed four times: turn
each to its arm and it fits every corner.

![Exploded: the shells lifted off the plate](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 6.5 mm plate and the 2.5 mm deck from `exports/cnc/*.dxf` (the STEP and STL files are the
  same faces, extruded). The plate is 274 × 244 mm: check your sheet before you check your budget.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed (the top shell is the biggest at 77 × 166 × 35 mm).
- **The strakes:** the file is the right-hand one. Print one as it is and one mirrored in the slicer.
- **Fits:** the shells keep a 0.35 mm gap to the carbon and have 1.8 mm walls. Screw holes for M2 are 1.8 mm
  pilots in the printed part and 2.2 mm clearance holes in the carbon.
- **No supports** anywhere: every bridge and overhang is in the table above. They were computed from the
  geometry, not proven on a printer; print the top shell's roof and one arm cover first and look at them.
- **Materials:** PETG or ASA for the shells, the covers, the strakes and the brackets; TPU 95A for the motor
  bumpers, the landing claws, the battery pad and the camera shims.

## Assembly

1. Motors onto the pads: four M3 per motor from below, in the 16 × 16 or the 19 × 19 positions of the slots.
2. On the plate, M2 from below into the printed pilot holes: the camera cradle (2 screws), the capacitor cradle
   (4) and the VTX tray (4).
3. The six standoffs; the ESC and the FC on the stack, the receiver on top. The capacitor into its cradle with a
   zip tie through the tunnel; the VTX into its tray.
4. The camera into its cradle with M2 side screws (a 19 mm camera with the two TPU shims).
5. From below: the belly tub, then the four landing claws under the motor pads, their pockets over the screw
   heads, each raked outward along its arm.
6. The arm covers over the arms (front pair forward, rear pair aft) with the motor wires in their tunnels; the
   motor bumpers round the pads.
7. From above: the top shell, a strake on each flank, the deck onto the standoffs through the shell's roof. The
   tail unit on the deck's tail with the SMA through the turret; the lollipop on the SMA; the battery pad on the
   deck; the strap through the deck's slots.

> [!IMPORTANT]
> The model has **no fasteners** for the shells, the covers, the strakes or the landing claws: no screw bosses,
> no clips. They locate on the carbon and need fixing in your build (tape, a bead of flexible adhesive, or a clip
> you design). It is the first open question below.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo packs (and Li-ion
> packs) in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX lives in a
> closed tail: do not run it at full power on the ground. Check your local rules for long-range flying before you
> go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/eagle/`. From this directory:

```sh
uv sync --frozen
uv run --frozen eagle check          # skeleton, printed parts, stance: about 20 seconds
uv run --frozen eagle analyse        # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen eagle export   # cut, print, assembly files
xvfb-run -a uv run --frozen eagle render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`eagle all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export still
writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          main_plate_6.5mm_x1 and top_deck_2.5mm_x1: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     eagle_frame.step/.stl, eagle_complete.step/.stl, Eagle-7inch.FCStd (frame, accessories, gear)
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, cut sheet, parts/ (every printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size, hardware, notes
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Fastening the shell:** no screw bosses or clips are modelled for the top shell, the belly tub, the arm covers,
  the strakes or the landing claws. This is the biggest gap in the design.
- **Props in view:** the deadcat spreads the front props, but nothing checks the camera's field of view.
- **Rush Tank Max Solo:** the envelope is a class, not a manufacturer drawing. Test-fit it.
- **VTX cooling:** there is no thermal analysis. The rearmost roof slot over the tail bay sits about a millimetre
  under the tail unit's base.
- **Two spare holes:** the plate carries two M2 holes at the tail (±7.5, −80.5) that no printed part uses; they
  sit under the VTX tray.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction; the TPU claws and bumpers have no
  impact analysis.

## The family

Eagle runs on the Armor Line engine, shared with [Griffin 7"](../griffin/), [Badger 7"](../badger/),
[Mirage 7"](../mirage/), [Vulcan 7"](../vulcan/), [Blizzard 7"](../blizzard/), [Hawk 7"](../hawk/),
[Fastback 7"](../fastback/), [Comet 7"](../comet/) and [Valkyrie 7"](../valkyrie/). That engine's module set
(params, geometry, shell, accessories, print checks, exports) descends from the Shell Line code of
[Swift 7"](../swift/). Eagle and Valkyrie share their front motor positions and the designs of their arm covers,
landing claws and strakes; Hawk is the line's other deadcat, on replaceable sandwich arms.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
