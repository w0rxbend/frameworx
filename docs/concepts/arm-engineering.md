# Arm engineering

Arms break first, so frameworx sizes them on purpose: tapered plates that follow the bending moment, thick clamped plates for the armored seven-inches, a truss or a T-beam for a printed arm, a box beam for a long one, and a frequency check so nothing resonates at cruise. The numbers below come straight from each frame's `exports/analysis/` files.

## The one idea: put material where the moment is

An arm is a cantilever. A load at the motor (thrust, a hard landing, a gate) makes a bending moment that is largest where the arm leaves the body and falls to zero at the motor. A parallel arm wastes carbon near the tip; a **fully stressed taper** narrows with the moment, so every section works equally hard.

The Shell Line and Armor Line frames write it as one line in `params.py`:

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
| Griffin 7" | taper 25 to 15 mm, 7 mm | 19.4 g | 1166 N | 2504 N | full 25 mm: 28.5 g, 1166 N, 4166 N; parallel 14 mm: 16.0 g, 653 N, 1306 N |

Read the Apex row slowly: at the mass of a parallel 14 mm arm, the taper carries **43 % more vertical** and **23 % more side** load, and matches a full 20 mm arm vertically while weighing 32 % less.

> [!NOTE]
> The taper is weaker sideways than the full-width arm it replaces (Apex: 2445 N against 4068 N), and it breaks somewhere else: where the taper ends (u = 72 mm on Apex) instead of at the body. Every README says so. It is a trade, not a free lunch.

## Thickness beats width

Bending stiffness grows with the cube of thickness and only linearly with width. Dart's study made that the headline: at the same mass, a 6 mm arm is about one and a half times stronger vertically and more than twice as stiff as a 5 mm one. Its beam-model comparison against Stinger's arm (5 mm, 15 to 11 mm), free length only:

| Variant | Mass | Load to failure, vertical / side | Stiffness | Frequency |
|---|---|---|---|---|
| 5 mm, longer sandwich "legs" only | -16 % | +9 % / +6 % | +39 % | +18 % |
| 6 mm, 12 to 10 mm | -4 % | +49 % / +15 % | +127 % | +51 % |
| 6 mm, 14 to 9.5 mm | +2 % | +74 % / +56 % | +149 % | +58 % |
| 6 mm, 16 to 9 mm | +14 % | +99 % / +104 % | +181 % | +68 % |

Three lessons Dart's README draws: thickness gives more than width; a taper gives more than a straight plank; and longer sandwich "legs" are nearly free (moving the outer arm bolt from 30 to 36 mm shortened the free length from 55.9 to 49.1 mm and cut every stress by a tenth).

## Thick arms: the Armor Line

The Armor Line takes "thickness beats width" as far as it goes in this repo: 6, 6.5, 7 and 8 mm arms on the Shell Line's taper, clamped between a bottom and a clamp plate on seven frames and cut into the main plate on three. Every frame's `exports/analysis/studies.txt` compares three uniform widths, the taper at 5 mm and the taper at its own thickness, all from the clamp exit to the motor (Euler-Bernoulli, E = 60 GPa, 600 MPa, a 62 g motor and prop on the tip):

| Frame | Arm | Mass | F up / side | k up | First frequency | Same taper at 5 mm |
|---|---|---:|---:|---:|---:|---|
| Badger 7" | 8 mm, 22 to 14 mm | 20.1 g | 1341 / 2347 N | 112.4 N/mm | 206 Hz | 12.6 g, 524 N, 103 Hz |
| Griffin 7" | 7 mm, 25 to 15 mm | 19.4 g | 1166 / 2504 N | 84.1 N/mm | 179 Hz | 13.8 g, 595 N, 109 Hz |
| Vulcan 7" | 7 mm, 26 to 15 mm | 19.7 g | 1213 / 2602 N | 86.6 N/mm | 181 Hz | 14.1 g, 619 N, 111 Hz |
| Mirage 7" | 6.5 mm, 26 to 15 mm | 18.8 g | 1020 / 2356 N | 64.3 N/mm | 157 Hz | 14.5 g, 604 N, 106 Hz |
| Eagle 7" | 6.5 mm, 26 to 15 mm | 18.6 g | 1032 / 2384 N | 66.6 N/mm | 159 Hz | 14.3 g, 611 N, 108 Hz |
| Blizzard 7" | 6 mm, 25 to 15 mm | 16.1 g | 882 / 2210 N | 57.8 N/mm | 149 Hz | 13.4 g, 613 N, 114 Hz |
| Fastback 7" | 6 mm, 25 to 15 mm | 16.4 g | 870 / 2179 N | 55.5 N/mm | 146 Hz | 13.6 g, 604 N, 112 Hz |
| Hawk 7" | 6 mm, 25 to 15 mm | 16.6 g | 859 / 2152 N | 53.4 N/mm | 143 Hz | 13.8 g, 597 N, 109 Hz |
| Valkyrie 7" | 6 mm, 26 to 14.5 mm | 17.0 g | 871 / 2110 N | 50.5 N/mm | 139 Hz | 14.2 g, 605 N, 106 Hz |
| Comet 7" | 6 mm, 25 to 14 mm | 16.4 g | 838 / 1958 N | 48.6 N/mm | 137 Hz | 13.7 g, 582 N, 104 Hz |

