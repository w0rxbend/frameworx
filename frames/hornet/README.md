# Hornet 5"

**Stinger's hard points in a wasp-waisted, swept-wing body: same bolts, same electronics, completely different attitude.**

![Hornet 5", assembled](exports/renders/hero.png)

Hornet is the stylish sibling of [Stinger](../stinger/). Every bolt sits exactly where Stinger has it, and it carries
the same electronics (**SpeedyBee F405**, an **analog VTX**, a 19 or 22 mm camera), but everything you can see is new:
the carbon and the TPU kit alike. It runs on the Stinger engine, so every one of Stinger's checks runs on this frame
too.

Every render (each part on its own, each part in its place) is collected in the [gallery](exports/GALLERY.md).
There is an STL for everything: carbon (`exports/cnc/`), printed parts (`exports/print/stl/`) and assemblies
(`exports/assembly/`).

> [!IMPORTANT]
> **Status: a CAD model,** verified by calculation. Not cut, not flown. Before you order carbon, print the plates in
> PLA and test-fit your electronics.

## At a glance

| | |
|---|---|
| Layout | wide-X, **225 mm** wheelbase, props up to 5.1" |
| Hard points | identical to Stinger: every hole, the whole stack-up, the hardware list |
| Carbon | 5 distinct parts, **123 g** (Stinger: 118 g) |
| Standoffs | 4 x M3x28 + 4 x M3x35, 5 mm round, red anodised on the renders |
| Electronics | SpeedyBee F405 V3/V4 + 4-in-1 ESC (30.5 x 30.5), analog VTX (20 x 20 or 30.5 x 30.5), 19 / 22 mm camera |
| TPU | two colours: an accent set that carries the look, a black set that does the chores; full installed set about 80 g |
| Checks | 60/60 frame checks, 32/32 on the dressed quad (joints, screws, crash line), every accessory passes its own, no clashes |

## What changed from Stinger

| | Stinger | Hornet |
|---|---|---|
| Top plate | an even, wavy outline with chevrons | **swept-back wings**, a wasp waist, a "fishbone" along a solid spine |
| Bottom plate | a blunt nose, a plain stinger | **a forked nose** (fangs), **a barbed stinger**, hexagonal windows |
| Arm | a round motor pad | **a pointed tip**, triangular windows along the axis |
| Brace | a plain bar | a bar with **a winglet** on the outside |
| TPU | one colour | **two colours**: accent parts + black functional parts |
| Front | a camera mount + a separate bumper | **jaws**: camera mount and bumper in one piece |
| Sides | flat honeycomb panels | **V-shaped pods** under the wings, a row of shark teeth |
| Tail | the antenna mount | the same mount + **twin canted fins** |
| Arm tips | a round guard | **claws**, built up to a thick bumper at the point |
| Carbon | 118 g | 123 g |

Shared with Stinger: wide-X 225 mm, props up to 5.1", 4 x M3x28 + 4 x M3x35 standoffs, every hole, the whole height
scheme, the hardware list and the assembly order (without the separate nose bumper's screw). See the
[Stinger README](../stinger/README.md) for all of those.

## Where the style comes from

Before drawing anything, I looked at photos of several frames people call good-looking and took the moves that kept
coming back:

- an accent-coloured TPU set against black carbon: [GEPRC Mark5](https://geprc.com/product/geprc-gep-mk5-frame/);
- pointed arm tips with windows, and smooth "wings" in the plate outline:
  [Axisflying Manta 5 SE](https://oscarliang.com/axisflying-manta-5-se-frame);
- long faceted guards on the arm tips:
  [FlyFishRC Volador VX5](https://www.flyfish-rc.com/products/volador-ii-vx5-o3-fpv-freestyle-t700-frame-kit);
- side panels as part of the silhouette:
  [iFlight Nazgul Evoque F5 V2](https://www.racedayquads.com/products/iflight-nazgul-evoque-f5x-v2-5-frame-kit-w-led-side-plates).

The geometry is Hornet's own: no outline was copied.

## Carbon

![The carbon parts](exports/renders/cut_sheet.png)

Files are in [`exports/cnc/`](exports/cnc): DXF (millimetres, only arcs and lines), STEP and STL.

| Part | Qty | Thickness, mm | Size, mm | Mass, g |
|---|---|---|---|---|
| `plate_bottom_2.5mm` | 1 | 2.5 | 106 x 174 | 30.7 |
| `plate_mid_2mm` | 1 | 2.0 | 106 x 91 | 9.5 |
| `plate_top_2mm` | 1 | 2.0 | 83 x 162 | 18.5 |
| `arm_5mm_x4` | 4 | 5.0 | 133 x 30 | 14.8 |
| `brace_2mm_x2` | 2 | 2.0 | 12 x 78 | 2.4 |

Inside radii are at least 1 mm (a 2 mm router bit), carbon webs at least 2.3 mm.

**Why a fishbone and not chevrons:** the fishbone leaves a solid 5 mm strip of carbon down the middle of the plate,
over its whole length (chevrons cut straight through it). The intent is stiffness under the battery; that stiffness
itself was not calculated.

**The wings are not decoration.** The side pods hide under them, and they stand in the zone between the front and rear
props that the blades cannot reach (checked with a 2.5 mm margin).

## Printed parts (TPU)

![The printed kit](exports/renders/accessories.png)

Files are in [`exports/print/`](exports/print), already in print orientation. No supports needed.

**Accent colour** (orange on the renders: print them in any loud colour you like):

| Part | Qty | Mass, g | What it is |
|---|---|---|---|
| `head_19` / `head_22` | 1 | 9.3 / 8.6 | camera mount + nose bumper: the jaws wrap the nose and stop short of the centre, leaving a gap for the lens; a port in each jaw lets the driver reach the camera's side screws |
| `side_pod_left/right` | 1 each | 6.4 | the side fairing, a V in plan under the wing; snaps onto the four standoffs from outside |
| `tail_fins` | 1 | 7.9 | mount for the SMA (40 degrees) and the T antenna, with a fin either side of the antenna |
| `claw` | 4 | 3.2 | arm-tip guard, 4.6 mm of TPU at the point |

**Black TPU** (the nut keeper is PETG):

| Part | Qty | Mass, g | |
|---|---|---|---|
| `stripe_pad` | 1 | 4.5 | battery pad cut with the same fishbone; four pegs drop into the plate's windows |
| `gopro_mount` | 1 | 9.1 | as on Stinger |
| `gps_mast` **or** `xt60_mount` | 1 | 12.6 / 4.2 | as on Stinger: the XT60 socket with a GPS on a 38 mm mast, or without one |
| `cap_holder`, `nut_keeper`, `wire_clip` x4, `brace_skid` x2 | | 0.7 / 2.9 / 0.6 / 2.4 | as on Stinger |

The full installed set is about 80 g. Print settings are Stinger's (TPU 95A, 0.4 mm nozzle, 4 perimeters); the side
pods print top edge down, like Stinger's panels.

![Rear view](exports/renders/complete_rear.png)

![The nose](exports/renders/nose.png)

### Why the fins

Honestly: mostly for the look. The practical use is modest: they flank the antenna base and the SMA joint from the
sides. They are TPU, so in a crash they fold and spring back instead of snapping.

## What the checks found

Hornet inherits every check of the engine, and a few of its own parts bring extra ones. From the last run
(`exports/manifest.json`):

- the jaws stand ahead of the carbon floor (to Y 85.0, the floor to Y 79.6) and the top plate's two mandibles reach
  further still (Y 87.1). A wall or a thick branch leans on those two, and the lens stays 5.6 mm (19 mm camera) or
  3.2 mm (22 mm camera) behind that line at the worst tilt;
- the mandibles are not outside the picture: at 30 degrees of tilt their tips stand 43.8 degrees off the lens's axis (the
  props 49.9), so a camera that sees more than about 88 degrees across has them in view. They stood at 37.5 until they
  were set 5.6 mm further apart;
- the jaws used to wall in the camera's own side screws: no driver reached them once the camera was in. Each jaw now has
  a 4.8 mm port on their axis;
- the battery hides 11 degrees of sky from the GPS on its mast (15 allowed);
- the lens gap is 18 mm for a 14 mm lens (micro) and 21 mm for a 17 mm lens (mini), and both cameras swing 15-45
  degrees without touching the head;
- each side pod stays under its wing (pod to X 40.8, wing to X 41.4) and its USB gate reaches past the flight
  controller;
- the claw's lip clears a 22 mm motor foot by 1.3 mm, and the claw stands further out than the widest bell (15.6 mm from
  the axis against 14.8);
- the T antenna bar sits at Z 6.4, under the rear props (which start at Z 24);
- the fins stand clear either side of the antenna nut.

## The arm

`uv run hornet analyse`, with the windows cut in, against a 600 MPa allowable (raw numbers in
[`exports/analysis/analysis.json`](exports/analysis/analysis.json)):

| | FEA (3D, orthotropic carbon) |
|---|---|
| Arm mass | 14.8 g |
| Vertical load / side load | **955 N** / **2849 N** |
| Stiffness, vertical / side | 252 / 1406 N/mm |
| First natural frequency (40 g at the tip) | **369 Hz** |

These compare arms, they are not datasheet values: see [Stinger](../stinger/README.md#strength-measured-afterwards).

**The motor holes were wrong until December 2026.** Makers print "16 x 16", and that is the diameter of the screws'
circle written twice, not the side of a square. The older arm had its holes 11.3 mm from the motor's axis; they belong
8 mm from it, so no motor would have bolted on. **Do not cut an arm from an older download.** The motor pad was
drawn again round the right circle (13 mm in radius, it was 16), and one arm lost 1.8 g. The checks
put the motors of this class on it from their makers' drawings; nobody has held a real one against it yet. The story and
the list of motors are in [Stinger's README](../stinger/README.md#where-the-motor-screws-go).

## Assembly

The order is Stinger's: bottom plate, arms, mid plate, stack bolts and outer arm bolts, the nut keeper round the stack
nuts; inner arm bolts into the 28 mm
standoffs; the 35 mm standoffs on the nose and the tail, with `head` and `tail_fins` slid over them; stack, VTX,
camera, wiring and braces; top plate; the side pods snap on last. The claws go over the arm tips before the motors.

> [!CAUTION]
> Props off on the bench. Treat LiPos with respect, and fly where your local rules allow it.

## How it works in code

Hornet does not copy the engine. The `hornet` package imports `stinger` and swaps exactly two things:

- `frame.SHEETS`: the five carbon profiles ([`profiles.py`](src/hornet/profiles.py));
- `accessories.MODULES`: the list of printed parts (Hornet's own in [`accessories/`](src/hornet/accessories/), plus
  the engine's `gopro_mount`, `gps_mast`, `xt60_mount`, `cap_holder`, `nut_keeper`, `wire_clip` and `brace_skid`).

Parameters, electronics, every check, the export and the renders are shared. That is why every check Stinger runs also
runs here, automatically.

```sh
cd frames/hornet
uv sync
uv run hornet check                     # every check
uv run hornet analyse                   # beam model + FEA of the arm (needs libGLU)
FREECAD_CMD=/path/to/FreeCAD uv run hornet export   # exports/ (the .FCStd only if FreeCAD is found)
xvfb-run -a uv run hornet render        # exports/renders/ and GALLERY.md
uv run pytest -q
```

## What is verified and what is not

**Verified:** the same as Stinger, 60 frame checks (bolts, prop discs, electronics, webs, radii), every accessory on its
own and all of them together, and 32 checks on the dressed quad (the joints and their screws, the lens behind the crash
line, the fork in the picture, the power parts). Not in the model: the VTX's screws, the action camera's thumbscrew and
the SMA nut. Everything passes.

**Not verified:** the strength of anything but the arm (in particular of the thinner fins and wings in a crash), TPU
fits on your printer, the torque a real joint holds, and the USB position on your particular flight-controller revision.
More on the front and the tail:

- A thin pole can still pass between the mandibles, 23 mm apart, and find the lens.
- The mandibles in a crash: one of them carries 155 N up or down and 823 N sideways at its tip, a static bending
  estimate for the carbon alone. A crash is an impact, and that has not been calculated. TPU caps for the tips were
  dropped: they are wider than the carbon, fill more of the picture and need a fixing of their own.
- How hard the battery plug can be pulled: the XT60 is held by its pocket, a zip tie and CA glue. Print one and pull on it.
- How much the GPS mast moves in flight. Its stiffness is an estimate.

**A check that changed.** "The jaws stand ahead of the carbon" used to compare the jaws with all of the carbon (at least
2 mm ahead). The top plate now deliberately reaches past them to shield the lens, so the jaws are compared with the
floor they wrap, still at least 2 mm, and the new line check measures what the old one was for: at least 3 mm between
the lens and whatever a wall touches first. The engine's tests push the fork back and expect that check to fail.

The rules that changed with the engine (the GPS mast and its limit, the hand round the plug, the holder against its
connector, the driver and the battery pad, all four arms, the camera's side screws) are listed with their reasons in
[Stinger's README](../stinger/README.md#checks-that-changed).

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Hornet-5inch.FCStd (FreeCAD), hornet_frame.step/.stl, hornet_complete.step/.stl
  analysis/       analysis.json and the stress plots of the arm
  renders/        overview images, parts/ (every part on its own), installed/ (every printed part in place)
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
