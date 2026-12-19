# Changelog

Everything notable that changes in frameworx, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). One version covers the whole collection: each release tag `vX.Y.Z` publishes one `<slug>-exports.zip` per frame, and the section for that version below becomes the top of its release notes.

## [Unreleased]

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
