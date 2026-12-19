# Contributing to frameworx

Thanks for wanting in. frameworx is twenty-eight FPV frames in five lines, written as Python, every one of them checked, tested and exported by code. Contributions are welcome in any size, from "I built one and here is what happened" to a whole new frame. This page tells you how to make yours land cleanly.

> [!TIP]
> The single most valuable thing you can contribute right now is a **build report**. None of these frames has been cut, printed or flown yet. Yours could be the first.

## Ways to help

| You have | Do this |
|---|---|
| Built (or half-built) a frame | file a [build report](#build-reports) |
| Found a bug, a wrong number, a broken link | open a [bug report](https://github.com/w0rxbend/frameworx/issues/new/choose) |
| An idea for a frame, a variant or an accessory | open a [frame idea](https://github.com/w0rxbend/frameworx/issues/new/choose) |
| A fix | open a pull request (read [the rules](#ground-rules) and [the checklist](#before-you-open-a-pull-request) first) |
| A whole new frame | read [Adding a frame](docs/hacking/adding-a-frame.md), then open a frame idea so we can talk about it before you spend a weekend |
| A design flaw that could make a frame unsafe to fly | report it privately, as described in [SECURITY.md](SECURITY.md) |

Everyone taking part agrees to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Build reports

Use the **"I built one!"** issue template. It asks for:

- which frame, and which release or commit you built from;
- the carbon: who cut it, the thicknesses, anything you changed in the DXFs;
- the prints: printer, material, the slicer settings that worked or did not;
- your hardware: motors, stack, ESC, camera, VTX, receiver, props, battery, all-up weight;
- **how it fitted**: anything tight, loose, colliding or brilliant. Measurements beat adjectives;
- how it flies, what crashes it survived, flight times;
- photos, and whether they may be featured in the docs or on the microsite (with credit).

Every measured number you report (a weight, a gap, a screw length that did or did not work) can become a correction in a README, a better envelope in the code, or an item crossed off the [roadmap](docs/project/roadmap.md).

## Ground rules

These are not style preferences. CI enforces most of them.

1. **English only, everywhere.** Code, comments, docs, commit messages, file names, and the metadata inside generated files. No Cyrillic characters, and no transliterated words from other languages either. The English guard (`just guard`) scans text, escaped text, file names and binaries (CAD zips, STL headers, PNG and glTF metadata), and CI fails on any finding.
2. **No invented numbers.** Every number in a README, a doc or `frame.json` must come from the code, a manifest, the analysis output, or a measurement you can describe. If it is an assumption, label it as one.
3. **The Python is the source of truth.** Never hand-edit an export (DXF, STEP, STL, 3MF, FCStd, renders, `manifest.json`). Change the code and regenerate.
4. **Do not weaken a check silently.** Raising a mass limit, lowering a clearance or growing a bridge allowance is sometimes right. Say so in the pull request and the README, with the reason, the way Droplet's README explains its carbon mass limit.
5. **No product photos or logos of any brand.** Designs inspired by a commercial frame say so plainly and carry a non-affiliation line, as the Tiger Line does.
6. **No email addresses or personal data** in the repository.

## Development setup

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/). Recommended: [just](https://github.com/casey/just), `xvfb-run` (for headless rendering and tests), and [lychee](https://github.com/lycheeverse/lychee) (for the link check). FreeCAD is optional.

```sh
git clone https://github.com/w0rxbend/frameworx.git
cd frameworx/frames/dart
uv sync --frozen
uv run --frozen dart check
```

The exports of all frames weigh about 1.3 GB; [Getting started](docs/getting-started.md#clone-it-the-smart-way) shows how to clone only the frames you need. Each frame is its own uv project with its own locked environment. Engine designs (Hornet, Dart, Raptor, Orb, the Tiger Line) also need `frames/stinger` next to them.

On a headless Linux machine, install the system libraries CI uses for VTK, gmsh and the virtual display: they are listed in [Rendering and exports](docs/hacking/rendering-and-exports.md#headless-checklist).

## Making a change

The loop, for any change that touches geometry:

```sh
cd frames/<slug>
uv run --frozen <cli> check        # every geometry check
xvfb-run -a uv run --frozen pytest -q
uv run --frozen <cli> export       # regenerate exports/ (and commit them)
uv run --frozen <cli> render       # regenerate the renders and GALLERY.md
```

or, from the repository root, `just frame <slug>`. The [CLI reference](docs/hacking/cli-reference.md) has every command and flag.

> [!WARNING]
> A change under `frames/stinger/src/stinger/` changes nine frames at once: Stinger itself and the eight frames that depend on the engine. Run `check` and `pytest` on all of them (`just ci-matrix` lists what CI will rebuild). If a design needs a new knob, add an input with the current value as its default, so every other design builds exactly as before.

### Lint and format

Ruff, with each frame's own rules in its `pyproject.toml` (line length 120) and the tooling's in `tools/ruff.toml`:

```sh
uv run --frozen ruff check .        # in a frame
uv run --frozen ruff format .
just lint                           # every frame and the tooling, as CI does
```

### Tests

Every frame has a `tests/` folder. If you change a design decision, change the test that asserts it; if you add a feature, add a test that would fail without it. Tests use VTK, so run them under a display (`xvfb-run -a`, or `just test <slug>`, which does it for you).

### Exports are committed

Regenerate and commit `exports/` with any geometry change. Reviewers read the diff of `manifest.json` to see which masses, clearances and check results moved, and release zips are built from what is committed.

### Docs

If a number or a behaviour changes, update the frame README and any page in `docs/` that quotes it. Docs are plain GitHub Markdown with no frontmatter: the first line is `# Title`, the first paragraph is the description, callouts use `> [!NOTE]` and friends, links are relative. New pages go into `docs/nav.json` and the index in `docs/README.md`.

## Before you open a pull request

The pull request template asks for these. Paste summary lines, not screenshots.

- [ ] `just check <slug>`: every geometry check passes.
- [ ] `just test <slug>`: the frame's tests pass.
- [ ] `just export <slug>` and `just render <slug>` re-run, and the regenerated `exports/` committed.
- [ ] `just guard`: no Cyrillic, no retired names, binaries included.
- [ ] `just catalog`: `frame.json` still honours the contract.
- [ ] `just lint` clean, and `just links` if you touched Markdown.
- [ ] Docs, the frame README or the changelog updated where a number or behaviour changed.
- [ ] Numbers that moved are listed in the pull request: before and after.

`just ci` runs the repository-wide gates in one go.

CI then rebuilds every frame your change touches (and every frame built on it) from scratch. See [CI/CD](docs/project/ci-cd.md).

## Commit messages

Short, specific, in the imperative, prefixed with the area:

```
swift: widen the leg flange to 5 mm (thin walls 2.5 % -> 0 %)
engine: add ARM_NECK_BACK input, default unchanged
docs: add the Longbow cut list to carbon cutting
ci: cache uv per frame lock
```

Areas: a frame's slug, `engine` (for `frames/stinger/src/stinger/`), `docs`, `site`, `tools`, `ci`. Put the numbers that moved in the body. One logical change per commit; squash the "fix typo" commits before review.

## Licensing of contributions

By contributing, you agree that your contribution is licensed under the project's licences:

- **code** (`frames/*/src/`, `frames/*/tests/`, `tools/`, `site/`) under **GPL-3.0-or-later** ([LICENSE](LICENSE));
- **hardware design files and exports** (DXF, STEP, STL, 3MF, FCStd, renders) under **CERN-OHL-S-2.0** ([LICENSE-HARDWARE](LICENSE-HARDWARE)).

Only contribute what you have the right to contribute: your own work, or work under a compatible licence with its notices kept. Photos in build reports remain yours; ticking the sharing box lets the project feature them with credit. More in [Licensing and credits](docs/project/licensing-and-credits.md).

## Questions

Ask in an issue (the bug report and frame idea templates both have room for questions) or in your pull request. There is no mailing list and no email address on purpose: everything happens on GitHub, in the open.
