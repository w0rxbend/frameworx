---
name: frameworx-cad-harness
description: "Project-specific parametric CAD and verification harness for frameworx FPV drone frames written in build123d. Use when editing frame packages under frames/<slug>/, changing or porting an Armor Line v2.0 frame (params.py, layout.py, body.py, tail.py and its eighteen shared modules), checking screw joints, captures, load paths, service jobs, the camera's view or an arm's lowest mode on a root spring, working on the Stinger engine or the Shell Line, or running the just check / test / export / render / cad-audit / ci loop."
license: GPL-3.0-or-later
source: frameworx-workspace
---

# frameworx CAD harness

How to change a parametric FPV frame in this repository and prove the change. Every frame is its own `uv` project under `frames/<slug>/`. Python is the only source; every export (DXF, STEP, STL, 3MF, FCStd, renders, `manifest.json`) is generated from geometry that passed its checks.

## Ground rules

1. **Python is the source of truth.** Never edit files in `exports/`. Change the code and regenerate.
2. **English only, down to the bytes,** and no retired frame names, in code, docs, file names and the metadata of binary files. `just guard` checks it.
3. **No invented numbers.** Quote masses, frequencies, clearances and counts from the code's output, `manifest.json` or `exports/analysis/studies.txt`.
4. **Fix the design, not the limit.** Never weaken, skip or delete a check to get green. If a limit truly has to move, say so in the README and the changelog, with the old value, the new one and the reason.
5. **Nothing ships on a red check.** A known defect that is not fixed is printed as `OPEN` and published. It does not count as a pass.
6. **Say what is not proven.** Nothing here has been cut, printed or flown. Strength is a hand sum or a model with assumed material values.

## Datum

Millimetres. The origin is the centre of the 30.5 x 30.5 stack at the underside of the lowest carbon; +X right, +Y to the nose, +Z up. In an arm's own axes `u` runs outward from the centre and `v` across it. Quadrants are `front_right`, `front_left`, `rear_right`, `rear_left`.

## Which kind of frame is it?

| Frames | Built on | Read first |
|---|---|---|
| Griffin, Badger, Mirage, Vulcan, Blizzard, Hawk, Fastback, Comet, Eagle, Valkyrie | **Armor Line v2.0**: eighteen modules shared byte for byte, four of the frame's own | `docs/concepts/the-armor-line.md`, `frames/griffin/README.md` |
| Stinger, Hornet, Dart, Raptor, Orb, Tigerbee, Tigerbee LR, Tiger Beetle V2 | **the Stinger engine**, `frames/stinger/src/stinger/`. Tiger Beetle borrows its toolkit | `docs/concepts/the-stinger-engine.md` |
| Pebble, Pearl, Droplet, Stingray, Swift | **Shell Line**: standalone copies of one module layout | `docs/concepts/the-shell-line.md` |
| Swan, Coral, Apex, Longbow | standalone | the frame's README |

> A change under `frames/stinger/src/stinger/` moves all eight engine frames, and may move Tiger Beetle. A change to a shared Armor module moves ten frames. Rerun and re-export every one of them.

## Armor Line v2.0

### One body

- **Skeleton, bottom to top:** floor plate 2 mm, four arms and a core 8 mm, clamp plate 4 mm, four M3 x 25 hex posts, deck 2 mm. `layout.py` holds the Z stack (`Z_ARM`, `Z_CLAMP`, `Z_FLOOR`, `Z_DECK`, `Z_TOP`, `Z_ROOF`, `Z_POD`, `Z_GROUND`).
- **One arm for every corner of every frame:** `arm_8mm_x4_weave0`, 153 mm from the centre to the motor, symmetric. 26 mm wide to the ears' tips at u 89, straight taper to 15 mm. Never draw a front or a rear arm.
- **Two bolts per arm:** M3 at u 36 into a hex post, M4 at u 83 into a nyloc on the clamp plate. The four M3 x 35 stack bolts go through the core only, so an arm swap leaves the stack alone.
- **`weave0`** in a cut file's name: the fibres run along the drawing's X axis. Floor, clamp plate and core are turned by 45 degrees on the sheet so that their fibres follow the arms (at most 7 degrees off).
- **Printed parts:** canopy, tail pod, four shrouds, tray (PETG or ASA); four boots, saddle, VTX tray, front stop and its spares (TPU). Canopy and pod hang on two M3 x 8 each, from below into heat-set inserts. Shrouds, boots, trays and stop are held by their shape.
- **Nothing printed in a structural grip.** Every head and nut that carries load bears on carbon. Every thread has a lock.

### Who owns what

