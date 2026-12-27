# Changelog

Everything notable that changes in frameworx, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). One version covers the whole collection: each release tag `vX.Y.Z` publishes one `<slug>-exports.zip` per frame, and the section for that version below becomes the top of its release notes.

## [Unreleased]

All twenty-eight frames were gone through with one question: would it hold together, and could you take it apart again? The **Armor Line was designed again from the carbon up (v2.0)**, after a v1.2 that answered the first half of the question and got the second one wrong. The other four lines keep their looks and got real joints. Several checks became stricter, a few limits moved the other way, and some things got worse. All of it is listed below.

Nothing has been cut, printed or flown. One defect is known and not fixed: **the arms of four Shell Line frames (Pebble, Pearl, Stingray, Swift) ring at 87 to 159 Hz** by calculation, against a target of 250 Hz, and lower still once the root gives.

**Do not cut arms of the Armor Line, Pebble, Pearl, Stingray or Swift yet: their motor holes are in the wrong place.** The code drilled the corners of a 12, 16 or 19 mm *square*. Makers put the holes on a *circle* of that diameter: "16 x 16" is the diameter twice, as drawings by iFlight, T-Motor and Hobbywing show. The screws sat 11.3 or 13.4 mm from the motor's axis instead of 8 or 9.5, and the motors did not bolt on. The mistake is as old as the frames and is in every release so far; only Tiger Beetle 7", traced from a real frame, never had it. **Thirteen frames are corrected:** Droplet, the eight on the Stinger engine, Apex, Longbow, Coral and Swan. Each now holds makers' motors against its pad and refuses the old square.

### Changed: the Armor Line, v2.0

- **One body.** Four identical 8 mm arms butt against an 8 mm core between a 2 mm floor plate and a 4 mm clamp plate; four bolts through the core carry the stack, and a 2 mm deck lies on four hex posts as a lid. Over that go a one-piece canopy, a tail pod and four clip-on shrouds, and a TPU boot under each motor. No structural screw clamps plastic, and every thread has a lock. All ten frames have it, Comet, Eagle and Valkyrie included, which used to cut arms and body from one plate.
- **One spare arm for all ten.** Every arm of every frame is the same part from one symmetric cut file, `arm_8mm_x4_weave0`. `weave0` in a file name means: fibres along the drawing's X axis.
- **Repairs are part of the check.** `<frame> service` carries out every job on the whole aircraft and counts screws. An arm with its motor takes 2, an arm with the motor moved over 6 (it was 20 in front and 18 at the rear on Griffin), a motor 4, the stack 4, the skin 4, a USB plug none (it was 8).
- **An honest arm mode: 190 to 191 Hz.** v1.2 promised 251 to 262 Hz from a beam with a rigid root. A 3D study of the bolted joint put Griffin v1.2 at 131 Hz, beside the hover band. v2.0 closes the middle of the plates, turns their fibres along the arms, takes weight off the tips and judges the arm on a root spring fitted to such a study, one per frame, in `frames/<slug>/studies/`.
- **Nothing in the camera's view.** Griffin's bull-bar hid 40 % of the picture at 30 degrees; now no part of a frame or its gear is in it at 20, 30 and 45 degrees. The props' discs cross 7 to 14 % at 30 degrees.
- **Mass.** Griffin with prints and hardware: 456.5 g, from 567.8 g. The ten weigh 455.0 to 468.6 g. Fitted screws: 38 everywhere, from 68 to 72.
- **New faces.** Every canopy and tail pod was drawn again, and some signatures changed: Badger has a square bumper and a five-slot grille, Mirage two pointed ends, Vulcan flat facets and two pylons, Blizzard a windshield and its GPS in the fin's foot, Hawk a roof that is the action camera's base, Fastback a wing on two fins, Comet a rocket nozzle, Eagle a hooked brow and a beak, Valkyrie a forked nose and twin fins. All ten stand on a 306 mm motor circle; Mirage had 311.3 mm, Blizzard 300 and Fastback 302.9.
- **One master.** Eighteen modules are the same file in all ten packages, and `tests/test_shared.py` fails when one differs. A frame owns four: `params`, `layout`, `body` and `tail`.
- **143 or 144 checks and 207 to 232 tests per frame.** Many tests break the frame on purpose and expect the right check to fail.

