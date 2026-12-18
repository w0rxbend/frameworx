# Longbow 7.5"

> Most long-range arms are planks. Longbow's are box beams: 31 % lighter than solid 8 mm carbon, and 3.2 times stiffer.

![Longbow 7.5": carbon box-beam frame with pale TPU fairings and cyan accents, assembled with motors, props and battery](exports/renders/hero.png)

Longbow is a 7.5" long-range frame built a different way: **the arm is a box, not a plate**. Two
2 mm carbon skins (the lower one is the "keel", the upper one the "deck") sit 14 mm apart, and inside
every arm two carbon webs stand between them on glued tabs. The result is a true box beam, the same
idea as an aircraft wing spar.

It is a project in its own right: its own code, its own checks, its own renderer and exporter, with
nothing borrowed from earlier frames. That toolkit is what [Apex 5"](../apex/) and
[Swan 3.5"](../swan/) later started from.

## At a glance

| | |
|---|---|
| Props | 7.5" (190.5 mm), 35.8 mm between tips |
| Wheelbase | 320 mm, true X (every motor on a diagonal) |
| Motors | 2806.5 to 2808, 16×16 and 19×19 mounts |
| Carbon | 192 g: 2 skins, the battery plate, 8 webs (all 2 mm) |
| Aluminium | 11.5 g: 6 spacers in the cavity + 6 bay standoffs |
| Stack | 30.5 FC; the 4-in-1 ESC lives **inside** the box |
| Video | analog: VTX 20 or 30.5, 19 mm camera, tilt 10 to 40° |
| Battery | up to 46×110×46 mm (6S LiPo or 6S Li-ion 21700) on the roof |
| Tail | SMA video antenna + two RX antennas 90° apart + XT60 |

## What it is, and the idea behind the style

Long range punishes floppy arms: a 7.5" prop on a long lever shakes the gyro, and the filters have to
clean up the mess. The usual answer is thicker carbon, which is heavier carbon. Longbow takes the
aircraft answer instead: put the material far apart and tie it together with webs. The look follows
from that: a slim, flat, two-deck frame with triangular truss windows, motor wires hidden inside the
arms, and a trident of antennas standing at the tail like the fletching on an arrow.

## What it is sized for

The electronics are modelled as envelopes, common published outer sizes rounded up, not any one
product (`src/longbow/gear.py`). Anything that fits inside them has been through the clearance checks.

| Item | Envelope the checks use | Notes |
|---|---|---|
| Props | 190.5 mm disc (7.5"), 2.5 mm keep-out margin | the blades sweep Z 38 to 50, flex included |
| Motors | 34 mm bell, 21 mm tall | 2807 class; motor slots cover 16×16 and 19×19 M3 |
| 4-in-1 ESC | 46×46×7 mm | inside the cavity between the skins, on grommets |
| Flight controller | 38×38×8 mm | 30.5 mounting, in the bay above the deck |
| Analog VTX | 36×36×9 mm with its heat sink | 30.5 or 20 holes, on the deck |
| Receiver | 18×24×7 mm | a diversity receiver (ELRS / Crossfire class), lying flat |
| Camera | 19 mm wide, 14 mm lens | swept through 10 to 40° of tilt |
| GPS | 25×25×8 mm | on the GPS tray at the nose of the roof |
| Battery | 46×110×46 mm | 6S 3000 to 4500 mAh LiPo, or 6S1P / 6S2P 21700 Li-ion |

Confidence: these are envelopes, not your parts, and the motor, battery and electronics masses in the
study are typical values. Yours may differ.

## Why a box

**Bottom line:** the box arm is 31 % lighter than a solid 8 mm arm, 3.2 times stiffer, and its first
natural frequency is 1.8 times higher. The price: a 26 % lower ultimate load (1100 N against 1493 N).

The mental model: a beam's stiffness grows with the square of the distance between its flanges. Two
thin skins held far apart work like one thick plate but weigh much less. The webs are what stops the
skins sliding over each other: without them it is not a beam, just two separate plates.

I checked this with my own calculation ([`src/longbow/arm_fe.py`](src/longbow/arm_fe.py)): a plane
frame finite-element model for the "spacers only" variants, and a beam with web shear for the "with
webs" variants. The load sits on the motor axis, with 62 g of motor and prop on the tip.

| Arm | Carbon, g | Stiffness, N/mm | Ultimate load, N | First mode, Hz |
|---|---:|---:|---:|---:|
| solid 6 mm | 24.9 | 47 | 840 | 132 |
| solid 8 mm | 33.2 | 111 | 1493 | 201 |
| 2 skins, 12 mm apart, spacers only (pinned) | 13.6 | 2 | 98 | 30 |
| 2 skins, 12 mm apart, spacers only (rigid) | 13.6 | 75 | 329 | 173 |
| box 12 mm + 2 mm webs | 21.5 | 291 | 1100 | 331 |
| **box 14 mm + 2 mm webs (Longbow)** | **22.8** | **361** | **1100** | **368** |

Full table (cavity 8 to 14 mm × webs 1 to 2 mm):
[`exports/analysis/arm_study.txt`](exports/analysis/arm_study.txt).

What follows from it:

- **Spacers alone do not make a box.** Even with perfectly rigid joints they reach 75 N/mm, worse
  than a solid 8 mm arm. Hence the webs.
- **A high first mode means less vibration in the gyro.** 368 Hz sits well above the band a flight
  controller filters on a 7".
- **The tip limits the ultimate load:** the motor pad beyond the end of the webs is a plain two-skin
  cantilever. 1100 N on the motor axis is a 60 to 80 times margin over a 7" motor's thrust (14 to
  18 N).

Model assumptions: E = 60 GPa, G = 4.5 GPa, strength 600 MPa (woven 0/90 carbon), and the glue in the
tabs does not give up before the carbon does. **Not verified by a physical test.**

## Construction

![Exploded frame: lower skin, webs, upper skin, standoffs, battery plate](exports/renders/frame_exploded.png)

- **Lower skin:** a ring under each motor (Ø24, so the motor screws are reachable from below) and
  hexagonal windows.
- **Webs:** 8 identical 2 mm parts, each with 3 tabs of 10 mm on the top edge and 3 on the bottom.
  The tabs go into 2.15 mm slots through both skins and are glued with epoxy.
- **Upper skin:** the motor pads, with a hole for the motor wires next to each one.
- **A Warren truss.** Triangular windows are cut in the skins between the webs: the chords (4.8 mm)
  and the diagonals stay, and material that carries nothing goes.
- **The motor wires run inside the box** to the ESC in the middle of the cavity. They cannot rub on
  a prop and they do not get cut in a crash.
- **A 26 mm bay** above the deck holds the FC, the VTX and the receiver. The roof is the battery
  plate on 6 standoffs.

![Cut sheet](exports/renders/cut_sheet.png)

## The tail: antennas

![The tail: SMA video antenna and two RX antennas 90° apart](exports/renders/tail.png)

`tail_trident` is a single TPU part on the two rear standoffs:

- **VTX (analog):** a Ø6.5 SMA hole, raked 25° back.
- **Two RX antennas:** Ø7 tubes with a 4.2 mm channel, each leaning 45° outward and 20° back, so they
  stand 90° apart. One polarisation covers the other's null.
- **Every antenna is above the props:** the head starts at Z 56, the blades reach Z 50.
- **XT60:** an open cradle under the tail, the socket facing backwards.

## Accessories (TPU 95A)

![Every printed part](exports/renders/accessories.png)

| Part | Qty | What it does |
|---|---:|---|
| `tail_trident` | 1 | SMA VTX + 2 RX antennas 90° apart + XT60 |
| `camera_pod` | 1 | cheeks for a 19 mm camera, a guard bar under the lens |
| `side_fairing_left/right` | 2 | side fairings with slits for an LED strip, snap-on |
| `motor_guard` | 4 | a bumper round each arm tip that holds both skins |
| `foot` | 6 | feet under the 6 body bolts |
| `battery_pad` | 1 | grip mat with slots for the straps |
| `gps_mount` | 1 | a 25×25 GPS tray on the nose of the roof, away from the VTX |
| `gopro_mount` | 1 | instead of the GPS tray, on the same 4 holes |
| `wire_grommet` | 4 | a cap in each motor-wire hole, so the carbon cannot cut the insulation |

Every part is checked: one valid solid; does not cut into the frame; clears the electronics, the
motors and the prop discs; lies on the bed on a flat face; prints without support (bridges within
what the part declares); walls ≥ 0.9 mm. On top of that come each part's own checks (antenna angles,
camera clearance and so on). The parts do not intersect each other.

## What the checks found, and what changed

- **The obvious box was not a box.** Two skins on spacers look like a box beam; the finite-element
  model says otherwise: 2 N/mm with pinned spacers, 75 N/mm even with perfectly rigid ones, worse
  than a solid 8 mm arm. The webs are there because of that result, and a test
  (`test_spacers_alone_do_not_make_a_box`) keeps it on record.
- **The cavity height was a sweep, not a guess.** The study runs every combination of an 8 to 14 mm
  cavity and 1 to 2 mm webs; 14 mm with 2 mm webs is the stiffest, and it also leaves room for a
  4-in-1 ESC between the skins.
- **Thin carbon is checked, not hoped for.** The narrowest carbon web anywhere in the cut parts is
  2.12 mm, and the check fails the build if it ever drops below 2 mm.

Current status:

- Frame: **46/46** (`uv run longbow check`): the parts, the bolts, the tabs through both skins, the
  props (≥ 2.5 mm from the frame), all the electronics, the camera tilt, a minimum carbon web of
  2.12 mm, a mass under 200 g.
- Accessories: **10/10 parts**, every check passed, 0 clashes.
- Tests: **62 passed** (`uv run pytest`). Lint: `ruff` is clean.

## Printing and cutting

- **Carbon:** everything in `exports/cnc/` is 2 mm woven carbon; the quantity is in each file name
  (`web_2mm_x8` means cut eight). Inside corners are drawn for a 2 mm router bit.
- **Printed parts:** TPU 95A, already laid on the bed in `exports/print/`. The trident prints
  standing, as it sits on the quad (the bridge over the receiver spans 28 mm); the side fairings
  print upside down, where the slits' 3 mm tops bridge cleanly.

## Assembly

1. Glue the 8 webs into the lower skin (30-minute epoxy), lay the upper skin on straight away and
   clamp it with the 6 bolts and their spacers. Check that the frame lies flat, then let the glue
   set.
2. The ESC goes into the cavity on grommets, the motor wires through the arms, a `wire_grommet` into
   each hole.
3. The standoffs; slide the `camera_pod` and the `tail_trident` onto the standoffs; then the FC, VTX
   and RX, the side fairings and the roof.

Props stay off on the bench. A long-range pack carries a lot of energy, so charge and store it with
care, and check your local rules (range, line of sight, weight class) before you fly.

## Rebuild it

Everything here is generated by code. You need [uv](https://docs.astral.sh/uv/); renders need a
display, so headless machines use `xvfb-run`.

```sh
cd frames/longbow
uv sync
uv run longbow check      # frame and accessory checks
uv run longbow analyse    # the arm study table
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run longbow export   # without the variable: everything except the .FCStd
xvfb-run -a uv run longbow render
uv run longbow all        # check, analyse, export and render in one go
uv run pytest
```

The numbers live in [`src/longbow/params.py`](src/longbow/params.py).

## What is in `exports/`

```
exports/
  cnc/        DXF + STEP + STL of every carbon part (thickness and quantity in the file name)
  print/      stl/, 3mf/, step/: the printed parts, already laid on the bed
  assembly/   longbow_frame.*, longbow_complete.*, Longbow-7.5inch.FCStd (FreeCAD 1.1)
  analysis/   arm_study.json / .txt: the arm calculation
  renders/    every picture; GALLERY.md lists them
  manifest.json
```

## Known unknowns

- The calculation is a model, not a test rig. The model's weakest point is the glued joint of the
  tabs.
- Motor, battery and electronics masses are typical values; yours may differ.
- Printing is checked geometrically (bridges, overhangs, wall thickness), not on a real printer.

## Licence

Code: GPL-3.0-or-later ([`LICENSE`](../../LICENSE)). Design files and exports (DXF, STEP, STL, 3MF,
FCStd, renders): CERN-OHL-S-2.0 ([`LICENSE-HARDWARE`](../../LICENSE-HARDWARE)).