| Shared, the same file on all ten | What it does |
|---|---|
| `shapes`, `carbon`, `geometry` | plane shapes; the plates, posts, holes, webs, weave and cut files; the names that the repo's tools look for |
| `hardware` | screws, inserts, nuts and posts as solids, and every check of a joint |
| `arm_module` | shroud, boot, arm and motor screws, the jobs on an arm |
| `bay` | stack tray, VTX tray, saddle, front stop, `column()` for the bosses |
| `gear` | the bought parts as envelopes, props, packs, wires, and the room that hands need |
| `aircraft` | everything in place: screws, captures, bonds, jobs, mass, balance, view, sky, the checks of the whole |
| `service` | carries jobs out on the solids; casts the camera's view; looks for openings nobody declared |
| `analysis` | an arm's modes on a root spring, and what breaks its joint |
| `printcheck` | first layer, bridges, overhangs, thin walls, layer by layer |
| `accessories`, `fastening`, `checks`, `export`, `render`, `gallery`, `__init__` | lists, reports and files. `__main__` differs only in the frame's name |

| The frame's own | What it holds |
|---|---|
| `params.py` | name, colours, where the arms point (`TOWARDS`), `HAS_GPS`, the antenna's rake |
| `layout.py` | the body's plan (`HALF`), floor, deck, Z stack, places of the gear, the arm study's three lines, `SKELETON_LIMIT`, `FRAME_LIMIT` |
| `body.py` | the canopy: `canopy()`, `outside()`, `openings()`, `camera_screw()` |
| `tail.py` | the tail pod: `pod()`, `outside()`, `openings()` |

**Griffin holds the master.** `tests/test_shared.py` compares every sibling with it, byte for byte, and Griffin's own suite is red while a half-copied sibling lies in the tree. If a shared module does not fit your frame, change it in Griffin by a rule that leaves the others as they are, copy it to all ten, and rerun them. Never fork it.

### Commands

```bash
cd frames/<slug>
uv run --frozen <slug> check       # all rows: skeleton, arms, aircraft, lists. 5 to 10 minutes
uv run --frozen <slug> service     # the jobs and the camera's view, as a table
uv run --frozen <slug> analyse     # the arm: four modes, hover band, joint
uv run --frozen <slug> export      # FREECAD_APPRUN=... writes the .FCStd too
uv run --frozen <slug> render
uv run --frozen <slug> all         # check, then the other four. Stops if the check fails
```

While you iterate, call the small checks from Python: `carbon.checks()` takes seconds, `arm_module.checks()` and `printcheck.layer_row()` follow, `aircraft.checks()` takes most of the time.

### Limits (Griffin's; only the two masses may differ)

| What | Limit |
|---|---|
| Carbon with its posts | at most 270 g |
| Whole frame, prints solid | at most 460 g (Valkyrie 470, Hawk 475) |
| Lowest arm mode, slipping layers | at least 175 Hz **and** 10 % clear of the hover band |
| Twist of an arm | at least 250 Hz |
| Arm joint, bolts free to tilt | at least 2000 N sideways and 600 N up |
| On a pad besides motor and prop / along an arm | at most 10.5 g / 13 g |
| Narrowest web; carbon round a hole | 2.0 mm; 1.2 mm |
| Tip gap; props to frame; ground under the lowest screw head | 25 mm; 2.5 mm; 10 mm |
| Longest bridge; thin wall; first layer | 12 mm, TPU 8 mm; 6 %; 60 mm² |
| Play of a part held by shape | 0.15 mm |
| Camera's view at 20, 30 and 45 degrees | nothing of the frame or its gear; props' discs at most 18 % |
| Screws per job | see `<slug> service`: arm with motor 2, motor 4, stack 4, skin 4, USB 0 |

### The arm's mode

A beam with a rigid root lies: it promised 305 Hz for an arm that comes out at 191 Hz, and it called v1.2 good for 253 Hz where a 3D study finds 131. So:

1. Freeze plates, arm angles and bolts.
2. Run the 3D study, about a quarter of an hour:

   ```bash
   uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 python studies/arm_fea.py
   ```

3. Copy the three lines it prints (`ARM_ROOT`, `ARM_TWIST_ROOT`, `ARM_PULL`) into `layout.py`, exactly. A test fails while the study belongs to other plates.
4. The gate is the lowest of four motions: one diagonal pair against the other, layers slipping.

What helps, best first: grams off the pad, a closed middle in the plates, fibres along the arms, the outer bolt further out. Thicker arms do less than a beam promises, because more than half of the flex is in the root.

### Joints

`hardware.check_screw` asks of every screw: hole, thread, length, seat, head, driver. `check_joint` asks on: is the grip closed, is there plastic in it, is there a lock, can the nut be reached. Besides these:

- **Screws against screws.** Passing alone proves nothing about the neighbour: `check_clashes` takes every pair.
- **Captures.** A part held by shape is pushed in six directions, and every one of them must stop it.
- **Load paths.** Every print and every bought item reaches the carbon by screws, captures, bonds or a cable tie.
- **No orphan holes.** Every hole in the carbon belongs to a declared screw. Move the screw and the hole goes with it.
- **Bolt class.** The arm bolts are class 10.9. Stainless A2-70 fails both limits.

### Jobs

A job is a list of steps: these screws out, this part off along that path. `service.py` walks through them on the solids of the whole aircraft, moves each part every 2 mm, and fails if a key cannot reach, something still holds the part, or it touches anything. The screw count is a limit. When you add a part, ask first which jobs it gets in the way of.

### Porting or adding a frame

1. Copy Griffin (an X, or a GPS) or Eagle (a deadcat, or no GPS). Leave the shared modules alone.
2. **Carbon first:** `TOWARDS`, `HALF`, floor, deck, then `carbon.checks()` and `tests/test_carbon.py`. Watch the 270 g.
3. Tray, gear and arms, then the canopy, then the pod. The view decides the brow, and the 45 degree rule the rest.
4. `aircraft.checks()`, the arm study, the tests, `check`, `export`, `render`. Look at every picture.
5. README and `frame.json` from the printed numbers, then the full test suite last: it reads both.

Pitfalls that cost time before:

- The kernel can lose a cut without an error. After each change compare the volume, run the closed-skin check and look at a picture.
- A canopy can pass `check` with a mesh that is not closed: faces that touch without crossing leave hairline edges. `test_every_exported_mesh_is_closed` finds it after an export.
- A plate's outline can hold edges of 0.02 mm. `tests/test_carbon.py` finds them, `check` does not.
- The Armor Line's DXF files carry a time stamp and new identifiers at each export. Compare their geometry, not their bytes.

## The other lines

- **Stinger engine.** Numbers go into the design's `configure()` call, outlines into its package. `check` ends with the dressed-quad checks (`joints.py`, `fastening.py`, `dressed.py`): grip, screw lengths, what a crash reaches first. No printed part under an arm bolt. An arm swap also needs half a turn on the four stack bolts.
- **Shell Line.** The printed shells meet on the mid-plane of a 5 mm plate, and every shell is cut by `carbon_room()`, the carbon grown by 0.3 mm. **The arms' first mode is an open defect** on all five frames, 87 to 159 Hz against a target of 250 Hz, printed as `OPEN`. Do not copy these arms into a new design, and do not describe the line as free of defects.
- **Rigid-root figures.** Arm frequencies on the engine frames, the Shell Line and Apex still assume a root that does not give. Compare them with each other, not with the Armor Line's.

## Verification loop

From the repository root:

```bash
just check <slug>         # geometry, joints, prints; on the Armor Line also every job and the view
just test <slug>          # the pytest suite, under xvfb-run
just analyse <slug>
just export <slug>        # needs FREECAD_APPRUN for the .FCStd
just render <slug>
just cad-audit <slug>     # opens the exported files again and measures them
just ci                   # English guard, catalog, tooling tests, lint, links
```

After changing a `frame.json` or the exports, also run `python3 tools/readme/gen_table.py`.

| `just cad-audit` opens | and asks |
|---|---|
| cut files (DXF) | millimetres, only lines, arcs and circles, closed loops, no doubled curves |
| STEP | valid, not empty, as many solids as there are parts, each where it belongs |
| STL and 3MF | closed meshes, volume as in the model, lying at Z 0 |
| `.FCStd` | opens in FreeCAD, every object valid |
| `manifest.json` | nothing stale in the folders, masses and hardware as in the code |

Run times on a shared four-core machine: an Armor frame checks in 5 to 10 minutes and tests in 13 to 24; Stinger checks in a minute and a half; a Shell Line frame in about 15 minutes, Swift in about 25, and the tests take about as long again. CI allows 180 minutes for a Shell Line frame and 90 for any other.

## Common failures

| Failure | Cause, and what to change |
|---|---|
| a print cuts into the carbon | subtract the carbon's room after adding bosses, not before |
| `thread`: the screw bottoms out | the blind bore behind the insert is shorter than the screw's reach |
| `driver`: the key does not get there | something is in its way in that step of the job. Move it, or take it off in an earlier step |
| a capture is free in one direction | add a stop along that axis. More play is not the answer |
| skeleton over 270 g | floor nose slot, floor's front end, tapered deck |
| arm mode too low | grams off the pad first |
| something in the camera's view | pull the roof's edge back out of the picture's cone; do not cut the cone out of a finished brow |
| an undeclared opening | close the gap, or declare the hole in `openings()` if it is meant to be there |
| `test_shared` | a shared module was edited in one frame only |
| `just guard` on a binary | a name inside `Document.xml`, an STL header, a PNG chunk or a GLB. Fix the source and export again |
