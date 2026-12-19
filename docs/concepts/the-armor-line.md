# The Armor Line

Ten durable seven-inch frames on one standalone engine template: thick carbon arms (6 to 8 mm), seven of them clamped in a sandwich floor you can unbolt, three cut as one piece with the plate, all under bold printed armor with ten very different personalities. This page covers the template module by module, the sandwich, how the ten shells differ, why they are built to take hits, and how to make an eleventh.

```mermaid
flowchart LR
    SWIFT([Swift 7-inch<br/>Shell Line code]) -. module layout, gear envelopes,<br/>print checks, arm taper .-> T
    T{{The Armor template<br/>params, geometry, shell, accessories,<br/>checks, analysis, export, render}}
    T --> S[Sandwich-clamped arms<br/>Griffin, Badger, Mirage, Vulcan,<br/>Blizzard, Hawk, Fastback]
    T --> U[One-piece main plate<br/>Comet, Eagle, Valkyrie]
```

## What the Armor Line is

The [Shell Line](the-shell-line.md) asks how little carbon a quad needs if a printed skin hides it. The Armor Line asks the opposite question: how much abuse can a seven-inch frame take if the carbon is heavy-duty and the printed parts are armor, not upholstery?

Every frame in the line shares the same brief, straight from its `params.py` and `gear.py`:

| | All ten |
|---|---|
| Props | 7" (177.8 mm), every prop kept 2.5 mm clear of the skeleton, tips at least 25 mm apart |
| Motors | 2806.5 / 2807: slots in the arm take both 16 x 16 and 19 x 19 M3 patterns, on a 38 mm pad |
| Wheelbase | 300 to 311.3 mm |
| Carbon | 6, 6.5, 7 or 8 mm arms: on seven frames separate arms between a 2.5 or 3 mm bottom plate and a clamp plate, on three cut into one 6 or 6.5 mm main plate; a 2 or 2.5 mm deck on six M3 standoffs |
| Stack | 30.5 x 30.5: ESC envelope 46 x 44.5 x 8.5, FC 42 x 40 x 8, an ELRS receiver on top |
| Video | a Rush Tank Max Solo class analog VTX (25 x 41 x 12 envelope) in a printed tray in the tail; a 19 to 22 mm camera swept from 20 to 45 degrees; a lollipop antenna on an SMA raked 35 degrees |
| Battery | 45 x 85 x 45 envelope on the deck (6S LiPo or 6S2P 21700) |
| Stance | four printed landing legs, the belly 12.2 to 23.5 mm off the ground |

Each frame is its own standalone Python package, like the Shell Line and the Specials: there is no shared engine to import at run time. The ten share a *template*, copied into each folder and then given its own numbers, outlines and armor.

> [!NOTE]
> Like every frame here, the Armor Line is verified by computation, not by flight. As the frame READMEs state, none of these frames has been cut, printed or flown yet.

## The template, module by module

The module list is the Shell Line's, file for file, so anyone who has read [Swift](../../frames/swift/README.md) already knows where everything lives. What changed is what goes inside.

