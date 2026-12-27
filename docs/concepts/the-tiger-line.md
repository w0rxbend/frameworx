# The Tiger Line

How a commercial frame was rebuilt from two pen tracings on A4 paper, measured against them to a few tenths of a millimetre, and then used as the style source for three new frames with entirely new bones.

> [!IMPORTANT]
> "Tiger Beetle" is a commercial 7-inch frame made by a third party. The `tiger-beetle` design in this repository is a **measured reconstruction** traced from the owner's own parts, not an original design. Tigerbee 5", Tigerbee 7" LR and Tiger Beetle V2 6" HD are new designs *in the style of* it. Not affiliated with or endorsed by the maker of the Tiger Beetle frame. No product photos or logos of any brand are included.

## Part one: the reconstruction

![The Tiger Beetle 7" reconstruction](../../frames/tiger-beetle/exports/renders/hero.png)

### From ink to geometry

The owner laid each carbon part on an A4 sheet and ran a red pen round it. The two sheets were scanned at 300 dpi, which is 25.4 / 300 = 0.0847 mm per pixel. The scans live in `frames/tiger-beetle/references/`. `trace.py` turns them into numbers; it never "draws" anything:

```mermaid
flowchart LR
    S[Two A4 scans<br/>300 dpi, red ink] --> I[Separate the red ink<br/>find five tracings]
    I --> M[Material masks<br/>inner edge of the outline,<br/>outer edge of each cut-out]
    M --> X[Mirror axis per plate<br/>best match with its own reflection]
    X --> A[Average<br/>plate + its mirror,<br/>arm tracing 1 + tracing 2]
    A --> SM[Smooth 0.3 mm<br/>keep the 50 % line]
    SM --> H[Measure every round hole]
    H --> J[(data/reconstruction.json)]
    J --> D[model.py<br/>written-down decisions]
    D --> CAD[Plates, arms, assembly,<br/>checks, exports]
```

1. **Ink.** Red is separated from the paper. The five tracings are one camera plate and two tracings of the arm on sheet 1, the bottom plate and the top plate on sheet 2.
2. **Material.** The pen was held against the part, so the part's edge is the *inner* edge of the outline's ink line and the *outer* edge of each cut-out's ink. Double strokes and gaps up to 1.4 mm are closed.
3. **Symmetry.** Each plate's mirror axis is found by making the plate agree best with its own reflection.
4. **Averaging.** A plate's outline is the mean of its left half and its mirrored right half; a cut-out traced on either side exists on both (that is how missed holes came back). The arm was traced twice, once from each face; the two tracings are laid onto each other and averaged. The edge is smoothed by 0.3 mm, the hand's wobble.
5. **Assembly.** Plates stand on their shared stack square; each arm is placed so its two root holes land on the two holes the plates give for them.

Run it yourself with `uv run --frozen tigerbeetle trace` (about 5 minutes).

### How close is it?

The model drawn back onto the scans, black over red:

| Sheet 1 | Sheet 2 |
|---|---|
| ![Model over sheet 1](../../frames/tiger-beetle/exports/renders/overlay_scan_1.png) | ![Model over sheet 2](../../frames/tiger-beetle/exports/renders/overlay_scan_2.png) |

Distance from the model's outline to the nearest ink, from the frame README:

| Part | Mean | 95 % of points within | Worst |
|---|---:|---:|---:|
| Camera plate | 0.06 mm | 0.17 mm | 0.30 mm |
| Arm, tracing 1 | 0.14 mm | 0.57 mm | 1.63 mm |
| Arm, tracing 2 | 0.11 mm | 0.68 mm | 1.02 mm |
| Bottom plate | 0.06 mm | 0.17 mm | 0.42 mm |
| Top deck | 0.05 mm | 0.17 mm | 0.30 mm |

The worst arm points sit at the tips of the root, where the two tracings disagree most. Independent evidence that the parts go together: left and right halves of each plate agree on 95 to 98 % of their area, the two arm tracings on 94 %; the same bolt's holes on different plates differed by at most 0.31 mm before averaging; and the front and the (mirrored) rear placement of the arm put the stack bolt at the same point of the root to within 0.1 mm.

### Decisions on top of the ink

`model.py` holds every decision, written down so it can be checked against the frame in your hands:

| Decision | Why |
|---|---|
| Origin at the centre of the 30.5 stack | the most precise and most important pattern on the frame |
| A hole traced under 3.4 mm is an M3 clearance hole (3.2 mm) | a pen cannot reach the edge of a small hole: M3 holes trace as 2.6 to 2.8 mm |
| A larger hole is its traced size + 0.5 mm | the same pen allowance. **Check it with calipers** |
| Holes on one bolt axis share one position | a bolt has to pass every layer |
| Hole pairs within 0.7 mm of 20 / 25.5 / 30.5 snap to the standard | boards have standard patterns |
| A 3.4 mm notch in the arm root for the stack bolt | as traced, the root's cut-out was 0.4 mm too tight for the bolt |
| Roots trimmed 0.1 mm off the centre line | the left and right roots just touched; factory frames do the same |
| Motor: 4 x M3 on a 19 mm circle | as traced. Neither 16 x 16 nor 19 x 19: **check your motor** |

What the scans cannot tell, and you should measure: **plate thickness** (2 mm assumed, `model.T_PLATE`), **the gap between the camera plate and the top deck** (25 mm assumed, `model.TOP_GAP`), and **the large holes**. In 25 mm with tilt, only a 19 mm camera fits; taller standoffs on your frame would let a 22 mm one in.

### The result

| | |
|---|---|
| Parts | bottom plate, camera plate, top deck (2 mm each), arm 5 mm x 4 |
| Motors | 304.2 mm diagonal; front arms at 33.4 degrees to the X axis, rear arms at 40.2 |
| Standoffs | 6 x 25 mm on the camera plate + 2 x 32 mm at the rear on the bottom plate |
| Carbon | 141.1 g (manifest). Earlier versions said 165 g: the CAD kernel sampled the splined outlines too coarsely when it measured their volume |
| Printed kit | 43 kinds, including five side-panel variants on the same two standoffs and four protection sets (Tiger, Studio, Brutal, Crawler) |
| Checks | 48 frame checks, including the fidelity numbers above as pass/fail limits, and 7 on the kit's screws |

> [!NOTE]
> **Faults of the original are left as they are,** because this is a measured model: an arm does not come out with two bolts (the stack bolt clamps its root too), the camera's lens reaches about 14 mm ahead of the carbon and is the first thing to hit, and the 5 mm arms' strength was not calculated here. The frame's README lists them.

> [!NOTE]
> The reconstruction's DXF files keep smooth splines, because that follows the tracing most closely. Most CNC shops accept splines; if yours wants only arcs and lines, ask them to convert it, a single operation in their CAM software. Every other frame's DXF is arcs, lines and circles only.

## Part two: three new frames in its style

The reconstruction made the frame's character measurable. Three new designs keep that character and fix what the README calls its weak points.

**Kept:** the nose with two ears and a rounded bump between them, the tail ending in two little feet with a notch, the long top deck with a U-shaped camera fork and chevron windows down its length, the diamond window past each motor.

**Changed:**

| | Tiger Beetle (as traced) | Tigerbee 5", V2 6" HD, Tigerbee 7" LR |
|---|---|---|
| Layout | front and rear arms at different angles (33.4 and 40.2 degrees) | one angle front and back: wide X (Tigerbee, V2) or true X (LR) |
| Floor | two plates that only partly overlap | a full-length sandwich: two skins (2 + 1.5 mm) with the arms and nose and tail cores between them, the construction sized in Dart |
| Arms | 5 mm, width by eye | 6 or 8 mm, width following the bending moment, checked by beam model and FEA |
| Standoffs | two lengths on two levels | eight identical ones on one deck |

In code, the style lives in one engine module, `stinger/tiger.py`, and the family's accessories in `stinger/accessories/tiger_*.py`. A design sets `tiger.STYLE` (body half-width, shoulders, ears, bump, feet, tail notch, windows, chevron rows, strap slots) and `tiger.ARM` (root, edge and neck widths) in its `__init__.py`; `tiger.sheets()` does the rest.

### The three, compared

| | [Tigerbee 5"](../../frames/tigerbee/README.md) | [Tiger Beetle V2 6" HD](../../frames/tiger-beetle-v2/README.md) | [Tigerbee 7" LR](../../frames/tigerbee-lr/README.md) |
|---|---|---|---|
| Job | freestyle | digital HD video | long range |
| Layout | wide X, 225 mm | wide X, 265 mm | true X, 315 mm |
| Props | 5.1" | 6" | 7" |
| Arm | 6 mm, 18 to 11 mm, bolt at 40 mm | 6 mm, 20 to 12 mm, bolt at 46 mm | 8 mm, 20 to 12 mm, bolt at 62 mm |
| Standoffs | 8 x M3 x 28 | 8 x M3 x 30 (an air unit with a fan is taller) | 8 x M3 x 30 |
| Carbon | 145.8 g | 173.9 g | 244.6 g |
| Printed kit | 21 kinds, about 79 g installed | 20 kinds, about 75 g | 20 kinds, about 100 g |
| FEA vertical / side load to 600 MPa | 1195 N / 3130 N | 1091 N / 3409 N | 1676 N / 4035 N |
| First natural frequency (FEA) | 457 Hz | 317 Hz | 365 Hz |
| What it fixes | props out of the camera's view, stronger arms for the same mass | a 30 mm tall rear bay with a fan window; HD camera mount; two antennas 70 degrees apart | GPS on a mast 60 mm above the top plate, over the battery and away from the VTX; receiver T antenna on a rear arm |

The V2's README is candid about its margin: 317 Hz is about 19,000 rpm, above a 6" motor's revs in a hover but with a thinner margin than the others; for hard flying with a heavy HD camera, a 7 mm arm buys about a fifth more in the beam model (472 against 392 Hz).

### The side-panel family

All four Tiger frames share a side-panel family: a vented default, honeycomb, armor with raised tiger stripes, a composite (TPU frame plus a 1.5 mm carbon insert with cut stripes) and an LED panel (the same frame plus a clear 1.5 mm polycarbonate insert with a 5 mm LED strip behind it). The inserts are cut, not printed: their DXFs sit in `exports/cnc/` next to the plates.

| Composite | LED |
|---|---|
| ![Composite side panel](../../frames/tiger-beetle/exports/renders/side_composite.png) | ![LED side panel](../../frames/tiger-beetle/exports/renders/side_led.png) |

Next: [Arm engineering](arm-engineering.md), for how those arm sections were chosen.
