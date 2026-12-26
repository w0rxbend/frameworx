# Pearl 5"

**Pebble's sequel, tailored to the gear: a 2.5 W VTX with a fan, a night camera, two receiver antennas,
a fat capacitor, and hardly a screw in sight.**

![Pearl 5", assembled, from the front](exports/renders/hero.png)

A 5" frame in "gadget" style: a carbon skeleton inside, and outside a seamless white skin with a single
parting line. It is the successor to [Pebble 5"](../pebble/), but where Pebble was sized for typical
5" parts, Pearl is built around specific hardware:

- **SpeedyBee 30.5 stack**: the FC and the 4-in-1 ESC;
- **Rush Tank Max Solo**: a 2.5 W analogue VTX with a fan;
- **Foxeer Cat 3 Micro**: a 19 mm night camera;
- **an ELRS receiver with two antennas**;
- **the VTX's SMA pigtail and antenna**;
- **a big capacitor for the ESC**.

Every picture in the [gallery](exports/GALLERY.md) is rendered straight from the code.

> [!WARNING]
> **Open defect: the arms ring too low.** Their first bending mode is **153 Hz** by calculation, and the target is
> 250 Hz. This revision accepts the miss and does not fix it. `pearl check` prints it as `OPEN`, apart from the checks
> that pass: see [the arms ring too low](#the-arms-ring-too-low).

## At a glance

| | |
|---|---|
| Props | 5.1" (129.5 mm), 36.7 mm between tips |
| Wheelbase | 235 mm, true X |
| Motors | 2207 / 2306, 16 x 16 M3 |
| Skeleton | 5 mm plate and a 2 mm deck on four standoffs, screwed to the ends of the stack's bolts |
| Arms | tapered 20 -> 12 mm, fully stressed |
| Carbon | 99.7 g |
| Hardware | 35 g of screws, nuts, washers and standoffs, [listed below](#hardware) |
| Skin | PETG/ASA 91.1 g + TPU 19.0 g (110.1 g at most, if printed solid) |
| Stack | SpeedyBee F405 V4 / BLS 55A class, 30.5 M3 |
| Video | Rush Tank Max Solo in the tail, Foxeer Cat 3 Micro at 20-45° tilt |
| Battery | 6S 1100-1300 mAh (up to 35 x 75 x 35) on the deck, two straps |
| Print bed | every part fits a 180 x 180 bed |
| Arm first mode | **153 Hz, target 250 Hz: missed**; a prop shakes it once per turn at 9,154 rpm, about hover speed |
| Verified | 37/37 frame checks, 16/16 joint checks, 16/16 printed parts (7/7 each, 8/8 for the ones printed more than once), 40 tests passed; **1 open defect**: the arms' first mode |

## What is new compared with Pebble

| | Pebble | Pearl |
|---|---|---|
| Hardware | typical envelopes | specific models (see below) |
| VTX | "lite" digital, 25 x 25 | Rush Tank Max Solo in a tray, a grille over its fan |
| Antennas | advice: keep them "inside" | an SMA boss in the tail + 2 TPU receiver tubes at an angle |
| Capacitor | none | a place and a cradle for 12.5 x 25 mm |
| Visible screws from above, battery on | two at each motor, one on each side of the nose | two at each motor |
| Render surfaces | noticeably faceted | a finer mesh, smooth |
| Wheelbase | 225 mm | 235 mm (a wider body for the 46 mm ESC) |

![The tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan](exports/renders/tail.png)

## The hardware it is sized for

Every envelope comes from a published size, grown a little.

| Part | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 x 40 x 8; 8.0 at the bolt holes | SpeedyBee F405 V4: 41.6 x 39.4 x 7.8, 30.5 | high |
| 4-in-1 ESC | 46 x 44.5 x 8.5; 8.1 at the bolt holes | SpeedyBee BLS 55A: 45.6 x 44 x 8.1 | high |
| Rush Tank Max Solo | 25 x 41 x 12 | seller: ~40 x 24 x 10.5, 15 g; plus the fan | **medium** |
| Foxeer Cat 3 Micro | 19 x 19, M12 2.1 mm lens | several sellers: 19 x 19, 10.7 g | high |
| ELRS receiver | 18 x 13 x 4 | typical | medium |
| Capacitor | 13 dia. x 27 | 1000 µF 35 V or 680 µF 50 V, 12.5 dia. x 25 | high |

> [!IMPORTANT]
> **There is no "SpeedyBee F407" that I could find.** SpeedyBee makes only F405 boards (V4, V5, Mini,
> AIO). The model takes a 30.5 stack of the F405 V4 / BLS 55A class, the largest of them. A 20 x 20 Mini
> would fit too, but there is no mount for it. Running something else? The envelopes live in
> `src/pearl/gear.py`: change them and let the checks tell you whether it still fits.

**Rush Tank Max Solo:** I found no official drawings, so the size comes from a seller. It has no standard
mounting holes, so it lies in a printed tray held by four M2 screws and a strap. The tray follows the
taper of the tail. **Test-fit your own VTX before you print.**

## How it works

- **The parting line is the middle of the plate.** The upper parts sit on it from above, the lower ones
  from below, and the carbon's edge hides under skirts on both sides. The skin covers the edge of the
  plate at 1035 of 1056 sample points; the rest are the 0.3 mm seams between parts. At the front of each front arm's root the seam opens to about 0.6 mm: one sleeve has to suit two arms.
- **The 30.5 stack carries the deck.** The Rush Tank fills the whole tail, so the four M3 bolts that hold the boards
  end in short standoffs, and the deck sits on those. A thin nut locks each bolt to the plate, so the battery's load
  goes into the carbon and not through the boards.
- **VTX:** in the tail, its MMCX end towards the SMA. Below it there is a slot in the plate, above it a
  grille of 23 holes of 2.2 mm: air for its fan.
- **SMA:** a 12 mm boss stands 3 mm proud of the tail, raked 22° upwards, with a 6.6 mm bore for the
  connector's nut.
- **Receiver antennas:** two TPU tubes leave the tail upwards and backwards, splayed apart. They cross
  the prop plane closer to the centre than the prop discs reach, and end above the props.
- **Capacitor:** it lies across the frame in front of the stack, in a cradle, held by a zip tie.
- **Camera:** in its cradle on the nose, 20-45° tilt. The side screws go in before the shell does, so
  the nose carries no screw at all. The price: you take the shell off to change the tilt.
- **It stands on five points:** the belly pad and the four feet share one plane.

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

![Exploded: the skin lifts off up and down from the parting line](exports/renders/frame_exploded.png)

### The idea behind the style

The same thinking as Pebble: a phone case in two halves. The carbon plate is the phone's frame, the
skin is two shells that meet in the middle of its thickness. Pearl pushes it further: hardly a fastener
on show, the antennas leave the shell through a purpose-made SMA boss and two tubes, and the render
mesh is fine enough that the curves read as curves.

## The parts

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG/ASA | 1 | standing on its rim |
| `shell_belly` | PETG/ASA | 1 | sole-down |
| `sleeve_top_a`, `sleeve_top_b`, `sleeve_bottom_a`, `sleeve_bottom_b` | PETG/ASA | 2 + 2 + 2 + 2 | standing on their rims |
| `pod_top` | PETG/ASA | 4 | on its rim |
| `pod_foot` | **PETG-CF or PA-CF**: the motor's screws clamp it | 4 | foot-down |
| `camera_cradle` | PETG | 1 | flat |
| `vtx_tray` | PETG | 1 | flat |
| `cap_cradle` | PETG | 1 | flat |
| `belly_pad` | TPU 95A | 1 | flat |
| `battery_pad` | TPU 95A | 1 | upside down (the pockets for the deck's screws face up) |
| `rx_tube` | TPU 95A | 2 | tip-down |
| `lead_grommet` | TPU 95A | 1 | flat |
| `usb_plug` | TPU 95A | 2 | outside down |

![Every printed part](exports/renders/accessories.png)

## Design decisions, and why

### Why a 235 mm wheelbase

The wider body (a 46 mm ESC) needs a longer wheelbase: the prop discs must stay off the shell's
outline.

| Wheelbase | Prop tip gap | Shell to prop disc |
|---:|---:|---:|
| 225 | 29.6 | -3.4 (overlaps) |
| 230 | 33.1 | -1.1 (overlaps) |
| **235** | **36.7** | **+1.1** |
| 240 | 40.2 | +3.4 |

### The arms

The plate is 5 mm carbon; each arm narrows from 20 to 12 mm along with the bending moment: 8.5 g,
621 N upwards (the same as a full 20 mm arm), 1493 N sideways (the full 20 mm arm: 2484 N). The full
table is in [`exports/analysis/studies.txt`](exports/analysis/studies.txt). The model is an
Euler-Bernoulli beam, E = 60 GPa, 600 MPa. Not verified by a physical test.

### The arms ring too low

The arm table loads the arm with a bare motor and prop, and gives 181 Hz. With everything that really rides out
there, the same model says **153 Hz**. The target is 250 Hz, so **this frame misses it**.

`at the tip: motor, prop, nut 40.0 + pad 4.7 + cup, foot 6.7 + screws 3.8 = 55.2 g; sleeves along the arm 8.3 g`

A prop shakes its arm once per turn, so this mode is crossed at **9,154 rpm**. A 5.1" prop hovers at about
9,126 to 13,473 rpm (152-225 Hz): an estimate from its static thrust, for an assumed 0.65-0.85 kg all-up
and a thrust coefficient of 0.12-0.20, not a measurement. The mode lies at the slow end of that range. Every spool-up
crosses it, and a light build may hover on it.

The skin adds that mass and no stiffness. Fixing it takes thicker, wider arms or a brace bolted over their roots:
a new skeleton. The decision for this revision is to leave the skeleton alone and keep the miss on record as an open
defect. `pearl check` ends with it, as `OPEN` and not as a pass, and fails if the arm ever drops below the 153 Hz
written down here. Until it is fixed, keep the boards on their grommets, soft-mount the camera, set the filters from a
log, and do not expect jello-free video. The figure is a beam calculation, not a measurement.

## How it is held together

Every joint is in the model, and `uv run --frozen pearl check` tests each one: the hole, the thread, the screw's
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
| Nothing held the lower skin | the belly and the feet could drop straight off; the README only said to glue in the pad | clamped, screwed or trapped, as in the table above |
| The battery lead had no way out | its slot lay under the mat and the pack | a slot behind the pack, with a clear 10 mm path from the ESC |
| The stack could not be fitted | 5 mm standoffs ran through the boards' 4 mm holes, and the model hid it by drilling the boards to 5.6 mm | M3 bolts through boards modelled with 4 mm holes, clamped from the lock nut to the standoff with no gap, on their grommets; the standoffs are hex, so a spanner holds them |
| One strap | one 12 mm strap at the middle | two 15 mm straps, near the pack's two ends |
| Routine jobs meant a strip-down | motor screws behind the foot, no USB opening, a glued pad | see [Getting at things](#getting-at-things) |
| The assembly files were wrong | `pearl_frame.step` and `pearl_complete.step` had the deck and the standoffs moved twice, so the deck floated over the frame | every part sits where the model has it, and a test compares them |
| Half of the arm sleeves could not be fitted | one `sleeve_top` and one `sleeve_bottom` were exported, 4 of each; the left front and right rear arms need the mirror image, and there the print cut into the plate | two prints of each, `_a` and `_b`, two of each; the root is cut to fit both of its arms |

The checks changed too:

- **Joints:** no check looked at retention before. There are now 16, and each has a test that breaks a joint on
  purpose: a wrong screw length, a covered driver path, a sleeve without its cup, a pad without its clips.
- **Copies.** Before, the copies of a part were drawn afresh at each arm, so a mirrored one went unnoticed. Now every copy
  is the one printed solid, moved, and an eighth check on each part printed more than once sets it down at all its places
  and wants no overlap. A test puts the right-hand sleeve on all four arms and sees it fail.
- **The stack's clamp** was only checked for overlap, so a gap passed. Now every face from the plate to the deck must touch
  the next one. A test makes a board 0.5 mm lower and sees it fail.
- **Batteries:** the battery is now checked on the assembled aircraft, against the four prop discs and every part. A pack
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
- **The belly's wall probes moved.** They sat at y = -40, -30, 25 and 35, and two of the four passed through the
  arms' openings, where there is no wall to measure. They are now at y = -60, -5, 5 and 55. The limit is still 1.15 mm.
- **The thin-wall check** shoots 40,000 rays into each part instead of 1,200, at the same limits. With 1,200 the share of
  thin surface was only good to 0.7 points, so one shell could pass or fail with its triangulation. The top shell has
  5.5 % of its surface under 0.9 mm, most of it at the tips of the nose and the tail, against a
  limit of 6 %.
- **STL and 3MF files** are now written from one mesh, and only if it is sound: every edge shared by two triangles, no
  triangle without area, and a volume within 1 % of the solid's. The skin's meshes had micron cracks where two faces
  meet; they are welded shut first, and a test covers both ways: a crack closes, a real hole does not. Triangles without
  area are turned away, and the mesh is twice as fine as before: at 0.02 mm the top shell was 1.6 % off in volume.
  The two assembly STLs are for looking at, not for printing: touching parts share faces there.
- **The STEP files** wrote the top shell's whole outer surface out again for each of its 60 patches, and that surface
  carried over a thousand knots along every section. Now each patch has only its own piece, and the loft drops every
  knot it can lose without moving the surface by more than 0.002 mm; tests hold both, and the size of the file.
- **The belly's wall at the nose and tail** was thinner than drawn, because its inside was only shifted sideways. It
  now follows the true normal, as on Droplet. The share of thin samples fell from 5.5 % to 3.2 % (5000 samples).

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

## What the checks hold it to

- Skeleton: **37/37** (`uv run --frozen pearl check`). The check covers:
  - the bolts;
  - the props;
  - the FC, ESC, receiver, Rush Tank, the camera at 20-45°, the battery and its lead, and the capacitor;
  - carbon webs of at least 2.0 mm (the narrowest is 2.25 mm);
  - mass under 105 g.
- Joints: **16/16**: 48 screw positions, 15 trapped parts, 28 printed pieces traced back to the carbon.
- Printed parts: **16/16**, each passing 7/7, or 8/8 if it is printed more than once:
  - it does not cut into the carbon and stays clear of the electronics and the prop discs;
  - it prints without supports within its declared limits;
  - its walls.
- The printed parts do not intersect each other.
- The skin covers the edge of the plate: 1035/1056 points.
- The body shells' side walls, measured by exact line cuts: top 1.31 mm, belly 1.26 mm.
- Tests: **40 passed** (`xvfb-run -a uv run --frozen pytest -q`). Lint: `ruff` is clean.

The declared print limits, honestly:

- **Top shell:** bridges up to 2000 mm² (the ceiling terraces), overhang up to 240 mm². The overhang
  comes from the upper edges of the camera window, the USB windows, the grille holes and the SMA boss.
- **Receiver tubes:** they print tip-down, so the collar is a small ring of overhang.

## Printing and cutting

- **Carbon:** the 5 mm plate and the 2 mm deck, both in `exports/cnc/` as DXF (for the cutter) plus
  STEP and STL. See the [cut sheet](exports/renders/cut_sheet.png).
- **Skin:** PETG or ASA, one colour, for the shells, sleeves and cups; PETG-CF or PA-CF for the feet, which the
  motors' screws clamp; PETG for the camera cradle, the VTX tray and the capacitor cradle; TPU 95A for the belly pad,
  battery mat, grommet, USB plugs and receiver tubes.
- Every file in `exports/print/` is already laid on the bed in its print orientation, as STL, 3MF and
  STEP. Every part fits a 180 x 180 bed.
- Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle.
- The belly pad (11.5 g of TPU) and the mat (5.0 g) print fine at 20-30 % infill.

## Assembly

1. **The holders.** Drop an M3 nyloc nut into each of the two pockets in the camera cradle and in the VTX tray. Screw
   both, and the capacitor cradle, to the plate from below with M2×8.
2. **The stack.** Solder the battery lead to the ESC first, with **no XT60 on it yet**. Push the four M3×28 bolts up through
   the plate and lock each one with its thin nut. Press the silicone grommets into both boards. Then the ESC, a
   1 mm nylon washer on each bolt, the FC, and shims until the pile on each nut is 17.6 mm high (with the boards
   modelled here: 0.5 mm of shims). Screw the four 7 mm hex standoffs on with a drop of medium threadlocker until their
   tops are 27.0 mm above the plate: there the deck sits. Lead the battery lead up behind the boards.
3. The capacitor into its cradle, zip tie. The VTX into its tray, strap. The camera into its cradle; the side
   screws go in now.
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

> [!CAUTION]
> Props off whenever you work on the bench. Never power a 2.5 W VTX without an antenna, and never at
> full power on the ground. Treat LiPo packs with respect, and check your local rules (video power
> included) before you fly.

## Rebuild it

Everything is regenerated from the Python in `src/pearl/`:

```bash
uv sync
uv run --frozen pearl check      # skeleton, joints, printed parts, skin: about 15 minutes
uv run --frozen pearl analyse    # wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run --frozen pearl export   # without the variable: everything but the .FCStd
xvfb-run -a uv run --frozen pearl render
uv run --frozen pearl all
xvfb-run -a uv run --frozen pytest -q
```

## What is in `exports/`

```
exports/
  cnc/        DXF + STEP + STL of the plate (5 mm) and the deck (2 mm)
  print/      stl/, 3mf/, step/: every printed part, laid out in its print orientation
  assembly/   pearl_frame.*, pearl_complete.*, Pearl-5inch.FCStd (FreeCAD 1.1)
  analysis/   studies.json / .txt
  renders/    every picture
  GALLERY.md  the picture gallery
  manifest.json
```

## Honest caveats

- **"SpeedyBee F407":** no such model that I could find; the model takes the F405 V4 / BLS 55A.
- **Rush Tank Max Solo:** the size comes from a seller, not the maker. Test-fit the VTX before printing
  the tray.
- **Mass:** about 245 g with the skin and its screws (99.7 + 35 + at most 110.1). A typical open 5" weighs
  110-130 g. The pad (11.5 g of TPU) and the mat (5.0 g) can be printed at 20-30 % infill.
- **Heat:** a 2.5 W VTX is shut inside the shell. The grille and the slot under it feed its fan, but
  there is no thermal calculation. Do not run 2.5 W on the ground.
- **No battery strap is modelled.** The checks cover the pack's box, not what holds it down.
- **The joints are checked as geometry, not as strength.** Nothing here has been printed, pulled or flown. Least
  certain are the belly pad's TPU clips, the thread the M2 screws cut in plastic, and how the feet's floors hold the
  motor screws' preload when hot.
- **The arms' first mode** is an open defect, 153 Hz against a 250 Hz target: see [above](#the-arms-ring-too-low).
- The numbers are statics. Printability is checked geometrically, not on a printer.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd and the
renders): [CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
