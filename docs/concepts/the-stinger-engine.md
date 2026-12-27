# The Stinger engine

One Python package of about 6,800 lines that eight frames are built on, and a ninth borrows its toolkit from. This page covers how it is laid out, how a design configures it without forking it, which frames run on it, and how to add one more.

## Why an engine at all

Stinger 5" came first. Its code turned out to be a reusable machine: give it hard points, sheet thicknesses and outlines, and it hands back plates, arms, standoffs, a printed accessory kit, fifty-odd checks, cut files, a FreeCAD document and a gallery. Hornet proved the point by keeping every Stinger hard point and swapping only the shapes. Dart made it official by turning the constants into a `configure()` call.

The payoff: **a fix to the engine lands in every design at once**, and every design is held to the same checks. Dart's README puts it plainly: because it runs on the engine, all 59 of the engine's geometric checks apply to it, and 26 more on the dressed quad.

## Architecture

```mermaid
flowchart TB
    subgraph design["A design package (frames/dart/src/dart/)"]
        INIT["__init__.py<br/>params.configure(...)<br/>design.NAME, MASS_LIMIT, BOM<br/>frame.SHEETS, accessories.MODULES"]
        SIZING[sizing.py<br/>its numbers]
        PROFILES[profiles.py<br/>its outlines]
        ACC[accessories/<br/>its printed parts]
        MAIN["__main__.py<br/>engine_main(root, prog)"]
    end
    subgraph engine["The Stinger engine (frames/stinger/src/stinger/)"]
        PARAMS[params.py<br/>every dimension + configure]
        DESIGN[design.py<br/>name, slug, limits, colours]
        OUTLINE[outline.py<br/>belts, lobes, scallops]
        FRAME[frame.py<br/>Sheets, standoffs, build]
        TIGER[tiger.py<br/>Tiger-style sheets]
        EQUIP[equipment.py<br/>gear envelopes]
        KIT[accessories/<br/>kit + shared parts]
        CHECKS[checks.py + meshcheck.py]
        JOINTS[joints.py + fastening.py<br/>hardware.py + dressed.py]
        STRUCT[structure.py + fea.py]
        EXPORT[export.py + freecad.py]
        PREV[render.py + previews.py]
        CLI[__main__.py<br/>check, export, render, all, analyse]
    end
    SIZING --> INIT
    PROFILES --> INIT
    ACC --> INIT
    INIT -->|configures, before any other import| PARAMS
    INIT --> DESIGN
    INIT --> FRAME
    MAIN --> CLI
    PARAMS --> FRAME
    OUTLINE --> FRAME
    TIGER --> FRAME
    FRAME --> CHECKS
    EQUIP --> CHECKS
    KIT --> CHECKS
    KIT --> JOINTS
    FRAME --> JOINTS
    JOINTS --> EXPORT
    FRAME --> EXPORT
    CHECKS --> EXPORT
    FRAME --> STRUCT
    EXPORT --> PREV
```

## Module by module

