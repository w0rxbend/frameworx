# Make your own variant

Four ways to make a frame yours, from a one-line edit to a new design on the engine to a new skin on the Shell Line or a new armored frame, with the exact files to touch and the loop that keeps you honest. Pick the smallest one that does what you need.

| You want | Path | Effort |
|---|---|---|
| A thicker plate, taller standoffs, a different battery, a bigger camera | [A. Change numbers](#a-change-numbers-on-an-existing-frame) | minutes |
| New outlines, a new kit, a new size, on proven bones | [B. A new design on the Stinger engine](#b-a-new-design-on-the-stinger-engine) | an afternoon to a weekend |
| A new body on a Shell Line skeleton | [C. A new skin on the Shell Line](#c-a-new-skin-on-the-shell-line) | a weekend, plus long check runs |
| A thick-armed 7" with a personality of its own | [D. An eleventh Armor Line frame](#d-an-eleventh-armor-line-frame) | a weekend or two; a check takes 5 to 10 minutes, the carbon alone seconds |

All four end the same way: **every check passes, the tests pass, the exports and renders are regenerated, and the README says what changed and why.**

## The loop

```mermaid
flowchart LR
    E[edit a number] --> C["uv run --frozen wasp check"]
    C -->|FAIL| R[read the detail]
    R --> E
    C -->|all PASS| T["uv run --frozen pytest -q"]
    T --> X["export, render"]
    X --> D[update the README]
```

> [!TIP]
> One change per loop. If you change the wheelbase and the arm thickness and the camera at once and three checks fail, you will not know which change did it.

## A. Change numbers on an existing frame

Every input is a named constant. Engine frames keep theirs in the design's `__init__.py` (the `params.configure(...)` call) and in `sizing.py` where there is one; Stinger itself keeps them in `frames/stinger/src/stinger/params.py`. Standalone frames keep them in `src/<package>/params.py` and `gear.py`.

Examples from Stinger's README, each one line:

```python
T_BOTTOM = 3.0            # a thicker bottom plate: every Z above it moves up
STACK_STANDOFF_H = 25     # a lower body: the nose and tail standoffs become 32 mm by themselves
```

On a design that runs on the engine, put the same change in its `configure()` call instead:

```python
params.configure(
    ...,
    STACK_STANDOFF_H=25.0,
)
```

And for gear, change the envelope (see [Electronics fit](../guides/electronics-fit.md#checking-your-own-parts)):

```python
E.BATTERY_SIZE = (46.0, 132.0, 46.0)  # Orb: 6S 3000-3300 mAh
```

Then run the loop. If a change you expected to be harmless fails a check, that is the system working: the detail line tells you what moved into what.

> [!WARNING]
> Some limits exist to protect you, not the geometry: `MASS_LIMIT`, the 2.0 mm carbon web, the 0.9 mm printed wall, the prop margins. If you raise one, say so in the README and say why, the way Droplet's README explains its carbon limit going from 105 to 140 g. The pull request template asks for exactly that.

## B. A new design on the Stinger engine

Say you want a 6" freestyle frame called Wasp with 6 mm arms. Start from the closest sibling: **Dart** for a calculated sandwich-floor frame, **Tigerbee** for a Tiger-style one, **Hornet** if you only want new outlines on Stinger's exact hard points.

### 1. Copy and rename

```sh
cp -r frames/dart frames/wasp
cd frames/wasp
rm -rf .venv exports uv.lock
mv src/dart src/wasp
```

Then rename every `dart` that names the package, not the history:

| File | Change |
|---|---|
| `pyproject.toml` | `name = "wasp"`, `description`, `[project.scripts] wasp = "wasp.__main__:main"`, `packages = ["src/wasp"]`. Keep `stinger = { path = "../stinger", editable = true }` |
| `src/wasp/__main__.py` | `import wasp`, `engine_main(root=ROOT, prog="wasp")` |
| `src/wasp/__init__.py` | `from wasp import sizing`, `from wasp import profiles`, `design.NAME = "Wasp 6-inch"`, `design.SLUG = "wasp"`, `design.DOCUMENT = "Wasp-6inch"`, the `accessories.MODULES` entries that start with `dart.` |
| `tests/conftest.py`, `tests/test_*.py` | `import wasp`, `from wasp import sizing` |
| `frame.json` | a new entry (see [Adding a frame](adding-a-frame.md#framejson)) |

Then lock and install:

```sh
uv lock
uv sync --frozen
uv run --frozen wasp --help
```

### 2. Change the numbers

In `sizing.py` and the `configure()` call: wheelbase, `MOTOR_X` (wide X) or a true X, prop diameter, arm thickness and width law, standoff height. On Dart the arm's width law is a function:

```python
def _width(u: float) -> float:
    return sizing.arm_width(u, params.ARM_LEN - sizing.NECK_BACK)

params.configure(..., ARM_WIDTH=_width, ...)
```

so the arm re-flows when the wheelbase changes. Raise `design.MASS_LIMIT` if a bigger frame honestly needs it.

### 3. Run the loop

```sh
uv run --frozen wasp check
```

Expect failures the first time: outlines drawn for 225 mm will not fit 265 mm. Typical first failures and what they mean:

| Failing line | Usually means |
|---|---|
| `prop ... outside the disc` | the body or a printed part reaches into a prop disc: narrow it, or move the motors out |
| `bolt passes every layer` | a hard point moved and an outline did not: an outline in `profiles.py` still has the old hole |
| `narrowest carbon web` | two windows, or a window and the edge, came closer than 2 mm |
| `... fits` (ESC, battery, camera) | a bay got shorter or a standoff moved into the gear's envelope |
| `<accessory>: clear of electronics, motors and prop discs` | a printed part was drawn for the old size |

### 4. Size the arm

```sh
uv run --frozen wasp analyse
```

Compare against the table on [Arm engineering](../concepts/arm-engineering.md#fea-results-across-the-engine-frames). The first natural frequency matters most on a bigger frame: keep it comfortably above the motor's cruise rpm (Raptor's story on that page is the cautionary tale).

### 5. Tests, files, README

```sh
uv run --frozen pytest -q
uv run --frozen wasp export
uv run --frozen wasp render
```

Edit the tests so they assert *your* design's decisions (Dart's tests check that all eight standoffs are on the deck, that the arm is widest where the sandwich lets go, that the side-load stress is even along the arm). Then write the README: see [Adding a frame](adding-a-frame.md#the-readme).

## C. A new skin on the Shell Line

This is how Stingray and Swift were made from Droplet: copy the whole frame, keep (or slightly widen) the carbon, and redraw the shell.

### What lives where

| File | What it holds |
|---|---|
| `params.py` | wheelbase, plate and deck thickness, the plate's outline points, the arm taper, the parting line, shell thickness and gap, the section shape constants |
| `geometry.py` | the carbon skeleton built from `params.py` |
| `shell.py` | the shells: the section profile, the inner offset, the lofts and the cuts |
| `gear.py` | the envelopes of what it carries |
| `accessories/` | every printed part, grouped by kind (`shells.py`, `pads.py`, `antennas.py`, the cradles), and `base.py` with the print rules and the common printed-part checks |
| `printcheck.py` | bridge, overhang and thin-wall measurement on the mesh |
| `checks.py` | frame checks and skin checks |
| `analysis.py` | the wheelbase and arm studies |
| `export.py`, `render.py`, `gallery.py` | files and pictures |

### The recipe

1. Copy `frames/droplet` to `frames/<new>`, rename the package and CLI as in B.1 (standalone frames have no `stinger` path source).
2. Keep `geometry.py` and the carbon in `params.py` unless you have a reason; that keeps the carbon checks and the cut files you already trust.
3. Redraw the section in `shell.py`. Respect the two rules every Shell Line shell obeys: it **stands on the parting line**, and its inside **never leans in faster than 45 degrees** going up (there is a test for that: `test_shell_inner_profile_never_leans_in_faster_than_45_deg`).
4. If the body got wider, re-run `analyse`: the smallest safe wheelbase may have moved.
5. Run `check`. Expect it to take a while (about 15 minutes, Swift about 25, on a shared four-core machine). Use two terminals for `check` and `pytest`.
6. Read the skin checks first: edge cover, wall thickness, how it stands. Those are the ones a new skin usually breaks. Then the joint checks: something must hold every print to the carbon.

> [!WARNING]
> **Do not copy the Shell Line's arms without thinking.** Their first mode misses its target on all five frames ([the open defect](../concepts/arm-engineering.md#the-shell-lines-open-defect)). If you redraw a skin anyway, this is the moment for a thicker or shorter arm.

> [!NOTE]
> Swift's README is the best worked example of this path: it lists every failure of its first full check (thin leg walls, a 0.1 mm step that counted as a bridge and broke the 3MF export, a receiver-tube collar cutting a facet) and the exact fix for each. Read it before you start.

## D. An eleventh Armor Line frame

The Armor Line is built for this: eighteen modules are the same file on all ten frames, and only four belong to one frame: `params.py`, `layout.py`, `body.py` (the canopy) and `tail.py` (the tail pod). The full recipe, with the checks that usually fail first, is on [The Armor Line](../concepts/the-armor-line.md#how-to-make-an-eleventh). In short:

1. Copy the closest sibling (Griffin for an X with a GPS, Eagle for a deadcat or a frame without a GPS) and rename it as in B.1. Leave the shared modules alone: `tests/test_shared.py` compares them with Griffin's byte for byte.
2. Carbon first: where the arms point in `params.py`, the plan, floor and deck in `layout.py`. `carbon.checks()` takes seconds.
3. Draw the canopy and the tail pod. The camera's picture and the 45 degree rule decide most of their shape.
4. When the plates are frozen, run the frame's 3D arm study and copy its three lines into `layout.py`.
5. Run the loop. The skeleton may weigh 270 g with its posts, the whole frame 460 g. Fix the design, not the limit.

## Sharing it

A variant is worth a pull request if it is a genuinely different frame. Follow [Adding a frame](adding-a-frame.md) for the catalog entry, the README and CI, and [Contributing](../../CONTRIBUTING.md) for the rest. If it is a small tweak for your own build, a [build report](../../CONTRIBUTING.md#build-reports) with your numbers helps the next builder just as much.
