# Changelog

Everything notable that changes in frameworx, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). One version covers the whole collection: each release tag `vX.Y.Z` publishes one `<slug>-exports.zip` per frame, and the section for that version below becomes the top of its release notes.

## [Unreleased]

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

[Unreleased]: https://github.com/w0rxbend/frameworx/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/w0rxbend/frameworx/releases/tag/v1.0.0