| Module | What it does |
|---|---|
| `params.py` | Every input dimension in millimetres (wheelbase, motor X, sheet thicknesses, standoff height, hole sizes, hard points, arm widths) plus the derived ones (motor Y, Z levels, arm length and angle, bolt positions, standoff list). `configure(**inputs)` replaces inputs and re-derives everything |
| `design.py` | Which design is being built: `NAME`, `SLUG`, `DOCUMENT`, `MASS_LIMIT` (130 g for Stinger), `TIP_MASS` (40 g), `BOM`, extra colours, extra renders, equipment notes |
| `outline.py` | 2D profile tools. A plate outline is a belt stretched round circles: a **lobe** passes round the outside of a circle, a **bite** follows the inside of one, and neighbours join by a common tangent or a concave **scallop** arc. True lines and arcs only, so the DXF has no faceted curves |
| `frame.py` | The carbon `Sheet`s (outline, holes, windows, thickness), the arm, braces, standoffs and the assembled frame. `SHEETS` maps part names to builder functions; `EXTRA` adds more parts (cores, pucks) |
| `tiger.py` | Carbon sheets in the Tiger Beetle style for the three new Tiger Line frames: a design sets `STYLE` and `ARM` before calling `sheets()` |
| `equipment.py` | Envelopes of what the frame carries: ESC 45.6 x 44 x 8 (BLS 55A), FC 41.6 x 39.4 x 7.8, stack height 18.3, VTX 28 x 28 x 7 (TX800 class) and 36 x 36 x 8 (30.5 class), 19 mm and 22 mm cameras, the battery, prop keep-out discs and the camera's tilt sweep |
| `accessories/` | `kit.py` (print rules: TPU 95A, 1.6 mm walls, 0.2 mm fit, 180 mm bed) and the shared printed parts (`side_panel`, `camera_mount`, `arm_guard`, `tail_mount`, `gopro_mount`, `gps_mast`, `xt60_mount`, `battery_pad`, `cap_holder`, `cap_saddle`, `nut_keeper`, `nose_bumper`, `wire_clip`, `brace_skid`, the `tiger_*` family). `MODULES` lists which ones a design builds |
| `checks.py` | The frame checks: wheelbase, prop tip gaps, one valid solid per part, no overlaps, every bolt through every layer, standoffs seated, props clear of the body, every piece of gear fits, carbon webs at least 2 mm, no corner tighter than R1, mass under the limit. `EXTRA_BOLTS` lets a design add bolt axes |
| `joints.py`, `fastening.py`, `hardware.py` | What a screwed joint is, which joints the frame and its accessories have, and the screws as solids. Nobody types a screw length: it is worked out from the grip and the thread, and the bill of materials, a part's hardware line and the check read the same number. No joint may have a polymer in an arm bolt's clamp |
| `dressed.py` | Checks on the quad as it flies, with every installed print, screw and board: thread and grip of every joint, no two screws touching, no bolt hole left over, each arm slides out, what a crash reaches first, how much sky the battery hides from the GPS, room for a hand at the battery's plug. `design.DRESSED_CHECKS` lets a design add its own |
| `meshcheck.py` | Printability on a triangle mesh: bridged ceilings, overhangs steeper than 50 degrees, and walls under a thickness by ray casting |
| `structure.py` | The arm as a cantilever: peak stress, tip stiffness, first natural frequency with the motor on the end, energy to the allowable, for vertical and in-plane loads |
| `fea.py` | The same arm meshed in 3D with quadratic tetrahedra (gmsh) and solved as an orthotropic woven 0/90 plate (scikit-fem). Optional |
| `export.py` | Writes `exports/`: DXF + STEP + STL for carbon, STL + 3MF + STEP for prints, assemblies, `manifest.json` with the bill of materials and every check result |
| `freecad.py` | Builds the `.FCStd` document by running FreeCAD itself on exact BREP files, grouped as Carbon, Standoffs, TPU accessories, Equipment |
| `render.py`, `previews.py` | VTK off-screen renders: views of the quad, the bare frame, the exploded frame, the cut sheet, every part alone and in place, and `GALLERY.md` |
| `__main__.py` | The CLI every engine frame shares |

## How a design configures it

The engine reads its dimensions **when its modules are imported**. So the rule, enforced by an assertion in `configure()`, is: **the design package configures the engine before anything else of the engine is imported.** Each design's `__init__.py` does it in four moves.

### 1. New numbers

```python
from stinger import params
from dart import sizing

params.configure(
    T_BOTTOM=sizing.T_BOTTOM,       # 2.0 instead of Stinger's 2.5
    T_ARM=sizing.T_ARM,             # 6 mm arms
    T_MID=sizing.T_DECK,            # 1.5 mm upper skin
    STACK_STANDOFF_H=sizing.STANDOFF_H,
    BAY_ON_DECK=True,               # every standoff on the same deck
    BRACES=False,
    ARM_WIDTH=_width,               # a width law from the calculation
    ...
)
```

`configure()` refuses names that are not inputs and refuses to run if any other engine module is already loaded. Then it recomputes every derived value (Z levels, arm length and angle, bolt positions, the standoff list).

### 2. New identity and limits

```python
from stinger import accessories, checks, design, frame  # only now

design.NAME = "Dart 5-inch"
design.SLUG = "dart"
design.DOCUMENT = "Dart-5inch"
design.MASS_LIMIT = 140.0          # 6 mm arms and a double floor: heavier than Stinger by design
design.BOM = profiles.bill_of_materials
design.EXTRA_COLORS.update(accent=(0.10, 0.62, 0.86))
```

### 3. New shapes

```python
frame.SHEETS.clear()
frame.SHEETS.update(profiles.SHEETS)          # its own plates and arm
frame.EXTRA.update({"core_nose": ("core_nose", params.Z_ARM), ...})
checks.EXTRA_BOLTS.update({"front_core": (...), "rear_core": (...)})
```

Hornet does only `frame.SHEETS.update(...)` (no `clear()`), because it replaces Stinger's five sheets one for one and keeps every hole where Stinger has it.

### 4. A new printed kit

```python
accessories.MODULES = (
    "dart.accessories.skirt",       # its own module
    "camera_mount",                 # a shared engine module
    "dart.accessories.nose_shoe",
    "arm_guard",
    ...
)
```

