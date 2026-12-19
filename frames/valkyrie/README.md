# Valkyrie 7"

**A 7-inch deadcat winged interceptor: a pearl-white gull-wing canopy, twin swept winglets round the 35° SMA
spire, amethyst four-gill strakes and motor bumpers, canted octagonal TPU landing claws, and underneath it all
an 8 mm unibody carbon plate stiffened at the arm roots by a bolted 2.5 mm carbon brace plate — every printed
part fastened, every screw checked in 3D, and the arms ringing at 253 Hz.**

![Valkyrie 7", assembled, from the front](exports/renders/hero.png)

Valkyrie is the sci-fi interceptor of the frameworx **Armor Line**: ten 7-inch frames that share one engineering
standard and wear distinct printed shells. Most of the line clamps replaceable arms in a carbon sandwich;
Valkyrie, with [Comet 7"](../comet/) and [Eagle 7"](../eagle/), is a **unibody** member. In v1.2, every
printed part is mechanically fastened (or glued, for the battery pad) and verified by geometry checks for hole
walls, thread engagement, head seat, head room, straight driver access, six-direction capture and load path
back to carbon. Every check passes:
skeleton **32/32**, printed parts **13/13** (each **10/10**), fastening **11/11**, aircraft **2/2** (stance
and arm first bending mode), no clashes between printed parts. Tests: **44 passed**.

## At a glance

| | |
|---|---|
| Class | 7" long range, sci-fi winged interceptor, part of the Armor Line |
| Layout | deadcat: front motors at ±118 / +96 mm, rear motors at ±107 / −110 mm |
| Wheelbase | 305.1 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 28.5 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per bolt takes 16 × 16 and 19 × 19 M3 (M3 × 12 socket head) |
| Stack | 30.5 × 30.5 M3 (sized for a 42 × 40 FC over a 46 × 44.5 4-in-1 ESC) |
| Skeleton | 8 mm unibody carbon plate (body, tapered arms, lightened 38 mm pads) + 2.5 mm carbon root brace plate + 2 mm deck on six aluminium standoffs |
| Arms | 8 mm thick, braced by 2.5 mm ears out to u = 75 mm, straight taper 28 → 17 mm to the pad; **253 Hz** first bending mode with all **92.7 g** carried (**294 Hz** bare), **378 Hz** twisting |
| Carbon mass | 296.0 g carbon (main plate 249.9 + brace plate 35.0 + deck 11.1) + 6.9 g aluminium standoffs |
| Printed shell | 13 part designs, 23 pieces (21 in the assembly), ≤ 170.8 g if printed solid |
| Hardware | 70 fitted screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 M3 washers, 69.2 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** 35° SMA, **one** lollipop antenna |
| Camera | analog 19-22 mm in the nose, 20-45° tilt (pivot screws accessible through hull flank ports) |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four canted octagonal TPU landing claws; the belly rides 16.2 mm above the ground |
| Checks | skeleton 32/32, printed parts 13/13 (10/10 each), fastening 11/11, aircraft 2/2, no clashes, pytest 44 passed |

## What it is

- Layout **deadcat**, wheelbase **305.1 mm**, props **7"** (tightest tip gap **28.5 mm**, between the front and
  rear prop on each side), motors **2806.5 / 2807** on M3 slots for both 16 × 16 and 19 × 19 patterns.
- Skeleton: a monolithic **8 mm** unibody carbon `main_plate` (body, four tapered arms, four 8 mm lightening
  windows per 38 mm pad, zero unused holes), a bolted **2.5 mm** carbon `brace_plate` with root ears extending
  along each arm to u = 81 mm (clamped by the 4 stack bolts, 4 inner arm bolts at u = 36 mm, and 4 outer ear
  bolts at u = 75 mm), and a **2 mm** `top_deck` on **six M3 aluminium standoffs** (4 × 28 mm stack standoffs
  on the brace plate, 2 × 30.5 mm rear standoffs directly on the main plate).
