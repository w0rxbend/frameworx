# Comet 7"

**A 7-inch speedster that took "aerodynamic" personally: a cobalt teardrop monocoque, a cyan halo across the
nose, a rocket nozzle on the tail, all on one slab of 6 mm carbon that is the body and the arms at once.**

![Comet 7", assembled, from the front](exports/renders/hero.png)

Comet is the streamliner of the frameworx **Armor Line**: ten durable 7-inch frames that share one engine template and
wear very different printed armor. Most of the line clamps replaceable arms in a carbon sandwich; Comet, with
[Eagle 7"](../eagle/) and [Valkyrie 7"](../valkyrie/), is one of the three **unibody** members. Its arms are
not bolted on. They are the plate. Every check passes: skeleton **29/29**, printed parts **12/12** (each
**7/7**), no clashes between printed parts, stance **1/1**. Tests: **18 passed**.

## At a glance

| | |
|---|---|
| Class | 7" long range, teardrop monocoque, part of the Armor Line |
| Layout | stretched X: motors at ±107 mm across, ±110 mm fore and aft |
| Wheelbase | 306.9 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 36.2 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per bolt takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3 (sized for a 42 × 40 FC over a 46 × 44.5 4-in-1 ESC) |
| Skeleton | one 6 mm carbon plate (body, four tapered arms, 38 mm motor pads) + a 2 mm deck on six standoffs |
| Arms | fully stressed taper, 25 mm at the body to 14 mm at the motor, 838 N up at the tip |
| Carbon mass | 184.4 g carbon (plate 173.3 + deck 11.1) + 6.7 g aluminium standoffs |
| Printed shell | 12 part designs, 22 pieces (20 in the assembly), ≤ 166.8 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four TPU landing pods; the belly rides 12.2 mm above the ground |
| Checks | skeleton 29/29, printed parts 12/12 (7/7 each), no clashes, stance 1/1, pytest 18 passed |

## What it is

- Layout **stretched X**, wheelbase **306.9 mm**, props **7"** (the tightest tip gap is **36.2 mm**, across the
  front and across the rear), motors **2806.5 / 2807** on M3 slots for 16 × 16 and 19 × 19.
- Skeleton: a monolithic **6 mm** plate (the body, four tapered arms and the motor pads in one piece) plus a
  **2 mm** deck on **six M3 standoffs**: four through the 30.5 stack and two either side of the VTX,
  28 mm tall.
- Arm strength (Euler-Bernoulli beam, E = 60 GPa, 600 MPa): **838 N** up and **1958 N** sideways at the motor,
  **48.6 N/mm** stiffness, a first bending mode at **137 Hz**, for **16.4 g** of free arm.
- Inside: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in a
  printed tray in the tail bay, a **19-22 mm** camera (20-45° tilt; TPU shims for a 19 mm camera are in the kit),
  a Ø13 × 27 capacitor, a **SMA lollipop** that stays clear of every prop disc, and the battery on the deck.
- The shell is printed. It parts on the plate's mid-plane (Z = 3 mm): the top shell comes down to it, the belly
  tub comes up to it, and the carbon's edge disappears between them.

## The idea behind the style

Comet is what happens when you draw a quadcopter the way a land-speed record car gets drawn: one smooth
teardrop, nothing sticking out that does not have to, and a single loud colour against the cobalt.

- **A teardrop in plan.** The top shell is 166.4 mm long and 72.4 mm at its widest, right over the stack. It
  narrows to 23 mm at the nose and 24 mm at the tail.
- **A rounded section, not facets.** From a straight skirt over the plate's edge the side curves in over four
  eased steps to a narrow crown (0.54-0.88 of the half width). That is the "monocoque" look: no chines, no
  creases, one continuous skin.
- **The halo visor.** A cyan bar wraps the nose under the camera window. It is its own part, cut 0.4 mm clear
  of both shells, so it can be printed in clear or translucent PETG and lit from behind.
- **The rocket nozzle.** The tail unit on the deck's tail is a nozzle cowl (Ø17 mm, a blind Ø11.6 mm bore)
  with the raked SMA pod behind it. Styling, honestly: the bore is not a duct to the VTX bay.
