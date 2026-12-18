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

The pictures help: `exports/renders/parts/` shows each part alone, `exports/renders/installed/` shows it in place on the quad, and Swan includes a `print_plate.png` of its two structural parts as they sit on the bed.

## Bed size

Every part on every frame is checked against a **180 x 180 mm** bed. If your printer has that much, everything fits. The longest prints, from the manifests, are Longbow's side fairings (169.6 mm), the Tigerbee 7" LR skirts (166.7 mm) and the Shell Line bellies and top shells (about 148 mm).

## Materials

| Material | Where | Why |
|---|---|---|
| **TPU 95A** | engine-frame kits (side panels, mounts, guards, feet), Shell Line pads, legs, tubes and shims, Swan's bumpers, Apex's body | it bends instead of breaking, and a snap-on part can be pushed over a standoff |
| **PETG or ASA** | Shell Line shells, sleeves, cups, feet, cradles; Raptor's turret; Orb's cargo plate and release | rigid, holds a shape and a screw. ASA if the quad lives in the sun |
| **Clear PETG** | Swift's light pipe; Apex's tail light (clear TPU works too) | it has to let light through |
| **PA-CF** | Swan's unibody and canopy | the only fully structural print: stiff and strong along the print lines (E = 4.2 GPa, 60 MPa in its calculation). PETG-CF works and is about 30 % softer |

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

- PETG or ASA for the shells, sleeves, cups, feet and cradles; TPU 95A for the belly pad, battery mat, receiver tubes, camera shims and (on Swift) the legs.
- Shells are about 1.3 mm thick and keep a 0.3 mm gap to the carbon.
- Each shell prints **standing on its rim** on the parting line; the belly prints sole-down.
- The heaviest TPU part is the belly pad (14 g on Pebble, 19.2 g on Stingray, 20.6 g on Swift, printed solid). Printing it at 20 to 30 % infill gives mass back.
- Two-colour frames swap spools, not files: Stingray's teal motor cups, Swift's orange top sleeves.

### Swan's PA-CF structure

- **Dry the PA-CF first: 8 hours at 80 °C**, or it loses strength.
- Hardened 0.4 mm nozzle (carbon fibre eats brass).
- Unibody flat on its floor: 4 walls, 40 to 60 % infill.
- Canopy on its rim, part-cooling fan at full for the bridges.

## Two test prints before the whole kit

> [!TIP]
> **Engine frames:** print one `wire_clip` and one side panel (or skirt) first. They tell you whether your TPU grips a 5 mm standoff and the arm. Too tight or too loose? Change `FIT` or `CLIP_BORE` in `frames/stinger/src/stinger/accessories/kit.py`, re-export, reprint.
>
> **Shell Line:** print one `sleeve_top` first. Its wire-channel ceiling has the longest bridges on the quad (up to 24.6 mm on Swift). If it sags, tune your bridge settings before you commit to a 100 g shell.

## Bridges are budgeted

Each printed part has an allowance for flat bridges (`ceilings` or `bridges`) and for sloped overhang (`overhang`), in mm². The check measures the part's mesh lying on the bed and fails if it exceeds the allowance by more than 3 mm². The allowances are written next to each part in its module and tabulated in the Shell Line READMEs, for example (Swift):

| Part | Bridge allowance, mm² | Overhang allowance, mm² | Where the bridge is |
|---|---:|---:|---|
| `leg` | 12 | 0 | the floors of the four blind screw holes |
| `vtx_tray` | 120 | 10 | the floor over the fan's slot |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel |
| `rx_tube` | 30 | 40 | the collar (it prints tip-down) |
| `camera_shim`, `belly_pad`, `battery_pad` | 0 | 0 | none |

So if your slicer shows support where the README says none, something changed: check that the part was not rotated.

## Masses are upper bounds

Printed masses in manifests and READMEs are **volume x density, printed solid** (PETG 1.27 g/cm³, TPU 1.21 g/cm³). Real parts at 20 to 40 % infill are lighter. Each frame's README carries a "Mass" table you can compare a scale against.

## Fitting heat-set inserts, nuts and glue

The frames avoid inserts and glue where they can. Where they do use them, the README says so in its assembly section. A few examples:

- Orb's cargo plate holds 21 captive M3 nuts on a 15 mm grid.
- Swift's light pipe goes in from inside and is glued along its flange; Shell Line belly pads are glued into their window.
- The Tiger Line's composite and LED side panels take a cut 1.5 mm insert held by 1.4 mm TPU lips (Tiger Beetle README).

Next: put it all together in [Assembly](assembly.md).
