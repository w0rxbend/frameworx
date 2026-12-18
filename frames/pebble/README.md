# Pebble 5"

**A carbon skeleton in a pebble-smooth printed skin: one parting line, zero supports, and the only
screws you can see hide under the battery.**

![Pebble 5", assembled, from the front](exports/renders/hero.png)

Pebble is the first fully clad frame of the frameworx Shell Line: a 5-inch quad whose carbon lives on
the inside. Its successor, [Pearl 5"](../pearl/), takes the same skin and sizes it around specific
hardware. Every picture in the [gallery](exports/GALLERY.md) is rendered straight from the code.

## At a glance

| | |
|---|---|
| Props | 5.1" (129.5 mm), 29.6 mm between tips |
| Wheelbase | 225 mm, true X |
| Motors | 2207 / 2306, 16 x 16 M3 |
| Skeleton | 5 mm plate (body, four arms, motor pads) and a 2 mm deck on four standoffs |
| Arms | tapered 20 -> 12 mm, fully stressed |
| Carbon | 88.6 g, plus 4.0 g of aluminium standoffs |
| Skin | PETG/ASA 71 g + TPU 17.5 g (88.4 g at most, if printed solid) |
| Stack | 30.5 M3: ESC, FC, receiver |
| Video | "lite"-class digital VTX (25 x 25) in the tail, 19 mm camera, 20-45° tilt |
| Battery | 6S 1100-1300 mAh (35 x 75 x 35) on the deck |
| Print bed | every part fits a 180 x 180 bed |
| Verified | 22/22 frame checks, 9/9 printed parts (7/7 each), 8 tests |

## What it is

A 5" frame with a carbon skeleton wholly dressed in a printed skin. From the outside all you see is a
smooth white pebble with a single parting line, slim arm sleeves and motor cups. Carbon shows on top in
exactly one place: the flat deck, lying flush with the shell like a glass inlay. Underneath sits a soft
grey pad. The only visible screws are on the deck (the battery covers them) and two tiny camera screws
on the sides of the nose. Every wire runs inside.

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
| `shell_belly` | PETG/ASA | 1 | sole-down | flat sole, 45° chamfer, skirt up to the plate; a window for the pad |
| `sleeve_top` | PETG/ASA | 4 | standing on its rim | the sleeve over each arm, with a channel inside for the motor wires |
| `sleeve_bottom` | PETG/ASA | 4 | standing on its rim | the sleeve under each arm |
| `pod_top` | PETG/ASA | 4 | standing on its rim | the cup round each motor's base |
| `pod_foot` | PETG/ASA | 4 | foot-down | the foot under each motor: 45° chamfer, a hole up to the shaft's clip |
| `camera_cradle` | PETG | 1 | flat | the camera's cradle on the plate's nose |
| `belly_pad` | TPU 95A | 1 | flat | the pad in the belly window, with pockets for the screw heads |
| `battery_pad` | TPU 95A | 1 | flat | the battery's grip mat on the deck |

The quad stands level on five points: the belly pad and the four feet share one plane (Z = -4.4 mm).

![Exploded: the skin lifts off up and down from the parting line](exports/renders/frame_exploded.png)

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

### The shells print without supports

**The short version:** every cross-section of a shell is a straight skirt over the plate's edge, then a
superellipse up to the crest. The inside is the largest outline that still leaves a 1.3 mm wall and
never leans inwards faster than 45° going up. Ceilings are flat terraces, which means bridges.

- **Top:** 1470 mm² of bridges (the ceiling terraces) and 69 mm² of overhang (the upper edges of the
  camera window and vent holes). It prints standing on its rim.
- **Belly:** it started life as a dome, and next to the pad's window it grew an 8 mm wide ledge, which
  prints badly. So the belly became a **flat sole with a 45° chamfer**, just like the feet. Bridges 0,
  overhang 0.6 mm².
- **Sleeves:** the ceiling over each arm is a real bridge between two walls, 20.6 mm wide (935 mm² per
  sleeve).

### The deck follows the top of the cocoon

The deck is not a rectangle. Its outline is the flat top of the shell at Z = 32 mm, moved 1.8 mm
inwards. It drops into a rebate flush with the shell and clamps the shell down onto the plate with the
standoff screws. The first version had a rectangular deck that poked out of the shell at the tail; the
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

## What the checks found, and what changed

The model is not finished until the checks pass, and the design moved because of them:

- **The belly's ledge.** The first belly was a dome; next to the pad's window it formed an 8 mm wide
  ledge, which is spaghetti territory on a printer. The belly became a flat sole with a 45° chamfer:
  zero bridges, 0.6 mm² of overhang.
- **The rectangular deck.** The first deck was a plain rectangle and stuck out of the shell at the
  tail. The thin-wall check caught it; the deck now follows the shell's own flat top.

What passes today:

- Skeleton: **22/22** (`uv run --frozen pebble check`):
  - every bolt has its hole, with a wall of carbon round it;
  - props at least 2.5 mm off the carbon, 29.6 mm between tips;
  - all of the electronics fit, the camera through its whole 20-45° tilt;
  - the narrowest carbon web is at least 2.48 mm;
  - mass under 100 g.
- Printed parts: **9/9**, each passing 7/7:
  - it does not cut into the carbon or the standoffs;
  - it stays clear of the electronics and the prop discs;
  - it lies on a flat face and fits the bed;
  - it prints without supports within its declared limits;
  - walls are at least 0.9 mm.
- The printed parts do not intersect each other.
- The skin hides the edge of the plate: 1006 of 1030 sample points. The other 24 land in the 0.3 mm
  seams between parts.
- The body shells' side walls, measured by exact line cuts: top 1.32 mm, belly 1.30 mm.
- Tests: **8 passed** (`xvfb-run -a uv run --frozen pytest -q`). Lint: `ruff` is clean.

## Printing and cutting

- **Carbon:** two parts, both in `exports/cnc/` as DXF (for the cutter) plus STEP and STL: the 5 mm
  plate and the 2 mm deck. See the [cut sheet](exports/renders/cut_sheet.png).
- **Skin:** PETG or ASA, one colour, for the shells, sleeves, cups, feet and the camera cradle. The
  soft parts (belly pad and battery mat) are TPU 95A.
- Every file in `exports/print/` is already laid on the bed in its print orientation, as STL, 3MF and
  STEP. Every part fits a 180 x 180 bed.
- Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle.
- The belly pad (14 g of TPU) prints fine at 20 % infill if you want some mass back.

![Every printed part](exports/renders/accessories.png)

## Assembly

1. Motors onto the plate (M3 from below), motor wires along the arms. Standoffs, the stack, the VTX on
   nylon spacers in the tail, and the camera cradle (2x M2 from below).
2. From below: `pod_foot` onto the motor pads, `sleeve_bottom` under the arms, `shell_belly`, then glue
   the `belly_pad` into its window.
3. From above: `pod_top`, `sleeve_top` (the motor wires go into its channel), `shell_top`. The deck
   goes onto the standoffs and clamps the top shell down.
4. The camera into its cradle; the two M2 side screws go through the shell.
5. VTX and receiver antennas go **inside** the shell's tail: PETG is transparent to radio, carbon is
   not. Keep them above the deck and away from the plate.

> [!CAUTION]
> Props off whenever you work on the bench, treat LiPo packs with respect (charge on a fireproof
> surface, never puncture or over-discharge them), and check your local rules before you fly.

## Rebuild it

Everything is regenerated from the Python in `src/pebble/`:

```bash
uv sync
uv run --frozen pebble check      # skeleton, printed parts, skin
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

- **Mass.** The clad frame comes to about 181 g at most: 88.6 g of carbon, 4 g of standoffs and up to
  88.4 g of skin if printed solid. A typical open 5" frame weighs 110-130 g. That is the price of the
  looks and the protection. The belly pad (14 g of TPU) can be printed at 20 % infill.
- **Heat.** The ESC and the VTX live inside a closed shell. There is a row of vents over the ESC and a
  slot in the deck, but no thermal calculation. Watch the VTX temperature on the first flights.
- **Radio.** Antennas inside the plastic are a recommendation, not a measured result.
- The numbers are statics, not a test rig. Printability is checked geometrically, not on a printer.
- In the renders the sides of the top shell look slightly faceted. That is the render mesh's shading,
  not the model: the STEP is smooth.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd and the
renders): [CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