A name with a dot is imported as written; a bare name means `stinger.accessories.<name>`. Some designs also tune a shared part (`camera_mount.FLOOR_T = 1.2` on Dart, so a 22 mm camera fits its lower bay) or the gear envelopes (`E.BATTERY_SIZE = (46.0, 132.0, 46.0)` on Orb).

Finally the design's `__main__.py` hands control to the engine's CLI with its own folder and name:

```python
from stinger.__main__ import main as engine_main
import dart  # configures the engine; must come before any other engine import

def main() -> None:
    engine_main(root=ROOT, prog="dart")
```

## Who runs on it

| Frame | Uses | What it brings of its own |
|---|---|---|
| [Stinger 5"](../../frames/stinger/README.md) | the engine as it ships | the defaults: wide X 225 mm, scalloped bee outlines, 15 printed parts |
| [Hornet 5"](../../frames/hornet/README.md) | `frame.SHEETS`, `accessories.MODULES` | five new outlines (`profiles.py`), a two-colour TPU set; every Stinger hole unchanged |
| [Dart 5"](../../frames/dart/README.md) | `configure()`, sheets, extra bolts, kit | `sizing.py` with arm sections from the calculation, sandwich floor with nose and tail cores |
| [Raptor 7"](../../frames/raptor/README.md) | all of the above + equipment | `sizing.py`, `payload.py` (companion computer, servo, vision camera), the chin turret, 10 mm arms on M4 outer bolts, a core round the stack bolts, a 3D study of the arm roots |
| [Orb 7"](../../frames/orb/README.md) | all of the above + pucks | `sizing.py`, `payload.py` (cargo plate, release), `aero.py` (disc shadowing, hover power) |
| [Tigerbee 5"](../../frames/tigerbee/README.md) | `configure()` + `tiger.py` | its `Style` and `Arm` numbers in `__init__.py`; the `tiger_*` accessories |
| [Tiger Beetle V2 6" HD](../../frames/tiger-beetle-v2/README.md) | `configure()` + `tiger.py` | tall rear bay, digital VTX envelope, HD camera mount, twin antenna mount |
| [Tigerbee 7" LR](../../frames/tigerbee-lr/README.md) | `configure()` + `tiger.py` | true X, 8 mm arms, a 60 mm GPS mast |
| [Tiger Beetle 7"](../../frames/tiger-beetle/README.md) | the toolkit, not the frame builder | its own `trace.py`, `model.py`, checks and CLI; borrows the print rules (`accessories.kit`), the exporters, the FreeCAD script and the preview views |

## The CLI it gives every design

```
<cli> check | export | render | all | analyse   [--out DIR] [--no-freecad]
```

- `check` runs frame checks, then each accessory's checks, then a clash check of all installed accessories, then the dressed-quad checks, and prints `ALL CHECKS PASSED` or `SOME CHECKS FAILED` (exit code 1).
- `export` writes everything and records the check results in the manifest; it exits non-zero if any check failed.
- `render` re-runs itself under `xvfb-run` when there is no display.
- `all` is `export` then `render`.
- `analyse` sizes the arm with the beam model and, if `gmsh` and `scikit-fem` import, the FEA as well.

Every option is in the [CLI reference](../hacking/cli-reference.md).

## Adding a design on the engine

The short version (the long version is [Make your own variant](../hacking/make-your-own-variant.md)):

1. Copy the closest sibling (`frames/dart` for a calculated 5", `frames/tigerbee` for a Tiger-style frame) to `frames/<slug>/`, rename the package and the CLI in `pyproject.toml`, keep `stinger = { path = "../stinger", editable = true }`.
2. In `__init__.py`, change the numbers in `params.configure(...)`, then `design.NAME`, `SLUG`, `DOCUMENT`, `MASS_LIMIT`.
3. Run `uv run --frozen <cli> check`. Read the first `FAIL`. Change a number. Repeat.
4. When it is green: `uv run --frozen <cli> analyse`, then `export`, then `render`, then write the README.

> [!WARNING]
> Engine-owned files live in `frames/stinger/src/stinger/`. A change there changes eight other frames. Make it, then run `check` and `pytest` on every engine frame before you open a pull request. If a design needs a new knob, add an input to `params.py` with Stinger's current value as its default, so every other design keeps building exactly as before.

## Rules the engine lives by

- **Inputs are UPPER_CASE module constants in `params.py`.** `configure()` only accepts names that already exist there.
- **Derived values are recomputed, never set by hand.** Set `WHEELBASE` and `MOTOR_X`; `MOTOR_Y` follows.
- **Builders are cached** (`@lru_cache`), so a design must finish configuring before the first build.
- **Accessory names are unique.** `build_all()` asserts it; they become file names.
- **Everything prints on a 180 mm bed** and is checked to.