#### What got worse

- An arm is softer sideways: 510 N/mm at the motor against 857 on Griffin.
- The camera takes 6 screws to come out instead of 2, and there are no shims for a 19 mm camera any more.
- The belly sits 13.8 mm over the ground. Griffin's had 23.5. Comet's and Fastback's were lower, 12.2 and 12.4.
- The floor plate and the deck are 2 mm. They were 2.5, and Badger's floor 3.
- Mirage's prop tips are 30.6 mm apart, from 34.2.
- Bull-bars, skis, strakes, panniers and claws are gone, and so is Hawk's printed TPU pad under the action camera.
- Five frames (Mirage, Hawk, Fastback, Eagle, Valkyrie) take 16 mm battery straps instead of 20.
- The two-screw arm swap needs a motor plug of 28 x 12 x 5 mm. No product is confirmed.

#### Limits that changed

| Check | v1.2 | v2.0 |
|---|---|---|
| Arm mode | at least 250 Hz, on a rigid root | at least 175 Hz and 10 % clear of the hover band, on a root spring fitted to a 3D study. v1.2 fails it |
| Arm joint | reported for the bare arm, not gated | at least 2000 N sideways and 600 N up. v1.2 took 1183 and 571 N by the same sum |
| Mass on an arm | counted, no limit | at most 10.5 g on a pad besides motor and prop, 13 g along the arm |
| Carbon and posts | at most 300 g | at most 270 g |
| Whole frame | no limit | at most 460 g; Valkyrie 470, Hawk 475 |
| Glued battery pad | at least 2000 mm² | **looser:** the saddle, at least 1500 mm² |
| Thin wall in a print | up to 9 % | up to 6 % |
| Bridges | by area | also by length: 12 mm, TPU 8 mm |
| First layer | at least 20 mm² | at least 60 mm² |
| Jobs, camera view, closed skin, balance | reported or not looked at | each has a limit |

