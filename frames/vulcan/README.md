# Vulcan 7"

**A 7-inch cyber-mech quad: faceted basalt armor, magma-orange gill strakes down both flanks, a tail cowl
with twin pylons, faceted TPU skis, and 8 mm carbon arms on a 3 mm floor. In v1.2 every piece of that
armor is finally bolted on, and the arms stopped ringing in the props' band.**

![Vulcan 7", assembled, from the front](exports/renders/hero.png)

Vulcan is the industrial one of the [Armor Line](#the-armor-line): a carbon sandwich (a 3 mm floor, four
replaceable 8 mm arms, a 2 mm clamp plate) under a basalt-grey PETG/ASA hull with an eight-sided faceted
section, two magma-orange gill strakes bolted to the flanks, orange TPU collars round the motors, a lofted
tail cowl with twin antenna pylons, and four thin-walled faceted TPU skis underneath. Every check passes:
skeleton **40/40**, printed parts **12/12** (each **10/10**), fastening **11/11**, aircraft **2/2**, no
clashes between printed parts. Tests: **42 passed**.

It is named after Vulcan, the Roman god of fire and the forge: dark metal outside, something hot glowing
through the vents.

> [!NOTE]
> **v1.2 is the engineering upgrade.** Fastening, motor screws, arm stiffness and the full unified check
> set are solved in the model while keeping Vulcan's faceted cyber-mech silhouette, basalt and magma-orange
> palette, 3 mm floor, gill strakes, twin-pylon tail cowl and TPU skis.

## At a glance

| | |
|---|---|
| Class | 7", industrial cyber-mech styling, part of the Armor Line |
| Layout | true X, wheelbase 306 mm |
| Props | 7" (177.8 mm), 38.6 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3: 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 3 mm carbon floor + four 8 mm carbon arms + 2 mm clamp plate + 2 mm deck on six M3 standoffs |
| Arms | 28 mm under the clamp, straight taper to 17 mm at the pad, three M3 bolts each |
| Arm first mode | **254 Hz** with all 93.2 g a pad carries (296 Hz with a motor and a prop only); target 250 Hz |
| Carbon mass | 290.4 g carbon + 7.5 g aluminium standoffs |
| Printed armor | 12 part designs, 23 pieces (21 in the assembly), ≤ 183.9 g if printed solid |
| Hardware | 70 screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 washers: 69.9 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8) in the roof of the tail cowl, behind the battery |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), one strap |
| Stance | four faceted TPU skis; the belly rides 17.5 mm above the ground |
| Checks | skeleton 40/40, printed parts 12/12 (10/10 each), fastening 11/11, aircraft 2/2, pytest 42 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest hole: its README ended with "the model does not say what holds them".
Four things were wrong, and they are fixed in the model, not in the prose.

