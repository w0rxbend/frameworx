# Stingray 7"

**A 7-inch long-range quad in a stingray suit: faceted white skin, a knife-edge chine, wing-root arm sleeves and four teal-booted legs, all over an untouched Droplet 7" skeleton.**

![Stingray 7", assembled, from the front](exports/renders/hero.png)

Stingray is the sharp-edged member of the frameworx **Shell Line**. It takes the [Droplet 7"](../droplet/) carbon
plate exactly as it is and throws a completely different coat over it: where Droplet is a smooth white pebble,
Stingray is all facets, creases and attitude. Every millimetre is Python, every part has to pass its checks before
anything gets cut or printed, and the latest run passed all of them.

## At a glance

| | |
|---|---|
| Class | 7" long-range, carbon skeleton fully clad in printed shells |
| Wheelbase | 290 mm, motor to motor across the diagonal |
| Props | 7" (177.8 mm), 27.3 mm between tips |
| Motors | 2806.5 / 2807 class; slotted mounts take 16 x 16 and 19 x 19 M3 |
| Stack | 30.5 x 30.5 M3 (sized for SpeedyBee F405 V4 + BLS 55A) |
| Carbon | 5 mm plate (body, arms, motor pads) + 2 mm deck on four standoffs |
| Skeleton mass | 128.1 g carbon + 4.3 g aluminium standoffs |
| Skin | 14 printed designs, 29 pieces on the quad (plus 2 optional camera shims); PETG/ASA + TPU 95A |
| Video | analog: Rush Tank Max Solo class VTX inside, one SMA pigtail, one lollipop antenna |
| Camera | 19-22 mm analog in the nose, 20-45 deg tilt |
| Battery | 45 x 80 x 45 mm envelope on the deck: 6S2P 21700 Li-ion or 6S 2200-3000 mAh LiPo |
| Stance | four printed legs; the belly rides 27.2 mm off the ground |
| Verified | skeleton 27/27, printed parts 14/14 (7/7 each), skin 5/5, no clashes, 10 tests passed |

## What it is

- **290 mm wheelbase, 7" props, 2806.5 motors.** The motor mounts are slots, so 16 x 16 and 19 x 19 patterns both
  bolt straight on.
- **A two-piece carbon skeleton.** A 5 mm unibody plate carries the body, the four arms and the motor pads; a 2 mm
  deck rides on four standoffs that pass through the 30.5 stack.
- **A fully printed skin.** The parting line is the plate's mid-plane: upper shells come down onto it, lower shells
  come up to it, and the carbon's edge disappears between them.
- **Analog video, tidied away.** The VTX lives inside the tail, with **one** SMA pigtail and **one** lollipop
  antenna.
- **A 19-22 mm analog camera** sits inside the nose behind its own window.
- **It stands on four legs.** Not on its belly, not on its antennas: on four TPU boots, with the belly 27 mm up.

## The idea: a stingray, not a pebble

The look comes from toy-class hobby drones: a tall, angular body, arm sleeves that grow out of it like wings, and
legs under the motors. No particular product or brand was copied, only the general character.

- **The body is faceted, not round.** In cross-section it rises as a straight skirt over the plate's edge, then a
  facet flares outward to a sharp **chine**, then a second facet leans back in to the flat deck. At the nose and
  the tail, where there is no deck, the two upper facets meet in a **sharp lengthwise ridge**.
- **The sleeves are gable roofs.** Instead of a rounded top: two flat facets and a sharp crest. Next to the body a
  sleeve stands 22 mm tall and it sweeps down to 13 mm at the motor. That is the stingray's wing root.
- **Legs.** Each motor foot turns into a slim 27 mm leg, raked 12 deg outward.
- **The accent is teal.** Motor cups (the same PETG/ASA from a second spool), leg boots and the receiver's
  antenna tubes (TPU).

![The whole skin, no electronics](exports/renders/skin.png)

## The hardware it is sized for

Each item is modelled as a solid envelope, rounded up a little, for the clearance checks and the pictures.

| Item | Modelled as, mm | Source | Confidence |
|---|---|---|---|
| Flight controller | 42 x 40 x 8 | SpeedyBee F405 V4: 41.6 x 39.4 x 7.8, 30.5 holes | high |
| 4-in-1 ESC | 46 x 44.5 x 8.5 | SpeedyBee BLS 55A: 45.6 x 44 x 8.1 | high |
| Rush Tank Max Solo | 25 x 41 x 12 | seller listing only: about 40 x 24 x 10.5, plus the fan | **medium** |
| Camera | 22 x 22, lens 14 dia. | the largest of the 19-22 mm class; a 19 mm camera uses the TPU shims | high |
| ELRS receiver | 18 x 13 x 4, plus 2 antenna tubes | typical | medium |
| Capacitor | 13 dia. x 27 | 1000 uF 35 V / 680 uF 50 V, 12.5 dia. x 25 | high |
| VTX antenna | 30 stem, 26 dia. x 12 head | a typical lollipop | medium |
| Battery | 45 x 80 x 45 | 6S2P 21700 Li-ion or 6S 2200-3000 mAh LiPo | medium |

> [!NOTE]
> **There is no "SpeedyBee F407".** No such model could be found, so the frame is sized for the F405 V4 / BLS 55A
> class stack.

> [!IMPORTANT]
> **Rush Tank Max Solo:** no manufacturer drawing could be found; the size comes from a seller listing. The VTX lies
> in a printed tray on four M2 screws and is held by a strap. **Test-fit your own VTX before you print the tray.**

## Design decisions, and why

- **It stands on its legs alone.** The four boot soles lie in one plane (Z = -31.6 mm) and the belly sits 27.2 mm
  above it, so the camera, the belly and the antennas stay out of the grass. The belly pad is now simply a cover
  for the screw heads.
- **Each leg is one piece with its motor foot.** It prints standing on its rim, leg up. The leg tapers towards its
  tip and rakes out 12 deg, so it needs no support. The only bridge is the ring ceiling of the screw-head pocket,
  a 10 mm span.
- **TPU boots.** They push onto a spigot at the end of each leg, take the hit on landing and protect the leg.
- **The chine flares out by 20 % of the half width**, at most 9 mm above the skirt. The facets lean at most 32 deg
  from vertical, so the shell prints without support (the limit is 50 deg).
- **The deck cuts the ridge in the middle.** The deck has to be flat and wide enough for the 30.5 standoffs, so
  the sharp ridge only shows at the nose and the tail.
- **The sleeve's ceiling is a flat terrace under the crest.** The sleeve roof is shallow (about 30 deg), so inside,
  the walls climb at 45 deg and finish in a flat ceiling the printer bridges. The motor-wire channel is at least
  10.7 x 2.9 mm.
- **Taller motor cups**: 13.2 mm instead of 11, so the sleeve's crest runs into the cup instead of ending in a
  blunt stub beside it.
- **Walls at the nose and tail.** The inside of the shell now follows the true offset of the plate outline instead
  of "outside width minus wall". The Droplet shell code let the wall thin below 0.9 mm in places at the tips;
  Stingray's does not.
- **A higher ceiling ahead of the deck** (32.7 mm instead of 30.7): there is no deck over the camera, and at 45 deg
  of tilt the camera reaches 30.7 mm.
- **The receiver tube collar moved out by 1.4 mm.** The tail facet is oblique to the tube, so the collar now rests
  on it at its high side.

![From below: four legs on teal boots](exports/renders/belly.png)

## Why 290 mm, and why the arms taper

`uv run stingray analyse` prints two small studies (also saved to `exports/analysis/`).

**Wheelbase.** 290 mm is the smallest round size at which every prop disc clears the body shell's widest outline
and the tips keep the 25 mm minimum gap between them:

```
wheelbase  tip gap  body clearance (footprint, all heights)
------------------------------------------------------------
    280.0     20.2       -2.4
    285.0     23.7       -0.1
    290.0     27.3        2.2
    300.0     34.3        6.9
    310.0     41.4       11.6
```

**Arms.** Each 5 mm arm is treated as a cantilever from the body to the motor (Euler-Bernoulli beam, woven carbon,
E = 60 GPa, 600 MPa strength, 60 g of motor and prop at the tip). Its width follows the bending moment from 24 mm
at the body down to 14 mm: the same upward strength as a full 24 mm arm for two thirds of the carbon.

```
arm, body to motor                       g   k up  k side   F up  F side  f1 Hz
-------------------------------------------------------------------------------
uniform 12 mm                          9.8   19.4   112.0    286     686     89
uniform 16 mm                         13.0   25.9   265.4    381    1219    102
uniform 24 mm                         19.5   38.9   895.6    571    2743    123
taper 24 -> 14 mm, 4 mm thick         10.5   15.0   273.8    366    1281     78
taper 24 -> 14 mm (Stingray)          13.1   29.2   342.2    571    1602    108
```

Mass in g, stiffness in N/mm, failure load in N, first bending frequency in Hz.

## What the checks say (latest run)

`uv run stingray check` passes everything:

- **Skeleton 27/27.** Every part is one valid solid; every bolt has a walled hole; the props clear each other
  (27.3 mm between tips) and the skeleton stays 2.5 mm outside every prop disc; the lollipop is outside all four
  discs; the FC, ESC, receiver, VTX, camera (20-45 deg), battery and capacitor all fit; the narrowest carbon web is
  2.5 mm (limit 2.0); the skeleton weighs under 140 g.
- **Printed parts 14/14, each 7/7.** One valid solid; does not cut into the carbon; clear of the electronics, the
  motors and the prop discs; lies on a flat face; fits a 180 mm bed; prints without support within its declared
  limits; no more than its allowed share of walls under 0.9 mm.
- **No two printed parts intersect.**
- **Skin 5/5:**
  - the plate's edge is covered at **1184/1184** sample points;
  - side walls, measured by exact cuts: top shell **1.51 mm**, belly **1.20 mm** (32 cuts; the 8 cuts that land
    on a sleeve opening are left out, since there they measure the opening's oblique edge rather than the wall);
  - it stands level on its four boots (all at -31.600 mm);
  - nothing but the legs comes within 20 mm of the ground (the lowest thing is the belly, at 27.2 mm);
  - the centre of the stack lies inside the four legs (neighbouring legs are 231 mm apart).
- **Tests: 10 passed** (`xvfb-run -a uv run pytest -q`). Lint: `ruff check` and `ruff format --check` are clean.

## Print limits, declared honestly

A printed part passes "prints without support" only if its bridged and overhanging areas stay inside the budget
it declares. Here is every budget, and what spends it:

| Part | Bridges, mm2 | Overhang, mm2 | What it is |
|---|---:|---:|---|
| `shell_top` | 2000 | 230 | flat ceiling terraces; the edges of the camera window, the grille and the SMA boss |
| `sleeve_top` | 1100 | 40 | the flat ceiling under the crest, spans up to 10 mm |
| `sleeve_bottom` | 1800 | 40 | the flat ceiling over the arm, 15-25 mm from wall to wall |
| `pod_top` | 160 | 20 | a 1.1 mm shelf over the motor pad's edge; the wire channel's ceiling |
| `pod_foot` | 1000 | 20 | the ring ceiling of the screw-head pocket (10 mm span), plus the notch for the arm |
| `vtx_tray` | 120 | 10 | the floor over the fan's slot |
| `cap_cradle` | 50 | 60 | the zip-tie tunnel |
| `rx_tube` | 30 | 40 | the collar (it prints tip down) |
| `camera_cradle` | 3 | 5 | next to nothing |

- **Changed from Droplet:** the `sleeve_bottom` budget went from 1150 to 1800 mm2. Droplet's bottom sleeve has the
  same 1736 mm2; its budget was a leftover from the 5" frames. It is a genuine bridge across the arm, not a way of
  sneaking past the check.
- **Skeleton mass limit raised from 105 g to 140 g.** 105 g was a 5" number; the Droplet 7" plate alone weighs
  119 g. Stingray's skeleton, as the check measures it, is **128.2 g of carbon + 4.3 g of standoffs** (the
  manifest, computed from the DXF area, says 128.1 g).

## Mass

From `exports/manifest.json`:

| | g |
|---|---:|
| Carbon (plate 119.2 + deck 8.9) | 128.1 |
| Standoffs (aluminium) | 4.3 |
| Skin and TPU, if printed solid | up to 146.8 |

That is up to 116.1 g of PETG/ASA and up to 30.7 g of TPU (including the two camera shims, which are not in the
assembly). The heaviest TPU part is the belly pad at 19.2 g; print it at 20-30 % infill. With 20-40 % infill the
real skin comes out lighter.

## The printed parts

| Part | Material | Qty | On the bed |
|---|---|---:|---|
| `shell_top` | PETG/ASA, white | 1 | standing on its rim |
| `shell_belly` | PETG/ASA, white | 1 | sole down |
| `sleeve_top`, `sleeve_bottom` | PETG/ASA, white | 4 + 4 | on the rim |
| `pod_top` (motor cup) | PETG/ASA, **teal** | 4 | on the rim |
| `pod_foot` (with its leg) | PETG/ASA, white | 4 | on the rim, leg up |
| `leg_boot` | TPU 95A, **teal** | 4 | sole down |
| `camera_cradle`, `vtx_tray`, `cap_cradle` | PETG | 1 + 1 + 1 | flat |
| `camera_shim` | TPU 95A | 2 | only for a 19 mm camera |
| `belly_pad`, `battery_pad` | TPU 95A, grey | 1 + 1 | flat |
| `rx_tube` | TPU 95A, **teal** | 2 | tip down |

![A motor cup and its landing leg](exports/renders/pod.png)

## Printing and cutting notes

- **Carbon.** Cut `exports/cnc/plate_5mm_x1.dxf` from 5 mm woven carbon and `deck_2mm_x1.dxf` from 2 mm, one of
  each. The DXFs are in millimetres; M3 holes are drawn at 3.2 mm, M2 holes at 2.2 mm. The narrowest web is 2.5 mm.
- **Print files are already oriented.** Every STL, 3MF and STEP under `exports/print/` lies the way it should
  print: no rotating, no supports.
- **Nozzle and bed.** Holes and fits are modelled at the size that comes out right on a 0.4 mm nozzle. Every part
  fits a 180 mm bed; the longest, the belly shell, is 148 mm.
- **Shells** have 1.3 mm walls and keep 0.3 mm clear of the carbon all round.
- **Legs**: print `pod_foot` with 4 or more perimeters; the leg is the part that takes the landings.
- **TPU** (95A) for the boots, the pads, the camera shims and the receiver tubes. The belly pad is fine at 20-30 %
  infill.

## Assembly

1. Motors onto the plate. Camera cradle, capacitor cradle and VTX tray: M2 screws from below through the plate.
2. Deck standoffs through the stack. Capacitor into its cradle with a zip tie. VTX into its tray with a strap.
3. Camera into its cradle; fit the side screws now (a 19 mm camera gets the shims).
4. From below: the feet with their legs, the bottom sleeves, the belly, then glue in the pad. Push the boots onto
   the leg spigots.
5. SMA pigtail through the boss in the tail. Receiver antennas into their tubes, tubes into the tail.
6. From above: motor cups, top sleeves (motor wires go in the channel), top shell. Deck onto the standoffs, mat onto
   the deck.

Small hardware, as the model expects it:

| What | Where |
|---|---|
| 4 aluminium M3 standoffs, 5 mm across, 27 mm long | plate to deck, through the 30.5 stack |
| 4 x M2x8 | VTX tray, from below through the plate |
| 2 x M2x8 + 2 x M2x5 | camera cradle from below, plus the camera's two side screws |
| 4 x M2x6 | capacitor cradle, from below through the plate |
| 2.5 mm zip tie | capacitor, through the cradle's tunnel |
| 10 mm strap | VTX, through the tray's slots |
| 12 mm strap | battery, through the deck's two slots |

> [!CAUTION]
> Props off on the bench, always. Treat LiPo and Li-ion packs with respect: balance-charge them, store them at
> storage voltage, retire puffy ones. A 7" long-range quad is a serious aircraft, so know your local rules before
> it leaves the ground.

## Rebuild it

Everything is generated from `src/stingray/`. From this directory:

```bash
uv sync
uv run stingray check        # skeleton, every printed part, the skin as a whole (slow: ~13 min)
uv run stingray analyse      # the wheelbase and arm studies
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run stingray export   # DXF, STEP, STL, 3MF, manifest, .FCStd
xvfb-run -a uv run stingray render                              # every picture and GALLERY.md
xvfb-run -a uv run pytest -q
uv run stingray all          # check, then analyse, export and render (stops if a check fails)
```

The `.FCStd` is built by FreeCAD itself: `export` runs the AppRun named in `FREECAD_APPRUN` under `xvfb-run`.
Without it, everything else is still exported and the manifest records the FreeCAD step as skipped. Renders use
VTK off screen, hence `xvfb-run`.

## What is in `exports/`

```
exports/
  cnc/          plate_5mm_x1 and deck_2mm_x1 as DXF (to cut), STEP and STL
  print/
    stl/        every printed part, in print orientation
    3mf/        the same, as 3MF
    step/       the same, as STEP, for your own edits
  assembly/     stingray_frame.step/.stl (carbon), stingray_complete.step/.stl (carbon + skin),
                Stingray-7inch.FCStd (frame, printed parts and the electronics envelopes, grouped and coloured)
  analysis/     studies.json and studies.txt: the wheelbase and arm studies
  renders/      every picture; parts/ shows each printed part on the bed, installed/ shows it in place
  GALLERY.md    every render with a caption
  manifest.json masses, sizes, materials and hardware of every part, key heights, the FreeCAD build result
```

The full picture set is in the [gallery](exports/GALLERY.md).

## Open questions

- **F407**: does not exist; the frame is sized for an F405 V4 / BLS 55A stack.
- **Rush Tank Max Solo**: the size is from a seller listing. Test-fit before printing the tray.
- **Legs**: PETG, 6.6-8.8 mm in diameter. They will take a hard landing; a heavy side impact can break one. There
  is no impact calculation.
- **Boot fit**: 0.1 mm clearance on the radius, in TPU. It may want a drop of glue.
- **Bridges** are computed from the geometry and have not yet been proven on a printer.
- **VTX heat** inside a closed body has not been modelled. Do not run full power on the ground.
- **Arms** are a static beam calculation (Euler-Bernoulli), not a physical test.

## The family

Stingray belongs to the Shell Line: carbon skeletons fully clad in printed shells. [Pebble 5"](../pebble/) started
it, [Pearl 5"](../pearl/) fitted it to real hardware, [Droplet 7"](../droplet/) scaled it to seven inches, and
Stingray re-skins Droplet's skeleton with facets. [Swift 7"](../swift/) is its low, graphite sibling.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Copyright w0rxbend.
