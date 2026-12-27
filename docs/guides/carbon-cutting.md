# Carbon cutting

How to turn `exports/cnc/` into carbon parts: what is in the files, what to tell the shop, a cut list for every frame, and the cheap test fit that saves you an expensive mistake.

> [!WARNING]
> **Do not cut arms, or plates that carry motors, for the ten Armor frames, Pebble, Pearl, Stingray and Swift yet.** Their motor holes are drawn at the corners of a 16 or 19 mm square; real motors have them on a 16 or 19 mm circle, closer to the axis. The other fourteen frames have the circle. Files from release v1.1.0 or older have the square on every frame but Tiger Beetle 7". The masses in the cut lists below are older than that correction, and Droplet's list still shows its former 5 mm plate: go by each frame's `exports/manifest.json`.

## What is in `exports/cnc/`

Every carbon part comes three ways, made from the same 2D face:

| File | For | Notes |
|---|---|---|
| `.dxf` | the CNC shop | the cut outline, holes and windows; millimetres (`$INSUNITS = 4`); AutoCAD 2013 format (`AC1027`) |
| `.step` | shops that quote from 3D, your own CAD | the extruded part, millimetres, fixed timestamp so it is byte-stable |
| `.stl` | a quick look, a test print | closed mesh |

The DXFs contain **only `LINE`, `ARC` and `CIRCLE` entities**: no splines, no faceted polylines, no text, no dimensions, nothing on extra layers to delete. Tests assert this (`test_dxf_holds_only_arcs_and_lines` on the engine, `test_the_cut_files_hold_lines_and_arcs_only` on the Armor Line), and on the engine another asserts that regenerating the file gives the same bytes.

> [!NOTE]
> The one exception is the [Tiger Beetle reconstruction](../concepts/the-tiger-line.md): its plates and arm keep smooth splines, because that follows the tracing most closely. Most shops accept splines; if yours does not, converting them is a single operation in their CAM software.

### File names tell you the order

| Pattern | Example | Read it as |
|---|---|---|
| `<part>_<t>mm_x<qty>.dxf` | `arm_5mm_x4.dxf` | cut four, 5 mm thick |
| `<part>_<t>mm.dxf` | `plate_bottom_2.5mm.dxf` | cut one, 2.5 mm thick (engine frames drop `_x1`) |
| `<part>_<t>mm_x1.dxf` | `plate_5mm_x1.dxf` | cut one (standalone frames always write the count) |
| `<part>_<t>mm_x<qty>_weave0.dxf` | `arm_8mm_x4_weave0.dxf` | the same, and the fibres must run along the file's X and Y (Armor Line) |

On frames with four identical arms, cut four of the same file. The left arms are the right ones turned over; the Armor Line's arm is symmetric and needs no turning.

## What to tell the shop

Copy this into your order. Every line comes from the frames' own design rules:

- **Units: millimetres.** The DXF says so in its header, but say it anyway.
- **Cut the arms along the fibres of the weave.** The strength numbers assume woven 0/90 carbon loaded along a fibre direction; an arm cut at 45 degrees to the weave is several times weaker (Dart README). On files named `weave0` this means: do not rotate the part on the sheet.
- **Inside corners are at least R1**, drawn for a 2 mm router bit. No sharp inside corners anywhere.
- **Holes:** M3 clearance is 3.2 mm, M2 clearance is 2.2 mm. Cut them, do not drill them afterwards.
- **No chamfers or countersinks are needed.**
- **Thicknesses are in the file names.** Each sheet thickness is a separate sheet. An Armor Line frame needs three: 8 mm for the arms and the core, 4 mm for the clamp plate, 2 mm for the floor and the deck.

> [!TIP]
> Ask for the edges to be sanded or sealed. It is not a design requirement, but raw carbon edges shed fibres and are rough on hands and wires.

## Cut lists

From each frame's `exports/manifest.json`. Masses are per piece.

### Shell Line

Two parts each. Easy order, easy quote.

| Frame | `plate` (5 mm, x1) | `deck` (2 mm, x1) | Total carbon |
|---|---:|---:|---:|
| Pebble 5" | 81.9 g | 6.8 g | 88.7 g |
| Pearl 5" | 91.4 g | 8.3 g | 99.7 g |
| Droplet 7" | 119.6 g | 8.2 g | 127.8 g |
| Stingray 7" | 119.6 g | 8.4 g | 128.0 g |
| Swift 7" | 120.3 g | 8.2 g | 128.5 g |

The plate's inside corners are larger fillets than the R1 minimum on purpose (2 mm on Swift): the printed skirts have to cover them.

### Armor Line

Five files per frame, three stocks: 2, 4 and 8 mm. From 260.8 g of carbon (Comet) to 263.6 g (Eagle).

**The arm is the same on all ten frames:** `arm_8mm_x4_weave0`, 8 mm, four of them, 146 x 36 mm, 36.1 g each. The other four parts, one of each:

