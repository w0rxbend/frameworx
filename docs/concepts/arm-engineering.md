# Arm engineering

Arms break first, so frameworx sizes them on purpose: tapered plates that follow the bending moment, a thick arm in a bolted sandwich for the armored seven-inches, a truss or a T-beam for a printed arm, a box beam for a long one, and a look at how each one rings, including the frames where the answer is bad. The numbers below come straight from each frame's `exports/analysis/` files.

## The one idea: put material where the moment is

An arm is a cantilever. A load at the motor (thrust, a hard landing, a gate) makes a bending moment that is largest where the arm leaves the body and falls to zero at the motor. A parallel arm wastes carbon near the tip; a **fully stressed taper** narrows with the moment, so every section works equally hard.

The Shell Line writes it as one line in `params.py`:

```python
def arm_width(u: float) -> float:
    """Fully stressed taper: width follows the bending moment F (U_MOTOR - u) down to W_MIN."""
    if u <= U_CLAMP:
        return W_CLAMP
    return max(W_MIN, W_CLAMP * (U_MOTOR - u) / (U_MOTOR - U_CLAMP))
```

What it buys, in each frame's own study (Euler-Bernoulli beam, woven carbon, E = 60 GPa, allowable 600 MPa):

| Frame | Arm | Mass | Upward load to allowable | Side load to allowable | Compared with |
|---|---|---:|---:|---:|---|
| Pebble 5" | taper 20 to 12 mm, 5 mm | 8.3 g | 637 N | 1531 N | full 20 mm: 12.2 g, 637 N, 2548 N |
| Pearl 5" | taper 20 to 12 mm, 5 mm | 8.5 g | 621 N | 1493 N | full 20 mm: 12.5 g, 621 N, 2484 N |
| Droplet, Stingray, Swift 7" | taper 24 to 14 mm, 5 mm | 13.1 g | 571 N | 1602 N | full 24 mm: 19.5 g, 571 N, 2743 N |
| Apex 5" | taper 20 to 12 mm, 6 mm | 7.5 g | 1220 N | 2445 N | full 20 mm: 11.0 g, 1220 N, 4068 N; parallel 14 mm: 7.7 g, 854 N, 1993 N |

Read the Apex row slowly: at the mass of a parallel 14 mm arm, the taper carries **43 % more vertical** and **23 % more side** load, and matches a full 20 mm arm vertically while weighing 32 % less.

> [!NOTE]
> The taper is weaker sideways than the full-width arm it replaces (Apex: 2445 N against 4068 N), and it breaks somewhere else: where the taper ends (u = 72 mm on Apex) instead of at the body. Every README says so. It is a trade, not a free lunch.

## Thickness beats width

Bending stiffness grows with the cube of thickness and only linearly with width. Dart's study made that the headline: at the same mass, a 6 mm arm is about one and a half times stronger vertically and more than twice as stiff as a 5 mm one. Its beam-model comparison against Stinger's arm as it was then (5 mm, 13 to 11 mm, outer bolt at 30 mm), free length only:

| Variant | Mass | Load to failure, vertical / side | Stiffness | Frequency |
|---|---|---|---|---|
| 5 mm, longer sandwich "legs" only | -16 % | +9 % / +6 % | +39 % | +18 % |
| 6 mm, 12 to 10 mm | -4 % | +49 % / +15 % | +127 % | +51 % |
| 6 mm, 14 to 9.5 mm | +2 % | +74 % / +56 % | +149 % | +58 % |
| 6 mm, 16 to 9 mm | +14 % | +99 % / +104 % | +181 % | +68 % |

Three lessons Dart's README draws: thickness gives more than width; a taper gives more than a straight plank; and longer sandwich "legs" are nearly free (moving the outer arm bolt from 30 to 36 mm shortened the free length from 55.9 to 49.1 mm and cut every stress by a tenth).

## Thick arms: the Armor Line

All ten Armor frames use one arm: 8 mm thick, 26 mm wide as far as its outer bolt at 83 mm, then narrowing to 15 mm at the motor pad, 36.1 g, fibres along its length. It is not a taper drawn round a formula and then clamped. It is part of a bolted sandwich, and the sums treat it that way ([`analysis.py`](../../frames/griffin/src/griffin/analysis.py)):

