# Electronics fit

What each frame was checked to carry: stack, ESC, VTX, camera, receiver, battery, antennas, and the extras (GPS, capacitors, companion computers). Also how the fit checks work, so you know what a green check promises and how to re-check against your own parts.

## How "it fits" is decided

Every frame models the gear it carries as solid envelopes, in place: the ESC and FC on the stack, the VTX in its bay, the camera **swept through its whole tilt range**, the battery on its pad, the antennas on their mounts, and a keep-out disc for every prop. The fit checks are boolean intersections of those envelopes with every carbon and printed part. If the intersection volume is not zero, the check fails and tells you the volume and the parts involved.

The envelopes are **published outer dimensions, rounded up**. Where there is no single standard (cameras, batteries) the envelope is the common worst case. They live in one file per frame:

| Frames | File | Example |
|---|---|---|
| Stinger engine | `frames/stinger/src/stinger/equipment.py`, tuned in each design's `__init__.py` | `ESC_SIZE = (45.6, 44.0, 8.0)  # BLS 55A 4-in-1` |
| Standalone frames | `frames/<slug>/src/<package>/gear.py` | `ESC = (46.0, 44.5, 8.5)  # SpeedyBee BLS 55A class 4-in-1 (45.6 x 44 x 8.1)` |

> [!IMPORTANT]
> A green fit check means the **envelope** fits. If your part is bigger than the envelope, the check is about a different part. Measure yours, compare it with the numbers below, and if it is bigger, change the envelope and run `check` again. That is the whole point of having the geometry in code.

## The common stack

Every frame except Swan carries a **30.5 x 30.5 M3 stack** (Coral's hangs from M3 heat-set inserts in its printed frame). The envelopes the engine uses, sized for the SpeedyBee F405 V3/V4 with its BLS 4-in-1:

| Item | Envelope (mm) | Source |
|---|---|---|
| 4-in-1 ESC | 45.6 x 44 x 8 | SpeedyBee BLS 55A |
| Flight controller | 41.6 x 39.4 x 7.8 | SpeedyBee F405 V4 |
| Stack height | 18.3, deck to the top of the FC, standoffs and grommets included | |

The Shell Line, the Armor Line and Coral round those up to 46 x 44.5 x 8.5 (ESC) and 42 x 40 x 8 (FC). Apex sizes for a smaller 38 x 38 x 6 ESC on soft mounts in a 22 mm bay, and also takes 20 x 20. Longbow carries its ESC under the FC in the bay above the deck; its box beam holds nothing but the motor wires. Swan uses a 20 x 20 M2 stack of three 27 x 27 x 5 boards (ESC, FC, analog VTX).

> [!NOTE]
> The size of the ESC is not a detail. On Pearl, moving from Pebble's generic envelope to the 46 mm BLS 55A made the body wider, and the wheelbase went from 225 to 235 mm to keep the props clear of the shell.

## Frame by frame

### Shell Line

| Frame | VTX | Camera | Battery envelope | Antennas |
|---|---|---|---|---|
| Pebble 5" | "lite" digital, 25 x 25, in the tail | 19 mm, 20 to 45 degrees | 35 x 75 x 35 (6S 1100 to 1300) | inside the PETG tail (advice) |
| Pearl 5" | Rush Tank Max Solo, 2.5 W analog with fan, in a printed tray (envelope 25 x 41 x 12) | Foxeer Cat 3 Micro (19 x 19), 20 to 45 degrees | 35 x 75 x 35 (6S 1100 to 1300) | SMA boss in the tail (22 degrees up), two TPU receiver tubes |
| Droplet 7" | Rush Tank Max Solo class | 19 to 22 mm, 20 to 45 degrees (two 1.5 mm shims for 19 mm) | 45 x 80 x 45 (6S LiPo), or a 6S1P 21700 block of 66 x 72 x 45 that hangs 12 mm over the deck on each side | one SMA lollipop, raked 45 degrees up |
| Stingray 7" | as Droplet | as Droplet | as Droplet | as Droplet |
| Swift 7" | as Droplet | as Droplet, behind a shorter window | as Droplet | as Droplet, plus a 5 mm WS2812-2020 LED strip behind the light bar |

The Shell Line also models what an open frame can ignore: an **ELRS receiver** (18 x 13 x 4) on top of the FC and the ESC's **low-ESR capacitor** (a 13 x 27 mm envelope for a 1000 µF 35 V or 680 µF 50 V can of 12.5 x 25), which gets its own cradle across the frame ahead of the stack.

Pearl's README grades each envelope's source. The Rush Tank Max Solo is the weakest: its size comes from sellers (about 40 x 24 x 10.5 mm, 15 g), not the manufacturer, so it is marked medium confidence. **Test-fit your VTX before you print its tray.**

### Armor Line

All ten carry the same envelopes, in the same places, from one shared `gear.py`:

| Item | Envelope (mm) | Where |
|---|---|---|
| 4-in-1 ESC, FC | 46 x 44.5 x 8.5, 42 x 40 x 8, USB socket facing a flank | the 30.5 stack on the clamp plate |
| Grommets | ESC and FC together at most 12.5 high, nut to grommet | on four M3 x 35. The straps run right over the bolts, so do not fit longer ones |
| Motor plug | 28 x 12 x 5, mated, three-way | one per arm, under the shroud. **No product is confirmed for it** |
| ELRS receiver | 18 x 13 x 4 | taped inside the tail pod's flank, both antennas through bores in the pod |
| VTX | 25 x 41 x 12 (Rush Tank Max Solo class) | a TPU tray on the floor plate, under the tail pod |
| Capacitor | 13 x 27 | in the stack tray, across the frame, ahead of the stack |
| Camera | 22 mm wide, tilt 20 to 45 degrees. No shims for a 19 mm one | between the canopy's cheeks |
| Battery | 45 mm wide: 75 mm long and up to 66 high, or 85 to 103 mm long and up to 45 high | on the deck, against the tail pod, two straps |
| XT60 | 16.4 x 8.6 x 16.5 | in the tail pod, facing up behind the pack |
| Video antenna | lollipop 30 x 26 x 12 on an SMA raked 35 degrees, or 45 on Mirage, Comet, Eagle and Valkyrie | in the tail pod, clear of every prop disc |

Where they differ:

| Frame | GPS (25 x 25 x 8) | Battery straps | Extras |
|---|---|---|---|
| Griffin, Badger, Vulcan, Blizzard | flat under the tail pod's roof (Blizzard: in the fin's foot) | 20 mm | |
| Mirage | flat under the tail pod's roof | 16 mm | |
| Hawk | flat under the tail pod's roof | 16 mm | an **action camera** up to 54 x 26 x 30 (across, along, high) on the roof ahead of the pack, under its own 15 mm strap |
| Comet | none | 20 mm | |
| Fastback, Eagle, Valkyrie | none | 16 mm | |

