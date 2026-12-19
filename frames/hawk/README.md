# Hawk 7"

**A 7-inch cinema deadcat in a titanium-silver studio shell: front props pushed wide and out of the way, a
bolted pad for an action camera on the nose, teal flank strips, four arched TPU skis, and four replaceable
8 mm carbon arms clamped in a sandwich underneath. In v1.2 every piece of the shell is bolted, pinned or
trapped, and the arms stopped ringing in the props' band.**

![Hawk 7", assembled, from the front](exports/renders/hero.png)

Hawk is the Armor Line's camera ship. It flies the FPV camera in the nose and carries an action camera on top
ahead of the battery, so the layout is a 304.6 mm deadcat: the front motors sit 12.5 mm wider than the rear
ones. Every check passes: skeleton **41/41**, printed parts **14/14** (each **10/10**), fastening **11/11**,
aircraft **2/2**, no clashes between printed parts. Tests: **45 passed**.

A hawk hangs in the wind and watches. That is the job description.

## At a glance

| | |
|---|---|
| Class | 7" cinema carrier, deadcat studio shell, part of the Armor Line |
| Layout | deadcat: front motors at (±118, 97), rear at (±105.5, −110), wheelbase 304.6 mm |
| Props | 7" (177.8 mm), 29.6 mm between the closest tips; nearest disc stays 3.5 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3 (ESC 46 × 44.5, FC 42 × 40) |
| Skeleton | 2.5 mm bottom plate + four replaceable 8 mm arms + 2 mm clamp plate, 2 mm deck on six M3 standoffs |
| Arms | 28 mm under the clamp, straight taper to 17 mm at the pad, three M3 bolts each (2 front + 2 rear) |
| Arm first mode | **252 Hz** with all 93.9 g a pad carries (295 Hz with a motor and a prop only); target 250 Hz |
| Carbon mass | 282.6 g carbon + 7.5 g aluminium standoffs |
| Printed shell | 14 part designs, 24 pieces (22 in the assembly), ≤ 185.5 g if printed solid |
| Hardware | 72 screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 washers: 70.4 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), **one** SMA, **one** lollipop on the tail pod |
| Navigation | M10 GPS (25 × 25 × 8) in the tail pod, behind the battery |
| Cameras | analog 19-22 mm FPV camera in the nose (20-45° tilt) + an action camera up to 38 × 26 × 30 mm on top |
| Battery | on the deck: 6S LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope), two straps |
| Stance | four arched TPU skis; the belly rides 16.0 mm above the ground |
| Checks | skeleton 41/41, printed parts 14/14 (10/10 each), fastening 11/11, aircraft 2/2, pytest 45 passed |

## What changed in v1.2, and why

v1.1 was honest about its biggest hole: its README noted that the model did not say what held the shell,
fairings, strips, skis, tail pod or action-camera pad in place. Four engineering gaps are now closed in the
model itself:

