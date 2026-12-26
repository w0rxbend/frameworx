# Pebble 5"

**A carbon skeleton in a pebble-smooth printed skin: one parting line, zero supports, and hardly a
screw in sight.**

![Pebble 5", assembled, from the front](exports/renders/hero.png)

Pebble is the first fully clad frame of the frameworx Shell Line: a 5-inch quad whose carbon lives on
the inside. Its successor, [Pearl 5"](../pearl/), takes the same skin and sizes it around specific
hardware. Every picture in the [gallery](exports/GALLERY.md) is rendered straight from the code.

> [!WARNING]
> **Open defect: the arms ring too low.** Their first bending mode is **159 Hz** by calculation, and the target is
> 250 Hz. This revision accepts the miss and does not fix it. `pebble check` prints it as `OPEN`, apart from the checks
> that pass: see [the arms ring too low](#the-arms-ring-too-low).

## At a glance

| | |
|---|---|
| Props | 5.1" (129.5 mm), 29.6 mm between tips |
| Wheelbase | 225 mm, true X |
| Motors | 2207 / 2306, 16 x 16 M3 |
| Skeleton | 5 mm plate (body, four arms, motor pads) and a 2 mm deck on four standoffs, screwed to the ends of the stack's bolts |
| Arms | tapered 20 -> 12 mm, fully stressed |
| Carbon | 88.7 g |
| Hardware | 34 g of screws, nuts, washers and standoffs, [listed below](#hardware) |
| Skin | PETG/ASA 81.1 g + TPU 17.2 g (98.3 g at most, if printed solid) |
| Stack | 30.5 M3: ESC, FC, receiver |
| Video | "lite"-class digital VTX (25 x 25) in the tail, 19 mm camera, 20-45° tilt |
| Battery | 6S 1100-1300 mAh (up to 35 x 75 x 35) on the deck, one 20 mm strap |
| Print bed | every part fits a 180 x 180 bed |
| Arm first mode | **159 Hz, target 250 Hz: missed**; a prop shakes it once per turn at 9,516 rpm, about hover speed |
| Verified | 36/36 frame checks, 16/16 joint checks, 14/14 printed parts (7/7 each, 8/8 for the ones printed more than once), 40 tests passed; **1 open defect**: the arms' first mode |

## What it is

A 5" frame with a carbon skeleton wholly dressed in a printed skin. From the outside all you see is a
smooth white pebble with a single parting line, slim arm sleeves and motor cups. Carbon shows on top in
exactly one place: the flat deck, lying flush with the shell like a glass inlay. Underneath sits a soft
grey pad. With the battery on, the screws you see from above are two small ones at each motor and one on each side
of the nose. Every wire runs inside.

It is a standalone project. The generator of shells that print without supports grows an idea first
tried on [Swan 3.5"](../swan/); the renders, checks and exports run on the same in-house tooling as the
earlier frames.

![No electronics: just the skin](exports/renders/skin.png)

### The idea behind the style

Think of a phone case made of two halves. The carbon plate is the phone's frame; the skin is two shells
that meet in the middle of its thickness with a 0.3 mm gap. Outside you get one calm surface in one
colour, the way a phone's back is one colour, while the carbon does the structural work where nobody
has to look at it.

## Design decisions, and why

### One parting line

**The short version:** every printed part sits on the mid-plane of the carbon plate (Z = 2.5 mm). The
upper parts sit on it from above, the lower ones from below. So there is only one horizontal line all
the way round the quad, and the edge of the carbon hides under skirts on both sides.

| Part | Material | Qty | Prints | What it does |
|---|---|---:|---|---|
| `shell_top` | PETG/ASA | 1 | standing on its rim | the cocoon over the stack: camera window, a row of vent holes over the ESC, a rebate for the deck |
| `shell_belly` | PETG/ASA | 1 | sole-down | flat sole, 45° chamfer, skirt up to the plate; a window for the pad, four bosses for its screws |
| `sleeve_top_a`, `sleeve_top_b` | PETG/ASA | 2 + 2 | standing on its rim | the sleeve over each arm, with a channel inside for the motor wires |
| `sleeve_bottom_a`, `sleeve_bottom_b` | PETG/ASA | 2 + 2 | standing on its rim | the sleeve under each arm |
| `pod_top` | PETG/ASA | 4 | standing on its rim | the cup round each motor's base |
| `pod_foot` | PETG-CF or PA-CF | 4 | foot-down | the foot under each motor, clamped by the motor's own screws: 45° chamfer, open recesses for the screws, a hole up to the shaft's clip |
| `camera_cradle` | PETG | 1 | flat | the camera's cradle on the plate's nose; it holds the front belly screws' nuts |
| `vtx_seat` | PETG | 1 | flat | lifts the air unit over the rear belly screws' nuts and lets air under it |
| `belly_pad` | TPU 95A | 1 | flat | the pad in the belly window: clips in, with pockets for the screw heads |
| `battery_pad` | TPU 95A | 1 | flat | the battery's grip mat on the deck |
| `lead_grommet` | TPU 95A | 1 | flat | lines the battery lead's slot in the deck |
| `usb_plug` | TPU 95A | 2 | outside down | closes the USB window in each flank |

The quad stands level on five points: the belly pad and the four feet share one plane (Z = -4.4 mm).

![Exploded: the skin lifts off up and down from the parting line](exports/renders/frame_exploded.png)

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

### The shells print without supports

**The short version:** every cross-section of a shell is a straight skirt over the plate's edge, then a
superellipse up to the crest. The inside is the largest outline that still leaves a 1.3 mm wall and
never leans inwards faster than 45° going up. Ceilings are flat terraces, which means bridges.

- **Top:** 1464 mm² of bridges (the ceiling terraces) and 81 mm² of overhang (the upper edges of the
  camera window, the USB windows, the camera screws' ports and the vent holes). It prints standing on its rim.
- **Belly:** it started life as a dome, and next to the pad's window it grew an 8 mm wide ledge, which
  prints badly. So the belly became a **flat sole with a 45° chamfer**, just like the feet. Its only
  bridges are the seats of its four screws (92 mm²); overhang 0 mm².
- **Sleeves:** the ceiling over each arm is a real bridge between two walls, 20.6 mm wide (937 mm² in
  each top sleeve, 1028 mm² in each lower one).

### The deck follows the top of the cocoon

The deck is not a rectangle. Its outline is the flat top of the shell at Z = 32 mm, moved 1.8 mm
inwards. It drops into a rebate flush with the shell and clamps the shell down with four screws into the
standoffs on top of the stack. The first version had a rectangular deck that poked out of the shell at the tail; the
thin-wall check caught it.

### Why a 225 mm wheelbase

**The short version:** 225 mm is the smallest round size at which the prop discs stay off the shell's
outline.

| Wheelbase | Prop tip gap | Shell to prop disc |
|---:|---:|---:|
| 211.4 | 20.0 | -5.4 (overlaps) |
| 220 | 26.1 | -1.4 (overlaps) |
| **225** | **29.6** | **+0.9** |
| 230 | 33.1 | +3.3 |

The margin is measured conservatively: the shell's widest outline, at any height.

### Equal-strength arms

The plate is 5 mm carbon; each arm narrows from 20 to 12 mm along with the bending moment.

| Arm | g | Stiffness up, N/mm | Load up, N | Load sideways, N |
|---|---:|---:|---:|---:|
| straight 12 mm | 7.3 | 46 | 382 | 917 |
| straight 20 mm | 12.2 | 78 | 637 | 2548 |
| tapered, 4 mm thick | 6.6 | 30 | 408 | 1225 |
| **tapered 20 -> 12, 5 mm (Pebble)** | **8.3** | **59** | **637** | **1531** |

Vertically it is exactly as strong as a full 20 mm arm, at 32 % less mass. Sideways it is weaker than
the full arm (1531 against 2548 N). The model is an Euler-Bernoulli beam, E = 60 GPa, 600 MPa.
**Not verified by a physical test.** The full table, with side stiffness and the first natural
frequency, is in [`exports/analysis/studies.txt`](exports/analysis/studies.txt).

### The arms ring too low

The arm table loads the arm with a bare motor and prop, and gives 188 Hz. With everything that really rides out
there, the same model says **159 Hz**. The target is 250 Hz, so **this frame misses it**.

`at the tip: motor, prop, nut 40.0 + pad 4.7 + cup, foot 6.7 + screws 3.8 = 55.2 g; sleeves along the arm 8.0 g`

A prop shakes its arm once per turn, so this mode is crossed at **9,516 rpm**. A 5.1" prop hovers at about
9,126 to 13,473 rpm (152-225 Hz): an estimate from its static thrust, for an assumed 0.65-0.85 kg all-up
and a thrust coefficient of 0.12-0.20, not a measurement. The mode lies at the slow end of that range. Every spool-up
crosses it, and a light build may hover on it.

The skin adds that mass and no stiffness. Fixing it takes thicker, wider arms or a brace bolted over their roots:
a new skeleton. The decision for this revision is to leave the skeleton alone and keep the miss on record as an open
defect. `pebble check` ends with it, as `OPEN` and not as a pass, and fails if the arm ever drops below the 159 Hz
written down here. Until it is fixed, keep the boards on their grommets, soft-mount the camera, set the filters from a
log, and do not expect jello-free video. The figure is a beam calculation, not a measurement.

## How it is held together

Every joint is in the model, and `uv run --frozen pebble check` tests each one: the hole, the thread, the screw's
length, its seat, room for its head and a straight path for its driver. A part without screws is shaken 0.6 mm
in six directions and must run into something every time. Every printed piece (25 of them) has to trace
a chain of joints back to the carbon.

| Joint | How it holds |
|---|---|
| Motor foot (`pod_foot`) | clamped between the motor's own four M3 x 10 screws and the carbon, through a 1.5 mm floor, with a washer under each head. |
| Motor cup (`pod_top`) | two M2 x 6 screws from above, through its lugs into the foot |
| Arm sleeves | two prints of each, A for the front right and rear left arms, B for the other two. Trapped: at the motor end between the cup's lip and the foot's shelf, at the body end inside the shells |
| Belly shell | four M3 x 12 screws from below, through the plate, into nyloc nuts that wait in pockets in the camera cradle and the VTX seat |
| Top shell | trapped under the deck's edge; four M3 x 5 screws pull the deck down onto the stack's posts |
| Stack | four M3 x 25 bolts from below. Each one passes the plate, a thin nut that locks it to the carbon, the ESC, a 0.5 mm nylon washer, the FC and shims, and ends in a 10 mm hex standoff that clamps the boards on their grommets and carries the deck. [The clamp depends on your boards' height](#the-clamp-depends-on-your-boards) |
| Belly pad | clips over the belly's window and into two slots in the plate. No glue: pull it out by hand |
| Battery mat | contact adhesive on the deck |
| Battery lead | leaves the shell behind the pack through a slot in the deck, lined by a TPU grommet |
| VTX | four M2 x 14 screws from below, through the plate and the seat, into the air unit |

### Hardware

The motors, the electronics and the strap are not in this list. Each M2 screw cuts its own
thread in the plastic; the camera's and the VTX's go into threads the maker put there.

| What | Qty | g | Where |
|---|---:|---:|---|
| M2 x 5 pan head screw | 2 | 0.4 | camera |
| M2 x 6 pan head screw | 8 | 1.9 | cup |
| M2 x 8 pan head screw | 2 | 0.6 | camera |
| M2 x 14 pan head screw | 4 | 1.6 | vtx |
| M3 x 5 button head screw | 4 | 1.9 | stack |
| M3 x 10 button head screw | 16 | 11.2 | motor |
| M3 x 12 button head screw | 4 | 3.2 | belly |
| M3 x 25 button head screw | 4 | 5.5 | stack |
| M3 nyloc nut | 4 | 2.4 | belly |
| M3 washer, 7 mm | 16 | 2 | motor |
| contact adhesive | - | - | battery_pad |
| M3 thin nut, 2.4 mm (locks each stack bolt to the plate) | 4 | 1.4 | stack |
| M3 nylon washer, 0.5 mm (between the boards) | 4 | 0 | stack |
| M3 shim, 3 x 6 mm, DIN 988, 0.1 mm (on the FC; pick them to your own boards) | 4 | 0.1 | stack |
| M3 x 10 mm aluminium hex standoff, 5 mm across flats | 4 | 1.8 | stack |

That is 34 g in all, standoffs included.

### The clamp depends on your boards

A bolt does not clamp a board at its overall height. It clamps the silicone grommet in the board's hole, which also
soft-mounts it. The standoffs carry the deck, so their height is fixed, and what lies under them has to fill the
space exactly:

| Between the lock nut and the standoff | mm | Where the number comes from |
|---|---:|---|
| the ESC, at its grommets | 6.0 | assumed: no board is named for this frame |
| nylon washer | 0.5 | |
| the FC, at its grommets | 6.0 | assumed |
| shims, 3 x 6 mm, DIN 988 | 0.1 | they come in 0.1, 0.2, 0.3 and 0.5 mm |
| **together** | **12.6** | the check fails on any gap over 0.02 mm |

**Measure your own boards** and pick shims to reach 12.6 mm. A stack that is already taller than that without shims
does not fit. The thickness of the bare circuit board is not published and does not matter here: the grommet grips it.
How firmly the soft grommets hold is not proven.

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
| Camera tilt | nothing: its side screws pass through the shell's side holes |
| The camera and the boards | the battery, the deck, the top shell |

One thing is not solved. The deck stays on the battery lead for good: once its XT60 is soldered on, the plug (16.4 x 8.6 mm) does not pass the
deck's slot (12 x 7.4 mm) or the grommet in it. Lay the deck beside the frame on its lead, or unsolder the plug.

## What changed in this revision

| Fault | Before | Now |
|---|---|---|
| Nothing held the lower skin | the belly and the feet could drop straight off; the README only said to glue in the pad | clamped, screwed or trapped, as in the table above |
| The battery lead had no way out | its slot lay under the mat and the pack | a slot behind the pack, with a clear 10 mm path from the ESC |
| Nothing clamped the stack | no spacer and no nut in any list, and an M3 head under the deck's separate posts would have cut 9 to 11 mm³ into the lower sleeves | the boards are clamped from the lock nut to the standoff with no gap, on their grommets, and the same four bolts carry the deck; the standoffs are hex, so a spanner holds them |
| Routine jobs meant a strip-down | motor screws behind the foot, no USB opening, a glued pad | see [Getting at things](#getting-at-things) |
| The assembly files were wrong | `pebble_frame.step` and `pebble_complete.step` had the deck and the standoffs moved twice, so the deck floated over the frame | every part sits where the model has it, and a test compares them |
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
  arms' openings, where there is no wall to measure. They are now at y = -55, -5, 5 and 50. The limit is still 1.15 mm.
- **The thin-wall check** shoots 40,000 rays into each part instead of 1,200, at the same limits. With 1,200 the share of
  thin surface was only good to 0.7 points, so one shell could pass or fail with its triangulation. The top shell has
  4.9 % of its surface under 0.9 mm, against a limit of 6 %.
- **STL and 3MF files** are now written from one mesh, and only if it is sound: every edge shared by two triangles, no
  triangle without area, and a volume within 1 % of the solid's. The skin's meshes had micron cracks where two faces
  meet; they are welded shut first, and a test covers both ways: a crack closes, a real hole does not. Triangles without
  area are turned away, and the mesh is twice as fine as before: at 0.02 mm the top shell was 1.4 % off in volume.
  The two assembly STLs are for looking at, not for printing: touching parts share faces there.
- **The STEP files** wrote the top shell's whole outer surface out again for each of its 60 patches, and that surface
  carried over a thousand knots along every section. Now each patch has only its own piece, and the loft drops every
  knot it can lose without moving the surface by more than 0.002 mm; tests hold both, and the size of the file.
- **The belly's wall at the nose and tail** was thinner than drawn, because its inside was only shifted sideways. It
  now follows the true normal, as on Droplet. The share of thin samples fell from 6.4 % to 3.4 % (5000 samples).

These print limits moved, because the parts grew features. All the others are as they were:

| Part | Bridges, mm² | Overhang, mm² | Why |
|---|---:|---:|---|
| `belly_pad` | 0 -> 90 | 0 | the undersides of its clips: steps of 0.5 and 1.25 mm |
| `camera_cradle` | 3 -> 38 | 5 | the roofs of its two nut pockets |
| `lead_grommet` | 40 | 0 | new part: the lip under the deck |
| `pod_foot` | 0 -> 190 | 20 | the floor the motor's screws clamp and the shelf under the sleeve |
| `shell_belly` | 0 -> 95 | 20 | the seats of its four screws |
| `usb_plug` | 12 | 0 | new part: the beads behind the wall |
| `vtx_seat` | 40 | 0 | new part: the roofs of two nut pockets |

## What the checks found earlier, and what passes today

The model is not finished until the checks pass, and the design moved because of them:

- **The belly's ledge.** The first belly was a dome; next to the pad's window it formed an 8 mm wide
  ledge, which is spaghetti territory on a printer. The belly became a flat sole with a 45° chamfer:
  no bridges and almost no overhang at the time.
- **The rectangular deck.** The first deck was a plain rectangle and stuck out of the shell at the
  tail. The thin-wall check caught it; the deck now follows the shell's own flat top.

What passes today:

- Skeleton: **36/36** (`uv run --frozen pebble check`):
  - every bolt has its hole, with a wall of carbon round it;
  - props at least 2.5 mm off the carbon, 29.6 mm between tips;
  - all of the electronics and the battery lead fit, the camera through its whole 20-45° tilt;
  - the narrowest carbon web is 2.40 mm (limit 2.0);
  - mass under 100 g.
- Joints: **16/16**: 44 screw positions, 13 trapped parts, 25 printed pieces traced back to the carbon.
- Printed parts: **14/14**, each passing 7/7, or 8/8 if it is printed more than once:
  - it does not cut into the carbon or the standoffs;
  - it stays clear of the electronics and the prop discs;
  - it lies on a flat face and fits the bed;
  - it prints without supports within its declared limits;
  - walls are at least 0.9 mm.
- The printed parts do not intersect each other.
- The skin hides the edge of the plate: 1017 of 1030 sample points. The other 13 land in the 0.3 mm
  seams between parts.
- The body shells' side walls, measured by exact line cuts: top 1.32 mm, belly 1.26 mm.
- Tests: **40 passed** (`xvfb-run -a uv run --frozen pytest -q`). Lint: `ruff` is clean.

## Printing and cutting

- **Carbon:** two parts, both in `exports/cnc/` as DXF (for the cutter) plus STEP and STL: the 5 mm
  plate and the 2 mm deck. See the [cut sheet](exports/renders/cut_sheet.png).
- **Skin:** PETG or ASA, one colour, for the shells, sleeves and cups. The feet are PETG-CF or PA-CF, because the
  motors' screws clamp them. The camera cradle and the VTX seat are PETG. The soft parts (belly pad, battery mat,
  grommet and USB plugs) are TPU 95A.
- Every file in `exports/print/` is already laid on the bed in its print orientation, as STL, 3MF and
  STEP. Every part fits a 180 x 180 bed.
- Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle.
- The belly pad (10.9 g of TPU) prints fine at 20 % infill if you want some mass back.

![Every printed part](exports/renders/accessories.png)

## Assembly

1. **The holders.** Drop an M3 nyloc nut into each of the two pockets in the camera cradle and in the VTX seat. Screw
   the cradle to the plate from below with M2×8. Stand the air unit on its seat and fix both with M2×14 from below.
2. **The stack.** Solder the battery lead to the ESC first, with **no XT60 on it yet**. Push the four M3×25 bolts up through
   the plate and lock each one with its thin nut. Press the silicone grommets into both boards. Then the ESC, a
   0.5 mm nylon washer on each bolt, the FC, and shims until the pile on each nut is 12.6 mm high (with the boards
   modelled here: 0.1 mm of shims). Screw the four 10 mm hex standoffs on with a drop of medium threadlocker until their
   tops are 25.0 mm above the plate: there the deck sits. Lead the battery lead up behind the boards.
3. The camera into its cradle, loosely: its side screws can wait until the shell is on.
4. **The motors.** Lay the lower sleeve (A on the front right and rear left arms, B on the
   other two) and the foot under the arm, the motor on top, and run four M3×10 screws with
   washers up through the foot and the plate. Check that they do not touch the windings: they reach about 3 mm
   into the motor. Put each motor's wires along its arm.
5. **The belly:** four M3×12 screws from below, into the waiting nuts. Clip the belly pad in.
6. The USB plugs into the top shell's windows. The receiver's antennas stay inside, above the deck's level and away
   from the plate: PETG lets radio through, carbon does not.
7. **From above:** the top sleeves over the wires (A and B as below), then the cups: two M2×6 each, into the foot. The top shell. The camera's two
   side screws go in through the shell.
   Push the grommet into the deck's tail slot, pull the battery lead's two wires through it, and screw the deck to the
   standoffs with four M3×5. **Solder the XT60 on last**: it does not pass the slot.
8. Glue the mat to the deck, its holes over the deck's screws. The pack on top, the strap through the deck's two slots, the XT60
    behind it.
9. After the first two or three packs, tighten the motor screws again: they clamp a printed floor, and plastic
    settles.

You also need one 20 mm strap for the battery. The screws are [listed above](#hardware).

> [!CAUTION]
> Props off whenever you work on the bench, treat LiPo packs with respect (charge on a fireproof
> surface, never puncture or over-discharge them), and check your local rules before you fly.

## Rebuild it

Everything is regenerated from the Python in `src/pebble/`:

```bash
uv sync
uv run --frozen pebble check      # skeleton, joints, printed parts, skin: about 15 minutes
uv run --frozen pebble analyse    # wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run --frozen pebble export   # without the variable: everything but the .FCStd
xvfb-run -a uv run --frozen pebble render
uv run --frozen pebble all
xvfb-run -a uv run --frozen pytest -q
```

## What is in `exports/`

```
exports/
  cnc/        DXF + STEP + STL of the plate (5 mm) and the deck (2 mm)
  print/      stl/, 3mf/, step/: every printed part, laid out in its print orientation
  assembly/   pebble_frame.*, pebble_complete.*, Pebble-5inch.FCStd (FreeCAD 1.1)
  analysis/   studies.json / .txt
  renders/    every picture
  GALLERY.md  the picture gallery
  manifest.json
```

## Honest caveats

- **Mass.** The clad frame comes to about 221 g at most: 88.7 g of carbon, 34 g of screws, nuts and
  standoffs, and up to 98.3 g of skin if printed solid. A typical open 5" frame weighs 110-130 g. That is the price of the
  looks and the protection. The belly pad (10.9 g of TPU) can be printed at 20 % infill.
- **Heat.** The ESC and the VTX live inside a closed shell. There is a row of vents over the ESC and a
  slot in the deck, but no thermal calculation. Watch the VTX temperature on the first flights.
- **Radio.** Antennas inside the plastic are a recommendation, not a measured result.
- **No battery strap is modelled.** The checks cover the pack's box, not what holds it down.
- **The joints are checked as geometry, not as strength.** Nothing here has been printed, pulled or flown. Least
  certain are the belly pad's TPU clips, the thread the M2 screws cut in plastic, and how the feet's floors hold the
  motor screws' preload when hot.
- **The arms' first mode** is an open defect, 159 Hz against a 250 Hz target: see [above](#the-arms-ring-too-low).
- **The VTX's screws.** M2 x 14 suits an air unit with M2 threads on a 20 x 20 pattern, open to 3 to 5 mm deep. Check
  yours: too long a screw can hit the board.
- The numbers are statics, not a test rig. Printability is checked geometrically, not on a printer.
- In the renders the sides of the top shell look slightly faceted. That is the render mesh's shading,
  not the model: the STEP is smooth.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd and the
renders): [CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