- **Stretched X, on purpose.** The motors sit 220 mm apart fore and aft but only 214 mm side to side, which
  leaves room for a long body between the props and gives the stretched-X its straight-line manners.
- **Colour:** a cobalt top shell and arm fairings, a near-black belly tub, cyan for the tail, the visor and the
  four TPU motor bumpers, near-black TPU for the landing pods and pads.

![The shell without the electronics](exports/renders/skin.png)

![The nose: the camera window over the cyan halo visor](exports/renders/nose.png)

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

No GPS and no action-camera mount on this one: the template has switches for both, and Comet keeps them off.
**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope is a class, not a drawing.

## Design decisions and why

- **One plate, arms included.** A unibody plate has no arm joints to work loose and no clamp to crack, and it
  is the stiffest way to spend 6 mm of carbon. The bill comes due in a crash: a broken arm means a new
  252 × 258 mm plate. That is the trade, and Comet takes it with its eyes open.
- **The arm is a fully stressed taper.** Its width follows the bending moment from 25 mm at the body to 14 mm at
  the motor. It is exactly as strong upward as a full-width 25 mm arm (838 N) at about two thirds of the mass
  (16.4 g against 25.0 g, see the study below).
- **Everything hangs off one parting line.** The top shell sits on the plate's mid-plane from above, the belly
  tub from below, each cut round the carbon with a 0.35 mm gap and printed standing on that rim.
- **The deck comes up through the roof.** The top shell is cut round the deck's outline, so the 2 mm deck is the
  roof under the battery and the shell never carries the battery's load.
- **TPU where it hits the ground.** Motor bumpers wrap the edge of each 38 mm pad; the landing pods are TPU 95A
  and carry the quad 12.2 mm clear of the ground.
- **The landing pods give the screw heads room.** Each pod's top flares to an 18.6 mm radius and carries four
  slotted pockets over the motor's M3 heads, for either bolt pattern (see below for why).

### The arm study

A 6 mm arm as a cantilever from the body's edge (u = 46 mm from the centre) to the motor: Euler-Bernoulli,
woven carbon, E 60 GPa, 600 MPa, 62 g of motor and prop at the tip. k is the tip stiffness, F the tip load at
which the arm reaches its strength, f1 the first bending frequency (from `exports/analysis/studies.txt`):

| Arm, body to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6 mm | 14.0 | 36.6 | 199.0 | 469 | 1094 | 119 |
| uniform 18 mm, 6 mm | 18.0 | 47.0 | 423.0 | 603 | 1809 | 134 |
| uniform 25 mm, 6 mm | 25.0 | 65.3 | 1133.3 | 838 | 3490 | 156 |
| taper 25 -> 14 mm, 5 mm | 13.7 | 28.1 | 344.8 | 582 | 1632 | 104 |
| **taper 25 -> 14 mm, 6 mm (Comet)** | **16.4** | **48.6** | **413.7** | **838** | **1958** | **137** |

## What the checks found and fixed

The honest part. The frame arrived passing its own checks, and the checks were too polite. This run made
them meaner and fixed what they then found:

- **The landing pods sat on the motor screws.** Nothing modelled the heads of the four M3 screws that hold each
  motor, and every pod's top filled exactly the space they need: **274 mm³** of TPU per corner against the heads
  swept along their slots. The heads are now part of the gear (Ø5.5 × 3 mm, both bolt patterns), so every
  printed part is checked against them; the pods got four head pockets and a wider top (radius 16.8 -> 18.6 mm)
  to keep a wall round the pockets. 7/7 again, 0 % thin walls, 9.5 g each instead of 7.9 g.
- **The FreeCAD document was never built.** The manifest said "skipped". The export now runs FreeCAD under Xvfb
  with Qt's GL integration off, saves no thumbnail, replaces the old file instead of leaving a `.FCBak`, and
  writes FreeCAD's exit code and last error line into the manifest if it ever fails again. Result:
  `Comet-7inch.FCStd`, 51 objects in three groups (frame, accessories, gear).