| Frame | `floor`, 2 mm | `clamp`, 4 mm | `core`, 8 mm | `deck`, 2 mm | Total with four arms |
|---|---:|---:|---:|---:|---:|
| Griffin 7" | 178 x 178, 41.8 g | 178 x 178, 52.3 g | 54 x 54, 14.7 g | 60 x 80, 9.8 g | 262.8 g |
| Badger 7" | 178 x 178, 41.0 g | 178 x 178, 52.3 g | 54 x 54, 14.7 g | 60 x 80, 9.8 g | 262.1 g |
| Mirage 7" | 179 x 179, 42.2 g | 178 x 178, 52.3 g | 55 x 55, 14.7 g | 60 x 80, 9.9 g | 263.4 g |
| Vulcan 7" | 178 x 178, 41.8 g | 178 x 178, 52.3 g | 54 x 54, 14.7 g | 60 x 80, 9.8 g | 262.9 g |
| Blizzard 7" | 178 x 178, 40.7 g | 178 x 178, 52.3 g | 54 x 54, 14.7 g | 60 x 80, 9.8 g | 261.7 g |
| Hawk 7" | 179 x 179, 40.6 g | 178 x 178, 52.2 g | 55 x 55, 14.7 g | 66 x 80, 10.5 g | 262.4 g |
| Fastback 7" | 179 x 179, 42.1 g | 178 x 178, 52.3 g | 55 x 55, 14.7 g | 60 x 80, 9.9 g | 263.2 g |
| Comet 7" | 178 x 178, 39.8 g | 178 x 178, 52.3 g | 54 x 54, 14.7 g | 60 x 80, 9.8 g | 260.8 g |
| Eagle 7" | 179 x 179, 41.8 g | 178 x 178, 52.2 g | 55 x 55, 14.7 g | 66 x 80, 10.5 g | 263.6 g |
| Valkyrie 7" | 179 x 179, 41.2 g | 178 x 178, 52.2 g | 55 x 55, 14.7 g | 66 x 80, 10.5 g | 263.0 g |

> [!IMPORTANT]
> **`weave0` in the name means the fibres run along X and Y of the file. Do not let the cutter rotate the parts.** The floor, the clamp plate and the core are already turned in their drawings so that their fibres lie along the arms, which is why their outlines look skewed. Turned by 45 degrees for a tighter nest, the arms and plates lose the stiffness the frame depends on.

> [!TIP]
> Order a spare arm or two with the first batch. The arm is symmetric, so one spare fits every corner of every Armor frame.

### Stinger Line

| Frame | Part | t, mm | Qty | Size, mm | g each |
|---|---|---:|---:|---|---:|
| Stinger 5" | `plate_bottom` | 2.5 | 1 | 106 x 166 | 31.6 |
| | `plate_mid` | 2.0 | 1 | 106 x 91 | 9.6 |
| | `plate_top` | 2.0 | 1 | 66 x 162 | 16.7 |
| | `arm` | 5.0 | 4 | 128 x 33 | 16.0 |
| | `brace` | 2.0 | 2 | 9 x 78 | 1.7 |
| Hornet 5" | `plate_bottom` | 2.5 | 1 | 106 x 174 | 30.7 |
| | `plate_mid` | 2.0 | 1 | 106 x 91 | 9.5 |
| | `plate_top` | 2.0 | 1 | 83 x 162 | 18.5 |
| | `arm` | 5.0 | 4 | 136 x 33 | 16.6 |
| | `brace` | 2.0 | 2 | 12 x 78 | 2.4 |
| Dart 5" | `plate_bottom` | 2.0 | 1 | 100 x 163 | 20.7 |
| | `plate_mid` | 1.5 | 1 | 100 x 163 | 19.6 |
| | `plate_top` | 2.0 | 1 | 66 x 162 | 17.7 |
| | `arm` | 6.0 | 4 | 128 x 32 | 17.6 |
| | `core_nose` | 6.0 | 1 | 48 x 31 | 4.0 |
| | `core_tail` | 6.0 | 1 | 48 x 22 | 3.4 |
| Raptor 7" | `plate_bottom` | 2.5 | 1 | 151 x 274 | 69.5 |
| | `plate_mid` | 2.0 | 1 | 151 x 131 | 27.4 |
| | `plate_top` | 2.0 | 1 | 68 x 285 | 35.9 |
| | `arm` | 10.0 | 4 | 150 x 29 | 30.9 |
| | `core` | 10.0 | 1 | 44 x 44 | 12.7 |
| Orb 7" | `plate_bottom` | 2.0 | 1 | 160 x 160 | 46.1 |
| | `plate_mid` | 1.5 | 1 | 160 x 160 | 48.1 |
| | `plate_top` | 2.0 | 1 | 160 x 178 | 50.3 |
| | `arm` | 8.0 | 4 | 192 x 37 | 37.4 |
| | `puck` | 8.0 | 10 | 9.6 x 9.6 | 0.8 |

> [!TIP]
> Cores and pucks are cut from the same stock as the arms (6, 8 or, on Raptor, 10 mm). Put them on the arm sheet and you pay for no extra thickness.

### Tiger Line

