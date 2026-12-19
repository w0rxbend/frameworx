# Blizzard 7"

**A 7-inch long-range quad dressed as a spaceplane: an arctic-white faceted orbiter, a black heat-shield
belly, vermilion thermal stripes, a dorsal fin full of navigation gear, and four landing skids. Under all
that, the bones are pure armor: four replaceable 6 mm carbon arms clamped in a carbon sandwich.**

![Blizzard 7", assembled, from the front](exports/renders/hero.png)

Blizzard is the Armor Line at its plainest: the sandwich skeleton, clamp layout and check suite that the
line's shared template generalises with layout and shell switches. Every check passes: skeleton **40/40**, printed parts
**12/12** (each **7/7**), no clashes between printed parts, stance **1/1**. Tests: **15 passed**.

The name fits the look: a white shuttle with a black belly, built for long, cold, uneventful cruises to the
horizon and back.

## At a glance

| | |
|---|---|
| Class | 7" long range, aerospace-orbiter styling, part of the Armor Line |
| Layout | true X |
| Wheelbase | 300 mm (the smallest round size whose props clear the fuselage by 2.5 mm) |
| Props | 7" (177.8 mm), 34.3 mm between tips; the nearest disc stays 2.9 mm off the fuselage |
| Motors | 2806.5 / 2807 (34 mm bell), one slot per corner takes 16 × 16 and 19 × 19 M3 |
| Stack | 30.5 × 30.5 M3 (ESC 46 × 44.5, FC 42 × 40) |
| Skeleton | 2.5 mm bottom plate + four replaceable 6 mm arms + 2 mm clamp plate, 2 mm deck on six M3 standoffs |
| Arms | tapered 25 mm at the clamp to 15 mm at the motor; 882 N up and 2210 N sideways before the carbon gives |
| Carbon mass | 198.7 g carbon (bottom 33.1 + clamp 14.3 + deck 11.1 + arms 2 × 35.3 + 2 × 34.8) + 7.3 g aluminium standoffs |
| Printed shell | 12 part designs, 23 pieces (21 in the assembly), ≤ 176.3 g if printed solid |
| Video | analog VTX in the tail bay (Rush Tank Max Solo class), one SMA, one lollipop antenna on the fin |
| Navigation | M10 GPS in a pocket on top of the dorsal fin |
| Camera | analog 19-22 mm in the nose, 20-45° tilt |
| Battery | on the deck: 6S 2600-3300 mAh LiPo or 6S2P 21700 Li-ion (45 × 85 × 45 envelope) |
| Stance | four TPU orbiter skids; the belly rides 14.0 mm above the ground |
| Checks | skeleton 40/40, printed parts 12/12 (7/7 each), no clashes, stance 1/1, pytest 15 passed |

## What it is

- Wheelbase **300 mm**, a true X, props **7"** (**34.3 mm** between tips), motors **2806.5 / 2807** (slots
  for 16 × 16 and 19 × 19 M3).
- Skeleton: a **2.5 mm** bottom plate, four replaceable **6 mm** arms (their roots fill the clamp plate's
  footprint, each stopping 1 mm short of the centre lines), a **2 mm** clamp plate over the roots and a
  **2 mm** deck on six M3 standoffs.
- Arm strength (Euler-Bernoulli beam, E = 60 GPa, 600 MPa): **882 N** up, **2210 N** sideways, first
  bending mode **149 Hz**, with **16.1 g** of free arm out past the clamp.
- Skin: an arctic-white orbiter fuselage with side louvers, an obsidian heat-shield belly, two vermilion
  thermal stripes, arm fairings that hide the motor wires, TPU motor bumpers and four landing skids
  (belly clearance **14.0 mm**).
- Gear: a 30.5 stack (ESC 46 × 44.5 + FC 42 × 40), an ELRS receiver, a Rush Tank Max Solo class VTX in the
  tail bay on the bottom plate, a **19-22 mm** camera (20-45° tilt), a Ø13 × 27 capacitor, an **M10 GPS**
  and the **SMA lollipop** on the dorsal fin, and a 6S LiPo or 6S2P 21700 pack on the deck.

