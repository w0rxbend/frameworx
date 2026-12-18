# Swift 7"

**A 7-inch long-range quad in a camera-drone suit: faceted graphite, orange sleeves, a light bar across
the nose, and not one millimetre of carbon edge on show.**

![Swift 7", assembled, from the front](exports/renders/hero.png)

Inside, it is the carbon skeleton of [Droplet 7"](../droplet/), a little wider. Outside, it is a graphite
faceted skin with a flat top, orange arm sleeves, a light bar under the camera window and four short TPU
landing legs. Every check passes: skeleton **29/29**, printed parts **15/15** (each **7/7**), no clashes
between printed parts, skin **3/3**. Tests: **10 passed**.

Swift is named after the bird: fast, low, sharp-winged. It is the heaviest frame in the frameworx
collection to build (that skin is a lot of lofted geometry), and the most thoroughly argued with.

## At a glance

| | |
|---|---|
| Class | 7" long range, camera-drone styling, part of the Shell Line |
| Wheelbase | 290 mm (the smallest round size whose props clear the body) |
| Props | 7" (177.8 mm), 27.3 mm between tips, skeleton 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3, sized for SpeedyBee F405 V4 + BLS 55A class |
| Skeleton | one 5 mm carbon plate (body, four tapered arms, motor pads) + a 2 mm carbon deck on four standoffs |
| Arms | fully stressed taper, 24 mm at the body to 14 mm at the motor |
| Carbon mass | 128.6 g carbon (plate 119.9 + deck 8.7) + 4.3 g aluminium standoffs |
| Printed skin | 15 part designs, 32 pieces (30 in the assembly), ≤ 157.1 g if printed solid |
| Video | analog VTX inside (Rush Tank Max Solo class), **one** SMA pigtail, **one** lollipop antenna |
| Camera | analog 19-22 mm inside the nose, 20-45° tilt |
| Battery | on the deck: 6S2P 21700 Li-ion or 6S 2200-3000 mAh LiPo (45 × 80 × 45 envelope) |
| Stance | four TPU landing legs; the belly rides 12 mm above the ground |
| Checks | skeleton 29/29, printed parts 15/15 (7/7 each), no clashes, skin 3/3, pytest 10 passed |

## What it is

- Wheelbase **290 mm**, props **7"**, motors **2806.5** (slots for 16 × 16 and 19 × 19).
- Skeleton: a **5 mm** plate (body, arms, motor pads) plus a **2 mm** deck on four standoffs through the
  30.5 stack.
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
| FC | 42 × 40 × 8 | SpeedyBee F405 V4: 41.6 × 39.4 × 7.8, 30.5 | high |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | SpeedyBee BLS 55A: 45.6 × 44 × 8.1 | high |
| Rush Tank Max Solo | 25 × 41 × 12 | seller listing only: ~40 × 24 × 10.5; plus its fan | **medium** |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera | high |
| ELRS receiver | 18 × 13 × 4 + 2 antenna tubes | typical | medium |
| Capacitor | Ø13 × 27 | 1000 µF 35 V / 680 µF 50 V, Ø12.5 × 25 | high |
| VTX antenna | stem 30, head Ø26 × 12 | a typical lollipop | medium |
| LED strip | 24 × 5 × 2.2 | WS2812-2020, 4 LEDs, 5 mm wide, on tape | medium |
| Battery | 45 × 80 × 45 | 6S2P 21700 Li-ion or 6S 2200-3000 mAh LiPo | medium |

**"SpeedyBee F407" does not exist** (I could not find any such model). The frame is sized for an
F405 V4 / BLS 55A class stack instead.

**Rush Tank Max Solo:** I found no manufacturer drawing; the size comes from a seller. It lies in a printed
tray on four M2 screws and is held by a strap. **Test-fit your own VTX before you print the tray.**

**LED strip:** in the model it is only a bounding box. A strip wider than 5 mm will not fit: its top edge
already sits 0.3 mm below where the bottom of the camera sweeps past at 20°.

## Design decisions and why

- **It stands on four TPU landing legs.** Each leg is a hollow 12 mm cone under a motor's foot, held by four
  M2×6 screws from above through the foot's ring. All four stand in one plane (Z = −16.4). The belly is
  12.0 mm higher, the light bar 22.2 mm and the bottom of the camera window 29.3 mm.
- **The leg prints flange-down.** The cone narrows 23° going up, so no supports. The only bridges are the
  floors of the four blind screw holes (~10 mm²).
- **The light pipe is its own part, in clear PETG.** A flange behind the nose's wall plus a tongue through
  the slot, flush with the outside surface. It prints on the flange's back face: no bridges, no overhangs.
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

## What the checks found and fixed

The honest part. The first full run found three failures, and a few more things got fixed along the way:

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
  plate's outline (as on Stingray). The edge is covered at 1172/1176 points instead of 1158/1176.
- **The VTX moved 0.5 mm forward** (Y = −45.5). The low faceted tail, walled to its true thickness, came
  closer to the VTX's top back corners than it should. The tray moves with the VTX; the plate's holes stay
  the same.
- **The light pipe's 3MF:** OCCT's mesh at 0.02 mm tolerance had a broken triangle. The export now also
  tries 0.01 and 0.05 mm. Same geometry.

![From below: the belly and the four landing legs](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen swift check`, everything passes:

- **Skeleton 29/29:** every part is one valid solid; every bolt has its hole; the props clear each other
  (27.3 mm between tips) and the skeleton stays 2.5 mm outside every disc; the lollipop is clear of every
  disc; the FC, ESC, receiver, VTX, the camera's 20-45° sweep, the battery, the capacitor and the LED strip
  all fit; the LED strip is clear of the camera's sweep; the narrowest carbon web is 2.50 mm on the plate
  (limit 2.0) and 3.47 mm on the deck; mass 128.7 g carbon + 4.3 g standoffs (limit 140 g; measured on
  the solids, so it differs from the manifest's 128.6 g of plate + deck by rounding).
- **Printed parts 15/15**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs; lies on a flat face; fits a 180 mm bed; prints without
  support within its declared limits; no more than the allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Skin 3/3:**
  - the plate's edge is covered at **1172/1176** points (limit 97 %); the 4 uncovered points sit on the
    body's sides near Y = −10.4, two per side, on the upper and lower skirts (the same 4 as in the run
    before);
  - the side walls, by exact line cuts: top shell **1.35 mm**, belly **1.26 mm** (limit 1.15);
  - it stands on its 4 legs (all at −16.4 mm), and everything else is at least 10 mm higher (the lowest is
    the belly, 12.0 mm up).
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **10 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

On a quiet machine the full check took 43 minutes and the test suite 38. With a dozen other frame builds
fighting it for the same 16 cores, `swift all` took 2 h 19 min and pytest 2 h 11 min. The skin is slow on
purpose: every shell is lofted, cut and boolean-checked against everything it covers.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang; the check allows +3 mm² over the number
in the table.

| Part | Bridges, mm² | Overhang, mm² | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 230 | the ceiling's flat terraces; the edges of the camera window, the grille and the SMA boss |
| `shell_belly` | 0 | 20 | — |
| `sleeve_top` | 1600 | 40 | the wire channel's ceiling, a 14.6-24.6 mm span |
| `sleeve_bottom` | 1780 | 40 | the face under the arm, the same span |
| `pod_top` | 155 | 20 | the 1.1 mm ring over the motor pad, the end of the wire channel |
| `pod_foot` | 0 | 20 | — |
| `leg` | 12 | 0 | the floors of the four blind screw holes |
| `light_pipe` | 0 | 0 | — |
| `vtx_tray` | 120 | 10 | the floor over the fan's slot |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel |
| `rx_tube` | 30 | 40 | the collar (it prints tip-down) |
| `camera_cradle` | 3 | 5 | — |
| `camera_shim`, `belly_pad`, `battery_pad` | 0 | 0 | — |

The skin's limits are the same as Droplet's. Only `leg` and `light_pipe` are new.

Thin-wall share: `shell_top` and `shell_belly` may have up to 6 % (the ray test reads the cut edges of
holes as thin; the true walls are measured separately, see above), everything else up to 2 %.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (plate 119.9 + deck 8.7) | 128.6 |
| Standoffs (aluminium) | 4.3 |
| Skin and TPU, if printed solid | ≤ 157.1 |

Of that, PETG/ASA is ≤ 106.1 g (including the 0.9 g light pipe) and TPU ≤ 51.0 g (including the two camera
shims, which are not in the assembly). The heaviest TPU parts are the belly pad at 20.6 g and the four legs
at 4.9 g each. At a real 20-40 % infill the printed mass will be lower.

## Parts

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG/ASA, graphite | 1 | standing on its rim |
| `shell_belly` | PETG/ASA, graphite | 1 | sole-down |
| `sleeve_top` | PETG/ASA, **orange** | 4 | on its rim |
| `sleeve_bottom` | PETG/ASA, graphite | 4 | on its rim |
| `pod_top`, `pod_foot` | PETG/ASA, graphite | 4 + 4 | on the rim |
| `leg` | TPU 95A, black | 4 | flange-down |
| `light_pipe` | PETG, **clear** | 1 | on the flange's back face |
| `camera_cradle`, `vtx_tray`, `cap_cradle` | PETG | 1 + 1 + 1 | flat |
| `camera_shim` | TPU 95A | 2 | only for a 19 mm camera |
| `belly_pad`, `battery_pad` | TPU 95A, black | 1 + 1 | flat |
| `rx_tube` | TPU 95A, black | 2 | tip-down |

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
  legs, the pads, the RX tubes and the camera shims.

## Assembly

1. Motors onto the plate. The camera and capacitor cradles and the VTX tray go on with M2 screws from below.
2. Deck standoffs through the stack. The capacitor into its cradle, zip tie. The VTX into its tray, strap.
3. The camera into its cradle; the side screws go in now (a 19 mm camera with the shims).
4. The light pipe from inside into the nose's slot, glued along the flange. The LED strip on tape behind it.
5. From below: the feet, the bottom sleeves, the belly, the pad (glued). The legs: 4× M2×6 through each
   foot's ring.
6. The SMA pigtail through the boss in the tail. The RX antennas into the tubes, the tubes into the tail.
7. From above: the cups, the orange sleeves (wires into the channel), the top shell. The deck onto the
   standoffs. The mat onto the deck.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo packs (and
> Li-ion packs) in a fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX
> lives in a closed body: do not run it at full power on the ground. Check your local rules for long-range
> and beyond-line-of-sight flying before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/swift/`. From this directory:

```sh
uv sync --frozen
uv run --frozen swift check          # skeleton, printed parts, skin: about 40 minutes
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
  M2×6 screws hold less well in TPU than in PETG: do not overtighten.
- **Bridges** are computed from the geometry. Not yet proven on a printer.
- **VTX heat** inside the closed body: there is no thermal analysis. Do not run full power on the ground.
- **The arms** are statics (an Euler-Bernoulli beam), not a test to destruction.

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
