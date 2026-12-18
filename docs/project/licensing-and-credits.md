# Licensing and credits

Two licences, one for the code and one for the hardware, what each covers, what you may do with a frame (including selling it), how to give credit, and the open-source projects frameworx stands on.

## Two licences

| What | Licence | File |
|---|---|---|
| **Software:** the Python under `frames/*/src/`, the tests, the repository tooling under `tools/`, the microsite under `site/` | GNU General Public License v3.0 or later (`GPL-3.0-or-later`) | [`LICENSE`](../../LICENSE) |
| **Hardware design files and exports:** DXF, STEP, STL, 3MF, FCStd, renders, everything under `frames/*/exports/` | CERN Open Hardware Licence v2, Strongly Reciprocal (`CERN-OHL-S-2.0`) | [`LICENSE-HARDWARE`](../../LICENSE-HARDWARE) |

Copyright w0rxbend. Every frame README ends with the same licence line, and every release zip carries both licence files next to the frame's exports.

### Why two

The code and the parts are different kinds of thing. The GPL is the right tool for software: if you distribute a modified generator, you share its source. CERN-OHL-S is the right tool for hardware: it covers design files and the physical products made from them, which a software licence handles awkwardly.

## What you can do

This is a plain-language summary to help you find your way. **The licence texts are what apply**; read them.

| You want to | You can, and |
|---|---|
| Build a frame for yourself | Yes. Nothing to do |
| Modify a frame for yourself | Yes. Nothing to do until you share it |
| Share a modified frame (files or code) | Yes, under the same licence, with the source (the Python, and the design files in their editable form) available, and your changes marked |
| Sell frames you made from these files | CERN-OHL-S allows making and selling products. It also requires that you make the design's source available to recipients under the same licence, and keep the notices. Read section 4, "Making and Conveying Products", before you start |
| Use the engine in your own program | Yes; if you distribute that program, the GPL applies to it |
| Use the renders in an article or a video | Yes, with credit and under the same licence (they are design outputs) |

> [!NOTE]
> Neither licence comes with any warranty. Both texts say so in capitals. See [Safety](safety.md).

### Contributions

Contributions are accepted under the same licences: code under GPL-3.0-or-later, design files under CERN-OHL-S-2.0. Opening a pull request means you agree to that. Details in [Contributing](../../CONTRIBUTING.md).

## Giving credit

When you share a build, a variant or a picture:

```
Based on <Frame name> from frameworx by w0rxbend
https://github.com/w0rxbend/frameworx
Licensed CERN-OHL-S-2.0 (hardware) / GPL-3.0-or-later (software)
```

## The Tiger Beetle reconstruction

"Tiger Beetle" is a commercial frame made by a third party. The `tiger-beetle` design is a **measured reconstruction** traced from the owner's own parts, so that the owner could model, check and accessorise a frame they already had. It is not an original design and does not claim to be one. Tigerbee 5", Tigerbee 7" LR and Tiger Beetle V2 6" HD are new designs in its style, with their own geometry. Not affiliated with or endorsed by the maker of the Tiger Beetle frame. No product photos or logos of any brand are included in this repository; the only reference images are the owner's own pen tracings.

The licences above cover the work in this repository. They do not grant any rights in another company's trademarks.

## Standing on the shoulders of

frameworx would be a much longer project without these. Each is used under its own licence.

### Geometry and files

| Project | Used for |
|---|---|
| [build123d](https://github.com/gumyr/build123d) | the CAD modelling API every frame is written in |
| [Open CASCADE Technology](https://dev.opencascade.org/), through [OCP](https://github.com/CadQuery/OCP) | the B-rep kernel underneath: solids, booleans, STEP, meshing |
| [ezdxf](https://github.com/mozman/ezdxf) | the DXF cut files |
| [lib3mf](https://github.com/3MFConsortium/lib3mf) | the 3MF print files |
| [FreeCAD](https://www.freecad.org/) | the `.FCStd` assembly documents (optional, driven as a subprocess) |

### Analysis

| Project | Used for |
|---|---|
| [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/) | the beam models, the mesh checks, the tracing |
| [gmsh](https://gmsh.info/) | meshing the arms for the finite-element check |
| [scikit-fem](https://github.com/kinnala/scikit-fem) | the finite-element solver |

### Pictures

| Project | Used for |
|---|---|
| [VTK](https://vtk.org/) | every render and the stress plots, off-screen |
| [Pillow](https://python-pillow.org/) | composing the gallery sheets, reading the scans |
| [Xvfb](https://www.x.org/) | a virtual display for headless rendering |

### Tooling

| Project | Used for |
|---|---|
| [uv](https://github.com/astral-sh/uv) | one locked environment per frame |
| [Ruff](https://github.com/astral-sh/ruff) | lint and format |
| [pytest](https://pytest.org/) | the tests |
| [just](https://github.com/casey/just) | the task runner |
| [lychee](https://github.com/lycheeverse/lychee) | the link checker in CI |
| [Astro](https://astro.build/) | the microsite |
| [Inter](https://rsms.me/inter/) and [JetBrains Mono](https://www.jetbrains.com/lp/mono/) | the microsite's type |
