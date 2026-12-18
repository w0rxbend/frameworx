# Carbon cutting

How to turn `exports/cnc/` into carbon parts: what is in the files, what to tell the shop, a cut list for every frame, and the cheap test fit that saves you an expensive mistake.

## What is in `exports/cnc/`

Every carbon part comes three ways, made from the same 2D face:

| File | For | Notes |
|---|---|---|
| `.dxf` | the CNC shop | the cut outline, holes and windows; millimetres (`$INSUNITS = 4`); AutoCAD 2013 format (`AC1027`) |
| `.step` | shops that quote from 3D, your own CAD | the extruded part, millimetres, fixed timestamp so it is byte-stable |
| `.stl` | a quick look, a test print | closed mesh |

The DXFs contain **only `LINE`, `ARC` and `CIRCLE` entities**: no splines, no faceted polylines, no text, no dimensions, nothing on extra layers to delete. A test in every frame asserts this (`test_dxf_holds_only_arcs_and_lines`), and another asserts that regenerating the file gives the same bytes.

> [!NOTE]
> The one exception is the [Tiger Beetle reconstruction](../concepts/the-tiger-line.md): its plates and arm keep smooth splines, because that follows the tracing most closely. Most shops accept splines; if yours does not, converting them is a single operation in their CAM software.

### File names tell you the order

| Pattern | Example | Read it as |
|---|---|---|
| `<part>_<t>mm_x<qty>.dxf` | `arm_5mm_x4.dxf` | cut four, 5 mm thick |
| `<part>_<t>mm.dxf` | `plate_bottom_2.5mm.dxf` | cut one, 2.5 mm thick (engine frames drop `_x1`) |
| `<part>_<t>mm_x1.dxf` | `plate_5mm_x1.dxf` | cut one (standalone frames always write the count) |

On frames with four identical arms, the left arms are the right ones turned over. Cut four of the same file.

## What to tell the shop

Copy this into your order. Every line comes from the frames' own design rules:

- **Units: millimetres.** The DXF says so in its header, but say it anyway.
- **Cut the arms along the fibres of the weave.** The strength numbers assume woven 0/90 carbon loaded along a fibre direction; an arm cut at 45 degrees to the weave is several times weaker (Dart README).
- **Inside corners are at least R1**, drawn for a 2 mm router bit. No sharp inside corners anywhere.
- **Holes:** M3 clearance is 3.2 mm, M2 clearance is 2.2 mm. Cut them, do not drill them afterwards.
- **No chamfers or countersinks are needed.**
- **Thicknesses are in the file names.** Each sheet thickness is a separate sheet.

> [!TIP]
> Ask for the edges to be sanded or sealed. It is not a design requirement, but raw carbon edges shed fibres and are rough on hands and wires.

## Cut lists

From each frame's `exports/manifest.json`. Masses are per piece.

### Stinger Line

| Frame | Part | t, mm | Qty | Size, mm | g each |
|---|---|---:|---:|---|---:|
| Stinger 5" | `plate_bottom` | 2.5 | 1 | 89 x 166 | 29.2 |
| | `plate_mid` | 2.0 | 1 | 89 x 77 | 8.7 |
| | `plate_top` | 2.0 | 1 | 66 x 154 | 16.3 |
| | `arm` | 5.0 | 4 | 128 x 32 | 14.6 |
| | `brace` | 2.0 | 2 | 9 x 82 | 1.8 |
| Hornet 5" | `plate_bottom` | 2.5 | 1 | 89 x 174 | 29.6 |
| | `plate_mid` | 2.0 | 1 | 89 x 77 | 9.1 |
| | `plate_top` | 2.0 | 1 | 83 x 155 | 18.4 |
| | `arm` | 5.0 | 4 | 136 x 32 | 15.1 |
| | `brace` | 2.0 | 2 | 15 x 82 | 2.8 |
| Dart 5" | `plate_bottom` | 2.0 | 1 | 100 x 163 | 20.7 |
| | `plate_mid` | 1.5 | 1 | 100 x 163 | 19.6 |
| | `plate_top` | 2.0 | 1 | 66 x 154 | 17.2 |
| | `arm` | 6.0 | 4 | 128 x 32 | 17.6 |
| | `core_nose` | 6.0 | 1 | 48 x 31 | 4.0 |
| | `core_tail` | 6.0 | 1 | 48 x 22 | 3.4 |
| Raptor 7" | `plate_bottom` | 2.0 | 1 | 143 x 283 | 44.6 |
| | `plate_mid` | 1.5 | 1 | 143 x 283 | 45.5 |
| | `plate_top` | 2.0 | 1 | 76 x 268 | 44.4 |
| | `arm` | 8.0 | 4 | 182 x 37 | 36.5 |
| | `brace` | 3.0 | 2 | 12 x 144 | 6.9 |
| | `core_nose` | 8.0 | 1 | 74 x 25 | 10.6 |
| | `core_tail` | 8.0 | 1 | 74 x 36 | 6.3 |
| | `puck` | 8.0 | 4 | 8 x 16 | 1.3 |
| Orb 7" | `plate_bottom` | 2.0 | 1 | 160 x 160 | 45.3 |
| | `plate_mid` | 1.5 | 1 | 160 x 160 | 47.6 |
| | `plate_top` | 2.0 | 1 | 160 x 171 | 50.0 |
| | `arm` | 8.0 | 4 | 192 x 37 | 37.4 |
| | `puck` | 8.0 | 10 | 9.6 x 9.6 | 0.8 |

> [!TIP]
> Cores and pucks are cut from the same stock as the arms (6 or 8 mm). Put them on the arm sheet and you pay for no extra thickness.

### Tiger Line

