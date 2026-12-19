# Blizzard 7"

**A 7-inch long-range quad dressed as an aerospace orbiter spaceplane: an arctic-white faceted fuselage, an
obsidian heat-shield belly, vermilion thermal stripes, a dorsal fin full of navigation gear, and four
landing skids. In v1.2 every piece of that orbiter shell is bolted, pinned or trapped onto the carbon
sandwich, and the 8 mm arms ring cleanly above the props' band.**

![Blizzard 7", assembled, from the front](exports/renders/hero.png)

Blizzard is the aerospace orbiter of the Armor Line: a carbon sandwich (a 2.5 mm bottom plate, four
replaceable 8 mm arms, a 2 mm clamp plate and a 2 mm top deck) dressed in an arctic-white faceted upper
fuselage, an obsidian heat-shield belly tub, vermilion side thermal stripes, a swept GPS/SMA dorsal fin,
white arm fairings, obsidian TPU motor collars and four radial TPU orbiter skids. Every check passes:
skeleton **40/40**, printed parts **12/12** (each **10/10**), fastening **11/11**, aircraft **2/2**, no
clashes between printed parts. Tests: **44 passed**.

The name fits the look: a white shuttle with a black belly, built for long, cold, uneventful cruises to the
horizon and back.

## At a glance

| | |
|---|---|
| Class | 7" long range, aerospace-orbiter spaceplane styling, part of the Armor Line |
| Layout | true X, wheelbase 300 mm (the smallest round size whose props clear the fuselage by 2.5 mm) |
| Props | 7" (177.8 mm), 34.3 mm between tips; the nearest disc stays 3.1 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3 (ESC 46 × 44.5, FC 42 × 40) |
| Skeleton | 2.5 mm bottom plate + four replaceable 8 mm arms + 2 mm clamp plate, 2 mm deck on six M3 standoffs |
| Arms | 28 mm under the clamp and ears, straight taper to 17 mm at the pad, three M3 bolts each |
| Arm first mode | **262 Hz** with all 95.8 g a pad carries (309 Hz with a motor and a prop only), twisting 364 Hz; target 250 Hz |
| Carbon mass | 278.1 g carbon + 7.5 g aluminium standoffs |
| Printed shell | 12 part designs, 23 pieces (21 in the assembly), ≤ 185.4 g if printed solid |
| Hardware | 70 screws (M3 and M2), 10 M3 heat-set inserts, 16 M3 nyloc nuts, 8 washers: 69.1 g |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), one SMA, one lollipop antenna on the fin |
| Navigation | M10 GPS in a pocket on top of the dorsal fin, plus two angled RX antenna channels |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S 2600-3300 mAh LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four radial TPU orbiter skids; the belly rides 14.0 mm above the ground |
| Checks | skeleton 40/40, printed parts 12/12 (10/10 each), fastening 11/11, aircraft 2/2, pytest 44 passed |

## What changed in v1.2, and why

v1.1 left its printed shell unfastened ("plan on a drop of glue, a zip tie or double-sided tape") and ran
6 mm arms that rang right inside the 7-inch prop band once the landing skids and motor pods were counted.
v1.2 fixes four engineering fundamentals directly in the CAD model:

