# 3D printing

How to print a frameworx kit: which file to load, which material goes where, the settings the parts were modelled for, and the two test prints that tell you whether your printer agrees with the model.

## The files

Everything printable is in `exports/print/`, **already turned onto its print face**:

```
exports/print/
  stl/    one closed mesh per part
  3mf/    the same, for slicers that prefer 3MF
  step/   the exact solid, for your own CAD
```

Load the 3MF or the STL and do not rotate it. The orientation is part of the design: every part was checked to print **without supports** in exactly that pose, and each part's check line says how much bridge and overhang it has (see [Checks and analysis](../concepts/checks-and-analysis.md#printed-part-checks)).

The pictures help: `exports/renders/parts/` shows each part alone, `exports/renders/installed/` shows it in place on the quad (the Armor Line has no `installed/`: its `skin`, `xray`, `fastening` and `frame_exploded` views show the prints in place instead), and Swan and Coral include a `print_plate.png` of their two structural parts as they sit on the bed.

## Bed size

Most frames check every part against a **180 x 180 mm** bed. Two exceptions need more:

| Frames | Bed checked | Largest part |
|---|---|---|
| Shell, Stinger and Tiger Lines, Swan, Apex, Longbow | 180 x 180 mm | Longbow's side fairings (169.6 mm), the Tigerbee 7" LR skirts (166.7 mm), the Shell Line bellies and top shells (about 148 mm) |
| Armor Line | 220 x 220 mm | the canopies, 141 to 160 mm long and up to 126 mm wide (the largest is Valkyrie's, 159.6 x 125.6 mm) |
| Coral | 256 x 256 mm, and each part says whether it also fits 220 | the unibody, 192.6 x 192.6 x 36 mm: it fits 220 |

The Armor Line's parts are checked against 220 mm, but the largest canopy is 159.6 mm long, so a 180 mm printer takes every frame except Coral's unibody.

## Materials

| Material | Where | Why |
|---|---|---|
| **TPU 95A** | engine-frame kits (side panels, mounts, guards, feet), Shell Line pads, legs, tubes, grommets and shims, the Armor Line's boots, VTX tray, saddle and front stops, Swan's bumpers and landing legs, Coral's leg tips, Apex's body | it bends instead of breaking, and a snap-on part can be pushed over a standoff |
| **PETG or ASA** | Shell Line shells, sleeves, cups, cradles; the Armor Line's canopies, tail pods, shrouds and stack trays; Raptor's turret; Orb's cargo plate and release; the `nut_keeper` ring on the engine frames whose stack bolts clamp the arms (all but Raptor) |
| **PETG-CF or PA-CF** | the Shell Line's motor feet (`pod_foot`), Swan's leg clamps, Apex's motor skid plates | these sit in a motor screw's clamp, where plain PETG creeps and TPU lets go | rigid, holds a shape and a screw. ASA if the quad lives in the sun |
| **Clear PETG** | Swift's light pipe; Apex's tail light (clear TPU works too) | it has to let light through |
| **PA-CF** | Swan's unibody and canopy; Coral's unibody, belly and feet; Longbow's `li_ion_tray` | the only fully structural prints: stiff and strong along the print lines (E = 4.2 GPa, 60 MPa in their calculations). PETG-CF works and is about 30 % softer |

> [!IMPORTANT]
> Apex's README makes a point worth repeating everywhere: **PETG looks better, TPU survives.** A PETG body has the gloss and will crack in a crash. Pick deliberately.

## Settings the models assume

The fits are modelled for a **0.4 mm nozzle**. The numbers below come from each frame's README and its print rules (`accessories/kit.py` on the engine, `accessories/base.py` on standalone frames).

### TPU kits on the Stinger engine

- TPU 95A, 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 25 to 40 % infill.
- Walls are at least 1.6 mm (four 0.4 mm lines). Holes carry 0.2 mm of allowance per side.
- Sleeves that slide over a 5 mm standoff during assembly are bored 5.3 mm. Clips that snap onto a finished frame are bored 5.1 mm with a 3.9 mm mouth, so the standoff pushes 1.1 mm of TPU aside on the way in.
- Side panels print **top edge down** (the file is already flipped).

### PETG parts on the engine frames

Raptor's turret and Orb's cargo plate and release: PETG or ASA, 4 perimeters, 40 % infill or more.

### Shell Line skins

- PETG or ASA for the shells, sleeves, cups and cradles; **PETG-CF or PA-CF for the motor feet**, because the motors' screws clamp them; TPU 95A for the belly pad, battery mat, receiver tubes, grommet, USB plugs, camera shims and (on Swift) the legs.
- The sleeves come in two hands, `_a` and `_b`: two prints of each. Keep them apart.
- Shells are about 1.3 mm thick and keep a 0.3 mm gap to the carbon.
- Each shell prints **standing on its rim** on the parting line; the belly prints sole-down.
- The heaviest TPU part is the belly pad (10.9 g on Pebble, 11.6 g on Stingray, 12.2 g on Swift, printed solid). Printing it at 20 to 30 % infill gives mass back.
- Two-colour frames swap spools, not files: Stingray's teal motor cups, Swift's orange top sleeves.

### Armor Line skins

- PETG or ASA for the canopy, the tail pod, the four shrouds and the stack tray; TPU 95A for the boots, the VTX tray, the saddle and the front stops. Two materials, ten designs, 14 pieces on the quad and two spares.
- **Print one shroud, one boot and one front stop first.** Nobody has felt their fit yet. Clip the shroud on an arm, pull it off, swing the boot on and off, then print the rest.
- The canopy and the tail pod print **roof down**, the shrouds standing on their root end, the boots foot down. The files already lie that way.
- The longest bridges are close to their limits: 11.6 of 12 mm in Griffin's canopy, 7.7 of 8 mm in the boot's shelf (TPU). Tune your bridge settings on the small parts first.
- Both front stops stand on about 60 mm² of first layer: use a brim and print slowly.
- Four M3 x 5.7 brass inserts go in from below, flush: a proud one lifts the skin off the floor plate.
- Clearances are drawn in: 0.35 mm between skin and carbon, 0.1 mm where a print locates on carbon or steel.
- All prints together weigh 146 to 159 g solid, the two spare stops included.

### Swan's PA-CF structure

- **Dry the PA-CF first: 8 hours at 80 °C**, or it loses strength.
- Hardened 0.4 mm nozzle (carbon fibre eats brass).
- Unibody flat on its floor: 4 walls, 40 to 60 % infill.
- Canopy on its rim, part-cooling fan at full for the bridges.
- The landing legs are TPU, printed upside down on their flange. Their clamps are PA-CF or PETG-CF, solid, posts up: the motor screws bear on them.

### Coral's PA-CF unibody

Coral's README gives these as recommendations, not yet tested on a printer:

- **Dry the filament first.** Hardened 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 40 % gyroid infill, little or no part cooling, an enclosed printer.
- **The unibody prints upside down, on its flat top** (deck, arms and motor pads on the bed), with supports **off**. Add a 5 mm brim under the feet if they lift.
- Every horizontal plane is then a layer bond, which is why its study checks the layers separately (see [Arm engineering](../concepts/arm-engineering.md#printed-arms-corals-t-beam)).
- **The four feet print lying on their side**, solid, as exported, so the lines run along the leg. They are the part meant to break: print a few spares.
- The TPU parts (leg tips, battery mat, camera shims, antenna tube): 2 to 3 perimeters, slowly (20 to 25 mm/s).
- PETG-CF also works, about 30 % softer.

## Two test prints before the whole kit

> [!TIP]
> **Engine frames:** print one `wire_clip` and one side panel (or skirt) first. They tell you whether your TPU grips a 5 mm standoff and the arm. Too tight or too loose? Change `FIT` or `CLIP_BORE` in `frames/stinger/src/stinger/accessories/kit.py`, re-export, reprint.
>
> **Shell Line:** print one `sleeve_top_a` first. Its wire-channel ceiling has the longest bridges on the quad (up to 24.6 mm on Swift). If it sags, tune your bridge settings before you commit to a 100 g shell.
>
> **Armor Line:** print one `shroud`, one `boot` and one `front_stop`, and try them on an arm and in the canopy's slots before you print the rest.
>
> **Coral:** print one `leg_tip` in TPU and push it onto a foot of a test print, before you spend PA-CF on the unibody.

## Bridges are budgeted

Each printed part has an allowance for flat bridges (`ceilings` or `bridges`) and for sloped overhang (`overhang`), in mm². The check measures the part's mesh lying on the bed and fails if it exceeds the allowance by more than 3 mm². The Armor Line adds a limit on length: no bridge over 12 mm, 8 mm in TPU, measured layer by layer, and nothing that starts in mid air. The allowances are written next to each part in its module and tabulated in the Shell Line READMEs, for example (Swift):

| Part | Bridge allowance, mm² | Overhang allowance, mm² | Where the bridge is |
|---|---:|---:|---|
| `vtx_tray` | 135 | 10 | the strap's slots, the roofs of two nut pockets |
| `belly_pad` | 90 | 0 | the undersides of its clips |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel |
| `rx_tube` | 40 | 40 | the collar and the bead inside the shell (it prints tip-down) |
| `leg`, `camera_shim`, `battery_pad` | 0 | 0 | none |

So if your slicer shows support where the README says none, something changed: check that the part was not rotated.

## Masses are upper bounds

Printed masses in manifests and READMEs are **volume x density, printed solid** (PETG 1.27 g/cm³, TPU 1.21 g/cm³, PA-CF 1.2 g/cm³). Real parts at 20 to 40 % infill are lighter. Each frame's README carries a "Mass" table you can compare a scale against.

## Fitting heat-set inserts, nuts and glue

The frames avoid inserts and glue where they can. Where they do use them, the README says so in its assembly section. A few examples:

- Orb's cargo plate holds 21 captive M3 nuts on a 15 mm grid.
- Coral's stack hangs on four M3 brass heat-set inserts, set with a soldering iron from below; its VTX, camera and belly take M2 self-tapping screws straight into the PA-CF.
- Every Armor frame takes four M3 x 5.7 brass inserts, two in the canopy's nose and two in the tail pod, and its saddle is glued to the carbon deck.
- Swift's light pipe goes in from inside and is glued along its flange. The Shell Line's belly pads clip in without glue, so you can pull them out to reach the stack bolts; its battery mats are glued to the deck.
- The Tiger Line's composite and LED side panels take a cut 1.5 mm insert held by 1.4 mm TPU lips (Tiger Beetle README).

Next: put it all together in [Assembly](assembly.md).
