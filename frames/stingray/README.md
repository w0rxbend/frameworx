# Stingray 7"

**A 7-inch long-range quad in a stingray suit: faceted white skin, a knife-edge chine, wing-root arm sleeves and four teal-booted legs, all over a Droplet 7" skeleton.**

![Stingray 7", assembled, from the front](exports/renders/hero.png)

Stingray is the sharp-edged member of the frameworx **Shell Line**. It takes the [Droplet 7"](../droplet/) carbon
plate exactly as it is and throws a completely different coat over it: where Droplet is a smooth white pebble,
Stingray is all facets, creases and attitude. Every millimetre is Python, every part has to pass its checks before
anything gets cut or printed, and the latest run passed all of them, with one defect open.

> [!WARNING]
> **Open defect: the arms ring too low.** Their first bending mode is **88 Hz** by calculation, and the target is
> 250 Hz. This revision accepts the miss and does not fix it. `stingray check` prints it as `OPEN`, apart from the checks
> that pass: see [the arms ring too low](#the-arms-ring-too-low).

## At a glance

| | |
|---|---|
| Class | 7" long-range, carbon skeleton fully clad in printed shells |
| Wheelbase | 290 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 27.3 mm between tips |
| Motors | 2806.5 / 2807 class; slotted mounts take 16 x 16 and 19 x 19 M3 |
| Stack | 30.5 x 30.5 M3 (sized for SpeedyBee F405 V4 + BLS 55A) |
| Carbon | 5 mm plate (body, arms, motor pads) + 2 mm deck on four standoffs, screwed to the ends of the stack's bolts |
| Skeleton mass | 128.0 g carbon |
| Hardware | 35 g of screws, nuts, washers and standoffs, [listed below](#hardware) |
| Skin | 18 printed designs, 32 pieces on the quad (plus 2 optional camera shims); PETG/ASA + TPU 95A |
| Video | analog: Rush Tank Max Solo class VTX inside, one SMA pigtail, one lollipop antenna |
| Camera | 19-22 mm analog in the nose, 20-45 deg tilt |
| Battery | on the deck, two straps: a 6S LiPo up to 45 x 80 x 45 mm, or a 6S1P 21700 Li-ion pack (3 x 2 cells, 66 x 72 x 45 mm) |
| Stance | four printed legs; the belly rides 27.2 mm off the ground |
| Arm first mode | **88 Hz, target 250 Hz: missed**; a prop shakes it once per turn at 5,302 rpm |
| Verified | skeleton 42/42, joints 17/17, printed parts 18/18 (7/7 each, 8/8 for the ones printed more than once), skin 5/5, no clashes, 43 tests passed; **1 open defect**: the arms' first mode |

## What it is

- **290 mm wheelbase, 7" props, 2806.5 motors.** The motor mounts are slots, so 16 x 16 and 19 x 19 patterns both
  bolt straight on.
- **A two-piece carbon skeleton.** A 5 mm unibody plate carries the body, the four arms and the motor pads; a 2 mm
  deck rides on four short standoffs at the ends of the stack's own bolts.
- **A fully printed skin.** The parting line is the plate's mid-plane: upper shells come down onto it, lower shells
  come up to it, and the carbon's edge disappears between them.
- **Analog video, tidied away.** The VTX lives inside the tail, with **one** SMA pigtail and **one** lollipop
  antenna.
- **A 19-22 mm analog camera** sits inside the nose behind its own window.
- **It stands on four legs.** Not on its belly, not on its antennas: on four TPU boots, with the belly 27 mm up.

## The idea: a stingray, not a pebble

The look comes from toy-class hobby drones: a tall, angular body, arm sleeves that grow out of it like wings, and
legs under the motors. No particular product or brand was copied, only the general character.

- **The body is faceted, not round.** In cross-section it rises as a straight skirt over the plate's edge, then a
  facet flares outward to a sharp **chine**, then a second facet leans back in to the flat deck. At the nose and
  the tail, where there is no deck, the two upper facets meet in a **sharp lengthwise ridge**.
- **The sleeves are gable roofs.** Instead of a rounded top: two flat facets and a sharp crest. Next to the body a
  sleeve stands 22 mm tall and it sweeps down to 13 mm at the motor. That is the stingray's wing root.
- **Legs.** Each motor foot turns into a slim 27 mm leg, raked 12 deg outward.
- **The accent is teal.** Motor cups (the same PETG/ASA from a second spool), leg boots and the receiver's
  antenna tubes (TPU).

![The whole skin, no electronics](exports/renders/skin.png)

## The hardware it is sized for

Each item is modelled as a solid envelope, rounded up a little, for the clearance checks and the pictures.

| Item | Modelled as, mm | Source | Confidence |
|---|---|---|---|
| Flight controller | 42 x 40 x 8; 8.0 at the bolt holes | SpeedyBee F405 V4: 41.6 x 39.4 x 7.8, 30.5 holes | high |
| 4-in-1 ESC | 46 x 44.5 x 8.5; 8.1 at the bolt holes | SpeedyBee BLS 55A: 45.6 x 44 x 8.1 | high |
| Rush Tank Max Solo | 25 x 41 x 12 | seller listing only: about 40 x 24 x 10.5, plus the fan | **medium** |
| Camera | 22 x 22, lens 14 dia. | the largest of the 19-22 mm class; a 19 mm camera uses the TPU shims | high |
| ELRS receiver | 18 x 13 x 4, plus 2 antenna tubes | typical | medium |
| Capacitor | 13 dia. x 27 | 1000 uF 35 V / 680 uF 50 V, 12.5 dia. x 25 | high |
| VTX antenna | 30 stem, 26 dia. x 12 head | a typical lollipop | medium |
| LiPo battery | 45 x 80 x 45 | the largest 6S LiPo the deck is checked with | medium |
| Li-ion battery | 66 x 72 x 45 | 6S1P: 3 x 2 cells of 21.7 x 70 mm, plus their wrap | medium |
| Battery lead | two 4.5 mm wires, XT60 pair 16.4 x 8.6 x 34 | 12 AWG silicone wire | medium |

> [!NOTE]
> **There is no "SpeedyBee F407".** No such model could be found, so the frame is sized for the F405 V4 / BLS 55A
> class stack.

> [!IMPORTANT]
> **Rush Tank Max Solo:** no manufacturer drawing could be found; the size comes from a seller listing. The VTX lies
> in a printed tray on four M2 screws and is held by a strap. **Test-fit your own VTX before you print the tray.**

## Design decisions, and why

- **It stands on its legs alone.** The four boot soles lie in one plane (Z = -31.6 mm) and the belly sits 27.2 mm
  above it, so the camera, the belly and the antennas stay out of the grass. The belly pad is simply a cover for
  the screw heads: it clips in and pulls out by hand.
- **Each leg is one piece with its motor foot.** It prints on the face that the motor's screws clamp, leg up. The leg
  tapers towards its tip and rakes out 12 deg, so it needs no support. The foot meets the cup at the carbon's
  underside, and four open recesses leave the motor's screws in reach.
- **TPU boots.** They snap over a bead on a spigot at the end of each leg, take the hit on landing and protect the
  leg.
- **The chine flares out by 20 % of the half width**, at most 9 mm above the skirt. The facets lean at most 32 deg
  from vertical, so the shell prints without support (the limit is 50 deg).
- **The deck cuts the ridge in the middle.** The deck has to be flat and wide enough for the 30.5 standoffs, so
  the sharp ridge only shows at the nose and the tail.
- **The sleeve's ceiling is a flat terrace under the crest.** The sleeve roof is shallow (about 30 deg), so inside,
  the walls climb at 45 deg and finish in a flat ceiling the printer bridges. The motor-wire channel is at least
  10.7 x 2.9 mm.
- **Taller motor cups**: 13.2 mm instead of 11, so the sleeve's crest runs into the cup instead of ending in a
  blunt stub beside it.
- **Walls at the nose and tail.** The inside of the shell now follows the true offset of the plate outline instead
  of "outside width minus wall". The Droplet shell code let the wall thin below 0.9 mm in places at the tips;
  Stingray's does not.
- **A higher ceiling ahead of the deck** (32.7 mm instead of 30.7): there is no deck over the camera, and at 45 deg
  of tilt the camera reaches 30.7 mm.
- **The receiver tube collar moved out by 1.4 mm.** The tail facet is oblique to the tube, so the collar now rests
  on it at its high side.

![From below: four legs on teal boots](exports/renders/belly.png)

## Why 290 mm, and why the arms taper

`uv run stingray analyse` prints two small studies (also saved to `exports/analysis/`).

**Wheelbase.** 290 mm is the smallest round size at which every prop disc clears the body shell's widest outline
and the tips keep the 25 mm minimum gap between them:

```
wheelbase  tip gap  body clearance (footprint, all heights)
------------------------------------------------------------
    280.0     20.2       -2.4
    285.0     23.7       -0.1
    290.0     27.3        2.2
    300.0     34.3        6.9
    310.0     41.4       11.6
```

**Arms.** Each 5 mm arm is treated as a cantilever from the body to the motor (Euler-Bernoulli beam, woven carbon,
E = 60 GPa, 600 MPa strength, 60 g of motor and prop at the tip). Its width follows the bending moment from 24 mm
at the body down to 14 mm: the same upward strength as a full 24 mm arm for two thirds of the carbon.

```
arm, body to motor                       g   k up  k side   F up  F side  f1 Hz
-------------------------------------------------------------------------------
uniform 12 mm                          9.8   19.4   112.0    286     686     89
uniform 16 mm                         13.0   25.9   265.4    381    1219    102
uniform 24 mm                         19.5   38.9   895.6    571    2743    123
taper 24 -> 14 mm, 4 mm thick         10.5   15.0   273.8    366    1281     78
taper 24 -> 14 mm (Stingray)          13.1   29.2   342.2    571    1602    108
```

Mass in g, stiffness in N/mm, failure load in N, first bending frequency in Hz with a bare motor and prop.

### The arms ring too low

The arm table loads the arm with a bare motor and prop, and gives 108 Hz. With everything that really rides out
there, the same model says **88 Hz**. The target is 250 Hz, so **this frame misses it**. A
7" prop shakes its arm once per turn, in flight at about 110-190 Hz (an estimate, not a measurement). The mode sits just
under that, at 5,302 rpm, so every spool-up crosses it.

`at the tip: motor, prop, nut 66.5 + pad 6.7 + cup, foot, leg 11.6 + screws 3.8 = 88.6 g; sleeves along the arm 12.7 g`

The skin adds that mass and no stiffness. Fixing it takes thicker, wider arms or a brace bolted over their roots:
a new skeleton. The decision for this revision is to leave the skeleton alone and keep the miss on record as an open
defect. `stingray check` ends with it, as `OPEN` and not as a pass, and fails if the arm ever drops below the 88 Hz
written down here. Until it is fixed, keep the boards on their grommets, soft-mount the camera, set the filters from a
log, and do not expect jello-free video. The figure is a beam calculation, not a measurement.

## How it is held together

Every joint is in the model, and `uv run --frozen stingray check` tests each one: the hole, the thread, the screw's
length, its seat, room for its head and a straight path for its driver. A part without screws is shaken 0.6 mm
in six directions and must run into something every time. Every printed piece (32 of them) has to trace
a chain of joints back to the carbon.

| Joint | How it holds |
|---|---|
| Motor foot (`pod_foot`) | clamped between the motor's own four M3 x 10 screws and the carbon, through a 1.5 mm floor, with a washer under each head. The leg is one piece with the foot; the TPU boot snaps over a bead on its spigot. |
| Motor cup (`pod_top`) | two M2 x 6 screws from above, through its lugs into the foot |
| Arm sleeves | two prints of each, A for the front right and rear left arms, B for the other two. Trapped: at the motor end between the cup's lip and the foot's shelf, at the body end inside the shells |
| Belly shell | four M3 x 12 screws from below, through the plate, into nyloc nuts that wait in pockets in the camera cradle and the VTX tray |
| Top shell | trapped under the deck's edge; four M3 x 5 screws pull the deck down onto the stack's posts |
| Stack | four M3 x 28 bolts from below. Each one passes the plate, a thin nut that locks it to the carbon, the ESC, a 1 mm nylon washer, the FC and shims, and ends in a 7 mm hex standoff that clamps the boards on their grommets and carries the deck. [The clamp depends on your boards' height](#the-clamp-depends-on-your-boards) |
| Belly pad | clips over the belly's window and into two slots in the plate. No glue: pull it out by hand |
| Battery mat | contact adhesive on the deck |
| Battery lead | leaves the shell behind the pack through a slot in the deck, lined by a TPU grommet |
| Camera, capacitor and VTX holders | M2 x 8 screws from below, into printed bosses |

### Hardware

The motors, the electronics, the zip tie and the straps are not in this list. Each M2 screw cuts its own
thread in the plastic; the camera's go into threads the maker put there.

| What | Qty | g | Where |
|---|---:|---:|---|
| M2 x 5 pan head screw | 2 | 0.4 | camera |
| M2 x 6 pan head screw | 8 | 1.9 | cup |
| M2 x 8 pan head screw | 10 | 2.8 | camera, vtx, cap |
| M3 x 5 button head screw | 4 | 1.9 | stack |
| M3 x 10 button head screw | 16 | 11.2 | motor |
| M3 x 12 button head screw | 4 | 3.2 | belly |
| M3 x 28 button head screw | 4 | 6.1 | stack |
| M3 nyloc nut | 4 | 2.4 | belly |
| M3 washer, 7 mm | 16 | 2 | motor |
| contact adhesive | - | - | battery_pad |
| M3 thin nut, 2.4 mm (locks each stack bolt to the plate) | 4 | 1.4 | stack |
| M3 nylon washer, 1 mm (between the boards) | 4 | 0.1 | stack |
| M3 shim, 3 x 6 mm, DIN 988, 0.5 mm (on the FC; pick them to your own boards) | 4 | 0.3 | stack |
| M3 x 7 mm aluminium hex standoff, 5 mm across flats | 4 | 1.3 | stack |

That is 35 g in all, standoffs included. M3 x 28 is not in every shop: cut an M3 x 30
down by 2 mm. A longer one meets the deck's screw inside the standoff.

### The clamp depends on your boards

A bolt does not clamp a board at its overall height. It clamps the silicone grommet in the board's hole, which also
soft-mounts it. The standoffs carry the deck, so their height is fixed, and what lies under them has to fill the
space exactly:

| Between the lock nut and the standoff | mm | Where the number comes from |
|---|---:|---|
| the ESC, at its grommets | 8.1 | sellers' packing lists for the SpeedyBee F405 V4 / BLS 55A stack: M3 x 8.1 mm silicone grommets |
| nylon washer | 1.0 | |
| the FC, at its grommets | 8.0 | the same lists: M3 x 8 mm silicone grommets, and 16.1 mm for the two boards together |
| shims, 3 x 6 mm, DIN 988 | 0.5 | they come in 0.1, 0.2, 0.3 and 0.5 mm |
| **together** | **17.6** | the check fails on any gap over 0.02 mm |

**Measure your own boards** and pick shims to reach 17.6 mm. A stack that is already taller than that without shims
does not fit. The thickness of the bare circuit board is not published and does not matter here: the grommet grips it.
How firmly the soft grommets hold is not proven. The two grommet heights are what sellers list; no drawing from
the maker was found, so treat them as medium confidence.

![Under a motor: its four screws clamp the foot and stay in reach](exports/renders/foot.png)

## Getting at things

| Job | What comes off |
|---|---|
| Motor screws | nothing: four open recesses in each foot |
| USB to the flight controller | one TPU plug, on either flank |
| Belly screws | nothing |
| Stack bolts | the belly pad, by hand |
| Deck screws | the battery: they are open through holes in the mat |
| Tighten a motor's screws, or lift the motor | the prop and its four screws. They also hold the foot, so on that arm the foot, the cup and the lower sleeve come loose with them |
| Replace a motor | the same, and the battery, the deck and the top shell: its wires are soldered to the ESC, under the flight controller |
| The camera, its tilt and the boards | the battery, the deck, the top shell |

Two things are not solved. The VTX's SMA pigtail and the receiver's two antennas still pass through the top shell.
It lifts off, but it stays on a tether until the SMA nut is undone and the antennas are pulled out of their tubes.

The deck stays on the battery lead for good: once its XT60 is soldered on, the plug (16.4 x 8.6 mm) does not pass the
deck's slot (12 x 7.4 mm) or the grommet in it. Lay the deck beside the frame on its lead, or unsolder the plug.

## What changed in this revision

| Fault | Before | Now |
|---|---|---|
| Nothing held the lower skin | the belly and the feet with their legs could drop straight off; the README only said to glue in the pad | clamped, screwed or trapped, as in the table above |
| The battery lead had no way out | its slot lay under the mat and the pack | a slot behind the pack, with a clear 10 mm path from the ESC |
| The stack could not be fitted | 5 mm standoffs ran through the boards' 4 mm holes, and the model hid it by drilling the boards to 5.6 mm | M3 bolts through boards modelled with 4 mm holes, clamped from the lock nut to the standoff with no gap, on their grommets; the standoffs are hex, so a spanner holds them |
| The 6S2P 21700 pack does not exist at that size | twelve cells were claimed for a 45 × 80 × 45 mm box that holds four | a 45 × 80 × 45 mm LiPo and a real 6S1P 21700 pack, 66 × 72 × 45 mm, are each checked on the deck against the props and every part. The 21700 pack hangs 12 mm over the deck on each side. No strap is modelled |
| One strap | one 12 mm strap at the middle | two 15 mm straps, near the pack's two ends |
| Routine jobs meant a strip-down | motor screws behind the foot, no USB opening, a glued pad | see [Getting at things](#getting-at-things) |
| The assembly files were wrong | `stingray_frame.step` and `stingray_complete.step` had the deck and the standoffs moved twice, so the deck floated over the frame | every part sits where the model has it, and a test compares them |
| Half of the arm sleeves could not be fitted | one `sleeve_top` and one `sleeve_bottom` were exported, 4 of each; the left front and right rear arms need the mirror image, and there the print cut into the plate | two prints of each, `_a` and `_b`, two of each; the root is cut to fit both of its arms |

The checks changed too:

- **Joints:** no check looked at retention before. There are now 17, and each has a test that breaks a joint on
  purpose: a wrong screw length, a covered driver path, a sleeve without its cup, a pad without its clips.
- **Copies.** Before, the copies of a part were drawn afresh at each arm, so a mirrored one went unnoticed. Now every copy
  is the one printed solid, moved, and an eighth check on each part printed more than once sets it down at all its places
  and wants no overlap. A test puts the right-hand sleeve on all four arms and sees it fail.
- **The stack's clamp** was only checked for overlap, so a gap passed. Now every face from the plate to the deck must touch
  the next one. A test makes a board 0.5 mm lower and sees it fail.
- **Batteries:** each battery is now checked on the assembled aircraft, against the four prop discs and every part. A pack
  that is too long, or low enough to meet the props, fails.
- **The arms' first mode** was only printed by `analyse`. Now `check` ends with it, as an open defect.
- **Overlap checks** now cut the big shells into blocks and add up the blocks near the other part. The volume is
  the same, and a test compares the two.
- **A part swallowed whole.** The geometry kernel sometimes reports a part as wholly inside another that it does not
  touch. Before, one of its corners testing inside was enough to believe that. It is not: a single corner can test wrong,
  and a pin that pokes out at both ends has no corner inside. Now a quarter of the part's surface has to lie inside. A
  test covers all three cases: outside, inside and poking out.
- **Side walls** are measured with the same line cuts at the same limit; touching pieces of one wall now count as
  one wall instead of two thin ones.
- **The thin-wall check** shoots 40,000 rays into each part instead of 1,200, at the same limits. With 1,200 the share of
  thin surface was only good to 0.7 points, so one shell could pass or fail with its triangulation. The top shell has
  2.4 % of its surface under 0.9 mm, against a limit of 6 %.
- **STL and 3MF files** are now written from one mesh, and only if it is sound: every edge shared by two triangles, no
  triangle without area, and a volume within 1 % of the solid's. The skin's meshes had micron cracks where two faces
  meet; they are welded shut first, and a test covers both ways: a crack closes, a real hole does not. Triangles without
  area are turned away, and the mesh is twice as fine as before: at 0.02 mm some sleeves were 1.9 % off in volume.
  The two assembly STLs are for looking at, not for printing: touching parts share faces there.
- **The top shell's volume**, and so its mass, came out 1.6 % too big: the geometry kernel integrates along whole
  edges, and those ran up the cavity's wall and over its ceiling in one go. The faces are now split at one height. The
  shape is the same.

These print limits moved, because the parts grew features. All the others are as they were:

| Part | Bridges, mm² | Overhang, mm² | Why |
|---|---:|---:|---|
| `belly_pad` | 0 -> 90 | 0 | the undersides of its clips: steps of 0.5 and 1.25 mm |
| `camera_cradle` | 3 -> 38 | 5 | the roofs of its two nut pockets |
| `lead_grommet` | 40 | 0 | new part: the lip under the deck |
| `leg_boot` | 0 | 0 -> 8 | the groove that snaps over the spigot |
| `pod_foot` | 1000 -> 75 | 20 | it now prints on its clamped face; the ring over the screw heads is gone |
| `rx_tube` | 30 -> 40 | 40 | the bead that stops it falling out |
| `shell_belly` | 0 -> 95 | 20 | the seats of its four screws |
| `shell_top` | 2000 | 230 -> 240 | the edges of the two USB windows |
| `usb_plug` | 12 | 0 | new part: the beads behind the wall |
| `vtx_tray` | 120 -> 135 | 10 | the same strap slots, and the roofs of two nut pockets |

## What the checks say (latest run)

`uv run stingray check` passes everything below, and leaves the arms' first mode open:

- **Skeleton 42/42.** Every part is one valid solid; every bolt has a walled hole; the props clear each other
  (27.3 mm between tips) and the skeleton stays 2.5 mm outside every prop disc; the lollipop is outside all four
  discs; the FC, ESC, receiver, VTX, camera (20-45 deg), both batteries, the battery lead and the capacitor all fit;
  the narrowest carbon web is 2.50 mm (limit 2.0); the skeleton weighs under 140 g.
- **Joints 17/17.** 64 screw positions, 19 trapped parts, 32 printed pieces traced back to the carbon, no bolt
  hole left over, the battery lead's way out and a USB plug's way in.
- **Printed parts 18/18, each 7/7, or 8/8 if printed more than once.** One valid solid; does not cut into the carbon; clear of the electronics, the
  motors and the prop discs; lies on a flat face; fits a 180 mm bed; prints without support within its declared
  limits; no more than its allowed share of walls under 0.9 mm.
- **No two printed parts intersect.**
- **Skin 5/5:**
  - the plate's edge is covered at **1180/1184** sample points (at the front of each front arm's root the seam opens to about 1.2 mm: one sleeve has to suit two arms);
  - side walls, measured by exact cuts: top shell **1.21 mm**, belly **1.20 mm**. The 1.21 is one
    cut through the slanted rim of a USB window; the other cuts through the top shell give 1.51 mm or more. Cuts
    that land on a sleeve opening are left out, since there they measure the opening's oblique edge;
  - it stands level on its four boots;
  - nothing but the legs comes within 20 mm of the ground;
  - the centre of the stack lies inside the four legs.
- **Tests: 43 passed** (`xvfb-run -a uv run pytest -q`). Lint: `ruff check` and `ruff format --check` are clean.

## Print limits, declared honestly

A printed part passes "prints without support" only if its bridged and overhanging areas stay inside the budget
it declares. Here is every budget, and what spends it:

| Part | Bridges, mm2 | Overhang, mm2 | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 240 | flat ceiling terraces; the edges of the camera window, the USB windows, the grille and the SMA boss |
| `shell_belly` | 95 | 20 | the seats of its four screws |
| `sleeve_top_a`, `sleeve_top_b` | 1100 | 40 | the flat ceiling under the crest, spans up to 10 mm |
| `sleeve_bottom_a`, `sleeve_bottom_b` | 1800 | 40 | the flat ceiling over the arm, 15-25 mm from wall to wall |
| `pod_top` | 160 | 20 | a 1.1 mm shelf over the motor pad's edge; the wire channel's ceiling |
| `pod_foot` | 75 | 20 | the shelf under the bottom sleeve's end |
| `leg_boot` | 0 | 8 | the groove that snaps over the spigot's bead |
| `vtx_tray` | 135 | 10 | the strap's slots, the roofs of two nut pockets |
| `cap_cradle` | 50 | 60 | the zip-tie tunnel |
| `rx_tube` | 40 | 40 | the collar and the bead inside the shell (it prints tip down) |
| `camera_cradle` | 38 | 5 | the roofs of two nut pockets |
| `belly_pad` | 90 | 0 | the undersides of its clips |
| `lead_grommet` | 40 | 0 | the lip under the deck |
| `usb_plug` | 12 | 0 | the beads behind the wall |

- **Changed from Droplet:** the `sleeve_bottom` budget went from 1150 to 1800 mm2. Droplet's bottom sleeve has the
  same 1735 mm2; its budget was a leftover from the 5" frames. It is a genuine bridge across the arm, not a way of
  sneaking past the check.
- **Skeleton mass limit raised from 105 g to 140 g.** 105 g was a 5" number; the Droplet 7" plate alone weighs
  119 g. Stingray's skeleton, as the check measures it, is **128.0 g of carbon + 1.1 g of standoffs**.

## Mass

From `exports/manifest.json`:

| | g |
|---|---:|
| Carbon (plate 119.6 + deck 8.4) | 128.0 |
| Screws, nuts, washers and standoffs | 35 |
| Skin and TPU, if printed solid | up to 151.7 |

That is up to 129.4 g of PETG/ASA and up to 22.6 g of TPU (including the two camera shims, which are not in the
assembly). The heaviest TPU part is the belly pad at 11.6 g; print it at 20-30 % infill. With 20-40 % infill the
real skin comes out lighter.

## The printed parts

| Part | Material | Qty | On the bed |
|---|---|---:|---|
| `shell_top` | PETG/ASA, white | 1 | standing on its rim |
| `shell_belly` | PETG/ASA, white | 1 | sole down |
| `sleeve_top_a`, `sleeve_top_b`, `sleeve_bottom_a`, `sleeve_bottom_b` | PETG/ASA, white | 2 + 2 + 2 + 2 | on the rim |
| `pod_top` (motor cup) | PETG/ASA, **teal** | 4 | on the rim |
| `pod_foot` (with its leg) | **PETG-CF or PA-CF**: the motor's screws clamp it | 4 | on its clamped face, leg up |
| `leg_boot` | TPU 95A, **teal** | 4 | sole down |
| `camera_cradle`, `vtx_tray`, `cap_cradle` | PETG | 1 + 1 + 1 | flat |
| `camera_shim` | TPU 95A | 2 | only for a 19 mm camera |
| `belly_pad`, `battery_pad` | TPU 95A, grey | 1 + 1 | flat |
| `rx_tube` | TPU 95A, **teal** | 2 | tip down |
| `lead_grommet` | TPU 95A | 1 | flat |
| `usb_plug` | TPU 95A | 2 | outside down |

![A motor cup and its landing leg](exports/renders/pod.png)

## Printing and cutting notes

- **Carbon.** Cut `exports/cnc/plate_5mm_x1.dxf` from 5 mm woven carbon and `deck_2mm_x1.dxf` from 2 mm, one of
  each. The DXFs are in millimetres; M3 holes are drawn at 3.2 mm, M2 holes at 2.2 mm. The narrowest web is 2.5 mm.
- **Print files are already oriented.** Every STL, 3MF and STEP under `exports/print/` lies the way it should
  print: no rotating, no supports.
- **Nozzle and bed.** Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle. Every part
  fits a 180 mm bed; the longest, the belly shell, is 148 mm.
- **Shells** have 1.3 mm walls and keep 0.3 mm clear of the carbon all round.
- **Legs**: print `pod_foot` with 4 or more perimeters; the leg is the part that takes the landings.
- **TPU** (95A) for the boots, the pads, the camera shims and the receiver tubes. The belly pad is fine at 20-30 %
  infill.

## Assembly

1. **The holders.** Drop an M3 nyloc nut into each of the two pockets in the camera cradle and in the VTX tray. Screw
   both, and the capacitor cradle, to the plate from below with M2×8.
2. **The stack.** Solder the battery lead to the ESC first, with **no XT60 on it yet**. Push the four M3×28 bolts up through
   the plate and lock each one with its thin nut. Press the silicone grommets into both boards. Then the ESC, a
   1 mm nylon washer on each bolt, the FC, and shims until the pile on each nut is 17.6 mm high (with the boards
   modelled here: 0.5 mm of shims). Screw the four 7 mm hex standoffs on with a drop of medium threadlocker until their
   tops are 27.0 mm above the plate: there the deck sits. Lead the battery lead up behind the boards.
3. The capacitor into its cradle, zip tie. The VTX into its tray, strap. The camera into its cradle; the side
   screws go in now (a 19 mm camera with the shims).
4. **The motors.** Lay the lower sleeve (A on the front right and rear left arms, B on the
   other two) and the foot with its leg under the arm, the motor on top, and run four M3×10 screws with
   washers up through the foot and the plate. Check that they do not touch the windings: they reach about 3 mm
   into the motor. Put each motor's wires along its arm.
5. Push the boots onto the legs' spigots until they snap over the bead.
6. **The belly:** four M3×12 screws from below, into the waiting nuts. Clip the belly pad in.
7. The USB plugs into their windows. The SMA pigtail through the boss in the tail, nut on the outside. The receiver's
   antennas into the tubes, the tubes into the tail.
8. **From above:** the top sleeves over the wires (A and B as below), then the cups: two M2×6 each, into the foot. The top shell.
   Push the grommet into the deck's tail slot, pull the battery lead's two wires through it, and screw the deck to the
   standoffs with four M3×5. **Solder the XT60 on last**: it does not pass the slot.
9. Glue the mat to the deck, its holes over the deck's screws. The pack on top, a strap at each end, the XT60
    behind it.
10. After the first two or three packs, tighten the motor screws again: they clamp a printed floor, and plastic
    settles.

You also need a 2.5 mm zip tie for the capacitor, a 10 mm strap for the VTX, and two 15 mm straps for the battery.
The screws are [listed above](#hardware).

> [!CAUTION]
> Props off on the bench, always. Treat LiPo and Li-ion packs with respect: balance-charge them, store them at
> storage voltage, retire puffy ones. A 7" long-range quad is a serious aircraft, so know your local rules before
> it leaves the ground.

## Rebuild it

Everything is generated from `src/stingray/`. From this directory:

```bash
uv sync
uv run stingray check        # skeleton, joints, every printed part, the skin (slow: about 15 min)
uv run stingray analyse      # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run stingray export   # DXF, STEP, STL, 3MF, manifest, .FCStd
xvfb-run -a uv run stingray render                              # every picture and GALLERY.md
xvfb-run -a uv run pytest -q
uv run stingray all          # check, then analyse, export and render (stops if a check fails)
```

The `.FCStd` is built by FreeCAD itself: `export` runs the AppRun named in `FREECAD_APPRUN` under `xvfb-run`.
Without it, everything else is still exported and the manifest records the FreeCAD step as skipped. Renders use
VTK off screen, hence `xvfb-run`.

## What is in `exports/`

```
exports/
  cnc/          plate_5mm_x1 and deck_2mm_x1 as DXF (to cut), STEP and STL
  print/
    stl/        every printed part, in print orientation
    3mf/        the same, as 3MF
    step/       the same, as STEP, for your own edits
  assembly/     stingray_frame.step/.stl (carbon), stingray_complete.step/.stl (carbon + skin),
                Stingray-7inch.FCStd (frame, printed parts and the electronics envelopes, grouped and coloured)
  analysis/     studies.json and studies.txt: the wheelbase and arm studies
  renders/      every picture; parts/ shows each printed part on the bed, installed/ shows it in place
  GALLERY.md    every render with a caption
  manifest.json masses, sizes, materials and hardware of every part, key heights, the FreeCAD build result
```

The full picture set is in the [gallery](exports/GALLERY.md).

## Open questions

- **F407**: does not exist; the frame is sized for an F405 V4 / BLS 55A stack.
- **Rush Tank Max Solo**: the size is from a seller listing. Test-fit before printing the tray.
- **Legs**: carbon-filled PETG or PA, 6.6-8.8 mm in diameter. They will take a hard landing; a heavy side impact can break one. There
  is no impact calculation.
- **No battery strap is modelled.** The checks cover the pack's box, not what holds it down. The 21700 pack hangs 12 mm over the deck on each side.
- **The joints are checked as geometry, not as strength.** Nothing here has been printed, pulled or flown. Least
  certain are the belly pad's TPU clips, the thread the M2 screws cut in plastic, and how the feet's floors hold the
  motor screws' preload when hot.
- **The arms' first mode** is an open defect, 88 Hz against a 250 Hz target: see [above](#the-arms-ring-too-low).
- **Boot fit**: 0.1 mm clearance on the radius and a 0.45 mm bead, in TPU. It may want a drop of glue.
- **Bridges** are computed from the geometry and have not yet been proven on a printer.
- **VTX heat** inside a closed body has not been modelled. Do not run full power on the ground.
- **Arms** are a static beam calculation (Euler-Bernoulli), not a physical test.

## The family

Stingray belongs to the Shell Line: carbon skeletons fully clad in printed shells. [Pebble 5"](../pebble/) started
it, [Pearl 5"](../pearl/) fitted it to real hardware, [Droplet 7"](../droplet/) scaled it to seven inches, and
Stingray re-skins Droplet's skeleton with facets. [Swift 7"](../swift/) is its low, graphite sibling.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Copyright w0rxbend.