Badger's 8 mm arm carries 2.6 times the upward load of the same outline at 5 mm, for 60 % more mass. That is the line's whole argument, and it holds for strength.

It holds less well for stiffness, because the Armor arms are long: the clamp grips them out to 48 mm from the centre (46 on the one-piece plates), and the free length to the motor is 102 to 108 mm, against 72.5 mm on Raptor. Stiffness falls with the cube of the free length. So even Badger's 8 mm arm reaches only 112 N/mm and a beam-model 206 Hz, where Raptor's 8 mm arm reaches 354 N/mm and 379 Hz in the same kind of model. The next section explains why that matters; [The Armor Line](the-armor-line.md#why-they-are-built-to-take-hits) gives the caveat in full.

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
| Stinger 5" | 5 mm | 55.9 mm | 14.6 g | 597 N | 1514 N | 119 / 580 N/mm | 251 Hz |
| Dart 5" | 6 mm | 49.1 mm | 17.6 g | 1056 N | 2806 N | 305 / 1182 N/mm | 396 Hz |
| Tigerbee 5" | 6 mm | 45.1 mm | 18.9 g | 1195 N | 3130 N | 412 / 1711 N/mm | 457 Hz |
| Tiger Beetle V2 6" HD | 6 mm | 58.1 mm | 23.7 g | 1091 N | 3409 N | 232 / 1252 N/mm | 317 Hz |
| Raptor 7" | 8 mm | 72.5 mm | 36.5 g | 1552 N | 3859 N | 292 / 1021 N/mm | 310 Hz |
| Orb 7" | 8 mm | 72.4 mm | 37.4 g | 1612 N | 4050 N | 286 / 982 N/mm | 307 Hz |
| Tigerbee 7" LR | 8 mm | 65.9 mm | 37.3 g | 1676 N | 4035 N | 368 / 1216 N/mm | 365 Hz |

![Dart's arm under side load at the allowable: both edges evenly loaded](../../frames/dart/exports/analysis/stress_side.png)

The FEA found something the beam model missed on Dart: under a side hit the weak spot was not the root but the 9 mm neck before the motor (0.25 MPa per newton against 0.19 at the root by the beam estimate). The neck went to 10.5 mm, and the most loaded zone moved into the middle of the free length, which is what the picture above shows: material working along its whole length.

## Frequency: the Raptor story

Static strength is rarely what sizes a 7" arm. Thrust on a 2807 at 6S is around 20 N (Raptor README); the arms above take well over 1000 N. What matters is **stiffness against the motor's own vibration.**

Raptor's first arm was "like Dart, only longer": 6 mm, 24 to 14 mm. FEA gave its first natural frequency with a 62 g motor and prop on the end as **203 Hz**, which is 12,200 rpm: mid-throttle on a 7" motor, exactly where a camera carrier cruises. The arm would have resonated precisely where it most needed to be calm.

| Variant (beam model, free length) | Mass | Load, vertical / side | Vertical stiffness | Frequency |
|---|---:|---|---:|---:|
| 6 mm, bolt at 56, 24 to 14 (first try) | 9.6 g | 1100 / 4224 N | 140 N/mm | 238 Hz |
| 6 mm, bolt at 62, 24 to 14 | 8.6 g | 1191 / 4478 N | 178 N/mm | 269 Hz |
| 8 mm, bolt at 56, 20 to 12 | 10.8 g | 1630 / 3980 N | 278 N/mm | 335 Hz |
| **8 mm, bolt at 62, 20 to 12 (chosen)** | **9.6 g** | **1765 / 4243 N** | **354 N/mm** | **379 Hz** |
| 8 mm, bolt at 62, 24 to 14 | 11.4 g | 2118 / 5970 N | 422 N/mm | 413 Hz |

The chosen arm weighs the same in its free length as the first try, takes the same side load, 60 % more vertical load, and is 2.5 times stiffer; FEA puts its first frequency at **310 Hz, about 18,600 rpm**. The price is a thicker sheet and 4 g per arm (36.5 against 32.4 g), since the root and the motor pad got thicker too. Orb reused the same section, and Tigerbee LR went the same way.

> [!IMPORTANT]
> **The Armor Line has not had this treatment yet.** Its beam-model first frequencies are 137 to 206 Hz (table above), at or below the 238 Hz beam-model figure of the Raptor arm that was rejected, and no FEA has been run on them. The model is the bare carbon arm: the printed fairing and motor pod are not in it. Until an FEA or a bench test says otherwise, plan on filter tuning, and expect the stiffest frames (Badger, Vulcan, Griffin) to behave best.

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

At equal mass the solid arm is stronger vertically (+45 % stiffness, +25 % load); the truss gives 2.6 times the side stiffness and 1.9 times the side load. Swan picks the truss because hits on gate posts and branches come from the side. The README calls this a compromise, and it is. Note the trap row: thin 2.4 mm chords everywhere (Swan's own first version) were no better than a solid arm.

## Printed arms: Coral's T-beam

Coral takes Swan's lesson to 5": a printed arm must be tall, not wide. Its arm is a T-beam: a flange at the top (in the flat face the motors and battery sit on), a vertical web with droplet-shaped windows, and an arched bead of a chord along the bottom, ending in a shin and foot splayed 10 degrees outward. From `exports/analysis/studies.txt` (keel wall to motor pad, E = 4.2 GPa, 60 MPa, a 40 g tip mass):

| Arm | Mass | k up | k side | F up | F side | First frequency |
|---|---:|---:|---:|---:|---:|---:|
| flat plank 5 mm, same outline (a typical printed X) | 11.9 g | 11.8 N/mm | 579.8 N/mm | 160 N | 1141 N | 84 Hz |
| flat plank 7.9 mm, Coral's vertical strength | 18.8 g | 47.3 N/mm | 920.8 N/mm | 404 N | 1813 N | 164 Hz |
| Swan-style plan truss 15 to 8 mm, same strength | 13.6 g | 63.0 N/mm | 1025.0 N/mm | 404 N | 1812 N | 192 Hz |
| Coral, web without windows | 9.8 g | 204.7 N/mm | 304.0 N/mm | 429 N | 601 N | 350 Hz |
| **Coral as built: flange, web with windows, chord** | **8.4 g** | **191.8 N/mm** | **291.2 N/mm** | **404 N** | **601 N** | **340 Hz** |

Against the 5 mm plank, the T-beam is lighter, 16 times stiffer upward and 2.5 times stronger upward. It pays sideways (601 against 1141 N): the opposite trade to Swan's, whose truss favours side hits.

A printed part has a second weakness, its layers. Coral prints upside down on its flat top, so every horizontal plane is a layer bond (assumed 25 MPa across the layers and 18 MPa in layer shear). The same study finds the web's layer shear reaching 18 MPa at 545 N on the motor, and the weakest point it finds is not the arm at all but the **foot, pushed sideways: 97 N** (fore and aft, 130 N).

## Long arms: Longbow's box beam

Longbow's arm is a box: two 2 mm carbon skins 14 mm apart with two 2 mm webs between them, tenoned into slots and glued. Stiffness grows with the square of the distance between the flanges, so two thin skins far apart behave like one thick plate for less mass. The webs stop the skins sliding over each other; without them it is not a beam, just two plates.

From `exports/analysis/arm_study.txt` (plane-frame FE for the spacer-only variants, a shear-flexible beam for the boxes):

| Arm | Carbon | Stiffness | Ultimate load | First frequency |
|---|---:|---:|---:|---:|
| solid 6 mm | 24.9 g | 47 N/mm | 840 N | 132 Hz |
| solid 8 mm | 33.2 g | 111 N/mm | 1493 N | 201 Hz |
| two skins, 12 mm apart, spacers only (pinned) | 13.6 g | 2 N/mm | 98 N | 30 Hz |
| two skins, 12 mm apart, spacers only (rigid) | 13.6 g | 75 N/mm | 329 N | 173 Hz |
| box 12 mm + 2 mm webs | 21.5 g | 291 N/mm | 1100 N | 331 Hz |
| **box 14 mm + 2 mm webs (Longbow)** | **22.8 g** | **361 N/mm** | **1100 N** | **368 Hz** |

Against a solid 8 mm arm: 31 % lighter, 3.2 times stiffer, 1.8 times the frequency, and 26 % less ultimate load (1100 against 1493 N, limited by the motor pad beyond the webs, a plain two-skin cantilever). 1100 N is still 60 to 80 times a 7" motor's thrust of 14 to 18 N. Assumptions: E = 60 GPa, G = 4.5 GPa, 600 MPa woven 0/90, and glue in the tenons that does not fail before the carbon. Untested.

## What every number assumes

> [!WARNING]
> - **Cut the arms along the fibres.** 600 MPa is a conservative allowable for woven 0/90 carbon along a fibre direction. An arm cut at 45 degrees to the weave is several times weaker than any number on this page. Tell your CNC shop.
> - **Relative numbers are reliable; absolute numbers are not.** A real plate can be anywhere from 450 to 850 MPa depending on fibre, resin and layup (Dart README). Nothing here has been broken on a bench.
> - **Statics, not crashes.** A crash is an energy event with dynamics, delamination and fatigue that none of these models include. The engine's beam model reports energy to the allowable precisely because energy is what a crash spends.
> - **One arm, rigidly clamped.** Plates, bolted joints and braces are not in the model; braces make the real side numbers conservative, and a softer real clamp makes real frequencies a little lower.

Next: [Checks and analysis](checks-and-analysis.md) covers every other check a frame has to pass.
