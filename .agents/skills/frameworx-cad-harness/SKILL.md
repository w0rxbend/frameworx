---
name: frameworx-cad-harness
description: "Project-specific parametric CAD and verification harness for frameworx FPV drone frames written in build123d. Use when editing frame packages under frames/<slug>/ (params.py, geometry.py, shell.py, hardware.py, fastening.py, analysis.py, checks.py, export.py), tuning Armor Line sandwich or unibody+brace structures, checking 6-criteria screw joints, screw-to-screw collisions, 6-direction captures, orphan carbon holes, 250 Hz arm modal frequency with full carried tip mass, or running the just check / test / export / render / cad-audit / ci loop."
license: GPL-3.0-or-later
source: frameworx-workspace
---

# frameworx CAD Harness

Canonical engineering and verification workflow for parametric FPV frames in this repository. Every frame is a standalone or engine-backed `uv` Python project under `frames/<slug>/` where Python is the sole source of truth and every export (`DXF`, `STEP`, `STL`, `3MF`, `FCStd`, renders, `manifest.json`) is generated from verified geometry.

## Ground Rules

1. **Python is the source of truth.** Never hand-edit generated files in `exports/`. Change source code and regenerate.
2. **English only, down to the bytes.** Zero Cyrillic characters, zero escaped Cyrillic, and zero retired frame names anywhere in code, comments, docs, filenames, or binary CAD metadata (`just guard` enforces this).
3. **No invented numbers.** Quote masses, frequencies, clearances, and check counts directly from code, `manifest.json`, or `studies.txt`.
4. **Never weaken a check silently.** If a mass ceiling, bridge budget, or clearance changes, document the before/after values and the physical reason in the PR and frame README.
5. **No file ships on a red check.** Fix failing geometry before exporting or rendering.

## Coordinate Datum and Module Architecture

All frame coordinates are in **millimetres**:

- **Origin `(0, 0, 0)`**: center of the `30.5 x 30.5 mm` flight-controller stack, at the underside of the bottom/main carbon plate (`Z_BOTTOM = 0.0`).
- **Axes**: `+X` right, `+Y` forward (nose), `+Z` up.
- **Arm frame**: per quadrant `q in ("front_right", "front_left", "rear_right", "rear_left")`, radial coordinate `u` runs outboard from stack center to motor center `arm_len(q)`, lateral coordinate `v` is perpendicular via `on_arm(q, u, v)`.

### Standalone / Armor Line Module Contract

