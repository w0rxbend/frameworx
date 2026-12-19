# Checks and analysis

What `check` measures, what `analyse` calculates, how to read a report, and, just as important, what none of it proves. Every check is a function that measures geometry and returns a row: a name, a pass or fail, and a detail with the number behind it.

## The rule

> No file goes to a CNC shop or a printer unless every check passed.

Engine frames record the result in `manifest.json` (`all_checks_passed`) and `export` exits non-zero if anything failed. Standalone frames' `all` stops before exporting. CI runs every check on every pull request that touches a frame (see [CI/CD](../project/ci-cd.md)).

## Reading a report

A check run prints one line per check, grouped by part, then a total per group and a verdict. From a real Stinger run:

```
PASS  wheelbase: 225.000 mm
PASS  prop tips clear each other: 46.5 mm side to side, 10.6 mm front to rear
PASS  plate_bottom: one valid solid: 1 solid(s), 18826 mm3
...
56/56 checks passed
PASS  side_panel_right: rests on a flat face: 302 mm2 on the bed
PASS  side_panel_right: fits a 180 mm bed: 20.7 x 134.7 x 27.7 mm
PASS  side_panel_right: prints without supports: 51 mm2 of bridge (allowed 72), 8 mm2 of overhang (allowed 10)
PASS  side_panel_right: no walls under 0.9 mm: 0.5% of the surface, thinnest ray 0.36 mm (walls are designed at 1.6 mm or more)
PASS  side_panel_right: USB gate reaches past the flight controller: gate to Z 28.4, FC Z 20.0-27.8
...
PASS  no two installed accessories overlap: none
1/1 checks passed
ALL CHECKS PASSED
```

How to read a line:

| Piece | Example | Meaning |
|---|---|---|
| Verdict | `PASS` / `FAIL` | the only thing CI looks at |
| Subject | `side_panel_right:` | the part (absent for whole-frame checks) |
| Claim | `prints without supports` | what must be true, in plain words |
| Detail | `51 mm2 of bridge (allowed 72)` | the measurement, and the limit when there is one |