- Arm dynamics (Euler-Bernoulli beam + Rayleigh quotient, woven carbon E = 60 GPa, 600 MPa, governed by the
  longer 153.5 mm rear arm): **253 Hz** first bending mode with all **92.7 g** carried on the pad (**294 Hz**
  with motor, prop and nut only), **378 Hz** twisting, **253.2 N/mm** vertical stiffness, **2023 N** up and
  **6272 N** sideways static load at the motor, for **21.2 g** of free arm.
- Inside: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in a
  bolted tray (4.2 mm floor, 4 × M2 × 12 from below), a **19-22 mm** camera in a bolted cradle (2 × M2 × 12 from
  below, 2 × M2 × 6 pivot screws through hull flank ports, TPU shims for 19 mm), a Ø13 × 27 capacitor in a
  bolted cradle (4 × M2 × 14 through both main plate and brace plate), a **35° SMA lollipop** clear of every
  prop disc, and the battery on a glued TPU pad on the deck.
- Every printed part is mechanically fixed or glued: top canopy and belly tub clamp onto the carbon ears with
  6 × M3 × 10 socket screws into M3 heat-set inserts; amethyst strakes bolt horizontally from inside the canopy
  with 2 × M2 × 6 each; twin-winglet tail bolts through two lugs with the rear deck screws (2 × M3 × 10);
  front and rear gable-ridge arm fairings drop over the arms between brace ear and collar and lock with an
  M3 × 30 cross-pin under each arm; amethyst motor bumper collars and dark canted octagonal landing claws clamp
  each motor pad with 2 × M3 × 14 bolts, washers and nyloc nuts in hexagonal pockets.

## The idea behind the style

Valkyrie is drawn like a hangar interceptor: pearl-white gull-wing canopy, twin swept tail winglets flanking
the raked SMA spire, faceted gable-ridge arm covers, and amethyst four-gill trim.

- **Gull-wing flanks.** Every section of the top canopy tucks in at the parting line (0.96 of half-width),
  flares out to a crisp **1.04** vertical gull-wing chine belt along the waist, tucks back in to 0.94 above the
  chine, and rises to the crown. The vertical belt keeps the gull-wing silhouette while giving the amethyst
  strakes a dead-flat seating plane and flat interior screw seats.
- **Twin winglets.** Two swept fins on the deck's tail cant outward by 14.5 mm over their 24 mm height, with a
  35° SMA spire between them and two mounting lugs over the rear standoffs clear of the winglet roots.
- **Faceted gable-ridge arm fairings.** Each arm wears a roof-down printed gable-ridge cover with a 4 mm wire
  tunnel, throat cheeks that stop against the brace-plate ear tip, and a single M3 × 30 cross-pin under the arm.
  Because the deadcat rear arms are 1.4 mm longer than the front ones, front and rear fairings come as separate
  pairs (`arm_fairing_front` × 2 and `arm_fairing_rear` × 2), each pair using one print rotated about Z.
- **Amethyst trim.** A four-gill strake bolted flush along each flank (fore-aft symmetric, so one file prints
  both sides without mirroring) and four low TPU motor bumper collars.