| Module | What it does | Where it came from |
|---|---|---|
| `params.py` | Every input in millimetres: props and margins, `LAYOUT` and the four `MOTORS`, `ARCH` (`sandwich` or `unibody`), sheet thicknesses and the Z levels derived from them, the right halves of the body, clamp and deck outlines (mirrored at build time), the arm taper (`U_CLAMP`, `W_CLAMP`, `W_MIN`), hole positions, the shell gap (0.35 mm) and wall (1.8 mm), belly and ground heights, `MASS_LIMIT`, and the switches `HAS_GPS` and `HAS_GOPRO` | Same datum and the same fully stressed `arm_width(u)` as the Shell Line; the layout and architecture switches are new. Blizzard has since dropped the switches and keeps its mass limit in `checks.py` |
| `geometry.py` | The carbon. A `Plate` is one face plus a thickness and a height; the same face goes to the DXF and is extruded for the model. Builds the bottom plate, four arms, clamp plate and deck (sandwich), or the main plate and deck (one piece), plus six standoffs | Swift's `Plate` and its 2D helpers (`poly`, `disc`, `slot`, `soften`); the skeletons are new |
| `shell.py` | The armor. `carbon_room()` grows every carbon part by the 0.35 mm gap so no printed part may touch carbon. The fuselage is a ruled loft through cross-section stations, and one small function, `_section_half`, draws each station's half-profile: **it is most of a frame's face**. (Blizzard's is `_orbiter_half`). Then the belly tub, the tail unit, the arm fairings, the motor pods, the landing legs and each frame's signature parts | The Shell Line's idea (lofted sections on a parting line, a gap to the carbon) with a simpler inside: Swift computes an inner profile that never leans in faster than 45 degrees, so its shells need no bridges; the Armor template insets the outer loft, carves the bays as boxes, and budgets the bridges that leaves |
| `gear.py` | Envelopes of what it carries: ESC, FC, receiver, VTX, capacitor, camera sweep, battery, lollipop, GPS (25 x 25 x 8), action camera (38 x 26 x 30), prop keep-out discs | Swift's numbers for the stack, receiver, VTX, capacitor, camera and lollipop; the battery grows from 45 x 80 x 45 to 45 x 85 x 45; GPS and action camera are new |
| `accessories/` | `base.py`: the `Accessory` record and the seven checks every printed part runs. `__init__.py`: one registry, `build_all()`, of every printed part with its material, bed face, quantity and print allowances | Swift's `base.py`; Swift splits its parts into modules by kind, the Armor template keeps one registry and builds the shapes in `shell.py` |
| `checks.py` | Frame checks (below) and the skin check: the quad stands level on its four legs and nothing else comes within 10 mm of the ground | Swift's frame checks, minus the LED strip, plus GPS and action-camera fits; the skin group is the stance check only. Blizzard, Hawk and Fastback add two more frame checks (below) |
| `printcheck.py` | Bridges, overhangs steeper than 50 degrees, and thin walls by ray casting on the mesh lying on the bed | Swift's, sped up: 800 rays with bounding-box pruning instead of 1200 |
| `analysis.py` | The arm as an Euler-Bernoulli cantilever from the clamp exit to the motor (62 g tip mass, E = 60 GPa, 600 MPa): three uniform widths, the taper at 5 mm, and the taper at the chosen thickness. Blizzard adds a wheelbase table | The Shell Line's arm study; Blizzard adds a wheelbase table, and some frames print the body's clearance to the nearest prop disc |
| `export.py` | DXF + STEP + STL per carbon sheet; STL + 3MF + STEP per printed part, laid on its bed face; the bare-frame and complete assemblies; the studies; `manifest.json`; the `.FCStd` through `FREECAD_APPRUN` | Swift's exporter, including the 3MF writer that retries at other mesh tolerances and the headless FreeCAD settings |
| `render.py`, `gallery.py` | VTK renders with a per-frame palette (shell, dark, accent, soft) and `GALLERY.md`: the quad, nose, tail, belly, low and x-ray views, `skin` (the armor without electronics), the frame, the exploded frame, the cut sheet, every part alone | Swift's renderer and gallery. The exploded view lifts each printed part by a per-name offset (`ACC_LIFT` in `gallery.py`) |
| `__main__.py` | `check`, `analyse`, `export`, `render`, `all` | The same five commands as Swift, with the same behaviour |

Three switches turn one template into ten frames:

- **`ARCH`**: `sandwich` (separate arms between a bottom plate and a clamp plate) or `unibody` (body, arms and pads in one main plate).
- **`LAYOUT`**: `true_x`, `wide_x`, `stretched_x` or `deadcat`: where the four motors go.
- **`HAS_GPS`, `HAS_GOPRO`**: add the GPS module or the action camera to the fit checks, and the parts that carry them.

That is the template as Griffin carries it. The copies have drifted a little since: Hawk and Fastback call the camera switch `HAS_ACTION_CAM`, and Blizzard has dropped all three and hard-codes its true X, sandwich and GPS. Copy Griffin when you want every switch.

> [!TIP]
> No engine means no free fixes. A bug found in one Armor frame's exporter lives in ten `export.py` files, and the fix has to be carried to each. That is the price of ten frames that can each be read, changed and shipped on their own.

## The sandwich: thick arms you can replace

Seven of the ten (Griffin, Badger, Mirage, Vulcan, Blizzard, Hawk, Fastback) clamp four separate arms between two carbon plates. From the bottom up, on Griffin:

| Layer | Z, mm | What it is |
|---|---|---|
| Bottom plate | 0 - 2.5 | the floor and the skid plate: carries the VTX tray, the camera cradle and the two rear standoffs |
| Arms | 2.5 - 9.5 | four 7 mm arms whose roots meet in the middle |
| Clamp plate | 9.5 - 12 | presses the roots down; the stack and the capacitor cradle stand on it |
| Bay | 12 - 40 | 28 mm for the stack, standoffs all round |
| Deck | 40 - 42.5 | the battery deck, set flush into an opening in the fuselage shell |

How the arm is held, from `geometry.py`:

- **Each root is a quarter of the clamp plate.** The arm's root is the clamp outline cut to its own quadrant, stopping 1 mm short of the X and Y axes (`ROOT_GAP`), so the four roots fill the sandwich edge to edge without touching.
- **Two M3 bolts per arm:** the stack bolt at the root's corner and an outer bolt 36 mm out along the arm (`U_BOLT`). The clamp grips the arm out to 48 mm (`U_CLAMP`), where the taper starts.
- **Double shear.** The root is gripped between two plates, not hung off one.
- **Front and rear arms are different parts.** The clamp plate reaches further forward than back (on Griffin, 38.5 mm against 35.5 mm), and each root is a quarter of it, so every sandwich frame cuts two front arms and two rear arms (`arm_front_<t>mm_x2`, `arm_rear_<t>mm_x2`); the left ones are the right ones turned over. A front arm turned round into a rear slot pokes up to 3 mm further back; on Blizzard it runs into the VTX tray, and a skeleton check now proves every arm on the quad is one of the cut files (Blizzard's README).
- **A broken arm is a part, not a frame.** "Break an arm, undo two bolts, fit a new one," as Griffin's README puts it.

Thicknesses per frame, from each `params.py`:

| Frame | Bottom plate | Arms | Clamp plate | Deck | Carbon (manifest) |
|---|---:|---:|---:|---:|---:|
| Griffin 7" | 2.5 | 7.0 | 2.5 | 2.5 | 230.4 g |
| Badger 7" | 3.0 | 8.0 | 2.0 | 2.5 | 248.7 g |
| Mirage 7" | 2.5 | 6.5 | 2.0 | 2.0 | 216.3 g |
| Vulcan 7" | 3.0 | 7.0 | 2.0 | 2.0 | 232.7 g |
| Blizzard 7" | 2.5 | 6.0 | 2.0 | 2.0 | 198.7 g |
| Hawk 7" | 2.5 | 6.0 | 2.0 | 2.0 | 200.7 g |
| Fastback 7" | 2.5 | 6.0 | 2.0 | 2.0 | 199.7 g |

### The one-piece three

Comet, Eagle and Valkyrie (`ARCH = "unibody"`) cut body, arms and motor pads from a single sheet, the Shell Line way: a 6 mm main plate (Comet 173.3 g, Valkyrie 176.8 g) or a 6.5 mm one (Eagle 191.9 g), plus a 2 or 2.5 mm deck. The parting line sits on the plate's mid-plane. They are lighter in carbon (184.4 to 205.8 g in total) and simpler to order (two parts), and a broken arm means a new main plate. Pick a sandwich frame if replaceable arms are the point.

## The ten shells

Same skeleton logic, same gear, ten faces. Personalities come from each frame's `shell.py` (its section profile, tail unit, landing gear and signature parts) and its render palette; numbers from `params.py` and the manifest.

![Griffin 7": an olive hull, orange roll-cage rails, a TPU bull-bar framing the camera](../../frames/griffin/exports/renders/hero.png)

| Frame | Personality | Arms | Wheelbase, layout | Stands on | Signature parts |
|---|---|---|---|---|---|
| [Griffin 7"](../../frames/griffin/README.md) | Tactical expedition: a boxy olive hull with chamfered shoulders and safety-orange trim | 7 mm, sandwich | 306 mm, true X | four tall TPU cone legs (30 mm), belly 23.5 mm up | an orange TPU bull-bar framing the camera window, two roll-cage rails beside the battery, five louvres per flank, a tail unit for the GPS and SMA |
| [Badger 7"](../../frames/badger/README.md) | Rally-raid: a desert-sand hull whose lower flanks flare out like wheel arches | 8 mm, sandwich, 3 mm bottom plate | 306 mm, true X | four TPU skis, belly 17.0 mm up | a black TPU bull-bar round the camera window, orange roll-cage rails beside the battery, tall motor collars (rising 13.5 mm above the arm, against 10.5 mm on Griffin) |
| [Mirage 7"](../../frames/mirage/README.md) | Long-range cruiser: a pearl-ivory hull with sky-blue side panniers and a gold tail bridge | 6.5 mm, sandwich | 311.3 mm, wide X | four TPU cone legs, belly 22.0 mm up | twin sky-blue side panniers, blade-shaped arm fairings, a gold tail bridge with the GPS in its roof and a turret for the SMA, five louvres per flank |
| [Vulcan 7"](../../frames/vulcan/README.md) | Cyber-mech: faceted basalt armor with magma-orange gills | 7 mm, sandwich, 3 mm bottom plate | 306 mm, true X | four TPU skis, belly 17.5 mm up | an eight-sided faceted section, two orange gill strakes, a lofted tail cowl with the GPS in its roof and twin antenna pylons |
| [Blizzard 7"](../../frames/blizzard/README.md) | Aerospace orbiter: an arctic-white chamfered fuselage, an obsidian heat-shield belly, vermilion stripes | 6 mm, sandwich | 300 mm, true X | four TPU skids with upturned ski soles, belly 14.0 mm up | a dorsal fin carrying the GPS, the SMA and the receiver antenna channels; two vermilion stripes in grooves just above the waist seam |
| [Hawk 7"](../../frames/hawk/README.md) | Cinema carrier: a titanium-silver two-tier body with teal accents | 6 mm, sandwich | 304.6 mm, deadcat | four TPU ski legs, belly 16.0 mm up | a two-tier section (a lower wall, a shelf, an upper wall), a TPU pad for an action camera up to 38 x 26 x 30 mm on the nose, a teal strip along each flank, GPS and SMA in the tail pod |
| [Fastback 7"](../../frames/fastback/README.md) | GT supercar: a low crimson fastback body with side gills | 6 mm, sandwich | 302.9 mm, wide X | four hollow TPU landing pods, belly 12.4 mm up | a pearl-silver chin splitter, a 68 mm rear wing on twin swept pylons with end plates and the SMA in its turret; no GPS |
| [Comet 7"](../../frames/comet/README.md) | Teardrop speedster: a cobalt monocoque with a cyan visor | 6 mm, one-piece plate | 306.9 mm, stretched X | four TPU landing pods, belly 12.2 mm up | a teardrop section, a cyan halo visor across the nose under the camera window, a rocket-nozzle tail cowl (styling only: the bore is blind); no GPS |
| [Eagle 7"](../../frames/eagle/README.md) | Stealth fighter: a graphite shell with a knife-edge chine and gold trim | 6.5 mm, one-piece plate | 304.0 mm, deadcat | four raked eight-sided TPU claws, belly 18.2 mm up | a chine flaring 7 % outward, twin outward-canted V-fins round the SMA turret, gable-ridged arm covers in front and rear versions; no GPS |
| [Valkyrie 7"](../../frames/valkyrie/README.md) | Winged interceptor: a pearl-white gull-wing canopy with amethyst strakes | 6 mm, one-piece plate | 305.1 mm, deadcat | four raked TPU claws (Eagle's design), belly 16.2 mm up | gull-wing flanks, twin swept winglets round a central SMA spire, amethyst strakes with four gills each; no GPS |

Layouts in one line each: a **true X** puts the motors on a square; a **wide X** spreads them sideways (Mirage: 114 x 106 mm from the centre); a **stretched X** lengthens them (Comet: 107 x 110 mm); a **deadcat** sets the front motors wider than the rear ones and a little closer to the middle (Hawk: front motors at 118 x 97 mm, rear at 105.5 x 110 mm), the classic way to push the front props out to the sides of the camera's view. The camera's field of view is not modelled, so how much prop you still see depends on your lens and tilt (Hawk's README). The deadcats and the wide-X Fastback pay with the smallest prop tip gaps of the line (28.2 to 29.6 mm, against 34.2 to 38.6 mm on the rest).

### The numbers

From each `exports/manifest.json` and `exports/analysis/studies.txt`. The arm columns describe the free length, from the clamp exit to the motor, at the allowable (600 MPa).

| Frame | Carbon | Printed, solid (upper bound) | Arm mass | Load up / side | Stiffness up | First frequency (beam) | Mass limit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Griffin 7" | 230.4 g | 233.9 g | 19.4 g | 1166 / 2504 N | 84.1 N/mm | 179 Hz | 275 g |
| Badger 7" | 248.7 g | 239.2 g | 20.1 g | 1341 / 2347 N | 112.4 N/mm | 206 Hz | 290 g |
| Mirage 7" | 216.3 g | 198.6 g | 18.8 g | 1020 / 2356 N | 64.3 N/mm | 157 Hz | 265 g |
| Vulcan 7" | 232.7 g | 219.8 g | 19.7 g | 1213 / 2602 N | 86.6 N/mm | 181 Hz | 285 g |
| Blizzard 7" | 198.7 g | 176.3 g | 16.1 g | 882 / 2210 N | 57.8 N/mm | 149 Hz | 240 g |
| Hawk 7" | 200.7 g | 186.3 g | 16.6 g | 859 / 2152 N | 53.4 N/mm | 143 Hz | 250 g |
| Fastback 7" | 199.7 g | 184.3 g | 16.4 g | 870 / 2179 N | 55.5 N/mm | 146 Hz | 245 g |
| Comet 7" | 184.4 g | 166.8 g | 16.4 g | 838 / 1958 N | 48.6 N/mm | 137 Hz | 215 g |
| Eagle 7" | 205.8 g | 173.1 g | 18.6 g | 1032 / 2384 N | 66.6 N/mm | 159 Hz | 225 g |
| Valkyrie 7" | 187.9 g | 162.9 g | 17.0 g | 871 / 2110 N | 50.5 N/mm | 139 Hz | 215 g |

The mass limit is a frame check: carbon plus the six standoffs must come in under it.

## Why they are built to take hits

The line's reasoning, check by check and study by study:

- **Thickness first.** Every frame's arm study runs the same taper at 5 mm and at its chosen thickness. Badger's 8 mm arm takes 1341 N upward where the same outline at 5 mm takes 524 N; Griffin's 7 mm arm, 1166 N against 595 N. Bending strength grows with the square of thickness and stiffness with its cube, which is the cheapest durability there is. (More on this in [Arm engineering](arm-engineering.md#thick-arms-the-armor-line).)
- **A taper, not a plank.** The chosen taper carries exactly what a full-width arm carries upward at much less mass (Griffin: 1166 N at 19.4 g against 1166 N at 28.5 g for a uniform 25 mm arm). It gives up side load to do it (2504 against 4166 N), the same trade the Shell Line makes.
- **Margin over thrust.** A 7" motor pushes 14 to 18 N ([Longbow's README](../../frames/longbow/README.md)) or about 20 N ([Raptor's](../../frames/raptor/README.md)); the softest Armor arm (Comet) reaches the allowable at 838 N upward.
- **Clamped, not cantilevered off a plate edge.** Seven frames grip the arm root in double shear between 2 to 3 mm of carbon on each side, and a broken arm is a 6 to 8 mm part on the same two bolts.
- **TPU where it lands.** Every motor pad wears a TPU ring, every frame stands on four TPU legs, and Griffin and Badger put a TPU bumper in front of the camera. The stance check keeps the belly at least 10 mm off the ground; the frames' own numbers are 12.2 to 23.5 mm.
- **The armor is sacrificial.** Fuselage, belly, fairings and tail units are PETG or ASA prints. Crack one and you reprint one; the carbon behind it is what carries the loads.

> [!WARNING]
> **Frequency is the line's open question.** The Armor arms have 102 to 108 mm of free length from the clamp exit to the motor (Raptor's: 72.5 mm), and the beam model puts their first natural frequency with a 62 g motor and prop at **137 to 206 Hz**, about 8,200 to 12,400 rpm. Raptor's README rejected an arm whose FEA frequency was 203 Hz (12,200 rpm) because that is mid-throttle for a 7" motor, and on the Stinger engine the same kind of beam model reads about 15 % high against FEA (see [Arm engineering](arm-engineering.md#frequency-the-raptor-story)). No finite-element run has been made on the Armor arms. Until one has, expect to tune your filters, and treat the stiffer frames (Badger 206 Hz, Vulcan 181 Hz, Griffin 179 Hz) as the safer cruisers.

## Printing the armor

- **Materials.** PETG or ASA for the fuselage, belly, tail unit, arm fairings, side accents and cradles; TPU 95A for the motor pods, landing legs, battery pad, camera shims, nose bumpers and Hawk's action-camera pad (`action_shoe`). Every frame's README lists which is which.
- **Bed.** Every printed part is checked against a 220 mm bed (most other frames check against 180 mm). The longest prints are the fuselage tops, 166.4 mm long.
- **Bridges are budgeted, and the budgets are big.** The armor has flat ceilings inside: the fuselage top is allowed 2800 mm² of bridge (Blizzard's: 2300), the belly 1500 mm², an arm fairing 2200 mm². Print one arm fairing first: it is a small part with a big bridge budget, so it shows quickly whether your bridge settings agree with the model before you commit to the fuselage (32 to 39 g printed solid).
- **Masses are upper bounds.** The manifests compute printed masses as solid parts (PETG 1.27 g/cm³, TPU 1.21 g/cm³), so a 233.9 g "skin" on Griffin weighs less at a real infill.

More in [3D printing](../guides/3d-printing.md#armor-line-armor).

## What the checks cover

Every frame runs three groups, exactly as on Swift: frame checks, the printed-part checks, and the skin check.

| Group | What it measures |
|---|---|
| Frame | each skeleton part is one valid solid and no two overlap; every bolt has its hole with a 1.2 mm ring of material round it (stack, clamp, standoffs, motors); prop tips at least 25 mm apart; each prop 2.5 mm outside the skeleton and clear of the lollipop; the ESC, FC, receiver, VTX, camera sweep, battery, capacitor (and GPS, and action camera, where fitted) clear of the carbon; every sheet's narrowest web at least 2.0 mm; skeleton mass under the limit. Blizzard, Hawk and Fastback also check that the electronics, battery and motors clear each other, and that each arm on the quad is one of the cut files (the left arms turned over) |
| Printed parts (7 per part) | one valid solid; does not cut into the frame; clear of electronics, motors (their M3 screw heads included) and prop discs; lies on a flat face; fits a 220 mm bed; prints without supports within its budget (+5 mm²); thin-wall share under its limit |
| Skin | stands level on its four legs, and nothing else within 10 mm of the ground |
| Together | no two installed printed parts clash |

The counts for each frame are in [Choosing a frame](../choosing-a-frame.md#how-sure-is-each-one).

What is **not** checked: no FEA and no frequency check against motor rpm (see the warning above), no thermal model for the VTX in its tail tray, bridges measured on the mesh rather than on a printer, and the usual: statics, not crashes.

> [!IMPORTANT]
> **How the armor is held is not modelled.** Only the cradles and the VTX tray have screw holes. The fuselage and the belly meet at the parting line without bosses, and the legs, rails, bumpers and tail units have no holes: bond, tape or tie them, and test it before you fly. The motor screw heads, by contrast, are modelled: each motor's four M3 heads (5.5 x 3 mm, anywhere along the 16 x 16 to 19 x 19 slots) are an obstacle for every printed part, and every leg, ski and pod carries a pocket for each. The seven sandwich frames got their pockets last (their legs had overlapped the heads by 70 to 274 mm³ per corner); each README's "What the checks found and fixed" says what changed.

## How to make an eleventh

The template was built to be copied. The recipe:

1. **Pick the closest sibling.** For a sandwich frame: Griffin (true X with GPS), Hawk (deadcat with an action camera), Fastback (wide X without GPS). For a one-piece plate: Comet (stretched X), Eagle or Valkyrie (deadcat).
2. **Copy and rename.** `cp -r frames/griffin frames/<new>`, then `rm -rf .venv exports uv.lock`, rename `src/griffin`, and change the package everywhere it is named: `pyproject.toml` (name, description, `[project.scripts]`, packages), every `from griffin import ...`, the tests, `SLUG` and the document name in `export.py`. Write a new `frame.json` with `"collection": "armor"`. Then `uv lock && uv sync --frozen`.
3. **Set the bones in `params.py`.** `LAYOUT`, `WHEELBASE` and the four `MOTORS`; `ARCH`; `T_BOTTOM`, `T_ARM`, `T_CLAMP`, `T_DECK` (or `T_PLATE`); the taper `W_CLAMP` to `W_MIN`; `Z_GROUND` for the belly clearance you want; `MASS_LIMIT`; `HAS_GPS`, `HAS_GOPRO`. If you start from Blizzard, which has no switches, these live in different places: start from Griffin instead.
4. **Draw the face in `shell.py`.** Write a new `_section_half` (the cross-section), adjust `TOP_STATIONS` and `BELLY_STATIONS` (the plan shape), then the tail unit, landing leg, motor pod and arm fairing. Add your signature parts.
5. **Register the parts** in `accessories/__init__.py`: material, bed face, quantity, a palette colour key, and bridge and overhang budgets close to what the part really measures (start at zero, read the check, set the budget, write down why). Add the colours to `PALETTE` in `render.py` and an exploded-view offset in `gallery.py`.
6. **Run the loop.** `uv run --frozen <cli> check`, then `analyse`, then the tests, `export`, `render` and the README. Look at the frequency column before anything else if you change the arm.

The first check usually fails in one of these ways:

| Failing line | Usually means |
|---|---|
| `<part>: clear of electronics, motors and prop discs` | a piece of armor reaches into a prop disc or the camera's sweep: narrow it or move it |
| `<part>: does not cut into the frame` | a shape ignores `carbon_room()`: subtract it |
| `<part>: prints without supports` | a new flat ceiling: reshape it, or set an honest budget |
| `stands level on 4 landing legs, ...` | something hangs lower than the legs, or the legs are not all at `Z_GROUND` |
| `prop <quad>: skeleton 2.5 mm outside its disc` | the new outline or a wider wheelbase study moved the body into a prop |
| `skeleton mass under <n> g` | thicker sheets: raise the limit only with a reason in the README |

Then follow [Adding a frame](../hacking/adding-a-frame.md) for the catalog entry, the README and CI.

See also: [Anatomy](anatomy.md#the-armored-sandwich-armor-line) for the vocabulary, [Arm engineering](arm-engineering.md) for the arm numbers, and [The Shell Line](the-shell-line.md) for the code this template grew out of.