**1. Every printed part is fastened and proven.** Every screw, insert, nut, washer, trapped body and glued
face is declared in `src/hawk/fastening.py`, and `hawk check` verifies hole walls, threads, screw lengths,
head seats, head clearance, driver reach, six-axis capture and load paths back to the carbon. See
[How it is held together](#how-it-is-held-together).

**2. The motor screws are full screws.** All 32 positions (both 16 × 16 and 19 × 19 M3 × 12 socket head, one
set bought) are checked against every printed part; each arched ski's top flange carries four blind pockets
for the heads, and the check knows the ski comes off to reach them.

**3. The arms no longer ring in the props' band.** v1.1 put the 6 mm arms at 144 Hz with a bare 62 g on the
tip, and only 119 Hz once the ski, collar and pad carbon it really carried were counted — dead centre of the
110–190 Hz once-per-revolution band of a 7" prop. Now the governing longer front arm reaches **252 Hz** with
all 93.9 g counted (**361 Hz** twisting). See [The arm study](#the-arm-study).

**4. Exact-fit deadcat prints and ten checks per part.** Front and rear deadcat arms differ slightly in
length (152.8 vs 152.4 mm), so the arm fairings split into `arm_fairing_front` (×2) and `arm_fairing_rear`
(×2), printed roof down with an M3 × 30 cross pin under the arm. The four arched skis align radially along
their arm axes with clamping ears across the arm, so all four skis (and all four motor collars) are exact
Z-rotated copies of one print. Every printed part now passes ten checks instead of seven, and nothing warns
about a deprecated CAD call.

What it cost: carbon rose from 200.7 g to 282.6 g (8 mm arms, eight clamp ears, extended clamp plate), plus
70.4 g of real fasteners that v1.1 did not count. The printed shell actually got slightly lighter, 186.3 g to
185.5 g solid, thanks to the low motor collars and lightened arched skis.

## What it is

- Layout **deadcat**, wheelbase **304.6 mm**, props **7"** (closest tips **29.6 mm** apart, nearest disc
  **3.5 mm** off the fuselage), motors **2806.5 / 2807** (slots for 16 × 16 and 19 × 19 M3).
- A **sandwich**: a **2.5 mm** bottom plate, four replaceable **8 mm** arms (two front plates, two rear
  plates; each root stops 1 mm short of the centre lines), and a **2.0 mm** clamp plate. Both plates reach
  out along every arm in an **ear**; three M3 bolts per arm clamp all three layers (one through the stack
  corner, one 36 mm out inside the hull, one 67 mm out in the ears).
- A **2.0 mm deck** on six M3 standoffs: four 28 mm stack standoffs on the clamp plate and two rear standoffs
  standing on the bottom plate.
- The studio shell is printed: a titanium-silver **upper fuselage** and graphite **belly tub** meeting at the
  waist seam (Z = 5.0) and clamping onto the carbon ears, separate **front and rear arm fairings**, low
  graphite **motor collars**, four **arched TPU skis**, the **tail pod** (GPS + 35° SMA), the bolted
  **action-camera pad** on the nose crown, and two **teal flank strips**.
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in its
  floor tray, a **19-22 mm** FPV camera (20-45° tilt, TPU shims for 19 mm included), a Ø13 × 27 capacitor
  ahead of the stack, the **SMA lollipop** clear of every prop disc, an **M10 GPS**, an **action camera**
  on the nose pad 1 mm ahead of the battery, and a 6S LiPo or 6S2P 21700 pack on the deck.

## How it is held together

Three kinds of joint, each verified on the solids:

- **Screws.** 88 positions are declared (72 are fitted: the motors have two patterns and use one). M3 screws
  into plastic thread into brass heat-set inserts with 1.5 mm of wall round the 4.0 mm bore; small M2 parts
  self-tap into 1.8 mm pilots with at least 3.0 mm of engagement; metal joints use standoffs or M3 nyloc nuts.
- **Trapped parts.** Every part held by its shape is shaken 0.6 mm along all six directions in its local
  frame and must run into carbon in every direction (9 captures).
- **One glued face:** the TPU battery pad on the top deck, 2696 mm² of contact.

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 6x M3 heat-set inserts in its lugs, pressed in from the split | hull clamshell > bottom_plate |
| `belly_tub` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | hull clamshell > bottom_plate |
| `tail_unit` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | tail/deck_0 > top_deck |
| `arm_fairing_front` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > clamp_plate |
| `arm_fairing_rear` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat rear_right > clamp_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the ski's into nyloc nuts | pad clamp front_right > arm_front_right |
| `landing_leg` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > arm_front_right |
| `action_shoe` | 2x M2 x 6 pan head up through the hull's front roof into its pilots | shoe/0 > fuselage_top > hull clamshell > bottom_plate |
| `side_accent` | 2x M2 x 6 pan head driven horizontally from inside the top shell into its pilots | side/right_0 > fuselage_top > hull clamshell > bottom_plate |
| `camera_cradle` | 2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > bottom_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > bottom_plate |
| `vtx_tray` | 4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor | vtx/0 > bottom_plate |
| `cap_cradle` | 4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip tie through the tunnel under the capacitor | cap/0 > bottom_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the ideas work:

- **The hull is a clamshell on the carbon ears.** The upper fuselage drops over the finished frame and seats
  directly on the four clamp-plate ears; the belly tub comes up from below and seats on the underside of the
  bottom plate's ears. Six M3 × 10 socket head screws pull the two halves together through counterbored lugs
  into heat-set inserts.
- **The action-camera pad and teal flank strips bolt on from inside on the bench.** Before the top shell goes
  on the frame, two M2 × 6 pan head screws go up through its flat front roof into the TPU action-camera pad,
  and four M2 × 6 pan head screws go horizontally outward through its lower vertical flanks into the two
  fore-aft symmetric teal strips.
- **Front and rear fairings pin under the arms.** Each fairing sits on the arm's top face, stops against the
  clamp ear inboard (via two throat cheeks) and the motor collar outboard, and is held down by one M3 × 30
  button head cross pin into a heat-set insert under the arm — no extra holes in the carbon.
- **Collar and arched ski clamp the motor pad.** Two M3 × 14 button head screws with washers go down through
  ears across the arm into M3 nyloc nuts captive in hexagonal pockets under each ski.
- **The camera goes in last**, through the nose window; its M2 × 6 pivot screws pass through 5 mm ports in
  the upper flanks so tilt can be adjusted with the shell closed.
- **Motor wires** run through the fairing tunnel and enter the hull via a 9 × 5 mm port above each clamp ear.

![Every screw, in teal, through the ghosted studio shell](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 12 | 2.9 | shoe, side, cradle, vtx |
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

Of the 88 declared screw positions, 34 are reachable as built, 48 sit behind a removable part (the motor
screws behind the skis, the collar bolts under the props, the stack deck screws under the battery, the four
inner arm bolts behind the belly tub) and 6 are bench screws (2 for the action-camera pad, 4 for the teal
flank strips).

## The idea behind the style

A cinema rig should look like a camera, not a race car: calm, metallic, precise. No particular product was
copied, only the studio-equipment character.

- **Titanium silver, graphite, one teal line.** The upper shell, tail pod and arm fairings are titanium
  silver; the belly tub, motor collars and action-camera pad are graphite; a bolted teal accent strip runs
  along each lower flank, just below the five upper-tier vent slots.
- **A two-tier section.** Every fuselage section runs a vertical lower wall to 45 % of its height (where the
  teal strips bolt flush), steps in to 90 % at 56 %, rises as a second near-vertical wall to 84 % (at 88 %
  width), then bevels into the crown.
- **A deadcat for the camera's sake.** The front motors sit 12.5 mm further out than the rear ones and the
  rear ones 13 mm further back than the front ones, pushing the front props wide of the camera nose while
  keeping the nearest prop disc 3.5 mm off the shell.
- **Everything that wants sky lives in the tail pod:** the M10 GPS in a pocket on top, the SMA raked back
  35°, bolted down by the rear deck screws.
- **Arched skis.** Each motor stands on a lightened arched TPU ski aligned along its arm axis so all four
  corners share one print, holding the belly 16.0 mm off the ground.

![The titanium-silver studio shell, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part and every
screw.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; F405 V4 class |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the bottom plate behind the clamp plate |
| FPV camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Action camera | 38 × 26 × 30 | on a bolted TPU pad on the nose crown, 1 mm ahead of the battery; measure yours |
| Capacitor | Ø13 × 27 | across the frame, in a cradle on the clamp plate ahead of the stack |
| GPS | 25 × 25 × 8 | an M10 module in the tail pod's top pocket |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the tail pod's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 × 12 socket head | checked in both 16 × 16 and 19 × 19 slots; each ski carries four blind pockets |

**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope comes from a class
listing, not a manufacturer drawing.

## The arm study

The arm is a cantilever (Euler-Bernoulli, woven carbon, E 60 GPa, 600 MPa) carrying the motor, the prop and
everything bolted to the pad. On Hawk's deadcat layout the front arms are slightly longer than the rear ones
(152.8 vs 152.4 mm), so the longer front arm governs the first bending mode (`U_MOTOR = 152.8 mm`). A 7" prop
turns at 6 500 to 11 500 rpm from hover to a hard cruise: 110 to 190 Hz once per revolution. The target is
**250 Hz**, a third above the top of that band.

What one motor pad carries: a 55 g motor, a 9.5 g prop, its 2 g nut, 6.4 g of the pad's own carbon beyond
the arm's width, a 4.6 g collar and a 9.3 g arched ski (both counted solid), and 7.1 g of screws, nuts and
washers: **93.9 g**. The front fairing and its pin, 11.2 g, are spread along the free arm.

| Arm | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | f1, Hz | f1 bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6 mm, bare 62 g tip | 16.6 | 62.0 | 53.4 | 483.1 | 859 | 144 | 139 | 218 |
| v1.1 with what its pad carried | 16.6 | 90.5 | 53.4 | 483.1 | 859 | 119 | 137 | 197 |
| + 8 mm thick | 22.1 | 93.9 | 126.5 | 644.1 | 1527 | 178 | 209 | 276 |
| + ears and a bolt at u = 67 | 16.7 | 93.9 | 174.9 | 704.2 | 1288 | 210 | 246 | 293 |
| **+ straight taper 28 -> 17 mm (Hawk)** | **23.2** | **93.9** | **254.5** | **2069.2** | **1852** | **252** | **295** | **361** |

"f1" uses the tip mass in its row; "f1 bare" is the same arm with a motor, a prop and its nut only (66.5 g).
From `exports/analysis/studies.txt`.

What bought the stiffness: **thickness** (6 to 8 mm: stiffness scales with the cube); **clamp ears with a
third bolt** at u = 67 mm (cutting free length from 104.8 mm to 85.8 mm); **a straight taper** (28 mm at the
ear to 17 mm at the pad); and **less mass on the tip** (four 8 mm pad windows, a low 4.6 g collar, and a
lightened 9.3 g arched ski).

What the model assumes: rigid inboard of the hull line (u = 48 mm), arm and ears bending as one bolted
section to u = 67 mm, first mode by Rayleigh's quotient on the static shape. It omits inboard plate
flexibility, joint damping and prop gyroscopics; expect the physical build 10–15 % lower and tap-test it.

![From below: the belly tub, the six hull screws and the four arched skis](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen hawk check`, everything passes:

- **Skeleton 41/41:** every part is one valid solid and no two overlap; every bolt (stack, clamp, standoffs,
  motors) has its hole walled round; props clear each other (29.6 mm between tips) and the skeleton stays
  2.5 mm outside every disc; the lollipop clears every disc; the ESC, FC, receiver, VTX, camera 20-45° sweep,
  battery, capacitor, GPS and action camera all fit the skeleton and clear each other; each arm is one of the
  cut files (`arm_front x2, arm_rear x2`); narrowest carbon webs are 4.12 mm (bottom), 3.28 mm (clamp),
  2.40 mm (deck) and 2.50 mm (both arms) against a 2.0 mm limit; mass 282.7 g carbon + 7.5 g standoffs
  (limit 300 g; manifest sums rounded plate masses to 282.6 g).
- **Printed parts 14/14**, each **10/10**: one valid solid; does not cut into the carbon; clear of
  electronics, motors and prop discs; lies on a flat face; fits a 220 mm bed; prints without supports within
  its declared limits; within thin-wall share; goes on along its mounting direction; every copy is the same
  print (no mirror images); fastened with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** all 88 screw positions pass hole, thread, length, seat, head room and driver path
  checks; all 9 captures trap their parts in all six directions; the glued battery pad has 2696 mm² of
  contact; all 23 placed printed pieces have a load path to the carbon; all 32 motor screw positions clear
  every printed part; hardware list adds up (15 lines, 107 pieces, 70.4 g).
- **Aircraft 2/2:** stands level on its four arched skis (Z = −20.0) with the belly 16.0 mm up; arms' first
  bending mode is 252 Hz with all 93.9 g carried (361 Hz twisting) against the 250 Hz target.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **45 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

## Parts

### Carbon (`exports/cnc/`)

| Part | Thickness | Qty | Mass (each) |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 44.9 g |
| `clamp_plate` | 2.0 mm | 1 | 25.2 g |
| `top_deck` | 2.0 mm | 1 | 11.1 g |
| `arm_front` | 8.0 mm | 2 | 51.7 g |
| `arm_rear` | 8.0 mm | 2 | 49.0 g |

Total 282.6 g. Flip one of each arm pair over for the left side; front and rear arms are not interchangeable.

### Printed (`exports/print/`)

| Part | What it is | Material | Qty | Mass (each, solid) |
|---|---|---|---:|---:|
| `fuselage_top` | Upper fuselage | PETG/ASA, titanium silver | 1 | 36.9 g |
| `belly_tub` | Belly tub | PETG/ASA, graphite | 1 | 16.4 g |
| `tail_unit` | Tail pod (GPS + SMA) | PETG/ASA, titanium silver | 1 | 11.5 g |
| `arm_fairing_front` | Front arm fairing | PETG/ASA, titanium silver | 2 | 9.3 g |
| `arm_fairing_rear` | Rear arm fairing | PETG/ASA, titanium silver | 2 | 9.3 g |
| `motor_pod` | Motor bumper collar | TPU 95A, graphite | 4 | 4.6 g |
| `landing_leg` | Arched landing ski | TPU 95A, black | 4 | 9.3 g |
| `action_shoe` | Action-camera pad | TPU 95A, graphite | 1 | 4.0 g |
| `side_accent` | Side accent strip | PETG/ASA, teal | 2 | 2.0 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 5.7 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.2 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g |

Solid, the printed parts weigh ≤ 185.5 g: PETG/ASA ≤ 115.1 g and TPU ≤ 70.4 g (including the two camera
shims, which are not in the assembly). At 20–40 % infill the printed mass will be lower.

### Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows +5 mm² over). "Measured" is
what the latest run found, in the print orientation:

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | On the bed | Goes on |
|---|---:|---:|---:|---|---|
| `fuselage_top` | 2800 / 2029 | 600 / 328 | 9 % / 0.4 % | underside down | from above |
| `belly_tub` | 1500 / 126 | 180 / 0 | 9 % / 3.0 % | underside down | from below |
| `tail_unit` | 350 / 2 | 220 / 10 | 8 % / 1.3 % | underside down | from above |
| `arm_fairing_front` | 40 / 6 | 60 / 13 | 8 % / 0.0 % | top down | from above |
| `arm_fairing_rear` | 40 / 6 | 60 / 13 | 8 % / 0.0 % | top down | from above |
| `motor_pod` | 260 / 141 | 60 / 0 | 6 % / 0.0 % | underside down | from above |
| `landing_leg` | 200 / 169 | 120 / 0 | 6 % / 0.9 % | top down | from below |
| `action_shoe` | 10 / 0 | 10 / 0 | 6 % / 0.0 % | underside down | from above |
| `side_accent` | 10 / 5 | 10 / 0 | 6 % / 1.2 % | inner side down | from above |
| `camera_cradle` | 15 / 7 | 15 / 6 | 6 % / 0.3 % | underside down | from above |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.3 % | outer side down | from above |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 3.3 % | underside down | from above |
| `cap_cradle` | 60 / 43 | 60 / 0 | 6 % / 2.5 % | underside down | from above |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top down | from above |

![Exploded: the carbon sandwich and studio shell lifted apart](exports/renders/frame_exploded.png)

## Assembly

1. **Inserts first.** Press the ten M3 heat-set inserts (4 mm long, 4.0 mm bore): six into `fuselage_top`'s
   lugs from the waist split, and one into each of the four arm fairings' bosses from outside.
2. **On the bottom plate:** bolt the VTX tray (4× M2 × 6 pan head from below) and the camera cradle (2× M2 × 6
   pan head from below). Fit the two rear standoffs on the bottom plate (2× M3 × 6 button head from below).
3. **The sandwich:** lay the four 8 mm arms on the bottom plate (front pair forward, rear pair back), clamp
   plate on top. Drive twelve M3 bolts up from below: four M3 × 16 button head through the stack corners into
   the four stack standoffs, and eight M3 × 20 button head with M3 nyloc nuts on top at u = 36 mm and u = 67 mm.
4. **The capacitor cradle** on the clamp plate: 4× M2 × 16 pan head up through bottom plate, front arm roots
   and clamp plate; capacitor in, zip tie through the tunnel.
5. **Electronics and motors:** mount the ESC, FC and receiver on the stack standoffs and drop the VTX into its
   tray. Bolt the four motors to the pads (16× M3 × 12 socket head from below) and route their wires along the
   arms.
6. **Fairings and collars:** fit `arm_fairing_front` over the front arms and `arm_fairing_rear` over the rear
   arms with the motor wires in the tunnels, then drive one M3 × 30 button head cross pin under each arm into
   its insert. Slip the four TPU motor collars over the pads from above.
7. **The top deck** on its six standoffs: 4× M3 × 6 button head into the stack standoffs.
8. **Bench-fit the upper shell:** bolt the TPU `action_shoe` onto the front roof from inside (2× M2 × 6 pan
   head) and the two teal `side_accent` strips onto the lower vertical flanks from inside (4× M2 × 6 pan head).
   Lower `fuselage_top` over the frame, guiding the motor wires through the four ports above the clamp ears.
9. **Tail pod:** seat the M10 GPS in its top pocket and the SMA through the 35° bore, then bolt `tail_unit`
   down through its two lugs and the deck into the rear standoffs (2× M3 × 10 button head).
10. **Belly tub:** bring `belly_tub` up from below onto the bottom plate's ears and drive the six M3 × 10
    socket head hull screws up through its counterbored lugs into the top shell's inserts.
11. **FPV camera:** slide the camera in through the nose window (with the two TPU shims for a 19 mm camera)
    and drive the two M2 × 6 socket head pivot screws through the flank ports.
12. **Arched skis:** press the eight M3 nyloc nuts into the hexagonal pockets under the skis' ears, bring each
    ski up under its motor pad (over the motor screw heads), and bolt collar to ski with 8× M3 × 14 button
    head screws and 7 mm washers. Snug, not tight: both ears are TPU.
13. **Battery pad and cameras:** glue `battery_pad` onto the top deck (leaving the standoff screw holes and
    strap slots clear), strap on the battery, and strap the action camera onto `action_shoe`.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive, and a deadcat's front props sit
> wide, right where your hands go when you carry it. Charge and store LiPo (and Li-ion) packs in a fire-safe
> bag, never charge unattended, retire puffy ones. Strap the action camera down properly: a 7-inch quad
> shrugging off a camera at height is everyone's problem. Check your local rules before filming over people
> or property.

## Printing and cutting notes

- **Carbon:** cut the 2.5 mm bottom plate, 2 mm clamp plate, 2 mm deck, two 8 mm front arms and two 8 mm rear
  arms from `exports/cnc/*.dxf`. The STEP and STL files are the same faces, extruded. Flip one of each arm
  pair over for the left side; label front vs rear arms.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 220 mm bed (the fuselage is 166 mm long). Label `arm_fairing_front` vs
  `arm_fairing_rear`.
- **Inserts:** M3, 4 mm long, 4.6 mm knurl, into 4.0 mm bores. Test-fit one insert before printing the shell.
- **Fit:** the shell keeps 0.35 mm off the carbon except where it bears on the clamp ears and arm tops; shell
  walls are 1.8 mm thick.
- **Materials:** PETG or ASA for the shell, tail pod, arm fairings, teal strips and internal cradles; TPU 95A
  for the motor collars, arched skis, action-camera pad, battery pad and camera shims.

## Rebuild it

Everything is generated from the Python in `src/hawk/`. From this directory:

```sh
uv sync --frozen
uv run --frozen hawk check          # skeleton, printed parts, fastening, aircraft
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
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_8mm_x2,
                arm_rear_8mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 14 printed parts, in their print orientation
  assembly/     hawk_frame.step/.stl, hawk_complete.step/.stl (shell and screws), Hawk-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, fastening.png, fastening_under.png, cut_sheet.png,
                accessories.png, parts/
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon and printed parts with mass,
                size, print face, hardware and load path; hardware list; every screw, capture and bond
```

The FreeCAD document has 129 objects in four groups: frame, accessories, hardware and gear. See
[the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Props in view:** the deadcat pushes the front props out sideways, but the camera's field of view is not
  modelled. Check your own footage.
- **Action camera:** a 38 × 26 × 30 mm box. Measure yours; anything longer front to back needs the pad moved.
- **Rush Tank Max Solo:** the envelope comes from a class listing, not a manufacturer drawing. Test-fit it.
- **Bridges** are computed from the geometry, not yet proven on a printer; `fuselage_top`'s roof is a
  2029 mm² bridge.
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **The 30.5 stack** is drawn on 5 mm standoffs; a real stack hangs on M3 bolts with spacers or grommets.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