### Stinger Line and Tiger Line (the engine frames)

| Frame | VTX | Camera | Battery envelope | Extras |
|---|---|---|---|---|
| Stinger 5", Hornet 5", Dart 5", Tigerbee 5" | analog, 20 x 20 (28 x 28 x 7, TX800 class) or 30.5 x 30.5 (36 x 36 x 8), rear bay | 19 mm micro, 22 mm mini variant, 15 to 45 degrees | 38 x 78 x 40 (6S 1100 to 1300) | GPS 22 x 20 on a mast over the tail with the XT60 socket at its foot, or the socket alone; a saddle for the ESC's capacitor |
| Raptor 7" | analog, 20 x 20 or 30.5 x 30.5, **front** bay | 19 / 22 mm; plus a Raspberry Pi Camera Module 2 / 3 on a servo turret | 46 x 140 x 46 (6S LiPo, about 3300 mAh) | companion computer: 85 x 56 board (Pi 3/4/5, Radxa ROCK 3C/4C+/5C) or Zero-size; 9 g SG90 / MG90S class tilt servo |
| Orb 7" | 20 x 20 behind the camera; 30.5 or 20 x 20 in either side bay | 19 / 22 mm | 46 x 132 x 46 (6S 3000 to 3300) | Zero-size companion computer (Pi Zero / Zero 2 W, Radxa Zero / Zero 3W / 3E); cargo up to 90 x 90 x 45 between the legs |
| Tiger Beetle V2 6" HD | **digital HD air unit up to 36 x 36 x 15**, 30.5 or 20 mm holes, rear bay | HD camera 20 mm wide (19 and 22 mm mounts too) | 40 x 95 x 40 (6S LiPo, about 1700 mAh) | two antennas 70 degrees apart |
| Tigerbee 7" LR | analog, 20 x 20 or 30.5 x 30.5, rear bay | 19 / 22 mm | 46 x 110 x 46 (6S LiPo, about 2600 mAh) | GPS on a mast 60 mm above the top plate, over the battery; receiver T antenna on the rear right arm |
| Tiger Beetle 7" (reconstruction) | 30.5 class analog with fan or heat sink (36 x 36 x 9), front bay on the camera plate | 19 mm only in the assumed 25 mm gap | 40 x 110 x 42 (6S LiPo, about 2000 mAh) | GPS tray, XT60 holder |

