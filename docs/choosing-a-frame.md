# Choosing a frame

Seventeen frames is a lot of choice. This page narrows it to one: quick picks by mission, a full comparison table with numbers from each frame's manifest and README, a decision tree, and the honest trade-offs of each line.

## Quick picks

| If you want... | Start with | Why |
|---|---|---|
| Your first frameworx build | [Stinger 5"](../frames/stinger/README.md) | Open sandwich, common parts (SpeedyBee F405 stack, analog VTX, 19 mm camera), quick checks, the engine's home |
| A 5" freestyle frame that takes hits | [Dart 5"](../frames/dart/README.md) or [Tigerbee 5"](../frames/tigerbee/README.md) | 6 mm arms sized by beam model and FEA; Dart's arm takes 77 % more vertical and 85 % more side load than Stinger's |
| A 5" that looks like a product, not a kit | [Pebble 5"](../frames/pebble/README.md) or [Pearl 5"](../frames/pearl/README.md) | Carbon skeleton fully clad in a printed shell, one parting line |
| Agile freestyle with attitude | [Apex 5"](../frames/apex/README.md) | Smallest safe wheelbase (214 mm), tapered arms, a supercar body with no visible screws |
| The same as Stinger, but louder | [Hornet 5"](../frames/hornet/README.md) | Every Stinger hard point, new outlines, a two-colour TPU set |
| Digital HD video | [Tiger Beetle V2 6" HD](../frames/tiger-beetle-v2/README.md) | Tall rear bay for an air unit up to 36 x 36 x 15 mm, 20 mm HD camera mount, twin antennas |
| Long range, open frame | [Longbow 7.5"](../frames/longbow/README.md) or [Tigerbee 7" LR](../frames/tigerbee-lr/README.md) | Box-beam arms (Longbow) or 8 mm arms and a GPS mast (Tigerbee LR) |
| Long range, clad and sleek | [Droplet 7"](../frames/droplet/README.md), [Stingray 7"](../frames/stingray/README.md) or [Swift 7"](../frames/swift/README.md) | One carbon skeleton, three skins: smooth, faceted with legs, or camera-drone with a light bar |
| Carrying things | [Orb 7"](../frames/orb/README.md) | Round drum body, a nut-grid cargo plate in the one zone no prop blows on, 60 mm legs, a servo release |
| Computer vision | [Raptor 7"](../frames/raptor/README.md) | A bay for a Raspberry Pi or Radxa board and a servo turret that tilts a camera from +15 to -90 degrees |
| No carbon at all | [Swan 3.5"](../frames/swan/README.md) | Two PA-CF printed parts and three TPU parts; no CNC shop involved |
| To rebuild a Tiger Beetle you already own | [Tiger Beetle 7"](../frames/tiger-beetle/README.md) | Measured reconstruction from traced parts, with a 16-part printed kit |

> [!NOTE]
> "Tiger Beetle" is a commercial 7-inch frame made by a third party. The `tiger-beetle` design is a measured reconstruction traced from the owner's own parts. Tigerbee 5", Tigerbee 7" LR and Tiger Beetle V2 are new designs in its style. Not affiliated with or endorsed by the maker of the Tiger Beetle frame.

## All seventeen side by side

Carbon is the cut carbon only (standoffs and printed parts excluded), from `exports/manifest.json`. "Layout": a **true X** has all four motors on the diagonals; a **wide X** pushes the motors out sideways so the camera sees less prop.

| Frame | Line | Props | Motor diagonal, layout | Carbon | Video | Battery envelope (mm) |
|---|---|---|---|---:|---|---|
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
| [Apex 5"](../frames/apex/README.md) | Specials | 5.1" | 214 mm, true X | 135.2 g | **digital**, 30 x 30 in the tail | 35 x 70 x 35 (6S 1100-1300) |
| [Longbow 7.5"](../frames/longbow/README.md) | Specials | 7.5" | 320 mm, true X | 192.1 g | analog, 20 or 30.5 | 46 x 110 x 46 (6S LiPo or 6S Li-ion 21700) |
| [Pebble 5"](../frames/pebble/README.md) | Shell | 5.1" | 225 mm, true X | 88.6 g | **digital** "lite" class, 25 x 25 | 35 x 75 x 35 (6S 1100-1300) |
| [Pearl 5"](../frames/pearl/README.md) | Shell | 5.1" | 235 mm, true X | 99.8 g | analog, Rush Tank Max Solo | 35 x 75 x 35 (6S 1100-1300) |
| [Droplet 7"](../frames/droplet/README.md) | Shell | 7" | 290 mm, true X | 128.0 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 (6S2P 21700, or 6S 2200-3000) |
| [Stingray 7"](../frames/stingray/README.md) | Shell | 7" | 290 mm, true X | 128.1 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 |
| [Swift 7"](../frames/swift/README.md) | Shell | 7" | 290 mm, true X | 128.6 g | analog, Rush Tank Max Solo class | 45 x 80 x 45 |

The Shell Line's carbon number hides the other half of its weight: the printed skin. Upper bounds if printed solid, from the manifests: Pebble 88.4 g, Pearl 108.8 g, Droplet 134.9 g, Stingray 146.8 g, Swift 157.1 g. Real prints at 20 to 40 % infill come out lighter.

### How sure is each one?

Every frame passes its own checks; the counts tell you how much each one is asked to prove. Frame checks and printed-part counts are from the READMEs and manifests; tests are what `pytest --collect-only` finds (parametrised tests count once per case).

| Frame | Frame checks | Printed parts checked | Tests | Strength model |
|---|---:|---:|---:|---|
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
| Apex 5" | 35 | 9 | 50 | wheelbase and arm studies |
| Longbow 7.5" | 46 | 10 | 62 | plane-frame FE + shear-flexible beam |
| Pebble 5" | 22 | 9 | 8 | wheelbase and arm studies |
| Pearl 5" | 23 | 12 | 8 | wheelbase and arm studies |
| Droplet 7" | 27 | 13 | 9 | wheelbase and arm studies |
| Stingray 7" | 27 + 5 skin | 14 | 10 | wheelbase and arm studies |
| Swift 7" | 29 + 3 skin | 15 | 10 | wheelbase and arm studies |

What those columns mean is in [Checks and analysis](concepts/checks-and-analysis.md).

## The decision tree

```mermaid
flowchart TD
    A{Can you get carbon<br/>cut by a CNC shop?} -->|no| SWAN[Swan 3.5-inch<br/>fully printed]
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
    G -->|long range| H{Open or clad?}
    H -->|open| I{Arms?}
    I -->|box beams, 7.5-inch props| LONGBOW[Longbow 7.5-inch]
    I -->|8 mm plate, GPS mast| LR[Tigerbee 7-inch LR]
    H -->|clad| J{Which skin?}
    J -->|smooth pebble| DROPLET[Droplet 7-inch]
    J -->|faceted, on legs| STINGRAY[Stingray 7-inch]
    J -->|camera drone, light bar| SWIFT[Swift 7-inch]
```

## What each line costs you

Every line buys something with something. Better to know before the carbon order.

### Stinger Line: the practical one

- **You get:** open, serviceable frames; arms that slide out without taking the stack apart (Stinger, Hornet, Dart); TPU accessories that clip onto standoffs and come off on an assembled quad; one engine, so a fix lands in every frame built on it at once.
- **You pay:** more printed bits to manage (Stinger's kit is 12 kinds of TPU part, about 61 g). The 7" members are heavy on purpose: Raptor's 316.5 g of carbon buys 8 mm arms whose first natural frequency (310 Hz by FEA) sits above cruise RPM.

### Tiger Line: the familiar face

- **You get:** the look of a well-known frame, a five-variant side-panel family (vented, honeycomb, armor, carbon composite, LED), and on the three new designs, arms sized by calculation on a full-length sandwich floor.
- **You pay:** the reconstruction is only as good as the pen: plate thickness, the gap between the camera plate and the top deck, and the large holes are stated assumptions you should check against the frame in your hands. Its DXF files also contain splines (most shops accept them; some want arcs).

### Specials: the experiments

- **You get:** ideas you will not find in a kit. A box-beam arm 3.2 times stiffer than a solid 8 mm plate (Longbow), the smallest safe 5" wheelbase (Apex), a frame with no carbon at all (Swan).
- **You pay:** each is its own package with its own conventions, and each is a one-off: there is no engine to share fixes with.

### Shell Line: the beautiful one

- **You get:** a quad that looks like a product. One parting line, the carbon edge hidden all round, no supports needed for any part, and on Pearl not one screw in sight.
- **You pay:** weight (Pebble's README puts the clad frame at up to about 181 g against 110 to 130 g for a typical open 5"), heat (the VTX lives inside a closed shell and there is no thermal model: do not run full power on the ground), and patience (Swift's full check takes about 40 minutes).

## Still undecided?

- Check the gear you already own against [Electronics fit](guides/electronics-fit.md).
- Read the frame READMEs: each one has a "what was not checked" section. That is the most useful paragraph in the repo.
- Pick the one whose hero render makes you grin. It is a hobby.
