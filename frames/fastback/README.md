# Fastback 7"

**A 7-inch long-range quad with the silhouette of a GT supercar coupe: a low crimson fastback body with side
gills, a bolted pearl-silver chin splitter, a twin-pylon rear wing carrying the SMA, silver arm fairings,
and in v1.2 every piece of bodywork is fastened on the model while four replaceable 8 mm carbon arms on a
302.9 mm wide X ring at 260 Hz.**

![Fastback 7", assembled, from the front](exports/renders/hero.png)

Fastback is the Armor Line's grand tourer. It spreads its motors wider than long (222 mm across, 206 mm fore
and aft) so the nearest 7" prop disc stays 6.1 mm off the crimson coupe fuselage, wears a twin-pylon rear wing
high above the prop plane, and stands on four low teardrop TPU landing pods with 12.4 mm of belly clearance.
Every check passes: skeleton **39/39**, printed parts **12/12** (each **10/10**), fastening **11/11**,
aircraft **2/2**, no clashes between printed parts. Tests: **43 passed**.

It is named for the body style: one unbroken roofline from the brow to the tail, no step for a boot.

## At a glance

| | |
|---|---|
| Class | 7" long range, GT Supercar Coupe styling, part of the Armor Line |
| Layout | wide X, wheelbase 302.9 mm: motors at (±111, ±103), wider than long |
| Props | 7" (177.8 mm), 28.2 mm between the closest tips; nearest disc stays 6.1 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2.5 mm carbon bottom plate + four 8 mm carbon arms + 2 mm clamp plate + 2 mm deck on six M3 standoffs |
| Arms | 28 mm under the clamp, straight taper to 17 mm at the pad, three M3 bolts each |
| Arm first mode | **260 Hz** with all 92.7 g a pad carries (302 Hz with a motor and a prop only), twisting 365 Hz; target 250 Hz |
| Carbon mass | 280.7 g carbon (bottom 44.9 + clamp 25.1 + deck 11.1 + arms 2 × 51.0 + 2 × 48.8) + 7.5 g aluminium standoffs |
| Printed body | 12 part designs, 22 pieces (20 in the assembly), ≤ 181.5 g if printed solid |
| Hardware | 68 screws (M3 and M2), 12 M3 heat-set inserts, 16 M3 nyloc nuts, 10 washers: 70.0 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA in the wing's turret, **one** lollipop |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), two straps |
| Stance | four hollow thin-walled TPU teardrop landing pods at Z = −16.0; the belly rides 12.4 mm above the ground |
| Checks | skeleton 39/39, printed parts 12/12 (10/10 each), fastening 11/11, aircraft 2/2, pytest 43 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest gap: its assembly notes ended with "the model does not model how they are
held". Four engineering upgrades fix that in the solids, not in prose.

