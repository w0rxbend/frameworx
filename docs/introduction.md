# Introduction

frameworx is a collection of twenty-eight FPV drone frames, from a 3.5" all-printed cruiser to a 7.5" box-beam long-ranger, where every millimetre is a line of Python that has to pass its checks before it is allowed anywhere near carbon.

![The frameworx pipeline: parameters, geometry, checks, exports, renders](assets/pipeline.svg)

## What it is

Each frame is its own small Python project under `frames/<slug>/`. It builds the frame with [build123d](https://github.com/gumyr/build123d) (a Python CAD kernel on top of OpenCascade), checks it, and writes out everything a builder needs:

| You get | Where | Format |
|---|---|---|
| Cut files for every carbon part | `exports/cnc/` | DXF (mm), STEP, STL |
| Print files for every printed part, already lying in print orientation | `exports/print/` | STL, 3MF, STEP |
| The bare frame and the complete quad | `exports/assembly/` | STEP, STL, plus a FreeCAD `.FCStd` document |
| Structural studies (where the frame has them) | `exports/analysis/` | text tables, JSON, stress plots |
| Pictures of the quad, every part alone and every part in place | `exports/renders/` + `exports/GALLERY.md` | PNG |
| Dimensions, masses, bill of materials, check results | `exports/manifest.json` | JSON |

Nothing in `exports/` is drawn by hand. Delete the folder, run the frame's `export` and `render` commands, and it comes back.

## Frames as code

The idea is simple and slightly stubborn: **the code is the drawing.**

- **One source of truth.** Every dimension lives in a named constant (in `params.py`; on the Stinger engine, in a design's `configure()` call and its `sizing.py`). Change one number and the plates, arms, printed parts, checks, exports and renders all follow.
- **The cut file and the 3D model cannot drift apart.** A carbon part is one flat face plus a thickness. The same face goes to the DXF for the CNC shop and is extruded for the 3D model. (See [Parametric design](concepts/parametric-design.md).)
- **Checks are part of the build, not a vibe.** Before a frame exports, code measures it: bolts pass every layer, props stay 2.5 mm clear of the body, the electronics fit, carbon webs are wide enough to cut, printed parts lie flat and print without supports. A stack of passing checks is the receipt. (See [Checks and analysis](concepts/checks-and-analysis.md).)
- **Numbers come with their sources.** Electronics envelopes are published sizes rounded up, and each frame's README says where they came from and how sure it is. When a part has no single standard (a camera, a battery), the envelope is the common worst case and it is a parameter you can change.
- **Honest about what was not tested.** Beam models and finite-element runs compare shapes reliably; they are not a crash test. Every frame README ends with what was *not* checked.

> [!IMPORTANT]
> Every frame here is a CAD model verified by computation. As the frame READMEs state, none has yet been cut, printed or flown. Some defects are known and open: the arms of the five Shell Line frames ring at 87 to 159 Hz against their own 250 Hz target. Print the plates in PLA for a test fit before you order carbon, and treat every strength number as a comparison, not a guarantee.

## The twenty-eight

The frames come in five lines. The [family tree](#the-family-tree) below shows how they grew out of each other.

| Line | Frames | What ties them together |
|---|---|---|
| **Shell Line** | [Pebble 5"](../frames/pebble/README.md), [Pearl 5"](../frames/pearl/README.md), [Droplet 7"](../frames/droplet/README.md), [Stingray 7"](../frames/stingray/README.md), [Swift 7"](../frames/swift/README.md) | A carbon skeleton wholly clad in printed shells that meet on one parting line ([The Shell Line](concepts/the-shell-line.md)) |
| **Armor Line** | [Griffin 7"](../frames/griffin/README.md), [Badger 7"](../frames/badger/README.md), [Mirage 7"](../frames/mirage/README.md), [Vulcan 7"](../frames/vulcan/README.md), [Blizzard 7"](../frames/blizzard/README.md), [Hawk 7"](../frames/hawk/README.md), [Fastback 7"](../frames/fastback/README.md), [Comet 7"](../frames/comet/README.md), [Eagle 7"](../frames/eagle/README.md), [Valkyrie 7"](../frames/valkyrie/README.md) | Ten durable 7" frames on one body: four identical 8 mm carbon arms from one cut file, two screws each, under a one-piece canopy, a tail pod and clip-on shrouds. Three modules and a palette make each frame look like itself ([The Armor Line](concepts/the-armor-line.md)) |
| **Stinger Line** | [Stinger 5"](../frames/stinger/README.md), [Hornet 5"](../frames/hornet/README.md), [Dart 5"](../frames/dart/README.md), [Raptor 7"](../frames/raptor/README.md), [Orb 7"](../frames/orb/README.md) | One shared Python engine (the [Stinger engine](concepts/the-stinger-engine.md)) with its own numbers, outlines and printed kit per design |
| **Tiger Line** | [Tiger Beetle 7"](../frames/tiger-beetle/README.md), [Tigerbee 5"](../frames/tigerbee/README.md), [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md), [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | A measured reconstruction of a commercial frame, plus three new designs in its style, all built with the Stinger engine ([The Tiger Line](concepts/the-tiger-line.md)) |
| **Specials** | [Swan 3.5"](../frames/swan/README.md), [Coral 5"](../frames/coral/README.md), [Apex 5"](../frames/apex/README.md), [Longbow 7.5"](../frames/longbow/README.md) | Standalone experiments: two all-printed unibodies, a supercar body, box-beam arms |

> [!NOTE]
> "Tiger Beetle" is a commercial 7-inch frame made by a third party. The `tiger-beetle` design is a measured reconstruction traced from the owner's own parts, not an original design. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

The spread, straight from the manifests:

| | Smallest | Largest |
|---|---|---|
| Prop size | 3.5" (Swan) | 7.5" (Longbow) |
| Motor-to-motor diagonal | 161.8 mm (Swan) | 341 mm (Orb) |
| Carbon per frame | 88.7 g (Pebble) | 269.7 g (Raptor) |
| Carbon parts to cut | none (Swan and Coral are fully printed) | 6 distinct parts (Dart, Tigerbee, Tiger Beetle V2, Tigerbee LR) |
| Checks in one run, printed parts not counted | 35 (Swan) | 144 (six of the Armor Line, which counts its whole aircraft) |

## The family tree

![Family tree: Shell Line, Armor Line, Stinger Line, Tiger Line and Specials](assets/lineage.svg)

The order matters, because every frame inherited something:

- **Pebble** took Swan's idea of a shell that prints without supports and wrapped a whole carbon skeleton in it. **Pearl** sized that skin around specific hardware, **Droplet** scaled it to 7", and **Stingray** and **Swift** dressed Droplet's carbon in new skins.
- The **Armor Line** started from Swift's code and turned the priorities round: heavy carbon, armor on top. Its v2.0 redrew all of it. **Griffin** holds the master: four identical 8 mm arms on an 8 mm core, a floor, a clamp plate and a deck, one canopy, one tail pod. **Badger**, **Mirage**, **Vulcan**, **Blizzard**, **Hawk**, **Fastback**, **Comet**, **Eagle** and **Valkyrie** use its modules byte for byte and draw their own canopy, pod and motor layout.
- **Stinger** came first and its code became the engine. **Hornet** kept every hard point and changed everything you can see. **Dart** turned the engine's constants into a `configure()` call and sized its arms by calculation. **Raptor** took Dart's sandwich floor to 7" with 8 mm arms, and **Orb** reused that arm section for a round cargo frame. Raptor has since been redrawn: one floor, 10 mm arms and a core round the stack bolts.
- The **Tiger Beetle** reconstruction rebuilt a commercial frame from traced scans. **Tigerbee**, **Tiger Beetle V2** and **Tigerbee LR** keep its face and replace its bones with Dart's construction.
- **Longbow** started a separate, standalone toolkit (render rig, print checks, exporter). **Apex** reused it, **Swan** reused it again to go fully printed, and **Coral** took Swan's toolkit to 5" with arched T-beam arms in printed PA-CF.

## Who this is for

- **Builders** who want a frame with real cut files, a printed kit that fits, and a hardware list. Start with [Choosing a frame](choosing-a-frame.md), then the [build guides](guides/carbon-cutting.md).
- **Pilots who land hard** and want a seven-inch with thick arms you can swap, armor and a little attitude: the [Armor Line](concepts/the-armor-line.md).
- **Tinkerers** who want a frame that is *almost* right. Change the numbers, run the checks, get new files: [Make your own variant](hacking/make-your-own-variant.md).
- **CAD-as-code people** who want to see how far build123d, a few hundred lines of checks and a VTK render rig can take a hardware project. Read [The Stinger engine](concepts/the-stinger-engine.md) and [Checks and analysis](concepts/checks-and-analysis.md).

## What it is not

- **Not a flight-proven product.** See the note above. Your first flight is the real test, so do it [safely](project/safety.md).
- **Not a store.** Nothing here is sold. The files are open; see [Licensing and credits](project/licensing-and-credits.md) for what that means if *you* want to sell builds.
- **Not hand-drawn.** If a picture and the code disagree, the code wins and the picture is out of date.

## Where next

1. [Getting started](getting-started.md): clone it (cleverly, the exports weigh about 1.7 GB), sync one frame, run its checks.
2. [Choosing a frame](choosing-a-frame.md): twenty-eight options, one decision tree.
3. [Anatomy](concepts/anatomy.md): the vocabulary (plates, decks, sleeves, pods, parting lines) the rest of the docs use.
