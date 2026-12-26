# Swift 7"

**A 7-inch long-range quad in a camera-drone suit: faceted graphite, orange sleeves, a light bar across
the nose, and not one millimetre of carbon edge on show.**

![Swift 7", assembled, from the front](exports/renders/hero.png)

Inside, it is the carbon skeleton of [Droplet 7"](../droplet/), a little wider. Outside, it is a graphite
faceted skin with a flat top, orange arm sleeves, a light bar under the camera window and four short TPU
landing legs. The checks pass, with one defect open (below): skeleton **44/44**, joints
**17/17**, printed parts **19/19** (**7/7** each, **8/8** for the ones printed more than once), no clashes between printed parts, skin **3/3**. Tests:
**44 passed**.

Swift is named after the bird: fast, low, sharp-winged. It is the heaviest frame in the frameworx
collection to build (that skin is a lot of lofted geometry), and the most thoroughly argued with.

> [!WARNING]
> **Open defect: the arms ring too low.** Their first bending mode is **87 Hz** by calculation, and the target is
> 250 Hz. This revision accepts the miss and does not fix it. `swift check` prints it as `OPEN`, apart from the checks
> that pass: see [the arms ring too low](#the-arms-ring-too-low).

## At a glance

| | |
|---|---|
| Class | 7" long range, camera-drone styling, part of the Shell Line |
| Wheelbase | 290 mm (the smallest round size whose props clear the body) |
| Props | 7" (177.8 mm), 27.3 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3, sized for SpeedyBee F405 V4 + BLS 55A class |
| Skeleton | one 5 mm carbon plate (body, four tapered arms, motor pads) + a 2 mm carbon deck on four standoffs, screwed to the ends of the stack's bolts |
| Arms | fully stressed taper, 24 mm at the body to 14 mm at the motor |
| Carbon mass | 128.5 g carbon (plate 120.3 + deck 8.2) |
| Hardware | 40.1 g of screws, nuts, washers and standoffs, [listed below](#hardware) |
| Printed skin | 19 part designs, 35 pieces (33 in the assembly), ≤ 155.9 g if printed solid |
| Video | analog VTX inside (Rush Tank Max Solo class), **one** SMA pigtail, **one** lollipop antenna |
| Camera | analog 19-22 mm inside the nose, 20-45° tilt |
| Battery | on the deck, two straps: a 6S LiPo up to 45 × 80 × 45 mm, or a 6S1P 21700 Li-ion pack (3 × 2 cells, 66 × 72 × 45 mm) |
| Stance | four TPU landing legs; the belly rides 12 mm above the ground |
| Arm first mode | **87 Hz, target 250 Hz: missed**; a prop shakes it once per turn at 5,232 rpm |
| Checks | skeleton 44/44, joints 17/17, printed parts 19/19 (7/7 each, 8/8 for the ones printed more than once), no clashes, skin 3/3, 44 tests passed; **1 open defect**: the arms' first mode |

## What it is

- Wheelbase **290 mm**, props **7"**, motors **2806.5** (slots for 16 × 16 and 19 × 19).
- Skeleton: a **5 mm** plate (body, arms, motor pads) plus a **2 mm** deck. The deck stands on four short
  standoffs at the ends of the stack's own bolts.
- The skin is printed. The parting line is the plate's mid-plane. The carbon's edge is hidden all round.
- The analog VTX lives inside. **One** SMA pigtail. **One** lollipop antenna.
- An analog **19-22 mm** camera sits inside the nose.
- A **light bar** across the nose: a clear PETG light pipe with a short LED strip behind it.
- It stands **on four landing legs**. The belly is 12 mm off the ground.

## The idea behind the style

The look is a modern consumer camera drone: a wide, low body, crisp facets, a dark colour, one bright
accent, a light bar up front. No particular product or brand was copied, only the general character.

- **Faceted, not round.** The cross-section runs: a straight skirt over the plate's edge, then a side facet
  drafted in at 8°, then a bevel, then a flat top (72 % of the half width).
- **A flat top, not "a dome with the deck chopped through it".** Droplet's crest reached 42.5 mm and was
  cut off at 34 mm. Swift's crest is 34.8 mm, barely above the deck. So the top is wide and flat and the
  shoulders are crisp.
- **Wider.** The plate's body is 58 mm at its widest (Droplet's is 54). The body reads low and wide. The
  height is unchanged: the top is flush with the deck (34 mm).
- **Colour:** a graphite skin, **orange top sleeves**, near-black TPU (legs, pads) and a clear light pipe.
- **The light bar** is 24 × 3.2 mm under the camera window. The window got shorter (half height 14.5 mm
  instead of 17) to leave a web under it for the bar.

![The whole skin, without the electronics](exports/renders/skin.png)

![The light bar under the camera window](exports/renders/light_bar.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton and every printed part.

| What | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 × 40 × 8; 8.0 at the bolt holes | SpeedyBee F405 V4: 41.6 × 39.4 × 7.8, 30.5 | high |
| 4-in-1 ESC | 46 × 44.5 × 8.5; 8.1 at the bolt holes | SpeedyBee BLS 55A: 45.6 × 44 × 8.1 | high |
| Rush Tank Max Solo | 25 × 41 × 12 | seller listing only: ~40 × 24 × 10.5; plus its fan | **medium** |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera | high |
| ELRS receiver | 18 × 13 × 4 + 2 antenna tubes | typical | medium |
| Capacitor | Ø13 × 27 | 1000 µF 35 V / 680 µF 50 V, Ø12.5 × 25 | high |
| VTX antenna | stem 30, head Ø26 × 12 | a typical lollipop | medium |
| LED strip | 24 × 5 × 2.2 | WS2812-2020, 4 LEDs, 5 mm wide, on tape | medium |
| LiPo battery | 45 × 80 × 45 | the largest 6S LiPo the deck is checked with | medium |
| Li-ion battery | 66 × 72 × 45 | 6S1P: 3 × 2 cells of 21.7 × 70 mm, plus their wrap | medium |
| Battery lead | two Ø4.5 wires, XT60 pair 16.4 × 8.6 × 34 | 12 AWG silicone wire | medium |

**"SpeedyBee F407" does not exist** (I could not find any such model). The frame is sized for an
F405 V4 / BLS 55A class stack instead.

**Rush Tank Max Solo:** I found no manufacturer drawing; the size comes from a seller. It lies in a printed
tray on four M2 screws and is held by a strap. **Test-fit your own VTX before you print the tray.**

**LED strip:** in the model it is only a bounding box. A strip wider than 5 mm will not fit: its top edge
already sits 0.3 mm below where the bottom of the camera sweeps past at 20°.

## Design decisions and why

- **It stands on four TPU landing legs.** Each leg is a hollow 12 mm cone under a motor's foot, held by four
  M2×8 screws with washers, from below, into the foot. All four stand in one plane (Z = −16.4). The belly is
  12.0 mm higher, the light bar 22.2 mm and the bottom of the camera window 29.3 mm.
- **The leg prints flange-down.** The cone narrows 23° going up, so no supports and no bridges.
- **The light pipe is its own part, in clear PETG.** A flat-backed block that fills the nose up to its wall, plus
  a tongue through the slot, flush with the outside surface. The block's front follows the wall, so there is a face
  to glue. It prints on its flat back: no bridges, no overhangs.
- **The top sleeves are orange.** They are the most visible surface from above; changing the accent is a
  spool swap, nothing more.
- **The arm is a fully stressed taper.** The width follows the bending moment from 24 mm at the clamp
  down to 14 mm: as strong upward as a full-width 24 mm arm (571 N either way) at two thirds of its mass
  (see the study below).
- **Everything hangs off one parting line.** Every shell sits on the plate's mid-plane (Z = 2.5): the upper
  ones from above, the lower ones from below, each printed standing on that rim.
- **The inner wall never leans in faster than 45°** and ends in flat ceilings the printer bridges, stepped
  in terraces 2 mm apart. No sloped ceiling sits between a bridge and a 45° wall.

### Why 290 mm: the wheelbase study

The props need a tip gap of at least 25 mm, and every prop disc (plus its 2.5 mm margin) must stay clear of
the top shell's widest outline at all heights. 290 is the smallest round size that does both
(from `exports/analysis/studies.txt`):

| Wheelbase, mm | Tip gap, mm | Body clearance, mm |
|---:|---:|---:|
| 280 | 20.2 | −2.4 |
| 285 | 23.7 | −0.1 |
| **290** | **27.3** | **2.2** |
| 300 | 34.3 | 6.9 |
| 310 | 41.4 | 11.6 |

### The arm study

A 5 mm arm as a cantilever from the body to the motor (Euler-Bernoulli, woven carbon, E 60 GPa, 600 MPa,
60 g motor and prop at the tip). k is the tip stiffness, F the tip load at which the arm reaches its
strength, f1 the first bending frequency:

| Arm, body to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 12 mm | 9.8 | 19.4 | 112.0 | 286 | 686 | 89 |
| uniform 16 mm | 13.0 | 25.9 | 265.4 | 381 | 1219 | 102 |
| uniform 24 mm | 19.5 | 38.9 | 895.6 | 571 | 2743 | 123 |
| taper 24 -> 14 mm, 4 mm thick | 10.5 | 15.0 | 273.8 | 366 | 1281 | 78 |
| **taper 24 -> 14 mm (Swift)** | **13.1** | **29.2** | **342.2** | **571** | **1602** | **108** |

### The arms ring too low

The arm table loads the arm with a bare motor and prop, and gives 108 Hz. With everything that really rides out
there, the same model says **87 Hz**. The target is 250 Hz, so **this frame misses it**. A
7" prop shakes its arm once per turn, in flight at about 110-190 Hz (an estimate, not a measurement). The mode sits just
under that, at 5,232 rpm, so every spool-up crosses it.

`at the tip: motor, prop, nut 66.5 + pad 6.7 + cup, foot, leg 12.9 + screws 5.1 = 91.2 g; sleeves along the arm 12.6 g`

The skin adds that mass and no stiffness. Fixing it takes thicker, wider arms or a brace bolted over their roots:
a new skeleton. The decision for this revision is to leave the skeleton alone and keep the miss on record as an open
defect. `swift check` ends with it, as `OPEN` and not as a pass, and fails if the arm ever drops below the 87 Hz
written down here. Until it is fixed, keep the boards on their grommets, soft-mount the camera, set the filters from a
log, and do not expect jello-free video. The figure is a beam calculation, not a measurement.

## How it is held together

Every joint is in the model, and `uv run --frozen swift check` tests each one: the hole, the thread, the screw's
length, its seat, room for its head and a straight path for its driver. A part without screws is shaken 0.6 mm
in six directions and must run into something every time. Every printed piece (33 of them) has to trace
a chain of joints back to the carbon.

| Joint | How it holds |
|---|---|
| Motor foot (`pod_foot`) | clamped between the motor's own four M3 x 10 screws and the carbon, through a 1.5 mm floor, with a washer under each head. The landing leg hangs from the foot on four M2 x 8 screws with washers. |
| Motor cup (`pod_top`) | two M2 x 6 screws from above, through its lugs into the foot |
| Arm sleeves | two prints of each, A for the front right and rear left arms, B for the other two. Trapped: at the motor end between the cup's lip and the foot's shelf, at the body end inside the shells |
| Belly shell | four M3 x 12 screws from below, through the plate, into nyloc nuts that wait in pockets in the camera cradle and the VTX tray |
| Top shell | trapped under the deck's edge; four M3 x 5 screws pull the deck down onto the stack's posts |
| Stack | four M3 x 28 bolts from below. Each one passes the plate, a thin nut that locks it to the carbon, the ESC, a 1 mm nylon washer, the FC and shims, and ends in a 7 mm hex standoff that clamps the boards on their grommets and carries the deck. [The clamp depends on your boards' height](#the-clamp-depends-on-your-boards) |
| Belly pad | clips over the belly's window and into two slots in the plate. No glue: pull it out by hand |
| Battery mat | contact adhesive on the deck |
| Battery lead | leaves the shell behind the pack through a slot in the deck, lined by a TPU grommet |
| Light pipe | glued behind the nose's wall with clear CA or epoxy |
| Camera, capacitor and VTX holders | M2 x 8 screws from below, into printed bosses |

### Hardware

The motors, the electronics, the zip tie and the straps are not in this list. Each M2 screw cuts its own
thread in the plastic; the camera's go into threads the maker put there.

| What | Qty | g | Where |
|---|---:|---:|---|
| M2 x 5 pan head screw | 2 | 0.4 | camera |
| M2 x 6 pan head screw | 8 | 1.9 | cup |
| M2 x 8 pan head screw | 26 | 7.3 | leg, camera, vtx, cap |
| M3 x 5 button head screw | 4 | 1.9 | stack |
| M3 x 10 button head screw | 16 | 11.2 | motor |
| M3 x 12 button head screw | 4 | 3.2 | belly |
| M3 x 28 button head screw | 4 | 6.1 | stack |
| M3 nyloc nut | 4 | 2.4 | belly |
| M2 washer, 5 mm | 16 | 0.6 | leg |
| M3 washer, 7 mm | 16 | 2 | motor |
| clear CA or epoxy | - | - | light_pipe |
| contact adhesive | - | - | battery_pad |
| M3 thin nut, 2.4 mm (locks each stack bolt to the plate) | 4 | 1.4 | stack |
| M3 nylon washer, 1 mm (between the boards) | 4 | 0.1 | stack |
| M3 shim, 3 x 6 mm, DIN 988, 0.5 mm (on the FC; pick them to your own boards) | 4 | 0.3 | stack |
| M3 x 7 mm aluminium hex standoff, 5 mm across flats | 4 | 1.3 | stack |

That is 40.1 g in all, standoffs included. M3 x 28 is not in every shop: cut an M3 x 30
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
| shims, 3 × 6 mm, DIN 988 | 0.5 | they come in 0.1, 0.2, 0.3 and 0.5 mm |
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
| A landing leg | its four screws |
| The camera, its tilt and the boards | the battery, the deck, the top shell |

Two things are not solved. The VTX's SMA pigtail and the receiver's two antennas still pass through the top shell.
It lifts off, but it stays on a tether until the SMA nut is undone and the antennas are pulled out of their tubes.

The deck stays on the battery lead for good: once its XT60 is soldered on, the plug (16.4 × 8.6 mm) does not pass the
deck's slot (12 × 7.4 mm) or the grommet in it. Lay the deck beside the frame on its lead, or unsolder the plug.

## What changed in this revision

| Fault | Before | Now |
|---|---|---|
| Nothing held the lower skin | the belly, the feet and the legs could drop straight off; the README only said to glue in the pad | clamped, screwed or trapped, as in the table above |
| The battery lead had no way out | its slot lay under the mat and the pack | a slot behind the pack, with a clear 10 mm path from the ESC |
| The stack could not be fitted | 5 mm standoffs ran through the boards' 4 mm holes, and the model hid it by drilling the boards to 5.6 mm | M3 bolts through boards modelled with 4 mm holes, clamped from the lock nut to the standoff with no gap, on their grommets; the standoffs are hex, so a spanner holds them |
| The 6S2P 21700 pack does not exist at that size | twelve cells were claimed for a 45 × 80 × 45 mm box that holds four | a 45 × 80 × 45 mm LiPo and a real 6S1P 21700 pack, 66 × 72 × 45 mm, are each checked on the deck against the props and every part. The 21700 pack hangs 12 mm over the deck on each side. No strap is modelled |
| One strap | one 12 mm strap at the middle | two 15 mm straps, near the pack's two ends |
| Routine jobs meant a strip-down | motor screws behind the foot, no USB opening, a glued pad | see [Getting at things](#getting-at-things) |
| The assembly files were wrong | `swift_frame.step` and `swift_complete.step` had the deck and the standoffs moved twice, so the deck floated over the frame | every part sits where the model has it, and a test compares them |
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
  1.6 % of its surface under 0.9 mm, against a limit of 6 %.
- **STL and 3MF files** are now written from one mesh, and only if it is sound: every edge shared by two triangles, no
  triangle without area, and a volume within 1 % of the solid's. The skin's meshes had micron cracks where two faces
  meet; they are welded shut first, and a test covers both ways: a crack closes, a real hole does not. Triangles without
  area are turned away, and the mesh is twice as fine as before: at 0.02 mm some sleeves were 1.8 % off in volume.
  The two assembly STLs are for looking at, not for printing: touching parts share faces there.
- **The STEP files** wrote the top shell's whole outer surface out again for each of its 60 patches, and that surface
  carried over a thousand knots along every section. Now each patch has only its own piece, and the loft drops every
  knot it can lose without moving the surface by more than 0.002 mm; tests hold both, and the size of the file.

These print limits moved, because the parts grew features. All the others are as they were:

| Part | Bridges, mm² | Overhang, mm² | Why |
|---|---:|---:|---|
| `belly_pad` | 0 -> 90 | 0 | the undersides of its clips: steps of 0.5 and 1.25 mm |
| `camera_cradle` | 3 -> 38 | 5 | the roofs of its two nut pockets |
| `lead_grommet` | 40 | 0 | new part: the lip under the deck |
| `leg` | 12 -> 0 | 0 | its flange is now drilled through, so the blind holes are gone |
| `pod_foot` | 0 -> 190 | 20 | the floor the motor's screws clamp and the shelf under the sleeve |
| `rx_tube` | 30 -> 40 | 40 | the bead that stops it falling out |
| `shell_belly` | 0 -> 95 | 20 | the seats of its four screws |
| `shell_top` | 2000 | 230 -> 240 | the edges of the two USB windows |
| `usb_plug` | 12 | 0 | new part: the beads behind the wall |
| `vtx_tray` | 120 -> 135 | 10 | the same strap slots, and the roofs of two nut pockets |

## What the checks found and fixed earlier

The first full run found three failures, and a few more things got fixed along the way:

- **Landing leg:** 2.5 % of its surface had walls thinner than 0.9 mm (limit 2 %). The culprits were the
  cone's sharp edges and 0.5 mm floors under the screw holes. The flange went from 4 to 5 mm (1.5 mm floors)
  and both sharp edges got a 1 mm vertical land. Now 0 %.
- **Belly shell:** the carbon "room" (the plate plus 0.3 mm) bit a 0.1 mm ledge out of the inner chamfer
  all along the plate's edge. That made 6 mm² of bridge (limit 0) and sliver faces that kept the 3MF file
  from building at all. The inner chamfer now starts 0.1 mm below the room's floor. Bridges: 0.
- **RX tubes:** the collar cut into the tail's oblique facet (3.6 mm³). The collar moved out by 1.4 mm, the
  same fix as on [Stingray 7"](../stingray/).
- **The wall at the nose and the tail.** In Droplet's engine the shell's tips thinned to a ~0.6 mm wall in
  places, and the plate's edge was not covered there. The inner surface now follows the true offset of the
  plate's outline (as on Stingray). The edge is covered at 1168/1176 points instead of 1158/1176.
- **The VTX moved 0.5 mm forward** (Y = −45.5). The low faceted tail, walled to its true thickness, came
  closer to the VTX's top back corners than it should. The tray moves with the VTX; the plate's holes stay
  the same.
- **The light pipe's 3MF:** OCCT's mesh at 0.02 mm tolerance had a broken triangle. The export now tries several
  meshes, from 0.005 to 0.02 mm, and takes the first sound one. Same geometry.

![From below: the belly and the four landing legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen swift check`: everything passes, and the arms' first mode stays open:

- **Skeleton 44/44:** every part is one valid solid; every bolt has its hole; the props clear each other
  (27.3 mm between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every
  disc; the FC, ESC, receiver, VTX, the camera's 20-45° sweep, both batteries, the battery lead, the capacitor and
  the LED strip all fit; the narrowest carbon web is 2.48 mm on the plate (limit 2.0) and 2.80 mm on the
  deck; mass 128.5 g carbon + 1.1 g standoffs (limit 140 g).
- **Joints 17/17:** 80 screw positions, 15 trapped parts, 33 printed pieces traced back to the carbon, no bolt
  hole left over, the battery lead's way out and a USB plug's way in.
- **Printed parts 19/19**, each **7/7**, or **8/8** if printed more than once: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 180 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Skin 3/3:**
  - the plate's edge is covered at **1168/1176** points (limit 97 %) (at the front of each front arm's root the seam opens to about 1.1 mm: one sleeve has to suit two arms);
  - the side walls, by exact line cuts: top shell **1.35 mm**, belly **1.26 mm** (limit 1.15);
  - it stands on its 4 legs (all at −16.4 mm), and everything else is at least 10 mm higher.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **44 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

The full check takes about 25 minutes on a shared four-core machine, and the test suite about as long. The skin is slow
on purpose: every shell is lofted, cut and boolean-checked against everything it covers.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +3 mm² over the number
in the table.

| Part | Bridges, mm² | Overhang, mm² | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 240 | the ceiling's flat terraces; the edges of the camera window, the USB windows, the grille and the SMA boss |
| `shell_belly` | 95 | 20 | the seats of its four screws |
| `sleeve_top_a`, `sleeve_top_b` | 1600 | 40 | the wire channel's ceiling, a 14.6-24.6 mm span |
| `sleeve_bottom_a`, `sleeve_bottom_b` | 1780 | 40 | the face under the arm, the same span |
| `pod_top` | 155 | 20 | the 1.1 mm ring over the motor pad, the end of the wire channel |
| `pod_foot` | 190 | 20 | the floor the motor's screws clamp, the shelf under the sleeve |
| `leg` | 0 | 0 | — |
| `light_pipe` | 0 | 0 | — |
| `vtx_tray` | 135 | 10 | the strap's slots, the roofs of two nut pockets |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel |
| `rx_tube` | 40 | 40 | the collar and the bead inside the shell (it prints tip-down) |
| `camera_cradle` | 38 | 5 | the roofs of two nut pockets |
| `belly_pad` | 90 | 0 | the undersides of its clips |
| `lead_grommet` | 40 | 0 | the lip under the deck |
| `usb_plug` | 12 | 0 | the beads behind the wall |
| `camera_shim`, `battery_pad` | 0 | 0 | — |

Thin-wall share: `shell_top` and `shell_belly` may have up to 6 % (the ray test reads the cut edges of
holes as thin; the true walls are measured separately, see above), everything else up to 2 %.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (plate 120.3 + deck 8.2) | 128.5 |
| Screws, nuts, washers and standoffs | 40.1 |
| Skin and TPU, if printed solid | ≤ 155.9 |

Of that, PETG/ASA is ≤ 118.8 g (including the 1.5 g light pipe) and TPU ≤ 37.1 g (including the two camera
shims, which are not in the assembly). The heaviest TPU parts are the belly pad at 12.2 g and the four legs at
4.0 g each. At a real 20-40 % infill the printed mass will be lower.

## Parts

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG/ASA, graphite | 1 | standing on its rim |
| `shell_belly` | PETG/ASA, graphite | 1 | sole-down |
| `sleeve_top_a`, `sleeve_top_b` | PETG/ASA, **orange** | 2 + 2 | on its rim |
| `sleeve_bottom_a`, `sleeve_bottom_b` | PETG/ASA, graphite | 2 + 2 | on its rim |
| `pod_top` | PETG/ASA, graphite | 4 | on the rim |
| `pod_foot` | **PETG-CF or PA-CF**: the motor's screws clamp it | 4 | foot-down |
| `leg` | TPU 95A, black | 4 | flange-down |
| `light_pipe` | PETG, **clear** | 1 | on its flat back |
| `camera_cradle`, `vtx_tray`, `cap_cradle` | PETG | 1 + 1 + 1 | flat |
| `camera_shim` | TPU 95A | 2 | only for a 19 mm camera |
| `belly_pad`, `battery_pad` | TPU 95A, black | 1 + 1 | flat |
| `rx_tube` | TPU 95A, black | 2 | tip-down |
| `lead_grommet` | TPU 95A, black | 1 | flat |
| `usb_plug` | TPU 95A, black | 2 | outside down |

Every part's hardware and notes are in `exports/manifest.json`; each one is pictured on its own in
`exports/renders/parts/` and in place in `exports/renders/installed/`.

![A motor's cup, foot and landing leg](exports/renders/pod.png)

## Printing and cutting notes

- **Carbon:** cut the 5 mm plate and the 2 mm deck from `exports/cnc/*.dxf` (the STEP and STL files are the
  same faces, extruded). The plate's inside corners are 2 mm fillets (small on purpose: the shells' skirts
  must cover them); the narrowest web is 2.5 mm.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 180 mm bed.
- **Nozzle:** holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle. The shells
  are 1.3 mm thick and keep a 0.3 mm gap to the carbon.
- **No supports** anywhere: every bridge and overhang is in the table above. Bridges were computed from
  the geometry, not proven on a printer. The sleeves' wire-channel ceilings span up to 24.6 mm, the widest
  bridges on the quad, so print one `sleeve_top` first and look at it.
- **Materials:** PETG or ASA for the skin and the brackets, clear PETG for the light pipe, TPU 95A for the
  legs, the pads, the RX tubes, the grommet, the USB plugs and the camera shims. The motor feet are the exception:
  PETG-CF or PA-CF, because they sit in the motor screws' clamp and plain PETG creeps.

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
   other two) and the foot under the arm, the motor on top, and run four M3×10 screws with
   washers up through the foot and the plate. Check that they do not touch the windings: they reach about 3 mm
   into the motor. Put each motor's wires along its arm.
5. The legs: 4× M2×8 with washers, from below, into each foot.
6. **The belly:** four M3×12 screws from below, into the waiting nuts. Clip the belly pad in.
7. The light pipe from inside into the nose's slot, glued round its rim. The LED strip on tape behind it. The USB
   plugs into their windows.
8. The SMA pigtail through the boss in the tail. The RX antennas into the tubes, the tubes into the tail.
9. **From above:** the orange sleeves over the wires (A and B as below), then the cups: two M2×6 each, into the foot. The top shell.
   Push the grommet into the deck's tail slot, pull the battery lead's two wires through it, and screw the deck to the
   standoffs with four M3×5. **Solder the XT60 on last**: it does not pass the slot.
10. Glue the mat to the deck, its holes over the deck's screws. The pack on top, a strap at each end, the XT60
    behind it.
11. After the first two or three packs, tighten the motor screws again: they clamp a printed floor, and plastic
    settles.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo packs (and
> Li-ion packs) in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX
> lives in a closed body: do not run it at full power on the ground. Check your local rules for long-range
> and beyond-line-of-sight flying before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/swift/`. From this directory:

```sh
uv sync --frozen
uv run --frozen swift check          # skeleton, joints, printed parts, skin: about 25 minutes
uv run --frozen swift analyse        # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen swift export   # cut, print, assembly files
xvfb-run -a uv run --frozen swift render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`swift all` runs check, analyse, export and render in one process (and shares the slow geometry between
them). Without `FREECAD_APPRUN` the export still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          plate_5mm_x1 and deck_2mm_x1: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     swift_frame.step/.stl, swift_complete.step/.stl, Swift-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, parts/ (each part on the bed), installed/ (each part in place)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, carbon and printed parts with mass, size and hardware
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **F407:** does not exist; the frame is sized for F405 V4 / BLS 55A.
- **Rush Tank Max Solo:** the size comes from a seller. Test-fit it.
- **Light pipe:** clear PETG prints cloudy. The light will be diffuse, not glass. The strip's brightness and
  the heat behind it are unchecked.
- **LED strip:** only an envelope; its wires are not routed in the model.
- **Landing legs:** TPU with a 2.2 mm wall. They will soften a hard landing; there is no impact analysis.
  Their screws clamp TPU: do not overtighten.
- **No battery strap is modelled.** The checks cover the pack's box, not what holds it down. The 21700 pack hangs 12 mm over the deck on each side.
- **The joints are checked as geometry, not as strength.** Nothing here has been printed, pulled or flown. Least
  certain are the belly pad's TPU clips, the thread the M2 screws cut in plastic, and how the feet's floors
  hold the motor screws' preload when hot.
- **The arms' first mode** is an open defect, 87 Hz against a 250 Hz target: see [above](#the-arms-ring-too-low).
- **Bridges** are computed from the geometry. Not yet proven on a printer.
- **VTX heat** inside the closed body: there is no thermal analysis. Do not run full power on the ground.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
