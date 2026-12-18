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
| Carbon | 5 distinct parts, **123 g** (Stinger: 116 g) |
| Standoffs | 4 x M3x28 + 4 x M3x35, 5 mm round, red anodised on the renders |
| Electronics | SpeedyBee F405 V3/V4 + 4-in-1 ESC (30.5 x 30.5), analog VTX (20 x 20 or 30.5 x 30.5), 19 / 22 mm camera |
| TPU | two colours: an accent set that carries the look, a black set that does the chores; full installed set about 69 g |
| Checks | 56/56 frame checks, every accessory passes its own, no clashes |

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
| Carbon | 116 g | 123 g |

Shared with Stinger: wide-X 225 mm, props up to 5.1", 4 x M3x28 + 4 x M3x35 standoffs, every hole, the whole height
scheme, the hardware list and the assembly order. See the [Stinger README](../stinger/README.md) for all of those.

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
| `plate_bottom_2.5mm` | 1 | 2.5 | 89 x 174 | 29.6 |
| `plate_top_2mm` | 1 | 2.0 | 83 x 155 | 18.4 |
| `plate_mid_2mm` | 1 | 2.0 | 89 x 77 | 9.1 |
| `arm_5mm_x4` | 4 | 5.0 | 136 x 32 | 15.1 |
| `brace_2mm_x2` | 2 | 2.0 | 15 x 82 | 2.8 |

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
| `head_19` / `head_22` | 1 | 9.0 / 8.2 | camera mount + nose bumper: the jaws wrap the nose and stop short of the centre, leaving a gap for the lens |
| `side_pod_left/right` | 1 each | 6.4 | the side fairing, a V in plan under the wing; snaps onto the four standoffs from outside |
| `tail_fins` | 1 | 7.9 | mount for the SMA (40 degrees) and the T antenna, with a fin either side of the antenna |
| `claw` | 4 | 3.9 | arm-tip guard, 4.6 mm of TPU at the point |

**Black TPU:**

| Part | Qty | Mass, g | |
|---|---|---|---|
| `stripe_pad` | 1 | 4.5 | battery pad cut with the same fishbone; four pegs drop into the plate's windows |
| `gopro_mount` | 1 | 9.1 | as on Stinger |
| `gps_mount` **or** `xt60_mount` | 1 | 2.7 / 2.5 | as on Stinger |
| `cap_holder`, `wire_clip` x4, `brace_skid` x2 | | 0.7 / 0.5 / 2.4 | as on Stinger |

The full installed set is about 69 g. Print settings are Stinger's (TPU 95A, 0.4 mm nozzle, 4 perimeters); the side
pods print top edge down, like Stinger's panels.

![Rear view](exports/renders/complete_rear.png)

![The nose](exports/renders/nose.png)

### Why the fins

Honestly: mostly for the look. The practical use is modest: they flank the antenna base and the SMA joint from the
sides. They are TPU, so in a crash they fold and spring back instead of snapping.

## What the checks found

Hornet inherits every check of the engine, and a few of its own parts bring extra ones. From the last run
(`exports/manifest.json`):

- the jaws stand ahead of the carbon (to Y 82.5, the carbon to Y 80.1), so they meet a wall or a branch first;
- the lens gap is 18 mm for a 14 mm lens (micro) and 21 mm for a 17 mm lens (mini), and both cameras swing 15-45
  degrees without touching the head;
- each side pod stays under its wing (pod to X 40.8, wing to X 41.4) and its USB gate reaches past the flight
  controller;
- the claw's lip clears a 28.4 mm motor base by 1.1 mm;
- the T antenna bar sits at Z 6.4, under the rear props (which start at Z 24);
- the fins stand clear either side of the antenna nut.

## Assembly

The order is Stinger's: bottom plate, arms, mid plate, stack bolts and outer arm bolts; inner arm bolts into the 28 mm
standoffs; the 35 mm standoffs on the nose and the tail, with `head` and `tail_fins` slid over them; stack, VTX,
camera, wiring and braces; top plate; the side pods snap on last. The claws go over the arm tips before the motors.

> [!CAUTION]
> Props off on the bench. Treat LiPos with respect, and fly where your local rules allow it.

## How it works in code

Hornet does not copy the engine. The `hornet` package imports `stinger` and swaps exactly two things:

- `frame.SHEETS`: the five carbon profiles ([`profiles.py`](src/hornet/profiles.py));
- `accessories.MODULES`: the list of printed parts (Hornet's own in [`accessories/`](src/hornet/accessories/), plus
  the engine's `gopro_mount`, `gps_mount`, `xt60_mount`, `cap_holder`, `wire_clip` and `brace_skid`).

Parameters, electronics, every check, the export and the renders are shared. That is why every check Stinger runs also
runs here, automatically.

```sh
cd frames/hornet
uv sync
uv run hornet check                     # every check
FREECAD_CMD=/path/to/FreeCAD uv run hornet export   # exports/ (the .FCStd only if FreeCAD is found)
xvfb-run -a uv run hornet render        # exports/renders/ and GALLERY.md
uv run pytest -q
```

## What is verified and what is not

**Verified:** the same as Stinger, 56 frame checks (bolts, prop discs, electronics, webs, radii), plus every accessory
on its own and all of them together. Everything passes.

**Not verified:** strength (in particular of the thinner fins and wings in a crash), TPU fits on your printer, and the
USB position on your particular flight-controller revision.

## What is in `exports/`

```
exports/
  cnc/            DXF + STEP + STL of the carbon parts
  print/          stl/ 3mf/ step/ of the printed parts, in print orientation
  assembly/       Hornet-5inch.FCStd (FreeCAD), hornet_frame.step/.stl, hornet_complete.step/.stl
  renders/        overview images, parts/ (every part on its own), installed/ (every printed part in place)
  GALLERY.md      every image on one page
  manifest.json   dimensions, masses, hole tables, bill of materials, the result of every check
```

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
