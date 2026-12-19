# Mirage 7"

**A 7-inch long-range cruiser in pearl, sky blue and gold: a 311.3 mm wide-X carbon sandwich under a smooth
ivory hull, two bolted sky-blue catamaran panniers along the flanks, a gold dorsal bridge on the tail for
the GPS and the antenna, and in v1.2 every piece of armor is fastened on the model while four 8 mm arms
ring above 250 Hz.**

![Mirage 7", assembled, from the front](exports/renders/hero.png)

Mirage is the cruiser of the [Armor Line](#the-armor-line): a carbon sandwich (a 2.5 mm floor, four
replaceable 8 mm arms, a 2 mm clamp plate and a 2 mm deck) on a 311.3 mm wide X, under a pearl-ivory
PETG/ASA hull with blade-shaped arm fairings, bolted sky-blue side panniers and belly skirt, gold TPU
motor collars and a gold dorsal bridge for the GPS and the SMA. It stands on four tall TPU cone legs with
22.0 mm of belly clearance. Every check passes: skeleton **40/40**, printed parts **12/12** (each
**10/10**), fastening **11/11**, aircraft **2/2**, no clashes between printed parts. Tests: **42 passed**.

The name is the horizon trick: on a long straight flight the far end keeps moving away. Mirage is the one
in the line built for chasing it, not for crashing into things.

## At a glance

| | |
|---|---|
| Class | 7" long range, cruiser styling, part of the Armor Line |
| Layout | wide X, wheelbase 311.3 mm: motors 228 mm apart side to side, 212 mm front to back |
| Props | 7" (177.8 mm), 34.2 mm between tips front to back (50.2 mm side to side), skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2.5 mm carbon floor + four 8 mm carbon arms + 2 mm clamp plate + 2 mm deck on six M3 standoffs |
| Arms | 28 mm under the clamp, straight taper to 17 mm at the pad, three M3 bolts each |
| Arm first mode | **252 Hz** with all 93.3 g a pad carries (294 Hz with a motor and a prop only), twisting 364 Hz; target 250 Hz |
| Carbon mass | 289.6 g carbon + 7.5 g aluminium standoffs |
| Printed armor | 12 part designs, 23 pieces (21 in the assembly), ≤ 184.7 g if printed solid |
| Hardware | 70 screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 washers: 69.2 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8) on the dorsal bridge, behind the battery |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four TPU cone legs at Z = −26.0; the belly rides 22.0 mm above the ground |
| Checks | skeleton 40/40, printed parts 12/12 (10/10 each), fastening 11/11, aircraft 2/2, pytest 42 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest hole: its README ended with "the model does not say what holds them".
Four things were wrong, and they are fixed in the model, not in the prose.

**1. Every piece of armor is fastened on the solids.** Only the cradles and the VTX tray had screw holes
before, and the capacitor cradle's screws pointed into solid carbon with no thread. Now every printed part
has a real joint declared in `src/mirage/fastening.py`, and `mirage check` proves each screw has its hole,
its thread, a seat under its head, room for the head, a straight path for the driver and enough thread.
The signature sky-blue side panniers are fore-aft symmetric so left and right are the same print, bolted
horizontally from inside the top shell's flank bosses on the bench. See [How it is held together](#how-it-is-held-together).

**2. The motor screws are full screws, not half-modelled heads.** Both the 16 × 16 and the 19 × 19 M3
patterns are checked (M3 × 12 socket head, 4 mm thread engagement, one set of 16 bought), the leg's four
blind pockets clear them, and the check knows the leg comes off first to reach them.