- **From the core to the outer bolt** the arm, the floor and the clamp plate bend as one bolted section.
- **From the outer bolt to the motor** the arm bends alone.
- **At the core** sits a spring, for everything a beam does not say about the middle of the frame: plates that flex between four arms, layers that slip on each other. Its stiffness is fitted to a 3D study of each frame's own plates and arm angles, with bonded and with slipping layers, and with the arms in phase and against each other.

From Griffin's `exports/analysis/`, with 76.0 g on the pad and 12.9 g along the arm, the most the checks allow:

| Arms | Layers | Root spring | Stiffness up | Flex in the root | First mode |
|---|---|---:|---:|---:|---:|
| in phase | slip | 2820 N m/rad | 150.8 N/mm | 59 % | 199 Hz |
| in phase | bonded | 4550 N m/rad | 194.4 N/mm | 47 % | 225 Hz |
| **opposed** | **slip** | **2470 N m/rad** | **139.2 N/mm** | **62 %** | **191 Hz** |
| opposed | bonded | 3905 N m/rad | 180.3 N/mm | 51 % | 217 Hz |
| *a rigid root, for comparison* | | | *367 N/mm* | *0 %* | *305 Hz* |

The last row is the lesson. The same arm on a rigid root promises 305 Hz, and about half of that promise is not there. Version 1.2 of the line was sized by exactly such a sum: it promised more than 250 Hz, and the 3D study finds 131 Hz in Griffin v1.2 once its layers slip. That figure is withdrawn. v2.0's gate is the lowest of the four rows, at least 175 Hz and at least 10 % clear of the hover band.

**The joint gives way long before the arm.** The bare arm would take 1993 N up at the motor. The joint takes 612 N, by a hand calculation with bolts free to tilt and an assumed bearing strength of 300 MPa: the plates break first, where the stack bolts' holes narrow them, and the outer bolt starts to give at 270 N. Sideways the joint takes 2082 N. Quoting the arm's own 1993 N as the strength of the frame would be wrong by a factor of three.