- **Canted octagonal landing claws.** Four thin-walled octagonal TPU cups raked 4.5 mm outward along each arm
  axis (aligned to the arm's own frame so all four corners print from one file), pocketed for 16 × 16 and
  19 × 19 M3 motor screw heads, holding the belly 16.2 mm off the ground.
- **Colour:** pearl white for the canopy, tail and arm fairings; slate for the belly tub; amethyst for the
  flank strakes and motor bumpers; dark TPU for the landing claws, battery pad and camera shims.

![Without the electronics: the pearl-white canopy and its amethyst trim](exports/renders/skin.png)

![Every screw, in amethyst, through the ghosted canopy](exports/renders/fastening.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every screw.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting, on the stack standoffs |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the FC |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a bolted tray (4.2 mm floor) in the tail bay |
| Camera | 22 × 22, lens Ø14 | 19-22 mm analog; TPU shims for 19 mm; pivot screws through hull flank ports |
| Capacitor | Ø13 × 27 | lying across the frame in a bolted cradle on the brace plate |
| VTX antenna | stem 30, head Ø26 × 12 | lollipop on an SMA raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on a 2.6 mm glued TPU pad |
| Motor screws | 16 × M3 × 12 socket head | 4 mm engagement in motor, both 16 × 16 and 19 × 19 positions checked |

No GPS and no action-camera mount on Valkyrie (`HAS_GPS = False`, `HAS_ACTION_CAM = False`).
**Test-fit your own VTX before printing its tray**: the Rush Tank Max Solo envelope is a class, not a drawing.

## Design decisions and why

- **8 mm unibody + 2.5 mm bolted root brace.** v1.1's 6 mm unibody arm rang at 119 Hz once its real pad mass
  (motor, prop, nut, claw, collar and pad carbon) was counted — right inside a 7" prop's 110-190 Hz cruise
  band. Thickening the unibody plate to 8 mm, adding a 2.5 mm carbon root brace plate bolted out to u = 75 mm
  (cutting the free arm length to 78.5 mm), using a 28 → 17 mm straight taper, and lightening the motor pads
  with four 8 mm windows lifts the first bending mode to **253 Hz** with all **92.7 g** on the pad (**294 Hz**
  bare) and **378 Hz** in torsion.
- **No orphan holes.** v1.1's two unused tail M2 holes are gone; every hole cut in `main_plate`, `brace_plate`
  and `top_deck` carries a declared, verified fastener with ≥ 2.40 mm of carbon web.
- **Mechanical fastening everywhere.** Every shell, strake, fairing, collar, claw and internal bracket is
  screwed, pinned, trapped in all six directions, or glued with verified contact area. Every multi-copy part
  (`arm_fairing_front`, `arm_fairing_rear`, `motor_pod`, `landing_leg`, `side_accent`) is proven identical
  under Z rotation (`same_print` < 1% diff) — no slicer mirroring required.
- **Printability without supports.** Arm fairings print roof-down (7 mm² bridge vs 1051-1073 mm² in v1.1),
  landing claws print flange-down (0 mm² overhang), and strakes print flat on their inner mounting face.

### The arm study

Euler-Bernoulli cantilever on the governing longer rear arm (153.5 mm), woven carbon (E = 60 GPa, 600 MPa),
Rayleigh quotient on the static deflected shape with the full carried tip mass (**92.7 g**: 55 g motor, 9.5 g
prop, 2 g nut, 6.4 g pad carbon, 4.5 g collar, 8.2 g landing claw, 7.1 g screws/nuts/washers) and **10.1 g**
of fairing and pin spread along the free arm (from `exports/analysis/studies.txt`):

| Arm, free length to the motor | Mass, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz | Bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6 mm, bare 62 g tip | 17.0 | 62.0 | 50.5 | 463.3 | 871 | 3775 | 140 | 135 | 214 |
| v1.1 with what its pad carried | 17.0 | 86.0 | 50.5 | 463.3 | 871 | 3775 | 119 | 134 | 196 |
| + 8 mm unibody plate | 22.1 | 92.7 | 124.8 | 630.6 | 1549 | 4939 | 179 | 208 | 272 |
| + brace ears and bolt at u = 75 | 14.6 | 92.7 | 173.1 | 684.1 | 1287 | 2540 | 210 | 245 | 298 |
| **+ straight taper 28 → 17 mm (Valkyrie)** | **21.2** | **92.7** | **253.2** | **2105.6** | **2023** | **6272** | **253** | **294** | **378** |

Target: ≥ 250 Hz first bending mode and twisting mode (prop once-per-rev cruise band: 110-190 Hz). Expect the
real built arm within 10-15% below the beam model; tap-test the first build.

## Check results (latest run)

`just check valkyrie` — everything passes:

- **Skeleton 32/32:** every carbon plate and standoff is one valid solid; zero overlap; every bolt has its
  walled hole (stack, brace, standoffs, 16 × 16 and 19 × 19 motors); props clear each other (28.5 mm tip gap)
  and skeleton stays 2.5 mm outside every disc; lollipop clears every prop disc; ESC, FC, receiver, VTX,
  camera 20-45° sweep, battery and capacitor all fit and clear each other; narrowest carbon webs are 2.94 mm
  (`main_plate`), 3.28 mm (`brace_plate`) and 2.40 mm (`top_deck`, limit 2.0 mm); mass 296.0 g carbon + 6.9 g
  standoffs (limit 310 g).
- **Printed parts 13/13**, each **10/10**: one valid solid; clear of frame; clear of electronics, motors and
  prop discs; flat bed contact ≥ 20 mm²; fits 220 mm bed; prints without supports within declared limits; thin
  walls within limit; mounts cleanly along its mounting direction; every copy is one identical Z-rotated print;
  fastened with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** all 86 screw declarations (70 fitted + 16 alternative 16 × 16 motor positions) pass hole,
  thread, length, seat, head room and driver-path checks (34 reachable as built, 48 behind a removable part,
  4 bench); 9 captures trapped in all 6 directions; 1 glued bond (2696 mm²); all 22 printed pieces have a load
  path to carbon; all 32 motor screw positions clear every printed part; hardware BOM adds up (16 lines, 105
  pieces, 69.2 g).
- **Aircraft 2/2:** stands level on 4 landing claws at Z = −20.0 (belly 16.2 mm up, fairing pin boss 14.6 mm up);
  arms reach 253 Hz bending (294 Hz bare) and 378 Hz torsion.
- **Tests:** `just test valkyrie`: **44 passed**.
- **Lint & guard:** `just lint valkyrie` and `just guard frames/valkyrie`: clean.

![From below: the belly window, the six hull screws and the four raked landing claws](exports/renders/belly.png)

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the declared
number. Measured values:

| Part | Print face | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---|---:|---:|---:|
| `fuselage_top` | underside down | 2134 (2800) | 331 (600) | 1.8 % (9 %) |
| `belly_tub` | underside down | 126 (1500) | 0 (180) | 4.1 % (9 %) |
| `tail_unit` | underside down | 0 (350) | 23 (520) | 0.5 % (8 %) |
| `arm_fairing_front` | top down | 7 (40) | 13 (60) | 1.5 % (8 %) |
| `arm_fairing_rear` | top down | 7 (40) | 13 (60) | 1.0 % (8 %) |
| `motor_pod` | underside down | 137 (260) | 0 (60) | 0.8 % (6 %) |
| `landing_leg` | top down | 173 (180) | 0 (240) | 0.4 % (6 %) |
| `side_accent` | outer side down | 5 (10) | 0 (10) | 1.0 % (6 %) |
| `camera_cradle` | underside down | 7 (15) | 6 (15) | 0.6 % (6 %) |
| `camera_shim` | outer side down | 0 (0) | 0 (0) | 0.5 % (6 %) |
| `vtx_tray` | underside down | 0 (25) | 0 (15) | 3.2 % (6 %) |
| `cap_cradle` | underside down | 55 (60) | 0 (60) | 3.7 % (6 %) |
| `battery_pad` | top down | 0 (0) | 0 (0) | 0.0 % (6 %) |

## Mass and BOM (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (main plate 249.9 + brace plate 35.0 + deck 11.1) | 296.0 |
| Standoffs (aluminium, 4 × 28 mm + 2 × 30.5 mm) | 6.9 |
| Fastening hardware (70 screws, 10 inserts, 16 nyloc nuts, 8 washers) | 69.2 |
| Printed shell and TPU, if printed solid (≤ 109.4 g PETG/ASA + ≤ 61.4 g TPU) | ≤ 170.8 |

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Size, mm | Mass (each) |
|---|---:|---:|---|---:|
| `main_plate` | 8.0 mm | 1 | 274.0 × 244.0 | 249.9 g |
| `brace_plate` | 2.5 mm | 1 | 140.9 × 127.3 | 35.0 g |
| `top_deck` | 2.0 mm | 1 | 47.0 × 98.0 | 11.1 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) | Fastening |
|---|---|---|---:|---:|---|
| `fuselage_top` | Top fuselage shell (gull-wing canopy) | PETG/ASA, pearl white | 1 | 36.6 g | 6 × M3 heat-set inserts in lugs |
| `belly_tub` | Belly tub | PETG/ASA, slate | 1 | 15.4 g | 6 × M3 × 10 socket head into canopy inserts |
| `tail_unit` | Antenna tail unit (winglets + SMA spire) | PETG/ASA, pearl white | 1 | 10.5 g | 2 × M3 × 10 button head into rear standoffs |
| `arm_fairing_front` | Arm fairing, front | PETG/ASA, pearl white | 2 | 8.1 g | 1 × M3 insert + 1 × M3 × 30 cross-pin each |
| `arm_fairing_rear` | Arm fairing, rear | PETG/ASA, pearl white | 2 | 8.3 g | 1 × M3 insert + 1 × M3 × 30 cross-pin each |
| `motor_pod` | Motor bumper collar | TPU 95A, amethyst | 4 | 4.5 g | 2 × M3 × 14 button head + washers each |
| `landing_leg` | Landing claw (canted octagon) | TPU 95A, dark | 4 | 8.2 g | 2 × M3 nyloc nuts in hex pockets each |
| `side_accent` | Side accent strake (4 gills) | PETG/ASA, amethyst | 2 | 2.0 g | 2 × M2 × 6 pan head from inside canopy each |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g | 2 × M2 × 12 from below + 2 × M2 × 6 pivot |
| `camera_shim` | Shim for a 19 mm camera (optional) | TPU 95A | 2 | 0.2 g | trapped on camera pivot screws |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 6.5 g | 4 × M2 × 12 from below into 4.2 mm floor |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.4 g | 4 × M2 × 14 through main + brace plates; zip tie |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g | contact adhesive or 3M VHB to top deck |

### Hardware list

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 × 6 pan head screw | 4 | 1.0 | side strakes (bench) |
| M2 × 6 socket head screw | 2 | 0.5 | camera pivot |
| M2 × 12 pan head screw | 6 | 2.2 | camera cradle (2), VTX tray (4) |
| M2 × 14 pan head screw | 4 | 1.6 | capacitor cradle |
| M3 × 6 button head screw | 4 | 2.1 | deck to stack standoffs |
| M3 × 10 button head screw | 2 | 1.4 | tail lugs + deck to rear standoffs |
| M3 × 10 socket head screw | 6 | 5.2 | hull clamshell lugs |
| M3 × 12 button head screw | 2 | 1.6 | main plate to rear standoffs |
| M3 × 12 socket head screw | 16 | 15.5 | motors (4 per motor; check motor thread depth) |
| M3 × 14 button head screw | 12 | 10.6 | stack standoffs (4), motor collar/claw ears (8) |
| M3 × 16 button head screw | 8 | 7.8 | inner & outer brace bolts into nyloc nuts |
| M3 × 30 button head screw | 4 | 6.5 | arm fairing cross-pins |
| M3 heat-set insert, 4 mm long (4 mm bore) | 10 | 2.6 | canopy lugs (6), arm fairing bosses (4) |
| M3 nyloc nut | 16 | 9.6 | brace bolts (8), landing claw ear pockets (8) |
| M3 washer, 7 mm | 8 | 1.0 | motor collar ears |
| Contact adhesive or 3M VHB | 1 | 0.0 | battery pad to top deck |

![Exploded: the shells lifted off the unibody plate and root brace](exports/renders/frame_exploded.png)

## Assembly

1. **Bench prep:** press 10 × M3 heat-set inserts (6 into `fuselage_top` lugs from the split, 1 into each of the
   4 arm fairing bosses). Bolt both `side_accent` strakes onto `fuselage_top` from inside (4 × M2 × 6 pan head).
2. **Skeleton:** lay `brace_plate` onto `main_plate`; fit the 4 × 28 mm stack standoffs (4 × M3 × 14 from below),
   the 8 brace bolts (4 inner at u = 36 mm, 4 outer at u = 75 mm, M3 × 16 into M3 nyloc nuts), and the
   2 × 30.5 mm rear standoffs (2 × M3 × 12 from below).
3. **Internal brackets & electronics:** bolt `camera_cradle` (2 × M2 × 12), `vtx_tray` (4 × M2 × 12) and
   `cap_cradle` (4 × M2 × 14 through both plates) from below. Install ESC, FC, RX, capacitor (zip tie), VTX
   and `top_deck` (4 × M3 × 6 at the stack); wait on the rear deck screws until step 6.
4. **Motors & arm armor:** bolt the four motors onto the 8 mm pads (16 × M3 × 12 socket head; check motor
   winding clearance for 4 mm engagement). Drop `motor_pod` collars over the pads, seat `landing_leg` claws
   underneath (pockets over motor screw heads, raked outward along each arm), and snug 8 × M3 × 14 + washers
   into the M3 nyloc nuts in the claw hex pockets. Drop `arm_fairing_front` and `arm_fairing_rear` over the
   arms with motor wires in their tunnels, and lock each with an M3 × 30 cross-pin under the arm.
5. **Hull clamshell:** lower `fuselage_top` onto the four brace-plate ears (routing motor wires through the four
   wire ports), bring `belly_tub` up from below, and pull them together with 6 × M3 × 10 socket screws. Insert
   the camera through the nose window and drive its 2 × M2 × 6 pivot screws through the flank ports.
6. **Tail & battery pad:** seat `tail_unit` on `top_deck`, bolt through its lugs and deck into the rear
   standoffs (2 × M3 × 10 button head), fit the 35° SMA bulkhead and lollipop, glue `battery_pad` to `top_deck`,
   and thread the battery strap through the deck slots.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion packs
> in a fire-safe bag, never leave them charging unattended, and retire puffy cells. The VTX sits in a closed
> tail bay: do not run full power on the ground. Check motor screw thread depth (4 mm enters the motor base)
> before powering up.

## Rebuild it

Everything is generated from `src/valkyrie/`. From the repository root:

```sh
just check valkyrie     # 32 skeleton, 13x10 printed, 11 fastening, 2 aircraft checks
just analyse valkyrie   # Euler-Bernoulli arm bending and torsion study
just export valkyrie    # CNC DXF/STEP/STL, print STL/3MF/STEP, assemblies + FCStd, manifest
just render valkyrie    # 30 renders + GALLERY.md
just test valkyrie      # 44 pytest invariants
just lint valkyrie      # ruff check & format
```

## Exports

```
exports/
  cnc/          main_plate_8mm_x1, brace_plate_2.5mm_x1, top_deck_2mm_x1: DXF + STEP + STL
  print/        stl/, 3mf/, step/: all 13 printed parts, in print orientation
  assembly/     valkyrie_frame.step/.stl, valkyrie_complete.step/.stl, Valkyrie-7inch.FCStd (120 objects)
  analysis/     studies.json, studies.txt
  renders/      hero, fastening, belly, xray, exploded, cut sheet, parts/ (every printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json motors, heights, arm study, carbon & printed parts, hardware BOM, every joint
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Props in view:** the deadcat spreads the front props 22 mm wider than the rear pair, but nothing models a
  camera field-of-view cone.
- **Rush Tank Max Solo:** the VTX envelope is a class, not a manufacturer drawing. Test-fit yours.
- **Arm tap test:** the 253 Hz figure is an Euler-Bernoulli + Rayleigh beam model; expect 10-15% lower on a
  built frame due to plate compliance inboard of the hull line and joint damping.
- **Bridges and overhangs** are computed from the geometry, not yet proven on a printer.

## The family

Valkyrie shares the Armor Line engineering standard with [Comet 7"](../comet/) (its stretched-X unibody
sibling on the same 8 mm plate + 2.5 mm root brace architecture), [Eagle 7"](../eagle/) (deadcat unibody
sibling), and [Hawk 7"](../hawk/) (deadcat on replaceable sandwich arms), all descending from the Shell Line
engine of [Swift 7"](../swift/).

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