Raptor's README has a fit note worth reading before you buy a computer: 100 x 72 mm boards do **not** fit, because the floor is 66 mm wide and the side panels stand about 61 mm apart.

### Specials

| Frame | Stack | VTX | Camera | Battery envelope | Notes |
|---|---|---|---|---|---|
| Swan 3.5" | 20 x 20 M2: ESC, FC, analog VTX | analog, on the stack | 19 mm, 20 to 40 degrees in 5 degree steps | 30 x 68 x 28 (4S 650 to 850), **under the floor** on a strap | receiver 11 x 16 x 3 in the tail; antennas on the TPU tail fin |
| Coral 5" | 30.5 x 30.5 on four M3 heat-set inserts: ESC 46 x 44.5 x 8.5, FC 42 x 40 x 8 | 20 x 20 M2, analog or a digital "lite" board with its heat sink (29 x 29 x 10) | 19 mm micro, 20 to 45 degrees, between TPU shims | 35 x 75 x 35 (6S 1100 to 1300), on the deck | ELRS receiver 18 x 13 x 4 on the belly; SMA straight up through the tail of the deck; XT60 in a pocket under the tail |
| Apex 5" | 30.5 and 20 x 20, 22 mm bay | 30 x 30 x 10 digital in the tail, on 2 mm nylon spacers, M2 at 25.5 mm | 19 mm, 20 to 50 degrees | 35 x 70 x 35 (6S 1100 to 1300), on the roof | rear wing carries two VTX antennas 90 degrees apart, receiver antenna between them |
| Longbow 7.5" | 30.5: ESC and FC, both in the bay above the deck | analog 36 x 36 x 9, 30.5 or 20 holes | 19 mm, 10 to 40 degrees | 46 x 110 x 46 (6S LiPo, about 2600 mAh), or a 6S1P 21700 block of 66 x 72 x 45 on the `li_ion_tray` | GPS 25 x 25 x 8 at the nose of the roof; tail trident with the SMA raked 25 degrees back, two receiver antennas 90 degrees apart, XT60 |

## Things the fit checks do not cover

- **21700 packs need more room than they seem to.** A cell is 21 mm across and 70 mm long, so six of them make a block of about 66 x 72 x 45 mm. A box 45 or 46 mm wide takes four cells side by side, not six and not twelve. Earlier versions of these pages promised 6S2P packs in such boxes; no frame here carries one.
- **Cables and connectors.** Most wires are not modelled. Stinger's side panels have a USB gate at the FC's height; if your FC revision puts the connector elsewhere, move it (`GATE_Y` in `frames/stinger/src/stinger/accessories/side_panel.py`).
- **Heat.** A fit check says the VTX fits in its bay, not that it stays cool there. The Shell Line and the Armor Line enclose their VTX and there is no thermal model. Do not run a VTX at full power on the bench.
- **Radio.** Antenna positions are chosen to clear the props and point the right way; nothing models reception. PETG is transparent to radio, carbon is not.
- **Servo and payload loads.** Orb's README says plainly that neither the cargo plate's strength nor the motors' thrust was calculated for its payload figures.

## Checking your own parts

1. Measure your board, VTX, camera or battery with calipers.
2. Open the envelope file named above and compare.
3. If yours is bigger, edit the number. On an engine frame, set it in the design's `__init__.py` (Orb does `E.BATTERY_SIZE = (46.0, 132.0, 46.0)`), not in the engine, unless every frame should change.
4. Run `uv run --frozen <cli> check`. Read the fit lines.
5. If it passes, re-export. If it fails, the detail tells you which part is in the way and by how much.

More on changing numbers safely in [Make your own variant](../hacking/make-your-own-variant.md).