**1. Every piece of bodywork is fastened on the solids.** Only the inner cradles and VTX tray had screw holes
before, and the capacitor cradle's screws pointed into solid carbon with no thread. Now every printed part
has a real joint declared in `src/fastback/fastening.py`, and `fastback check` proves each screw has its
hole, its thread, a seat under its head, room for the head, a straight path for the driver and enough thread.
The signature pearl-silver chin splitter bolts straight into two M3 heat-set inserts in the thick nose wall,
the twin-pylon rear wing clamps onto the rear standoffs well ahead of its pylons, and the crimson coupe
clamshells onto the carbon ears. See [How it is held together](#how-it-is-held-together).

**2. The motor screws are full screws, not half-modelled heads.** Both the 16 × 16 and the 19 × 19 M3
patterns are checked (M3 × 12 socket head, 4 mm thread engagement, one set of 16 bought), the low teardrop
landing pod's four blind pockets clear them, and the check knows the pod comes off first to reach them.

**3. The arms stopped ringing in the props' band.** v1.1 put the first bending mode at 147 Hz with a bare
62 g on the tip — and at 122 Hz once the 11.0 g pod, 5.4 g bumper and 7.0 g pad carbon it really carried were
counted, square in the middle of a 7" prop's 110–190 Hz once-per-revolution band. In v1.2, 8 mm arms with
clamp ears, an outer clamp bolt at u = 67 mm, a 28 → 17 mm straight taper, pad lightening windows and lighter
low pods reach **260 Hz** with all **92.7 g** carried (**302 Hz** bare, twisting **365 Hz**). See
[The arm study](#the-arm-study).

**4. One strict check set across the whole aircraft.** Every printed part now passes ten checks instead of
seven (it goes on along its mounting direction, its copies are one print turned about Z and never a mirror
image, it is fastened with a load path to the carbon), the fastening suite adds eleven checks of its own, and
the aircraft check proves both stance and arm frequency.

What it cost: carbon went from 199.7 g to 280.7 g (8 mm arms, eight clamp ears, longer clamp plate — keeping
Fastback's lighter 2 mm clamp plate and 2 mm deck), and there are 70.0 g of steel screws, brass inserts, nuts
and washers that v1.1 did not count. The printed body got slightly lighter, 184.3 g down to 181.5 g solid,
thanks to the thin-walled teardrop pods and low motor collars.

## What it is

- Layout **wide X**, wheelbase **302.9 mm**, props **7"** (closest tips **28.2 mm** apart, **6.1 mm** body
  clearance), motors **2806.5 / 2807** (slots for 16 × 16 and 19 × 19 M3).
- Skeleton: a **2.5 mm** bottom plate, four replaceable **8.0 mm** arms (front and rear are different plates;
  each root stops 1 mm short of the centre lines and only the front roots carry the capacitor cradle's holes),
  a **2.0 mm** clamp plate and a **2.0 mm** deck on six M3 standoffs. Both bottom and clamp plates extend out
  along each arm in an **ear** carrying a third M3 clamp bolt at u = 67 mm.
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in the
  tail tray, a **19-22 mm** camera (20-45° tilt, TPU shims for 19 mm included), a Ø13 × 27 capacitor, the
  **SMA lollipop** outside every prop disc, and a 6S LiPo or 6S2P 21700 pack on the deck. No GPS: Fastback
  stays the clean analog GT grand tourer (`HAS_GPS = False`).

## How it is held together

Three kinds of joint, each checked on the solids:

- **Screws.** 84 positions are declared (68 are fitted: the motors have two patterns and use one). A screw
  into plastic goes into an M3 heat-set insert with 1.5 mm of wall round its bore, or, for the small M2
  parts, self-taps into a 1.8 mm pilot with at least 3 mm of thread. A screw into metal goes into a
  standoff or a nyloc nut.
- **Trapped parts.** A part held by its shape must be unable to move 0.6 mm in any of six directions
  without running into carbon or its stops. The check shakes it and looks (9 captures).
- **One glued face:** the battery pad on the deck, 2696 mm² of contact.

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 8x M3 heat-set inserts (six in its lugs, pressed in from the split; two in the nose wall) | hull clamshell > bottom_plate |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | hull clamshell > bottom_plate |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | tail/deck_0 > top_deck |
| `arm_fairing` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > clamp_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the pod's into nyloc nuts | pad clamp front_right > arm_front_right |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > arm_front_right |
| `front_splitter` | 2x M3 x 8 button head with washers through its chin wall into the inserts in the nose wall | splitter/0 > fuselage_top > hull clamshell > bottom_plate |
| `camera_cradle` | 2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > bottom_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > bottom_plate |
| `vtx_tray` | 4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor | vtx/0 > bottom_plate |
| `cap_cradle` | 4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip tie through the tunnel under the capacitor | cap/0 > bottom_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the ideas work:

- **The hull is a clamshell on the ears.** The crimson upper fuselage lowers over the finished frame and sits,
  with no gap, on the four clamp-plate ears; the obsidian belly tub comes up from below and bears on the
  underside of the bottom plate's ears. Six M3 × 10 socket head screws go up through counterbored lugs outside
  the belly's wall into heat-set inserts in the upper fuselage's lugs and pinch the sandwich between the two
  shells.
- **The chin splitter bolts to the nose wall.** The pearl-silver front splitter slides aft onto the nose and
  bolts straight into two M3 heat-set inserts in the top shell's 5.2 mm nose wall with two M3 × 8 button head
  screws and 7 mm washers, recessed safely behind the splitter's leading lip.
- **The rear wing clamps under the rear deck screws.** Two lugs at the front of the wing's base sit directly
  on the top deck over the rear standoffs — 8 mm clear ahead of the twin pylons so the driver drops straight
  down from above — held by two M3 × 10 button head screws through the lugs and deck into the rear standoffs.
- **An arm fairing sits on its arm.** Printed roof down with near-zero bridges, each silver fairing drops over
  the arm, rests on the arm's top face either side of the wire tunnel, stops against the flat tip of the clamp
  ear inboard and against the motor collar outboard, and one M3 × 30 cross-pin under the arm keeps it down.
- **Collar and landing pod clamp the motor pad.** The obsidian TPU motor collar lips over the pad from above;
  the low teardrop TPU landing pod comes up from below with blind pockets for all 16 × 16 and 19 × 19 motor
  screw heads. Two M3 × 14 bolts with washers through twin ears across the arm into nyloc nuts in hexagonal
  pockets under the pod's ears pull them together.
- **The camera goes in last**, through the nose window. Its two M2 × 6 pivot screws go in through a 5 mm port
  in each flank, so the tilt can be set with the shell on.
- **The motor's wires** run in each fairing's tunnel and enter the hull through a 9 × 5 mm port above each
  clamp ear.

![Every screw, in crimson, through the ghosted GT body](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 6 | 1.4 | cradle, vtx |
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 16 pan head screw | 4 | 1.8 | cap |
| M3 x 6 button head screw | 6 | 3.1 | deck, frame |
| M3 x 8 button head screw | 2 | 1.2 | splitter |
| M3 x 10 button head screw | 2 | 1.4 | tail |
| M3 x 10 socket head screw | 6 | 5.2 | hull |
| M3 x 12 socket head screw | 16 | 15.5 | motor |
| M3 x 14 button head screw | 8 | 7.1 | pod |
| M3 x 16 button head screw | 4 | 3.9 | frame |
| M3 x 18 button head screw | 8 | 8.5 | frame |
| M3 x 30 button head screw | 4 | 6.5 | fairing |
| M3 heat-set insert, 4 mm long (4 mm bore) | 12 | 3.1 | hull, splitter, fairing |
| M3 nyloc nut | 16 | 9.6 | frame, pod |
| M3 washer, 7 mm | 10 | 1.2 | splitter, pod |
| contact adhesive or 3M VHB | 1 | 0.0 | battery_pad |

Of the 84 declared screw positions, 36 are reachable as built, 48 sit behind a part that comes off first
(the motor screws behind the landing pods, the collar bolts under the props, the deck's stack screws under
the battery, the four inner arm bolts behind the belly) and 0 are bench-only screws.

## The idea behind the style

A front-engined grand tourer, not a race car with a number on the door. No particular car was copied, only
the character: long, low, crimson, and a wing that means it.

- **Crimson body, pearl-silver aero, obsidian lower trim.** The fuselage is crimson `#C21C24`; everything
  that works the air (the chin splitter, the twin-pylon rear wing, the four arm fairings) is pearl silver
  `#D9DEE8`; the belly tub and motor bumper collars are obsidian graphite `#26262B`; hardware is brushed
  steel `#CCD1D9`.
- **A smooth flank, not a stepped one.** Every fuselage section runs a vertical skirt to 22 % of its height,
  then the flank tucks in gently (96 % of the width at 55 % of the height, 86 % at 82 %) before the crown.
- **The fastback roofline.** The crown runs flat and unbroken from 48 mm ahead of the stack to 62 mm behind
  it, then falls away into a cut tail that carries the wing.
- **Gills.** Five louvers on each flank over the ESC and FC, four cooling slots over the VTX in the tail.
- **The chin splitter** is a 53 mm wide silver aero blade with two 11 mm cheek fins and a central mounting
  lip bolted to the nose wall, reaching 7.8 mm past the nose at bottom-plate level, well below the camera
  window.
- **The rear wing** stands on two swept-back pylons behind the battery: a 68 × 16 × 4 mm plank 19 mm above
  the deck, with 3 mm end plates (70 mm across them). Its centre turret carries the SMA, raked back 35°; the
  plank's underside sits 22.5 mm above the top of the props' height band.
- **Wide X.** Every motor sits further out (111 mm) than forward or back (103 mm), keeping the nearest prop
  disc 6.1 mm off the fuselage.

![The crimson GT body, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
other envelope.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; F405 V4 class board |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray (3.6 mm floor) on the bottom plate behind the clamp plate |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Capacitor | Ø13 × 27 | across the frame, in a cradle bolted through the full sandwich ahead of the stack |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the wing turret's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 × 12 socket head | 4 mm into motor; both 16 × 16 and 19 × 19 checked; blind pockets in each landing pod |

No GPS on this one: Fastback is the clean analog GT grand tourer of the Armor Line. **Test-fit your own VTX
before you print its tray**: the Rush Tank Max Solo envelope comes from a seller's listing, not a manufacturer
drawing.

## The arm study

A 7" prop turns at 6 500 to 11 500 rpm from hover to hard cruise — **110 to 190 Hz** once per revolution —
so the arm's first bending mode must sit cleanly above that band (**target ≥ 250 Hz**, bending and torsion).

The model is Euler-Bernoulli woven carbon (E = 60 GPa, 600 MPa, G = 4.5 GPa), rigid inboard of the hull line
(`u = 48 mm`), arm and ears acting as one bolted section out to the outer clamp bolt (`u = 67 mm`), and the
free arm alone from there to the motor (`u = 151.4 mm`). The first mode is a Rayleigh quotient on the static
deflection shape with the real tip mass (**92.7 g**: motor 55.0 + prop 9.5 + nut 2.0 + pad carbon 6.4 + TPU
collar 4.6 + TPU pod 8.1 + tip hardware 7.1) and the fairing + cross-pin line mass (**11.0 g**) spread along
the free span (from `exports/analysis/studies.txt`):

| Arm, free length to the motor | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz | Bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6 mm, bare 62 g tip | 16.4 | 62.0 | 55.5 | 501.9 | 870 | 3626 | 147 | 142 | 219 |
| v1.1 with what its pad carried | 16.4 | 89.9 | 55.5 | 501.9 | 870 | 3626 | 122 | 140 | 198 |
| + 8 mm thick | 21.8 | 92.7 | 131.5 | 669.2 | 1547 | 4834 | 183 | 213 | 279 |
| + ears and a bolt at u = 67 | 16.4 | 92.7 | 182.6 | 732.7 | 1304 | 2803 | 216 | 252 | 297 |
| **+ straight taper 28 → 17 mm (Fastback)** | **22.9** | **92.7** | **265.9** | **2156.1** | **1881** | **5832** | **260** | **302** | **365** |

Vertical tip stiffness jumps **4.8×** (55.5 → 265.9 N/mm), upward strength more than doubles (870 → 1881 N),
and the first bending mode climbs from **122 Hz** (inside the prop band) to **260 Hz** with everything
carried (**302 Hz** bare, twisting **365 Hz**). Expect real-world tap-test frequency 10–15 % below the
idealised cantilever model due to inboard plate compliance; a tap test on the first build decides.

![From below: the belly tub, six hull screws and four landing pods](exports/renders/belly.png)

## Check results (latest run)

`just check fastback`, everything passes:

- **Skeleton 39/39:** every part is one valid solid and no two overlap; every bolt (stack, inner & outer
  clamp, standoffs, motors) has its hole with a wall round it; the props clear each other (28.2 mm between the
  closest tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the
  ESC, FC, receiver, VTX, the camera's 20-45° sweep, the battery and the capacitor all fit the skeleton and
  clear each other; each arm is one of the cut files (`arm_front x2, arm_rear x2`); the narrowest carbon webs
  are 4.12 mm (bottom plate), 3.28 mm (clamp plate), 2.40 mm (deck) and 2.50 mm (both arms), against a 2.0 mm
  limit; the skeleton weighs 280.6 g of carbon plus 7.5 g of standoffs (limit 300 g).
- **Printed parts 12/12**, each **10/10**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs (plus 2.5 mm); lies on a flat face; fits a 220 mm bed; prints
  without supports within its declared limits; no more than its allowed share of walls under 0.9 mm; goes on
  along its mounting direction; every copy is the same print (never mirrored); fastened with a load path to
  the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** all 84 screw positions pass hole, thread, length, seat, head room and driver checks
  (36 reachable as built, 48 behind a removable part, 0 bench); all 9 captures lock in all 6 directions; the
  battery pad has 2696 mm² of glued contact; all 21 printed pieces trace a load path to carbon; all 32 motor
  screw positions (16 × 16 and 19 × 19) clear every printed part; the hardware list adds up (16 lines,
  107 pieces, 70.0 g).
- **Aircraft 2/2:** stands level on its four landing pods (Z = −16.0, next lowest 12.4 mm up); first bending
  mode 260 Hz with 92.7 g carried (302 Hz bare), twisting 365 Hz, target 250 Hz.
- Tests: `just test fastback`: **43 passed**.
- Lint & guards: `just lint fastback`, `just catalog fastback`, `just guard frames/fastback`: clean.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows 5 mm² over) and what share
of its surface may read thinner than 0.9 mm. Measured values from the latest run:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 2068 (2800) | 306 (600) | 1.0 % (9 %) |
| `belly_tub` | 126 (1500) | 0 (180) | 4.3 % (9 %) |
| `tail_unit` | 937 (1600) | 32 (520) | 0.0 % (8 %) |
| `arm_fairing` | 6 (40) | 13 (60) | 0.3 % (8 %) |
| `motor_pod` | 141 (260) | 0 (60) | 0.0 % (6 %) |
| `landing_leg` | 147 (180) | 0 (240) | 0.0 % (6 %) |
| `front_splitter` | 4 (120) | 16 (120) | 0.3 % (6 %) |
| `camera_cradle` | 7 (15) | 6 (15) | 0.3 % (6 %) |
| `vtx_tray` | 0 (25) | 0 (15) | 3.3 % (6 %) |
| `cap_cradle` | 44 (60) | 0 (60) | 3.3 % (6 %) |
| `camera_shim`, `battery_pad` | 0 (0) | 0 (0) | ≤ 0.3 % (6 %) |

Printing `arm_fairing` roof-down cut its bridges from 1035 mm² in v1.1 down to **6 mm²**. The rear wing's
937 mm² are the plank spanning its twin pylons: print the wing upright, as exported, and watch that bridge.
The fuselage's bridges are the flat ceilings of its inner bays, and the landing pod's 147 mm² are the ceilings
of its four blind motor-screw-head pockets when printed flange-down.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (bottom 2.5 mm + 4 arms 8 mm + clamp 2 mm + deck 2 mm) | 280.7 |
| Standoffs (6 × aluminium M3) | 7.5 |
| Hardware (68 screws, 12 inserts, 16 nyloc nuts, 10 washers) | 70.0 |
| Printed body and TPU, if printed solid | ≤ 181.5 |

Of the printed mass, PETG/ASA is ≤ 120.0 g and TPU ≤ 61.6 g (including the two camera shims, which are not
in the assembly). At a real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 44.9 g |
| `clamp_plate` | 2.0 mm | 1 | 25.1 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 8.0 mm | 2 | 51.0 g |
| `arm_rear` | 8.0 mm | 2 | 48.8 g |

## Parts

| Part | What it is | Material | Qty | Mass each, solid | Prints |
|---|---|---|---:|---:|---|
| `fuselage_top` | upper fuselage | PETG/ASA, crimson | 1 | 39.4 g | underside down (on waist seam) |
| `belly_tub` | belly tub | PETG/ASA, obsidian | 1 | 15.8 g | underside down (sole down) |
| `tail_unit` | rear wing with SMA turret | PETG/ASA, pearl silver | 1 | 15.1 g | underside down (upright on base & lugs) |
| `arm_fairing` | arm fairing with wire tunnel | PETG/ASA, pearl silver | 4 | 9.1 g | top down (roof on bed) |
| `motor_pod` | motor bumper collar | TPU 95A, obsidian | 4 | 4.6 g | underside down |
| `landing_leg` | low teardrop landing pod | TPU 95A, dark slate | 4 | 8.1 g | top down (flange on bed) |
| `front_splitter` | chin splitter | PETG/ASA, pearl silver | 1 | 4.1 g | underside down |
| `camera_cradle` | camera cradle | PETG/ASA | 1 | 2.2 g | underside down |
| `camera_shim` | shim for a 19 mm camera | TPU 95A | 2 | 0.3 g | outer side down (only for 19 mm cameras) |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 5.7 g | underside down |
| `cap_cradle` | capacitor cradle | PETG/ASA | 1 | 1.2 g | underside down |
| `battery_pad` | battery pad | TPU 95A | 1 | 10.2 g | top down |

Every part's notes and load path are in `exports/manifest.json`; each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: carbon sandwich and GT body lifted apart](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 2.5 mm bottom plate, the 2 mm clamp plate, the 2 mm deck, two front arms and two rear
  arms (8 mm) from `exports/cnc/*.dxf`. The STEP and STL files are the same faces, extruded. The left-hand
  arms are the same plates turned over. Front and rear arms are not interchangeable: label them.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 220 mm bed (the fuselage is 166.4 mm long).
- **Fit:** every printed part keeps 0.35 mm off the carbon; the shell walls are 1.8 mm.
- **Inserts:** press 12 × M3 heat-set inserts (4 mm long, 4.0 mm bore) before assembly: six from the waist
  seam into `fuselage_top`'s lugs, two into `fuselage_top`'s nose wall, and one into each `arm_fairing` boss.
- **Materials:** PETG or ASA for the coupe body, aero parts and brackets; TPU 95A for the collars, landing
  pods, battery pad and camera shims.

## Assembly

1. Press all 12 M3 heat-set inserts into `fuselage_top` (6 lugs + 2 nose) and the 4 `arm_fairing` bosses.
   Press 2 M3 nyloc nuts into the hexagonal pockets under each `landing_leg`'s ears.
2. Lay out the bottom plate. Bolt on the camera cradle (2 × M2 × 6) and VTX tray (4 × M2 × 6) from below.
3. Place the four 8 mm arms (front plates forward), then the clamp plate. Fasten the 4 stack standoffs from
   below (4 × M3 × 16), the 4 inner and 4 outer arm clamp bolts (8 × M3 × 18 + nyloc nuts), the 2 rear
   standoffs (2 × M3 × 6), and the capacitor cradle through the full front sandwich (4 × M2 × 16).
4. Mount the ESC, FC, receiver, capacitor (zip tie through cradle tunnel) and VTX.
5. Mount the motors on the 8 mm pads (16 × M3 × 12 socket head, verify 4 mm thread depth in your motors).
   Drop a TPU motor collar over each pad from above and bring the low teardrop landing pod up from below;
   clamp them with 2 × M3 × 14 button head screws and washers per corner into the pod's nyloc nuts (snug,
   not crushed).
6. Drop each pearl-silver arm fairing over its arm (wires inside the tunnel, routed through the 9 × 5 mm hull
   ports above the clamp ears) and secure each with an M3 × 30 button head cross-pin under the arm.
7. Lower `fuselage_top` onto the four clamp-plate ears and bring `belly_tub` up from below; clamp the
   clamshell with 6 × M3 × 10 socket head screws up through the belly's counterbored lugs.
8. Bolt `front_splitter` onto the nose wall with 2 × M3 × 8 button head screws and washers. Fit the camera
   through the nose window (with TPU shims for 19 mm cameras) and thread its 2 × M2 × 6 pivot screws through
   the flank ports.
9. Glue `battery_pad` to `top_deck` (holes align with the deck screws). Bolt `top_deck` to the 4 stack
   standoffs (4 × M3 × 6), place `tail_unit` over the rear standoffs and bolt through its lugs and deck into
   the rear standoffs (2 × M3 × 10). Fit the SMA through the wing turret.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo (and Li-ion)
> packs in a fire-safe bag, never charge unattended, retire puffy ones. The VTX lives in a closed tail bay:
> do not run it at full power on the ground. The wing is styling, not downforce: fly it like any other 7-inch,
> and check your local rules before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/fastback/`. From this directory (or via `just` from the repo
root):

```sh
uv sync --frozen
uv run --frozen fastback check          # skeleton, printed parts, fastening, aircraft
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
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_8mm_x2,
                arm_rear_8mm_x2: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     fastback_frame.step/.stl, fastback_complete.step/.stl, Fastback-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero, detail and fastening shots, parts/ (each part on the bed), accessories.png
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon, printed parts, hardware & joints
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **The wing's bridge:** 937 mm² under the plank, computed, not printed. If your printer sags it, print the
  plank face-down and glue it to the pylons.
- **Rush Tank Max Solo:** the envelope comes from a seller's listing. Test-fit it.
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **Arm tap test:** the Euler-Bernoulli + Rayleigh model puts the first bending mode at 260 Hz (302 Hz bare);
  inboard plate compliance typically lowers the physical mode by 10–15 %, so verify on the first build.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
