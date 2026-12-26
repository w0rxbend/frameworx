# Droplet 7"

> Seven inches of long range in a seamless white pebble. Carbon on the inside, two small screws at each
> motor on the outside.

![Droplet 7", assembled, from the front](exports/renders/hero.png)

Droplet is a 7" long-range frame built for long, calm flights. Inside sits a carbon skeleton; outside, a
smooth printed skin, like a river pebble or the back of a phone. It is the [Pearl 5"](../pearl/) scaled up to
seven inches: same style, hardware sized for a 7". Every check is green, with one defect open; the numbers
below come from the last run.

> [!WARNING]
> **Open defect: the arms ring too low.** Their first bending mode is **90 Hz** by calculation, and the target is
> 250 Hz. This revision accepts the miss and does not fix it. `droplet check` prints it as `OPEN`, apart from the checks
> that pass: see [the arms ring too low](#the-arms-ring-too-low).

## At a glance

| | |
|---|---|
| Class | 7" long range, fully shelled (Shell Line) |
| Props | 7" (177.8 mm), 27.3 mm between tips |
| Wheelbase | 290 mm, true X |
| Motors | 2806.5 / 2807, 16 × 16 and 19 × 19 M3 (one slot per corner takes both) |
| Skeleton | 5 mm carbon plate + 2 mm carbon deck on 4 standoffs, screwed to the ends of the stack's bolts |
| Carbon | 127.8 g (plate 119.6 + deck 8.2) |
| Hardware | 35 g of screws, nuts, washers and standoffs, [listed below](#hardware) |
| Skin | ≤ 137.8 g if printed solid: PETG ≤ 117.3 g, TPU ≤ 20.5 g |
| Stack | 30.5 × 30.5, SpeedyBee F405 V4 + BLS 55A class |
| Video | analog, Rush Tank Max Solo class VTX, one SMA pigtail, one lollipop antenna |
| Camera | 19-22 mm analog, 20-45° tilt, inside the nose |
| Battery | on the deck, two straps: a 6S LiPo up to 45 × 80 × 45 mm, or a 6S1P 21700 Li-ion pack (3 × 2 cells, 66 × 72 × 45 mm) |
| Print bed | everything fits 180 × 180 mm |
| Arm first mode | **90 Hz, target 250 Hz: missed**; a prop shakes it once per turn at 5,378 rpm |
| Checks | skeleton 42/42, joints 17/17, printed parts 17/17 (7/7 each, 8/8 for the ones printed more than once), skin 2/2, clashes: none; 42 tests passed; **1 open defect**: the arms' first mode |

Masses come from [`exports/manifest.json`](exports/manifest.json).

## What's inside

- **Analog VTX**, Rush Tank Max Solo class: in the tail, in a printed tray.
- **One SMA pigtail**: through a bulkhead boss in the tail.
- **One lollipop antenna**: back and up, clear of every prop disc.
- **Analog camera, 19-22 mm**: in the nose, inside the skin.
- **30.5 stack**: SpeedyBee F405 V4 + BLS 55A.
- **ELRS receiver** with two antenna tubes.
- **The ESC's big capacitor**, in its own cradle.

## The idea behind the style

- **The look:** a calm pebble or a modern smartphone. One parting line, and from above only two small
  screws at each motor and the battery. This describes a look; it copies no product and no brand.
- **Carbon is the bones.** A 5 mm plate makes the body, the four arms and the motor pads. A 2 mm deck sits
  on top.
- **Plastic is the face.** Top shell, belly, arm sleeves, motor cups: all printed.
- **The plate's edge is hidden.** The shells' skirts wrap over it from above and below.
- **The carbon deck is flush with the top shell**, and a soft TPU mat under the battery covers it.

![Tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan](exports/renders/tail.png)

## The hardware it is sized for

Every envelope is a published size, rounded up a little.

| Part | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 × 40 × 8; 8.0 at the bolt holes | SpeedyBee F405 V4: 41.6 × 39.4 × 7.8, 30.5 | high |
| 4-in-1 ESC | 46 × 44.5 × 8.5; 8.1 at the bolt holes | SpeedyBee BLS 55A: 45.6 × 44 × 8.1 | high |
| Rush Tank Max Solo | 25 × 41 × 12 | seller: ~40 × 24 × 10.5; plus its fan | **medium** |
| Camera | 22 × 22, lens Ø14 | the largest 22 mm analog; 19 mm with TPU shims | high |
| ELRS receiver | 18 × 13 × 4 | typical | medium |
| Capacitor | Ø13 × 27 | 1000 µF 35 V or 680 µF 50 V, Ø12.5 × 25 | high |
| Lollipop antenna | stem Ø8 × 30, head Ø26 × 12 | typical 5.8 GHz | medium |
| Motor | Ø34 × 20 | 2806.5 / 2807 | high |
| LiPo battery | 45 × 80 × 45 | the largest 6S LiPo the deck is checked with | medium |
| Li-ion battery | 66 × 72 × 45 | 6S1P: 3 × 2 cells of 21.7 × 70 mm, plus their wrap | medium |
| Battery lead | two Ø4.5 wires, XT60 pair 16.4 × 8.6 × 34 | 12 AWG silicone wire | medium |

**There is no "SpeedyBee F407".** No such model could be found: SpeedyBee makes the F405 (V4, V5, Mini,
AIO). The frame takes a 30.5 stack of the F405 V4 / BLS 55A class. Running something else? Open an issue
with its dimensions and it gets re-measured.

**Rush Tank Max Solo:** the dimensions come from a seller, not the manufacturer, and the VTX has no standard
mounting holes. It lies in a printed tray on four M2 screws and is held by a strap. **Test-fit your VTX
before you print the tray.**

## Design decisions, and why

- **290 mm wheelbase.** The smallest round size at which the prop discs stay off the skin
  ([`exports/analysis/studies.txt`](exports/analysis/studies.txt)):

  | Wheelbase, mm | Prop tip gap, mm | Skin to prop disc, mm |
  |---:|---:|---:|
  | 280 | 20.2 | −2.4 (overlaps) |
  | 285 | 23.7 | −0.1 (overlaps) |
  | **290** | **27.3** | **+2.2** |
  | 300 | 34.3 | +6.9 |
  | 310 | 41.4 | +11.6 |

- **The arm tapers from 24 to 14 mm**, following the bending moment. 13.1 g per arm. Upward it holds 571 N,
  the same as a full 24 mm arm (19.5 g). Sideways it holds 1602 N (the full-width arm: 2743 N). Model:
  Euler-Bernoulli cantilever, woven carbon at E = 60 GPa and 600 MPa. Not verified by a physical test.

  | Arm, body to motor | g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
  |---|---:|---:|---:|---:|---:|---:|
  | uniform 12 mm | 9.8 | 19.4 | 112.0 | 286 | 686 | 89 |
  | uniform 16 mm | 13.0 | 25.9 | 265.4 | 381 | 1219 | 102 |
  | uniform 24 mm | 19.5 | 38.9 | 895.6 | 571 | 2743 | 123 |
  | taper 24 → 14 mm, 4 mm thick | 10.5 | 15.0 | 273.8 | 366 | 1281 | 78 |
  | **taper 24 → 14 mm (Droplet)** | **13.1** | **29.2** | **342.2** | **571** | **1602** | **108** |

- **The parting line is the plate's mid-plane.** The upper parts sit on it from above, the lower ones from
  below, and every one of them prints standing on that rim, without supports.
- **The SMA is raked 45° up**, so the lollipop runs back and up and touches no prop disc. The Ø12 boss
  stands 3 mm proud with a Ø6.6 bore for the nut; the antenna screws on at the boss's outer face.
- **The camera** sits in a cradle on the nose, tilting 20-45°. Its side screws go in before the top shell
  does, which is why the nose has no screws at all. A 19 mm camera gets two 1.5 mm TPU shims.
- **The VTX** lives in the tail, MMCX to SMA. A slot in the plate below it and a grille above it feed its fan.
- **It stands on five points:** the belly pad and the four motor feet share one plane.

### The arms ring too low

The arm table loads the arm with a bare motor and prop, and gives 108 Hz. With everything that really rides out
there, the same model says **90 Hz**. The target is 250 Hz, so **this frame misses it**. A
7" prop shakes its arm once per turn, in flight at about 110-190 Hz (an estimate, not a measurement). The mode sits just
under that, at 5,378 rpm, so every spool-up crosses it.

`at the tip: motor, prop, nut 66.5 + pad 6.7 + cup, foot 8.9 + screws 3.8 = 85.9 g; sleeves along the arm 12.7 g`

The skin adds that mass and no stiffness. Fixing it takes thicker, wider arms or a brace bolted over their roots:
a new skeleton. The decision for this revision is to leave the skeleton alone and keep the miss on record as an open
defect. `droplet check` ends with it, as `OPEN` and not as a pass, and fails if the arm ever drops below the 90 Hz
written down here. Until it is fixed, keep the boards on their grommets, soft-mount the camera, set the filters from a
log, and do not expect jello-free video. The figure is a beam calculation, not a measurement.

## How it is held together

Every joint is in the model, and `uv run --frozen droplet check` tests each one: the hole, the thread, the screw's
length, its seat, room for its head and a straight path for its driver. A part without screws is shaken 0.6 mm
in six directions and must run into something every time. Every printed piece (28 of them) has to trace
a chain of joints back to the carbon.

| Joint | How it holds |
|---|---|
| Motor foot (`pod_foot`) | clamped between the motor's own four M3 x 10 screws and the carbon, through a 1.5 mm floor, with a washer under each head. |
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
| The camera, its tilt and the boards | the battery, the deck, the top shell |

Two things are not solved. The VTX's SMA pigtail and the receiver's two antennas still pass through the top shell.
It lifts off, but it stays on a tether until the SMA nut is undone and the antennas are pulled out of their tubes.

The deck stays on the battery lead for good: once its XT60 is soldered on, the plug (16.4 × 8.6 mm) does not pass the
deck's slot (12 × 7.4 mm) or the grommet in it. Lay the deck beside the frame on its lead, or unsolder the plug.

## What changed in this revision

| Fault | Before | Now |
|---|---|---|
| Nothing held the lower skin | the belly and the feet could drop straight off; the README only said to glue in the pad | clamped, screwed or trapped, as in the table above |
| The battery lead had no way out | its slot lay under the mat and the pack | a slot behind the pack, with a clear 10 mm path from the ESC |
| The stack could not be fitted | 5 mm standoffs ran through the boards' 4 mm holes, and the model hid it by drilling the boards to 5.6 mm | M3 bolts through boards modelled with 4 mm holes, clamped from the lock nut to the standoff with no gap, on their grommets; the standoffs are hex, so a spanner holds them |
| The 6S2P 21700 pack does not exist at that size | twelve cells were claimed for a 45 × 80 × 45 mm box that holds four | a 45 × 80 × 45 mm LiPo and a real 6S1P 21700 pack, 66 × 72 × 45 mm, are each checked on the deck against the props and every part. The 21700 pack hangs 12 mm over the deck on each side. No strap is modelled |
| One strap | one 12 mm strap at the middle | two 15 mm straps, near the pack's two ends |
| Routine jobs meant a strip-down | motor screws behind the foot, no USB opening, a glued pad | see [Getting at things](#getting-at-things) |
| The assembly files were wrong | `droplet_frame.step` and `droplet_complete.step` had the deck and the standoffs moved twice, so the deck floated over the frame | every part sits where the model has it, and a test compares them |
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
  thin surface was only good to 0.7 points, so one shell could pass or fail with its triangulation. With 1,200 this
  top shell read 6.3 % under 0.9 mm and failed the 6 % limit; with 40,000 it reads 5.8 %, and 5.7 to 6.0 % over eight
  sets of rays. It passes, but only just. Most of the thin surface is at the tips of the nose and the tail.
- **STL and 3MF files** are now written from one mesh, and only if it is sound: every edge shared by two triangles, no
  triangle without area, and a volume within 1 % of the solid's. The skin's meshes had micron cracks where two faces
  meet; they are welded shut first, and a test covers both ways: a crack closes, a real hole does not. Triangles without
  area are turned away, and the mesh is twice as fine as before: at 0.02 mm some sleeves were 1.9 % off in volume.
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
| `pod_foot` | 0 -> 190 | 20 | the floor the motor's screws clamp and the shelf under the sleeve |
| `rx_tube` | 30 -> 40 | 40 | the bead that stops it falling out |
| `shell_belly` | 0 -> 95 | 20 | the seats of its four screws |
| `shell_top` | 2000 | 230 -> 240 | the edges of the two USB windows |
| `usb_plug` | 12 | 0 | new part: the beads behind the wall |
| `vtx_tray` | 120 -> 135 | 10 | the same strap slots, and the roofs of two nut pockets |

## What the checks found earlier, and what got fixed

The honest engineering log from the pass that brought Droplet to green:

- **At 20° the camera grazed the top shell's ceiling** (1.7 mm³). The camera axis came down 0.6 mm
  (Z 22 → 21.4).
- **The camera cradle touched the nose** (0.02 mm³). The same 0.6 mm drop cleared it.
- **The belly's wall was thin at the nose and the tail** (~0.6 mm): its inner contour was only shifted in X.
  It now follows the true normal, and the share of "thin" samples fell from 6.2 % to 3.1 %.
- **The belly wall check measured nothing**: its probes landed on the arm roots. They moved to
  y = −60, −5, 5, 55, and it now reads 1.26 mm.
- **The camera shim had a 0.7 mm web** over its pivot hole. It is 1.7 mm now.
- **The 105 g carbon mass limit was inherited from the 5".** For a 7" it is 140 g: 145 mm arms and a 290 mm
  wheelbase carry ~30 % more plate, and a typical open 7" long-range frame runs roughly 140-180 g of carbon.
- **The lollipop joined the renders, the FreeCAD assembly and the printed-part clash checks.**

And one from moving into frameworx: **the headless FreeCAD export died** with "Could not initialize GLX"
(the FreeCAD AppImage's bundled Qt cannot always get GLX from Xvfb), so no `.FCStd` was written. The export
now starts FreeCAD with Qt's GL integration off and skips the thumbnail it could not render anyway; it also
replaces the old document instead of leaving a dated `.FCBak` behind.

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

## Checks (last run of `uv run droplet check`)

- **Skeleton: 42/42.** Bolts, props, the lollipop clear of every disc (4/4), FC, ESC, receiver, Rush Tank,
  camera at 20-45°, both batteries, the battery lead, capacitor, narrowest carbon webs (plate 2.50 mm, deck 2.07 mm),
  mass.
- **Joints: 17/17.** 64 screw positions, 15 trapped parts, 28 printed pieces traced back to the carbon, no bolt
  hole left over, the battery lead's way out and a USB plug's way in.
- **Printed parts: 17/17, each 7/7, or 8/8 if printed more than once.** One valid solid; does not cut into the carbon; clear of the
  electronics, motors and prop discs; lies on a flat face; fits the bed; prints without support within its
  declared limits; no walls under 0.9 mm beyond its allowance.
- **Printed parts clashing with each other: none.**
- **The skin hides the plate's edge: 1166/1184 sample points.** The rest fall in the 0.3 mm seams between
  parts. At the front of each front arm's root the seam opens to about 1.2 mm: one sleeve has to suit two arms.
- **Body shells' side walls, measured by exact line cuts:** top 1.31 mm, belly 1.26 mm.
- **Tests:** 42 passed (`uv run pytest -q`). **Lint:** `ruff` clean.

### The declared print limits, honestly

"Prints without support" is checked against an allowance each part declares up front. Here they are, and
what each one actually is:

| Part | Bridges, mm² | Overhang, mm² | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 240 | the ceiling's flat terraces (span ≤ 16 mm); the edges of the camera window, the USB windows, the grille and the SMA boss |
| `shell_belly` | 95 | 20 | the seats of its four screws |
| `sleeve_top_a`, `sleeve_top_b` | 1600 | 40 | the wire channel's ceiling: a 14.6-24.6 mm span, ~80 mm long |
| `sleeve_bottom_a`, `sleeve_bottom_b` | 1780 | 40 | its face under the arm: the same span |
| `pod_top` | 155 | 20 | the 1.1 mm ring over the motor pad, plus the wire channel's end |
| `pod_foot` | 190 | 20 | the floor the motor's screws clamp, the shelf under the sleeve |
| `rx_tube` | 40 | 40 | the collar and the bead inside the shell: the tube prints tip down |
| `vtx_tray` | 135 | 10 | the strap slots, the roofs of two nut pockets |
| `camera_cradle` | 38 | 5 | the roofs of two nut pockets |
| `belly_pad` | 90 | 0 | the undersides of its clips |
| `lead_grommet` | 40 | 0 | the lip under the deck |
| `usb_plug` | 12 | 0 | the beads behind the wall |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel, the bottom of the saddle |

The sleeve and cup allowances are bigger than the Pearl's because the arms are longer and wider and the
motor is bigger. The spans stay within an ordinary PETG bridge (≤ 25 mm).

Thin walls (< 0.9 mm): 6 % of the surface is allowed for the top shell and the belly, 2 % for everything
else. The ray test reads cut edges as thin; the real side-wall thickness is what the exact line-cut check
above measures.

## Printing and cutting

**Carbon:** one 5 mm plate and one 2 mm deck. DXF for the router, STEP and STL to check against, all in
[`exports/cnc/`](exports/cnc/). The cut sheet:

![Cut sheet: the 5 mm plate and the 2 mm deck](exports/renders/cut_sheet.png)

**Printed parts:** STL, 3MF and STEP in [`exports/print/`](exports/print/), already oriented in their print
pose. Holes and fits are modelled to come out right on a 0.4 mm nozzle. Everything fits a 180 × 180 mm bed.

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG / ASA | 1 | standing on its rim |
| `shell_belly` | PETG / ASA | 1 | sole down |
| `sleeve_top_a`, `sleeve_top_b`, `sleeve_bottom_a`, `sleeve_bottom_b` | PETG / ASA | 2 + 2 + 2 + 2 | on its rim / upside down |
| `pod_top` | PETG / ASA | 4 | on its rim |
| `pod_foot` | **PETG-CF or PA-CF**: the motor's screws clamp it | 4 | foot down |
| `camera_cradle` | PETG | 1 | flat |
| `camera_shim` | TPU 95A | 2 | flat, only for a 19 mm camera |
| `vtx_tray` | PETG | 1 | flat |
| `cap_cradle` | PETG | 1 | flat |
| `belly_pad` | TPU 95A | 1 | flat |
| `battery_pad` | TPU 95A | 1 | upside down |
| `rx_tube` | TPU 95A | 2 | tip down |
| `lead_grommet` | TPU 95A | 1 | flat |
| `usb_plug` | TPU 95A | 2 | outside down |

The skin is one colour on purpose: a soft white, the way a phone's back is one colour. The TPU parts are a
quiet grey: they are what touches the ground and the battery.

![Every printed part](exports/renders/accessories.png)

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
5. **The belly:** four M3×12 screws from below, into the waiting nuts. Clip the belly pad in.
6. The USB plugs into their windows. The SMA pigtail through the boss in the tail, nut on the outside. The receiver's
   antennas into the tubes, the tubes into the tail.
7. **From above:** the top sleeves over the wires (A and B as below), then the cups: two M2×6 each, into the foot. The top shell.
   Push the grommet into the deck's tail slot, pull the battery lead's two wires through it, and screw the deck to the
   standoffs with four M3×5. **Solder the XT60 on last**: it does not pass the slot.
8. Glue the mat to the deck, its holes over the deck's screws. The pack on top, a strap at each end, the XT60
    behind it.
9. After the first two or three packs, tighten the motor screws again: they clamp a printed floor, and plastic
    settles.

You also need a zip tie for the capacitor, a strap for the VTX, and two 15 mm straps for the battery. The screws are
[listed above](#hardware).

![Exploded: the skin parts up and down from the parting line](exports/renders/frame_exploded.png)

> [!CAUTION]
> Props off on the bench, always. Charge and store LiPo and Li-ion packs in a safe bag or box, and never
> leave a charging pack alone. A 7" long-range quad carries a lot of energy: know and follow your local
> rules for where and how far you may fly.

## Rebuild it yourself

Everything in `exports/` is generated by the code in `src/droplet/`. From this directory:

```bash
uv sync
uv run droplet check        # skeleton, joints, printed parts, clashes, skin: about 15 minutes
uv run droplet analyse      # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run droplet export   # without the variable: everything but the .FCStd
xvfb-run -a uv run droplet render
xvfb-run -a uv run droplet all   # check, analyse, export and render in one go
uv run pytest -q            # about as long as the check
```

The skin is slow to build, so the full check and the test suite each take a while (and much longer on a
busy machine). Renders need an off-screen display (`xvfb-run`). The `.FCStd` is built by FreeCAD 1.1
itself: `export` starts it under its own `xvfb-run` with Qt's GL integration switched off, so a headless box
without GLX is fine.

## What's in `exports/`

```
exports/
  cnc/          DXF + STEP + STL of the plate (5 mm) and the deck (2 mm)
  print/        stl/, 3mf/, step/: the printed parts, in their print pose
  assembly/     droplet_frame.*, droplet_complete.*, Droplet-7inch.FCStd (FreeCAD 1.1)
  analysis/     studies.json / studies.txt: the wheelbase and arm studies
  renders/      every picture, plus parts/ and installed/ for each printed part
  GALLERY.md    the full gallery (generated)
  manifest.json masses, sizes, hardware and notes for every part (generated)
```

Browse the full [gallery](exports/GALLERY.md), or grab everything in one zip from the latest release:
[`droplet-exports.zip`](https://github.com/w0rxbend/frameworx/releases/latest/download/droplet-exports.zip).

## Open questions

- **"SpeedyBee F407"** does not exist. The F405 V4 / BLS 55A is what is modelled.
- **Rush Tank Max Solo:** seller dimensions. Test-fit it before printing the tray.
- **Mass:** ~301 g without electronics (127.8 + 35 + ≤ 137.8). The skin is counted as solid, so that is an
  upper bound. The belly pad (11.6 g of TPU) and the battery mat (6.0 g) can print at 20-30 % infill.
- **Heat:** the VTX is enclosed by the skin. The grille and the plate slot give its fan air, but there is no
  thermal model. Do not run full power on the ground.
- **The 140 g limit** is an estimate for the 7" class, not a standard.
- **No battery strap is modelled.** The checks cover the pack's box, not what holds it down. The 21700 pack hangs 12 mm over the deck on each side.
- **The joints are checked as geometry, not as strength.** Nothing here has been printed, pulled or flown. Least
  certain are the belly pad's TPU clips, the thread the M2 screws cut in plastic, and how the feet's floors hold the
  motor screws' preload when hot.
- **The arms' first mode** is an open defect, 90 Hz against a 250 Hz target: see [above](#the-arms-ring-too-low).
- **The maths is statics.** Printability is checked geometrically, not on a printer.

## Family

Droplet belongs to the Shell Line: carbon skeletons fully clad in printed shells. It is the
[Pearl 5"](../pearl/) grown to 7", and its carbon plate carries over unchanged into the
[Stingray 7"](../stingray/).

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
