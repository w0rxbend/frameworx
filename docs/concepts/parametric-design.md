# Parametric design

How a frame goes from named numbers to geometry to checks to files, and the conventions (units, datum, names, mirroring) that keep twenty-eight frames' code readable. If you are about to change a number, read this first.

![From parameters to exports](../assets/pipeline.svg)

## The flow

```mermaid
flowchart LR
    P["params.py / sizing.py<br/>named inputs"] --> D[derived values<br/>Z levels, motor positions,<br/>bolt axes, arm length]
    D --> G[geometry<br/>Sheets, shells,<br/>printed parts, gear]
    G --> C{checks}
    C -->|all PASS| E[exports/<br/>DXF STEP STL 3MF FCStd<br/>manifest.json]
    C -->|any FAIL| P
    E --> R[renders/<br/>GALLERY.md]
```

1. **Inputs** are UPPER_CASE constants: `WHEELBASE = 225.0`, `T_ARM = 5.0`, `PROP_MARGIN = 2.5`.
2. **Derived values** are computed from them, never typed in: on the Stinger engine `MOTOR_Y = sqrt((WHEELBASE / 2) ** 2 - MOTOR_X ** 2)`, `Z_MID = Z_ARM + T_ARM`, the arm's length and angle, every bolt position.
3. **Geometry** is built lazily and cached (`@lru_cache`), so asking for the frame twice costs nothing.
4. **Checks** measure the geometry and return rows of `(name, passed, detail)`.
5. **Exports** write files from the same geometry objects the checks measured.
6. **Renders** draw the same objects again, for humans.

There is no hand-edited CAD file anywhere in that chain. The `.FCStd` document is an output.

## Units and constants

| Quantity | Unit | Notes |
|---|---|---|
| Length | mm | everywhere, including DXF (`Unit.MM`) and STEP |
| Angle | degrees | camera tilt ranges, arm angles, SMA rake |
| Mass | g | from volume x density |
| Force | N | arm studies |
| Stress, modulus | MPa | E = 60,000 MPa for woven carbon, 600 MPa allowable |
| Frequency | Hz | first natural frequency of an arm with its motor |

Densities used for masses (`checks.py`, `export.py`):

| Material | g/mm³ | Comment |
|---|---:|---|
| Carbon plate | 1.55e-3 | |
| Aluminium standoffs | 2.7e-3 | |
| PETG | 1.27e-3 | "printed solid: an upper bound" |
| TPU | 1.21e-3 | |
| Polycarbonate inserts | 1.2e-3 | Tiger Line LED panels |

That is why printed masses in manifests are labelled `mass_g_solid` or described as upper bounds: real parts at 20 to 40 % infill weigh less.

## The datum and the names

- **Origin** at the centre of the 30.5 x 30.5 stack. **+X** right, **+Y** forward (towards the camera), **+Z** up, **Z = 0** the underside of the lowest carbon.
- **Quadrants** are named `front_right`, `front_left`, `rear_right`, `rear_left`. Parts that come four to a frame carry the quadrant in their name (`arm_front_right`, `standoff_rear_left`).
- **Right-hand first.** Hard points are defined for the right-hand side (or the front-right quadrant) and mirrored: `quad(p)` gives all four, `pair(p)` gives left and right.
- **Arm coordinates.** `on_arm(u, v)` maps a station `u` along the front-right arm (from the stack bolt on the engine, from the centre on the shell frames) and an offset `v` to its left into frame XY. Arm features are written in `(u, v)`, which is why they stay right when the wheelbase changes.

## Carbon: one face, two outputs

A carbon part is a `Sheet` (engine) or a `Plate` (standalone frames): an outline, round holes, windows, a thickness, a count.

```python
@dataclass
class Sheet:
    name: str
    thickness: float
    outline: Face            # outer boundary only
    holes: list[Hole]        # each with a name, a purpose and a diameter
    windows: list[Wire]
    count: int = 1

    def face(self) -> Face: ...     # goes to the DXF
    def solid(self) -> Part: ...    # extrude(face, thickness): goes to STEP, STL and every check
```

The DXF and the 3D model are made from **the same face**, so the file the CNC shop cuts cannot disagree with the model the checks measured.

The rules every outline obeys, from the engine's `checks.py` and `params.py`:

| Rule | Value | Why |
|---|---|---|
| Minimum carbon web | 2.0 mm (Shell Line and Armor Line plates also use 2.0) | narrower webs crack or burn on the router |
| Minimum inside radius | R1 | cut with a 2 mm router bit |
| M3 clearance hole | 3.2 mm | |
| M2 clearance hole | 2.2 mm | |
| Material round every M3 (lobe radius) | 4.8 mm, i.e. 3.2 mm outside the hole | |
| Curves in the DXF | true lines and arcs | no faceted polylines, no splines (except the traced Tiger Beetle) |

On the engine, outlines are drawn as a belt round circles (`outline.py`): a **lobe** goes round a circle, a **bite** follows the inside of one, and neighbours join by a tangent line or a concave **scallop** arc. Change a hard point and the outline re-flows round it.

## Printed parts: modelled installed, exported lying down

Every printed part is modelled **in place on the frame**, in frame coordinates, so it can be checked against the carbon and the electronics where it will really sit. It carries a `bed`: the outward normal of the face that goes on the print bed. The exporter turns it over onto that face (`lay_on_bed`) and nothing else changes.