| Module | Ownership | Key Contracts |
| --- | --- | --- |
| `params.py` | Single source of truth for every dimension | `LAYOUT`, `ARCH`, `MOTORS`, derived Z levels (`Z_BOTTOM`..`Z_TOP`, `Z_SPLIT`, `Z_BELLY`, `Z_GROUND`), `arm_width(u)`, half-outlines (`BODY_HALF`, `CLAMP_HALF`, `DECK_HALF`) mirrored at build time, `GAP`, `WALL`, fastening coordinates (`HULL_LUGS`, `PIN_U`, `POD_EAR`, `NUT_POCKET`), `MASS_LIMIT`, `HAS_GPS`, `HAS_ACTION_CAM`. |
| `geometry.py` | Carbon skeleton and standoffs | `Plate(name, face, thickness, z, count)`: one 2D `Sketch` feeds both `ExportDXF` and 3D `extrude()`. Helpers: `poly`, `whole`, `disc`, `rect`, `slot`, `soften(..., kind=Kind.ARC)`. Exposes `PLATES`, `build()`, `parts()`, all `@lru_cache`d. |
| `shell.py` | Printed armor/skins and fastening features | Ruled cross-section lofts (`Solid.loft(wires, ruled=True)` via `_section_half`), `carbon_room()` inflating every carbon plate and standoff by `GAP` (`0.35 mm` Armor Line, `0.30 mm` Shell Line) so printed parts never cut carbon, plus lugs, insert bosses, counterbores, ears, self-tap pilots, hex nut pockets, and motor screw-head clearance pockets. |
| `hardware.py` | Frame-agnostic fastener solid library and joint verifier | `SIZES` (`M3`, `M2`), `Screw`, `Capture`, `Bond`, solids (`head`, `shank`, `nut`, `driver`, `body`), `check_screw`, `check_capture`, `check_bond`, `load_paths`, `fixings`, `hardware_list`, `masses`. Keep identical across Armor Line frames. |
| `fastening.py` | Frame-specific joint declarations and checks | Declares `screws()`, `captures()`, `bonds()`, `world()`, `roots()`, `held()`, `tip_hardware_mass()`, and `fastening_checks()`. Every coordinate comes from `params.py`; features live in `shell.py` / `accessories/`. |
| `analysis.py` | Structural sizing and modal vibration study | Euler-Bernoulli cantilever with Rayleigh-quotient first bending mode and torsion estimate using **full carried tip mass** (`tip_mass()`, `line_mass()`, `arm_study()`, `verdict()`). |
| `gear.py` | Electronic and prop keep-out envelopes | ESC, FC, RX, VTX, capacitor, camera tilt sweep, battery, lollipop, GPS, action cam, prop keep-out discs (`PROP_D / 2 + PROP_MARGIN`). |
| `accessories/base.py` & `printcheck.py` | Printability and assembly checks | `lay_on_bed`, 10 per-part checks (`N_CHECKS = 10`: valid solid, frame clearance, gear clearance, flat bed face `>= 20 mm^2`, bed size, support-free bridges/overhangs, thin walls `>= 0.9 mm`, `goes_on` mounting path, `same_print` rotational symmetry, `held` load path). |
| `checks.py` | Whole-skeleton and aircraft checks | Valid solids, zero skeleton overlap, bolt bores with `1.2 mm` wall ring, prop tip gap (`>= 25 mm` Armor Line), prop margin (`2.5 mm`), gear fit, gear-to-gear clearance, `arm_cut_files()`, carbon web `>= 2.0 mm`, mass under `MASS_LIMIT`, level stance (`belly >= 10 mm` above ground), and arm modal verdict. |
| `export.py` | Deterministic build artifact pipeline | CNC (`DXF` + `STEP` + `STL`), print (`STL` + `3MF` + `STEP`), assemblies (`_frame`, `_complete`, `.FCStd`), `studies.json` / `studies.txt`, and `manifest.json`. |

> **Shared engine warning:** Edits under `frames/stinger/src/stinger/` affect Stinger and all 8 engine-based frames (Hornet, Dart, Raptor, Orb, and the 4 Tiger Line frames). Always run `just ci-matrix` and verify every affected frame; add new knobs with backward-compatible defaults.

## Armor Line Architecture Rules

### 1. Sandwich Architecture (`ARCH = "sandwich"`)

Used by Griffin, Badger, Mirage, Vulcan, Blizzard, Hawk, and Fastback:

- **Z stack (bottom to top)**:
  - `bottom_plate`: `Z_BOTTOM = 0.0` to `Z_ARM = T_BOTTOM` (`2.5–3.0 mm`).
  - `arm_<quad>`: `Z_ARM` to `Z_CLAMP = Z_ARM + T_ARM` (`6.0–8.0 mm` replaceable arms).
  - `clamp_plate`: `Z_CLAMP` to `Z_FLOOR = Z_CLAMP + T_CLAMP` (`2.0–2.5 mm`).
  - Electronics bay: `Z_FLOOR` to `Z_DECK = Z_FLOOR + BAY_H` (`28.0 mm`).
  - `top_deck`: `Z_DECK` to `Z_TOP = Z_DECK + T_DECK` (`2.0–2.5 mm`).
- **Quadrant roots**: Each arm root is `clamp_outline() & quadrant(q)`, stopping `ROOT_GAP = 1.0 mm` short of the X and Y axes so the four roots fill the sandwich in double shear without colliding.
- **Extended clamp ears and 3-bolt clamping**: Both `bottom_plate` and `clamp_plate` extend outboard along each arm in ears (`ears()` out to `U_CLAMP`), carrying an outer clamp bolt at `U_BOLT2` (`U_BOLT < U_HULL < U_BOLT2 < U_CLAMP`). This moves the cantilever bending root outboard from `U_HULL` to `U_BOLT2`, dramatically shortening free arm length.
- **Distinct front and rear arm cut files**: Because `clamp_plate` reaches farther forward than aft and front roots carry `CAP_HOLES`, sandwich frames MUST cut separate `arm_front_<t>mm_x2` and `arm_rear_<t>mm_x2` plates (left arms are right arms flipped over). Verify with `arm_cut_files()` so every mounted arm matches an exported DXF and counts sum to 4.