**1. The armor could not be assembled as drawn.** Only the cradles and the VTX tray had screw holes, the
capacitor cradle's four screws pointed into solid carbon with no thread, and the gill strakes, tail cowl,
fairings and skis had nothing holding them. Now every printed part has a real joint, the screws are
declared one by one in `src/vulcan/fastening.py`, and `vulcan check` proves each has its hole, its thread,
a seat under its head, room for the head, a straight path for the driver and enough thread. See
[How it is held together](#how-it-is-held-together).

**2. The motor screws were half modelled.** Their heads were drawn, their shanks and lengths were not, and
nothing said how you reach them. They are screws like the rest now (M3 × 12 socket head, both the 16 × 16
and the 19 × 19 pattern checked, one set bought), the ski's four blind pockets clear them, and the check
knows the ski has to come off first.

**3. The arms rang where the props sing.** v1.1 put the first bending mode at 181 Hz with a bare 62 g on
the tip. Counted with what the pad really carried (a 12.4 g ski, a 7.8 g collar, the pad's own carbon), it
was 146 Hz, right in the middle of the 110-190 Hz once-per-revolution band of a 7" prop between hover and a
hard cruise. Now it is **254 Hz** with everything counted. See [The arm study](#the-arm-study).

**4. The checks were uneven and partly blind.** Every printed part now passes ten checks instead of seven
(it can be put on along its mounting direction, its copies are one print and not mirror images, it is
fastened with a load path to the carbon), the skeleton gained electronics-vs-electronics and arm cut-file
matching checks, and the fastening has eleven checks of its own. Nothing warns about a deprecated call.

What it cost: the carbon went from 232.7 g to 290.4 g (8 mm arms, eight clamp ears on the 3 mm floor and
2 mm clamp plate, a slightly longer clamp plate), and there are 69.9 g of screws, inserts and nuts that
v1.1 simply did not count. The printed armor got lighter, 219.8 g down to 183.9 g solid, mostly the
thin-walled faceted skis, low motor collars and fairings.

## What it is

- **True X**, wheelbase **306 mm**, props **7"** (38.6 mm between tips), motors **2806.5 / 2807** (slots
  for 16 × 16 and 19 × 19 M3).
- A **sandwich**: the 3 mm bottom plate, then four separate **8 mm** arms, then the 2 mm clamp plate. Each
  arm's root is a quarter of the clamp plate and stops 1 mm short of the centre lines, so neighbouring roots
  sit 2 mm apart. Both plates reach out along every arm in an **ear**; three M3 bolts per arm clamp all
  three layers: one through the stack corner, one 36 mm out inside the hull, one 67 mm out in the ears.
- A **2 mm deck** on six M3 standoffs: four on the 30.5 stack, 28 mm tall from the clamp plate, and two
  more behind the stack that stand on the floor itself.
- The armor is printed: a **top shell** and an **open belly skirt** that meet at a parting line through the
  arms' thickness and clamp onto the ears, four **arm fairings**, four **motor collars**, the **tail cowl**,
  two **gill strakes** and four **faceted landing skis**.
- Inside: the 30.5 stack (ESC 46 × 44.5, FC 42 × 40) with the ELRS receiver on top, the VTX in a tray on the
  floor of the tail bay, the camera (19-22 mm, 20-45° tilt, TPU shims for 19 mm in the kit) in a cradle in
  the nose, a Ø13 × 27 capacitor across the front of the stack. On top: the battery on a TPU pad, the M10
  GPS and the raked SMA in the tail cowl, **one** lollipop antenna clear of every prop disc.

## How it is held together

Three kinds of joint, each checked on the solids:

- **Screws.** 86 positions are declared (70 are fitted: the motors have two patterns and use one). A screw
  into plastic goes into an M3 heat-set insert with 1.5 mm of wall round its bore, or, for the small M2
  parts, self-taps into a 1.8 mm pilot with at least 3 mm of thread. A screw into metal goes into a
  standoff or a nyloc nut.
- **Trapped parts.** A part that is held by its shape must be unable to move 0.6 mm in any of six
  directions without running into carbon. The check shakes it and looks.
- **One glued face:** the battery pad on the deck, 2696 mm² of contact.

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 6x M3 heat-set inserts in its lugs, pressed in from the split | trapped round the carbon ears (hull clamshell) |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | trapped round the carbon ears (hull clamshell) |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | tail/deck_0 > top_deck |
| `arm_fairing` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > clamp_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the ski's into nyloc nuts | pad clamp front_right > arm_front_right |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > arm_front_right |
| `side_accent` | 2x M2 x 6 pan head driven horizontally from inside the top shell into its pilots | side/right_0 > fuselage_top > trapped round the carbon ears (hull clamshell) |
| `camera_cradle` | 2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > bottom_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > bottom_plate |
| `vtx_tray` | 4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor | vtx/0 > bottom_plate |
| `cap_cradle` | 4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip tie through the tunnel under the capacitor | cap/0 > bottom_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the ideas work:

- **The hull is a clamshell on the ears.** The top shell is lowered over the finished frame and sits, with
  no gap, on the four clamp-plate ears; the belly comes up from below and bears on the underside of the
  bottom plate's ears. Six M3 × 10 screws go up through counterbored lugs outside the belly's wall into
  inserts in the top shell's lugs and pinch the sandwich between the two shells.
- **The gill strakes bolt from inside.** Each magma-orange strake sits flush against the flat vertical
  flank of the faceted waist, 3 mm above the middle hull lug and clear below the cooling louvres. Two
  M2 × 6 pan head screws per side go horizontally out through the hull wall into pilots in the strake on
  the bench, before the top shell goes on the frame. Both strakes are fore-aft symmetric, so one print
  rotated 180° serves both flanks.
- **A fairing sits on its arm.** It drops over the arm, rests on the arm's top face either side of the wire
  tunnel, stops against the flat tip of the clamp ear inboard and against the motor collar outboard, and
  one M3 × 30 pin under the arm (through an ear on one side into an insert in a boss on the other) keeps it
  down. No hole in the carbon.
- **Collar and ski clamp the motor pad.** The low magma-orange TPU collar goes over the pad from above and
  lips over its edge; the faceted TPU ski comes up from below. Two M3 × 14 bolts through ears either side
  of the pad, into nyloc nuts in hexagonal pockets under the ski's ears, pull them together.
- **The camera goes in last**, through the nose window. Its two pivot screws go in through a 5 mm port in
  each flank, so the tilt can be set with the shell on.
- **The motor's wires** run in the fairing's tunnel and enter the hull through a 9 × 5 mm port above each
  clamp ear. v1.1 had no way in for them.

![Every screw, in magma orange, through the ghosted armor](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 10 | 2.4 | side, cradle, vtx |
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 16 pan head screw | 4 | 1.8 | cap |
| M3 x 6 button head screw | 6 | 3.1 | deck, frame |
| M3 x 10 button head screw | 2 | 1.4 | tail |
| M3 x 10 socket head screw | 6 | 5.2 | hull |
| M3 x 12 socket head screw | 16 | 15.5 | motor |
| M3 x 14 button head screw | 8 | 7.1 | pod |
| M3 x 16 button head screw | 4 | 3.9 | frame |
| M3 x 20 button head screw | 8 | 9.3 | frame |
| M3 x 30 button head screw | 4 | 6.5 | fairing |
| M3 heat-set insert, 4 mm long (4 mm bore) | 10 | 2.6 | hull, fairing |
| M3 nyloc nut | 16 | 9.6 | frame, pod |
| M3 washer, 7 mm | 8 | 1.0 | pod |
| contact adhesive or 3M VHB | 1 | 0.0 | battery_pad |

A screw that cannot be reached in the finished aircraft says so in the manifest: 34 are reachable as
built, 48 sit behind a part that comes off first (the motor screws behind the skis, the collar bolts under
the props, the deck's stack screws under the battery, the four inner arm bolts behind the belly) and 4 are
bench screws (the gill strakes).

## The idea behind the style

Industrial cyber-mech: armor plate on a walking machine, flat facets instead of curves, and hot orange
showing where the cooling would be.

- **A faceted hull.** The top shell's cross-section is eight-sided: the lower rim meets the belly skirt at
  99 % of the station's half width, a facet flares out to 103 % a quarter of the way up, the wall runs dead
  vertical to 62 %, then a chamfer cuts in to the roof. Every station has the same eight sides, so the
  lofted hull reads as machined plates, not a moulding.
- **Gill strakes.** Two magma-orange strakes, 5.9 mm deep, 48 mm long and 6.5 mm tall, bolted flush onto
  the hull's vertical flank either side of the stack, each with four gill notches (2.2 mm wide, 1.2 mm
  deep) cut across its outer face.
- **A reactor cowl on the tail.** A lofted block, 31 × 31.2 mm at its base, its walls leaning in slightly,
  with the GPS pocket in its roof, a 14 mm turret for the SMA raked 35° back, two 4 × 8 mm pylons standing
  up either side of it, and two rear-standoff mounting lugs integrated into its base.
- **Low magma-orange collars** round the motors, rising 3 mm above the arm and bolting through twin ears to
  the skis below.
- **Faceted hollow skis.** Four thin-walled eight-sided TPU ski pods under the motors, symmetric across the
  arm so all four corners share one print, with ramped ends and a 24.4 × 14.4 mm footprint that holds the
  belly 17.5 mm off the ground.
- **Louvres.** Five vent slots, 2.6 × 7 mm, cut through each vertical flank above the gill strakes.
- **Colours** (from the render palette): basalt `#3D4047` for the shell, fairings and tail cowl;
  magma orange `#FA570D` for the gill strakes and the motor collars; near-black `#212126` for the belly
  skirt; dark grey `#2B2B30` skis, pad and cradles.

![The armor on its own, without the electronics](exports/renders/skin.png)

## The Armor Line

Ten durable 7-inch frames share one standalone engine template: params, geometry, gear, shell, accessories,
checks, print checks, analysis, export, render and gallery, and since v1.2 `hardware.py` (screws, inserts
and the joint checks, the same file on every frame) and `fastening.py` (this frame's joints). It is a fork
of the Shell Line code behind [Swift 7"](../swift/README.md). Vulcan's closest siblings:

- [Badger 7"](../badger/README.md): the same 3 mm floor and TPU landing skis, in rally-raid armor with a
  bull-bar and a roof cage.
- [Mirage 7"](../mirage/README.md): flank-mounted side parts (panniers there, gill strakes here), on a
  wide X.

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
| GPS | 25 × 25 × 8 | M10 class, in the pocket in the tail cowl's roof |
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
the arm's width, a 4.6 g collar and an 8.6 g ski (both counted solid), and 7.1 g of screws, nuts and
washers: **93.2 g**. The fairing and its pin, 11.7 g, are spread along the arm.

| Arm | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | f1, Hz | f1 bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 7 mm, bare 62 g tip | 19.7 | 62.0 | 86.6 | 601.2 | 1213 | 183 | 177 | 265 |
| v1.1 with what its pad carried | 19.7 | 95.5 | 86.6 | 601.2 | 1213 | 146 | 173 | 235 |
| + 8 mm thick | 22.6 | 93.2 | 129.3 | 687.1 | 1584 | 181 | 211 | 278 |
| + ears and a bolt at u = 67 | 17.0 | 93.2 | 180.4 | 752.4 | 1346 | 214 | 250 | 295 |
| **+ straight taper 28 -> 17 mm (Vulcan)** | **23.3** | **93.2** | **256.6** | **2072.6** | **1845** | **254** | **296** | **361** |

"f1" uses the tip mass in its row; "f1 bare" is the same arm with a motor, a prop and its nut only (66.5 g).
From `exports/analysis/studies.txt`.

What bought the stiffness, in order: **thickness** (7 to 8 mm: stiffness goes with the cube, mass with the
first power); **a shorter free length** (the ears carry a third clamp bolt 67 mm out, so the arm bends from
there and not from the hull: 105 mm free became 86 mm); **a straight taper** from the full 28 mm at the ear
to 17 mm at the pad, instead of one that narrowed early; and **less on the tip** (a thin-walled faceted ski,
a low collar, four 8 mm holes in the pad between the motor's slots).

What the model assumes, so you can doubt it properly: it is rigid inboard of the hull line; from there to
the outer bolt the arm and the two ears bend as one bolted section (at vibration amplitudes the bolts'
preload keeps the faces from slipping); the mode is Rayleigh's quotient on the static shape. It leaves out
the plates' own flexibility, joint damping and the prop's gyroscopics. Expect the real number 10 to 15 %
lower, and tap-test the first build. The twisting mode is an estimate with an assumed shear modulus.

## Design decisions and why

- **A 3 mm floor under 8 mm arms.** The floor is the skid plate and the base everything else stands on, so
  it gets 3 mm; the clamp plate and the deck only hold things down, so they stay 2 mm.
- **Replaceable arms, clamped, not bonded.** Each arm is its own cut part, held by three M3 bolts through
  floor, arm and clamp plate. The honest limit: the arm's root is wider than the notch in the hull, so the
  hull comes off first (six screws).
- **Front and rear arms are different parts.** The clamp plate reaches 40.5 mm forward but only 35.5 mm
  back, each arm's root is a quarter of it, and only the front roots carry the capacitor cradle's screw
  holes. The cut list says two front arms and two rear arms; flip one of each over for the left side. A
  check proves every arm on the quad is one of the two cut files.
- **The floor is the skid plate.** The belly skirt wraps the bottom plate's edge but leaves its middle open
  (a 38 × 140 mm window), so ground hits land on 3 mm of carbon, and every screw head under the floor
  except the four inner arm bolts stays reachable with the belly on.
- **Nothing printed touches a motor screw.** Each ski's flange has four blind pockets for the heads, and
  the collar's ears sit across the arm, away from the diagonal slots.
- **Faceted hollow skis.** At Z = −22.0 mm, the belly clears the ground by 17.5 mm while each thin-walled
  faceted ski weighs only 8.6 g solid, prints flange-down with zero overhang, and uses one identical print
  rotated about Z on all four corners.
- **Vents where the heat is.** A 10 mm slot in the bottom plate under the VTX, four roof vents above the
  tail bay, and five louvres in each vertical flank above the gill strakes. The gill notches themselves are
  styling: they do not open into the hull.

![From below: the belly's window, the hull screws and the four TPU skis](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen vulcan check`, everything passes:

- **Skeleton 40/40:** every part is one valid solid; no two skeleton parts overlap; every bolt has its hole
  with carbon all round it; the props clear each other (38.6 mm between tips) and the skeleton stays 2.5 mm
  outside every disc; the lollipop is clear of every disc; the ESC, FC, receiver, VTX, the camera's 20-45°
  sweep, the battery, the capacitor and the GPS all fit, and clear each other; each arm is one of the cut
  files; the narrowest carbon web is 4.12 mm on the floor, 3.28 mm on the clamp plate, 2.40 mm on the deck
  and 2.50 mm on both arms (limit 2.0); mass 290.3 g carbon + 7.5 g standoffs (limit 305 g).
- **Printed parts 12/12**, each **10/10**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 220 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm; goes on along
  its mounting direction; every copy is the same print; fastened, with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** every screw has its hole, walled round, and nothing else in its way; its thread; the
  right length; a seat; room for its head; a straight path for its driver. Every trapped part is trapped in
  all six directions (9 captures); the glued pad has its contact face (2696 mm²); all 22 printed pieces
  have a load path to the carbon; the motor screws and their heads clear every printed part in both
  patterns (32 positions); the hardware list adds up (15 lines, 105 pieces, 69.9 g).
- **Aircraft 2/2:** it stands level on its four skis (all at Z = −22.0) with everything else at least
  10 mm higher (the lowest is the belly skirt, 17.5 mm up); the arms' first bending mode is 254 Hz against
  a 250 Hz target.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **42 passed**. Besides the checks above they prove the
  checks bite: a good screw is moved 2 mm, made too long, too short, robbed of its counterbore or of its
  cover, and each time the right check must fail; a fairing without its pin must lift off; a mirrored copy
  must be caught.
- Lint: `ruff check` and `ruff format --check`: clean.

## Parts

### Carbon (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 3.0 mm | 1 | 53.3 g |
| `clamp_plate` | 2.0 mm | 1 | 25.0 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 8.0 mm | 2 | 51.3 g |
| `arm_rear` | 8.0 mm | 2 | 49.2 g |

Total 290.4 g. Flip one of each arm pair over for the left side.

### Printed (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Top shell | PETG/ASA, basalt | 1 | 38.5 g |
| `belly_tub` | Belly tub | PETG/ASA, near-black | 1 | 17.4 g |
| `tail_unit` | Antenna tail unit (GPS and SMA) | PETG/ASA, basalt | 1 | 12.3 g |
| `arm_fairing` | Arm fairing | PETG/ASA, basalt | 4 | 9.8 g |
| `motor_pod` | Motor bumper collar | TPU 95A, orange | 4 | 4.6 g |
| `landing_leg` | Landing ski | TPU 95A, dark grey | 4 | 8.6 g |
| `side_accent` | Side strake with cooling gills | PETG/ASA, orange | 2 | 2.0 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 5.7 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.0 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g |

Solid, the printed parts weigh ≤ 183.9 g: PETG/ASA ≤ 120.3 g and TPU ≤ 63.6 g (including the two camera
shims, which are not in the assembly). At a real 20-40 % infill they will be lighter.

### Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +5 mm² over the number in
the table. "Measured" is what the latest run found, in the print orientation.

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | On the bed | Goes on |
|---|---:|---:|---:|---|---|
| `fuselage_top` | 2800 / 2056 | 600 / 333 | 9 % / 1.0 % | underside down | from above |
| `belly_tub` | 1500 / 126 | 180 / 0 | 9 % / 3.8 % | underside down | from below |
| `tail_unit` | 350 / 2 | 220 / 10 | 8 % / 1.1 % | underside down | from above |
| `arm_fairing` | 40 / 6 | 60 / 13 | 8 % / 0.3 % | top down | from above |
| `motor_pod` | 260 / 141 | 60 / 0 | 6 % / 0.0 % | underside down | from above |
| `landing_leg` | 180 / 147 | 240 / 0 | 6 % / 0.5 % | top down | from below |
| `side_accent` | 80 / 5 | 80 / 0 | 6 % / 0.9 % | inner side down | from above |
| `camera_cradle` | 15 / 7 | 15 / 6 | 6 % / 0.3 % | underside down | from above |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.3 % | outer side down | from above |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 3.3 % | underside down | from above |
| `cap_cradle` | 60 / 37 | 60 / 0 | 6 % / 2.0 % | underside down | from above |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top down | from above |

The top shell is still the one to watch: its roof is a 2056 mm² bridge. Every other part prints cleanly
with small or zero bridges; the arm fairing now prints roof down (6 mm² bridge, down from 1075 mm² in
v1.1), and the faceted landing ski prints flange down with zero overhang.

![Exploded: the carbon sandwich and the armor lifted apart](exports/renders/frame_exploded.png)

## Assembly

1. **Inserts first.** Press the ten M3 heat-set inserts: six into the top shell's lugs from the split, one
   into each arm fairing's boss from outside.
2. **On the bottom plate:** the VTX tray (4× M2 × 6 from below) and the camera cradle (2× M2 × 6 from
   below). The two rear standoffs stand on the floor (M3 × 6 from below).
3. **The sandwich:** the four arms on the floor, front arms forward, the clamp plate on top. Twelve M3
   bolts from below: four M3 × 16 through the stack corners into the stack standoffs, eight M3 × 20 with
   nyloc nuts on top, 36 mm and 67 mm out along each arm.
4. **The capacitor cradle** on the clamp plate, 4× M2 × 16 from below through all three layers. The
   capacitor in, one zip tie through the tunnel.
5. **The stack** on its standoffs, the receiver on top, the VTX into its tray. **Motors** on the pads,
   4× M3 × 12 each from below; their wires along the arms.
6. **The fairings** over the arms and the wires, then the M3 × 30 pin under each arm. **The collars** over
   the pads.
7. **The deck** on its six standoffs: 4× M3 × 6 into the stack standoffs.
8. **The gill strakes** onto the top shell's flanks from inside on the bench (4× M2 × 6 pan head), then
   lower the top shell over the frame, feeding the motor wires through its four ports. **The tail cowl**
   behind the battery with the GPS in its pocket and the SMA through the raked bore: 2× M3 × 10 through its
   lugs and the deck into the rear standoffs.
9. **The belly** from below, six M3 × 10 up through its counterbored lugs.
10. **The camera** through the nose window into its cradle (a 19 mm camera gets the two shims), its two
    M2 × 6 pivot screws through the ports in the flanks.
11. **The skis** under the motors: 2× M3 × 14 with washers down through each collar's ears into the nyloc
    nuts in the ski's pockets. Snug, not tight: both ears are TPU.
12. The battery pad on the deck (glued), the strap, the battery.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion
> packs in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX sits inside
> the hull and the gills are only styling: do not run it at full power on the ground. Check your local
> rules before you fly.

## Printing and cutting notes

- **Carbon:** cut the plates and arms from `exports/cnc/*.dxf` (the STEP and STL files are the same faces,
  extruded). Two front arms and two rear arms, all 8 mm; flip one of each pair over for the left side. The
  narrowest web anywhere is 2.40 mm (on the deck).
- **Print files** in `exports/print/` are already in their print orientation: STL, 3MF and STEP per part.
  Everything fits a 220 mm bed. No supports anywhere: every bridge and overhang is in the table above,
  computed from the geometry, not proven on a printer.
- **Inserts:** M3, 4 mm long, 4.6 mm knurl, into 4.0 mm bores. Check yours against a test print first.
- **Clearances:** the armor keeps 0.35 mm off the carbon, except where it is meant to sit on it (the hull
  on the ears, the fairings on the arms); shell walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shells, fairings, gill strakes, tail cowl and cradles; TPU 95A for the
  motor collars, skis, battery pad and camera shims.

## Rebuild it

Everything is generated from the Python in `src/vulcan/`. From this directory:

```sh
uv sync --frozen
uv run --frozen vulcan check         # skeleton, printed parts, fastening, aircraft: about 45 s
uv run --frozen vulcan analyse       # the arm study
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen vulcan export   # cut, print, assembly files
xvfb-run -a uv run --frozen vulcan render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`vulcan all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_3mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1,
                arm_front_8mm_x2, arm_rear_8mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 12 printed parts, in their print orientation
  assembly/     vulcan_frame.step/.stl, vulcan_complete.step/.stl (armor and screws), Vulcan-7inch.FCStd
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, fastening.png, cut_sheet.png, accessories.png, parts/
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
- **Screws under TPU heads** (the collar-to-ski bolts) keep their place by nyloc nuts and washers, not by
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