## The idea behind the style

The brief was a spaceplane, not a drone with stickers. No particular vehicle was copied, only the
character: white top, black belly, hard facets, a fin.

- **Faceted like a heat-shield tile, not rounded like a bar of soap.** Every fuselage section runs a vertical
  skirt at the waist (4.5 mm, or 22 % of the height where that is less), a drafted flank up to a shoulder at
  66 % of the height and 88 % of the width, a bevel, then a flat crown (52 to 88 % of the half width, station
  by station).
- **Widest amidships, tapering clean to both ends.** 73 mm across over the stack: a 36.5 mm half width
  covers the plates' 34 mm, the 0.35 mm gap and the 1.8 mm wall with 0.35 mm to spare. 166.4 mm nose to
  tail, 35.5 mm tall from the waist seam to the deck.
- **The belly is a separate, darker part.** An obsidian tub with a 3.2 mm bevel all round wraps the bottom
  plate from below, like the black underside of an orbiter. A 32 × 132 mm window in its sole keeps every
  screw reachable and lets the VTX fan breathe.
- **Two vermilion stripes** sit flush in grooves along the flanks, just above the waist seam. Changing the
  accent is a spool swap.
- **Five louvers each side** along the ESC and FC, four cooling slots over the VTX in the tail.
- **The dorsal fin** rises behind the battery and carries everything that wants sky: the M10 GPS in a pocket
  on top, the SMA bulkhead raked back 35°, and two receiver-antenna channels splayed out and back.
- **Skids, not legs.** Each motor stands on a tapered TPU pylon with an upturned ski sole, aligned with
  the direction of flight.

![The orbiter shell, without the electronics](exports/renders/skin.png)

## The hardware it is sized for

Every envelope below is modelled and clearance-checked against the skeleton, every printed part, and (new
in this release) every other envelope.

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 × 30.5 mounting; the same envelope Swift uses for an F405 V4 class board |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 × 30.5 mounting, under the FC |
| ELRS receiver | 18 × 13 × 4 | on top of the stack; two antenna channels in the fin |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, in a printed tray on the bottom plate behind the clamp plate |
| Camera | 22 × 22, lens Ø14 | the largest of 19-22 mm; TPU shims for a 19 mm camera; 20-45° tilt |
| Capacitor | Ø13 × 27 | across the frame, in a cradle on the clamp plate ahead of the stack |
| GPS | 25 × 25 × 8 | an M10 module in the fin's top pocket |
| VTX antenna | stem 30, head Ø26 × 12 | a lollipop on the fin's SMA, raked back 35° |
| Battery | 45 × 85 × 45 | 6S 2600-3300 mAh LiPo or 6S2P 21700, on a 2.6 mm TPU pad, two straps |
| Motor screws | M3 heads Ø5.5 × 3 | under the arm, swept along their slots; the landing gear has a pocket for each |

**Test-fit your own VTX before you print its tray**: the Rush Tank Max Solo envelope comes from a seller's
listing, not a manufacturer drawing.

## Design decisions and why

- **Replaceable arms in a sandwich.** Four separate 6 mm arms, each clamped between the 2.5 mm bottom plate
  and the 2 mm clamp plate by two M3 bolts: one through the 30.5 stack, one dedicated bolt 36 mm out along
  the arm. Break an arm, swap an arm; the rest of the quad stays bolted together. Each root fills its
  quarter of the clamp plate's footprint and stops 1 mm short of the centre lines, so neighbouring roots
  never rub.
- **Tall bay.** 28 mm between the clamp plate and the deck holds the ESC, FC and receiver with room for
  wiring. The VTX sits lower, straight on the bottom plate behind the clamp plate, where the bay is 36 mm
  tall from the bottom plate to the deck.
