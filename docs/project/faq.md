# FAQ

Straight answers to the questions people actually ask: has any of this flown, why code instead of CAD, which frame to start with, what you need installed, and what you may do with the files.

## The big ones

### Has any of these frames actually flown?

No, not yet. As the frame READMEs state, none of them has been cut, printed or flown. They are CAD models verified by computation: every bolt passes every layer, every prop clears everything, every printed part prints without supports, the arms are sized by beam models and FEA. That is a lot of evidence the parts go together, and none that they survive your first crash. Where the sums say something is wrong, the frame says so: the Shell Line's arms [ring too low](../concepts/arm-engineering.md#the-shell-lines-open-defect), and that is not fixed. If you build one, please file a [build report](../../CONTRIBUTING.md#build-reports).

### Why write frames in Python instead of drawing them in CAD?

Because the interesting questions are numerical, and code can answer them every time something changes. Move a motor 2 mm and every check re-runs: do the props still clear the shell, does the camera still tilt to 45 degrees, is the thinnest carbon web still over 2 mm. In a drawing those are things you remember to look at. Here they are tests. See [Parametric design](../concepts/parametric-design.md).

### Can I open the models in my CAD program?

Yes. Every part and both assemblies are exported as STEP (`exports/cnc/*.step`, `exports/print/step/`, `exports/assembly/*.step`), which any serious CAD program opens. There is also a FreeCAD document, `exports/assembly/*.FCStd`, with the parts grouped and coloured. Treat both as outputs: edits there are not carried back to the Python.

### Which frame should I start with?

[Choosing a frame](../choosing-a-frame.md) has the comparison tables and a decision tree. Short version: Stinger 5" if you want the simplest open frame and the engine's reference design, Swift 7" if you want the showpiece, Griffin 7" or any other Armor frame if you expect to land hard, Apex 5" if you want the cleverest small one.

### Can I just download the files without installing anything?

Yes. Every release has one zip per frame, `<slug>-exports.zip`, with the cut files, print files, assemblies, renders, README and licences. The newest is always at `https://github.com/w0rxbend/frameworx/releases/latest/download/<slug>-exports.zip`. See [CI/CD](ci-cd.md#releases).

## Building

### What do I send to the CNC shop?

The DXFs in `exports/cnc/`. Thickness and quantity are in the file name (`arm_6mm_x4.dxf`: cut four, 6 mm). Tell them to cut the arms along the fibres. Everything else is in [Carbon cutting](../guides/carbon-cutting.md).

### Can I really replace a broken arm on the Armor Line?

Yes, on all ten, and with one spare for all of them: the four arms of every frame are the same 8 mm part. Pull off the shroud, open the motor plug, undo two bolts, and the arm slides out with its motor. The stack bolts stay tight. If you move the motor over to a new arm, it is six screws. That is counted on the model, with a check on every step; nobody has done it with a wrench yet. See [The Armor Line](../concepts/the-armor-line.md#what-a-repair-costs).

On the Stinger engine it is the arm's two bolts (three with a brace) and half a turn on the four stack bolts. On the Shell Line the arms are part of the main plate: a broken arm means a new plate.

### Can I use a different plate thickness?

On paper, yes: change the number in the frame's parameters and run `check`. Every Z level above it moves, standoffs re-length themselves where the design allows, and the checks tell you what no longer fits. Then re-run `analyse` to see what it did to the arm. In practice, do not just order 3 mm instead of 2 mm and hope: the bolts, standoffs and printed parts are all sized for the modelled stack.

### PETG or TPU?

TPU 95A for anything that touches the ground or takes a hit, PETG or ASA for rigid parts that hold a shape or a screw. The Shell Line's shells and the Armor Line's canopy, tail pod and shrouds are PETG/ASA, with TPU boots under the Armor Line's motors; the engine frames' kits are TPU. Apex's README puts it best: PETG gives you the gloss, but it will crack in a crash. More in [3D printing](../guides/3d-printing.md).

### My electronics are not the ones the frame was sized for. Will they fit?

Compare your parts with the envelopes in [Electronics fit](../guides/electronics-fit.md). If yours are smaller in every direction, they fit. If anything is bigger, change the envelope in the frame's code and run `check`; it will tell you exactly what collides.

### Why is there no bill of materials for motors, props and electronics?

Because the frame does not care which brand you buy, only how big things are. Each README lists what it was sized for (motor class, stack, VTX, camera, battery) and the envelopes it was checked with. The frame's own hardware (standoffs, screws, nuts) is listed in full.

## Software

### What do I need installed?

[uv](https://docs.astral.sh/uv/) and Git. `uv sync --frozen` in a frame's folder installs Python 3.12 and everything else. For headless rendering you also need `xvfb-run` and a few system libraries. FreeCAD is optional. Details in [Getting started](../getting-started.md).

### Does it work on Windows or macOS?

CI runs on Ubuntu 24.04, and that is the only platform that is tested. The Python stack (build123d, VTK, gmsh) ships wheels for other platforms too, so it may well work; the headless rendering setup (`xvfb-run`) is Linux-specific. Reports welcome.

### Why does every frame have its own virtual environment?

So each one is reproducible on its own, pinned to the exact versions it was checked with, and so CI can build twenty-eight frames in parallel without one frame's dependency bump changing another's geometry. The price is disk space: the engine frames' environments are large (Stinger's is about 1.4 GB, mostly VTK, gmsh and the CAD kernel).

### Why does Swift take 25 minutes to check?

A clad frame is many lofted shells cut by many other solids, and every check is an exact boolean on B-rep geometry, not a mesh approximation. The other Shell Line frames take about 15 minutes, and the tests about as long again. An Armor Line check takes 5 to 10 minutes, because it takes the whole aircraft apart job by job. Open frames are much quicker: Stinger needs about a minute and a half. Run `check` and `pytest` in two terminals.

### Why are the exports committed to Git?

So you can download a frame without running anything, review a change by its effect on `manifest.json`, and build reproducible release zips from exactly what was reviewed. The catch is size: all frames' exports together are about 1.7 GB, which is why [Getting started](../getting-started.md#clone-it-the-smart-way) shows how to clone without them.

### I changed a number and a check I did not expect failed. Is that a bug?

Usually it is the system working. Read the detail column: it says which parts touch and by how much. If you really think the check is wrong, open an issue with the command, the output and the change.

## Legal and licensing

### Can I sell frames made from these files?

The hardware licence, CERN-OHL-S-2.0, allows making and selling products, and requires that you pass on the design source under the same licence and keep the notices. Read [Licensing and credits](licensing-and-credits.md) and the licence itself before you do.

### Is the Tiger Beetle frame yours?

No. "Tiger Beetle" is a commercial frame made by a third party. The `tiger-beetle` design here is a measured reconstruction traced from the owner's own parts, and the other three Tiger Line frames are new designs in its style. Not affiliated with or endorsed by the maker of the Tiger Beetle frame. More in [The Tiger Line](../concepts/the-tiger-line.md).

### Where do I report a design flaw that makes a frame unsafe?

Privately, through GitHub's security advisories, as described in [`SECURITY.md`](../../SECURITY.md). Everything else goes in a normal issue.
