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
PASS  plate_bottom: one valid solid: 1 solid(s), 20397 mm3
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
PASS  joint arm_outer: 4 x M3 x 14 button head + nyloc, grip 9.5 mm, 4.5 mm past it
...
29/29 checks passed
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

Every engine frame runs these (Stinger's count is 56; designs add their own and reach 80 on Orb; the dressed-quad checks below come on top):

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

The standalone frames (Shell Line, Armor Line and Specials) write their own checks, in the same spirit and with the same row format. Swift's list is representative:

- each skeleton part is one valid solid, and no two overlap;
- every bolt has its hole, walled round: an M3 pin through the bore must touch nothing, and a ring 1.2 mm round it must be material;
- the props clear each other by the minimum tip gap;
- each prop is a set margin outside the skeleton, and clear of the antenna;
- every piece of gear fits: ESC, FC, receiver, VTX, the camera's whole tilt sweep, the battery, the capacitor, the LED strip;
- the LED strip is clear of the camera's sweep;
- each plate's narrowest carbon web;
- skeleton mass under the limit.

The Armor Line keeps the prop tips at least 25 mm apart and checks much more, [below](#the-whole-aircraft-armor-line). Coral, printed, checks its own way: every screw has its hole with a wall round it, the struts between the web's windows are wide enough to print, the props clear each other by 20 mm, each motor bell spins free, and its printed frame fits the bed, prints without support and keeps its walls.

### Joint checks

A frame that fits together on the screen can still have a screw that is 2 mm too short, a lower shell that nothing holds, or a bolt nobody can reach. Those faults were real: this check group exists because an audit found them on frames that passed everything else.

| Line | What is proven |
|---|---|
| Stinger engine, Tiger Beetle V2, Tigerbee, Tigerbee LR (`dressed.py`, `fastening.py`) | 23 to 37 checks on the dressed quad: every joint's screw length worked out from its grip and thread, no two screws touch, no head reaches the ground, no bolt hole left over, each arm slides out with its bolts undone, the camera's lens is not what hits first, and on the frames with a mast the GPS sees past the battery |
| Tiger Beetle | 7 checks of the kit's own screws |
| Shell Line | 16 or 17 checks: every screw in its hole with enough thread, every trapped part traced back to the carbon, the battery lead's way out, a USB plug's way in |
| Armor Line | the joints are checked on the whole aircraft: no gap in a grip, no plastic between head and thread, a lock on every thread, a path for every key and socket, and what each repair costs in screws |

### Skin checks (Shell Line)

The Shell Line adds a group that judges the printed skin as a whole:

| Check | Measured by | Limit | Swift | Stingray |
|---|---|---|---|---|
| the skin hides the plate's edge all round | sample points every 3 mm round the plate's edge, just above and below the parting line: is there skin there? | 97 % | 1168/1176 | 1180/1184 |
| body shells' side walls | exact line cuts through the top shell and belly at fixed probe positions | shell wall minus 0.15 mm | 1.35 / 1.26 mm | 1.21 / 1.20 mm |
| stands on its legs | lowest point of each leg, and of everything else | legs level within 0.001 mm; everything else at least 10 mm up (Stingray: 20 mm) | legs at -16.4 | boots at -31.6 |

Then it prints what is wrong and stays wrong: the arms' first bending mode, 87 to 159 Hz against a target of 250 Hz, as `OPEN`. An open defect is not a pass and is not counted as one; the check fails only if the arm gets worse. See [the open defect](arm-engineering.md#the-shell-lines-open-defect).

### The whole aircraft (Armor Line)

An Armor frame has no separate skin group. Its 143 or 144 checks (144 with a GPS) run in four steps, each on top of the last:

| Step | What it covers |
|---|---|
| Carbon skeleton | valid solids, webs, inside corners, every hole used, fibres along every arm, one cut file for all four arms, props, mass of carbon and posts at most 270 g |
| Arm module | shroud, boot, bolts, wires, the arm's lowest mode against the hover band, the joint's strength at 2000 N sideways and 600 N up |
| Whole aircraft | clashes, joints, load paths, every job with its limit in screws, the camera's picture, the GPS' sky, openings in the skin, balance, the whole frame's mass (460 g on eight frames, 475 on Hawk, 470 on Valkyrie), printing layer by layer |
| Lists | the shopping list and the joint list say what the solids say |

Coral counts its stance among its frame checks: it stands level on its four feet, round the centre; nothing else comes within 3 mm of the ground; the camera stays at least 5 mm up at any tilt; and the prop discs ride at least 40 mm up.

## Printed-part checks

Every printed part, on every frame, runs a common set before its own:

| Check | How | Limit |
|---|---|---|
| one valid solid | solid count and validity | exactly 1 |
| does not cut into the frame | boolean intersection with every carbon part and standoff | none |
| clear of electronics, motors and prop discs | intersection with every gear envelope, except what the part is meant to touch (`holds`) | none |
| rests (lies) on a flat face | area of the downward faces at Z = 0 after laying it on the bed | at least 20 mm² |
| fits a 180 mm bed | footprint after laying it on the bed | 180 x 180 mm (Armor Line: 220 mm, with at least 60 mm² on the bed; Coral: 256 mm, and it says whether a part also fits 220) |
| prints without supports | on the triangle mesh: flat downward faces (normal Z below -0.985) count as bridge, faces leaning more than 50 degrees from upright count as overhang; anything within 0.3 mm of the bed is ignored | the part's own allowance + 3 mm². The Armor Line also walks through every 0.2 mm layer: nothing starts in mid air, no bridge longer than 12 mm, 8 mm in TPU |
| no walls under 0.9 mm | 1200 rays shot inwards from random surface points (2000 on the Armor Line); the share that hits the far side in less than 0.9 mm | 2 % of the surface by default; up to 6 % on the Shell Line's shells and on the Armor Line's parts, where cut edges read as thin |

Then each part's own checks, such as `USB gate reaches past the flight controller` (Stinger side panel), `the skids are the lowest point` (Stinger brace skid), or `the one lollipop clears every prop disc` (Droplet tail). Finally, **all installed parts together** are checked for clashes with each other.

> [!NOTE]
> Bridge and overhang allowances are honest, not cosmetic. A part that needs a bridge gets an allowance close to what it measures, and the README explains it: Stingray's bottom sleeve allowance went from 1150 to 1800 mm² because the sleeve really bridges 1736 mm² across the arm, and Droplet's sleeve had always done the same.

## Analysis

`analyse` answers "why this number?" for the decisions that cannot be pass/fail.

### Standalone frames

`<cli> analyse` prints the studies; `<cli> export` writes the same tables to `exports/analysis/` (`studies.txt` and `studies.json`; Longbow: `arm_study.txt`):

| Study | Frames | Question |
|---|---|---|
| wheelbase | Shell Line, Apex | the smallest round wheelbase at which the props clear the body (with margin) |
| arm | Shell Line, Specials | taper against full-width and parallel arms: mass, stiffness, load, frequency; on the Shell Line also the first mode with all the arm carries |
| arm and joint | Armor Line | the arm on its root spring: four motions, mode, flex in the root; what breaks the joint, for two bearing strengths and with bolts free or clamped (`studies.txt`) |
| layout | Swan, Coral | prop tip gaps and inertia of a true X against a wide X, and on Coral a stretched X too |
| bridges | Shell Line | bridge and overhang areas of every printed part, against their allowances |
| truss | Swan | flat planks, solid arms and trusses at equal mass |
| T-beam and layers | Coral | flat planks, a plan truss and the T-beam at equal strength; the layer bonds in the web, the chord and the feet |
| box beam | Longbow | solid arms against skins, spacers and boxes (`arm_study.txt`) |
| balance | Longbow | where the centre of mass lies with each pack, and how far to slide it (`balance.txt`) |

The Armor Line keeps its 3D studies apart, in `frames/<slug>/studies/` (`arm_fea.py`, `shroud_clip.py`): they need extra packages, take about a quarter of an hour, and a test fails when their results no longer match the plates.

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
- `test_mirrored_panels_are_mirror_images`: symmetry is not left to chance;
- `test_ten_grams_more_bite`, `test_a_bar_before_the_lens_bites` and dozens like them on the Armor Line: each breaks the frame on purpose and asks that the right check fails;
- `test_the_shared_modules_are_griffins_byte_for_byte`: the ten Armor frames still share one code.

Test counts collected by `pytest --collect-only`:

| Line | Frame | Tests |
|---|---|---:|
| Shell Line | Pebble | 40 |
|  | Pearl | 40 |
|  | Droplet | 104 |
|  | Stingray | 43 |
|  | Swift | 44 |
| Armor Line | Griffin | 232 |
|  | Badger | 214 |
|  | Mirage | 215 |
|  | Vulcan | 216 |
|  | Blizzard | 221 |
|  | Hawk | 223 |
|  | Fastback | 218 |
|  | Comet | 218 |
|  | Eagle | 207 |
|  | Valkyrie | 212 |
| Stinger Line | Stinger | 75 |
|  | Hornet | 35 |
|  | Dart | 24 |
|  | Raptor | 51 |
|  | Orb | 55 |
| Tiger Line | Tiger Beetle | 112 |
|  | Tigerbee | 30 |
|  | Tiger Beetle V2 | 30 |
|  | Tigerbee 7" LR | 33 |
| Specials | Swan | 50 |
|  | Coral | 73 |
|  | Apex | 86 |
|  | Longbow | 106 |

## What the checks do not prove

> [!WARNING]
> Read this part before you trust a green run with a battery.
>
> - **Nothing here has flown.** As the frame READMEs state, none of these frames has been cut, printed or flown yet. The checks prove the geometry is consistent; they do not prove it survives a crash.
> - **Envelopes are only as good as their sources.** If your VTX is 2 mm bigger than the published size, the fit check passed on the wrong box.
> - **Printability is measured, not printed.** Bridges and overhangs are computed from the mesh. Your printer, your filament and your cooling decide the rest.
> - **Strength is statics.** Beam and FEA results compare designs reliably; absolute numbers depend on the real carbon (450 to 850 MPa) and on fibre direction.
> - **Heat is not modelled.** No frame has a thermal model, and the Shell Line and the Armor Line enclose their VTX.
> - **Vibration is calculated, not measured.** Only the Armor Line and Raptor check their arms against the hover band, on a root spring from a 3D study: 190 to 191 Hz against 125 to 148 Hz, and 180 Hz against 137 to 161 Hz. The other engine frames have an FEA frequency on a rigid root and the Specials a beam estimate. The Shell Line's 87 to 159 Hz miss their target: see [the open defect](arm-engineering.md#the-shell-lines-open-defect). No arm has been tap-tested.

The fastest way to make the checks better is a build report: see [Contributing](../../CONTRIBUTING.md).