```python
@dataclass
class Accessory:
    name: str                 # file stem: print/stl/<name>.stl
    title: str                # human name for the gallery and manifest
    part: Part                # installed, frame coordinates
    bed: tuple = (0, 0, -1)   # outward normal of the face on the bed
    qty: int = 1
    hardware: str = ""        # screws, nuts, zip ties it needs
    notes: str = ""           # print and fitting notes
    holds: tuple = ()         # gear it is meant to touch (excluded from its clash check)
    ceilings: float = 0.0     # mm2 of flat bridge it is allowed (named `bridges` on standalone frames)
    overhang: float = 0.0     # mm2 of sloped overhang it is allowed
    in_assembly: bool = True  # False for a variant sharing a place with another part
    instances: tuple = ()     # the other installed copies when qty > 1
    material: str = "TPU 95A"
    checks: list = []         # its own extra checks
```

The print rules on the engine (`accessories/kit.py`), tuned for TPU 95A on a 0.4 mm nozzle:

| Constant | Value | Meaning |
|---|---:|---|
| `WALL` | 1.6 mm | four 0.4 mm perimeters: the thinnest designed wall |
| `FIT` | 0.2 mm | gap per side round a rigid part that has to slide in |
| `SLEEVE_BORE` | 5.3 mm | slides over a 5 mm standoff during assembly |
| `CLIP_BORE` | 5.1 mm | snaps onto a 5 mm standoff of a finished frame |
| `CLIP_MOUTH` | 3.9 mm | the standoff pushes 1.1 mm of TPU aside to get in |
| `BED` | 180 mm | the smallest bed every part is checked against |

A printed part on the engine also lists the `joints` it adds or takes over (`joints.py`). Nobody types a screw length there: it is worked out from the grip and the thread, and the bill of materials, the notes and the check read the same number.

Shell frames use `FIT = 0.2`, `WALL = 1.6`, `BED = 180.0` and `THIN = 0.9` in their own `accessories/base.py`, with PETG as the default material.

## Gear as geometry

Electronics are not decorations. Each frame models envelopes of what it carries (`equipment.py` on the engine, `gear.py` on standalone frames): ESC, FC, VTX, receiver, camera, battery, capacitor, antennas, motors, and a keep-out disc for every prop. They are never exported for manufacture. They exist so that "the VTX fits" is a boolean intersection with a volume, not an opinion.

- Sizes are **published outer dimensions, rounded up**. Each shell frame's README tabulates them with their source and a confidence level.
- When there is no single standard (a camera, a battery), the envelope is the common worst case, and it is a parameter.
- The camera is not a box but its **whole tilt sweep**: `camera_sweep()` unions the camera at every angle in its range, so the check covers 15 degrees and 45 degrees and everything between.

## Changing things safely

Examples straight from Stinger's README, each a single edit in `params.py`:

| Edit | Effect |
|---|---|
| `T_BOTTOM = 3.0` | a thicker bottom plate; every Z above it moves up |
| `STACK_STANDOFF_H = 25` | a lower body; the nose and tail standoffs become 32 mm by themselves |
| `MOTOR_X = ...` | a different wide-X ratio at the same wheelbase; `MOTOR_Y` follows |

Then:

```sh
uv run --frozen stinger check        # does it still go together?
uv run --frozen pytest -q            # do the tests still hold?
uv run --frozen stinger export       # new files
uv run --frozen stinger render       # new pictures
```

> [!TIP]
> Change one thing at a time and read the check report before the next change. The detail column tells you by how much something failed (`1.7 mm3 in the bore`, `narrowest 1.84 mm near (12.9, -70.0)`), which is usually the number you need to change next.

## The manifest

`exports/manifest.json` is the machine-readable summary of a frame and the contract other tools read. The two families write slightly different shapes:

| Key | Engine frames | Standalone frames |
|---|---|---|
| `name`, `units`, `datum` | yes | yes |
| `wheelbase`, `motors`, `prop` | yes | yes (Swan, Coral: `layout` and `diagonal`) |
| `style`, `layout`, `arm` | no | Armor Line: the look in words, the layout (`true_x`, `wide_x`, `stretched_x`, `deadcat`), and the arm's modes and joint loads as `modes_hz`, `hover_hz`, `f_side_joint`, `f_up_joint`; Coral: `layout` and `arm` |
| Heights | `stack_up_z` | `heights_z` (Shell Line, Armor Line, Coral), `stack_up_z` (Apex, Longbow) |
| Carbon | `carbon`: part, qty, thickness, size, mass each, files | `carbon`: part, file, thickness, qty, area, mass |
| Printed parts | `accessories`: with print size, triangle count, hardware, notes, files, and every check row | `printed`: with material, volume, solid mass, size, hardware, notes |
| Bill of materials | `bom`: carbon, standoffs, screws, each with where it goes | `hardware`: every screw, nut and insert (Shell Line, Armor Line); in the README (Specials) |
| Masses | `mass_g`: carbon, standoffs | `carbon_mass_g`, `skin_mass_g`, `hardware_mass_g` (Shell Line, Armor Line), `frame_mass_g` (Armor Line, Swan, Coral) |
| Check results | `frame_checks`, `dressed_checks`, `accessory_clashes`, `all_checks_passed` | `printed_clashes` / `accessory_clashes`; frame checks on the console |
| What a repair costs | no | `service`: every job with its screws, nuts, plugs and tools (Armor Line) |
| FreeCAD | `freecad`: file, features, invalid | `freecad`: objects, or a `skipped` reason |

Next: what all those checks actually measure, in [Checks and analysis](checks-and-analysis.md).
