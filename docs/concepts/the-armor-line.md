# The Armor Line

Ten seven-inch frames built to be dropped, repaired on a tailgate and flown again. They share one body: four identical 8 mm carbon arms on an 8 mm core, two screws to an arm, a one-piece canopy, a tail pod and clip-on shrouds. Each frame brings its own motor layout, canopy and tail. This page covers the body, how it is held together, how strong and how stiff it is by the sums we have, how the ten differ, and how to make an eleventh.

```mermaid
flowchart LR
    SWIFT([Swift 7-inch<br/>Shell Line code]) -. grew into .-> G
    G{{Griffin holds the master<br/>arm, joint, shroud, boot, trays,<br/>gear, jobs, checks, export, render}}
    G -->|byte for byte| TX[true X<br/>Griffin, Badger, Vulcan, Blizzard]
    G -->|byte for byte| WX[wide X<br/>Mirage, Fastback]
    G -->|byte for byte| SX[stretched X<br/>Comet]
    G -->|byte for byte| DC[deadcat<br/>Hawk, Eagle, Valkyrie]
```

> [!IMPORTANT]
> This page describes **v2.0**, a new frame and not an update: no plate, arm or print of v1.x fits it. All ten pass their checks, and all of that is geometry and arithmetic. **No v2.0 frame has been cut, printed or flown.** Every frame's README has a section "What is not proven". Read it before you order carbon.

## The brief

The [Shell Line](the-shell-line.md) asks how little carbon a quad needs if a printed skin hides it. The Armor Line asks the opposite: how much abuse can a seven-inch frame take, and how fast can its owner put it right afterwards?

| | All ten |
|---|---|
| Props | 7" (177.8 mm); the frame stays 2.5 mm outside every disc; tips 28.8 to 38.6 mm apart |
| Motors | 2806.5 / 2807: slots for 16 x 16 and 19 x 19 M3, on M3 x 12 |
| Motor circle | every motor 153 mm from the centre, because every frame uses the same arm: 306 mm across on the X frames, 305.4 to 305.5 mm on the deadcats |
| Carbon | four 8 mm arms from one cut file, an 8 mm core, a 2 mm floor, a 4 mm clamp plate, a 2 mm deck: 260.8 to 263.6 g |
| Stack | 30.5 x 30.5 on real stack bolts (M3 x 35): ESC envelope 46 x 44.5 x 8.5, FC 42 x 40 x 8 |
| Video | a Rush Tank Max Solo class analog VTX (25 x 41 x 12) under the tail pod, one lollipop antenna; a 22 mm wide camera, 20 to 45 degrees |
| Battery | 6S LiPo on the deck: 45 mm wide, 75 to 103 mm long, up to 66 mm high at 75 mm long and 45 mm at 103 |
| Stance | four TPU boots, the lowest screw head 13.8 mm off the ground |
| Whole frame | 455.0 to 468.6 g with prints solid and every screw |

## One body

![Griffin exploded: the carbon and the prints lifted apart](../../frames/griffin/exports/renders/frame_exploded.png)

**A sandwich with loose arms.** The arms butt against an 8 mm core between the floor and the clamp plate. Four M3 x 35 bolts through the core carry the stack, and an arm swap leaves them alone. Each arm hangs on two bolts of its own: an M4 x 20 far out, 83 mm from the centre, into a nyloc nut on the carbon, and an M3 x 20 far in, into the hex post that also carries the deck. Undo those two and the arm slides out with its motor and its boot. The arm is symmetric, so it has no left, right, front or rear: one spare fits every corner of all ten frames.

**Nothing printed is in a structural grip.** Every screw head and nut that carries load bears on carbon. The prints only keep nuts from turning. Every thread has a lock: a nyloc nut, or a screw with a nylon patch.

**The skin hangs on four screws.** Two come up through the floor into the canopy's nose, two into the tail pod, all four into heat-set inserts. The pod holds the canopy's rear edge down. The shrouds, the boots, both trays and the front stop have no screws: their shape traps them in all six directions, and the check allows them 0.15 mm of play.

**The deck is a lid.** It drops through the canopy's roof with its TPU saddle glued on. Four screws and the stack is open, skin still on.