| Frame | Part | t, mm | Qty | Size, mm | g each |
|---|---|---:|---:|---|---:|
| Tiger Beetle 7" | `plate_bottom` | 2.0 | 1 | 67 x 136 | 18.3 |
| | `plate_camera` | 2.0 | 1 | 66 x 154 | 18.7 |
| | `plate_top` | 2.0 | 1 | 74 x 213 | 20.8 |
| | `arm` | 5.0 | 4 | 170 x 35 | 20.8 |
| Tigerbee 5" | `plate_bottom` | 2.0 | 1 | 106 x 166 | 22.2 |
| | `plate_mid` | 1.5 | 1 | 106 x 166 | 19.8 |
| | `plate_top` | 2.0 | 1 | 66 x 162 | 20.8 |
| | `arm` | 6.0 | 4 | 128 x 32 | 18.9 |
| | `core_nose`, `core_tail` | 6.0 | 1 + 1 | 48 x 34, 48 x 27 | 4.0, 3.5 |
| Tiger Beetle V2 6" HD | `plate_bottom` | 2.0 | 1 | 119 x 181 | 25.4 |
| | `plate_mid` | 1.5 | 1 | 119 x 181 | 23.0 |
| | `plate_top` | 2.0 | 1 | 66 x 176 | 23.0 |
| | `arm` | 6.0 | 4 | 149 x 34 | 23.7 |
| | `core_nose`, `core_tail` | 6.0 | 1 + 1 | 48 x 35, 48 x 27 | 4.1, 3.5 |
| Tigerbee 7" LR | `plate_bottom` | 2.0 | 1 | 134 x 200 | 32.3 |
| | `plate_mid` | 1.5 | 1 | 134 x 200 | 28.2 |
| | `plate_top` | 2.0 | 1 | 63 x 194 | 24.4 |
| | `arm` | 8.0 | 4 | 173 x 37 | 37.3 |
| | `core_nose`, `core_tail` | 8.0 | 1 + 1 | 48 x 38, 48 x 28 | 5.7, 4.8 |

Every Tiger frame also has two optional **side-panel inserts** in `exports/cnc/`: `*_insert_carbon_1.5mm.dxf` (1.5 mm carbon, for the composite panel) and `*_insert_clear_1.5mm.dxf` (1.5 mm clear polycarbonate, for the LED panel, which a laser can cut too). Two of each per frame, only if you want those panels.

### Specials

| Frame | Part | t, mm | Qty | g each |
|---|---|---:|---:|---:|
| Apex 5" | `plate_bottom` | 2.0 | 1 | 22.4 |
| | `plate_press` | 2.0 | 1 | 17.4 |
| | `plate_top` | 2.0 | 1 | 7.0 |
| | `arm_front` | 6.0 | 2 | 22.2 |
| | `arm_rear` | 6.0 | 2 | 22.0 |
| Longbow 7.5" | `skin_lower` | 2.0 | 1 | 57.9 |
| | `skin_upper` | 2.0 | 1 | 65.4 |
| | `plate_top` | 2.0 | 1 | 25.3 |
| | `web` | 2.0 | 8 | 5.2 |
| Swan 3.5" | none: the frame is printed in PA-CF | | | |
| Coral 5" | none: the frame is printed in PA-CF | | | |

Apex has two arm shapes (front and rear), two of each: the left arm of a pair is the right one turned over. Longbow is a single 2 mm sheet for everything, which makes it the cheapest frame here to order per part.

#### Longbow's box beams need glue

Longbow's eight webs have five 10 mm tabs on each long edge that go into 2.15 mm slots through both skins. Its README's assembly order: glue the eight webs into the lower skin with 30-minute epoxy, lay the upper skin on straight away, clamp it with the six bolts and their spacers, check the frame lies flat, then let the glue set. The glued joint is the model's least-known part: see [Arm engineering](../concepts/arm-engineering.md#long-arms-longbows-box-beam).

## Before you pay for carbon

> [!IMPORTANT]
> The frame READMEs ask for it, and it is the cheapest insurance you can buy: **print the plates in PLA first** and test-fit your actual stack, motors, camera and VTX. The STL in `exports/cnc/` is the plate at its real thickness.

Check against the parts in your hands:

1. Your stack's holes match the plate (30.5 x 30.5 M3 on every frame; Swan uses 20 x 20 M2; Coral's printed frame takes 30.5 x 30.5 on M3 heat-set inserts).
2. Your motors' screw circle matches the arm. Makers write "16 x 16" for a circle of 16 mm diameter, so opposite holes stand 16 mm apart. It is 16 mm (M3) on the 5" frames and Tiger Beetle V2; 19 mm (M3) on Raptor, Orb, Tigerbee 7" LR, Droplet and Tiger Beetle 7"; slots from 16 to 19 mm on Longbow; 12 mm (M2) on Swan. The frames named in the warning above are not corrected yet.
3. Your camera fits between the plates at the tilt you want.
4. On the Tiger Beetle reconstruction only: **measure your own plates** for thickness and the large holes. The scans cannot tell either.

## Safety in the workshop

Carbon dust is not something to breathe. Let the shop do the cutting; if you sand or drill a plate yourself, do it wet, with a mask, and clean up with a damp cloth rather than a brush. More in [Safety](../project/safety.md).
