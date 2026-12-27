# Choosing a frame

Twenty-eight frames is a lot of choice. This page narrows it to one: quick picks by mission, a full comparison table with numbers from each frame's manifest and README, a decision tree, and the honest trade-offs of each line.

## Quick picks

| If you want... | Start with | Why |
|---|---|---|
| Your first frameworx build | [Stinger 5"](../frames/stinger/README.md) | Open sandwich, common parts (SpeedyBee F405 stack, analog VTX, 19 mm camera), quick checks, the engine's home |
| A 5" freestyle frame that takes hits | [Dart 5"](../frames/dart/README.md) or [Tigerbee 5"](../frames/tigerbee/README.md) | 6 mm arms sized by beam model and FEA; by calculation, Dart's arm takes 15 % more vertical and 13 % more side load than Stinger's |
| A 7" that shrugs off a bad landing | [Badger 7"](../frames/badger/README.md) or [Griffin 7"](../frames/griffin/README.md) | 8 mm carbon arms that come off with their motor after two screws, a TPU boot under each motor that is bumper and foot in one, 13.8 mm of air under the lowest screw head. Nobody has crashed one yet |
| A 5" that looks like a product, not a kit | [Pebble 5"](../frames/pebble/README.md) or [Pearl 5"](../frames/pearl/README.md) | Carbon skeleton fully clad in a printed shell, one parting line |
| A 7" with a face you will not forget | [Fastback 7"](../frames/fastback/README.md), [Eagle 7"](../frames/eagle/README.md), [Valkyrie 7"](../frames/valkyrie/README.md) or [Vulcan 7"](../frames/vulcan/README.md) | A GT fastback with a wing, a hooked stealth brow, a forked nose with twin fins, or square pylons, over the same 8 mm arms |
| Agile freestyle with attitude | [Apex 5"](../frames/apex/README.md) | Smallest safe wheelbase (214 mm), tapered arms, a supercar body with no visible screws |
| The same as Stinger, but louder | [Hornet 5"](../frames/hornet/README.md) | Every Stinger hard point, new outlines, a two-colour TPU set |
| Digital HD video | [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md) | Tall rear bay for an air unit up to 36 x 36 x 15 mm, 20 mm HD camera mount, twin antennas |
| Cinematic footage with fewer props in view | [Hawk 7"](../frames/hawk/README.md) | A deadcat layout that pushes the front props out to the sides of the camera's view (by calculation they cross 11 % of the FPV picture at 20 degrees of tilt, against 15 % on Griffin), and a base for an action camera of up to 54 x 26 x 30 mm on the roof |
| Long range, open frame | [Longbow 7.5"](../frames/longbow/README.md) or [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | Box-beam arms (Longbow) or 8 mm arms and a GPS mast (Tigerbee LR) |
| Long range, clad and sleek | [Droplet 7"](../frames/droplet/README.md), [Stingray 7"](../frames/stingray/README.md) or [Swift 7"](../frames/swift/README.md) | One carbon skeleton, three skins: smooth, faceted with legs, or camera-drone with a light bar |
| Long range, armored | [Mirage 7"](../frames/mirage/README.md) or [Blizzard 7"](../frames/blizzard/README.md) | A double-ended wide-X cruiser (Mirage), or an orbiter with its GPS in the foot of its fin (Blizzard) |
| Carrying things | [Orb 7"](../frames/orb/README.md) | Round drum body, a nut-grid cargo plate in the one zone no prop blows on, 60 mm legs, a servo release |
| Computer vision | [Raptor 7"](../frames/raptor/README.md) | A bay for a Raspberry Pi or Radxa board and a servo turret that tilts a camera from +15 to -90 degrees |
| No carbon at all | [Swan 3.5"](../frames/swan/README.md) or [Coral 5"](../frames/coral/README.md) | Printed in PA-CF with TPU soft parts; no CNC shop involved. Swan has truss arms, Coral arched T-beam arms |
| To rebuild a Tiger Beetle you already own | [Tiger Beetle 7"](../frames/tiger-beetle/README.md) | Measured reconstruction from traced parts, with a 43-part printed kit and four protection sets |

> [!NOTE]
> "Tiger Beetle" is a commercial 7-inch frame made by a third party. The `tiger-beetle` design is a measured reconstruction traced from the owner's own parts. Tigerbee 5", Tigerbee 7" LR and Tiger Beetle V2 are new designs in its style. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

## All twenty-eight side by side

Carbon is the cut carbon only (standoffs and printed parts excluded), from `exports/manifest.json`. "Layout": a **true X** has all four motors on the diagonals; a **wide X** pushes the motors out sideways so the camera sees less prop; a **stretched X** pushes them fore and aft; a **deadcat** spreads the front pair wide and pulls it back, so the front props stay out of the picture.

| Frame | Line | Props | Motor diagonal, layout | Carbon | Video | Battery envelope (mm) |
|---|---|---|---|---:|---|---|
| [Pebble 5"](../frames/pebble/README.md) | Shell | 5.1" | 225 mm, true X | 88.7 g | **digital** "lite" class, 25 x 25 | 35 x 75 x 35 (6S 1100-1300) |
| [Pearl 5"](../frames/pearl/README.md) | Shell | 5.1" | 235 mm, true X | 99.7 g | analog, Rush Tank Max Solo | 35 x 75 x 35 (6S 1100-1300) |
| [Droplet 7"](../frames/droplet/README.md) | Shell | 7" | 290 mm, true X | 131.0 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 (6S LiPo), or 66 x 72 x 45 (6S1P 21700) |
| [Stingray 7"](../frames/stingray/README.md) | Shell | 7" | 290 mm, true X | 128.0 g | analog, Rush Tank Max Solo class | as Droplet |
| [Swift 7"](../frames/swift/README.md) | Shell | 7" | 290 mm, true X | 128.5 g | analog, Rush Tank Max Solo class | as Droplet |
| [Griffin 7"](../frames/griffin/README.md) | Armor | 7" | 306 mm, true X | 262.8 g | analog, Rush Tank Max Solo class | 45 x 85 x 45, 45 x 75 x 66 or 45 x 103 x 45 (6S LiPo) |
| [Badger 7"](../frames/badger/README.md) | Armor | 7" | 306 mm, true X | 262.1 g | analog, Rush Tank Max Solo class | as Griffin |
| [Mirage 7"](../frames/mirage/README.md) | Armor | 7" | 306 mm, wide X | 263.4 g | analog, Rush Tank Max Solo class | as Griffin |
| [Vulcan 7"](../frames/vulcan/README.md) | Armor | 7" | 306 mm, true X | 262.9 g | analog, Rush Tank Max Solo class | as Griffin |
| [Blizzard 7"](../frames/blizzard/README.md) | Armor | 7" | 306 mm, true X | 261.7 g | analog, Rush Tank Max Solo class | as Griffin |
| [Hawk 7"](../frames/hawk/README.md) | Armor | 7" | 305.5 mm, deadcat | 262.4 g | analog, Rush Tank Max Solo class, plus an action camera (54 x 26 x 30) | as Griffin |
| [Fastback 7"](../frames/fastback/README.md) | Armor | 7" | 306 mm, wide X | 263.2 g | analog, Rush Tank Max Solo class | as Griffin |
| [Comet 7"](../frames/comet/README.md) | Armor | 7" | 306 mm, stretched X | 260.8 g | analog, Rush Tank Max Solo class | as Griffin |
| [Eagle 7"](../frames/eagle/README.md) | Armor | 7" | 305.4 mm, deadcat | 263.6 g | analog, Rush Tank Max Solo class | as Griffin |
| [Valkyrie 7"](../frames/valkyrie/README.md) | Armor | 7" | 305.5 mm, deadcat | 263.0 g | analog, Rush Tank Max Solo class | as Griffin |
| [Stinger 5"](../frames/stinger/README.md) | Stinger | 5.1" | 225 mm, wide X | 118.4 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 (6S 1100-1300) |
| [Hornet 5"](../frames/hornet/README.md) | Stinger | 5.1" | 225 mm, wide X | 122.8 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 |
| [Dart 5"](../frames/dart/README.md) | Stinger | 5.1" | 225 mm, wide X | 127.6 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 |
| [Raptor 7"](../frames/raptor/README.md) | Stinger | 7" | 328 mm, wide X | 265.1 g | analog, 20 x 20 or 30.5 | 46 x 140 x 46 (6S LiPo, about 3300) |
| [Orb 7"](../frames/orb/README.md) | Stinger | 7" | 341 mm, true X | 250.5 g | analog, 20 x 20 front; 30.5 or 20 in the side bays | 46 x 132 x 46 (6S 3000-3300) |
| [Tiger Beetle 7"](../frames/tiger-beetle/README.md) | Tiger | 7" | 304.2 mm, as traced (front arms 33.4 deg, rear 40.2 deg) | 141.1 g | analog, 30.5 and 20 x 20 | 40 x 110 x 42 (6S LiPo, about 2000) |
| [Tigerbee 5"](../frames/tigerbee/README.md) | Tiger | 5.1" | 225 mm, wide X | 137.5 g | analog, 20 or 30.5 | 38 x 78 x 40 |
| [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md) | Tiger | 6" | 265 mm, wide X | 163.3 g | **digital**, up to 36 x 36 x 15 | 40 x 95 x 40 (6S LiPo, about 1700) |
| [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | Tiger | 7" | 315 mm, true X | 229.4 g | analog, 20 or 30.5 | 46 x 110 x 46 (6S LiPo, about 2600) |
| [Swan 3.5"](../frames/swan/README.md) | Specials | 3.5" | 161.8 mm, wide X | none (printed, at most 71.5 g) | analog 20 x 20 in the stack | 30 x 68 x 28 (4S 650-850), under the floor |
| [Coral 5"](../frames/coral/README.md) | Specials | 5.1" | 222.0 mm, true X | none (printed, at most 109.4 g) | 20 x 20, analog or digital "lite" | 35 x 75 x 35 (6S 1100-1300) |
| [Apex 5"](../frames/apex/README.md) | Specials | 5.1" | 214 mm, true X | 127.6 g | **digital**, 30 x 30 in the tail | 35 x 70 x 35 (6S 1100-1300) |
| [Longbow 7.5"](../frames/longbow/README.md) | Specials | 7.5" | 320 mm, true X | 192.1 g | analog, 20 or 30.5 | 46 x 110 x 46 (6S LiPo, about 2600), or 66 x 72 x 45 (6S1P 21700) |

On the clad frames the carbon number hides the other half of the weight: the printed skin. Upper bounds if printed solid, from the manifests: Pebble 98.3 g, Pearl 110.1 g, Droplet 137.8 g, Stingray 151.7 g, Swift 155.9 g; on the Armor Line, from 146.2 g (Griffin) to 158.7 g (Hawk), two spare parts included. An Armor frame's whole mass, carbon, prints and hardware, is 455 to 469 g. Real prints at 20 to 40 % infill come out lighter.

### How sure is each one?

Every frame passes its own checks; the counts tell you how much each one is asked to prove. They come from the `verified` block of each `frame.json`, the last recorded run. The five Shell Line frames pass everything but one: their arms' first bending mode misses the 250 Hz target, and `check` prints that as `OPEN` instead of hiding it.

| Frame | Checks in one run | Tests | Strength model |
|---|---|---:|---|
| Pebble 5" | 36 frame, 16 joint, 14 printed parts, 2 skin | 40 | wheelbase and arm studies; **arms' first mode misses its target** |
| Pearl 5" | 37 frame, 16 joint, 16 printed parts, 2 skin | 40 | wheelbase and arm studies; **arms' first mode misses its target** |
| Droplet 7" | 53 frame, 11 box, 17 joint, 12 printed parts, 3 skin, 11 service, 6 arm | 104 | 3D study of the whole skeleton, gate at 250 Hz |
| Stingray 7" | 42 frame, 17 joint, 18 printed parts, 5 skin | 43 | wheelbase and arm studies; **arms' first mode misses its target** |
| Swift 7" | 44 frame, 17 joint, 19 printed parts, 3 skin | 44 | wheelbase and arm studies; **arms' first mode misses its target** |
| Griffin 7" | 144 on the whole aircraft, prints included | 232 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Badger 7" | 144 on the whole aircraft, prints included | 214 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Mirage 7" | 144 on the whole aircraft, prints included | 215 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Vulcan 7" | 144 on the whole aircraft, prints included | 216 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Blizzard 7" | 144 on the whole aircraft, prints included | 221 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Hawk 7" | 144 on the whole aircraft, prints included | 223 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Fastback 7" | 143 on the whole aircraft, prints included | 218 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Comet 7" | 143 on the whole aircraft, prints included | 218 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Eagle 7" | 143 on the whole aircraft, prints included | 207 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Valkyrie 7" | 143 on the whole aircraft, prints included | 212 | 3D study of the arm in its root (`studies/arm_fea.py`), a hand calculation of the joint |
| Stinger 5" | 60 frame, 15 printed parts, 33 dressed quad | 75 | beam model + FEA (`stinger analyse`) |
| Hornet 5" | 60 frame, 14 printed parts, 32 dressed quad | 35 | engine beam model + FEA |
| Dart 5" | 63 frame, 16 printed parts, 30 dressed quad | 24 | beam model + FEA |
| Raptor 7" | 68 frame, 20 printed parts, 52 dressed quad | 51 | beam model + FEA, 3D study of the whole frame |
| Orb 7" | 67 frame, 15 printed parts, 44 dressed quad | 55 | beam model + FEA, 3D study of the whole frame, momentum-theory aero |
| Tiger Beetle 7" | 48 frame, 43 printed parts, 7 kit screws | 112 | none (a reconstruction; fidelity to the scans is checked instead) |
| Tigerbee 5" | 63 frame, 21 printed parts, 30 dressed quad | 30 | beam model + FEA |
| Tiger Beetle V2 6" HD | 63 frame, 20 printed parts, 31 dressed quad | 30 | beam model + FEA |
| Tigerbee 7" LR | 63 frame, 20 printed parts, 29 dressed quad | 33 | beam model + FEA |
| Swan 3.5" | 46 frame, 5 printed parts | 50 | equal-strength truss study |
| Coral 5" | 49 frame, 5 printed parts | 73 | layout, arm-section, leg and print-layer studies |
| Apex 5" | 54 frame, 10 printed parts | 86 | wheelbase and arm studies |
| Longbow 7.5" | 69 frame, 11 printed parts | 106 | plane-frame FE + shear-flexible beam, glued-joint sums |

What those columns mean is in [Checks and analysis](concepts/checks-and-analysis.md).

## The decision tree

```mermaid
flowchart TD
    A{Can you get carbon<br/>cut by a CNC shop?} -->|no| N{Prop size?}
    N -->|3.5 inch| SWAN[Swan 3.5-inch<br/>printed truss arms]
    N -->|5 inch| CORAL[Coral 5-inch<br/>printed T-beam arms]
    A -->|yes| B{Prop size?}
    B -->|5 inch| C{What matters most?}
    C -->|a simple first build| STINGER[Stinger 5-inch]
    C -->|surviving crashes| D{Look?}
    D -->|straight and plain| DART[Dart 5-inch]
    D -->|tiger face| TIGERBEE[Tigerbee 5-inch]
    C -->|snappy flips| APEX[Apex 5-inch]
    C -->|style| E{Open or clad?}
    E -->|open, aggressive| HORNET[Hornet 5-inch]
    E -->|clad, smooth| F{Exact hardware list?}
    F -->|SpeedyBee + Rush Tank Max Solo + Foxeer Cat 3| PEARL[Pearl 5-inch]
    F -->|generic, digital lite VTX| PEBBLE[Pebble 5-inch]
    B -->|6 inch| V2[Tiger Beetle V2 6-inch HD]
    B -->|7 inch or more| G{Mission?}
    G -->|carry cargo| ORB[Orb 7-inch]
    G -->|computer vision| RAPTOR[Raptor 7-inch]
    G -->|rebuild my Tiger Beetle| TB[Tiger Beetle 7-inch]
    G -->|cinema, action camera| HAWK[Hawk 7-inch]
    G -->|take hits, land anywhere| K{Which armor?}
    K -->|rally raid, square bumper| BADGER[Badger 7-inch]
    K -->|the plain original| GRIFFIN[Griffin 7-inch]
    K -->|flat facets, twin pylons| VULCAN[Vulcan 7-inch]
    G -->|turn heads| M{Which face?}
    M -->|GT fastback and wing| FASTBACK[Fastback 7-inch]
    M -->|teardrop, rocket nozzle| COMET[Comet 7-inch]
    M -->|stealth, hooked brow| EAGLE[Eagle 7-inch]
    M -->|forked nose, twin fins| VALKYRIE[Valkyrie 7-inch]
    G -->|long range| H{Open, clad or armored?}
    H -->|open| I{Arms?}
    I -->|box beams, 7.5-inch props| LONGBOW[Longbow 7.5-inch]
    I -->|8 mm plate, GPS mast| LR[Tigerbee 7-inch LR]
    H -->|clad| J{Which skin?}
    J -->|smooth pebble| DROPLET[Droplet 7-inch]
    J -->|faceted, on legs| STINGRAY[Stingray 7-inch]
    J -->|camera drone, light bar| SWIFT[Swift 7-inch]
    H -->|armored| L{Which hull?}
    L -->|double-ended cruiser| MIRAGE[Mirage 7-inch]
    L -->|orbiter with a fin| BLIZZARD[Blizzard 7-inch]
```

## What each line costs you

Every line buys something with something. Better to know before the carbon order.

### Shell Line: the beautiful one

- **You get:** a quad that looks like a product. One parting line, the carbon edge hidden all round, no supports needed for any part, and hardly a screw in sight.
- **You pay:** weight (Pebble's README puts the clad frame at up to about 221 g against 110 to 130 g for a typical open 5"), heat (the VTX lives inside a closed shell and there is no thermal model: do not run full power on the ground), and **arms that ring too low**: 87 to 159 Hz by calculation against the line's own 250 Hz target, right where the props shake them. That is an open defect, not a footnote: read [Arm engineering](concepts/arm-engineering.md#the-shell-lines-open-defect) before you pick one for smooth video. The checks take 15 to 25 minutes.

### Armor Line: the tough one

- **You get:** four identical 8 mm carbon arms from one cut file, so one spare fits every corner of all ten frames; an arm that comes off with its motor after two screws, the stack still closed; USB and a battery swap without a tool; a one-piece canopy with nothing of the frame in the camera's picture; GPS on six of them (Griffin, Badger, Mirage, Vulcan, Blizzard, Hawk); and ten bodies to choose from.
- **You pay:** weight (455 to 469 g of frame with everything on it, 261 to 264 g of that carbon); a belly only 13.8 mm off the ground; an arm joint whose strength is a hand calculation a few percent over its limits (2082 N sideways against 2000, 612 N up against 600); six screws to take the camera out; an unmodelled hot VTX in the tail pod; and the honest fact that nobody has built one. The lowest arm mode is 190 to 191 Hz by a 3D study, clear of the hover band but not of every motor speed: see [The Armor Line](concepts/the-armor-line.md#how-strong-and-how-stiff).

### Stinger Line: the practical one

- **You get:** open, serviceable frames; arms that slide out while the stack stays in place, after two bolts of their own (three on Stinger and Hornet, whose braces hold on too) and half a turn on the four stack bolts, which clamp the arm roots as well (not on Raptor, where they clamp a core instead); TPU accessories that clip onto standoffs and come off on an assembled quad; one engine, so a fix lands in every frame built on it at once.
- **You pay:** more printed bits to manage (Stinger's kit is 13 kinds of part, about 76 g). The 7" members are heavy on purpose: Raptor's 265.1 g of carbon buys 10 mm arms and roots whose lowest mode sits, by its 3D study, more than 10 % above the hover band of 137 to 161 Hz.

### Tiger Line: the familiar face

- **You get:** the look of a well-known frame, a five-variant side-panel family (vented, honeycomb, armor, carbon composite, LED), and on the three new designs, arms sized by calculation on a full-length sandwich floor.
- **You pay:** the reconstruction is only as good as the pen: plate thickness, the gap between the camera plate and the top deck, and the large holes are stated assumptions you should check against the frame in your hands. Its DXF files also contain splines (most shops accept them; some want arcs).

### Specials: the experiments

- **You get:** ideas you will not find in a kit. A box-beam arm 3.4 times stiffer than a solid 8 mm plate (Longbow), the smallest safe 5" wheelbase (Apex), and two frames with no carbon at all: Swan, and Coral, whose T-beam arm is about 16 times stiffer upward than a flat 5 mm printed plank of the same outline (188.5 against 11.9 N/mm).
- **You pay:** each is its own package with its own conventions, and each is a one-off: there is no engine to share fixes with. The printed frames carry printed plastic's weak spot, its layers: Coral's foot is a fuse on purpose: its neck breaks at 71 N sideways, so that the leg (154 N) and the unibody do not.

## Still undecided?

- Check the gear you already own against [Electronics fit](guides/electronics-fit.md).
- Read the frame READMEs: each one has a "what was not checked" section. That is the most useful paragraph in the repo.
- Pick the one whose hero render makes you grin. It is a hobby.
