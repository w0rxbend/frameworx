# Swan 3.5"

> No carbon, no CNC shop, no excuses: a 3.5" frame that comes off your printer whole.

![Swan 3.5": the PA-CF unibody, the pale cocoon canopy and the orange TPU fin, assembled with motors and props](exports/renders/hero.png)

Swan is a 3.5" frame that is **printed, all of it**: not a gram of carbon, not a gram of aluminium.
Two structural parts in PA-CF, four soft parts in TPU, and a small PA-CF clamp under each motor. Seen from above, the arms curve like wings and
flow out of the body through 6 mm fillets; on top sits a streamlined cocoon of a canopy. The
inspiration: one-piece printed frames with a rounded body and windowed arms.

It is a project in its own right, with its own geometry and its own numbers. The renderer, the
print checker and the exporter came from two earlier frames of mine, [Longbow 7.5"](../longbow/) and
[Apex 5"](../apex/).

## At a glance

| | |
|---|---|
| Props | 3.5" (88.9 mm) |
| Layout | **wide X**: motors at ±62 × ±52 mm, 161.8 mm diagonal |
| Motors | 1804 to 2004, four M2 on a 12 mm circle (makers write "12x12") |
| Structural parts | `unibody` (floor + tub + 4 arms + motor collars) and `canopy`, both PA-CF |
| Frame mass | ≤ 71.5 g (54.2 + 17.3 g printed 100 % solid; real infill only makes it lighter) |
| Stack | 20×20 M2: ESC, FC, analog VTX |
| Camera | 19 mm, tilt 20 to 40° |
| Battery | 4S 650 to 850 mAh (30×68×28 mm), **under the floor** |
| Stance | on four TPU legs under the motors, 5.0 mm of air under the battery |
| Print bed | everything fits 180×180 (Bambu A1 mini); the unibody is 154×134 mm |
| Supports | **none**, for any part (see [Printing](#printing)) |

## What it is, and why it looks like this

Most printed frames are carbon frames that someone sent to a printer: flat plates, copied outlines,
and arms that flex like a ruler. Swan starts from the other end. It asks what shape a frame should
take when the material is a printed polymer, and then lets the numbers draw it:

- the arms are **tall trusses** that taper towards the motor, because height is what a soft material
  needs and the bending moment falls to zero at the tip;
- the canopy is a **cocoon** whose inside is computed so that it prints standing on its rim with no
  supports at all;
- the battery is **slung underneath**, so nothing interrupts the line of the canopy and the canopy
  never needs a flat landing pad on top.

The result looks like a small white-bodied bird with graphite wings. Function came first; the looks
are a free bonus.

## What it is sized for

The electronics are modelled as envelopes: common published outer sizes for 3.5" class parts,
rounded up, not any one product (`src/swan/gear.py`). If your part fits inside the envelope, the
clearance checks have already covered it.

| Item | Envelope the checks use | Notes |
|---|---|---|
| Props | 88.9 mm disc, 2.5 mm keep-out margin | blade sweep band from 0.5 to 8.5 mm above the bell |
| Motors | 25.2 mm bell, 16 mm tall, four M2 on a 12 mm circle | the widest bell of 1804 to 2004 in the [drawings read](#where-the-motor-screws-go), an 1806 |
| ESC, FC, VTX | 27×27×5 mm each, 20×20 mounting | stacked on the unibody bosses; analog VTX on top |
| Receiver | 11×16×3 mm | a small ELRS receiver, on the floor in the tail |
| Camera | 19 mm wide, 14 mm lens | swept through 20 to 40° of tilt in 5° steps |
| Battery | 30×68×28 mm | 4S 650 to 850 mAh, on a 1.6 mm TPU pad under the floor |

Confidence: the envelopes are generous on purpose. They are not measurements of a specific build, so
check your own parts against the numbers above before you print.

### Where the motor screws go

Makers print one number twice, "12 x 12". It is the **diameter** of the circle the four screws stand on, once for each
pair of opposite holes, so each hole is 6 mm from the motor's axis. Up to December 2026 this frame put them on the
corners of a 12 mm square instead, 8.5 mm out, and no motor would have bolted on. **Do not print a unibody, a leg or a
clamp from an older download.**

| | Before | Now |
|---|---|---|
| Motor screws from the axis | 8.5 mm | **6.0 mm** |
| Where they stand | square to the frame, one of them in the leads' way | at 45° to the arm, the leads between two |
| Hole under the shaft | 7 mm | 6 mm: 1.85 mm of wall to the screws |
| Slot in the collar for the leads | 7 mm | 8.5 mm |
| Landing legs | straight out to the sides | out along the arms, between two screws |
| Clamp plate round the screws | 24.8 mm across | 21.2 mm |

[`motors.py`](src/swan/motors.py) lists what four motors' drawings give (1804, 1806, 2004 and 2005), and
[`motorfit.py`](src/swan/motorfit.py) puts those motors on all four pads: the screws pass, their heads and the motor's
foot are carried, at least 1.2 mm of plastic stands round every hole, the shaft's end turns free, the thread is filled,
nothing touches the bell, the leads have a way out through the collar and the key reaches every head past the leg. The
circle comes from the drawings, never from the frame's own parameters. `tests/test_motors.py` drills the old square
again, in the pad and in the clamp, and sees it refused.

## Design decisions, and why

### Wide X: room for the nose

**Bottom line:** the motors sit further apart in X than in Y. That keeps the strip |x| < 15 mm clear
of every prop disc at any Y, and that strip is exactly where the nose and its 19 mm camera live. A
true X with the same clear nose would be 13 mm bigger across the diagonal.

The mental model: the 19 mm camera sits between the front props. Let the props come closer than
15 mm to the centre line and they chew the nose. So the X spacing is set by the nose, and the Y
spacing by the smallest gap allowed between prop tips: 13.5 mm, which is Apex's 20 mm on 5.1"
props scaled down to 3.5".

| Layout | X, mm | Y, mm | Diagonal | Clear nose, ±mm | Tip gap front to rear | Inertia: roll / pitch |
|---|---:|---:|---:|---:|---:|---:|
| true X, smallest | 51.2 | 51.2 | 144.8 | **4.2** (the camera does not fit) | 13.5 | 0.68 / 0.97 |
| true X with a clear nose | 62.0 | 62.0 | 175.2 | 15.0 | 35.0 | 1.00 / 1.42 |
| **wide X (Swan)** | **62.0** | **52.0** | **161.8** | **15.0** | **15.1** | **1.00 / 1.00** |

The trade-off: in roll, Swan is heavier than the smallest X (0.68 → 1.00, counting motor mass
alone); in pitch it is almost the same. Forward flips come easy, rolls are a touch slower.

### Arms: a fully stressed truss

**Bottom line:** each arm is tall at the body (13 mm) and falls smoothly to the motor collar (7 mm).
Inside it are two chords with diagonal ribs between them. Every chord section is sized for the same
220 N vertical hit, so a chord is exactly as wide as it needs to be at that point and no wider. At
equal mass the truss is about twice as strong sideways as a solid arm.

The mental model: a printed plate is not carbon. PA-CF is roughly 14 times softer, so a flat 5 mm
arm copied from a carbon frame bends like a ruler. Stiffness grows with the cube of height, so height
at the root buys the most. After that, material stays only where the bending moment is.

The chord formula: two chords of width c and height h carry a moment M = F·(L − u), so
c = 3·F·(L − u) / (σ·h²). The floor is 2.4 mm, six lines of a 0.4 mm nozzle.

| Arm (tub wall to motor collar) | g | Stiffness up, N/mm | Stiffness sideways, N/mm | Force up, N | Force sideways, N | First mode, Hz |
|---|---:|---:|---:|---:|---:|---:|
| flat 5 mm (as if it were carbon) | 4.4 | 15 | 226 | 100 | 438 | 107 |
| flat 8 mm | 7.1 | 63 | 362 | 255 | 701 | 215 |
| solid, 13 → 7 mm | 9.2 | 140 | 472 | 407 | 866 | 318 |
| truss with 2.4 mm chords | 5.5 | 43 | 306 | 121 | 558 | 179 |
| solid, narrowed to Swan's mass | 6.2 | 95 | 146 | 275 | 396 | 264 |
| **fully stressed truss (Swan)** | **6.2** | **65** | **384** | **220** | **767** | **219** |

Full table: [`exports/analysis/studies.txt`](exports/analysis/studies.txt).

What that means, honestly:

- **Against a flat 8 mm arm:** 13 % lighter and slightly stiffer. The vertical force is 14 % lower,
  the sideways force 9 % higher.
- **A solid arm of the same mass is stronger vertically:** +45 % stiffness and +25 % force. The truss
  wins sideways instead: 2.6× the stiffness and 1.9× the force. I picked the truss because gate posts
  and branches hit from the side. That is a trade-off, not "the truss is better at everything".
- **Thin 2.4 mm chords are a trap:** 121 N. The first version of Swan had exactly those. The study
  showed they were no better than a solid arm, so the chords became fully stressed.
- 220 N is roughly 80 times the thrust of a 2004 motor on 3.5" props (~2.5 to 3 N). Crash loads are
  dynamic and are not modelled here.
- The model is an Euler-Bernoulli beam with E = 4.2 GPa and σ = 60 MPa, typical data-sheet values
  for PA-CF along the print lines. **Not verified by a physical test.**
- The arms print lying flat, so bending stretches the extruded lines themselves rather than the bonds
  between layers. That is the strongest direction a printed part has.

![The unibody: four fully stressed truss arms, motor collars, stack bosses and camera cheeks](exports/renders/unibody.png)

### A canopy that prints standing on its rim

**Bottom line:** the canopy is a streamlined cocoon with a superellipse cross-section, and it prints
standing on its lower rim with no supports. The cavity inside never leans inward faster than 45°.
The ceilings inside are flat and step down in terraces towards the nose and the tail, so every
ceiling is a bridge rather than an overhang.

How it is computed: for every section along the length, the inner contour is the largest one that
keeps 1.6 mm of wall and never leans in faster than 45°:
`x(z) = min over z₂ ≥ z of (inset(z₂) + (z₂ − z))`.
The ceiling is the highest flat stretch up to about 16 mm wide. A step between two terraces takes
0.3 mm of length for 2 mm of rise, so the steps are nearly vertical.

The trade-offs:

- Bridges inside: 1472 mm² in total, the widest **23.3 mm**. Modern printers handle that, but the
  underside of a bridge will sag a little. It is invisible from outside.
- Overhangs: 98 mm², at the top edges of the camera window, the gills and the fin slot.

### The battery rides underneath

The decision: the battery hangs under the unibody on a 12 mm strap. The strap runs through two slots
in the floor, between the stack bosses.

- **Why:** the top stays one clean cocoon line. The canopy needs no flat pad for a battery, so it can
  print standing up. The centre of mass drops, so the quad flies calmer, which suits a cinematic
  style.
- **The cost:** it is less flickable in freestyle than a top-mounted pack, and the quad needs legs. The
  `battery_pad` between the floor and the pack is there for grip only; it keeps nothing off the ground.

### Legs, so it does not land on its LiPo

**Bottom line:** four TPU legs under the motors put the ground at Z −34.6, 5.0 mm below the battery (the
strap uses some of that).

The mental model: the motors are already the widest points of the quad, and their screws are already
there. So each `landing_leg` is a TPU flange under the motor pad with one hollow leg beyond it, in line
with the arm and raked out by 12°. A rigid `leg_clamp` goes under the flange. Four posts on it pass through the flange and
bear straight on the pad, so the motor screws clamp plastic to plastic, and the soft TPU is only pinched.

- The feet stand at ±77 × ±64 mm, far outside the battery's footprint, so it no longer rocks on the pack.
- **The cost:** 3.7 g under each motor (leg and clamp), which takes the arm's first mode from 219 to 208 Hz.
- The legs bend in a hard landing: that is their job. They are not a crash structure, and a rock between
  the feet can still reach the battery.

## The parts

![Exploded view: unibody, canopy and the TPU parts](exports/renders/frame_exploded.png)

| Part | Material | Qty | What it does |
|---|---|---:|---|
| `unibody` | PA-CF | 1 | 2 mm floor, tub up to Z 9, four truss arms, motor collars, stack bosses, camera cheeks, strap slots |
| `canopy` | PA-CF | 1 | the cocoon: camera window, gills over the ESC, fin socket; 4 posts pulled down by M2 screws from below |
| `motor_bumper` | TPU 95A | 4 | a soft ring round each motor collar |
| `landing_leg` | TPU 95A | 4 | a flange under each motor pad and a hollow raked leg: what the quad stands on |
| `leg_clamp` | PA-CF or PETG-CF | 4 | a rigid plate that holds the flange; the motor screws bear on it |
| `battery_pad` | TPU 95A | 1 | grip mat between the floor and the battery, with holes for the screw heads |
| `antenna_boot` | TPU 95A | 1 | the tail fin: VTX antenna zip-tied along its edge, RX leads out of a "T" at the top |

The four M2 canopy screws go in from below, through the unibody posts into the canopy's columns. The
battery covers them, so not one screw shows from above.

![The tail: the antenna fin in its socket](exports/renders/tail.png)

![The TPU parts](exports/renders/accessories.png)

## What the checks found, and what changed

The checks are code, and they run before anything gets exported. Some of them changed the design:

- **Thin chords looked clever and were not.** The first Swan had constant 2.4 mm truss chords. The
  arm study put them at 121 N, no better than a plain solid arm, so every chord section is now sized
  for the 220 N design load instead.
- **The wall test needed a second opinion.** The thin-wall test fires rays from random points on the
  surface. On the canopy, 4.2 % of the hits under 1 mm land on the edges of the camera window, the
  gills and the fin slot rather than on the walls. So the canopy gets a looser share in the ray test
  plus a second, exact test that slices straight across its side walls: 1.60 mm.
- **The first Swan landed on its battery.** The pack hung 29.6 mm below the floor and nothing else reached
  that far, so the bare LiPo took every landing, on a base 30 mm wide. Now there are
  legs, and six landing checks: the air under the pack, four level feet outside its footprint, the thread in
  the motors, the clamp's posts on the pad, the clamp's hold on the leg, and room for the screws and the
  driver. Tests feed them short legs, a missing leg, wrong screws, a clamp without posts and one with a slack
  leg hole, and see them fail.
- **The motor holes were on a square**, and one of the screws stood in the way of the leads. See
  [Where the motor screws go](#where-the-motor-screws-go).
- **The inside of the canopy is derived, not drawn.** The cavity comes out of the 45° rule and the
  bridge limit, and the check then measures the result: the widest bridge is 23.3 mm against a
  25 mm limit.

Current status:

- Frame: **46/46** (`uv run swan check`): 29 frame rows, 6 landing rows and 11 motor rows. The checks cover:
  - the unibody and the canopy do not intersect;
  - every screw has its hole with wall all round it;
  - prop tips 15.1 mm apart, a clear nose of ±15 mm;
  - the frame stays ≥ 2.5 mm outside every prop disc, and each motor bell spins free of its collar;
  - all the electronics fit, the camera at 20 to 40°, the battery;
  - a 180 mm bed, and support-free printing within the declared limits;
  - walls: unibody ≥ 1.2 mm, canopy ≥ 1.0 mm, and the canopy's sides in exact slices 1.60 mm;
  - the widest bridge under 25 mm;
  - frame mass under 75 g.
- Accessories: **5/5**, with at least 7 checks each: one solid, does not cut into the frame, clears the
  electronics and the prop discs, lies on a flat face, fits the bed, prints without support, walls
  ≥ 0.9 mm. They do not intersect each other either.
- Tests: **50 passed** (`uv run pytest`). Lint: `ruff` is clean.

## Printing

![The two structural parts as they sit on the bed](exports/renders/print_plate.png)

- **Material:** PA-CF is best; PETG-CF works. PETG-CF is roughly 30 % softer, so the arms will flex
  more. Use a hardened 0.4 mm nozzle.
- **Unibody:** flat on its floor, as exported. 4 walls, 40 to 60 % infill (the arms are so narrow
  they come out almost solid anyway). Its only bridges and overhangs are the tops of the camera pivot
  holes: 1 mm² and 4 mm².
- **Canopy:** standing on its rim, as exported. Part cooling fan at full for the bridges.
- **Legs:** the leg prints upside down on its flange, foot in the air (its closed end bridges 7 mm). The
  clamp is PA-CF or PETG-CF, solid, posts up. Do not print it in TPU: the motor screws bear on it.
- **TPU:** the bumpers and the mat print flat, the fin on its side. Every hole in the fin is vertical.
- Dry PA-CF before printing (8 h at 80 °C), or it loses strength.

## Assembly

1. Motors and legs together: hold a `landing_leg` under the pad, its leg pointing away from the
   body in line with the arm, slide a `leg_clamp` up
   over the leg until its posts sit in the flange, and drive four **M2×10** from below. They cross 2 mm of
   clamp, 1.9 mm of post and 3.5 mm of pad, which leaves 2.6 mm in the motor; go no deeper
   than 3. Without the legs the same motor takes M2×6 (2.5 mm). Run the wires through the collar's slot towards the body,
   over the arm; stretch a
   `motor_bumper` over each collar.
2. The 20×20 stack onto the unibody bosses: ESC, FC, VTX, on rubber grommets.
3. The camera between the cheeks: M2 screws from the sides through the canopy and the cheeks; the
   tilt is held by friction.
4. The receiver goes on the floor in the tail; push the `antenna_boot` fin into the tail socket and
   fix the antennas to it.
5. The canopy onto the tub, 4× M2×16 from below. The `battery_pad` under the floor, the battery on
   its strap.

Props stay off until the bench work is done, and the LiPo gets the usual respect: storage charge,
no puffy packs, no charging unattended. Then check your local rules before the first flight.

## Rebuild it

Everything above is generated by code, so you can change a number and rebuild the lot. You need
[uv](https://docs.astral.sh/uv/); renders need a display, so headless machines use `xvfb-run`.

```sh
cd frames/swan
uv sync
uv run swan check      # frame and accessory checks
uv run swan analyse    # layout and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run swan export   # without the variable: everything except the .FCStd
xvfb-run -a uv run swan render
uv run swan all        # check, analyse, export and render in one go
uv run pytest
```

The numbers live in [`src/swan/params.py`](src/swan/params.py).

## What is in `exports/`

```
exports/
  print/      stl/, 3mf/, step/: all 7 parts, already in their print orientation
  assembly/   swan_frame.*, swan_complete.*, Swan-3.5inch.FCStd (FreeCAD 1.1)
  analysis/   studies.json / .txt
  renders/    every picture; GALLERY.md lists them
  manifest.json
```

There are no CNC files: nothing on Swan is cut from sheet.

## Known unknowns

- Material properties are data-sheet values for the PA-CF class, not measurements. Printed parts
  depend heavily on the printer, the drying and the settings.
- 71.5 g is an upper bound (100 % material). A typical carbon 3.5" frame is lighter, around 40 to
  55 g. That is the price of a fully printed frame.
- The legs are sized with a typical TPU modulus (40 MPa) and an assumed 0.40 kg all-up weight. How they take
  a real landing is untested.
- The analysis is static. Real crashes are dynamic, and the weakest spot of the model is layer
  delamination when a hit lands at an angle to the layers.
- The thin-wall test fires rays from random points on the surface. On the canopy, 4.2 % of the hits
  under 1 mm land on the edges of the window, the gills and the slot. That is why the canopy's sides
  get a separate exact test by slices, which reads 1.60 mm.
- No motor was measured by hand. The circles and bells are printed on the makers' drawings; feet, recesses and heights
  were scaled off them, to about 0.3 mm. No maker prints how deep a screw may go, and none of these four drawings shows
  the windings: 3 mm at most is my own limit. None gives the leads' size either: 8 × 3.4 mm is assumed. Hold your motor
  on the printed pad before you solder.
- A 2005 bolts on, but its 26.8 mm bell is wider than the collar (26.6 mm inside) and does not fit in it. It turns free
  because its lower edge stands 0.95 mm above the collar's rim. The props and the arm study were not redone for it.
- Printability is checked geometrically (bridges, overhangs, walls), not on a real printer.

## Licence

Code: GPL-3.0-or-later ([`LICENSE`](../../LICENSE)). Design files and exports (STEP, STL, 3MF,
FCStd, renders): CERN-OHL-S-2.0 ([`LICENSE-HARDWARE`](../../LICENSE-HARDWARE)).
