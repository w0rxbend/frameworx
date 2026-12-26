# The Shell Line

Five frames, one idea refined in public: a carbon skeleton wholly dressed in printed shells that meet on one parting line. This page walks the line from Pebble to Pearl to Droplet, then to its two seven-inch siblings Stingray and Swift, and records what changed at each step and why.

> [!WARNING]
> **Open defect on all five: the arms ring too low.** Loaded with everything they carry, their first bending mode is 87 to 159 Hz by calculation, against a target of 250 Hz. It is accepted for now and not fixed. Read [the open defect](arm-engineering.md#the-shell-lines-open-defect) before you order carbon.

```mermaid
flowchart LR
    SWAN([Swan 3.5-inch<br/>supportless canopy]) -. the shell idea .-> PEBBLE
    PEBBLE[Pebble 5-inch<br/>first clad skeleton] --> PEARL[Pearl 5-inch<br/>built round its gear]
    PEARL --> DROPLET[Droplet 7-inch<br/>scaled to seven]
    DROPLET --> STINGRAY[Stingray 7-inch<br/>faceted, on legs]
    DROPLET --> SWIFT[Swift 7-inch<br/>camera drone, light bar]
```

## The shared recipe

Every frame in the line is built the same way. Learn it once:

1. **The skeleton is carbon:** one 5 mm plate (body, four arms, motor pads) and a 2 mm deck on four hex standoffs, screwed to the ends of the stack's own bolts.
2. **The parting line is the plate's mid-plane** (Z = 2.5). Upper shells stand on it from above, lower shells hang from it below, with a 0.3 mm gap to the carbon.
3. **Each shell prints standing on that rim.** A cross-section is a straight skirt over the plate's edge, then a curve or facets to the crest. Its inside is the largest outline that keeps the wall thickness and never leans in faster than 45 degrees going up, ending in flat ceiling terraces the printer bridges. In the code's words:

   ```
   x(z) = min over the heights z2 above z (up to the ceiling) of inset(z2) + (z2 - z)
   ```

4. **The deck follows the shell, not the other way round.** Its outline is the shell's flat top, 1.8 mm in, so it sits flush in a rebate and holds the upper shell down. The lower shell is a part of its own: the belly has four screws from below, the feet sit in the motor screws' clamp, and each sleeve is trapped at both ends.
5. **The wheelbase is the smallest round size where the prop discs clear the shell.** Each frame's `analyse` prints the study that picks it.
6. **Arms are tapered for equal strength.** Width follows the bending moment down to a minimum, so carbon sits where the load is. (See [Arm engineering](arm-engineering.md).)

## Pebble 5": the proof of concept

![Pebble 5"](../../frames/pebble/exports/renders/hero.png)

The first one. A smooth white pebble with one seam, slim arm sleeves and motor cups. The carbon shows in one place only: the flat deck, flush with the shell like a glass insert.

| Decision | Why |
|---|---|
| **225 mm wheelbase** | The smallest round size where the prop discs stay clear of the shell outline: at 220 mm the discs overlap it by 1.4 mm, at 225 mm they clear it by 0.9 mm (measured conservatively: the widest outline of the shell, at any height) |
| **Belly became a flat sole with a 45 degree chamfer** | It started as a dome. Next to the pad window that left an 8 mm eave, a poor print. As a sole: 0 mm² of bridge, 0.6 mm² of overhang |
| **The deck follows the shell's flat top** | The first deck was rectangular and stuck out past the shell at the tail. The thin-wall check caught it |
| **Arms taper 20 to 12 mm** in a 5 mm plate | Same vertical strength as a full 20 mm arm (637 N), 32 % lighter (8.3 g against 12.2 g per arm) |
| **Antennas inside the tail** | PETG is transparent to radio, carbon is not. A recommendation, not a measurement |

Result: **36/36** frame checks, **16/16** joint checks, **14/14** printed parts, the skin covering 1017 of 1030 sample points round the plate's edge (the other 13 fall in the 0.3 mm seams between parts), **40** tests, and the open defect: 159 Hz.

The honest costs, from Pebble's README: up to about 221 g for the clad frame (88.7 g carbon, 34 g of hardware, at most 98.3 g of skin printed solid) against 110 to 130 g for a typical open 5"; and the ESC and VTX are enclosed with no thermal model behind the vent row.

## Pearl 5": built round real hardware

![Pearl's tail: SMA boss, receiver tubes, fan grille](../../frames/pearl/exports/renders/tail.png)

Pebble used generic envelopes. Pearl was sized for a specific shopping list: a **SpeedyBee F405 V4 + BLS 55A** 30.5 stack, a **Rush Tank Max Solo** 2.5 W analog VTX with a fan, a **Foxeer Cat 3 Micro** night camera, an ELRS receiver with two antennas, an SMA pigtail and a big ESC capacitor.

| | Pebble | Pearl | Why it changed |
|---|---|---|---|
| Hardware | typical envelopes | named models, each envelope a published size rounded up | so the fit checks mean something for a real build |
| VTX | 25 x 25 digital "lite" | Rush Tank Max Solo in a printed tray, under a grille of 23 holes of 2.2 mm | it has no standard holes and a fan that needs air |
| Antennas | "put them inside" | SMA boss in the tail (12 mm, 3 mm proud, 22 degrees up) + two TPU receiver tubes | a real pigtail and real diversity antennas |
| Capacitor | none | a cradle for a 12.5 x 25 mm can, across the frame ahead of the stack | ESC noise on 6S |
| Visible screws from above | two at each motor, one on each side of the nose | two at each motor: the camera's side screws go in before the shell | as few as the line can do. An earlier version showed none, and then nothing held the lower skin on |
| Wheelbase | 225 mm | **235 mm** | a 46 mm ESC means a wider body; at 225 mm the discs would overlap the shell by 3.4 mm, at 235 mm they clear it by 1.1 mm |
| Deck standoffs | hex, at the ends of the stack's bolts | the same | the Rush Tank fills the tail, so the deck has to stand on the stack |

> [!NOTE]
> Pearl's README records that it could not find a "SpeedyBee F407". SpeedyBee makes F405 boards (V4, V5, Mini, AIO), so the stack is sized for the largest of them, the F405 V4 with the BLS 55A. The same note carries through Droplet, Stingray and Swift.

Result: **37/37** frame checks, **16/16** joint checks, **16/16** printed parts, edge covered at 1035 of 1056 points, **40** tests, and the open defect: 153 Hz.

## Droplet 7": the same idea, two inches bigger

![Droplet 7" through its skin](../../frames/droplet/exports/renders/xray.png)

Pearl scaled to seven inches for long range: 2806.5 / 2807 motors (one slot per corner takes both 16 x 16 and 19 x 19 patterns), a 19 to 22 mm analog camera, and a single SMA lollipop antenna.

| Decision | Why |
|---|---|
| **290 mm wheelbase** | Smallest round size whose prop discs clear the skin: -0.1 mm at 285, **+2.2 mm at 290** |
| **Arms taper 24 to 14 mm** | 13.1 g per arm, 571 N upward like a full 24 mm arm (19.5 g); 1602 N sideways against the full arm's 2743 N |
| **SMA raked 45 degrees up** | So the lollipop leans back and up and touches no prop disc (checked on all four) |
| **Two 1.5 mm TPU shims** | The cradle is sized for a 22 mm camera; the shims take it down to 19 mm |
| **Carbon mass limit raised from 105 to 140 g** | 105 g was a 5" number. 145 mm arms and a 290 mm wheelbase carry about 30 % more plate; open 7" frames run 140 to 180 g of carbon |

The fixes from Droplet's first full check pass are the best argument for checking everything:

- The camera at 20 degrees grazed the top shell's ceiling (1.7 mm³). The camera axis came down 0.6 mm (Z 22 to 21.4), which also cleared a 0.02 mm³ touch between the cradle and the nose.
- The belly's wall at the nose and tail was about 0.6 mm because its inner outline only shifted in X. It now follows the true normal; the share of thin sample points fell from 6.2 % to 3.1 %.
- The belly wall probe had been measuring nothing (its points landed on the arm roots). It moved to y = -60, -5, 5 and 55 and now reads 1.26 mm.
- The camera shim had a 0.7 mm web over its hole. Now 1.7 mm.
- The lollipop joined the renders, the FreeCAD document and the printed-part clash checks.

Result: **42/42** frame checks, **17/17** joint checks, **17/17** printed parts, edge covered at 1166 of 1184 points, **42** tests, and the open defect: 90 Hz.

## Stingray 7": faceted, and on its feet

![Stingray from below: four legs with teal boots](../../frames/stingray/exports/renders/belly.png)

Droplet's carbon, unchanged. A new skin with the character of a toy manta-ray drone: a tall faceted body with a sharp chine, gabled arm sleeves that grow out of the body like wings, four printed legs with teal tips.

| Decision | Why |
|---|---|
| **Stands only on its legs** | Four boot tips in one plane at Z = -31.6, the belly 27.2 mm up, so the camera, belly and antennas stay out of the grass. The belly pad becomes a cover over the stack bolts |
| **Leg and motor foot are one print** | Printed on its rim, leg up. The leg tapers and leans out 12 degrees, so the only bridge is the ring ceiling of the screw-head pocket (a 10 mm span) |
| **Chine flares out by 20 % of the half-width**, 9 mm above the skirt | Facets lean at most 32 degrees from vertical against a 50 degree limit: no supports |
| **Ridge cut by the deck amidships** | The deck has to be flat and wide for the 30.5 standoffs, so the sharp ridge only shows at nose and tail |
| **Sleeve ceiling is a flat terrace under the gable** | The roof is shallow (about 30 degrees), so inside walls rise at 45 degrees to a bridged ceiling; the wire channel is at least 10.7 x 2.9 mm |
| **Pod cup 13.2 mm tall instead of 11** | The sleeve's ridge runs into the cup instead of ending in a stub |
| **Inner walls from the true offset of the plate outline** | On Droplet's engine the shell tips thinned below 0.9 mm in places; not any more |
| **Ceiling ahead of the deck raised to 32.7 from 30.7** | There is no deck over the camera, and the camera at 45 degrees reaches 30.7 |

Its skin checks grew to **5/5**: the edge covered at **1180 of 1184** points; side walls 1.21 mm (top, through the slanted rim of a USB window; 1.51 mm elsewhere) and 1.20 mm (belly) by exact cuts; level on four boots (all at -31.600 mm); nothing but the legs within 20 mm of the ground; and the stack's centre inside the legs' quadrilateral (neighbouring legs 231 mm apart).

One limit moved and the README says why: the bottom sleeve's bridge allowance went from 1150 to 1800 mm². Droplet's sleeve already had the same 1736 mm² of real bridge across the arm; the 1150 had been carried over from a 5" frame.

Result: **42/42** frame checks, **17/17** joint checks, **18/18** printed parts, **5/5** skin, **43** tests, and the open defect: 88 Hz.

## Swift 7": the camera drone

![Swift's light bar under the camera window](../../frames/swift/exports/renders/light_bar.png)

Droplet's carbon again, slightly wider, in a modern camera-drone suit: a low, wide graphite body with a flat top, orange top sleeves, a light bar across the nose, and four short TPU legs.

| Decision | Why |
|---|---|
| **A faceted section, not a superellipse** | Straight skirt, a side facet drafted 8 degrees, a crisp bevel, a flat top across 72 % of the half-width |
| **A real flat top** | Droplet's crest reached 42.5 mm and was cut off at 34. Swift's crest is 34.8 mm, just above the deck, so the top is wide and flat with sharp shoulders |
| **Wider body** | The plate's body is 58 mm at its widest (Droplet: 54), so the shell reads low and wide; the height is unchanged, flush with the deck at 34 |
| **Light bar** | A 24 x 3.2 mm slot under the camera window holding a clear PETG light pipe, a 5 mm WS2812-2020 strip behind it. The camera window got shorter (half-height 14.5 instead of 17) to leave a bridge for it |
| **Four TPU legs** | Hollow 12 mm cones under the motor feet, 4 x M2 x 6 each, all at Z = -16.4. Belly 12.0 mm up, light bar 22.2 mm, camera window 29.3 mm |
| **Orange top sleeves** | The most visible surface from above; only the spool changes |

Its first full check found three failures, and the fixes are instructive:

- **Legs:** 2.5 % of the surface had walls under 0.9 mm (limit 2 %), from the cone's sharp edges and 0.5 mm floors under the screw holes. The flange went from 4 to 5 mm (a 1.5 mm floor) with a 1 mm vertical band on both edges: 0 %.
- **Belly:** the carbon's clearance pocket (plate + 0.3 mm) gnawed a 0.1 mm step into the inner chamfer along the plate's edge, which counted as 6 mm² of bridge (limit 0) and left sliver faces that broke the 3MF export. The chamfer now starts 0.1 mm lower. 0 bridges.
- **Receiver tubes:** the collar cut into the tail's slanted facet (3.6 mm³). Moved 1.4 mm, as on Stingray.

Plus three improvements found along the way: true-offset walls at nose and tail (edge cover up from 1158 to 1168 of 1176 points), the VTX moved 0.5 mm forward (Y = -45.5) to clear the lower faceted tail, and a 3MF exporter that tries several meshes, from 0.005 to 0.02 mm, and takes the first sound one.

Result: **44/44** frame checks, **17/17** joint checks, **19/19** printed parts, **3/3** skin, **44** tests (about 25 minutes for the check and as long again for the tests, on a shared four-core machine), and the open defect: 87 Hz.

## What an audit found on all five

Every frame of the line used to pass all its checks with faults that no check looked at. They are fixed, and each now has a check, and a test that breaks it on purpose:

| Fault | Now |
|---|---|
| Nothing held the lower skin: the belly, the feet and the legs could drop straight off | clamped, screwed or trapped; 16 or 17 joint checks trace every printed piece back to the carbon |
| The battery lead had no way out | a slot behind the pack with a TPU grommet, and a clear 10 mm path from the ESC |
| The stack could not be fitted, or nothing clamped it | M3 bolts through 4 mm holes, clamped from the lock nut to a hex standoff with no gap |
| A 6S2P 21700 pack was claimed for a box that holds four cells | a 45 x 80 x 45 mm LiPo, or on the seven-inches a real 6S1P 21700 pack of 66 x 72 x 45 mm that hangs 12 mm over the deck on each side |
| Half of the arm sleeves could not be fitted | two hands of each, `_a` and `_b` |
| The assembly files had the deck moved twice | every part sits where the model has it |
| Motor screws, USB and the pad needed a strip-down | open recesses in the feet, a TPU plug on either flank, a pad that clips in |

Two things are still awkward. The antennas pass through the top shell, so it lifts off but stays on a tether until they are undone. And the deck stays on the battery lead for good once its XT60 is soldered on.

## The line at a glance

| | Pebble 5" | Pearl 5" | Droplet 7" | Stingray 7" | Swift 7" |
|---|---|---|---|---|---|
| Wheelbase | 225 mm | 235 mm | 290 mm | 290 mm | 290 mm |
| Prop tip gap | 29.6 mm | 36.7 mm | 27.3 mm | 27.3 mm | 27.3 mm |
| Arm taper | 20 to 12 mm | 20 to 12 mm | 24 to 14 mm | 24 to 14 mm | 24 to 14 mm |
| Carbon (manifest) | 88.7 g | 99.7 g | 127.8 g | 128.0 g | 128.5 g |
| Skin, printed solid (upper bound) | 98.3 g | 110.1 g | 137.8 g | 151.7 g | 155.9 g |
| Screws, nuts, standoffs | 34.0 g | 35.0 g | 35.0 g | 35.0 g | 40.1 g |
| **Arms' first mode, target 250 Hz** | **159 Hz** | **153 Hz** | **90 Hz** | **88 Hz** | **87 Hz** |
| Printed designs | 14 | 16 | 17 | 18 | 19 |
| Stands on | pad + 4 feet | pad + 4 feet | pad + 4 feet | 4 legs, belly 27.2 mm up | 4 legs, belly 12.0 mm up |
| Frame checks (+ joints) | 36 (+16) | 37 (+16) | 42 (+17) | 42 (+17) | 44 (+17) |
| Colours | white, grey pad | white | white | white, teal accents | graphite, orange, clear |

## Known open questions

These are carried in every Shell Line README, and they are the line's to-do list:

- **The arms' first mode**, above. It needs a thicker or shorter arm or a stiffer root, and with it a new skin.
- **Heat.** The VTX is enclosed. There is a grille over its fan and a slot under it, but no thermal calculation. Do not run full power on the ground.
- **Printed, not proven.** Bridges and overhangs are measured on the mesh, not on a printer.
- **Seller dimensions.** The Rush Tank Max Solo's size comes from sellers, not the manufacturer. Test-fit your VTX before printing its tray.
- **Statics, not crashes.** The arm numbers are Euler-Bernoulli beam statics (E = 60 GPa, 600 MPa), not a drop test. Stingray's PETG legs survive a hard landing on paper; a hard side hit may snap one.

See also: [3D printing](../guides/3d-printing.md) for how to print these shells, [Checks and analysis](checks-and-analysis.md) for what the skin checks measure, and [The Armor Line](the-armor-line.md) for the ten durable frames that began as Swift's code and went their own way.
