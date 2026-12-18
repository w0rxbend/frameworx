# Droplet 7"

> Seven inches of long range in a seamless white pebble. Carbon on the inside, not one screw on show.

![Droplet 7", assembled, from the front](exports/renders/hero.png)

Droplet is a 7" long-range frame built for long, calm flights. Inside sits a carbon skeleton; outside, a
smooth printed skin, like a river pebble or the back of a phone. It is the [Pearl 5"](../pearl/) scaled up to
seven inches: same style, hardware sized for a 7". Every check is green (the numbers below come from the
last run, and none of them was typed in by hand).

## At a glance

| | |
|---|---|
| Class | 7" long range, fully shelled (Shell Line) |
| Props | 7" (177.8 mm), 27.3 mm between tips |
| Wheelbase | 290 mm, true X |
| Motors | 2806.5 / 2807, 16 × 16 and 19 × 19 M3 (one slot per corner takes both) |
| Skeleton | 5 mm carbon plate + 2 mm carbon deck on 4 standoffs through the stack |
| Carbon | 128.0 g (plate 119.2 + deck 8.8) + 4.3 g of aluminium standoffs |
| Skin | ≤ 134.9 g if printed solid: PETG ≤ 104.8 g, TPU ≤ 30.1 g |
| Stack | 30.5 × 30.5, SpeedyBee F405 V4 + BLS 55A class |
| Video | analog, Rush Tank Max Solo class VTX, one SMA pigtail, one lollipop antenna |
| Camera | 19-22 mm analog, 20-45° tilt, inside the nose |
| Battery | 6S2P 21700 Li-ion or 6S 2200-3000 mAh LiPo (45 × 80 × 45) on the deck |
| Print bed | everything fits 180 × 180 mm |
| Checks | skeleton 27/27, printed parts 13/13 (7/7 each), skin 2/2, clashes: none; 9/9 tests |

Masses come from [`exports/manifest.json`](exports/manifest.json).

## What's inside

- **Analog VTX**, Rush Tank Max Solo class: in the tail, in a printed tray.
- **One SMA pigtail**: through a bulkhead boss in the tail.
- **One lollipop antenna**: back and up, clear of every prop disc.
- **Analog camera, 19-22 mm**: in the nose, inside the skin.
- **30.5 stack**: SpeedyBee F405 V4 + BLS 55A.
- **ELRS receiver** with two antenna tubes.
- **The ESC's big capacitor**, in its own cradle.

## The idea behind the style

- **The look:** a calm pebble or a modern smartphone. One parting line, not a single screw in view. This
  describes a look; it copies no product and no brand.
- **Carbon is the bones.** A 5 mm plate makes the body, the four arms and the motor pads. A 2 mm deck sits
  on top.
- **Plastic is the face.** Top shell, belly, arm sleeves, motor cups: all printed.
- **The plate's edge is hidden.** The shells' skirts wrap over it from above and below.
- **The carbon deck is flush with the top shell**, and a soft TPU mat under the battery covers it.

![Tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan](exports/renders/tail.png)

## The hardware it is sized for

Every envelope is a published size, rounded up a little.

| Part | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 × 40 × 8 | SpeedyBee F405 V4: 41.6 × 39.4 × 7.8, 30.5 | high |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | SpeedyBee BLS 55A: 45.6 × 44 × 8.1 | high |
| Rush Tank Max Solo | 25 × 41 × 12 | seller: ~40 × 24 × 10.5; plus its fan | **medium** |
| Camera | 22 × 22, lens Ø14 | the largest 22 mm analog; 19 mm with TPU shims | high |
| ELRS receiver | 18 × 13 × 4 | typical | medium |
| Capacitor | Ø13 × 27 | 1000 µF 35 V or 680 µF 50 V, Ø12.5 × 25 | high |
| Lollipop antenna | stem Ø8 × 30, head Ø26 × 12 | typical 5.8 GHz | medium |
| Motor | Ø34 × 20 | 2806.5 / 2807 | high |

**There is no "SpeedyBee F407".** No such model could be found: SpeedyBee makes the F405 (V4, V5, Mini,
AIO). The frame takes a 30.5 stack of the F405 V4 / BLS 55A class. Running something else? Open an issue
with its dimensions and it gets re-measured.

**Rush Tank Max Solo:** the dimensions come from a seller, not the manufacturer, and the VTX has no standard
mounting holes. It lies in a printed tray on four M2 screws and is held by a strap. **Test-fit your VTX
before you print the tray.**

## Design decisions, and why

- **290 mm wheelbase.** The smallest round size at which the prop discs stay off the skin
  ([`exports/analysis/studies.txt`](exports/analysis/studies.txt)):

  | Wheelbase, mm | Prop tip gap, mm | Skin to prop disc, mm |
  |---:|---:|---:|
  | 280 | 20.2 | −2.4 (overlaps) |
  | 285 | 23.7 | −0.1 (overlaps) |
  | **290** | **27.3** | **+2.2** |
  | 300 | 34.3 | +6.9 |
  | 310 | 41.4 | +11.6 |

- **The arm tapers from 24 to 14 mm**, following the bending moment. 13.1 g per arm. Upward it holds 571 N,
  the same as a full 24 mm arm (19.5 g). Sideways it holds 1602 N (the full-width arm: 2743 N). Model:
  Euler-Bernoulli cantilever, woven carbon at E = 60 GPa and 600 MPa. Not verified by a physical test.

  | Arm, body to motor | g | k up, N/mm | k side, N/mm | F up, N | F side, N | f1, Hz |
  |---|---:|---:|---:|---:|---:|---:|
  | uniform 12 mm | 9.8 | 19.4 | 112.0 | 286 | 686 | 89 |
  | uniform 16 mm | 13.0 | 25.9 | 265.4 | 381 | 1219 | 102 |
  | uniform 24 mm | 19.5 | 38.9 | 895.6 | 571 | 2743 | 123 |
  | taper 24 → 14 mm, 4 mm thick | 10.5 | 15.0 | 273.8 | 366 | 1281 | 78 |
  | **taper 24 → 14 mm (Droplet)** | **13.1** | **29.2** | **342.2** | **571** | **1602** | **108** |

- **The parting line is the plate's mid-plane.** The upper parts sit on it from above, the lower ones from
  below, and every one of them prints standing on that rim, without supports.
- **The SMA is raked 45° up**, so the lollipop runs back and up and touches no prop disc. The Ø12 boss
  stands 3 mm proud with a Ø6.6 bore for the nut; the antenna screws on at the boss's outer face.
- **The camera** sits in a cradle on the nose, tilting 20-45°. Its side screws go in before the top shell
  does, which is why the nose has no screws at all. A 19 mm camera gets two 1.5 mm TPU shims.
- **The VTX** lives in the tail, MMCX to SMA. A slot in the plate below it and a grille above it feed its fan.
- **It stands on five points:** the belly pad and the four motor feet share one plane.

## What the checks found, and what got fixed

The honest engineering log from the pass that brought Droplet to green:

- **At 20° the camera grazed the top shell's ceiling** (1.7 mm³). The camera axis came down 0.6 mm
  (Z 22 → 21.4).
- **The camera cradle touched the nose** (0.02 mm³). The same 0.6 mm drop cleared it.
- **The belly's wall was thin at the nose and the tail** (~0.6 mm): its inner contour was only shifted in X.
  It now follows the true normal, and the share of "thin" samples fell from 6.2 % to 3.1 %.
- **The belly wall check measured nothing**: its probes landed on the arm roots. They moved to
  y = −60, −5, 5, 55, and it now reads 1.26 mm.
- **The camera shim had a 0.7 mm web** over its pivot hole. It is 1.7 mm now.
- **The 105 g carbon mass limit was inherited from the 5".** For a 7" it is 140 g: 145 mm arms and a 290 mm
  wheelbase carry ~30 % more plate, and a typical open 7" long-range frame runs roughly 140-180 g of carbon.
- **The lollipop joined the renders, the FreeCAD assembly and the printed-part clash checks.**

And one from moving into frameworx: **the headless FreeCAD export died** with "Could not initialize GLX"
(the FreeCAD AppImage's bundled Qt cannot always get GLX from Xvfb), so no `.FCStd` was written. The export
now starts FreeCAD with Qt's GL integration off and skips the thumbnail it could not render anyway; it also
replaces the old document instead of leaving a dated `.FCBak` behind.

![X-ray: the carbon skeleton inside the skin](exports/renders/xray.png)

## Checks (last run of `uv run droplet check`)

- **Skeleton: 27/27.** Bolts, props, the lollipop clear of every disc (4/4), FC, ESC, receiver, Rush Tank,
  camera at 20-45°, battery, capacitor, narrowest carbon webs (plate 2.50 mm, deck 3.64 mm), mass.
- **Printed parts: 13/13, each 7/7.** One valid solid; does not cut into the carbon; clear of the
  electronics, motors and prop discs; lies on a flat face; fits the bed; prints without support within its
  declared limits; no walls under 0.9 mm beyond its allowance.
- **Printed parts clashing with each other: none.**
- **The skin hides the plate's edge: 1170/1184 sample points.** The rest fall in the 0.3 mm seams between
  parts.
- **Body shells' side walls, measured by exact line cuts:** top 1.31 mm, belly 1.26 mm.
- **Tests:** 9 passed (`uv run pytest -q`). **Lint:** `ruff` clean.

### The declared print limits, honestly

"Prints without support" is checked against an allowance each part declares up front. Here they are, and
what each one actually is:

| Part | Bridges, mm² | Overhang, mm² | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 230 | the ceiling's flat terraces (span ≤ 16 mm); the edges of the camera window, the grille and the SMA boss |
| `sleeve_top` | 1600 | 40 | the wire channel's ceiling: a 14.6-24.6 mm span, ~80 mm long |
| `sleeve_bottom` | 1780 | 40 | its face under the arm: the same span |
| `pod_top` | 155 | 20 | the 1.1 mm ring over the motor pad, plus the wire channel's end |
| `rx_tube` | 30 | 40 | the collar: the tube prints tip down |
| `vtx_tray` | 120 | 10 | the strap slots |
| `cap_cradle` | 50 | 60 | the zip tie's tunnel, the bottom of the saddle |

The sleeve and cup allowances are bigger than the Pearl's because the arms are longer and wider and the
motor is bigger. The spans stay within an ordinary PETG bridge (≤ 25 mm).

Thin walls (< 0.9 mm): 6 % of the surface is allowed for the top shell and the belly, 2 % for everything
else. The ray test reads cut edges as thin; the real side-wall thickness is what the exact line-cut check
above measures.

## Printing and cutting

**Carbon:** one 5 mm plate and one 2 mm deck. DXF for the router, STEP and STL to check against, all in
[`exports/cnc/`](exports/cnc/). The cut sheet:

![Cut sheet: the 5 mm plate and the 2 mm deck](exports/renders/cut_sheet.png)

**Printed parts:** STL, 3MF and STEP in [`exports/print/`](exports/print/), already oriented in their print
pose. Holes and fits are modelled to come out right on a 0.4 mm nozzle. Everything fits a 180 × 180 mm bed.

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG / ASA | 1 | standing on its rim |
| `shell_belly` | PETG / ASA | 1 | sole down |
| `sleeve_top`, `sleeve_bottom` | PETG / ASA | 4 + 4 | on its rim / upside down |
| `pod_top`, `pod_foot` | PETG / ASA | 4 + 4 | on its rim / foot down |
| `camera_cradle` | PETG | 1 | flat |
| `camera_shim` | TPU 95A | 2 | flat, only for a 19 mm camera |
| `vtx_tray` | PETG | 1 | flat |
| `cap_cradle` | PETG | 1 | flat |
| `belly_pad` | TPU 95A | 1 | flat |
| `battery_pad` | TPU 95A | 1 | upside down |
| `rx_tube` | TPU 95A | 2 | tip down |

The skin is one colour on purpose: a soft white, the way a phone's back is one colour. The TPU parts are a
quiet grey: they are what touches the ground and the battery.

![Every printed part](exports/renders/accessories.png)

## Assembly

1. **Motors onto the plate.** Camera cradle, capacitor cradle and VTX tray: M2 screws from below, through
   the plate.
2. **Deck standoffs through the stack** (ESC and FC on rubber grommets). Capacitor into its cradle with a
   zip tie. VTX into its tray with a strap.
3. **Camera into its cradle** (a 19 mm camera with the shims). Fit the side screws now: once the shell is on,
   there is no way in.
4. **From below:** motor feet, lower sleeves, belly shell, then glue in the belly pad.
5. **Antennas:** the SMA pigtail through the boss in the tail, nut on the outside, lollipop onto the SMA.
   Receiver antennas into the tubes, tubes into the tail.
6. **From above:** motor cups, upper sleeves (motor wires into their channel), top shell. Deck onto the
   standoffs, mat onto the deck.

![Exploded: the skin parts up and down from the parting line](exports/renders/frame_exploded.png)

> [!CAUTION]
> Props off on the bench, always. Charge and store LiPo and Li-ion packs in a safe bag or box, and never
> leave a charging pack alone. A 7" long-range quad carries a lot of energy: know and follow your local
> rules for where and how far you may fly.

## Rebuild it yourself

Everything in `exports/` is generated by the code in `src/droplet/`. From this directory:

```bash
uv sync
uv run droplet check        # skeleton, printed parts, clashes, skin: 25-30 minutes on an idle desktop
uv run droplet analyse      # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run droplet export   # without the variable: everything but the .FCStd
xvfb-run -a uv run droplet render
xvfb-run -a uv run droplet all   # check, analyse, export and render in one go
uv run pytest -q            # about as long as the check
```

The skin is slow to build, so the full check and the test suite each take a while (and much longer on a
busy machine). Renders need an off-screen display (`xvfb-run`). The `.FCStd` is built by FreeCAD 1.1
itself: `export` starts it under its own `xvfb-run` with Qt's GL integration switched off, so a headless box
without GLX is fine.

## What's in `exports/`

```
exports/
  cnc/          DXF + STEP + STL of the plate (5 mm) and the deck (2 mm)
  print/        stl/, 3mf/, step/: the printed parts, in their print pose
  assembly/     droplet_frame.*, droplet_complete.*, Droplet-7inch.FCStd (FreeCAD 1.1)
  analysis/     studies.json / studies.txt: the wheelbase and arm studies
  renders/      every picture, plus parts/ and installed/ for each printed part
  GALLERY.md    the full gallery (generated)
  manifest.json masses, sizes, hardware and notes for every part (generated)
```

Browse the full [gallery](exports/GALLERY.md), or grab everything in one zip from the latest release:
[`droplet-exports.zip`](https://github.com/w0rxbend/frameworx/releases/latest/download/droplet-exports.zip).

## Open questions

- **"SpeedyBee F407"** does not exist. The F405 V4 / BLS 55A is what is modelled.
- **Rush Tank Max Solo:** seller dimensions. Test-fit it before printing the tray.
- **Mass:** ~267 g without electronics (128.0 + 4.3 + ≤ 134.9). The skin is counted as solid, so that is an
  upper bound. The belly pad (19.2 g of TPU) and the battery mat (9.5 g) can print at 20-30 % infill.
- **Heat:** the VTX is enclosed by the skin. The grille and the plate slot give its fan air, but there is no
  thermal model. Do not run full power on the ground.
- **The 140 g limit** is an estimate for the 7" class, not a standard.
- **The maths is statics.** Printability is checked geometrically, not on a printer.

## Family

Droplet belongs to the Shell Line: carbon skeletons fully clad in printed shells. It is the
[Pearl 5"](../pearl/) grown to 7", and its carbon skeleton carries over unchanged into the
[Stingray 7"](../stingray/).

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