### 2. Unibody + Root Brace Architecture (`ARCH = "unibody"`)

Used by Comet, Eagle, and Valkyrie:

- **Z stack**:
  - `main_plate`: `Z_BOTTOM = Z_ARM = 0.0` to `Z_CLAMP = T_PLATE` (`8.0 mm` in v1.2, carrying body, all 4 arms, and motor pads as one carbon piece).
  - `brace_plate`: `Z_CLAMP` to `Z_FLOOR = T_PLATE + T_BRACE` (`2.5 mm` bolted root reinforcement plate spanning `CLAMP_HALF` plus `ears()` out to `U_CLAMP`).
  - `top_deck`: `Z_DECK = Z_FLOOR + BAY_H` to `Z_TOP = Z_DECK + T_DECK` (`2.0–2.5 mm`).
  - Shell parting line sits at `Z_SPLIT = T_PLATE / 2`.
- **Clamping**: Stack bolts plus inner (`U_BOLT`) and outer (`U_BOLT2`) brace bolts tie `main_plate` and `brace_plate` together as a composite `T_PLATE + T_BRACE` root section out to `U_BOLT2`.

## Fastening Verification Contract

### 1. Six-Criteria Screw Checking (`hardware.check_screw`)

Every declared `Screw` in `fastening.screws()` is verified geometrically against the full assembled `world`:

| Criterion | Pass Condition |
| --- | --- |
| `hole` | Shank clear of every part in `clamps` (`overlap <= 1e-3 mm^3`), clamped walls fill `>= 60%` of the grip ring (discounted by intentional open-air `span`), and full shank touches zero parts outside `(*clamps, into)`. |
| `thread` | Mode-specific check: `insert` (bore clear, screw never bottoms out, `>= 85%` radial boss wall); `self_tap` (pilot clear to `length + 0.3 mm`, `>= 85%` radial wall); `tapped` (metal bore clear, `>= 85%` wall); `nut` (nyloc solid clear of all parts, `>= 60%` bearing seat on `clamps[-1]`); `device` (`>= 50%` of thread end inside bought device envelope). |
| `length` | Engagement `length - grip` within bounds: `insert` `0.7*L` to `L + 3.0 mm`; `self_tap` `>= 4.0 mm` (M3) / `>= 3.0 mm` (M2); `tapped` `>= 3.0 mm` (M3) / `>= 2.0 mm` (M2); `nut` `>= nut height` (`4.0 mm` M3, `1.6 mm` M2); `device` `2.0–5.0 mm`. |
| `seat` | Head (or washer OD when `washer=True`) bears on `>= 60%` of its annular seat on `clamps[0]`. |
| `head` | Head + washer envelope grown radially by `+0.2 mm` (`seat_d + 0.4 mm`) has zero overlap with any part in `world`. |
| `driver` | Straight `45.0 mm` cylindrical tool corridor behind `head_top` (`3.0–3.5 mm` dia M3, `2.5–3.0 mm` dia M2) clears `world` (ignoring `covered_by` removable parts, or checking only `named` parts when `bench=True`). |

### 2. Screw-to-Screw Collision Checking

Never assume passing individual `check_screw()` calls proves fasteners clear each other because `world()` holds frame, armor, and gear solids—not other screws unless checked pairwise:

- Check every unordered pair of fitted (`not s.alt`) fastener solids `body(s)` (head + washer + shank + nut) for intersection volume `<= 1e-3 mm^3`.
- Also verify insert outer knurl volumes (`bore + 0.6 mm` OD over insert length) do not collide with neighboring inserts, cross-pins, standoffs, or clamp bolts.
- Pay special attention to dense zones: front arm root (`stack`, `arm_in`, and `cap` screws), nose bumper inserts vs hull lugs, and motor screws (`16 x 16` and `19 x 19` patterns) vs motor-pod/landing-leg ear bolts.

### 3. Six-Direction Capture Checks (`hardware.check_capture`)

For parts retained by geometry rather than direct threads into carbon (e.g., `hull clamshell`, `pad clamp`, `fairing seat`):