- **Two rear standoffs** at (±15.8, −56) carry the deck's tail; with the four stack standoffs that makes six.
- **The arm is a stress-matched taper.** Full 25 mm width out to the clamp's edge, then a straight taper to
  15 mm at the motor. As strong upward as a full-width 25 mm arm (882 N either way) at two thirds of its
  mass (16.1 g against 23.7 g), and stiffer than the 5 mm version of the same taper (see the study).
- **Everything hangs off one seam.** The fuselage stands on the waist seam (Z = 5.0, 2.5 mm above the
  arms' underside); the belly tub closes up to 0.35 mm below it. Each shell prints standing on that rim
  or on its sole.

### Why 300 mm: the wheelbase study

The props need at least 25 mm between tips, and every prop disc must stay at least 2.5 mm clear of the
fuselage. The study slices the real fuselage at the bottom, middle and top of the props' height band and
measures each slice from every motor axis (from `exports/analysis/studies.txt`):

| Wheelbase, mm | Tip gap, mm | Body clearance, mm |
|---:|---:|---:|
| 284 | 23.0 | −4.3 |
| 290 | 27.3 | −1.6 |
| **300** | **34.3** | **2.9** |
| 304 | 37.2 | 4.8 |
| 312 | 42.8 | 8.4 |

290 mm would put the discs 1.6 mm into the shell. 300 mm is the first round size that clears it with margin.

### The arm study

A 6 mm arm as a cantilever from the clamp's edge to the motor (Euler-Bernoulli, woven carbon, E 60 GPa,
600 MPa, 62 g of motor, prop and bumper at the tip). k is the tip stiffness, F the tip load at which the
arm reaches its strength, f1 the first bending frequency:

| Arm, clamp to motor | Mass, g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
|---|---:|---:|---:|---:|---:|---:|
| uniform 14 mm, 6 mm | 13.3 | 42.7 | 232.7 | 494 | 1153 | 129 |
| uniform 18 mm, 6 mm | 17.1 | 55.0 | 494.6 | 635 | 1906 | 145 |
| uniform 25 mm, 6 mm | 23.7 | 76.3 | 1325.1 | 882 | 3676 | 169 |
| taper 25 -> 15 mm, 5 mm | 13.4 | 33.5 | 436.1 | 613 | 1841 | 114 |
| **taper 25 -> 15 mm, 6 mm (Blizzard)** | **16.1** | **57.8** | **523.3** | **882** | **2210** | **149** |

## What the checks found and fixed

The honest part. The v1.1 pass went looking for trouble, found four real problems and added a check:

- **The rear arms were never cut.** The exporter wrote one arm file, `arm_6mm_x4`: four copies of the front
  arm. But the clamp plate reaches 38.5 mm forward and only 35.5 mm back, so the rear arms have a shorter
  root (50.9 mm² less carbon). A front arm turned round into a rear slot pokes up to 3 mm further back and
  runs straight into the VTX tray (134 mm³ of overlap). Now there are two cut files, `arm_front_6mm_x2` and
  `arm_rear_6mm_x2`, and a new skeleton check proves that every arm on the quad is one of the cut files
  (the left-hand arms are the right-hand plates turned over). The manifest's carbon mass drops from 199.7 g
  to 198.7 g accordingly.
- **The bottom plate's files had the wrong name.** The manifest promised `bottom_plate_2.5mm_x1`, but
  `Path.with_suffix` read ".5mm_x1" as a file extension and wrote `bottom_plate_2.dxf`. The exporter now
  appends suffixes instead, and a test checks that every file the manifest names exists.
- **The wheelbase study measured the wrong thing.** It compared the prop discs with the bottom plate's
  outline, which sits more than 26 mm under the props, and reported negative clearance at every size up to 304 mm,
  including the 300 mm it chose. It now slices the actual fuselage at prop height: 300 mm clears by 2.9 mm,
  and a test holds it to being the smallest round size that does.