| Frame | Part | t, mm | Qty | Size, mm | g each |
|---|---|---:|---:|---|---:|
| Tiger Beetle 7" | `plate_bottom` | 2.0 | 1 | 67 x 136 | 16.0 |
| | `plate_camera` | 2.0 | 1 | 66 x 154 | 17.3 |
| | `plate_top` | 2.0 | 1 | 74 x 213 | 31.8 |
| | `arm` | 5.0 | 4 | 170 x 35 | 25.0 |
| Tigerbee 5" | `plate_bottom` | 2.0 | 1 | 106 x 166 | 22.2 |
| | `plate_mid` | 1.5 | 1 | 106 x 166 | 19.8 |
| | `plate_top` | 2.0 | 1 | 66 x 154 | 20.3 |
| | `arm` | 6.0 | 4 | 128 x 32 | 18.9 |
| | `core_nose`, `core_tail` | 6.0 | 1 + 1 | 48 x 34, 48 x 27 | 4.0, 3.5 |
| Tiger Beetle V2 6" HD | `plate_bottom` | 2.0 | 1 | 119 x 181 | 25.4 |
| | `plate_mid` | 1.5 | 1 | 119 x 181 | 23.0 |
| | `plate_top` | 2.0 | 1 | 66 x 168 | 22.6 |
| | `arm` | 6.0 | 4 | 149 x 34 | 23.7 |
| | `core_nose`, `core_tail` | 6.0 | 1 + 1 | 48 x 35, 48 x 27 | 4.1, 3.5 |
| Tigerbee 7" LR | `plate_bottom` | 2.0 | 1 | 134 x 200 | 32.3 |
| | `plate_mid` | 1.5 | 1 | 134 x 200 | 28.2 |
| | `plate_top` | 2.0 | 1 | 63 x 186 | 23.9 |
| | `arm` | 8.0 | 4 | 173 x 37 | 37.3 |
| | `core_nose`, `core_tail` | 8.0 | 1 + 1 | 48 x 38, 48 x 28 | 5.7, 4.8 |

Every Tiger frame also has two optional **side-panel inserts** in `exports/cnc/`: `*_insert_carbon_1.5mm.dxf` (1.5 mm carbon, for the composite panel) and `*_insert_clear_1.5mm.dxf` (1.5 mm clear polycarbonate, for the LED panel, which a laser can cut too). Two of each per frame, only if you want those panels.

### Shell Line

Two parts each. Easy order, easy quote.

| Frame | `plate` (5 mm, x1) | `deck` (2 mm, x1) | Total carbon |
|---|---:|---:|---:|
| Pebble 5" | 81.9 g | 6.7 g | 88.6 g |
| Pearl 5" | 91.0 g | 8.8 g | 99.8 g |
| Droplet 7" | 119.2 g | 8.8 g | 128.0 g |
| Stingray 7" | 119.2 g | 8.9 g | 128.1 g |
| Swift 7" | 119.9 g | 8.7 g | 128.6 g |

The plate's inside corners are larger fillets than the R1 minimum on purpose (2 mm on Swift): the printed skirts have to cover them.

### Specials

| Frame | Part | t, mm | Qty | g each |
|---|---|---:|---:|---:|
| Apex 5" | `plate_bottom` | 2.0 | 1 | 22.4 |
| | `plate_press` | 2.0 | 1 | 17.4 |
| | `plate_top` | 2.0 | 1 | 7.0 |
| | `arm_front` | 6.0 | 2 | 22.2 |
| | `arm_rear` | 6.0 | 2 | 22.0 |
| Longbow 7.5" | `skin_lower` | 2.0 | 1 | 59.3 |
| | `skin_upper` | 2.0 | 1 | 67.5 |
| | `plate_top` | 2.0 | 1 | 25.3 |
| | `web` | 2.0 | 8 | 5.0 |
| Swan 3.5" | none: the frame is printed in PA-CF | | | |

Apex has two arm shapes (front and rear), two of each: the left arm of a pair is the right one turned over. Longbow is a single 2 mm sheet for everything, which makes it the cheapest frame here to order per part.

#### Longbow's box beams need glue

Longbow's eight webs have three 10 mm tabs on each long edge that go into 2.15 mm slots through both skins. Its README's assembly order: glue the eight webs into the lower skin with 30-minute epoxy, lay the upper skin on straight away, clamp it with the six bolts and their spacers, check the frame lies flat, then let the glue set. The glued joint is the model's least-known part: see [Arm engineering](../concepts/arm-engineering.md#long-arms-longbows-box-beam).

## Before you pay for carbon

> [!IMPORTANT]
> The frame READMEs ask for it, and it is the cheapest insurance you can buy: **print the plates in PLA first** and test-fit your actual stack, motors, camera and VTX. The STL in `exports/cnc/` is the plate at its real thickness.

Check against the parts in your hands:

1. Your stack's holes match the plate (30.5 x 30.5 M3 on every frame; Swan uses 20 x 20 M2).
2. Your motors' bolt pattern matches the arm: 16 x 16 M3 on the 5" frames and Tiger Beetle V2; 19 x 19 M3 on Raptor, Orb and Tigerbee 7" LR; slots for both on Droplet, Stingray, Swift and Longbow; 12 x 12 M2 on Swan; and 4 x M3 on a 19 mm circle on the Tiger Beetle reconstruction, so measure yours.
3. Your camera fits between the plates at the tilt you want.
4. On the Tiger Beetle reconstruction only: **measure your own plates** for thickness and the large holes. The scans cannot tell either.

## Safety in the workshop

Carbon dust is not something to breathe. Let the shop do the cutting; if you sand or drill a plate yourself, do it wet, with a mask, and clean up with a damp cloth rather than a brush. More in [Safety](../project/safety.md).