Two of these moved while v2.0 was built. The frame limit was 450 g and went up when the arm's joint was made stronger. The joint's limits stood at 1500 and 450 N for a while, because the first joint could not take more; the joint was changed and the limits are back. The plan, with every departure marked, is kept as [a design record](https://github.com/w0rxbend/frameworx/blob/main/docs/project/armor-v2-design-record.md).

### Changed: the Armor Line, v1.2

This version was never released and v2.0 replaces it. It is recorded because the exports in the history show it.

- **Every print was fastened.** 1.1 said that most of the armor had to be bonded, taped or tied. v1.2 modelled each screw, insert, nut, washer, glue joint and capture on all ten frames, and checked hole, thread, length, seat, head and key.
- **8 mm arms everywhere,** held by bolted clamp ears, or by a 2.5 mm brace plate at the roots of the one-piece plates.
- **"More than 250 Hz":** 251 to 262 Hz, by a beam with a rigid root. That figure was wrong, see above.
- Holes in the carbon that nothing used are gone, front and rear fairings are separate on the deadcats, and motor screws were modelled with a pocket for each head.

### Changed: the other lines

- **Stinger engine** (Stinger, Hornet, Dart, Raptor, Orb and three of the Tiger Line): 25 to 38 new "dressed-quad" checks per design cover each joint's screws, nuts and grip, and what a crash reaches first. No plastic is clamped under an arm bolt any more, and the screw lists are computed from the joints. New parts: a GPS mast that keeps the pack out of the sky, an XT60 socket, a capacitor saddle and a nut keeper; the camera's fork reaches ahead of its lens.
- **Stinger 5"**: its arm was redrawn with the outer bolt 10 mm further out. It takes 916 N instead of 597 and rings at 357 Hz instead of 251, on a rigid root. The carbon weighs 125.5 g, from 116.
- **Raptor 7"**: its carbon was drawn again. A 3D study with the roots counted put its old arms at 96 Hz, not the 310 Hz its page gave for a rigid root, which is under the props' speed in a hover. Now 10 mm arms sit between one 2.5 mm floor and a 2 mm clamp plate, round a core that keeps the stack bolted down when an arm comes out. Loaded and in the air, the lowest mode above the hover band is 4 Hz over its 10 % line by the same study, and the carbon weighs 265.1 g, from 318.3. The arms are softer sideways than before, and the tail with the computer now rings below the hover band. Floor, clamp plate and core are cut with the weave at 45 degrees.
- **Orb 7"**: a new skeleton, 250.5 g of carbon from 302.2. A 4 mm cross-shaped belly lies under four 12 mm arms with two bolts each, and an arm comes out with cargo plate, shell and stack in place. By a 3D study with the roots counted the old arms rang at 98 Hz, not 331; the lowest mode of the loaded frame is now 212 Hz against a hover band of 138 to 184 Hz. That holds up to 600 g of cargo. The shell clips on without screws. The motor circle shrank, so the diagonal is 341 mm, from 354, and the arms are softer sideways than before.
- **Droplet 7"**: the 5 mm plate became a glued carbon box: a 2 mm and a 1.5 mm skin with eight 2 mm webs between them. A 3D study of the whole skeleton puts the lowest arm mode at 265 Hz with the heaviest load, where the plate had 57 Hz on its real root; `check` refuses less than 250. With a softer laminate (50 GPa instead of 60) it would be 244. The frame weighs 295.3 g, from 300.6. The arms wear one snap-on cover and one TPU boot, the same in all four places, and the skin's nose and tail walls are thicker.
- **Shell Line**: something holds the lower skin, the battery lead has a way out, the stack is clamped on lock nuts and hex standoffs, and the arm sleeves are marked A and B because they differ. 16 or 17 joint checks per frame, a wall check with 40,000 rays, closed print meshes and smaller STEP files. Two battery straps.
- **Apex 5"**: the motor skid is clamped instead of glued and wears a tread. Its arm rings at 361 Hz, from 381.
- **Longbow 7.5"**: the ESC sits in the bay, where it can be reached, not inside a glued box. Five tabs per web edge instead of three, a tray for a Li-ion pack, grommets for the wires.
- **Swan 3.5"**: TPU landing legs that clamp on. The arm rings at 208 Hz with them, from 219.
- **Coral 5"**: its feet are separate parts that break first, at 71 N sideways, and unscrew. The printed frame weighs 113.2 g, from 108.9.
- **README, docs, microsite, web models and pictures** follow all of this. The [Armor Line page](https://github.com/w0rxbend/frameworx/blob/main/docs/concepts/the-armor-line.md) is new from top to bottom, and [Arm engineering](https://github.com/w0rxbend/frameworx/blob/main/docs/concepts/arm-engineering.md) explains the root spring and the Shell Line's open defect.
- **CI**: frames outside the Shell Line get 90 minutes instead of 45. Hosted runners needed 9 to 16 minutes for an Armor frame. Every frame job also checks out the Armor Line's code, because its frames compare themselves with each other. The self-tests of `tools/cad_audit` run in the guard job.

### Added

- **Tiger Beetle 7": four protection sets**, 27 new printed parts on the frame's existing mounts. Each set has arm covers with a wire tunnel, body sides with forward air intakes, and side protection for the VTX bay and camera: **Tiger** (scoops and slanted vents), **Studio** (smooth, minimal, one shadow-gap intake), **Brutal** (faceted slabs and one large hood) and **Crawler** (tyre tread, rock slider, exo-cage). There are also an underside arm skid, short camera guards and a closed Studio side. Every part passes the printed-part checks, and each set is checked for overlaps once fitted. Nothing has been printed yet.
- **More checks and tests.** The last recorded runs add up to 2,348 frame checks, 372 printed parts and 2,974 tests over the twenty-eight frames, from 1,192, 357 and 649 in 1.1. The Armor Line counts everything it asks as one number, so its share is not comparable with the others'.
- **`tools/cad_audit`** and `just cad-audit`: an independent look at the exports. It opens the cut files, solids, meshes and FreeCAD documents again, looks for clashes and for holes that nothing uses, and compares positions and masses with the manifest.
- **Workspace notes for CAD work** in `.agents/skills/`.

### Fixed

- **Battery claims that were not true.** A box of 45 or 46 mm width does not hold a 6S2P pack of 21700 cells. The Shell Line, Longbow, the Armor Line and Tigerbee 7" LR now name packs that fit, and Raptor 7" no longer names a 6S2P. Tigerbee LR's 46 x 110 x 46 mm takes four such cells and about 2600 mAh of 6S LiPo, not the six cells of a 6S1P or the 3000 to 4000 mAh its page promised; Tiger Beetle's 40 x 110 x 42 mm takes two cells and about 2000 mAh.
- **Test counts that lagged behind.** Griffin, Swan, Coral, Apex and Longbow stated 216, 18, 41, 63 and 83 tests while their suites had 232, 36, 59, 68 and 88. `tools/ci/suite_count.py` now compares the two in every frame job.
- **`cad-audit` called files a pass that it had compared with nothing.** The cut files of the eight engine frames and of Tiger Beetle were opened, but no live plate was held against them. Every cut file now has one, its outline and every opening are compared by place, size and area, and a file without a live part makes a `SKIP`.
- **Tiger Beetle 7"**: the frame's STEP file held 1 of its 15 solids, and its carbon weighs 141.1 g, not 165.1. The volume had been integrated wrongly. Known faults of the original frame are left as measured, and named.
- **Specials**: every part of the assembly files is where it belongs, and the print meshes are clean.
- **Shell Line**: deck and standoffs were moved twice in the assembly files.

### Known issues

- **Shell Line, all but Droplet:** the arms' first bending mode with everything they carry is 159 Hz (Pebble), 153 (Pearl), 88 (Stingray) and 87 (Swift), against a target of 250 Hz, and that is still a rigid root. `check` prints it as `OPEN`. A fix needs a thicker or shorter arm, or a stiffer root, and a new skin.
- **Shell Line print limits moved** so that the new parts pass. Bridges: belly pad 0 to 90 mm², camera cradle 3 to 38, lower shell 0 to 95, pod foot 0 to 190 (on Stingray it went down, 1000 to 75), VTX tray 120 to 135 and receiver tube `rx_tube` 30 to 40 (both on Pearl, Droplet, Stingray and Swift). Overhang: upper shell 230 to 240 mm² (the same four) and Stingray's `leg_boot` 0 to 8. Swift's leg lost its 12 mm² of bridges.
- **Armor Line:** if the body could not turn at all, one arm motion would lie at 165 to 167 Hz, under the 175 Hz limit. The gate uses the free aircraft, where it lies at 224 to 230 Hz.
- **Not proven on any frame:** strength in a crash, clip forces after wear, heat, and everything else that needs a real part.

## [1.1.0] - 2026-12-19

Eleven more frames: the collection grows from seventeen to twenty-eight, and from four lines to five. Ten of the new frames are the **Armor Line**, seven-inch quads with thick carbon under printed armor; the eleventh, **Coral 5"**, joins the Specials as Swan's bigger, all-printed sibling. The README tools, the microsite and the release notes now count frames from `frames/*/frame.json` instead of from memory.

As with 1.0, none of the new frames has been cut, printed or flown. Two open questions belong to the Armor Line in particular: how the armor is held on is not modelled (only the cradles and the VTX tray have screw holes), and the arms' first natural frequency comes from a beam model alone (137 to 206 Hz, no finite elements yet). Both are spelled out in [The Armor Line](https://github.com/w0rxbend/frameworx/blob/main/docs/concepts/the-armor-line.md).

### Added

- **The Armor Line**, a fifth line of ten durable 7-inch frames: **Griffin 7"** (tactical exo-armor), **Badger 7"** (rally-raid, 8 mm arms), **Mirage 7"** (long-range cruiser), **Vulcan 7"** (cyber-mech), **Blizzard 7"** (aerospace orbiter), **Hawk 7"** (deadcat camera ship), **Fastback 7"** (GT fastback with a rear wing), **Comet 7"** (teardrop monocoque), **Eagle 7"** (stealth deadcat) and **Valkyrie 7"** (gull-wing interceptor).
  - Each is its own standalone uv project, built from one template that grew out of Swift's code: params, geometry, shell, gear, accessories, checks, print checks, analysis, export and render.
  - Carbon arms of 6 to 8 mm. Seven of the ten clamp separate front and rear arms between two plates, two M3 bolts per arm, so a broken arm is a part, not a frame; Comet, Eagle and Valkyrie cut body and arms from one plate.
  - Printed PETG or ASA armor over the carbon, TPU motor rings, four TPU legs, skis, skids, pods or claws, and a stance check that keeps the belly 12.2 to 23.5 mm off the ground.
- **Coral 5"** in the Specials: one PA-CF unibody with arched T-beam arms that prints upside down without supports, plus a belly plate and four TPU part designs, on 5.1-inch props and a 222 mm true X. Not a gram of carbon.
- **Checks and tests for every new frame**, all run on 2026-12-19. Together they add 393 frame checks, 129 printed parts and 259 tests, for 1,192 frame checks, 357 printed parts and 649 tests across the collection:

  | Frame | Line | Frame checks | Printed parts (7 checks each) | Tests |
  |---|---|--:|--:|--:|
  | Griffin 7" | Armor Line | 38/38 | 13/13 | 32 |
  | Badger 7" | Armor Line | 38/38 | 13/13 | 32 |
  | Mirage 7" | Armor Line | 38/38 | 12/12 | 31 |
  | Vulcan 7" | Armor Line | 38/38 | 12/12 | 31 |
  | Blizzard 7" | Armor Line | 40/40 | 12/12 | 15 |
  | Hawk 7" | Armor Line | 41/41 | 13/13 | 16 |
  | Fastback 7" | Armor Line | 39/39 | 12/12 | 16 |
  | Comet 7" | Armor Line | 29/29 | 12/12 | 18 |
  | Eagle 7" | Armor Line | 29/29 | 13/13 | 18 |
  | Valkyrie 7" | Armor Line | 29/29 | 13/13 | 18 |
  | Coral 5" | Specials | 34/34 | 4/4 (TPU) | 32 |

  The new suites check symmetry, clearances, the arm study, the print checks and clashes, and that each frame's `manifest.json`, `frame.json` and exported files agree with its code. Comet, Eagle and Valkyrie went from 3 tests to 18 each, and Coral from 13 to 32. Every Armor frame also passes a stance check and has no two printed parts clashing; Blizzard, Hawk and Fastback add a check that the electronics, battery and motors clear each other and one that every arm on the quad is one of the cut files.
- **Exports for every new frame**: the release now carries 119 DXF cut files, 528 STEP, 528 STL and 361 3MF files, 28 FreeCAD documents and 992 renders, and one `<slug>-exports.zip` per frame for all twenty-eight.
- **Microsite**: an Armor Line chapter on the landing page, where each bare carbon skeleton prints its armor on as you scroll, then a grid of the ten in which hovering a card shows the carbon under its shell (a still side-by-side under reduced motion or without JavaScript). Coral joins the Specials chapter. The catalogue filters by all five lines, compare groups its pickers by line with one-click match-ups, and each frame page shows its place in its line. Web models for the eleven new frames (0.19 to 0.32 MB each), and `tools/web3d/cutout.py --layers` renders the skeleton and armored pictures from one camera.
- **Docs**: a new page, [The Armor Line](https://github.com/w0rxbend/frameworx/blob/main/docs/concepts/the-armor-line.md), covering the template module by module, the clamped sandwich, the ten shells, the numbers and what is not checked. Every page that lists or counts frames covers the new eleven, including an Armor cut list in carbon cutting, the eleven new CLIs in the CLI reference, new glossary terms and a redrawn family tree with five lines.
- **README**: an Armor Line section with a skeleton-and-armor picture (`assets/armor.webp`), the Armor Line and Coral in the generated tables, and a lineup sheet with all twenty-eight frames.

### Changed

- **Five lines, one order, everywhere**: Shell Line, Armor Line, Stinger Line, Tiger Line, Specials. `tools/catalog/catalog.py` owns the list and the validator, the release notes, the CI matrix and the README tools read it; the issue forms and the site list the lines in the same order. The `frame.json` contract accepts `"collection": "armor"`.
- **Counts are computed, not typed**: the release notes, the site and the README's tables and pictures count frames and lines from `frame.json`, and a README test fails when the hand-written headline counts fall behind.
- **CI** builds twenty-eight frames in its matrix. The Armor Line checks in seconds, so it runs with the light frames; only the Shell Line keeps the long timeout.
- **The English guard's list of retired names** (stored as salted hashes) covers the new frames too.

### Fixed

Found while the eleven new frames were checked and regenerated for this release:

- **Front and rear arms**: Griffin, Badger, Mirage, Vulcan, Blizzard and Fastback exported four copies of the front arm, but each rear arm root is a smaller quarter of the clamp plate, and a front arm in a rear slot runs into the VTX tray. Each now exports `arm_front_*_x2` and `arm_rear_*_x2`, and the carbon masses in the manifests went down by 1.0 to 1.4 g.
- **Cut-file names with a decimal thickness** were cut short at the decimal point (`bottom_plate_2.5mm_x1` came out as `bottom_plate_2.dxf`), so some manifests named files that did not exist. Names are now built in full.
- **Hawk 7"**: the action-camera envelope overlapped the battery by 4.5 mm. The camera and its pad moved 5.5 mm forward, and the camera's back face now clears the battery by 1 mm.
- **Landing gear on the motor screw heads**: on all ten Armor frames the legs, skis, skids, pods or claws sat where the motors' M3 screw heads go, an overlap no check could see. The heads are now modelled (`gear.screw_heads`), every printed part is checked against them, and the landing gear carries a pocket for each head. Some legs grew to keep a wall round the pockets (Griffin's from 10.8 to 14.0 g).
- **Eagle and Valkyrie**: one arm fairing file was printed four times, though their front and rear arms differ in length; each now has a front and a rear fairing, two of each.
- **Blizzard 7"**: its wheelbase study measured the bottom plate about 26 mm below the props and reported negative clearance even at the chosen wheelbase; it now slices the real fuselage at prop height (300 mm gives 2.9 mm of body clearance).
- **FreeCAD documents**: the new frames' exporters predated 1.0's headless FreeCAD fix, so most of them had never written their `.FCStd`. The fix is ported, and every new frame ships its document.
- **Descriptions checked against the code**: Coral's size and wheelbase now match its geometry (5.1-inch props, 222 mm), and several READMEs now describe parts as modelled: Vulcan's motor cups are round, Badger's motor rings are collars open where the arm enters, Griffin's nose bumper is a rectangular frame and Mirage's tail "tunnel" is an enclosed pocket.

## [1.0.0] - 2026-12-18

The first public release: seventeen FPV frames, written in Python and checked by code, with their cut files, print files, assemblies and renders. Code in. Carbon out.

None of the frames has been cut, printed or flown yet. Everything below is verified by computation; the first build reports will be the real test.

### Added

- **Seventeen parametric frames in four lines**, each its own uv project (Python 3.12, build123d) with a README, a `frame.json`, a locked environment, tests and committed exports:
  - **Shell Line**: Pebble 5", Pearl 5", Droplet 7", Stingray 7" and Swift 7". Carbon skeletons wholly clad in printed shells that meet on one parting line.
  - **Stinger Line**: Stinger 5", Hornet 5", Dart 5", Raptor 7" and Orb 7". Five designs on one shared Python engine.
  - **Tiger Line**: Tiger Beetle 7", a measured reconstruction traced from the owner's own parts, plus three new designs in its style: Tigerbee 5", Tiger Beetle V2 6" HD and Tigerbee 7" LR. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.
  - **Specials**: Swan 3.5" (all printed), Apex 5" (supercar body) and Longbow 7.5" (box-beam arms).
- **The Stinger engine** in `frames/stinger/`: the shared package that builds plates, arms, standoffs, printed kits, checks, exports and renders. Eight frames are built on it (Stinger itself and seven more designs) and the Tiger Beetle reconstruction borrows its toolkit, so a fix to the engine lands in every design at once.
- **Every frame verified for this release**: 799 frame checks and 228 printed parts passing, 390 tests green, all run on 2026-12-18.
- **Every frame exported**: 78 DXF cut files, 334 STEP, 334 STL and 230 3MF files, 17 FreeCAD documents and 693 renders, each frame with a `manifest.json` of dimensions, masses, the bill of materials and check results.
- **Release zips**: one `<slug>-exports.zip` per frame (its `exports/`, README, `frame.json` and both licences), a `SHA256SUMS` file and a build provenance attestation for every zip. The newest is always at `https://github.com/w0rxbend/frameworx/releases/latest/download/<slug>-exports.zip`.
- **The microsite** at <https://w0rxbend.github.io/frameworx/>: a scroll-driven landing page, a filterable catalogue, a product page per frame with a 3D viewer you can orbit and explode, a compare view and the searchable docs. Web models (glTF) for all seventeen frames come from `tools/web3d`.
- **Documentation**: 25 pages in `docs/`, from getting started and choosing a frame through carbon cutting, printing and assembly to the CLI reference, the CI/CD setup, the FAQ and safety. Plus `CONTRIBUTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md`.
- **CI/CD**: an English guard that scans text, escapes, file names and the metadata inside CAD files and images; a validator for the `frame.json` catalog contract; Ruff; a per-frame matrix that syncs, checks and tests every affected frame; Pages deployment; tag-driven releases; CodeQL; Dependabot; issue forms for bugs, frame ideas and build reports.
- **README art and tables**: the banner, the lineup sheet and the thumbnails, made by `tools/readme/lineup.py`, and the lineup tables and numbers in `README.md`, kept honest by `tools/readme/gen_table.py --check`.
- **Licences**: GPL-3.0-or-later for the software, CERN-OHL-S-2.0 for the hardware design files and exports.

### Fixed

Found while every frame was regenerated and re-checked for this release:

- **Tiger Beetle V2 6" HD**: the twin-antenna mount's two tubes now really lean 35 degrees out and 35 degrees back, as the design describes; two rotations had gone missing. The mount still passes every check and clashes with nothing; it now prints at 40 x 23 x 25 mm, 6.0 g.
- **Raptor 7"**: the name tag sunk into the rear panels now draws every one of its letters: six block letters, 0.7 mm deep with 1.3 mm of skin behind them, and the panel still passes its thin-wall and bridge checks.
- **FreeCAD documents on headless machines**: every frame's `.FCStd` export now starts FreeCAD with `QT_XCB_GL_INTEGRATION=none`, so it no longer aborts under Xvfb, and the documents carry no placeholder thumbnail.
- **Docs that disagreed with the code**: docstrings and READMEs corrected where they described older geometry (Longbow's arm cavity, Stingray's fillets and print materials, Swan's floor and canopy).

[Unreleased]: https://github.com/w0rxbend/frameworx/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/w0rxbend/frameworx/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/w0rxbend/frameworx/releases/tag/v1.0.0