- Group the trapped parts plus every non-`alt` screw joining only members of that group.
- Translate the combined body by `+play` and `-play` (default `0.6 mm`) along all 3 orthogonal axes of `c.frame` (**6 directions total**).
- In every single direction, the shifted body must interfere (`>= 0.02 mm^3`) with the trapping `by` walls. Any free direction fails the check.

### 4. Bonds, Load Paths, and Zero Orphan Carbon Holes

- **Glued joints (`check_bond`)**: Verify contact face area `>= area_min` (e.g., `battery_pad` to `top_deck >= 2000 mm^2`).
- **Load paths (`load_paths`, `held`)**: Breadth-first traversal from carbon/standoff `roots()` through screws, captures, and bonds must reach every placed printed piece. Every `in_assembly` part must be held at `>= 2` fixing points (`1` per screw, `2` per capture or bond).
- **Zero orphan carbon holes**: Every bolt hole cut in every carbon `Plate` (`bottom_plate`, `clamp_plate`, `main_plate`, `brace_plate`, `top_deck`, `arm_*`) must correspond 1-to-1 with a declared `Screw` in `fastening.screws()` (excluding explicitly documented lightening windows, motor-shaft bores, and battery strap slots). Whenever you move or remove a cradle, standoff, or clamp bolt, remove its hole from `geometry.py` and re-verify both `bore()` (clear pin + `1.2 mm` solid ring around every bolt) and the hole-to-screw mapping.
- **Negative ("bite") tests**: Keep unit tests (`test_the_screw_checks_bite`, `test_the_capture_checks_bite`) that inject known faults (shifted axis, bottomed-out length, missing counterbore, removed `covered_by`, missing capture pin) and assert that each check fails with the expected kind.

## 250 Hz Arm Modal Target (Full Carried Tip Mass)

A 7-inch prop spins at `6,500–11,500 rpm` from hover to hard cruise (`110–190 Hz` once-per-revolution). The arm must stay cleanly above that excitation band:

- **Target**: First vertical bending mode `f1 >= 250.0 Hz` **and** first torsion mode `>= 250.0 Hz` (`TARGET_HZ = 250.0`).
- **Count everything the pad actually carries** (never judge a bare 62 g motor-only tip):
  - `MOTOR_G` (`55.0 g`) + `PROP_G` (`9.5 g`) + `PROP_NUT_G` (`2.0 g`) = `66.5 g` bare tip, **plus**
  - pad carbon outside `W_MIN`, solid TPU motor collar (`motor_pod`), solid TPU landing leg (`landing_leg`), and pad fastener hardware (`tip_hardware_mass`: 4 motor screws + 2 collar/leg bolts, nuts, washers).
  - Include distributed `line_mass` (arm fairing + cross-pin) along the free span in the Rayleigh quotient `modal = tip_g + integral(mu * shape^2 du)`.
- **Root section & net width**:
  - Inboard of `U_HULL`: rigid.
  - Between `U_HULL` and `U_BOLT2`: bolted combined depth `t + T_BOTTOM + T_CLAMP` (sandwich) or `t + T_PLATE_BRACE` (unibody+brace).
  - Outboard of `U_BOLT2`: arm alone of thickness `t`, with strength checked on the net bolt section `b - D_M3` at `U_BOLT2`.
- **Levers to reach 250 Hz (in order of return)**:
  1. **Cut tip mass**: hollow flanged TPU leg, low-profile motor collar, and 4x `Ø8 mm` pad lightening windows (`PAD_WINDOWS`).
  2. **Shorten free span**: extend plate/brace ears outboard to `U_CLAMP` with outer bolt at `U_BOLT2`.
  3. **Stiffen section**: increase arm thickness (`k ~ t^3`, `F ~ t^2`) and use a straight taper `W_CLAMP -> W_MIN` (e.g., `28 -> 17 mm`) rather than narrowing early.
- **Physical margin**: Euler-Bernoulli omits inboard plate compliance and joint damping; real builds typically measure 10–15% below the beam prediction, which is why `250 Hz` sits a full third above `190 Hz`.

## Artifact Verification (`just cad-audit`) and Full Verification Loop

### Artifact Integrity Checks (`just cad-audit`)