**3. The arms stopped ringing in the props' band.** v1.1 put the first bending mode at 158 Hz with a bare
62 g on the tip — and at 129 Hz once the 13.0 g leg, 5.6 g collar and pad carbon it really carried were
counted, square in the middle of a 7" prop's 110–190 Hz once-per-revolution band. Even on Mirage's longer
311.3 mm wide-X arms (155.7 mm from stack centre to motor), v1.2 reaches **252 Hz** with all **93.3 g**
carried (**294 Hz** bare, twisting **364 Hz**). See [The arm study](#the-arm-study).

**4. One strict check set across the whole aircraft.** Every printed part now passes ten checks instead of
seven (it goes on along its mounting direction, its copies are one print turned about Z and never a mirror
image, it is fastened with a load path to the carbon), the skeleton gained checks that every arm matches
the cut files and that all electronics clear each other, and the fastening adds eleven checks of its own.

What it cost: carbon went from 216.3 g to 289.6 g (8 mm arms, eight clamp ears, a longer clamp plate —
still keeping Mirage's lighter 2 mm clamp plate and 2 mm deck), and there are 69.2 g of steel screws,
brass inserts, nuts and washers that v1.1 did not count. The printed armor got lighter, 198.6 g down to
184.7 g solid, thanks to the thin-walled legs and low collars.

## What it is

- **Wide X**, wheelbase **311.3 mm**, props **7"** (34.2 mm tip gap front to back, 50.2 mm side to side),
  motors **2806.5 / 2807** (slots for 16 × 16 and 19 × 19 M3). The motors sit at ±114 mm across and
  ±106 mm fore and aft.
- A **sandwich**: the 2.5 mm bottom plate, then four separate **8 mm** arms, then the 2 mm clamp plate.
  Each arm's root is a quarter of the clamp plate and stops 1 mm short of the centre lines, so neighbouring
  roots sit 2 mm apart. Both plates reach out along every arm in an **ear**; three M3 bolts per arm clamp
  all three layers: one through the stack corner, one 36 mm out inside the hull, one 71 mm out in the ears.
- A **2 mm deck** on six M3 standoffs: four on the 30.5 stack, 28 mm tall from the clamp plate, and two
  more behind the stack that stand on the floor itself.
- The armor is printed: a **top shell** and an **open belly skirt** that meet at a parting line through the
  arms' thickness and clamp onto the ears, four blade-shaped **arm fairings**, four **motor collars**, the
  **dorsal tail bridge**, two bolted **side panniers** and four **landing legs**.
- Inside: the 30.5 stack (ESC 46 × 44.5, FC 42 × 40) with the ELRS receiver on top, the VTX in a tray on
  the floor of the tail bay, the camera (19-22 mm, 20-45° tilt, TPU shims for 19 mm in the kit) in a cradle
  in the nose, a Ø13 × 27 capacitor across the front of the stack. On top: the battery on a TPU pad, the
  M10 GPS and the raked SMA on the tail bridge, **one** lollipop antenna clear of every prop disc.

## How it is held together

Three kinds of joint, each checked on the solids:

- **Screws.** 86 positions are declared (70 are fitted: the motors have two patterns and use one). A screw
  into plastic goes into an M3 heat-set insert with 1.5 mm of wall round its bore, or, for the small M2
  parts, self-taps into a 1.8 mm pilot with at least 3 mm of thread. A screw into metal goes into a
  standoff or a nyloc nut.
- **Trapped parts.** A part held by its shape must be unable to move 0.6 mm in any of six directions
  without running into carbon or its stops. The check shakes it and looks (9 captures).
- **One glued face:** the battery pad on the deck, 2696 mm² of contact.

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 6x M3 heat-set inserts in its lugs, pressed in from the split | trapped round the carbon ears (hull clamshell) |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | trapped round the carbon ears (hull clamshell) |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | tail/deck_0 > top_deck |
| `arm_fairing` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > clamp_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the leg's into nyloc nuts | pad clamp front_right > arm_front_right |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > arm_front_right |
| `side_accent` | 2x M2 x 8 pan head horizontally out through the top shell's flank bosses into its blind pilots | pannier/right_0 > fuselage_top > hull clamshell > bottom_plate |
| `camera_cradle` | 2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > bottom_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > bottom_plate |
| `vtx_tray` | 4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor | vtx/0 > bottom_plate |
| `cap_cradle` | 4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip tie through the tunnel under the capacitor | cap/0 > bottom_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the ideas work:

- **The hull is a clamshell on the ears.** The top shell is lowered over the finished frame and sits, with
  no gap, on the four clamp-plate ears; the belly skirt comes up from below and bears on the underside of
  the bottom plate's ears. Six M3 × 10 socket head screws go up through counterbored lugs outside the
  belly's wall into heat-set inserts in the top shell's lugs and pinch the sandwich between the two shells.
- **The twin side panniers bolt on from inside.** Each sky-blue pannier sits flush on two flat-faced
  vertical bosses on the hull's flank (clear above the clamp ears and the mid-hull lugs) and takes two
  M2 × 8 pan head screws driven horizontally from inside the top shell on the bench before the shell goes
  on the frame. Because each pannier is fore-aft symmetric, turning one 180° around Z maps right onto left:
  both flanks are the same print.
- **A blade fairing sits on its arm.** It drops over the arm, rests on the arm's top face either side of
  the wire tunnel, stops against the flat tip of the clamp ear inboard and against the motor collar
  outboard, and one M3 × 30 cross-pin under the arm (through an ear on one side into an insert in a boss
  on the other) keeps it down. No hole in the carbon.
- **Collar and leg clamp the motor pad.** The gold TPU collar goes over the pad from above and lips over
  its edge; the slate cone leg comes up from below. Two M3 × 14 bolts with washers through ears either side
  of the pad, into nyloc nuts in hexagonal pockets under the leg's ears, pull them together.
- **The camera goes in last**, through the nose window. Its two M2 × 6 pivot screws go in through a 5 mm
  port in each flank, so the tilt can be set with the shell on.
- **The motor's wires** run in the fairing's tunnel and enter the hull through a 9 × 5 mm port above each
  clamp ear.

![Every screw, in gold, through the ghosted armor](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 6 | 1.4 | cradle, vtx |
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 8 pan head screw | 4 | 1.1 | pannier |
| M2 x 16 pan head screw | 4 | 1.8 | cap |
| M3 x 6 button head screw | 6 | 3.1 | deck, frame |
| M3 x 10 button head screw | 2 | 1.4 | tail |
| M3 x 10 socket head screw | 6 | 5.2 | hull |
| M3 x 12 socket head screw | 16 | 15.5 | motor |
| M3 x 14 button head screw | 8 | 7.1 | pod |
| M3 x 16 button head screw | 4 | 3.9 | frame |
| M3 x 18 button head screw | 8 | 8.5 | frame |
| M3 x 30 button head screw | 4 | 6.5 | fairing |
| M3 heat-set insert, 4 mm long (4 mm bore) | 10 | 2.6 | hull, fairing |
| M3 nyloc nut | 16 | 9.6 | frame, pod |
| M3 washer, 7 mm | 8 | 1.0 | pod |
| contact adhesive or 3M VHB | 1 | 0.0 | battery_pad |

Of the 86 declared screw positions, 34 are reachable as built, 48 sit behind a part that comes off first
(the motor screws behind the legs, the collar bolts under the props, the deck's stack screws under the
battery, the four inner arm bolts behind the belly) and 4 are bench screws (the side panniers).

## The idea behind the style

A long-haul cruiser: a smooth pale hull, a touch of colour low down, gold trim. Calm, not tactical.

- **A soft hull.** The top shell's cross-section bulges to 104 % of the station's half width a third of the
  way up, eases back to 98 % at two thirds, then rounds in to a roof that narrows with the stations
  (between 54 % and 88 % of the half width). No vertical walls and no boxy shoulders.
- **Twin side panniers.** Two sky-blue lofted pods, 53 mm long, 7.2 mm thick and 13.5 mm tall, tapered
  symmetrically at both ends, sit along the flanks either side of the stack. With the blue belly skirt
  under them they read as a catamaran's twin hulls.
- **Blade fairings.** The arm fairings narrow to 62 % of their width at the top and start that taper at
  58 % of their height: a sleek cruiser blade, printed roof down with almost no bridges.
- **Low gold collars** round the motors, rising 3.0 mm above the arm and bolting directly to the cone legs
  below.
- **A gold dorsal bridge** on the tail: a 30.8 × 31.2 mm deck with the GPS pocket in its roof, a narrow
  turret behind it for the SMA raked 35° back, and two lugs clamped under the rear deck screws.
- **Louvres.** Five vent slots, 2.6 × 9 mm, cut through each flank beside the stack between the pannier
  bosses.
- **Colours** (from the render palette): pearl ivory `#F2F0E6` for the shell and fairings; sky blue
  `#1F85DB` for the panniers and the belly skirt; gold `#F5C724` for the tail bridge and the motor collars;
  slate `#333D4C` for the legs, pad and cradles; brushed steel `#CCD1D9` for hardware.

![The armor on its own, without the electronics](exports/renders/skin.png)

## The Armor Line

Ten durable 7-inch frames share one standalone engine template: params, geometry, gear, shell, accessories,
checks, print checks, analysis, export, render and gallery, plus `hardware.py` (screws, inserts and joint
checks, shared verbatim across the line) and `fastening.py` (this frame's joints). It is a fork of the
Shell Line code behind [Swift 7"](../swift/README.md). Mirage's closest siblings:

- [Badger 7"](../badger/README.md): the same body, clamp and deck outlines.
- [Vulcan 7"](../vulcan/README.md): flank-mounted side armor pods (gill strakes there, catamaran panniers
  here).

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
screw.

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

**Rush Tank Max Solo:** the envelope is a class size, not a manufacturer drawing. **Test-fit your own VTX
before you print the tray.**

## The arm study

The arm is a cantilever (Euler-Bernoulli, woven carbon, E 60 GPa, 600 MPa) carrying the motor, the prop and
everything bolted to the pad. A 7" prop turns at 6 500 to 11 500 rpm from hover to a hard cruise: 110 to
190 Hz once per revolution. The target is **250 Hz**, a third above the top of that band; only a
full-throttle punch reaches it, and passes through in a moment.

What one motor pad carries: a 55 g motor, a 9.5 g prop, its 2 g nut, 6.4 g of the pad's own carbon beyond
the arm's width, a 4.6 g collar and an 8.7 g leg (both counted solid), and 7.1 g of screws, nuts and
washers: **93.3 g**. The blade fairing and its pin, 11.1 g, are spread along the arm.

| Arm | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | f1, Hz | f1 bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6.5 mm, bare 62 g tip | 18.8 | 62.0 | 64.3 | 518.1 | 1020 | 158 | 152 | 239 |
| v1.1 with what its pad carried | 18.8 | 92.8 | 64.3 | 518.1 | 1020 | 129 | 150 | 214 |
| + 8 mm thick | 23.1 | 93.3 | 120.0 | 637.7 | 1546 | 174 | 203 | 275 |
| + ears and a bolt at u = 71 | 16.5 | 93.3 | 175.7 | 707.0 | 1303 | 211 | 247 | 296 |
| **+ straight taper 28 -> 17 mm (Mirage)** | **22.9** | **93.3** | **252.9** | **2000.8** | **1876** | **252** | **294** | **364** |

"f1" uses the tip mass in its row; "f1 bare" is the same arm with a motor, a prop and its nut only (66.5 g).
From `exports/analysis/studies.txt`.

What bought the stiffness, in order: **thickness** (6.5 to 8 mm: stiffness goes with the cube, mass with
the first power); **a shorter free length** (the ears carry a third clamp bolt 71 mm out on Mirage's
155.7 mm wide-X arms, cutting the free span from 107.7 mm to 84.7 mm); **a straight taper** from the full
28 mm at the ear to 17 mm at the pad; and **less on the tip** (a thin-walled leg, a low collar, four 8 mm
lightening holes in the pad between the motor's slots).

What the model assumes, so you can doubt it properly: it is rigid inboard of the hull line; from there to
the outer bolt the arm and the two ears bend as one bolted section (at vibration amplitudes the bolts'
preload keeps the faces from slipping); the mode is Rayleigh's quotient on the static shape. It leaves out
the plates' own flexibility, joint damping and the prop's gyroscopics. Expect the real number 10 to 15 %
lower, and tap-test the first build. The twisting mode is an estimate with an assumed shear modulus.

## Design decisions and why

- **A wide X.** The motors move out sideways (±114 mm) and in fore and aft (±106 mm). That puts the front
  props further apart either side of the nose, the usual reason for a wide X on a camera quad. The price is
  the front-to-back tip gap: 34.2 mm, against 38.6 mm on the true-X siblings (the limit is 25).
- **Thick arms, cruiser plates.** The arms get the carbon (8 mm) to clear the 250 Hz target even on the
  longer wide-X span, while the clamp plate and top deck stay at 2 mm (against 2.5 mm on heavier siblings).
- **Replaceable arms, clamped, not bonded.** Each arm is its own cut part, held by three M3 bolts through
  floor, arm and clamp plate. The honest limit: the arm's root is wider than the notch in the hull, so the
  hull comes off first (six screws).
- **Front and rear arms are different parts.** The clamp plate reaches 40.5 mm forward but only 35.5 mm
  back, each arm's root is a quarter of it, and only the front roots carry the capacitor cradle's screw
  holes. The cut list says two front arms and two rear arms; flip one of each over for the left side. A
  check proves every arm on the quad is one of the two cut files.
- **The floor is the skid plate.** The belly skirt wraps the bottom plate's edge but leaves its middle open
  (a 38 × 140 mm window), so ground hits land on carbon and every screw head under the floor except the
  four inner arm bolts stays reachable with the belly on.
- **Nothing printed touches a motor screw.** The leg's flange has four blind pockets for the heads (16 × 16
  and 19 × 19), and the collar's ears sit across the arm, away from the diagonal slots.
- **High cruiser stance.** Four 28.2 mm cone legs put the feet at Z = −26.0, keeping the sky-blue belly
  skirt 22.0 mm above the ground at 8.7 g solid per leg.

![From below: the sky-blue belly skirt, six hull screws and four cone legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen mirage check`, everything passes:

- **Skeleton 40/40:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it; the props clear each other (34.2 mm between tips) and the skeleton stays 2.5 mm
  outside every disc; the lollipop is clear of every disc; the ESC, FC, receiver, VTX, the camera's 20-45°
  sweep, the battery, the capacitor and the GPS all fit, and clear each other; each arm is one of the cut
  files (`arm_front x2, arm_rear x2`); the narrowest carbon web is 4.12 mm on the floor, 3.28 mm on the
  clamp plate, 2.40 mm on the deck and 2.50 mm on both arms (limit 2.0); mass 289.5 g carbon + 7.5 g
  standoffs (limit 300 g).
- **Printed parts 12/12**, each **10/10**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm; goes on along
  its mounting direction; every copy is the same print; fastened, with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** every screw has its hole, walled round, and nothing else in its way; its thread; the
  right length; a seat; room for its head; a straight path for its driver (86 positions). Every trapped
  part is trapped in all six directions (9 captures); the glued pad has its contact face (2696 mm²); all 22
  printed pieces have a load path to the carbon; the motor screws and their heads clear every printed part
  in both patterns (32 positions); the hardware list adds up (16 lines, 105 pieces, 69.2 g).
- **Aircraft 2/2:** it stands level on its four legs at Z = −26.0 with everything else at least 10 mm
  higher (the lowest is the belly skirt, 22.0 mm up); the arms' first bending mode is 252 Hz against a
  250 Hz target (twisting 364 Hz).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **42 passed**. Besides the checks above they prove the
  checks bite: a good screw is moved 2 mm, made too long, too short, robbed of its counterbore or of its
  cover, and each time the right check must fail; a fairing without its pin must lift off; a mirrored copy
  must be caught.
- Lint: `ruff check` and `ruff format --check`: clean.

## Parts

### Carbon (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 46.6 g |
| `clamp_plate` | 2.0 mm | 1 | 26.5 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 8.0 mm | 2 | 52.5 g |
| `arm_rear` | 8.0 mm | 2 | 50.2 g |

Total 289.6 g. Flip one of each arm pair over for the left side.

### Printed (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top shell | PETG/ASA, pearl | 1 | 38.1 g |
| `belly_tub` | Belly tub | PETG/ASA, sky blue | 1 | 16.5 g |
| `tail_unit` | Antenna tail unit (GPS and SMA) | PETG/ASA, gold | 1 | 9.8 g |
| `arm_fairing` | Arm fairing | PETG/ASA, pearl | 4 | 9.3 g |
| `motor_pod` | Motor bumper collar | TPU 95A, gold | 4 | 4.6 g |
| `landing_leg` | Landing leg | TPU 95A, slate | 4 | 8.7 g |
| `side_accent` | Aero side pannier | PETG/ASA, sky blue | 2 | 5.0 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 5.7 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.2 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g |

Solid, the printed parts weigh ≤ 184.7 g: PETG/ASA ≤ 120.7 g and TPU ≤ 64.0 g (including the two camera
shims, which are not in the assembly). At a real 20-40 % infill they will be lighter.

### Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the number in
the table. "Measured" is what the latest run found, in the print orientation.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | On the bed | Goes on |
|---|---:|---:|---:|---|---|
| `fuselage_top` | 2800 / 2061 | 600 / 339 | 9 % / 0.9 % | underside down | from above |
| `belly_tub` | 1500 / 126 | 180 / 0 | 9 % / 3.4 % | underside down | from below |
| `tail_unit` | 350 / 324 | 220 / 10 | 8 % / 1.9 % | underside down | from above |
| `arm_fairing` | 40 / 6 | 60 / 13 | 8 % / 0.6 % | top down | from above |
| `motor_pod` | 260 / 141 | 60 / 0 | 6 % / 0.0 % | underside down | from above |
| `landing_leg` | 180 / 147 | 240 / 0 | 6 % / 0.1 % | top down | from below |
| `side_accent` | 120 / 5 | 80 / 0 | 6 % / 0.5 % | inner face down | from above |
| `camera_cradle` | 15 / 7 | 15 / 6 | 6 % / 0.3 % | underside down | from above |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.3 % | outer side down | from above |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 3.3 % | underside down | from above |
| `cap_cradle` | 60 / 44 | 60 / 0 | 6 % / 3.3 % | underside down | from above |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top down | from above |

The ones to watch: the top shell's roof is a 2061 mm² bridge and the tail bridge's recess is a 324 mm²
bridge. The blade arm fairing now prints roof down, dropping its bridge from 1133 mm² in v1.1 to 6 mm².
Every part fits a 220 mm bed; the largest, the top shell and the belly skirt, are 166 mm long.

![Exploded: the carbon sandwich and the armor lifted apart](exports/renders/frame_exploded.png)

## Assembly

1. **Inserts first.** Press the ten M3 heat-set inserts: six into the top shell's lugs from the split, one
   into each blade arm fairing's boss from outside.
2. **On the bottom plate:** the VTX tray (4× M2 × 6 from below) and the camera cradle (2× M2 × 6 from
   below). The two rear standoffs stand on the floor (M3 × 6 from below).
3. **The sandwich:** the four 8 mm arms on the floor, front arms forward, the 2 mm clamp plate on top.
   Twelve M3 bolts from below: four M3 × 16 through the stack corners into the stack standoffs, eight
   M3 × 18 with nyloc nuts on top, 36 mm and 71 mm out along each arm.
4. **The capacitor cradle** on the clamp plate, 4× M2 × 16 from below through all three layers. The
   capacitor in, one zip tie through the tunnel.
5. **The stack** on its standoffs, the receiver on top, the VTX into its tray. **Motors** on the pads,
   4× M3 × 12 each from below; their wires along the arms.
6. **The blade fairings** over the arms and the wires, then the M3 × 30 cross-pin under each arm. **The
   gold collars** over the pads.
7. **The deck** on its six standoffs: 4× M3 × 6 into the stack standoffs.
8. **The sky-blue side panniers** onto the top shell's flank bosses from inside on the bench (4× M2 × 8
   pan head), then the top shell over the frame with the motor wires through its four ports. **The gold
   tail bridge** behind the battery with the GPS in its pocket and the SMA through the raked bore: 2×
   M3 × 10 through its lugs and the deck into the rear standoffs.
9. **The sky-blue belly skirt** from below, six M3 × 10 socket head up through its counterbored lugs.
10. **The camera** through the nose window into its cradle (a 19 mm camera gets the two shims), its two
    M2 × 6 pivot screws through the ports in the flanks.
11. **The cone legs** under the motors: 2× M3 × 14 with washers down through each collar's ears into the
    nyloc nuts in the leg's pockets. Snug, not tight: both ears are TPU.
12. The battery pad on the deck (glued), the strap, the battery.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion
> packs in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX sits inside
> the hull: do not run it at full power on the ground. A long-range cruiser is exactly the quad that tempts
> you past line of sight: check your local rules first.

## Printing and cutting notes

- **Carbon:** cut the plates and arms from `exports/cnc/*.dxf` (the STEP and STL files are the same faces,
  extruded). Two front arms and two rear arms, all 8 mm; flip one of each pair over for the left side.
  The narrowest web anywhere is 2.40 mm (on the deck).
- **Print files** in `exports/print/` are already in their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed. No supports anywhere: every bridge and overhang is in the table above,
  computed from the geometry, not proven on a printer.
- **Inserts:** M3, 4 mm long, 4.6 mm knurl, into 4.0 mm bores. Check yours against a test print first.
- **Clearances:** the armor keeps 0.35 mm off the carbon, except where it is meant to sit on it (the hull
  on the ears, the fairings on the arms); shell walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shells, blade fairings, side panniers, tail bridge and cradles; TPU
  95A for the motor collars, cone legs, battery pad and camera shims.

## Rebuild it

Everything is generated from the Python in `src/mirage/`. From this directory:

```sh
uv sync --frozen
uv run --frozen mirage check        # skeleton, printed parts, fastening, aircraft: about 60 s
uv run --frozen mirage analyse      # the arm study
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
                arm_front_8mm_x2, arm_rear_8mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 12 printed parts, in their print orientation
  assembly/     mirage_frame.step/.stl, mirage_complete.step/.stl (armor and screws), Mirage-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, fastening.png, fastening_under.png, cut_sheet.png, accessories.png, parts/
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size, print face,
                hardware and load path; the hardware list; every screw, trapped part and glued face
```

The FreeCAD document has 125 objects in four groups: frame, accessories, hardware and gear. See
[the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **The 30.5 stack is drawn on 5 mm standoffs** that pass through the boards' corners. A real stack hangs
  on M3 bolts with spacers or grommets; treat the standoffs' positions as right and their diameter inside
  the stack as a simplification.
- **The arm study is a beam model**, not a measurement. Tap-test the first build; if the mode sits lower
  than about 215 Hz, the place to look is the clamp (three bolts, torque, flatness), not the arm.
- **Screws under TPU heads** (the collar-to-leg bolts) keep their place by nyloc nuts and washers, not by
  preload. Check them after the first flights.
- **Heat-set inserts in a 1.8 mm shell's lugs** carry the hull's clamp load. Six of them share it; there is
  no pull-out test behind the number.
- **Rush Tank Max Solo:** a class envelope, not a drawing. Test-fit it.
- **VTX heat** inside the hull: there is no thermal analysis. Do not run full power on the ground.
- **Bridges** are computed from the geometry, not yet proven on a printer.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
