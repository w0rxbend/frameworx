# frameworx documentation

Everything about twenty-eight parametric FPV frames: how they are designed, checked and exported, how to cut, print and build one, and how to make your own. Code in. Carbon out.

![From parameters to exports](assets/pipeline.svg)

New here? Read the [Introduction](introduction.md), then [Getting started](getting-started.md). Already holding a soldering iron? Jump to the [Build guides](#build-guides).

## Start here

| Page | What you get |
|---|---|
| [Introduction](introduction.md) | What frameworx is, the five lines, the family tree, and what it is not |
| [Getting started](getting-started.md) | Install, clone smart (the exports weigh about 1.7 GB), and run your first check, test, export and render |
| [Choosing a frame](choosing-a-frame.md) | Quick picks, all twenty-eight side by side, how sure each one is, and a decision tree |

## Concepts

| Page | What you get |
|---|---|
| [Anatomy](concepts/anatomy.md) | Plates, arms, sandwiches, standoffs, bays, shells, parting lines, and how each frame stacks up |
| [The Shell Line](concepts/the-shell-line.md) | Pebble to Pearl to Droplet to Stingray and Swift: one idea refined, with every fix and why |
| [The Armor Line](concepts/the-armor-line.md) | Ten durable 7" frames on one body: four identical arms, two screws each, ten shapes compared, what it costs, and how to make an eleventh |
| [The Stinger engine](concepts/the-stinger-engine.md) | The shared frame builder: modules, how a design configures it, who runs on it |
| [The Tiger Line](concepts/the-tiger-line.md) | A frame rebuilt from two pen tracings, then three new frames in its style |
| [Parametric design](concepts/parametric-design.md) | Inputs, derived values, geometry, checks, exports; units, datum, names, the manifest |
| [Arm engineering](concepts/arm-engineering.md) | Tapers, trusses and box beams; what the beam models, the root springs and the finite elements say, and what they do not |
| [Checks and analysis](concepts/checks-and-analysis.md) | What every check measures, how to read a report, and what a green run does not prove |

## Build guides

| Page | What you get |
|---|---|
| [Carbon cutting](guides/carbon-cutting.md) | What is in the DXFs, what to tell the shop, and a cut list for every frame |
| [3D printing](guides/3d-printing.md) | Files, materials, settings, test prints and bridge budgets |
| [Assembly](guides/assembly.md) | Build order for each construction, screw lengths, and a bench checklist |
| [Electronics fit](guides/electronics-fit.md) | What each frame was checked to carry, and how to re-check against your own parts |

## Hacking

| Page | What you get |
|---|---|
| [CLI reference](hacking/cli-reference.md) | Every command, flag, environment variable and `just` recipe |
| [Make your own variant](hacking/make-your-own-variant.md) | Change a number, design on the engine, reskin a Shell Line frame, or draw a new Armor frame |
| [Adding a frame](hacking/adding-a-frame.md) | The folder, `frame.json`, tests, CI, the README, the release |
| [Rendering and exports](hacking/rendering-and-exports.md) | Every file `export` and `render` write, the FreeCAD document, headless setup |

## Project

| Page | What you get |
|---|---|
| [CI/CD](project/ci-cd.md) | Guard, per-frame builds, Pages, releases with checksums and provenance |
| [FAQ](project/faq.md) | Has it flown? Why code? Can I sell it? Straight answers |
| [Glossary](project/glossary.md) | Every term, from 3MF to xvfb-run |
| [Safety](project/safety.md) | Props, batteries, the workshop, the law, and the limits of the checks |
| [Licensing and credits](project/licensing-and-credits.md) | GPL for code, CERN-OHL-S for hardware, and the projects frameworx stands on |
| [Roadmap](project/roadmap.md) | The honest to-do list, straight from the READMEs |
| [Armor v2.0 design record](project/armor-v2-design-record.md) | The specification the redesign was built from, and where the build departed from it |

Contributing? Start with [CONTRIBUTING.md](../CONTRIBUTING.md).

## The frames

| Line | Frames |
|---|---|
| **Shell Line** | [Pebble 5"](../frames/pebble/README.md), [Pearl 5"](../frames/pearl/README.md), [Droplet 7"](../frames/droplet/README.md), [Stingray 7"](../frames/stingray/README.md), [Swift 7"](../frames/swift/README.md) |
| **Armor Line** | [Griffin 7"](../frames/griffin/README.md), [Badger 7"](../frames/badger/README.md), [Mirage 7"](../frames/mirage/README.md), [Vulcan 7"](../frames/vulcan/README.md), [Blizzard 7"](../frames/blizzard/README.md), [Hawk 7"](../frames/hawk/README.md), [Fastback 7"](../frames/fastback/README.md), [Comet 7"](../frames/comet/README.md), [Eagle 7"](../frames/eagle/README.md), [Valkyrie 7"](../frames/valkyrie/README.md) |
| **Stinger Line** | [Stinger 5"](../frames/stinger/README.md), [Hornet 5"](../frames/hornet/README.md), [Dart 5"](../frames/dart/README.md), [Raptor 7"](../frames/raptor/README.md), [Orb 7"](../frames/orb/README.md) |
| **Tiger Line** | [Tiger Beetle 7"](../frames/tiger-beetle/README.md) (reconstruction), [Tigerbee 5"](../frames/tigerbee/README.md), [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md), [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) |
| **Specials** | [Swan 3.5"](../frames/swan/README.md), [Coral 5"](../frames/coral/README.md), [Apex 5"](../frames/apex/README.md), [Longbow 7.5"](../frames/longbow/README.md) |

"Tiger Beetle" is a commercial frame made by a third party; the `tiger-beetle` design is a measured reconstruction traced from the owner's own parts. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

## About these docs

Plain GitHub Markdown, readable here and rendered on the [microsite](https://w0rxbend.github.io/frameworx/). Every number is taken from the code, a frame's `exports/manifest.json` or `exports/analysis/`, or its README; if you find one that disagrees with its source, the source wins and the page has a bug. The sidebar order lives in [`nav.json`](nav.json). Diagrams are hand-written SVGs in [`assets/`](assets).