**1. Every printed part is mechanically fastened and proven.** Every screw is declared in
`src/blizzard/fastening.py` and verified by `src/blizzard/hardware.py` against the assembled solids: hole
clearance and wall, thread/insert/pilot/nut engagement, screw length, head seat, head room, straight driver
reach, 6-axis shape capture and a continuous load path to the carbon skeleton. See
[How it is held together](#how-it-is-held-together).

**2. Motor screws are fully modelled in both patterns.** All 32 M3 × 12 socket-head positions (16 × 16 and
19 × 19) are checked against every carbon and printed part; one set of 16 is counted in the BOM. The
orbiter skids carry four blind pockets clearing both patterns and come off to reach the motor screws.

**3. The arms clear the 250 Hz target with full carried tip mass.** v1.1's 6 mm arms were reported at
149 Hz on a bare 62 g tip — which fell to **124 Hz** once the skid, motor collar and pad carbon were
counted, straight in the middle of the 110–190 Hz hover-to-cruise prop band. Upgrading to 8 mm arms, clamp
ears with an outer M3 bolt at `u = 67 mm`, a 28 → 17 mm straight taper, four 8 mm pad lightening windows
and a lower motor collar lifts the first bending mode to **262 Hz** (309 Hz bare, twisting 364 Hz). See
[The arm study](#the-arm-study).

**4. Full 10-check print verification and one-print multiples.** Every printed part now passes 10/10 checks
(including mounting direction `goes_on`, identical-copy `same_print`, and `held` load path). Aligning each
`orbiter_skid` radially along its arm axis makes all four skids identical rotated copies of one print, and
both vermilion `thermal_stripe` accents are fore-aft symmetric so left and right are one print turned 180°.
All deprecated loft calls were also removed (`Solid.loft`), so the suite runs warning-free.

What it cost: carbon mass rose from 198.7 g to 278.1 g (8 mm arms and eight clamp ears), plus 69.1 g of
real steel/brass hardware that v1.1 did not count. Printed shell mass stays compact at ≤ 185.4 g solid,
and the arm fairings now print roof-down with only 6 mm² of bridges instead of 1044 mm².

## What it is

- **True X**, wheelbase **300 mm**, props **7"** (**34.3 mm** between tips), motors **2806.5 / 2807**
  (slots for 16 × 16 and 19 × 19 M3).
- Skeleton: a **2.5 mm** bottom plate, four replaceable **8 mm** arms (their roots fill the clamp plate's
  footprint, each stopping 1 mm short of the centre lines), a **2 mm** clamp plate over the roots and a
  **2 mm** deck on six M3 standoffs. Both bottom and clamp plates reach out along every arm in an **ear**
  carrying a third M3 clamp bolt at `u = 67 mm`.
- Skin: an arctic-white faceted orbiter fuselage with side louvers, an obsidian heat-shield belly, two
  vermilion thermal stripes, roof-down arm fairings that hide the motor wires, low obsidian TPU motor
  collars and four radial TPU orbiter skids (belly clearance **14.0 mm**).
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in a
  tray on the bottom plate behind the clamp plate, a **19-22 mm** camera (20-45° tilt) in a nose cradle, a
  Ø13 × 27 capacitor across the front of the stack, an **M10 GPS** and raked **SMA lollipop** on the dorsal
  fin, and a 6S LiPo or 6S2P 21700 pack on the deck.

## How it is held together

Three kinds of joint, each checked on the actual solids:

- **Screws.** 86 positions are declared (70 fitted: the motors have two patterns and use one). M3 fasteners
  into printed parts use brass heat-set inserts (4.0 mm bore, 1.5 mm wall) or M3 nyloc nuts; small M2
  fasteners self-tap into 1.8 mm pilots with at least 3.0 mm of engagement.
- **Trapped parts.** Every part held by shape is shaken 0.6 mm along all six directions and must collide
  with carbon (9 captures: the hull clamshell, 4 motor-pad clamps, 4 arm-fairing seats).
- **One glued face:** the TPU battery pad bonded to the top deck (2699 mm² contact area).

| Part | What holds it | Load path to the carbon |
|---|---|---|
| `fuselage_top` | 6x M3 heat-set inserts in its lugs, pressed in from the split | hull clamshell > bottom_plate |
| `thermal_belly` | 6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts | hull clamshell > bottom_plate |
| `thermal_stripe` | 2x M2 x 6 pan head driven outward from inside the fuselage flanks into its pilots | stripe/right_0 > fuselage_top > hull clamshell > bottom_plate |
| `dorsal_fin` | 2x M3 x 10 button head through its lugs and the deck into the rear standoffs | fin/deck_0 > top_deck |
| `arm_fairing` | 1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm | fairing seat front_right > clamp_plate |
| `motor_pod` | 2x M3 x 14 button head with washers, down through its ears and the skid's into nyloc nuts | pad clamp front_right > arm_front_right |
| `orbiter_skid` | 2x M3 nyloc nuts in the hexagonal pockets under its ears | pad clamp front_right > arm_front_right |
| `camera_cradle` | 2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks into the camera's pivot threads | cradle/base_0 > bottom_plate |
| `camera_shim` | the camera's pivot screw passes through it | cradle/pivot_right > camera_cradle > cradle/base_0 > bottom_plate |
| `vtx_tray` | 4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor | vtx/0 > bottom_plate |
| `cap_cradle` | 4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip tie through the tunnel under the capacitor | cap/0 > bottom_plate |
| `battery_pad` | contact adhesive or 3M VHB to the top deck | pad glued to the deck > top_deck |

How the orbiter joints work:

- **The hull is a clamshell on the clamp ears.** `fuselage_top` lowers over the finished skeleton and rests
  directly on the four clamp-plate ears; `thermal_belly` comes up from below and bears on the underside of
  the bottom-plate ears. Six M3 × 10 socket-head screws come up through counterbored lugs in the belly into
  M3 heat-set inserts in the top shell, clamping both shells onto the carbon sandwich.
- **The vermilion thermal stripes screw in from inside.** Each stripe seats into a flat flank recess above
  the lugs and below the louvers, held by two M2 × 6 pan-head screws driven outward from inside
  `fuselage_top` on the bench before the shell goes on the frame.
- **The dorsal fin bolts to the rear standoffs.** Two integrated lugs sit on the top deck over the rear
  standoffs so the two M3 × 10 rear deck screws clamp both the fin and the deck together.
- **Each fairing locks onto its 8 mm arm without drilling the carbon.** It rests on the arm's top face
  between the clamp ear (stopped by two throat cheeks) and the motor collar, held down by a single M3 × 30
  button-head cross-pin passing under the arm into an M3 heat-set insert. Motor wires pass from the tunnel
  into the hull through a 9 × 5 mm port above each clamp ear.
- **Collar and orbiter skid clamp the motor pad.** `motor_pod` drops over the pad from above and
  `orbiter_skid` rises from below; two M3 × 14 button-head screws with washers pass down through matching
  clamping ears across the arm into M3 nyloc nuts trapped in hexagonal pockets under the skid's ears.
- **The camera goes in last**, through the nose window, with its two M2 × 6 pivot screws driven through
  5 mm ports in the fuselage flanks so tilt can be adjusted with the shell closed.

![Every screw, in vermilion, through the ghosted orbiter shell](exports/renders/fastening.png)

### Hardware list (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M2 x 6 pan head screw | 10 | 2.4 | stripe, cradle, vtx |
| M2 x 6 socket head screw | 2 | 0.5 | cradle |
| M2 x 16 pan head screw | 4 | 1.8 | cap |
| M3 x 6 button head screw | 6 | 3.1 | deck, frame |
| M3 x 10 button head screw | 2 | 1.4 | fin |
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

Total: **70 fitted screws**, **10 M3 inserts**, **16 M3 nyloc nuts**, **8 washers**, **1 adhesive**:
**105 pieces**, **69.1 g**. Of the 86 checked screw positions, 34 are reachable as built, 48 sit behind a
removable part (motor screws behind the skids, collar bolts under the props, deck stack screws under the
battery, four inner arm bolts behind the belly) and 4 are bench screws (the thermal stripes).

## The idea behind the style

The brief was a spaceplane, not a drone with stickers. No particular vehicle was copied, only the
character: white top, black belly, hard facets, a fin, and ski runners.

- **Faceted like a heat-shield tile, not rounded like a bar of soap.** Every fuselage section runs a
  vertical skirt at the waist (4.5 mm, or 22 % of the height where that is less), a drafted flank up to a
  shoulder at 66 % of the height and 88 % of the width, a bevel, then a flat crown (52 to 88 % of the half
  width, station by station).
- **Widest amidships, tapering clean to both ends.** 73 mm across over the stack, 166.4 mm nose to tail,
  37.5 mm tall from the waist seam to the top deck.
- **The belly is a separate, darker part.** An obsidian tub with a 3.2 mm bevel all round wraps the bottom
  plate from below. Its 38 × 140 mm sole window keeps every under-plate screw (except the four inner arm
  bolts) reachable and lets the VTX fan breathe.
- **Two vermilion thermal stripes** sit in flank recesses above the hull lugs and below the cooling
  louvers. Changing the accent is a spool swap.
- **Five louvers each side** along the ESC and FC, four cooling slots over the VTX in the tail.
- **The dorsal fin** rises behind the battery and carries everything that wants sky: the M10 GPS in a
  pocket on top, the SMA bulkhead raked back 35°, and two receiver-antenna channels splayed out and back.
- **Skids, not legs.** Each motor stands on a radial TPU ski-runner pylon with upturned ski tips and a
  self-supporting weight-relief arch, aligned along its arm axis so all four are one print.

![The orbiter shell, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part, every
other envelope and every screw.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; F405 V4 class |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack; two antenna channels in the fin |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the bottom plate behind the clamp plate |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Capacitor | Ø13 × 27 | across the frame, in a cradle on the clamp plate ahead of the stack |
| GPS | 25 × 25 × 8 | an M10 module in the fin's top pocket |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the fin's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S 2600-3300 mAh LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 × 12 socket head | checked in both 16 × 16 and 19 × 19 positions; blind pockets in each skid |

**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope comes from a seller's
listing, not a manufacturer drawing.

## Studies

### Why 300 mm: the wheelbase study

The props need at least 25 mm between tips, and every prop disc must stay at least 2.5 mm clear of the
orbiter fuselage. The study slices the real fuselage at the bottom, middle and top of the props' height
band and measures each slice from every motor axis (from `exports/analysis/studies.txt`):

| Wheelbase, mm | Tip gap, mm | Body clearance, mm |
|---:|---:|---:|
| 284 | 23.0 | −4.2 |
| 290 | 27.3 | −1.5 |
| **300** | **34.3** | **3.1** |
| 304 | 37.2 | 4.9 |
| 312 | 42.8 | 8.5 |

290 mm puts the discs 1.5 mm into the fuselage. 300 mm is the smallest round size that clears it with
margin.

### The arm study

The arm is a cantilever (Euler-Bernoulli, woven carbon, E 60 GPa, 600 MPa) carrying the motor, the prop and
everything bolted to the motor pad. A 7" prop turns at 6 500 to 11 500 rpm from hover to a hard cruise:
110 to 190 Hz once per revolution. The target is **250 Hz**, a third above the top of that band.

What one motor pad carries: a 55 g motor, a 9.5 g prop, its 2 g nut, 6.4 g of pad carbon beyond the arm's
width, a 4.6 g collar and an 11.2 g orbiter skid (both counted solid), and 7.1 g of screws, nuts and
washers: **95.8 g**. The arm fairing and its cross-pin (**11.2 g**) are spread along the free arm.

| Arm, free length to the motor | Free arm, g | Tip, g | k up, N/mm | k side, N/mm | F up, N | f1, Hz | f1 bare, Hz | Twist, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1.1 as published: 6 mm, bare 62 g tip | 16.1 | 62.0 | 57.8 | 523.3 | 882 | 150 | 145 | 221 |
| v1.1 with what its pad carried | 16.1 | 89.6 | 57.8 | 523.3 | 882 | 124 | 143 | 200 |
| + 8 mm thick | 21.5 | 95.8 | 137.1 | 697.7 | 1569 | 184 | 218 | 277 |
| + ears and a bolt at u = 67 | 16.1 | 95.8 | 191.3 | 765.0 | 1322 | 218 | 258 | 296 |
| **+ straight taper 28 -> 17 mm (Blizzard)** | **22.5** | **95.8** | **278.8** | **2254.8** | **1914** | **262** | **309** | **364** |

"f1" uses the tip mass in its row; "f1 bare" is the same arm with a motor, a prop and its nut only (66.5 g).
The model treats the sandwich as rigid inboard of the hull line (`u = 48`), arm and ears bending together
out to the outer bolt (`u = 67`), and the arm bending alone from there to the motor (`u = 150`), using a
Rayleigh quotient on the static deflection shape. Expect the real tap-test frequency 10 to 15 % lower due
to inboard plate compliance and joint damping; tap-test the first build.

![From below: the thermal belly tub, the six hull screws and the four orbiter skids](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen blizzard check`, everything passes:

- **Skeleton 40/40:** every part is one valid solid and no two overlap; every bolt (stack, inner and outer
  arm clamp bolts, standoffs, motors) has its hole with carbon round it; the props clear each other
  (34.3 mm between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every
  disc; the ESC, FC, receiver, VTX, camera 20-45° sweep, battery, capacitor and GPS all fit the skeleton
  and clear each other; each arm is one of the cut files (`arm_front x2, arm_rear x2`); narrowest carbon
  webs are 4.12 mm (bottom plate), 3.28 mm (clamp plate), 2.59 mm (deck) and 2.50 mm (both arms) against a
  2.0 mm limit; mass is 278.2 g carbon + 7.5 g standoffs (limit 300 g; measured on the solids, differing
  from the manifest's 278.1 g by rounding).
- **Printed parts 12/12**, each **10/10**: one valid solid; does not cut into the carbon; clear of
  electronics, motors and prop discs (plus 2.5 mm); lies on a flat face; fits a 220 mm bed; prints without
  supports within its declared limits; walls at least 0.9 mm; goes on along its mounting direction; every
  copy is the same print (never a mirror image); fastened with a load path to the carbon.
- **No two printed parts clash.**
- **Fastening 11/11:** every screw has its hole walled round and nothing else in its way; its thread; the
  right length; a seat; room for its head; a straight driver path (34 open, 48 behind removable parts,
  4 bench); all 9 captures trap in all 6 directions; the glued battery pad has 2699 mm² of contact; all 22
  printed pieces reach the carbon; all 32 motor screw positions (16 × 16 and 19 × 19) clear every printed
  part; the hardware list adds up (15 lines, 105 pieces, 69.1 g).
- **Aircraft 2/2:** stands level on its four orbiter skids (`Z = −18.0`, belly 14.0 mm above ground); arms'
  first bending mode is 262 Hz with all 95.8 g carried (309 Hz bare, twisting 364 Hz) against a 250 Hz
  target.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **44 passed** (including fault-injection tests proving the
  screw, capture and mirror checks bite when something is moved, shortened, lengthened, unseated or mirrored).
- Lint: `ruff check` and `ruff format --check`: clean.

## Parts

### Carbon (`exports/cnc/`)

| Part | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 44.6 g |
| `clamp_plate` | 2 mm | 1 | 25.0 g |
| `top_deck` | 2 mm | 1 | 11.1 g |
| `arm_front` | 8 mm | 2 | 50.4 g |
| `arm_rear` | 8 mm | 2 | 48.3 g |

Total **278.1 g** (+ 7.5 g aluminium standoffs). Flip one of each arm pair over for the left side. Front
and rear arms differ because the clamp plate reaches 40.5 mm forward vs 35.5 mm back, and only the front
roots carry the capacitor cradle's M2 through-holes.

### Printed (`exports/print/`)

| Part | What it is | Material | Qty | Mass each, solid |
|---|---|---|---:|---:|
| `fuselage_top` | Orbiter upper fuselage | PETG/ASA, white | 1 | 35.1 g |
| `thermal_belly` | Thermal belly tub | PETG/ASA, black | 1 | 16.4 g |
| `thermal_stripe` | Side thermal stripe (accent) | PETG/ASA, vermilion | 2 | 1.8 g |
| `dorsal_fin` | Dorsal fin (GPS + SMA + RX) | PETG/ASA, white | 1 | 9.5 g |
| `arm_fairing` | Arm fairing | PETG/ASA, white | 4 | 9.4 g |
| `motor_pod` | Motor bumper collar | TPU 95A, black | 4 | 4.6 g |
| `orbiter_skid` | Orbiter landing skid | TPU 95A, black | 4 | 11.2 g |
| `camera_cradle` | Camera cradle | PETG/ASA | 1 | 2.2 g |
| `camera_shim` | Shim for a 19 mm camera | TPU 95A | 2 | 0.3 g |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 5.7 g |
| `cap_cradle` | Capacitor cradle | PETG/ASA | 1 | 1.3 g |
| `battery_pad` | Battery pad | TPU 95A | 1 | 10.2 g |

Solid, the printed parts weigh **≤ 185.4 g**: PETG/ASA ≤ 111.4 g and TPU ≤ 74.0 g (including the two
camera shims, which are not in the assembly). At 20–40 % infill the real printed mass is lower.

### Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows +5 mm² over) and what
share of its surface may read thinner than 0.9 mm. Measured values from the latest run:

| Part | Bridges: limit / measured, mm² | Overhang: limit / measured, mm² | Thin walls: limit / measured | On the bed | Goes on |
|---|---:|---:|---:|---|---|
| `fuselage_top` | 2800 / 2518 | 600 / 292 | 9 % / 2.4 % | underside down | from above |
| `thermal_belly` | 1500 / 126 | 180 / 0 | 9 % / 3.9 % | underside down | from below |
| `thermal_stripe` | 0 / 0 | 0 / 0 | 6 % / 0.3 % | outer side down | from above |
| `dorsal_fin` | 20 / 0 | 60 / 25 | 8 % / 1.1 % | underside down | from above |
| `arm_fairing` | 40 / 6 | 60 / 13 | 8 % / 0.1 % | top down | from above |
| `motor_pod` | 260 / 141 | 60 / 0 | 6 % / 0.0 % | underside down | from above |
| `orbiter_skid` | 200 / 173 | 40 / 0 | 6 % / 0.3 % | top down | from below |
| `camera_cradle` | 15 / 7 | 15 / 6 | 6 % / 0.0 % | underside down | from above |
| `camera_shim` | 0 / 0 | 0 / 0 | 6 % / 0.6 % | outer side down | from above |
| `vtx_tray` | 25 / 0 | 15 / 0 | 6 % / 3.3 % | underside down | from above |
| `cap_cradle` | 60 / 48 | 60 / 0 | 6 % / 3.2 % | underside down | from above |
| `battery_pad` | 0 / 0 | 0 / 0 | 6 % / 0.0 % | top down | from above |

The upper fuselage's 2518 mm² of bridges are the flat ceilings of its stepped inner bays (the one part to
watch on your printer). Printing the arm fairings roof-down eliminated their 1044 mm² wire-channel bridge,
and printing the orbiter skids flange-down leaves zero overhang.

![Exploded: carbon sandwich and orbiter shell lifted apart](exports/renders/frame_exploded.png)

## Assembly

1. **Inserts first.** Press the ten M3 heat-set inserts (4 mm long, 4.6 mm knurl into 4.0 mm bores): six
   into `fuselage_top`'s lugs from the waist split, and one into each `arm_fairing` boss from outside.
2. **On the bottom plate:** bolt `vtx_tray` (4× M2 × 6 pan head from below) and `camera_cradle` (2× M2 × 6
   pan head from below), plus the two rear standoffs (2× M3 × 6 button head from below).
3. **The carbon sandwich:** lay the four 8 mm arms on the bottom plate (front arms forward, flipped for the
   left side) and place the 2 mm clamp plate on top. Drive twelve M3 bolts from below: 4× M3 × 16 button
   head through the stack corners into the four stack standoffs, and 8× M3 × 18 button head with M3 nyloc
   nuts on top at `u = 36 mm` and `u = 67 mm` (in the clamp ears).
4. **Capacitor cradle** on the clamp plate: 4× M2 × 16 pan head from below through the bottom plate, front
   arm roots and clamp plate. Seat the capacitor with one zip tie through the tunnel.
5. **Electronics & motors:** mount the ESC, FC and receiver on the stack standoffs and seat the VTX in its
   tray. Bolt the four motors onto the pads with 4× M3 × 12 socket head each from below and route motor
   wires along the arms.
6. **Arm fairings and motor collars:** drop each `arm_fairing` over its arm and motor wires, lock it with
   its M3 × 30 button-head cross-pin under the arm, and slip each TPU `motor_pod` over its motor pad.
7. **Top deck:** bolt the 2 mm deck onto the four stack standoffs (4× M3 × 6 button head).
8. **Thermal stripes & upper fuselage:** on the bench, screw both vermilion `thermal_stripe` accents into
   `fuselage_top`'s flank recesses from inside (4× M2 × 6 pan head). Lower `fuselage_top` over the frame,
   feeding motor wires through the four ports above the clamp ears.
9. **Dorsal fin:** seat the M10 GPS, raked SMA bulkhead and dual RX antenna tubes in `dorsal_fin`, place it
   behind the battery, and bolt it down with 2× M3 × 10 button head through its lugs and the deck into the
   rear standoffs.
10. **Thermal belly:** fit `thermal_belly` from below and drive 6× M3 × 10 socket-head screws up through
    its counterbored lugs into `fuselage_top`'s inserts.
11. **Camera:** slide the camera in through the nose window (with both TPU shims for a 19 mm camera) and
    drive 2× M2 × 6 socket-head pivot screws through the 5 mm ports in the fuselage flanks.
12. **Orbiter skids:** fit each `orbiter_skid` under its motor pad (aligning the blind pockets over the
    motor screw heads) and clamp it to `motor_pod` with 2× M3 × 14 button head + 7 mm washers down into M3
    nyloc nuts in the hex pockets. Snug, not tight: both ears are TPU.
13. **Battery pad:** bond `battery_pad` to the top deck with contact adhesive or 3M VHB, thread the battery
    straps, and fly.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo (and Li-ion)
> packs in a fire-safe bag, never charge unattended, retire puffy ones. The VTX lives in a closed tail bay:
> do not run it at full power on the ground. Long range and beyond-line-of-sight flying are regulated almost
> everywhere; check your local rules before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/blizzard/`. From this directory:

```sh
uv sync --frozen
uv run --frozen blizzard check          # skeleton, printed parts, fastening, aircraft: about 45 seconds
uv run --frozen blizzard analyse        # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen blizzard export   # cut, print, assembly files
xvfb-run -a uv run --frozen blizzard render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`blizzard all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_8mm_x2,
                arm_rear_8mm_x2: DXF + STEP + STL each
  print/        stl/, 3mf/, step/: all 12 printed parts, in their print orientation
  assembly/     blizzard_frame.step/.stl, blizzard_complete.step/.stl (shell and screws), Blizzard-7inch.FCStd
  analysis/     studies.json, studies.txt (wheelbase and arm studies)
  renders/      hero and detail shots, fastening.png, fastening_under.png, cut_sheet.png, accessories.png, parts/
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon and printed parts with mass, size,
                print face, hardware and load path; the hardware list; every screw, trapped part and glued face
```

The FreeCAD document has 125 objects in four groups: Frame, Accessories, Hardware and Gear, licensed
CERN-OHL-S-2.0 in its metadata. See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Rush Tank Max Solo:** the envelope comes from a seller's listing. Test-fit it before printing the tray.
- **Bridges** are computed from the geometry, not yet proven on a printer (watch the fuselage's stepped bay
  ceilings).
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **Arm tap test:** the 262 Hz bending mode is an Euler-Bernoulli / Rayleigh-quotient estimate; tap-test
  the first real build to measure inboard plate compliance and joint damping.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
