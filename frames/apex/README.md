# Apex 5"

> A 5" freestyle frame that showed up dressed as a supercar, and did the maths to back it up.

![Apex 5": white body shell, red rear wing and splitter, carbon arms, assembled with motors, props and battery](exports/renders/hero.png)

Apex is a 5" freestyle frame in supercar clothes: a clean white body, **not one visible screw**,
every wire tucked away. Under the bodywork sits a frame designed by the numbers: **compact** for
agility, with **fully stressed arms** for strength.

It is a project in its own right: its own geometry, its own calculations, its own checks. The render,
print-check and export tooling came from [Longbow 7.5"](../longbow/) (my own infrastructure); the
frame design is new. [Swan 3.5"](../swan/) later borrowed Apex's prop tip-gap rule, scaled down.

## At a glance

| | |
|---|---|
| Props | 5.1" (129.5 mm), 21.8 mm between tips |
| Wheelbase | 214 mm, true X |
| Motors | 2207 / 2306, 16×16 M3 |
| Arms | 4 separate arms, 6 mm carbon, width tapering 20 → 12 mm |
| Plates | bottom 2 mm, press 2 mm, top 2 mm |
| Carbon | 135 g (+ 3.5 g of aluminium standoffs) |
| Stack | 30.5 and 20×20, 22 mm bay |
| Video | 30×30 digital VTX in the tail, 19 mm camera, tilt 20 to 50° |
| Battery | 6S 1100 to 1300 mAh (35×70×35 mm), on the roof |

## What it is, and the idea behind the style

Freestyle frames tend to look like what they are: a stack of plates with electronics zip-tied on. Apex
dresses the same honest carbon skeleton like a supercar, and makes every piece of the costume do a
job:

- the **body shell** is a white skin flush with the carbon's edge, with racing gills over the ESC and
  scoops for the props;
- the **rear wing** is the antenna mast;
- the **engine cover** has louvres over the VTX heat sink and a slot for a **tail light**;
- the **front splitter** puts a lip ahead of the lens that takes frontal hits;
- **arm covers** hide the motor wires, and **motor skids** take the landings: they are the lowest thing
  on the quad, screw heads included.

No screw shows: the body slides down the standoffs and is held by the top plate; the engine cover and
the wing are screwed in from below, through the bottom plate.

## What it is sized for

The electronics are modelled as envelopes, common published outer sizes rounded up, not any one
product (`src/apex/gear.py`). Anything that fits inside them has been through the clearance checks.

| Item | Envelope the checks use | Notes |
|---|---|---|
| Props | 129.5 mm disc (5.1"), 2.5 mm keep-out margin | tip gap ≥ 20 mm is a hard check |
| Motors | 28 mm bell, 17 mm tall, 16×16 M3 | 2207 / 2306 class |
| 4-in-1 ESC | 38×38×6 mm, 30.5 holes | on soft mounts, at the bottom of the bay |
| Flight controller | 36×36×6 mm | 30.5 or 20×20, M3 |
| Receiver | 11×16×3 mm | a small ELRS receiver |
| Digital VTX | 30×30×10 mm with its heat sink | in the tail, on 2 mm nylon spacers; M2 at 25.5 mm |
| Camera | 19 mm wide, 14 mm lens | swept through 20 to 50° of tilt |
| Battery | 35×70×35 mm | 6S 1100 to 1300 mAh, on the roof |

Confidence: these are envelopes, not your parts. Electronics and battery masses in the studies are
typical values too.

## Design decisions, and why

### Agility: the smallest safe wheelbase

**Bottom line:** 214 mm is the smallest wheelbase that keeps at least 20 mm between prop tips (the
minimum is 211.4 mm, plus about 2.6 mm of margin for prop flex).

The mental model: the closer the motors sit to the centre, the lower the moment of inertia, so the
quad starts flips and rolls faster. Bring the props too close, though, and each one flies in its
neighbour's wash.

| Wheelbase, mm | Tip gap, mm | Flip acceleration | Yaw inertia |
|---:|---:|---:|---:|
| 200 | 11.9 | 1.04 | 0.88 |
| 210 | 19.0 | 1.01 | 0.97 |
| **214** | **21.8** | **1.00** | **1.00** |
| 225 | 29.6 | 0.97 | 1.10 |
| 240 | 40.2 | 0.92 | 1.24 |

For comparison: a typical 5" frame at 225 mm is about 3 % slower into a flip and about 10 % "heavier"
in yaw. The difference is small, and it comes from a rigid-body model with typical masses (40 g per
motor, 520 g of body).

### Strength: the fully stressed arm

**Bottom line:** at the mass of a straight 14 mm arm, the tapered arm takes **43 %** more vertical
impact and **23 %** more from the side. In vertical strength it equals a full 20 mm arm while being
32 % lighter.

The mental model: the bending moment from a hit on the motor peaks where the arm leaves the plates
and falls to zero at the motor. So the arm's width falls with the moment, and the carbon sits where
it works.

| Arm (free length) | g | Stiffness up, N/mm | Force up, N | Force sideways, N | First mode, Hz |
|---|---:|---:|---:|---:|---:|
| straight 14 mm | 7.7 | 221 | 854 | 1993 | 366 |
| straight 20 mm | 11.0 | 316 | 1220 | 4068 | 433 |
| **tapered 20 → 12 mm (Apex)** | **7.5** | **239** | **1220** | **2445** | **381** |
| tapered, 5 mm thick | 6.2 | 138 | 847 | 2037 | 291 |

Full table: [`exports/analysis/studies.txt`](exports/analysis/studies.txt).

Trade-offs and limits:

- **Sideways**, the taper is weaker than a full 20 mm arm (2445 N against 4068 N). It would break
  not at the plates but where the taper ends (u = 72 mm).
- 5 mm thick saves 1.3 g per arm but is 31 % weaker. I kept 6 mm.
- The table's 40 g on the tip is the motor and the prop. A `motor_skid` with its tread and washers adds
  4.6 g, which takes the first mode from 381 to 361 Hz.
- The model is an Euler-Bernoulli beam, E = 60 GPa, strength 600 MPa. **Not verified by a physical
  test.**

### The arm roots lock together

Each arm's root fills its own quarter of the body. The roots bear on each other along the centre
lines across a 1 mm gap, so a hit on one arm is partly shared with its neighbours. Every arm is held
by 4 screws: two stack screws, a standoff and its own bolt; the front arms also by a splitter screw.
The arms come in two shapes (front and rear), each cut twice, with the second copy flipped.

![Exploded frame: bottom plate, four arms, press plate, standoffs, top plate](exports/renders/frame_exploded.png)

![Cut sheet](exports/renders/cut_sheet.png)

## The supercar bodywork

![The tail: rear wing antenna mast, engine cover and tail light](exports/renders/tail.png)

| Part | Qty | What it does |
|---|---:|---|
| `body_shell` | 1 | white body flush with the carbon; camera cheeks, gills over the ESC, prop scoops, ports for the wires |
| `engine_cover` | 1 | the "engine cover" over the VTX: louvres over the heat sink, a slot for the tail light |
| `tail_light` | 1 | a clear tail-light strip (a red LED strip sits behind it) |
| `rear_wing` | 1 | the rear wing doubles as the antenna mast: 2 VTX antennas 90° apart, the RX antenna in the middle |
| `front_splitter` | 1 | splitter under the nose; the lip ahead of the lens takes frontal hits |
| `arm_cover` | 4 | a channel under each arm with the motor wires inside |
| `motor_skid` | 4 | a rigid 2 mm plate (PA-CF or PETG-CF) under each motor, clamped by the motor screws |
| `skid_tread` | 4 | the TPU under that plate: the quad stands on these four, 1.1 mm clear of the next lowest thing |
| `battery_pad` | 1 | grip mat |
| `gopro_mount` | 1 | action-camera mount on the nose of the roof |

"Not one visible screw": the body sits on the 4 standoffs and is held down by the top plate. The
engine cover and the wing are screwed in from below, through the bottom plate.

![Every printed part](exports/renders/accessories.png)

## What the checks found, and what changed

- **The mass target lost, honestly.** I first set a target of under 130 g; the frame came out at
  142 g. Windows in the arm roots saved 7 g (down to 135 g), and after that I raised the limit to
  140 g. That puts Apex in the heavy-duty 5" class (typically 110 to 150 g). It could be lighter with
  5 mm arms, but those are 31 % weaker, so no.
- **The wheelbase is a result, not a guess.** The wheelbase study finds the smallest one that keeps a
  20 mm tip gap (211.4 mm), and a test keeps the chosen 214 mm within 5 mm of it.

- **The first motor skid was wrong twice.** It was a 3 mm TPU puck with wells right through it, so the
  screw heads passed the wells and sat on the carbon: nothing held the puck, and the "3 mm longer" motor
  screws the notes asked for would have gone 3 mm deeper into the motor, towards the windings. It was not
  even the lowest part: it ended at Z -1.0, above the arm covers (Z -2.0) and the splitter (Z -2.4). Now a
  rigid plate is clamped under the screws, a TPU tread is shut in under it, and the ground is at Z -5.5.
- **A check that could not fail is gone.** The old puck carried the row "screw heads sit inside it", always
  true. It is replaced by seven landing rows that measure the thread in the motor (3 to 4.5 mm), the plate
  under each washer, the clear shank, the tread's retention, the heads' recess and the lowest point of the
  whole quad. Tests feed them the old puck, a longer screw and a tread with no flare, and see them fail.

Current status:

- Frame: **42/42** (`uv run apex check`): 35 frame rows and 7 landing rows. The checks cover bolts through every plate they clamp; the
  roots bearing on each other; the props (≥ 2.5 mm from the frame); a tip gap ≥ 20 mm; all the
  electronics; a camera tilt of 20 to 50°; a minimum carbon web of 2.1 mm; the mass.
- Accessories: **10/10**, every check passed (no cutting into the frame, clear of the electronics and
  prop discs, support-free printing, walls ≥ 0.9 mm), 0 clashes between them.
- Tests: **63 passed** (`uv run pytest`). Lint: `ruff` is clean.

## Printing and cutting

- **Carbon:** everything in `exports/cnc/` is woven carbon plate; the thickness and the quantity are
  in each file name (`arm_front_6mm_x2` means 6 mm, cut two). Send the DXFs to the CNC shop.
- **Skid plates:** PA-CF or PETG-CF, printed solid. Not TPU: the motor screws clamp this part.
- **Body parts:** TPU 95A by default, for crash resistance. PETG gives you the gloss, but it will
  crack in a crash. The `tail_light` wants clear PETG or clear TPU.
- **Orientation:** the files in `exports/print/` are already laid on the bed. The body shell prints
  standing on its foot with 3 perimeters (the wire ports bridge 13 mm); the engine cover and the rear
  wing print upside down; the tail light prints on its flange's face.

## Assembly

1. Bottom plate → 4 arms (front and rear; the second of each pair flipped) → press plate. Clamp with
   the stack, standoff and arm screws.
2. Motor wires into the `arm_cover`; slide the cover onto the arm up to the motor. A `motor_skid`
   goes under each motor: push the `skid_tread`'s hub up through the plate until its flare opens, hold the
   plate against the arm with the countersink up, and drive **M3x12** motor screws up the wells, each with a
   small M3 washer (ISO 7092, 6 mm across). That puts 3.5 mm of thread in the motor. **Flying without the
   skids? Use M3x10** and no washers (4.0 mm of thread). Check both against your motor's own thread depth.
3. The VTX onto the tail (2 mm nylon spacers), the `tail_light` into the engine cover, then the cover
   with one M2 screw from below.
4. The rear wing through the roof of the engine cover, 2× M3 from below. VTX antennas into the tubes
   at the wing's ends, the RX antenna in the middle.
5. Stack, receiver, camera into the body's cheeks; the body down over the standoffs; the top plate.

Props stay off on the bench. Treat the 6S pack like the energy store it is, and check your local
rules before you fly.

## Rebuild it

Everything here is generated by code. You need [uv](https://docs.astral.sh/uv/); renders need a
display, so headless machines use `xvfb-run`.

```sh
cd frames/apex
uv sync
uv run apex check      # frame and accessory checks
uv run apex analyse    # wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run apex export   # without the variable: everything except the .FCStd
xvfb-run -a uv run apex render
uv run apex all        # check, analyse, export and render in one go
uv run pytest
```

The numbers live in [`src/apex/params.py`](src/apex/params.py).

## What is in `exports/`

```
exports/
  cnc/        DXF + STEP + STL of the carbon (thickness and quantity in the file name)
  print/      stl/, 3mf/, step/: the printed parts, already laid on the bed
  assembly/   apex_frame.*, apex_complete.*, Apex-5inch.FCStd (FreeCAD 1.1)
  analysis/   studies.json / .txt
  renders/    every picture; GALLERY.md lists them
  manifest.json
```

## Known unknowns

- The calculations are a model, not a test rig. The model's weakest point is real crashes: those are
  dynamic, and the forces here are static.
- Electronics and battery masses are typical values.
- The motor thread limits (3 to 4.5 mm) are typical for a 2207, not your motor's drawing. Turn a screw in
  by hand and check that it stops short of the windings.
- Printing is checked geometrically, not on a real printer. TPU 95A for the body is chosen for crash
  resistance; PETG would give gloss but cracks on impact.

## Licence

Code: GPL-3.0-or-later ([`LICENSE`](../../LICENSE)). Design files and exports (DXF, STEP, STL, 3MF,
FCStd, renders): CERN-OHL-S-2.0 ([`LICENSE-HARDWARE`](../../LICENSE-HARDWARE)).