| Part | File name | What it is |
|---|---|---|
| **Canopy** | `canopy` | One print from the nose to the tail pod, with roots over all four arms. The camera hangs in it. Each frame has its own |
| **Tail pod** | `tail_pod` | One print behind the pack: XT60 facing up, the GPS on six frames, the receiver, both its antennas, the video antenna. Each frame has its own |
| **Shroud** | `shroud`, four | Clips over an arm's root, the wires and the motor plug. Its pocket keeps the outer nut from turning |
| **Boot** | `boot`, four | TPU round the motor pad: bumper, foot and vibration pad in one, hooked over the arm at toe and heel |
| **Stack tray** | `tray` | Between the clamp plate and the ESC: keeps four nuts and four posts from turning, and cradles the capacitor |
| **VTX tray** | `vtx_tray` | TPU, on the floor plate under the tail pod |
| **Saddle** | `saddle` | TPU, glued to the deck, under the pack |
| **Front stop** | `front_stop`, `front_stop_long`, `front_shim` | TPU, the pack's end stop. Two rows of slots, two stops and a shim cover packs from 75 to 103 mm |

![Griffin's screws, in orange, through the ghosted skin](../../frames/griffin/exports/renders/fastening.png)

The hardware is the same on every frame: 36 screws of five kinds, 12 nyloc nuts, 4 inserts and 4 hex posts, 55.1 g with the posts. The camera brings its own two screws.

> [!WARNING]
> **The arm bolts must be class 10.9 or better, never stainless.** With class A2-70 the joint fails both of its limits. The hardware list names the class.

## What a repair costs

`<frame> service` carries every job out on the solid model, step by step on the whole aircraft: the key reaches the screw, nothing still holds the part, its way out is clear every 2 mm. Each count is a limit in `check`, not a report.

| Job | Screws |
|---|---:|
| Battery swapped, USB plugged in, front stop or boot changed | 0 |
| **Arm swapped, with its motor and boot** | **2** |
| Motor swapped | 4 |
| Arm swapped, motor moved over | 6 |
| Stack opened | 4 |
| Tail pod off: GPS, receiver, antennas, XT60 | 2 |
| Whole skin off | 4 |
| Flight controller and ESC lifted | 8 |
| Camera tilted / out | 2 / 6 |

The arm and motor counts assume a three-way plug between motor and ESC, 28 x 12 x 5 mm mated, under the shroud. No product is confirmed for it yet. Without one, add three solder joints.

## How strong and how stiff

These are the figures that changed most, and the ones to read with the most care.

### The lowest arm mode

A 7" prop shakes the frame once per revolution. In a hover that is a fixed band, here about 125 to 148 Hz, and no arm may ring in it. The Armor Line used to promise more than 250 Hz. **That figure was not real:** it came from a beam with a rigid root. A 3D study of the bolted sandwich ([`studies/arm_fea.py`](../../frames/griffin/studies/arm_fea.py)) finds Griffin v1.2 at 131 Hz, because more than half of an arm's flex lies in its root once the layers slip.

v2.0's arm model has a spring at the root, fitted to a 3D study of each frame's own plates and arm angles. The gate is the lowest of four motions, the arms in phase or against each other, layers slipping or bonded: at least 175 Hz **and** at least 10 % clear of the hover band.

| Griffin's arms | Layers | Flex in the root | First mode |
|---|---|---:|---:|
| in phase | slip | 59 % | 199 Hz |
| in phase | bonded | 47 % | 225 Hz |
| **one diagonal pair against the other** | **slip** | **62 %** | **191 Hz** |
| one diagonal pair against the other | bonded | 51 % | 217 Hz |

All ten frames land at 190 or 191 Hz. Three limits of that number:

- It rests on assumed laminate constants and leaves out bolt preload, friction and damping. Tap-test the first arm in the finished frame.
- One motion stays under the gate in the worst case. With the body held still, as on a bench vice, the arms of one side against the other swing at 165 to 167 Hz. In the air the body turns with them, and the same motion lies at 224 to 230 Hz. The gate uses the free aircraft.
- In a fast cruise the props pass through the arms' modes, as on any 7" frame of this mass. The flight controller's RPM filter is part of the build, not an option.

### The arm's joint

A joint must take **2000 N sideways and 600 N up** at the motor, with its bolts free to tilt. By a hand calculation with an assumed bearing strength it takes **2082 N and 612 N** on all ten. Up, the joint is the limit and not the arm: the bare arm would take 1993 N, the plates give way where the stack bolts' holes narrow them, and the outer bolt starts to give at about 270 N.

Those margins are thin, 4 % and 2 %, and nobody has pulled an arm. How the joint was chosen among eleven others, and what each would have weighed, is in [Griffin's README](../../frames/griffin/README.md#the-joint-and-what-else-it-could-have-been).

### Against v1.2

| Griffin | v1.2 | v2.0 |
|---|---:|---:|
| Whole frame, prints solid | 567.8 g | **456.5 g** |
| Screws fitted | 72 | **38**, the camera's own 2 included |
| Lowest arm mode, slipping layers, 3D study | 131 Hz | **190 Hz** with the most mass the checks allow |
| Side load on the joint, bolts free to tilt | 1183 N | **2082 N** |
| Upward load on the joint, bolts free to tilt | 571 N | **612 N** |
| Picture hidden by the frame at 30 degrees | 40 % | **0 %** |
| Screws to a broken arm, motor moved over | 20 front, 18 rear | **6** |

What got **worse**: an arm is softer sideways (510 N/mm at the motor against 857, layers slipping); the camera takes 6 screws to come out instead of 2; the belly sits at 13.8 mm instead of 23.5; the floor plate and the deck are thinner; a 19 mm camera has no shims any more; and one-piece plates are gone, so Comet, Eagle and Valkyrie have joints where they had none.

## The ten bodies

Every layout uses the same arm. A wider or narrower X only turns it, and the floor, the clamp plate and the core are cut with their fibres along the arms.

| Frame | Layout | Tips apart | Mass (limit) | Props in the picture at 20 / 30 / 45 degrees | How to tell it |
|---|---|---:|---:|---|---|
| [Griffin 7"](../../frames/griffin/README.md) | true X | 38.6 mm | 456.5 (460) g | 15 / 13 / 4.5 % | olive; the plain original: a falling nose, a raked tail pod with a GPS |
| [Badger 7"](../../frames/badger/README.md) | true X | 38.6 mm | 459.8 (460) g | 15 / 13 / 4.5 % | desert sand; a square bumper with a five-slot grille, a hood over the tail, a belt all round |
| [Mirage 7"](../../frames/mirage/README.md) | wide X | 30.6 mm | 459.9 (460) g | 13 / 11 / 3.6 % | pearl ivory; two ends like a ship, a pointed bow and a round stern, four ports in each flank |
| [Vulcan 7"](../../frames/vulcan/README.md) | true X | 38.6 mm | 459.5 (460) g | 15 / 13 / 4.5 % | basalt; flat facets, cut corners, two square pylons beside the video antenna |
| [Blizzard 7"](../../frames/blizzard/README.md) | true X | 38.6 mm | 459.3 (460) g | 17 / 14 / 6.7 % | arctic white; a round snout with a port for the lens, a fin with the GPS in its foot |
| [Hawk 7"](../../frames/hawk/README.md) | deadcat | 30.1 mm | 468.6 (475) g | 11 / 7 / 4.2 % | titanium silver; level plates, raked ends, a base for an action camera on the roof |
| [Fastback 7"](../../frames/fastback/README.md) | wide X | 30.6 mm | 459.7 (460) g | 13 / 11 / 3.6 % | crimson; a roof that falls to a cut-off tail under a wing on two fins, a chin splitter |
| [Comet 7"](../../frames/comet/README.md) | stretched X | 35.6 mm | 455.0 (460) g | 16 / 14 / 4.8 % | cobalt blue; a teardrop plan, a halo round the lens, a rocket nozzle round the antenna |
| [Eagle 7"](../../frames/eagle/README.md) | deadcat | 29.6 mm | 459.9 (460) g | 9 / 8 / 2.2 % | graphite; a hooked brow over a beak, a tail that falls at 45 degrees |
| [Valkyrie 7"](../../frames/valkyrie/README.md) | deadcat | 28.8 mm | 468.3 (470) g | 9 / 8 / 2.2 % | pearl with a breath of lilac; a forked nose and two fins that rise from the pod |

No part of a frame or its gear stands in the camera's picture at 20, 30 and 45 degrees. The props' discs do cross it, as they do on any X with short arms, and the check allows them 18 %. Hawk and Valkyrie have a higher mass limit than the rest, and their READMEs say what for.

GPS: Griffin, Badger, Mirage, Vulcan, Blizzard and Hawk carry an M10 class module flat under the tail pod's roof. Fastback, Comet, Eagle and Valkyrie have none. Griffin, Badger, Vulcan, Blizzard and Comet use 20 mm battery straps; the other five need 16 mm ones, because their front posts stand where a wider strap would run.

![Griffin through its skin: the carbon skeleton inside](../../frames/griffin/exports/renders/xray.png)

## What the checks cover

`<frame> check` runs 144 checks on a frame with a GPS and 143 without: the carbon skeleton, the arms with shroud, boot, bolts and stiffness, the whole aircraft with every joint, job, view, balance and print, and the lists you order from. It takes 5 to 10 minutes of processor time. The tests run all of them again and then break the frame on purpose: a print shifted into another, a screw too short, a lock missing, a bridge too long. Each time the right check must fail.

What v1.x did not check at all, and v2.0 does:

- what every job costs, as a limit, with keys, sockets and removal paths on the solid model;
- the joint's strength with bolts that bend and tilt, at 2000 and 600 N;
- the whole frame's mass, prints and hardware included;
- printing layer by layer: nothing starts in mid air, no bridge longer than 12 mm, or 8 mm in TPU;
- a skin with no undeclared openings, seen from nine directions;
- a camera picture with no part of the frame in it.

Some limits also moved: every gate of v1.2 that was replaced, with the reason, is in [Griffin's README](../../frames/griffin/README.md#checks-that-v20-replaced), and the [design record](../project/armor-v2-design-record.md) holds the plan the redesign started from.

What no check covers: a crash, the clips' force after fifty cycles or in frost, torque on the plastic pockets, the heat of the VTX under the pod and of the ESC under the lid, radio range, and TPU that is pressed for months. The masses are volumes times densities, and most frames sit within a gram of their limit: weigh your parts.

## The code: one master, four modules of your own

Each frame is its own Python package with its own lock file, like the Shell Line and the Specials. Nothing is imported from another frame at run time. Instead, most modules are copies of Griffin's, byte for byte, and `tests/test_shared.py` fails in both frames as soon as one byte differs.

| Module | What it holds |
|---|---|
| `params.py`, **own** | the frame's name and colours, where its arms point, whether it has a GPS, the antenna's rake |
| `layout.py`, **own** | the Z stack, the body's plan, the floor and deck outlines, where the gear sits, the root springs from this frame's arm study, the mass limits |
| `body.py`, **own** | the canopy |
| `tail.py`, **own** | the tail pod |
| `carbon.py` | the four arms, core, floor, clamp plate, deck, and the checks of the bare skeleton |
| `arm_module.py` | the shroud, the boot and the bolts of an arm, and the jobs on it |
| `bay.py` | the stack tray, the VTX tray, the saddle, the front stops, and the boss that takes a screw from below |
| `gear.py` | envelopes of the bought parts, the packs, the room a hand needs |
| `aircraft.py` | the finished aircraft: joints, captures, jobs, clashes, view, balance, mass |
| `hardware.py`, `fastening.py` | screws, inserts and nuts as solids, what makes a joint real, and the lists you buy from |
| `service.py` | carries jobs out on the solids, casts the camera's picture, looks for openings in the skin |
| `printcheck.py` | can it be printed, layer by layer |
| `analysis.py` | how an arm rings on its root spring, and what breaks its joint |
| `accessories.py` | every printed design with material, count, bed face and notes |
| `checks.py`, `export.py`, `render.py`, `gallery.py`, `shapes.py`, `geometry.py` | running the checks, writing the files, the pictures, drawing helpers, and the names the repo's tools look for |

## How to make an eleventh

1. **Copy the closest sibling.** Griffin for an X with a GPS, Eagle for a deadcat or a frame without one. `cp -r frames/griffin frames/<new>`, remove `.venv`, `exports` and `uv.lock`, rename `src/griffin`, and change the name in `pyproject.toml`, in the docstring of `__main__.py` and in the tests. Leave the shared modules alone.
2. **Carbon first.** Point the arms in `params.py` (`TOWARDS`), then draw the plan, floor and deck in `layout.py`. Run `carbon.checks()`: it takes seconds, and everything after hangs on it. The skeleton may weigh 270 g with its posts.
3. **Canopy, then tail pod.** The camera's picture at 20, 30 and 45 degrees decides how far the nose may reach. Both print roof down, so everything falls at 45 degrees or steeper.
4. **The arm study.** When the plates are frozen, run the frame's `studies/arm_fea.py` (the command is at its top) and copy the three lines it prints into `layout.py`. A test fails until the study matches the plates.
5. **Run the loop.** `check`, then `export`, `render`, the README, and the tests last, because they read the exports and `frame.json`.

If a shared module does not fit your frame, change it **in Griffin**, by a rule that leaves Griffin as it is, and copy it to every frame. Never fork it: the test will not let you.

| Failing check | Usually means |
|---|---|
| skeleton mass | a wider body: win it back in the floor's nose slot, its front end or the deck |
| frame mass | a canopy or pod with more wall than it needs. There is no room to raise the limit quietly |
| the camera's view | a brow or a prong inside the picture: shape the roof's end round it |
| a layer starts in mid air | a level floor where the print is upside down: make it fall at 45 degrees |
| the skin has an undeclared opening | a slit between two prints, often at the arms' roots |
| arm study out of date | a plate changed: run the study again |

Then follow [Adding a frame](../hacking/adding-a-frame.md) for the catalog entry, the README and CI.

See also: [Anatomy](anatomy.md#the-armored-body-armor-line) for the vocabulary, [Arm engineering](arm-engineering.md#thick-arms-the-armor-line) for the sums behind the arm, and [Assembly](../guides/assembly.md) for the build order.
