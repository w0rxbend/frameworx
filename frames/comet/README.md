# Comet 7"

**A 7-inch speedster that took "aerodynamic" personally: a cobalt teardrop shell, a cyan halo visor across
the nose, a rocket nozzle on the tail, all on an 8 mm unibody carbon plate stiffened by a bolted 2.5 mm
root brace. In v1.2 every printed piece is screwed, pinned or trapped, and the arms stopped ringing in the
props' band.**

![Comet 7", assembled, from the front](exports/renders/hero.png)

Comet is the streamliner of the frameworx **Armor Line**: a Cobalt Teardrop Speedster on a 306.9 mm
stretched X. Unlike the sandwich frames of the line, Comet — along with [Eagle 7"](../eagle/) and
[Valkyrie 7"](../valkyrie/) — keeps a **unibody** main plate whose four arms are cut from the same slab of
8 mm carbon, backed over the centre and arm roots by a bolted 2.5 mm carbon brace plate. Every check passes:
skeleton **32/32**, printed parts **12/12** (each **10/10**), fastening **11/11**, aircraft **2/2**, no
clashes between printed parts. Tests: **42 passed**.

## At a glance

| | |
|---|---|
| Class | 7" long range, Cobalt Teardrop Speedster, part of the Armor Line |
| Layout | stretched X: motors at ±107 mm across, ±110 mm fore and aft |
| Wheelbase | 306.9 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 36.2 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3 (sized for a 42 × 40 FC over a 46 × 44.5 4-in-1 ESC) |
| Skeleton | 8 mm unibody carbon main plate + 2.5 mm carbon root brace plate + 2 mm top deck on six M3 standoffs |
| Arms | 28 mm under the brace ear, straight taper to 17 mm at the motor pad |
| Arm first mode | **254 Hz** with all 92.1 g a pad carries (294 Hz with a motor and a prop only); target 250 Hz |
| Carbon mass | 293.8 g carbon (main plate 248.03 + root brace 34.65 + deck 11.12) + 6.9 g aluminium standoffs |
| Printed shell | 12 part designs, 22 pieces (20 in the assembly), ≤ 165.4 g if printed solid |
| Hardware | 68 screws (M3 and M2), 12 M3 heat-set inserts, 16 M3 nyloc nuts, 10 washers: 70.1 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| Camera | analog 19-22 mm in the nose, 20-45° tilt, above the cyan halo visor |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four low teardrop TPU landing pods; the belly rides 12.2 mm above the ground |
| Checks | skeleton 32/32, printed parts 12/12 (10/10 each), fastening 11/11, aircraft 2/2, pytest 42 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest gaps: no fasteners for the shell, fairings, visor or landing pods, two
unused tail holes in the carbon, and a 6 mm arm that rang inside the props' cruise band. v1.2 fixes all of
them in the model, not in the prose.

**1. Every printed piece is fastened and checked.** Every screw, insert, nut, washer, trapped body and
glued face is declared in `src/comet/fastening.py`, and `comet check` proves on the solids that each screw
has its hole, thread, length, head seat, head room and straight driver path. The two spare tail holes are
gone: every hole cut in carbon matches a declared screw.

**2. The motor screws are full screws.** All 32 positions across the 16 × 16 and 19 × 19 slots are checked
as M3 × 12 socket head screws (one 16-screw set is bought). Each low teardrop landing pod carries four
blind screw-head pockets on top and unbolts cleanly to reach the motor screws.

**3. The arms clear the props' cruise band.** v1.1 cut a 6 mm unibody plate with a 25 -> 14 mm taper:
138 Hz with a bare 62 g tip, and 115 Hz once the landing pod, collar and pad carbon were counted — dead
inside the 110-190 Hz once-per-revolution band of a 7" prop. Going to an 8 mm unibody plate, adding a
bolted 2.5 mm root brace plate with ears out to u = 81 mm (outer bolt at u = 75 mm), widening to a 28 ->
17 mm straight taper, and cutting four 8 mm lightening windows in each motor pad takes the first bending
mode to **254 Hz** with all 92.1 g the pad carries (**294 Hz** bare, twisting **379 Hz**).

**4. Unified strict checks.** Every printed part now passes 10/10 checks (including mounting direction,
rotational identity across copies, and a proven load path to carbon), skeleton checks cover electronics
against each other, and fastening adds 11 checks of its own.

## What it is

- Layout **stretched X**, wheelbase **306.9 mm**, props **7"** (the tightest tip gap is **36.2 mm**, across
  the front and across the rear), motors **2806.5 / 2807** on M3 slots for 16 × 16 and 19 × 19.
- Skeleton: a monolithic **8 mm** unibody carbon plate (body, four tapered arms and lightened 38 mm motor
  pads in one piece), a bolted **2.5 mm** carbon root brace plate covering the centre and extending out
  along each arm in a clamp ear, and a **2 mm** top deck on **six M3 standoffs** (four on the 30.5 stack
  atop the brace plate, 28 mm tall, and two rear standoffs on the main plate either side of the VTX,
  30.5 mm tall).
- Inside: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in a
  printed tray in the tail bay, a **19-22 mm** camera (20-45° tilt; TPU shims for a 19 mm camera are in the
  kit), a Ø13 × 27 capacitor across the front of the stack, **one** SMA lollipop clear of every prop disc,
  and the battery on the deck. No GPS and no action-camera mount: Comet keeps both off.
- The printed shell parts on the main plate's mid-plane (Z = 4.0 mm): the cobalt top shell lowers over the
  frame onto the brace ears, the dark belly tub comes up from below against the plate's underside, and six
  M3 × 10 screws pinch the clamshell onto the carbon.

## How it is held together

Three kinds of joint, each checked on the solids:

- **Screws.** 84 positions are declared (68 are fitted: both motor bolt patterns are checked and one set is
  bought). Screws into plastic go into 4 mm M3 heat-set inserts with 1.5 mm of wall round the bore, or
  self-tap (M2) into 1.8 mm pilots with at least 3 mm of thread. Screws into metal go into aluminium
  standoffs or M3 nyloc nuts.
- **Trapped parts.** Every trapped assembly is shaken ±0.6 mm along all three axes and must hit carbon (or
  its stop) in all six directions (9 captures total).
- **One glued face:** the TPU battery pad on the top deck, 2696 mm² of contact.

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 8x M3 heat-set inserts (six in its lugs, pressed in from the split; two in the nose wall) | hull clamshell > main_plate |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | hull clamshell > main_plate |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs; SMA bulkhead through its raked 6.6 mm bore | tail/deck_0 > top_deck |
| `arm_fairing` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > main_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the pod's into nyloc nuts | pad clamp front_right > main_plate |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > main_plate |
| `halo_visor` | 2x M3 x 8 button head with washers, sunk in front counterbores, into the inserts in the nose wall | visor/0 > fuselage_top > hull clamshell > main_plate |
| `camera_cradle` | 2x M2 x 12 from below through the main plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > main_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > main_plate |
| `vtx_tray` | 4x M2 x 12 from below through the main plate, self-tapping into its 4.2 mm floor | vtx/0 > main_plate |
| `cap_cradle` | 4x M2 x 14 from below through the main plate and the brace plate; one zip tie through the tunnel under the capacitor | cap/0 > main_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the joints work:

- **Clamshell on the brace ears.** The top shell sits flush on the four brace-plate ears at Z = 10.5 mm; the
  belly tub bears flush on the main plate's underside at Z = 0. Six M3 × 10 socket heads up through
  counterbored lugs outside the belly's wall pull both halves tight onto the carbon.
- **Bolted halo visor.** Two M3 × 8 button-head screws with washers sit recessed in front counterbores of
  the cyan visor bar and thread into heat-set inserts in the top shell's 5.2 mm nose wall, cleanly above
  the 8 mm plate and below the camera's field of view.
- **Pinned arm fairings.** Each streamlined fairing prints roof-down, drops over the arm between the brace
  ear tip and the motor collar, rests on the arm's top face either side of its wire tunnel, and is retained
  by one M3 × 30 cross pin under the arm into an insert in its boss. Motor wires enter the hull through a
  9 × 5 mm port above each brace ear.
- **Clamped motor pads.** Each cyan TPU motor collar lips over the 38 mm pad from above; the low teardrop
  TPU landing pod meets it from below; two M3 × 14 bolts with washers through ears either side of the pad
  thread into M3 nyloc nuts in hexagonal pockets under the landing pod.
- **Camera access with the shell on.** The camera loads last through the nose window; its two M2 × 6 pivot
  screws go in through 5 mm ports in both flanks.

![Every screw, in cyan, through the ghosted shell](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 12 pan head screw | 6 | 2.2 | cradle, vtx |
| M2 x 14 pan head screw | 4 | 1.6 | cap |
| M3 x 6 button head screw | 4 | 2.1 | deck |
| M3 x 8 button head screw | 2 | 1.2 | visor |
| M3 x 10 button head screw | 2 | 1.4 | tail |
| M3 x 10 socket head screw | 6 | 5.2 | hull |
| M3 x 12 button head screw | 2 | 1.6 | frame |
| M3 x 12 socket head screw | 16 | 15.5 | motor |
| M3 x 14 button head screw | 12 | 10.6 | frame, pod |
| M3 x 16 button head screw | 8 | 7.8 | frame |
| M3 x 30 button head screw | 4 | 6.5 | fairing |
| M3 heat-set insert, 4 mm long (4 mm bore) | 12 | 3.1 | hull, visor, fairing |
| M3 nyloc nut | 16 | 9.6 | frame, pod |
| M3 washer, 7 mm | 10 | 1.2 | visor, pod |
| contact adhesive or 3M VHB | 1 | 0.0 | battery_pad |

Total: 16 lines, 107 pieces, **70.1 g**. Of the 84 checked screw positions, 36 are reachable as built and
48 sit behind a part that comes off first (32 motor screw positions behind the landing pods, 8 collar-to-pod
bolts under the props, 4 deck stack screws under the battery, 4 inner brace bolts behind the belly).

## The idea behind the style

Comet is what happens when you draw a quadcopter the way a land-speed record car gets drawn: one smooth
teardrop, nothing sticking out that does not have to, and a single loud colour against the cobalt.

- **A teardrop in plan.** The top shell is 166.4 mm long and narrows to 23 mm at the nose and 24 mm at the
  tail, with a rounded four-step eased section rather than hard chines.
- **The halo visor.** A cyan wrap-around bar across the nose under the camera window, bolted on with two
  recessed M3 screws; print it in clear or translucent PETG to light it from behind.
- **The rocket nozzle.** The tail unit on the deck's tail is a nozzle cowl (Ø17 mm, a blind Ø11.6 mm bore)
  with the raked SMA pod behind it, bolted to the rear standoffs through two lugs.
- **Stretched X, on purpose.** The motors sit 220 mm apart fore and aft and 214 mm side to side, leaving
  room for a long body between the props and giving stretched-X straight-line tracking.
- **Colour:** cobalt top shell and arm fairings, dark belly tub, cyan tail unit, halo visor and motor
  bumpers, dark TPU for the low teardrop landing pods, battery pad and camera shims.

![Without the electronics: the cobalt teardrop speedster](exports/renders/skin.png)

![The nose: the camera window over the cyan halo visor](exports/renders/nose.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
screw.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting, on the stack standoffs |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the FC |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray in the tail bay |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera |
| Capacitor | Ø13 × 27 | lying across the frame in front of the stack, in its own cradle |
| VTX antenna | stem 30, head Ø26 × 12 | one lollipop on an SMA raked 35° back |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700 Li-ion, on a 2.6 mm TPU pad |

No GPS and no action-camera mount on this one. **Test-fit your own VTX before you print its tray**: the
Rush Tank Max Solo envelope is a class size, not a manufacturer drawing.

## The arm study

The arm is a cantilever (Euler-Bernoulli, woven carbon, E 60 GPa, 600 MPa) carrying the motor, the prop and
everything bolted to the pad. A 7" prop turns at 6 500 to 11 500 rpm from hover to a hard cruise: 110 to
190 Hz once per revolution. The target is **250 Hz**, a third above the top of that band.

What one motor pad carries: a 55 g motor, a 9.5 g prop, its 2 g nut, 6.4 g of the pad's own carbon beyond
the arm's width, a 4.6 g collar and a 7.5 g teardrop landing pod (both counted solid), and 7.1 g of screws,
nuts and washers: **92.1 g**. The fairing and its pin, 9.8 g, are spread along the arm.

| Arm, free length to the motor | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | f1, Hz | f1 bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6 mm, bare 62 g tip | 16.4 | 62.0 | 48.6 | 413.7 | 838 | 138 | 133 | 208 |
| v1.1 with what its pad carried | 16.4 | 88.2 | 48.6 | 413.7 | 838 | 115 | 131 | 190 |
| + 8 mm unibody plate | 21.3 | 92.1 | 120.1 | 563.2 | 1489 | 176 | 205 | 266 |
| + brace ears and bolt at u = 75 | 14.1 | 92.1 | 166.6 | 611.2 | 1228 | 207 | 241 | 291 |
| **+ straight taper 28 -> 17 mm (Comet)** | **21.2** | **92.1** | **253.2** | **2105.6** | **2023** | **254** | **294** | **379** |

"f1" uses the tip mass in its row; "f1 bare" is the same arm with a motor, a prop and its nut only (66.5 g).
From `exports/analysis/studies.txt`.

The model is rigid inboard of the hull line (`u = 48 mm`); from there to the outer brace bolt (`u = 75 mm`)
the 8 mm plate and 2.5 mm brace ear act as one bolted 10.5 mm section; from `u = 75 mm` to the motor the
8 mm unibody arm bends alone. Expect the real first mode 10 to 15 % lower due to plate compliance inboard
of the hull and joint damping; tap-test the first build.

## Design decisions and why

- **One unibody plate, braced at the root.** A one-piece 8 mm plate has no arm joints to develop play; the
  bolted 2.5 mm carbon brace plate over the centre and arm roots brings the clamped root to 10.5 mm and
  shortens the free arm span without splitting the arms into separate pieces. The crash trade remains
  honest: a broken arm means a new 252 × 258 mm plate.
- **Lightening where 8 mm carbon buys nothing.** Four 8 mm windows in each motor pad shave rotating-tip
  mass right where it lowers the bending mode; flank and rear root slots in the 8 mm body recover carbon
  mass away from the bolt paths while keeping every web >= 2.94 mm.
- **Open belly window.** The belly tub leaves a 38.4 × 139 mm window under the main plate so ground hits
  land on carbon and every under-plate screw except the four inner brace bolts stays reachable with the
  belly installed.
- **Low teardrop landing pods.** Comet keeps its low GT stance (Z = −16.0 mm, 12.2 mm belly clearance).
  Hollow thin-walled TPU pods weigh 7.5 g each solid, clear all four motor screw heads in both bolt
  patterns, and clamp the motor pad with the collar above.

![From below: the belly window, the six hull screws and the four landing pods](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen comet check`, everything passes:

- **Skeleton 32/32:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it (stack, brace, standoffs, motors); the props clear each other (36.2 mm between
  tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, FC,
  receiver, VTX, camera 20-45° sweep, battery and capacitor all fit and clear each other; the narrowest
  carbon web is 2.94 mm on `main_plate`, 3.28 mm on `brace_plate` and 2.40 mm on `top_deck` (limit 2.0);
  mass 293.8 g carbon + 6.9 g standoffs (limit 310 g).
- **Printed parts 12/12**, each **10/10**: one valid solid; does not cut into the carbon; clear of the
  electronics, motors and prop discs; lies on a flat face; fits a 220 mm bed; prints without supports within
  declared limits; no more than the allowed share of walls under 0.9 mm; goes on along its mounting
  direction; every copy is the same print; fastened with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** all 84 checked screw positions pass hole, thread, length, seat, head room and driver
  path checks; all 9 captures trap their bodies in all six directions; the glued battery pad has 2696 mm² of
  contact; all 21 printed pieces reach the carbon; all 32 motor screw positions clear every printed part;
  the hardware list adds up (16 lines, 107 pieces, 70.1 g).
- **Aircraft 2/2:** stands level on its four landing pods at Z = −16.0 mm with everything else >= 10 mm
  higher (next lowest 10.6 mm up at the fairing pin ear, belly 12.2 mm up); arms' first bending mode is
  **254 Hz** against the 250 Hz target.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **42 passed**, including negative tests proving the screw,
  capture and mirror-image checks catch real defects.
- Lint: `ruff check` and `ruff format --check`: clean.

## Parts

### Carbon (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `main_plate` | 8.0 mm | 1 | 248.03 g |
| `brace_plate` | 2.5 mm | 1 | 34.65 g |
| `top_deck` | 2.0 mm | 1 | 11.12 g |

Total **293.8 g** carbon + **6.9 g** aluminium standoffs.

### Printed (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top fuselage shell | PETG/ASA, cobalt | 1 | 37.3 g |
| `belly_tub` | Belly tub | PETG/ASA, dark | 1 | 15.4 g |
| `tail_unit` | Antenna tail unit (nozzle cowl + SMA pod) | PETG/ASA, cyan | 1 | 9.4 g |
| `arm_fairing` | Arm fairing | PETG/ASA, cobalt | 4 | 7.9 g |
| `motor_pod` | Motor bumper collar | TPU 95A, cyan | 4 | 4.6 g |
| `landing_leg` | Landing leg (teardrop pod) | TPU 95A, dark | 4 | 7.5 g |
| `halo_visor` | Halo visor across the nose | PETG/ASA, cyan (or clear) | 1 | 2.6 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.2 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 6.5 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.4 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g |

Solid, the printed parts weigh ≤ **165.4 g**: PETG/ASA ≤ 106.4 g and TPU ≤ 59.0 g (including the two camera
shims, which are not in the assembly). At 20-40 % infill the printed mass will be lower.

### Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the limit.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | On the bed | Goes on |
|---|---:|---:|---:|---|---|
| `fuselage_top` | 2800 / 2295 | 600 / 307 | 9 % / 2.6 % | underside down | from above |
| `belly_tub` | 1500 / 126 | 180 / 0 | 9 % / 3.7 % | underside down | from below |
| `tail_unit` | 350 / 9 | 520 / 100 | 8 % / 0.9 % | underside down | from above |
| `arm_fairing` | 40 / 6 | 60 / 13 | 8 % / 0.0 % | top down | from above |
| `motor_pod` | 260 / 141 | 60 / 0 | 6 % / 0.1 % | underside down | from above |
| `landing_leg` | 180 / 147 | 240 / 0 | 6 % / 1.0 % | top down | from below |
| `halo_visor` | 80 / 12 | 80 / 50 | 8 % / 1.1 % | underside down | from the front |
| `camera_cradle` | 15 / 7 | 15 / 6 | 6 % / 0.6 % | underside down | from above |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.5 % | outer side down | from above |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 3.2 % | underside down | from above |
| `cap_cradle` | 60 / 55 | 60 / 0 | 6 % / 3.7 % | underside down | from above |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top down | from above |

The arm fairings now print roof down, dropping their bridge area from 1030 mm² to 6 mm². The top shell's
roof remains a 2295 mm² ceiling bridge; test-print the roof section first.

![Exploded: the shells lifted off the unibody plate and root brace](exports/renders/frame_exploded.png)

## Assembly

1. **Inserts first.** Press the twelve M3 heat-set inserts: six into the top shell's lugs from the split,
   two into its nose wall from the front, one into each arm fairing's boss from outside.
2. **On the main plate:** bolt the VTX tray (4× M2 × 12 from below) and the camera cradle (2× M2 × 12 from
   below). Fit the two rear standoffs on the main plate (2× M3 × 12 from below).
3. **The root brace:** place the 2.5 mm brace plate on the 8 mm main plate and bolt them together from below
   with four M3 × 14 into the stack standoffs and eight M3 × 16 into M3 nyloc nuts on top (four inner bolts
   at u = 36 mm, four outer ear bolts at u = 75 mm).
4. **Capacitor cradle:** bolt on top of the brace plate with 4× M2 × 14 from below through both plates; fit
   the capacitor with a zip tie through the tunnel.
5. **Stack and motors:** mount the ESC, FC and receiver on the stack standoffs and the VTX in its tray.
   Bolt the four motors to the pads from below (4× M3 × 12 socket head each) and route their wires along the
   arms.
6. **Fairings and collars:** drop the four arm fairings over the arms and wires, lock each with its M3 × 30
   cross pin under the arm, and slip the four cyan motor collars over the pads.
7. **Top deck:** bolt the 2 mm deck to the four stack standoffs (4× M3 × 6 button head).
8. **Shell, tail and visor:** lower the cobalt top shell over the frame, feeding the motor wires through the
   four ear ports. Seat the tail unit over the rear standoffs with the SMA bulkhead through its raked bore
   and bolt through its lugs and deck (2× M3 × 10). Bring the dark belly tub up from below and tighten the
   six M3 × 10 hull screws. Bolt the cyan halo visor onto the nose (2× M3 × 8 with washers).
9. **Camera:** insert through the nose window into the cradle (with the two TPU shims for a 19 mm camera)
   and fit the two M2 × 6 pivot screws through the flank ports.
10. **Landing pods and battery pad:** clamp the four teardrop landing pods under the motor pads with
    2× M3 × 14 + washers per corner into nyloc nuts in the pods' hexagonal pockets (snug, not tight). Glue
    the TPU battery pad to the deck, thread the strap, and fit the battery.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion
> packs in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX lives in a
> closed tail: do not run it at full power on the ground. Check your local rules for long-range flying before
> you go looking for the horizon.

## Printing and cutting notes

- **Carbon:** cut the 8 mm main plate, 2.5 mm root brace plate and 2 mm top deck from `exports/cnc/*.dxf`
  (STEP and STL are the same extruded faces). The main plate is 252 × 258 mm.
- **Print files** in `exports/print/` are already oriented for the build plate: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed. No supports anywhere.
- **Inserts:** M3, 4 mm long, 4.6 mm knurl, into 4.0 mm bores. Test-fit one insert before printing the shell.
- **Materials:** PETG or ASA for the shells, fairings, tail unit, halo visor (or clear/translucent PETG) and
  cradles; TPU 95A for the motor collars, teardrop landing pods, battery pad and camera shims.

## Rebuild it

Everything is generated from the Python in `src/comet/`. From this directory:

```sh
uv sync --frozen
uv run --frozen comet check        # skeleton, printed parts, fastening, aircraft
uv run --frozen comet analyse      # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen comet export   # cut, print, assembly files
xvfb-run -a uv run --frozen comet render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`comet all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          main_plate_8mm_x1, brace_plate_2.5mm_x1, top_deck_2mm_x1: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 12 printed parts, in their print orientation
  assembly/     comet_frame.step/.stl, comet_complete.step/.stl (shell and screws), Comet-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, fastening.png, cut_sheet.png, accessories.png, parts/
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size, print face,
                hardware and load path; the hardware list; every screw, trapped part and glued face
```

The FreeCAD document has 117 objects in four groups: Frame, Accessories, Hardware and Gear. See
[the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **The arm study is a beam model**, not a tap test. Check the first build; if the real first mode sits
  below ~215 Hz, check the brace plate's flatness and bolt torque first.
- **Screws clamping TPU** (collar-to-pod bolts) rely on nyloc nuts and washers rather than preload; inspect
  them after the first flights.
- **Rush Tank Max Solo:** a class envelope, not a manufacturer drawing. Test-fit yours before printing the
  tray.
- **VTX cooling:** there is no thermal analysis, and the rocket nozzle's bore is blind.
- **The halo visor:** no LED or wiring is modelled behind it.
- **Bridges** are computed from the geometry, not yet proven on a printer.

## The family

Comet runs on the Armor Line engine, sharing its unibody lineage with [Eagle 7"](../eagle/) and
[Valkyrie 7"](../valkyrie/), and descending from the Shell Line code of [Swift 7"](../swift/). Comet is the
only stretched X of the line.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