When a line fails, **the detail is your to-do list.** Overlaps are reported as part pairs with the volume of the intersection (`[('shell_top', 'camera', 1.7)]` means 1.7 mm³ of the top shell is inside the camera's sweep). Webs report the narrowest value and often where it is. Mass reports both components.

> [!TIP]
> A detail like `0.02 mm3` is not noise to ignore. Droplet's first pass found a 0.02 mm³ touch between the camera cradle and the nose; the fix (lowering the camera axis 0.6 mm) also cured a 1.7 mm³ graze elsewhere. Small overlaps are usually two parts that will rub in real life.

## Frame checks

### On the Stinger engine

Every engine frame runs these (Stinger's count is 56; designs add their own and reach 85 on Raptor):

| Check | What is measured | Limit |
|---|---|---|
| wheelbase | motor-to-motor diagonal | equals the design's number |
| prop tips clear each other | the gap between neighbouring prop discs, side and front-rear | more than 6 mm |
| one valid solid (each part) | solid count and OCCT validity | exactly 1, valid |
| no two frame parts overlap | boolean intersection of every pair | none |
| bolt passes every layer (each axis) | an M3 pin through every layer it must clamp: stack, inner and outer arm bolts, standoffs, braces, plus designs' extra axes | the hole is clear in each layer |
| standoffs seated | each standoff sits on its plate and under the next | |
| prop body N mm outside the disc (each motor) | the frame against each prop's keep-out disc | 2.5 mm on Stinger |
| gear fits (ESC, FC, VTX 20 x 20, VTX 30.5, camera tilt range, mini camera, battery) | boolean intersection of each envelope with the frame | none |
| narrowest carbon web (each sheet) | the smallest distance between any two edges of a sheet | at least 2.0 mm |
| no corner tighter than R1 (each sheet) | every inside corner of the outline | R1 or larger |
| frame mass under the limit | carbon + standoffs, from volume x density | `design.MASS_LIMIT`, e.g. 130 g on Stinger, 140 g on Dart |

Some frames add checks that only make sense for them: Raptor checks the turret's servo sweep and the companion computer bay, Orb checks the cargo box between its legs, the Tiger Beetle reconstruction turns its tracing fidelity into pass/fail limits.

### On standalone frames

The standalone frames (Shell Line, Armor Line and Specials) write their checks in their own `checks.py`, in the same spirit and with the same row format. Swift's list is representative:

- each skeleton part is one valid solid, and no two overlap;
- every bolt has its hole, walled round: an M3 pin through the bore must touch nothing, and a ring 1.2 mm round it must be material;
- the props clear each other by the minimum tip gap;
- each prop is a set margin outside the skeleton, and clear of the antenna;
- every piece of gear fits: ESC, FC, receiver, VTX, the camera's whole tilt sweep, the battery, the capacitor, the LED strip;
- the LED strip is clear of the camera's sweep;
- each plate's narrowest carbon web;
- skeleton mass under the limit.

The Armor Line's template keeps that list, drops the LED strip, keeps the prop tips at least 25 mm apart, and adds the GPS module and the action camera to the gear that must fit where a frame carries them. Blizzard, Hawk and Fastback add two more: the electronics, battery and motors clear each other, and every arm on the quad is one of the cut files (the left arms turned over). Coral, printed, checks its own way: every screw has its hole with a wall round it, the struts between the web's windows are wide enough to print, the props clear each other by 20 mm, each motor bell spins free, and its printed frame fits the bed, prints without support and keeps its walls.

### Skin checks (Shell Line and Armor Line)

The clad frames add a third group that judges the printed skin as a whole:

| Check | Measured by | Limit | Swift | Stingray |
|---|---|---|---|---|
| the skin hides the plate's edge all round | sample points every 3 mm round the plate's edge, just above and below the parting line: is there skin there? | 97 % | 1172/1176 | 1184/1184 |
| body shells' side walls | exact line cuts through the top shell and belly at fixed probe positions | shell wall minus 0.15 mm | 1.31 / 1.26 mm on Droplet | 1.51 / 1.20 mm |
| stands on its legs | lowest point of each leg, and of everything else | legs level within 0.001 mm; everything else at least 10 mm up (Stingray: 20 mm) | legs at -16.4; window 29.3 mm up | boots at -31.6 |
| stack centre inside the legs | the centre against the quadrilateral of the leg tips | inside | | legs 231 mm apart |

The Armor Line keeps one skin check, the stance: `stands level on 4 landing legs, belly >= 10 mm above ground` (the legs level within 0.001 mm, everything else at least 10 mm above them). Its frames clear that by 12.2 mm (Comet) to 23.5 mm (Griffin). Coral counts its stance among its frame checks: it stands level on its four feet, round the centre; nothing else comes within 3 mm of the ground; the camera stays at least 5 mm up at any tilt; and the prop discs ride at least 40 mm up.

## Printed-part checks

Every printed part, on every frame, runs a common set before its own:

| Check | How | Limit |
|---|---|---|
| one valid solid | solid count and validity | exactly 1 |
| does not cut into the frame | boolean intersection with every carbon part and standoff | none |
| clear of electronics, motors and prop discs | intersection with every gear envelope, except what the part is meant to touch (`holds`) | none |
| rests (lies) on a flat face | area of the downward faces at Z = 0 after laying it on the bed | at least 20 mm² |
| fits a 180 mm bed | footprint after laying it on the bed | 180 x 180 mm (Armor Line: 220 mm; Coral: 256 mm, and it says whether a part also fits 220) |
| prints without supports | on the triangle mesh: flat downward faces (normal Z below -0.985) count as bridge, faces leaning more than 50 degrees from upright count as overhang; anything within 0.3 mm of the bed is ignored | the part's own allowance + 3 mm² (Armor Line: + 5 mm²) |
| no walls under 0.9 mm | 1200 rays shot inwards from random surface points (800 on the Armor Line); the share that hits the far side in less than 0.9 mm | 2 % of the surface by default; per part on shells (5 to 9 % on the Armor Line's) |

Then each part's own checks, such as `USB gate reaches past the flight controller` (Stinger side panel), `the skids are the lowest point` (Stinger brace skid), or `the one lollipop clears every prop disc` (Droplet tail). Finally, **all installed parts together** are checked for clashes with each other.

> [!NOTE]
> Bridge and overhang allowances are honest, not cosmetic. A part that needs a bridge gets an allowance close to what it measures, and the README explains it: Stingray's bottom sleeve allowance went from 1150 to 1800 mm² because the sleeve really bridges 1736 mm² across the arm, and Droplet's sleeve had always done the same.

## Analysis

`analyse` answers "why this number?" for the decisions that cannot be pass/fail.

### Standalone frames

`<cli> analyse` prints the studies; `<cli> export` writes the same tables to `exports/analysis/` (`studies.txt` and `studies.json`; Longbow: `arm_study.txt`):

| Study | Frames | Question |
|---|---|---|
| wheelbase | Shell Line, Apex, Longbow, Blizzard | the smallest round wheelbase at which the props clear the body (with margin) |
| arm | all standalone frames | taper against full-width and parallel arms: mass, stiffness, load, frequency (Armor Line: also the same taper at 5 mm) |
| layout | Armor Line (not Blizzard), Coral | the layout, wheelbase and smallest prop tip gap; Hawk and Fastback add the body clearance to the nearest prop disc (Coral: tip gaps of 20, 27.5 and 35 mm, a wide X and a stretched X compared) |
| bridges | Shell Line | bridge and overhang areas of every printed part, against their allowances |
| truss | Swan | flat planks, solid arms and trusses at equal mass |
| T-beam and layers | Coral | flat planks, a plan truss and the T-beam at equal strength; the layer bonds in the web, the chord and the feet |
| box beam | Longbow | solid arms against skins, spacers and boxes (`arm_study.txt`) |

Swift's wheelbase study, as an example of the format: at each candidate wheelbase, the clearance between each prop disc and the body, and the smallest one that clears it.

### Engine frames

`<cli> analyse` runs the beam model for the design's arm and, if `gmsh` and `scikit-fem` import, the finite-element model, and writes `exports/analysis/analysis.json` plus two stress plots (`stress_vertical.png`, `stress_side.png`). The methods, their assumptions and every frame's numbers are on [Arm engineering](arm-engineering.md).

Orb adds a separate aerodynamics study, `uv run --frozen python -m orb.aero`: how much of each prop disc the carbon shadows (4.9 %), how far out the airflow is undisturbed (88.1 mm radius), body drag at 15 m/s (1.1 N), and hover power at 1.5 to 2.5 kg.

## Tests

The tests (`frames/<slug>/tests/`) pin down the properties that must stay true across refactors. Typical names say what they guard:

- `test_every_frame_check_passes`, `test_accessory(acc)`, `test_no_accessory_clashes`: the checks, as tests;
- `test_dxf_holds_only_arcs_and_lines`, `test_dxf_is_reproducible`: the cut files are clean and byte-stable;
- `test_stl_is_a_closed_mesh_resting_on_the_bed`, `test_carbon_stl_is_a_closed_flat_part`: the meshes are watertight;
- `test_wheelbase_is_the_smallest_round_size_whose_props_clear_the_body`, `test_taper_is_as_strong_up_as_a_full_width_arm_and_lighter`, `test_shell_inner_profile_never_leans_in_faster_than_45_deg`: the design decisions in this documentation, as assertions;
- `test_mirrored_panels_are_mirror_images`, `test_arms_are_two_shapes_mirrored`: symmetry is not left to chance.

Test counts collected by `pytest --collect-only`:

| Line | Frame | Tests |
|---|---|---:|
| Shell Line | Pebble | 8 |
|  | Pearl | 8 |
|  | Droplet | 9 |
|  | Stingray | 10 |
|  | Swift | 10 |
| Armor Line | Griffin | 32 |
|  | Badger | 32 |
|  | Mirage | 31 |
|  | Vulcan | 31 |
|  | Blizzard | 15 |
|  | Hawk | 16 |
|  | Fastback | 16 |
|  | Comet | 18 |
|  | Eagle | 18 |
|  | Valkyrie | 18 |
| Stinger Line | Stinger | 26 |
|  | Hornet | 17 |
|  | Dart | 20 |
|  | Raptor | 30 |
|  | Orb | 25 |
| Tiger Line | Tiger Beetle | 24 |
|  | Tigerbee | 26 |
|  | Tiger Beetle V2 | 26 |
|  | Tigerbee 7" LR | 26 |
| Specials | Swan | 13 |
|  | Coral | 32 |
|  | Apex | 50 |
|  | Longbow | 62 |

## What the checks do not prove

> [!WARNING]
> Read this part before you trust a green run with a battery.
>
> - **Nothing here has flown.** As the frame READMEs state, none of these frames has been cut, printed or flown yet. The checks prove the geometry is consistent; they do not prove it survives a crash.
> - **Envelopes are only as good as their sources.** If your VTX is 2 mm bigger than the published size, the fit check passed on the wrong box.
> - **Printability is measured, not printed.** Bridges and overhangs are computed from the mesh. Your printer, your filament and your cooling decide the rest.
> - **Strength is statics.** Beam and FEA results compare designs reliably; absolute numbers depend on the real carbon (450 to 850 MPa) and on fibre direction.
> - **Heat is not modelled.** No frame has a thermal model, and the Shell Line and the Armor Line enclose their VTX.
> - **Vibration is estimated, not checked.** No check compares an arm's natural frequency with motor rpm. The engine frames have an FEA frequency, the standalone frames a beam-model estimate at most, and the Armor Line's (137 to 206 Hz) is low enough to matter: see [The Armor Line](the-armor-line.md#why-they-are-built-to-take-hits).

The fastest way to make the checks better is a build report: see [Contributing](../../CONTRIBUTING.md).