- **No FreeCAD document.** The old exports shipped without one: the export only built the `.FCStd` when
  FreeCAD was configured, and FreeCAD under Xvfb can abort with "Could not initialize GLX". The v1.0 fix is
  ported: no GL integration, no thumbnail,
  the old file removed before saving, exit code and stderr recorded in the manifest if it ever fails.
  `Blizzard-7inch.FCStd` now ships with every part in Frame, Accessories and Gear groups, coloured like the
  renders, licensed CERN-OHL-S-2.0 in its own metadata.
- **Gear against gear.** Nothing used to check the electronics against each other. A new check does
  (battery, stack, VTX, GPS, capacitor, motors, the camera's whole tilt sweep): Blizzard was already clean.
- **The skids sat on the motor screw heads.** The round 23 mm pocket on top of each skid did not reach the
  motor's M3 screw heads (Ø5.5 × 3 mm, anywhere along the 16 × 16 to 19 × 19 slots, so up to 16.2 mm from the
  motor's axis): 70.0 mm³ of TPU per skid overlapped them, which the checks could not see. The heads are now
  modelled (`gear.screw_heads`), so every printed part is checked against them, and every skid carries a
  pocket for each head (10.1 g instead of 10.2 g).

![From below: the thermal belly tub and the four landing skids](exports/renders/belly.png)

## Check results (latest run)

`uv run --frozen blizzard check`, everything passes:

- **Skeleton 40/40:** every part is one valid solid and no two overlap; every bolt (stack, clamp, standoffs,
  motors) has its hole with a wall round it; the props clear each other (34.3 mm between tips) and the
  skeleton stays 2.5 mm outside every disc; the lollipop is clear of every disc; the ESC, FC, receiver,
  VTX, the camera's 20-45° sweep, the battery, the capacitor and the GPS all fit the skeleton and clear
  each other; each arm is one of the cut files; the narrowest carbon webs are 3.28 mm (bottom plate),
  2.98 mm (clamp plate), 2.59 mm (deck) and 3.96 mm (both arms), against a 2.0 mm limit; the skeleton
  weighs 198.8 g of carbon plus 7.3 g of standoffs (limit 240 g; measured on the solids, so it differs from
  the manifest's 198.7 g by rounding).
- **Printed parts 12/12**, each **7/7**: one valid solid; does not cut into the carbon; clear of the
  electronics, the motors and the prop discs (plus 2.5 mm); lies on a flat face; fits a 220 mm bed; prints
  without supports within its declared limits; no more than its allowed share of walls under 0.9 mm.
- **No two printed parts clash.**
- **Stance 1/1:** it stands level on its four skids (Z = −18.0) and everything else is at least 10 mm
  higher; the lowest is the belly, 14.0 mm up.
- Tests: `xvfb-run -a uv run --frozen pytest -q`: **15 passed**.
- Lint: `ruff check` and `ruff format --check`: clean.

On this machine the full check takes about 20 seconds, the test suite about 15, the export (with FreeCAD)
about 25 and the renders about 45.

## Print limits, declared honestly

Each printed part declares how much it may bridge and overhang (the check allows 5 mm² over) and what share
of its surface may read thinner than 0.9 mm. Measured values from the latest run:

| Part | Bridges, mm² (limit) | Overhang, mm² (limit) | Thin walls (limit) |
|---|---:|---:|---:|
| `fuselage_top` | 2200 (2300) | 269 (300) | 1.8 % (8 %) |
| `thermal_belly` | 52 (1200) | 0 (120) | 1.1 % (8 %) |
| `thermal_stripe` | 0 (0) | 0 (0) | 2.1 % (6 %) |
| `dorsal_fin` | 0 (120) | 19 (140) | 0.9 % (6 %) |
| `arm_fairing` | 1044 (1800) | 0 (80) | 0.0 % (6 %) |
| `motor_pod` | 144 (200) | 0 (40) | 0.5 % (5 %) |
| `orbiter_skid` | 17 (160) | 11 (80) | 1.0 % (5 %) |
| `camera_cradle` | 1 (10) | 6 (10) | 0.0 % (6 %) |
| `vtx_tray` | 0 (20) | 0 (10) | 2.5 % (6 %) |
| `cap_cradle` | 29 (60) | 0 (60) | 2.0 % (6 %) |
| `camera_shim`, `battery_pad` | 0 (0) | 0 (0) | ≤ 1.0 % (6 %) |

The fuselage's 2200 mm² of bridges are the flat ceilings of its stepped inner bays; the arm fairings' are the
roof of the wire channel. Those are the two to watch on your printer.

## Mass (from `exports/manifest.json`)

| | g |
|---|---:|
| Carbon (bottom 2.5 mm + 4 arms 6 mm + clamp 2 mm + deck 2 mm) | 198.7 |
| Standoffs (6 × aluminium M3) | 7.3 |
| Printed shell and TPU, if printed solid | ≤ 176.3 |

Of the printed mass, PETG/ASA is ≤ 101.0 g and TPU ≤ 75.3 g (including the two camera shims, which are
not in the assembly). The heaviest pieces are the fuselage at 32.3 g and the thermal belly at 17.5 g. At a
real 20-40 % infill the printed mass will be lower.

### Carbon parts (`exports/cnc/`)

| Part | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `bottom_plate` | 2.5 mm | 1 | 33.1 g |
| `clamp_plate` | 2 mm | 1 | 14.3 g |
| `top_deck` | 2 mm | 1 | 11.1 g |
| `arm_front` | 6 mm | 2 | 35.3 g |
| `arm_rear` | 6 mm | 2 | 34.8 g |

## Parts

| Part | What it is | Material | Qty | Mass each, solid | Prints |
|---|---|---|---:|---:|---|
| `fuselage_top` | orbiter upper fuselage | PETG/ASA, white | 1 | 32.3 g | standing on its bottom rim |
| `thermal_belly` | heat-shield belly tub | PETG/ASA, black | 1 | 17.5 g | sole-down |
| `thermal_stripe` | side accent stripe | PETG/ASA, vermilion | 2 | 1.0 g | flat |
| `dorsal_fin` | fin: GPS, SMA, RX channels | PETG/ASA, white | 1 | 8.7 g | on its base |
| `arm_fairing` | arm cover with wire channel | PETG/ASA, white | 4 | 8.7 g | on its rim |
| `motor_pod` | motor bumper cup | TPU 95A, black | 4 | 6.0 g | on its rim |
| `orbiter_skid` | landing skid | TPU 95A, black | 4 | 10.1 g | on its side |
| `camera_cradle` | camera cradle | PETG/ASA | 1 | 1.9 g | flat |
| `camera_shim` | shim for a 19 mm camera | TPU 95A | 2 | 0.3 g | on its face (only for 19 mm cameras) |
| `vtx_tray` | VTX tray | PETG/ASA | 1 | 2.9 g | flat |
| `cap_cradle` | capacitor cradle | PETG/ASA | 1 | 0.9 g | flat |
| `battery_pad` | battery pad | TPU 95A | 1 | 10.3 g | flat |

Every part's notes are in `exports/manifest.json`; each one is pictured on the bed in
`exports/renders/parts/`.

![Exploded: the case lifted off the sandwich](exports/renders/frame_exploded.png)

## Printing and cutting notes

- **Carbon:** cut the 2.5 mm bottom plate, the 2 mm clamp plate, the 2 mm deck, two front arms and two rear
  arms (6 mm) from `exports/cnc/*.dxf`. The STEP and STL files are the same faces, extruded. The left-hand
  arms are the same plates turned over, so two of each file is the whole set.
- **Print files** in `exports/print/` are already turned to their print orientation: STL, 3MF and STEP per
  part. Everything fits a 220 mm bed (the fuselage is 166 mm long).
- **Fit:** every printed part keeps 0.35 mm off the carbon; the case walls are 1.8 mm.
- **No supports** anywhere: every bridge and overhang is in the table above. They were computed from the
  geometry, not proven on a printer, so print one `arm_fairing` first and look at the channel's roof.
- **Materials:** PETG or ASA for the shell and the brackets, TPU 95A for the bumpers, skids, pads and shims.

## Assembly

1. Bottom plate down. Camera cradle (2 × M2) and VTX tray (4 × M2) go on from below.
2. Lay the four arms in, roots together (left arms are the right plates turned over; front and rear are
   different, check the root length). Clamp plate on top; the four stack bolts and the four arm bolts clamp
   the sandwich.
3. Stack standoffs on the clamp plate, rear standoffs on the bottom plate. ESC, FC, receiver. Capacitor into
   its cradle on the clamp plate (4 × M2), zip tie through the tunnel.
4. VTX into its tray. Camera into its cradle (a 19 mm camera with the two shims), side screws M2.
5. Slide each TPU bumper cup up over its motor pad from below (its notch takes the arm), then the motor on
   top. Each skid goes under its pad, around the motor screw heads.
6. Thermal belly from below, then the arm fairings (wires into the channels), the stripes into their grooves
   and the fuselage from above. Deck on the standoffs, battery pad on the deck.
7. GPS into the fin's pocket, the SMA through the fin, the receiver antennas into their channels, fin onto
   the tail behind the battery.

The model seats the skids, the fairings, the case and the fin with 0.35 mm of clearance but does not model
how they are held: plan on a drop of glue, a zip tie or double-sided tape, and test it before you fly.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo (and Li-ion)
> packs in a fire-safe bag, never charge unattended, retire puffy ones. The VTX lives in a closed tail bay:
> do not run it at full power on the ground. Long range and beyond-line-of-sight flying are regulated almost
> everywhere; check your local rules before you go looking for the horizon.

## Rebuild it

Everything is generated from the Python in `src/blizzard/`. From this directory:

```sh
uv sync --frozen
uv run --frozen blizzard check          # skeleton, printed parts, stance: about 20 seconds
uv run --frozen blizzard analyse        # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen blizzard export   # cut, print, assembly files
xvfb-run -a uv run --frozen blizzard render                                          # renders + GALLERY.md
xvfb-run -a uv run --frozen pytest -q
```

`blizzard all` runs check, analyse, export and render in one process. Without `FREECAD_APPRUN` the export
still writes everything except the `.FCStd` document.

## Exports

```
exports/
  cnc/          bottom_plate_2.5mm_x1, clamp_plate_2mm_x1, top_deck_2mm_x1, arm_front_6mm_x2,
                arm_rear_6mm_x2: DXF + STEP + STL
  print/        stl/, 3mf/, step/: every printed part, in its print orientation
  assembly/     blizzard_frame.step/.stl, blizzard_complete.step/.stl, Blizzard-7inch.FCStd
  analysis/     studies.json, studies.txt
  renders/      hero and detail shots, parts/ (each part on the bed), accessories.png (all of them)
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, arm, body clearance, carbon and printed parts with mass and size
```

See [the gallery](exports/GALLERY.md) for every picture.

## Open questions

- **Rush Tank Max Solo:** the envelope comes from a seller's listing. Test-fit it.
- **Bridges** are computed from the geometry, not yet proven on a printer.
- **VTX heat** in the closed tail bay: four top slots and the belly window, but no thermal analysis.
- **The arms** are statics (an Euler-Bernoulli beam), not a crash test. The point of the sandwich is that a
  broken arm is a five-minute swap, not a new frame.
- **Skids:** TPU, 19 mm wide; they will soften a landing, but there is no impact analysis, and no
  fastener is modelled for them (or for the fairings, the case and the fin).

## Licence

Code (`src/`, `tests/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