[The Armor Line](the-armor-line.md#how-strong-and-how-stiff) has the figures of all ten frames and what is not proven about them.

## The Shell Line's open defect

The Shell Line's arms are 5 mm plates under printed sleeves, and they have to swing more than their studies used to count. The arm tables load an arm with a bare motor and prop. With the cup, the foot, the screws and the sleeves that really ride out there, the same beam model says:

| Frame | Bare motor and prop | With all it carries | Target |
|---|---:|---:|---:|
| Pebble 5" | 188 Hz | **159 Hz** | 250 Hz: missed |
| Pearl 5" | 181 Hz | **153 Hz** | 250 Hz: missed |
| Droplet 7" | 108 Hz | **90 Hz** | 250 Hz: missed |
| Stingray 7" | 108 Hz | **88 Hz** | 250 Hz: missed |
| Swift 7" | 108 Hz | **87 Hz** | 250 Hz: missed |

On the two five-inches that lies inside the band estimated for a hover (152 to 225 Hz). On the three seven-inches it lies just below the band the props are expected to turn in (110 to 190 Hz). And the root of this model is rigid, so the real figures are likely to be lower still, as they were on the Armor Line.

Nobody has fixed this yet. Each frame's `check` prints it as `OPEN`, apart from the checks that pass, and fails if the arm gets any worse. Do not order Shell Line carbon for a build you count on before you have read that section of the frame's README. A fix means a thicker or shorter arm, or a root that holds it better, and with that a new skin.

## Beam model, then finite elements

The Stinger engine runs both, from `<cli> analyse`:

| | Beam model (`structure.py`) | FEA (`fea.py`) |
|---|---|---|
| Geometry | a rectangle of thickness t and width w(x) | the real 3D arm |
| Material | woven carbon, E = 60 GPa, 600 MPa | orthotropic woven 0/90: E1 60 GPa, E3 8 GPa, G12 4.5 GPa, G13 3.5 GPa |
| Boundary | cantilever from the sandwich edge | the clamped part held on both faces; load into the walls of the four motor screw holes |
| Mesh | none | quadratic tetrahedra (gmsh), about 5,000 to 9,500 nodes per arm |
| Gives | peak stress, tip stiffness, first frequency with the motor, energy to the allowable | stiffness, stress at the allowable, the first four natural frequencies, stress plots |
| Trust | comparing shapes | comparing shapes, and absolute stiffness and frequency |

Two caveats the code states in its own docstrings:

- **Peak stress at the clamp edge is a singularity** of the idealised rigid clamp. The FEA therefore reports the stress level exceeded by only 0.5 % of the arm's free volume, and the comparison between two arms on the same mesh carries the weight.
- **The beam model overestimates frequency by about 15 %**, because it cannot see the clamp's compliance. Take absolute frequencies from the FEA.

### FEA results across the engine frames

From each frame's `exports/analysis/analysis.json`:

| Frame | Arm thickness | Free length | Arm mass | Vertical load | Side load | Stiffness vert. / side | First frequency |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stinger 5" | 5 mm | 45.1 mm | 16.0 g | 916 N | 2489 N | 247 / 1420 N/mm | 357 Hz |
| Hornet 5" | 5 mm | 45.1 mm | 16.6 g | 936 N | 2431 N | 243 / 1374 N/mm | 349 Hz |
| Dart 5" | 6 mm | 49.1 mm | 17.6 g | 1056 N | 2806 N | 305 / 1182 N/mm | 396 Hz |
| Tigerbee 5" | 6 mm | 45.1 mm | 18.9 g | 1195 N | 3130 N | 412 / 1711 N/mm | 457 Hz |
| Tiger Beetle V2 6" HD | 6 mm | 58.1 mm | 23.7 g | 1091 N | 3409 N | 232 / 1252 N/mm | 317 Hz |
| Raptor 7" | 10 mm | 67.0 mm | 30.9 g | 2166 N | 3410 N | 532 / 845 N/mm | 391 Hz |
| Orb 7" | 8 mm | 68.4 mm | 37.4 g | 1686 N | 4108 N | 333 / 1120 N/mm | 331 Hz |
| Tigerbee 7" LR | 8 mm | 65.9 mm | 37.3 g | 1676 N | 4035 N | 368 / 1216 N/mm | 365 Hz |

![Dart's arm under side load at the allowable: both edges evenly loaded](../../frames/dart/exports/analysis/stress_side.png)

Stinger's arm was redrawn after Dart's results: its outer bolt moved from 30 to 40 mm along the arm, and it went from 597 to 916 N up and from 251 to 357 Hz.

The FEA found something the beam model missed on Dart: under a side hit the weak spot was not the root but the 9 mm neck before the motor (0.25 MPa per newton against 0.19 at the root by the beam estimate). The neck went to 10.5 mm, and the most loaded zone moved into the middle of the free length, which is what the picture above shows: material working along its whole length.

## Frequency: the Raptor story

Static strength is rarely what sizes a 7" arm. A 2807 with a 7" prop on 6S gives perhaps 15 N at full throttle (Orb's README assumes 1.5 kg); the arms above take well over 1000 N. What matters is **stiffness against the motor's own vibration.**

Raptor's first arm was "like Dart, only longer": 6 mm, 24 to 14 mm. FEA gave its first natural frequency with a 62 g motor and prop on the end as **203 Hz**, which is 12,200 rpm: mid-throttle on a 7" motor, exactly where a camera carrier cruises. The arm would have resonated precisely where it most needed to be calm.

| Variant (beam model, free length) | Mass | Load, vertical / side | Vertical stiffness | Frequency |
|---|---:|---|---:|---:|
| 6 mm, bolt at 56, 24 to 14 (first try) | 9.6 g | 1100 / 4224 N | 140 N/mm | 238 Hz |
| 6 mm, bolt at 62, 24 to 14 | 8.6 g | 1191 / 4478 N | 178 N/mm | 269 Hz |
| 8 mm, bolt at 56, 20 to 12 | 10.8 g | 1630 / 3980 N | 278 N/mm | 335 Hz |
| **8 mm, bolt at 62, 20 to 12 (chosen)** | **9.6 g** | **1765 / 4243 N** | **354 N/mm** | **379 Hz** |
| 8 mm, bolt at 62, 24 to 14 | 11.4 g | 2118 / 5970 N | 422 N/mm | 413 Hz |

The chosen arm weighed the same in its free length as the first try, took the same side load, 60 % more vertical load, and was 2.5 times stiffer; FEA put its first frequency at **310 Hz, about 18,600 rpm**. The price was a thicker sheet and 4 g per arm (36.5 against 32.4 g), since the root and the motor pad got thicker too. Orb reused the same section, and Tigerbee LR went the same way.

**Then the root was counted too.** All of these figures hold the arm in a rigid vice. A 3D study of a quarter of Raptor, with the plates between its arms free to bend and twist, put the lowest mode of those 8 mm arms at **96 Hz**, not 310: under the 137 to 161 Hz at which its props turn in a hover. So Raptor was drawn again, with the grams moved from the nose, the tail and the braces to the roots:

| Same study, 5 mm mesh, layers slipping | 8 mm arms, two skins | 10 mm arms, core and clamp plate |
|---|---:|---:|
| Carbon | 318.3 g | **269.1 g** |
| Lowest arm mode | 96.1 Hz | **179.7 Hz** |
| Stiffness at the motor, up | 36.0 N/mm | **123.5 N/mm** |
| Stiffness at the motor, sideways | **883 N/mm** | 257 N/mm |
| Load at the motor, up, until the joint gives (by hand) | 230 N | **408 N** |

Sideways it got softer, because the braces are gone, and the bay under the computer now rings at 110 Hz instead of 197. [Raptor's README](../../frames/raptor/README.md#4-calculation-the-arms-and-what-holds-them) has the method, the variants and what is still open.

> [!IMPORTANT]
> **These frequencies are of one arm with its root clamped rigidly.** The Armor Line's 3D study shows how much a bolted root can take away, there more than a third. On Raptor's former frame it took more than two thirds. The other engine frames have the same kind of sandwich, Orb and Tigerbee LR even the same arm section, and nobody has computed theirs: expect their real modes well below this table. Tap-test the first arm in the finished frame, and set the RPM filter up before anything else.

## Printed arms: Swan's truss

PA-CF is about 14 times softer than carbon (E = 4.2 GPa, strength 60 MPa along the print lines), so a 5 mm plank copied from a carbon frame bends like a ruler. Swan's arm is a truss of two chords with diagonals, tall at the body (13 mm) and low at the motor cup (7 mm), with each chord exactly as wide as the same 220 N vertical hit needs at that section. The chord-width formula from the README: c = 3 F (L - u) / (sigma h²), never below 2.4 mm (six 0.4 mm nozzle lines).

| Arm (tub wall to motor cup) | Mass | k up | k side | F up | F side | First frequency |
|---|---:|---:|---:|---:|---:|---:|
| flat 5 mm plank (carbon-frame copy) | 4.4 g | 15 N/mm | 226 N/mm | 100 N | 438 N | 107 Hz |
| flat 8 mm plank | 7.1 g | 63 N/mm | 362 N/mm | 255 N | 701 N | 215 Hz |
| solid, 13 to 7 mm tall | 9.2 g | 140 N/mm | 472 N/mm | 407 N | 866 N | 318 Hz |
| truss, 2.4 mm chords | 5.5 g | 43 N/mm | 306 N/mm | 121 N | 558 N | 179 Hz |
| solid, narrowed to Swan's mass | 6.2 g | 95 N/mm | 146 N/mm | 275 N | 396 N | 264 Hz |
| **fully stressed truss (Swan)** | **6.2 g** | **65 N/mm** | **384 N/mm** | **220 N** | **767 N** | **219 Hz** |

A landing leg and its clamp add 3.7 g under each motor, which takes Swan's first mode from 219 to 208 Hz.

At equal mass the solid arm is stronger vertically (+45 % stiffness, +25 % load); the truss gives 2.6 times the side stiffness and 1.9 times the side load. Swan picks the truss because hits on gate posts and branches come from the side. The README calls this a compromise, and it is. Note the trap row: thin 2.4 mm chords everywhere (Swan's own first version) were no better than a solid arm.

## Printed arms: Coral's T-beam

Coral takes Swan's lesson to 5": a printed arm must be tall, not wide. Its arm is a T-beam: a flange at the top (in the flat face the motors and battery sit on), a vertical web with droplet-shaped windows, and an arched bead of a chord along the bottom, ending in a shin with a replaceable foot, splayed 10 degrees outward. From `exports/analysis/studies.txt` (keel wall to motor pad, E = 4.2 GPa, 60 MPa, a 40 g tip mass):

| Arm | Mass | k up | k side | F up | F side | First frequency |
|---|---:|---:|---:|---:|---:|---:|
| flat plank 5 mm, same outline (a typical printed X) | 11.9 g | 11.8 N/mm | 579.8 N/mm | 160 N | 1141 N | 84 Hz |
| flat plank 7.9 mm, Coral's vertical strength | 19.8 g | 47.4 N/mm | 954.8 N/mm | 403 N | 1933 N | 164 Hz |
| Swan-style plan truss 15 to 8 mm, same strength | 13.7 g | 62.4 N/mm | 1048.9 N/mm | 403 N | 1952 N | 191 Hz |
| Coral, web without windows | 10.3 g | 204.3 N/mm | 315.5 N/mm | 430 N | 640 N | 349 Hz |
| **Coral as built: flange, web with windows, chord** | **8.6 g** | **188.5 N/mm** | **297.2 N/mm** | **403 N** | **604 N** | **337 Hz** |

Against the 5 mm plank, the T-beam is lighter, 16 times stiffer upward and 2.5 times stronger upward. It pays sideways (604 against 1219 N): the opposite trade to Swan's, whose truss favours side hits.

A printed part has a second weakness, its layers. Coral prints upside down on its flat top, so every horizontal plane is a layer bond (assumed 25 MPa across the layers and 18 MPa in layer shear). The same study finds the web's layer shear reaching 18 MPa at 545 N on the motor, and the weakest point is meant to be the **replaceable foot: its neck breaks at 71 N sideways**, 50 N at 45 degrees. The shin behind it holds 154 N across its layers. Landing straight up on one foot, the neck breaks at 213 N, before the arm reaches its 60 MPa at 288 N. A broken foot is a small print; a broken arm would be the whole frame.

## Long arms: Longbow's box beam

Longbow's arm is a box: two 2 mm carbon skins 14 mm apart with two 2 mm webs between them, tenoned into slots and glued. Stiffness grows with the square of the distance between the flanges, so two thin skins far apart behave like one thick plate for less mass. The webs stop the skins sliding over each other; without them it is not a beam, just two plates.

From `exports/analysis/arm_study.txt` (plane-frame FE for the spacer-only variants, a shear-flexible beam for the boxes):

| Arm | Carbon | Stiffness | Ultimate load | First frequency |
|---|---:|---:|---:|---:|
| solid 6 mm | 24.9 g | 47 N/mm | 840 N | 132 Hz |
| solid 8 mm | 33.2 g | 111 N/mm | 1493 N | 201 Hz |
| two skins, 12 mm apart, spacers only (pinned) | 13.6 g | 2 N/mm | 98 N | 30 Hz |
| two skins, 12 mm apart, spacers only (rigid) | 13.6 g | 75 N/mm | 329 N | 173 Hz |
| box 12 mm + 2 mm webs | 21.3 g | 303 N/mm | 1149 N | 338 Hz |
| **box 14 mm + 2 mm webs (Longbow)** | **22.7 g** | **379 N/mm** | **1149 N** | **377 Hz** |

Against a solid 8 mm arm: 32 % lighter, 3.4 times stiffer, 1.9 times the frequency, and 23 % less ultimate load (1149 against 1493 N, limited by the motor pad beyond the webs, a plain two-skin cantilever). 1149 N is still 60 to 80 times a 7" motor's thrust of 14 to 18 N. Assumptions: E = 60 GPa, G = 4.5 GPa, 600 MPa woven 0/90, and glue in the tenons that does not fail before the carbon. Untested.

## What every number assumes

> [!WARNING]
> - **Cut the arms along the fibres.** 600 MPa is a conservative allowable for woven 0/90 carbon along a fibre direction. An arm cut at 45 degrees to the weave is several times weaker than any number on this page. Tell your CNC shop.
> - **Relative numbers are reliable; absolute numbers are not.** A real plate can be anywhere from 450 to 850 MPa depending on fibre, resin and layup (Dart README). Nothing here has been broken on a bench.
> - **Statics, not crashes.** A crash is an energy event with dynamics, delamination and fatigue that none of these models include. The engine's beam model reports energy to the allowable precisely because energy is what a crash spends.
> - **One arm, rigidly clamped,** everywhere but on the Armor Line and Raptor. Plates, bolted joints and braces are not in the model; braces make the real side numbers conservative, and a softer real clamp makes real frequencies lower. Where a 3D study put a number on it, on the Armor Line and on Raptor, that was no small correction.

Next: [Checks and analysis](checks-and-analysis.md) covers every other check a frame has to pass.