- **A latent file-name bug.** `Path.with_suffix` treated everything after the last dot of a plate's name as a
  suffix: harmless for a 6 mm plate, fatal for a 6.5 mm one (Eagle's plate came out as `main_plate_6.dxf`). All
  three unibody frames now build their file names explicitly.
- **Template leftovers.** A colour switch keyed on another frame's name, a deprecated loft call, a "wheelbase
  study" that was only ever a tip-gap figure: cleaned up. Same geometry.

![From below: the belly tub and the four landing pods](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen comet check`, everything passes:

- **Skeleton 29/29:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole with
  a wall round it (stack, standoffs, motors); the props clear each other (36.2 mm between tips) and the skeleton
  stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, the FC, the receiver, the VTX
  in the tail bay, the camera's 20-45° sweep, the battery and the capacitor all fit; the narrowest carbon web is
  3.28 mm on the plate and 2.40 mm on the deck (limit 2.0); mass 184.4 g carbon + 6.7 g standoffs (limit 215 g).
- **Printed parts 12/12**, each **7/7**: one valid solid; does not cut into the carbon; clear of the electronics,
  the motors, the motor screws and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four landing pods (all at Z = −16.0), and everything else is at least
  10 mm higher (the lowest is the belly tub, 12.2 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **18 passed** in about 20 s.
- Lint: `ruff check` and `ruff format --check`: clean.

The whole check takes about 20 s, the export about 20 s and the renders under a minute on a busy 16-core
desktop. The Armor Line is light on purpose: simple lofts, few booleans.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the declared
number. The measured values are well inside:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 2110 (2800) | 424 (520) | 1.3 % (9 %) |
| `belly_tub` | 0 (1500) | 27 (180) | 2.1 % (9 %) |
| `tail_unit` | 9 (350) | 98 (520) | 1.3 % (8 %) |
| `arm_fairing` | 1030 (2200) | 0 (140) | 0.0 % (8 %) |
| `motor_pod` | 146 (260) | 0 (60) | 0.5 % (6 %) |
| `landing_leg` | 0 (180) | 0 (120) | 0.0 % (6 %) |
| `halo_visor` | 0 (80) | 0 (80) | 4.2 % (6 %) |
| `camera_cradle` | 1 (15) | 6 (15) | 0.0 % (6 %) |
| `camera_shim` | 0 (0) | 0 (0) | 0.9 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 2.5 % (6 %) |
| `cap_cradle` | 29 (60) | 0 (60) | 2.0 % (6 %) |
| `battery_pad` | 0 (0) | 0 (0) | 0.0 % (6 %) |

The big bridges are ceilings: the top shell's roof inside, the arm fairing's wire channel (it prints open side
down), the ring of the motor bumper over the pad. The thin-wall share is a ray test, and it reads the cut edges
of holes as thin; the limits for the shells are looser for that reason.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (plate 173.3 + deck 11.1) | 184.4 |
| Standoffs (aluminium) | 6.7 |
| Shell and TPU, if printed solid | ≤ 166.8 |

Of that, PETG/ASA is ≤ 96.1 g and TPU ≤ 70.7 g (including the two camera shims, which are not in the assembly).
At a real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `main_plate` | 6.0 mm | 1 | 173.3 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top fuselage shell | PETG/ASA, cobalt | 1 | 32.4 g |
| `belly_tub` | Belly tub | PETG/ASA, near-black | 1 | 15.3 g |
| `tail_unit` | Antenna tail unit (nozzle cowl + SMA pod) | PETG/ASA, cyan | 1 | 8.9 g |
| `arm_fairing` | Arm fairing | PETG/ASA, cobalt | 4 | 8.4 g |
| `motor_pod` | Motor bumper collar | TPU 95A, cyan | 4 | 5.5 g |
| `landing_leg` | Landing leg (pod) | TPU 95A, near-black | 4 | 9.5 g |
| `halo_visor` | Halo visor across the nose | PETG/ASA, cyan (or clear) | 1 | 0.6 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 1.5 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.2 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 0.9 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.3 g |

Every part's hardware and notes are in `exports/manifest.json`, and each one is pictured on the bed in
`exports/renders/parts/`. The four arm fairings, motor bumpers and landing pods are each one file printed four
times: on a stretched X all four corners are the same piece.

![Exploded: the shells lifted off the plate](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 6 mm plate and the 2 mm deck from `exports/cnc/*.dxf` (the STEP and STL files are the same
  faces, extruded). The plate is 252 × 258 mm: check your sheet before you check your budget.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed (the top shell is the biggest at 72 × 166 × 33 mm).
- **Fits:** the shells keep a 0.35 mm gap to the carbon and have 1.8 mm walls. Screw holes for M2 are 1.8 mm
  pilots in the printed part and 2.2 mm clearance holes in the carbon.
- **No supports** anywhere: every bridge and overhang is in the table above. They were computed from the
  geometry, not proven on a printer; print the top shell's roof and one arm fairing first and look at them.
- **Materials:** PETG or ASA for the shells, the fairings and the brackets; TPU 95A for the motor bumpers, the
  landing pods, the battery pad and the camera shims; clear or translucent PETG for the visor if you want to
  light it.

## Assembly

1. Motors onto the pads: four M3 per motor from below, in the 16 × 16 or the 19 × 19 positions of the slots.
2. On the plate, M2 from below into the printed pilot holes: the camera cradle (2 screws), the capacitor cradle
   (4) and the VTX tray (4).
3. The six standoffs; the ESC and the FC on the stack, the receiver on top. The capacitor into its cradle with a
   zip tie through the tunnel; the VTX into its tray.
4. The camera into its cradle with M2 side screws (a 19 mm camera with the two TPU shims).
5. From below: the belly tub, then the four landing pods under the motor pads, their pockets over the screw heads.
6. The arm fairings over the arms with the motor wires in their channels; the motor bumpers round the pads.
7. From above: the top shell, the halo visor on the nose, the deck onto the standoffs through the shell's roof.
   The tail unit on the deck's tail with the SMA through its raked bore; the lollipop on the SMA; the battery
   pad on the deck; the strap through the deck's slots.

> [!IMPORTANT]
> The model has **no fasteners** for the shells, the fairings, the visor or the landing pods: no screw bosses,
> no clips. They locate on the carbon and need fixing in your build (tape, a bead of flexible adhesive, or a
> clip you design). It is the first open question below.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo packs (and Li-ion
> packs) in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX lives in a
> closed tail: do not run it at full power on the ground. Check your local rules for long-range flying before
> you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/comet/`. From this directory:

```sh
uv sync --frozen
uv run --frozen comet check          # skeleton, printed parts, stance: about 20 seconds
uv run --frozen comet analyse        # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen comet export   # cut, print, assembly files
xvfb-run -a uv run --frozen comet render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`comet all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export still
writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          main_plate_6mm_x1 and top_deck_2mm_x1: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     comet_frame.step/.stl, comet_complete.step/.stl, Comet-7inch.FCStd (frame, accessories, gear)
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, cut sheet, parts/ (every printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size, hardware, notes
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Fastening the shell:** no screw bosses or clips are modelled for the top shell, the belly tub, the arm
  fairings, the visor or the landing pods. This is the biggest gap in the design.
- **Rush Tank Max Solo:** the envelope is a class, not a manufacturer drawing. Test-fit it.
- **VTX cooling:** there is no thermal analysis. The rearmost roof slot over the tail bay sits about a
  millimetre under the tail unit's base, and the nozzle's bore is blind.
- **The halo visor:** no LED is modelled behind it, nor its wiring.
- **Two spare holes:** the plate carries two M2 holes at the tail (±7.5, −80.5) that no printed part uses; they
  sit under the VTX tray's floor.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction; the TPU pods and bumpers have no
  impact analysis.

## The family

Comet runs on the Armor Line engine, shared with [Griffin 7"](../griffin/), [Badger 7"](../badger/),
[Mirage 7"](../mirage/), [Vulcan 7"](../vulcan/), [Blizzard 7"](../blizzard/), [Hawk 7"](../hawk/),
[Fastback 7"](../fastback/), [Eagle 7"](../eagle/) and [Valkyrie 7"](../valkyrie/). That engine's module set
(params, geometry, shell, accessories, print checks, exports) descends from the Shell Line code of
[Swift 7"](../swift/). Comet is the only stretched X of the line.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
