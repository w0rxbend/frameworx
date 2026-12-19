# Eagle 7"

**A 7-inch deadcat in a stealth-fighter suit: a graphite shell with a knife-edge chine, twin canted V-fins,
gold trim, and under it all a monolithic 8 mm unibody carbon plate stiffened at the roots by a bolted 2.5 mm
carbon brace. In v1.2 every piece of that shell is bolted, pinned or trapped on, and the arms stopped ringing
in the props' band.**

![Eagle 7", assembled, from the front](exports/renders/hero.png)

Eagle is the stealth fighter of the frameworx **Armor Line**: ten durable 7-inch frames that share one engine
template and wear very different printed armor. Most of the line clamps replaceable arms in a carbon sandwich;
Eagle, with [Comet 7"](../comet/) and [Valkyrie 7"](../valkyrie/), is one of the three **unibody** members,
built around a one-piece 8 mm plate with a bolted 2.5 mm root brace plate and a 2.5 mm top deck. Every check
passes: skeleton **32/32**, printed parts **13/13** (each **10/10**), fastening **11/11**, aircraft **2/2**,
no clashes between printed parts. Tests: **43 passed**.

## At a glance

| | |
|---|---|
| Class | 7" long range, deadcat stealth fighter, part of the Armor Line |
| Layout | deadcat: front motors at ±118 / +96 mm, rear motors at ±105.5 / −110 mm |
| Wheelbase | 304 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 28.6 mm between tips, skeleton 2.5 mm outside every disc, body clearance 3.0 mm |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per bolt takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 8 mm unibody plate + bolted 2.5 mm root brace plate + 2.5 mm top deck on six M3 standoffs |
| Arms | 28 mm under the brace ear, straight taper to 17 mm at the lightened motor pad, three M3 root bolts each |
| Arm first mode | **251 Hz** with all 92.1 g a pad carries (291 Hz bare, twisting 379 Hz); target 250 Hz |
| Carbon mass | 304.5 g carbon (main plate 256.0 + brace plate 34.6 + deck 13.9) + 7.1 g aluminium standoffs |
| Printed shell | 13 part designs, 23 pieces (21 in the assembly), ≤ 171.5 g if printed solid |
| Hardware | 70 screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 washers: 69.6 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** 35° SMA, **one** lollipop antenna |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four canted octagonal TPU landing claws; the belly rides 18.2 mm above the ground |
| Checks | skeleton 32/32, printed parts 13/13 (10/10 each), fastening 11/11, aircraft 2/2, pytest 43 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest gaps: no fasteners for the shell, arm covers, strakes or landing claws, two
unused tail holes in the carbon, and arms whose real first bending mode sat inside the props' cruise band. All
four are fixed in the model, not in the prose.

**1. Every printed part is fastened and proven on the solids.** Every screw is declared one by one in
`src/eagle/fastening.py` (86 positions declared, 70 fitted), and `eagle check` proves each has its hole, its
thread, a seat under its head, room for the head, a straight path for the driver and enough thread. The two
unused v1.1 tail holes are gone: every hole in carbon belongs to a real declared screw.

**2. The motor screws are full screws, both patterns checked.** M3 × 12 socket heads (4.0 mm engagement in the
motor) are checked in both the 16 × 16 and 19 × 19 slot positions against every printed part; the canted
octagonal claw carries four blind head pockets and comes off to reach them.

**3. The arms clear the 110–190 Hz prop band.** v1.1 put the first bending mode at 160 Hz with a bare 62 g tip
on the 6.5 mm plate — only 134 Hz once the claw, collar and pad carbon were actually counted. v1.2 moves the
unibody plate to 8 mm, bolts a 2.5 mm carbon root brace with ears out to u = 80 mm (outer M3 bolt at u = 74 mm),
uses a 28 → 17 mm straight taper with lightened motor pads, and thins the claws and collars: **251 Hz** on the
governing 152.4 mm rear deadcat arm with all 92.1 g counted (**291 Hz** bare, **379 Hz** twisting).

**4. One strict check set across the line.** Every printed part now passes 10 checks instead of 7 (including
mounting clearance along its assembly path, true rotation-only identical prints — no mirrored left-hand
strakes — and a verified load path to the carbon), plus 11 dedicated fastening checks and 2 aircraft checks.

## How it is held together

Three kinds of joint, each checked directly on the solids:

- **Screws.** 86 positions are declared (70 fitted: the motors have two patterns and use one). Screws into
  plastic use M3 × 4 mm brass heat-set inserts with 1.5 mm of wall round the bore, or self-tapping M2 screws
  into 1.8 mm pilots with at least 3.0 mm of engagement. Screws into metal go into aluminium standoffs or M3
  nyloc nuts.
- **Trapped parts.** Every part retained by shape is shaken 0.6 mm along all six directions of its local frame
  and must collide with the carbon or bolted mating parts in every direction.
- **One glued face:** the TPU battery pad bonded to the top deck (2696 mm² of contact).

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 6x M3 heat-set inserts in its lugs, pressed in from the split | hull clamshell > main_plate |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | hull clamshell > main_plate |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | tail/deck_0 > top_deck |
| `arm_fairing_front` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > main_plate |
| `arm_fairing_rear` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat rear_right > main_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the claw's into nyloc nuts | pad clamp front_right > main_plate |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > main_plate |
| `side_accent` | 2x M2 x 6 pan head driven horizontally from inside the top shell into its pilots | side/right_0 > fuselage_top > hull clamshell > main_plate |
| `camera_cradle` | 2x M2 x 12 from below through the main plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > main_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > main_plate |
| `vtx_tray` | 4x M2 x 12 from below through the main plate, self-tapping into its 4.1 mm floor | vtx/0 > main_plate |
| `cap_cradle` | 4x M2 x 14 from below through the main plate and root brace plate; one zip tie through the tunnel under the capacitor | cap/0 > main_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the joints work:

- **The hull is a clamshell on the brace ears.** The top shell lowers over the finished skeleton and sits flush
  on the four brace-plate ears at Z = 10.5 mm; the belly tub comes up from below and bears flush on the
  underside of the unibody plate at Z = 0. Six M3 × 10 socket heads up through counterbored belly lugs into M3
  heat-set inserts in the top shell's lugs clamp the carbon between them.
- **Gold four-gill strakes bolt on from inside on the bench.** Each strake is fore-aft symmetric about Y = 0 so
  one print fits both flanks (rotated 180° about Z, no slicer mirroring needed), held by two M2 × 6 pan heads
  driven horizontally through flat internal pads in the top shell before the shell goes on the frame.
- **V-fin tail bolts onto the rear standoffs.** Two lugs at the front of the tail unit sit flush on the deck at
  Z = 42.0 mm and take the two M3 × 10 rear deck screws into the rear standoffs.
- **Faceted arm covers drop over the arms with a cross-pin under the carbon.** Each cover sits on the arm's top
  face between the brace ear tip (throat cheeks stop it inboard) and the motor collar (outboard), locked down
  by one M3 × 30 button head under the arm into an M3 insert. Printed roof down; front and rear pairs match the
  two deadcat arm lengths.
- **Gold collar and octagonal claw clamp the motor pad.** Two M3 × 14 button heads with washers down through
  ears across the pad into M3 nyloc nuts in hex pockets under the claw clamp the pad cleanly.
- **Camera pivot ports and motor-wire ports.** The camera drops in through the nose window and its M2 × 6 pivot
  screws enter through 5 mm flank ports. Motor wires enter the hull through 9 × 5 mm ports above each brace ear.

![Every screw, in gold, through the ghosted shell](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 4 | 1.0 | side |
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 12 pan head screw | 6 | 2.2 | cradle, vtx |
| M2 x 14 pan head screw | 4 | 1.6 | cap |
| M3 x 6 button head screw | 4 | 2.1 | deck |
| M3 x 10 button head screw | 2 | 1.4 | tail |
| M3 x 10 socket head screw | 6 | 5.2 | hull |
| M3 x 12 button head screw | 2 | 1.6 | frame |
| M3 x 12 socket head screw | 16 | 15.5 | motor |
| M3 x 14 button head screw | 8 | 7.1 | pod |
| M3 x 16 button head screw | 12 | 11.7 | frame |
| M3 x 30 button head screw | 4 | 6.5 | fairing |
| M3 heat-set insert, 4 mm long (4 mm bore) | 10 | 2.6 | hull, fairing |
| M3 nyloc nut | 16 | 9.6 | frame, pod |
| M3 washer, 7 mm | 8 | 1.0 | pod |
| contact adhesive or 3M VHB | 1 | 0.0 | battery_pad |

Of the 86 declared screw positions, **34** are reachable as built, **48** sit behind a part that comes off
first (motor screws behind the claws, pod bolts under the props, stack deck screws under the battery, inner
brace bolts behind the belly) and **4** are driven on the bench (the two gold side strakes).

## The idea behind the style

Eagle is drawn like a fifth-generation fighter: flat planes, one hard crease down each flank, canted tails,
and graphite paint accented with gold.

- **The chine.** Every section of the top shell runs: a straight skirt over the plate's edge, then a **7 %
  outward flare** to a sharp chine at 44 % of the height, then one straight facet in to a narrow crown.
- **The V-tail.** Two outward-canted stealth fins sweep aft from the deck's tail around a central 35° SMA
  turret. No GPS and no action-camera shoe on this one.
- **Faceted arm covers.** Each arm wears a gable-ridge cover printed roof down, with front and rear pairs sized
  to the deadcat's 152.1 mm front and 152.4 mm rear arms.
- **Gold trim.** Symmetric four-gill stealth strakes bolted along the lower chine facet and low gold TPU motor
  collars.
- **Canted octagonal stealth claws.** Four thin-walled hollow octagonal TPU claws raked 4.5 mm outward along
  their arm axes (so all four corners share one Z-rotated print), keeping the belly 18.2 mm above the ground.

![The shell without the electronics](exports/renders/skin.png)

![From behind: the twin V-fins round the SMA turret](exports/renders/complete_rear.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every screw.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting, on the stack standoffs |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the FC |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray with 4.1 mm floor |
| Camera | 22 × 22, lens Ø14 | 19-22 mm analog; TPU shims for a 19 mm camera included |
| Capacitor | Ø13 × 27 | lying across the front of the brace plate in its own cradle |
| VTX antenna | stem 30, head Ø26 × 12 | lollipop on a 35° raked SMA, clear of every prop disc |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on a 2.6 mm TPU pad |
| Motor screws | M3 × 12 socket head | checked in both 16 × 16 and 19 × 19 positions, 4.0 mm into motor |

## The arm study

Euler-Bernoulli cantilever on the governing longer rear deadcat arm (`U_MOTOR = 152.4 mm`), woven carbon
(E = 60 GPa, 600 MPa, G = 4.5 GPa), rigid inboard of the hull line (`u = 46 mm`). From `u = 46` to `u = 74 mm`
the 8 mm unibody plate and bolted 2.5 mm brace ear bend as one 10.5 mm bolted section; past `u = 74 mm` the
unibody arm bends alone. First bending mode by Rayleigh's quotient on the static deflected shape, carrying all
**92.1 g** on the pad (55 g motor + 9.5 g prop + 2 g nut + 6.4 g pad carbon + 4.6 g collar + 7.5 g claw +
7.1 g tip hardware) and **10.7 g** of fairing and pin along the free arm (from `exports/analysis/studies.txt`):

| Arm, free length to the motor | Mass, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz | Bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6.5 mm, bare 62 g tip | 18.6 | 62.0 | 66.6 | 536.6 | 1032 | 4129 | 160 | 155 | 240 |
| v1.1 with what its pad carried | 18.6 | 88.7 | 66.6 | 536.6 | 1032 | 4129 | 134 | 153 | 219 |
| + 8 mm unibody plate | 22.9 | 92.1 | 124.3 | 660.4 | 1564 | 5082 | 178 | 207 | 278 |
| + 2.5 mm brace ears, bolt at u = 74 | 15.0 | 92.1 | 174.2 | 719.7 | 1302 | 2596 | 211 | 245 | 306 |
| **+ straight taper 28 -> 17 mm (Eagle)** | **21.2** | **92.1** | **249.3** | **2066.3** | **2025** | **6278** | **251** | **291** | **379** |

Target: **≥ 250 Hz** first bending and twisting modes (well clear of the 110–190 Hz once-per-revolution prop
band between hover and hard cruise).

![From below: the belly tub, the six hull screws and the four raked landing claws](exports/renders/belly.png)

## Check results (latest run)

`just check eagle`, everything passes:

- **Skeleton 32/32:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  walled round (stack, brace, standoffs, motors); props clear each other (28.6 mm tip gap) and the skeleton
  stays 2.5 mm outside every disc; lollipop clears every disc; ESC, FC, receiver, VTX, camera 20-45° sweep,
  battery and capacitor all fit and clear each other; narrowest carbon webs are 2.94 mm (`main_plate`),
  3.28 mm (`brace_plate`) and 2.40 mm (`top_deck`) against the 2.0 mm limit; mass 304.5 g carbon + 7.1 g
  standoffs (limit 315 g).
- **Printed parts 13/13**, each **10/10**: one valid solid; clear of the frame; clear of electronics, motors
  and prop discs; lies on a flat face; fits a 220 mm bed; prints without supports within declared limits; thin
  walls within share; clears the skeleton along its mounting path; every multi-piece copy is a pure Z-rotation
  of one print; fastened with a verified load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** all 86 screw positions pass hole, thread, length, seat, head room and driver path;
  all 9 captures lock in all 6 directions; battery pad bond has 2696 mm² contact; all 22 printed pieces reach
  the carbon; all 32 motor screw positions clear every printed part; hardware list totals 16 lines, 105 pieces,
  69.6 g.
- **Aircraft 2/2:** stands level on 4 landing claws at Z = −22.0 (next lowest part 16.5 mm up, belly 18.2 mm
  up); arms reach 251 Hz bending (291 Hz bare) and 379 Hz twisting.
- **Tests:** `just test eagle`: **43 passed**.
- **Lint & guards:** `just lint eagle`, `just guard frames/eagle`, `just catalog eagle`: clean.

## Print limits, declared honestly

Each printed part declares its bridge, overhang and thin-wall limits; the check allows +5 mm² over the
declared area. Measured values on the bed:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 2160 (2800) | 372 (600) | 1.8 % (9 %) |
| `belly_tub` | 126 (1500) | 0 (180) | 3.8 % (9 %) |
| `tail_unit` | 0 (350) | 23 (520) | 0.5 % (8 %) |
| `arm_fairing_front` | 7 (40) | 57 (60) | 0.5 % (8 %) |
| `arm_fairing_rear` | 6 (40) | 58 (60) | 0.5 % (8 %) |
| `motor_pod` | 141 (260) | 0 (60) | 0.0 % (6 %) |
| `landing_leg` | 168 (180) | 0 (240) | 4.7 % (6 %) |
| `side_accent` | 2 (40) | 9 (40) | 1.8 % (6 %) |
| `camera_cradle` | 7 (15) | 6 (15) | 0.8 % (6 %) |
| `camera_shim` | 0 (0) | 0 (0) | 0.4 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 3.8 % (6 %) |
| `cap_cradle` | 43 (60) | 0 (60) | 2.9 % (6 %) |
| `battery_pad` | 0 (0) | 0 (0) | 0.0 % (6 %) |

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (main plate 256.0 + brace plate 34.6 + deck 13.9) | 304.5 |
| Standoffs (aluminium, 6 pieces) | 7.1 |
| Hardware (70 screws, 10 inserts, 16 nuts, 8 washers) | 69.6 |
| Shell and TPU, if printed solid | ≤ 171.5 |

Of the printed mass, PETG/ASA is ≤ 112.5 g and TPU 95A is ≤ 59.0 g (including the two 19 mm camera shims,
which are not in the assembly). At typical 20–40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `main_plate` | 8.0 mm | 1 | 256.0 g |
| `brace_plate` | 2.5 mm | 1 | 34.6 g |
| `top_deck` | 2.5 mm | 1 | 13.9 g |

### Printed parts (`exports/print/`)

| Part | What it is | Material | Qty | Print face | Mass (each, solid) |
|---|---|---|---:|---|---:|
| `fuselage_top` | Top fuselage shell (chined stealth body) | PETG/ASA, graphite | 1 | underside down | 37.9 g |
| `belly_tub` | Belly tub | PETG/ASA, near-black | 1 | underside down | 15.8 g |
| `tail_unit` | Antenna tail unit (V-fins + 35° SMA turret) | PETG/ASA, graphite | 1 | underside down | 10.6 g |
| `arm_fairing_front` | Arm fairing, front | PETG/ASA, graphite | 2 | top down | 8.8 g |
| `arm_fairing_rear` | Arm fairing, rear | PETG/ASA, graphite | 2 | top down | 8.9 g |
| `motor_pod` | Motor bumper collar | TPU 95A, gold | 4 | underside down | 4.6 g |
| `landing_leg` | Landing claw (canted octagonal) | TPU 95A, near-black | 4 | top down | 7.5 g |
| `side_accent` | Side accent strake (four-gill, symmetric) | PETG/ASA, gold | 2 | underside down | 1.6 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | underside down | 2.0 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | outer side down | 0.2 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | underside down | 6.4 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | underside down | 1.2 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | top down | 10.2 g |

![Exploded: unibody plate, brace, deck and shells lifted apart](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 8 mm unibody plate (`274 × 244 mm`), 2.5 mm root brace plate and 2.5 mm top deck from
  `exports/cnc/*.dxf` (STEP and STL are the same faces, extruded).
- **Print files** in `exports/print/` are already oriented for printing (STL, 3MF and STEP per part). Every
  part fits a 220 mm bed; the top shell is the largest at 86 × 166 × 38 mm.
- **No slicer mirroring:** every multi-copy part (`arm_fairing_front` ×2, `arm_fairing_rear` ×2, `motor_pod` ×4,
  `landing_leg` ×4, `side_accent` ×2) is a pure Z-rotation of one print file.
- **Inserts and pilots:** M3 heat-set inserts are 4 mm long in 4.0 mm bores (6 in `fuselage_top` lugs, 1 in each
  arm fairing boss). M2 self-tapping screws use 1.8 mm pilots.

## Assembly

1. Press the 10 M3 heat-set inserts into `fuselage_top` (6 lugs from the split) and the 4 arm fairings (1 each).
2. On the bench, bolt the two gold `side_accent` strakes onto `fuselage_top` from inside with 4× M2 × 6 pan head
   screws.
3. Bolt `brace_plate` onto `main_plate` with the 4× M3 × 16 stack screws (into `standoff_stack_0..3`), 8× M3 × 16
   inner/outer arm root screws (into M3 nyloc nuts on top), and 4× M2 × 14 screws up into `cap_cradle`.
4. Bolt the 2 rear standoffs onto `main_plate` (2× M3 × 12 button head), `vtx_tray` (4× M2 × 12 pan head) and
   `camera_cradle` (2× M2 × 12 pan head) from below.
5. Fit the ESC, FC, receiver, capacitor (zip tie through its cradle) and VTX.
6. Mount the four motors onto the pads with 16× M3 × 12 socket heads from below (16 × 16 or 19 × 19 pattern).
7. Drop the 4 arm fairings (front pair forward, rear pair aft) over the arms with motor wires inside, and lock
   each with its M3 × 30 cross pin. Fit the 4 gold motor collars from above and 4 octagonal claws from below,
   clamping each pad with 2× M3 × 14 button heads, washers and M3 nyloc nuts.
8. Lower `fuselage_top` over the skeleton onto the brace ears, bring `belly_tub` up from below, and clamp them
   with 6× M3 × 10 socket heads through the belly's counterbored lugs.
9. Fit the camera through the nose window and drive its 2× M2 × 6 pivot screws through the flank ports (with the
   TPU shims for a 19 mm camera).
10. Bolt `top_deck` onto the 4 front standoffs (4× M3 × 6 button head) and `tail_unit` + `top_deck` onto the 2
    rear standoffs (2× M3 × 10 button head). Fit the SMA bulkhead and lollipop, glue `battery_pad` to the deck,
    and thread the battery strap.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion packs
> in a fire-safe bag, never leave them charging unattended, and retire puffy ones. Do not run the VTX at full
> power on the ground without airflow. Check local rules before flying long range.

## Rebuild it

Everything is generated from `src/eagle/`. From the repo root:

```sh
just check eagle
just analyse eagle
just export eagle
just render eagle
just test eagle
just lint eagle
```

## Exports

```
exports/
  cnc/          main_plate_8mm_x1, brace_plate_2.5mm_x1, top_deck_2.5mm_x1: DXF + STEP + STL
  print/        stl/, 3mf/, step/: all 13 printed parts in print orientation
  assembly/     eagle_frame.step/.stl, eagle_complete.step/.stl, Eagle-7inch.FCStd (120 objects)
  analysis/     studies.json, studies.txt
  renders/      hero, detail, fastening, cut sheet, and parts/ (every printed part on the bed)
  GALLERY.md    every render with a caption
  manifest.json motors, heights, arm study, carbon, printed parts, hardware list and every joint
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Props in view:** the deadcat spreads the front props wide, but no camera FOV ray-trace is run in code.
- **Rush Tank Max Solo:** the VTX envelope is a class, not a manufacturer drawing; test-fit yours first.
- **VTX cooling:** there is no thermal analysis; keep airflow in mind on the bench.
- **Arm dynamics:** the 251 Hz mode is an Euler-Bernoulli / Rayleigh calculation that omits inboard plate
  flexibility, joint damping and prop gyroscopics; expect the physical tap test 10–15 % lower.
- **Bridges** are computed from the STL geometry, not yet proven on a physical printer.

## The family

Eagle runs on the Armor Line engine shared across the ten 7-inch Armor Line frames, alongside its unibody
siblings [Comet 7"](../comet/) and [Valkyrie 7"](../valkyrie/) and its deadcat sandwich sibling
[Hawk 7"](../hawk/), descending from the Shell Line engine of [Swift 7"](../swift/).

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