Run `just cad-audit` (when configured in the workspace) or execute the equivalent artifact checks across every generated export directory:

| Artifact | Verification Criteria |
| --- | --- |
| **CNC DXF** (`exports/cnc/*.dxf`) | Units `$INSUNITS = 4` (mm), AutoCAD `AC1027`, only `LINE`/`ARC`/`CIRCLE` entities (no splines/text/dimensions except Tiger Beetle tracing), closed cut loops, zero duplicate overlapping curves, byte-reproducible across runs, decimal thicknesses preserved (`_with(stem, ".dxf")`, never `Path.with_suffix`). |
| **STEP** (`exports/cnc/*.step`, `exports/print/step/*.step`, `exports/assembly/*.step`) | Readable back by OCCT/build123d without errors, non-empty valid solids (`is_valid`, positive volume), matching expected solid/part counts. |
| **STL & 3MF** (`exports/print/stl/*.stl`, `exports/print/3mf/*.3mf`, `exports/cnc/*.stl`) | Closed, watertight 2-manifold triangle meshes (zero boundary or non-manifold edges), positive volume matching B-rep, bedded at `Z = 0`. 3MF exporter retries tolerances `((0.04, 0.25), (0.02, 0.15), (0.08, 0.35))` if `lib3mf` rejects a degenerate triangle. |
| **FreeCAD `.FCStd`** (`exports/assembly/*.FCStd`) | Built headless via `FREECAD_APPRUN` with `QT_XCB_GL_INTEGRATION=none` and `SaveThumbnail=False`, removing any existing target first (no `.FCBak`). Save-reopen verification confirms valid ZIP, `Document.xml` carries the expected label, object count covers `frame + accessories + fitted screws + gear`, and reopening in FreeCAD produces valid non-null shapes with zero recompute errors. |
| **Manifest & Freshness** (`exports/manifest.json`) | Zero stale files in `exports/cnc/`, `exports/print/{stl,3mf,step}/`, `exports/assembly/`, and `exports/renders/parts/`; manifest masses, hardware counts, fastening joints, and `arm.freq >= arm_target_hz` agree with live code and `frame.json`. |

### Standard Verification Loop

Run from the repository root after any geometry, fastening, or analysis edit:

```bash
just check <slug>         # all frame, printed-part, skin, stance, modal, and fastening checks
just test <slug>          # pytest invariant suite (runs under xvfb-run automatically)
just analyse <slug>       # inspect beam/modal/layout study tables
just export <slug>        # regenerate exports/ (DXF, STEP, STL, 3MF, FCStd, manifest.json)
just render <slug>        # regenerate VTK renders (hero, xray, fastening, parts, GALLERY.md)
just cad-audit            # verify DXF/STEP/STL/3MF/FreeCAD save-reopen artifact integrity (if configured)
just ci                   # repo-wide gates: guard (English + binaries), catalog, tools-test, lint, links
```

Or run the per-frame sequence in one step via `just frame <slug>`, followed by `just cad-audit` and `just ci`.

## Common Failures and Fixes

| Failure | Likely Cause & Fix |
| --- | --- |
| `<part>: does not cut into the frame` | Shape did not subtract `carbon_room()`; subtract it after adding bosses/ears. |
| `check_screw` fails `thread` ("screw bottoms out") | Blind bore behind heat-set insert is shallower than `length - grip`; deepen bore or shorten screw. |
| `check_screw` fails `driver` | Removable part hides the head; add its prefix to `covered_by`, mark `bench=True` if driven pre-assembly, or relocate head access. |
| `check_capture` reports a free direction | Clamshell/clamp/fairing lacks a positive stop along that axis; add a lip, ear, cross-pin, or wall overlap `> play`. |
| `same_print` fails on multi-copy part | Mirrored geometry was placed in `instances`; make the part rotationally symmetric or split into distinct left/right `Accessory` records. |
| `arm first bending mode < 250 Hz` | Tip mass too heavy or free span too long; lighten leg/collar/pad windows, extend ears (`U_BOLT2`), or increase `T_ARM` / taper width. |
| `just guard` fails on binary export | Non-ASCII/Cyrillic or retired name embedded in `Document.xml`, STL header, PNG chunk, or GLB JSON; fix source string and re-export. |
