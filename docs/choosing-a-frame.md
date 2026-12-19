# Choosing a frame

Twenty-eight frames is a lot of choice. This page narrows it to one: quick picks by mission, a full comparison table with numbers from each frame's manifest and README, a decision tree, and the honest trade-offs of each line.

## Quick picks

| If you want... | Start with | Why |
|---|---|---|
| Your first frameworx build | [Stinger 5"](../frames/stinger/README.md) | Open sandwich, common parts (SpeedyBee F405 stack, analog VTX, 19 mm camera), quick checks, the engine's home |
| A 5" freestyle frame that takes hits | [Dart 5"](../frames/dart/README.md) or [Tigerbee 5"](../frames/tigerbee/README.md) | 6 mm arms sized by beam model and FEA; Dart's arm takes 77 % more vertical and 85 % more side load than Stinger's |
| A 7" that shrugs off a bad landing | [Badger 7"](../frames/badger/README.md) or [Griffin 7"](../frames/griffin/README.md) | 8 mm (Badger) or 7 mm (Griffin) carbon arms clamped in a sandwich you can unbolt, TPU motor rings, a TPU bumper in front of the camera, the belly 17.0 or 23.5 mm off the ground |
| A 5" that looks like a product, not a kit | [Pebble 5"](../frames/pebble/README.md) or [Pearl 5"](../frames/pearl/README.md) | Carbon skeleton fully clad in a printed shell, one parting line |
| A 7" with a face you will not forget | [Fastback 7"](../frames/fastback/README.md), [Eagle 7"](../frames/eagle/README.md), [Valkyrie 7"](../frames/valkyrie/README.md) or [Vulcan 7"](../frames/vulcan/README.md) | A GT fastback with a wing, a stealth chine, gull wings or cyber-mech gills, over 6 to 7 mm carbon arms |
| Agile freestyle with attitude | [Apex 5"](../frames/apex/README.md) | Smallest safe wheelbase (214 mm), tapered arms, a supercar body with no visible screws |
| The same as Stinger, but louder | [Hornet 5"](../frames/hornet/README.md) | Every Stinger hard point, new outlines, a two-colour TPU set |
| Digital HD video | [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md) | Tall rear bay for an air unit up to 36 x 36 x 15 mm, 20 mm HD camera mount, twin antennas |
| Cinematic footage with fewer props in view | [Hawk 7"](../frames/hawk/README.md) | A deadcat layout that pushes the front props out to the sides of the camera's view (the field of view itself is not modelled), and a pad for an action camera on the nose |
| Long range, open frame | [Longbow 7.5"](../frames/longbow/README.md) or [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | Box-beam arms (Longbow) or 8 mm arms and a GPS mast (Tigerbee LR) |
| Long range, clad and sleek | [Droplet 7"](../frames/droplet/README.md), [Stingray 7"](../frames/stingray/README.md) or [Swift 7"](../frames/swift/README.md) | One carbon skeleton, three skins: smooth, faceted with legs, or camera-drone with a light bar |
| Long range, armored | [Mirage 7"](../frames/mirage/README.md) or [Blizzard 7"](../frames/blizzard/README.md) | A wide-X cruiser with twin side panniers and its GPS on a tail bridge (Mirage), or an orbiter with its GPS and receiver antennas in a dorsal fin (Blizzard) |
| Carrying things | [Orb 7"](../frames/orb/README.md) | Round drum body, a nut-grid cargo plate in the one zone no prop blows on, 60 mm legs, a servo release |
| Computer vision | [Raptor 7"](../frames/raptor/README.md) | A bay for a Raspberry Pi or Radxa board and a servo turret that tilts a camera from +15 to -90 degrees |
| No carbon at all | [Swan 3.5"](../frames/swan/README.md) or [Coral 5"](../frames/coral/README.md) | Printed in PA-CF with TPU soft parts; no CNC shop involved. Swan has truss arms, Coral arched T-beam arms |
| To rebuild a Tiger Beetle you already own | [Tiger Beetle 7"](../frames/tiger-beetle/README.md) | Measured reconstruction from traced parts, with a 16-part printed kit |

> [!NOTE]
> "Tiger Beetle" is a commercial 7-inch frame made by a third party. The `tiger-beetle` design is a measured reconstruction traced from the owner's own parts. Tigerbee 5", Tigerbee 7" LR and Tiger Beetle V2 are new designs in its style. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

## All twenty-eight side by side

Carbon is the cut carbon only (standoffs and printed parts excluded), from `exports/manifest.json`. "Layout": a **true X** has all four motors on the diagonals; a **wide X** pushes the motors out sideways so the camera sees less prop; a **stretched X** pushes them fore and aft; a **deadcat** spreads the front pair wide and pulls it back, so the front props stay out of the picture.

| Frame | Line | Props | Motor diagonal, layout | Carbon | Video | Battery envelope (mm) |
|---|---|---|---|---:|---|---|
| [Pebble 5"](../frames/pebble/README.md) | Shell | 5.1" | 225 mm, true X | 88.6 g | **digital** "lite" class, 25 x 25 | 35 x 75 x 35 (6S 1100-1300) |
| [Pearl 5"](../frames/pearl/README.md) | Shell | 5.1" | 235 mm, true X | 99.8 g | analog, Rush Tank Max Solo | 35 x 75 x 35 (6S 1100-1300) |
| [Droplet 7"](../frames/droplet/README.md) | Shell | 7" | 290 mm, true X | 128.0 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 (6S2P 21700, or 6S 2200-3000) |
| [Stingray 7"](../frames/stingray/README.md) | Shell | 7" | 290 mm, true X | 128.1 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 |
| [Swift 7"](../frames/swift/README.md) | Shell | 7" | 290 mm, true X | 128.6 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 |
| [Griffin 7"](../frames/griffin/README.md) | Armor | 7" | 306 mm, true X | 230.4 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 (6S LiPo or 6S2P 21700) |
| [Badger 7"](../frames/badger/README.md) | Armor | 7" | 306 mm, true X | 248.7 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Mirage 7"](../frames/mirage/README.md) | Armor | 7" | 311.3 mm, wide X | 216.3 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Vulcan 7"](../frames/vulcan/README.md) | Armor | 7" | 306 mm, true X | 232.7 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Blizzard 7"](../frames/blizzard/README.md) | Armor | 7" | 300 mm, true X | 198.7 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Hawk 7"](../frames/hawk/README.md) | Armor | 7" | 304.6 mm, deadcat | 200.7 g | analog, Rush Tank Max Solo class, plus an action camera (38 x 26 x 30) | 45 x 85 x 45 |
| [Fastback 7"](../frames/fastback/README.md) | Armor | 7" | 302.9 mm, wide X | 199.7 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Comet 7"](../frames/comet/README.md) | Armor | 7" | 306.9 mm, stretched X | 184.4 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Eagle 7"](../frames/eagle/README.md) | Armor | 7" | 304.0 mm, deadcat | 205.8 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Valkyrie 7"](../frames/valkyrie/README.md) | Armor | 7" | 305.1 mm, deadcat | 187.9 g | analog, Rush Tank Max Solo class | 45 x 85 x 45 |
| [Stinger 5"](../frames/stinger/README.md) | Stinger | 5.1" | 225 mm, wide X | 116.1 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 (6S 1100-1300) |
| [Hornet 5"](../frames/hornet/README.md) | Stinger | 5.1" | 225 mm, wide X | 123.3 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 |
| [Dart 5"](../frames/dart/README.md) | Stinger | 5.1" | 225 mm, wide X | 135.4 g | analog, 20 x 20 or 30.5 | 38 x 78 x 40 |
| [Raptor 7"](../frames/raptor/README.md) | Stinger | 7" | 328 mm, wide X | 316.5 g | analog, 20 x 20 or 30.5 | 46 x 140 x 46 (6S 3000-4000, or 6S2P 21700) |
| [Orb 7"](../frames/orb/README.md) | Stinger | 7" | 354 mm, true X | 300.6 g | analog, 20 x 20 front; 30.5 or 20 in the side bays | 46 x 132 x 46 (6S 3000-3300) |
| [Tiger Beetle 7"](../frames/tiger-beetle/README.md) | Tiger | 7" | 304.2 mm, as traced (front arms 33.4 deg, rear 40.2 deg) | 165.1 g | analog, 30.5 and 20 x 20 | 40 x 110 x 42 (6S 1800-2200, or 6S1P 21700) |
| [Tigerbee 5"](../frames/tigerbee/README.md) | Tiger | 5.1" | 225 mm, wide X | 145.4 g | analog, 20 or 30.5 | 38 x 78 x 40 |
| [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md) | Tiger | 6" | 265 mm, wide X | 173.4 g | **digital**, up to 36 x 36 x 15 | 40 x 95 x 40 (6S 1500-2200) |
| [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | Tiger | 7" | 315 mm, true X | 244.2 g | analog, 20 or 30.5 | 46 x 110 x 46 (6S 3000-4000, or 6S1P 21700) |
| [Swan 3.5"](../frames/swan/README.md) | Specials | 3.5" | 161.8 mm, wide X | none (printed, at most 71.5 g) | analog 20 x 20 in the stack | 30 x 68 x 28 (4S 650-850), under the floor |
| [Coral 5"](../frames/coral/README.md) | Specials | 5.1" | 222.0 mm, true X | none (printed, at most 108.9 g) | 20 x 20, analog or digital "lite" | 35 x 75 x 35 (6S 1100-1300) |
| [Apex 5"](../frames/apex/README.md) | Specials | 5.1" | 214 mm, true X | 135.2 g | **digital**, 30 x 30 in the tail | 35 x 70 x 35 (6S 1100-1300) |
| [Longbow 7.5"](../frames/longbow/README.md) | Specials | 7.5" | 320 mm, true X | 192.1 g | analog, 20 or 30.5 | 46 x 110 x 46 (6S LiPo or 6S Li-ion 21700) |

On the clad frames the carbon number hides the other half of the weight: the printed skin. Upper bounds if printed solid, from the manifests: Pebble 88.4 g, Pearl 108.8 g, Droplet 134.9 g, Stingray 146.8 g, Swift 157.1 g; on the Armor Line, from 162.9 g (Valkyrie) to 239.2 g (Badger). Real prints at 20 to 40 % infill come out lighter.

### How sure is each one?

Every frame passes its own checks; the counts tell you how much each one is asked to prove. Frame checks and printed-part counts are from the READMEs and manifests; tests are what `pytest --collect-only` finds (parametrised tests count once per case).

| Frame | Frame checks | Printed parts checked | Tests | Strength model |
|---|---:|---:|---:|---|
| Pebble 5" | 22 | 9 | 8 | wheelbase and arm studies |
| Pearl 5" | 23 | 12 | 8 | wheelbase and arm studies |
| Droplet 7" | 27 | 13 | 9 | wheelbase and arm studies |
| Stingray 7" | 27 + 5 skin | 14 | 10 | wheelbase and arm studies |
| Swift 7" | 29 + 3 skin | 15 | 10 | wheelbase and arm studies |
| Griffin 7" | 38 + 1 stance | 13 | 32 | arm study (beam model only) |
| Badger 7" | 38 + 1 stance | 13 | 32 | arm study (beam model only) |
| Mirage 7" | 38 + 1 stance | 12 | 31 | arm study (beam model only) |
| Vulcan 7" | 38 + 1 stance | 12 | 31 | arm study (beam model only) |
| Blizzard 7" | 40 + 1 stance | 12 | 15 | wheelbase and arm studies (beam model only) |
| Hawk 7" | 41 + 1 stance | 13 | 16 | arm study (beam model only) |
| Fastback 7" | 39 + 1 stance | 12 | 16 | arm study (beam model only) |
| Comet 7" | 29 + 1 stance | 12 | 18 | arm study (beam model only) |
| Eagle 7" | 29 + 1 stance | 13 | 18 | arm study (beam model only) |
| Valkyrie 7" | 29 + 1 stance | 13 | 18 | arm study (beam model only) |
| Stinger 5" | 56 | 14 | 26 | beam model + FEA (`stinger analyse`) |
| Hornet 5" | 56 | 13 | 17 | engine beam model + FEA |
| Dart 5" | 59 | 14 | 20 | beam model + FEA |
| Raptor 7" | 85 | 18 | 30 | beam model + FEA |
| Orb 7" | 80 | 13 | 25 | beam model + FEA + momentum-theory aero |
| Tiger Beetle 7" | 48 | 16 | 24 | none (a reconstruction; fidelity to the scans is checked instead) |
| Tigerbee 5" | 59 | 19 | 26 | beam model + FEA |
| Tiger Beetle V2 6" HD | 59 | 18 | 26 | beam model + FEA |
| Tigerbee 7" LR | 59 | 18 | 26 | beam model + FEA |
| Swan 3.5" | 29 | 3 | 13 | equal-strength truss study |
| Coral 5" | 34 | 4 | 32 | layout, arm-section and print-layer studies |
| Apex 5" | 35 | 9 | 50 | wheelbase and arm studies |
| Longbow 7.5" | 46 | 10 | 62 | plane-frame FE + shear-flexible beam |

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
    K -->|8 mm arms, bull-bar| BADGER[Badger 7-inch]
    K -->|tall legs, roll cage| GRIFFIN[Griffin 7-inch]
    K -->|faceted, gills| VULCAN[Vulcan 7-inch]
    G -->|turn heads| M{Which face?}
    M -->|GT fastback and wing| FASTBACK[Fastback 7-inch]
    M -->|teardrop speedster| COMET[Comet 7-inch]
    M -->|stealth chine| EAGLE[Eagle 7-inch]
    M -->|gull wings| VALKYRIE[Valkyrie 7-inch]
    G -->|long range| H{Open, clad or armored?}
    H -->|open| I{Arms?}
    I -->|box beams, 7.5-inch props| LONGBOW[Longbow 7.5-inch]
    I -->|8 mm plate, GPS mast| LR[Tigerbee 7-inch LR]
    H -->|clad| J{Which skin?}
    J -->|smooth pebble| DROPLET[Droplet 7-inch]
    J -->|faceted, on legs| STINGRAY[Stingray 7-inch]
    J -->|camera drone, light bar| SWIFT[Swift 7-inch]
    H -->|armored| L{Which hull?}
    L -->|wide-X twin hull| MIRAGE[Mirage 7-inch]
    L -->|aerospace orbiter| BLIZZARD[Blizzard 7-inch]
```

## What each line costs you

Every line buys something with something. Better to know before the carbon order.

### Shell Line: the beautiful one

- **You get:** a quad that looks like a product. One parting line, the carbon edge hidden all round, no supports needed for any part, and on Pearl not one screw in sight.
- **You pay:** weight (Pebble's README puts the clad frame at up to about 181 g against 110 to 130 g for a typical open 5"), heat (the VTX lives inside a closed shell and there is no thermal model: do not run full power on the ground), and patience (Swift's full check takes about 40 minutes).

### Armor Line: the tough one

- **You get:** 6 to 8 mm carbon arms, clamped in a sandwich you can unbolt on seven of the ten; TPU rings round every motor and four TPU legs under it, the belly 12.2 to 23.5 mm off the ground; GPS on six of them (Griffin, Badger, Mirage, Vulcan, Blizzard, Hawk); and ten faces to choose from, from an olive expedition hull with a roll cage to a crimson GT fastback with a wing.
- **You pay:** weight (184.4 to 248.7 g of carbon, plus up to 239.2 g of printed armor if printed solid); an open question about vibration (the beam model puts the arms' first natural frequency at 137 to 206 Hz, low enough to meet a 7" motor's cruise rpm, and no FEA has been run: see [The Armor Line](concepts/the-armor-line.md#why-they-are-built-to-take-hits)); large bridge budgets inside the shells; the same unmodelled VTX heat as the Shell Line; and no shared engine, so a fix has to be carried to ten copies of one template.

### Stinger Line: the practical one

- **You get:** open, serviceable frames; arms that slide out without taking the stack apart (Stinger, Hornet, Dart); TPU accessories that clip onto standoffs and come off on an assembled quad; one engine, so a fix lands in every frame built on it at once.
- **You pay:** more printed bits to manage (Stinger's kit is 12 kinds of TPU part, about 61 g). The 7" members are heavy on purpose: Raptor's 316.5 g of carbon buys 8 mm arms whose first natural frequency (310 Hz by FEA) sits above cruise RPM.

### Tiger Line: the familiar face

- **You get:** the look of a well-known frame, a five-variant side-panel family (vented, honeycomb, armor, carbon composite, LED), and on the three new designs, arms sized by calculation on a full-length sandwich floor.
- **You pay:** the reconstruction is only as good as the pen: plate thickness, the gap between the camera plate and the top deck, and the large holes are stated assumptions you should check against the frame in your hands. Its DXF files also contain splines (most shops accept them; some want arcs).

### Specials: the experiments

- **You get:** ideas you will not find in a kit. A box-beam arm 3.2 times stiffer than a solid 8 mm plate (Longbow), the smallest safe 5" wheelbase (Apex), and two frames with no carbon at all: Swan, and Coral, whose T-beam arm is about 16 times stiffer upward than a flat 5 mm printed plank of the same outline (191.8 against 11.8 N/mm).
- **You pay:** each is its own package with its own conventions, and each is a one-off: there is no engine to share fixes with. The printed frames carry printed plastic's weak spot, its layers: Coral's study names its foot, at 97 N sideways, as the first thing to give.

## Still undecided?

- Check the gear you already own against [Electronics fit](guides/electronics-fit.md).
- Read the frame READMEs: each one has a "what was not checked" section. That is the most useful paragraph in the repo.
- Pick the one whose hero render makes you grin. It is a hobby.
