# Griffin 7"

**A 7-inch expedition quad in olive exo-armor: a one-piece canopy, a tail pod and four clip-on shrouds over four
identical 8 mm carbon arms. An arm comes off with its motor after two screws, USB and the battery need no tool, and
no part of the frame stands in front of the camera.**

![Griffin 7", assembled, from the front](exports/renders/hero.png)

Griffin is the tactical one of the [Armor Line](#the-armor-line), and the first of the line on **v2.0**, which is a
new frame and not an update: no plate, arm or print of v1.2 fits it. It is named after the griffin: half eagle, half
lion, all armor. It is built to be dropped, kicked over, repaired on a tailgate and flown again, not to win a race.

`griffin check` passes **144 of 144** checks and the test suite has **216 tests**. All of that is geometry and
arithmetic. **No Griffin v2.0 has been cut, printed or flown yet:** read
[what is not proven](#what-is-not-proven) before you order carbon.

## At a glance

| | |
|---|---|
| Class | 7" long range / expedition, tactical exo-armor styling, part of the Armor Line |
| Layout | true X, wheelbase 306 mm |
| Props | 7" (177.8 mm), 38.6 mm between tips; the frame stays 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), slots for 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3, on real stack bolts (M3 × 35, black): 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2 mm floor, 8 mm core and four 8 mm arms, 4 mm clamp plate, four hex posts, 2 mm deck |
| Arms | one cut file, four times; 26 mm wide to the outer bolt, taper to 15 mm; one M4 and one M3 bolt each |
| Lowest arm mode | **191 Hz** (layers slipping), hover band 125 to 148 Hz; limit 175 Hz and 10 % clear of the band |
| Upward load on an arm | **612 to 666 N** at the motor before the plates at the stack bolts give way, limit 600 N; the outer bolt starts to give at 270 to 325 N. By hand, with class 10.9 arm bolts and an assumed bearing strength; the lower figure counts on no help from the bolts' heads |
| Side load on an arm | **2082 to 2438 N** at the motor before the joint gives way, the same way; limit 2000 N |
| Frame mass | **456.5 g**: 262.8 g carbon, 5.7 g posts, 138.6 g prints (solid), 49.4 g screws, nuts, inserts. Limit 460 g |
| All-up mass | 1178 to 1316 g with the three packs below, from assumed masses of the electronics |
| Printed parts | 10 designs; 14 pieces on the aircraft and 2 spares for other packs |
| Hardware | 36 screws of 5 kinds, 12 nyloc nuts, 4 heat-set inserts, 4 posts; the camera brings its own 2 screws |
| Video | analog VTX in the tail (Rush Tank Max Solo class), **one** SMA, **one** lollipop antenna |
| GPS | M10 class (25 × 25 × 8), flat under the tail pod's roof |
| Camera | analog, 22 mm wide, 20 to 45 degrees; no part of the frame or its gear in its view at 20, 30 and 45. The props' discs cross 15.1 % of the picture at 20 degrees, 13.2 % at 30 and 4.5 % at 45 |
| Battery | 45 mm wide, 75 to 103 mm long, on two 20 mm straps |
| Stance | four TPU boots, 16 mm under the floor plate, 13.8 mm under the lowest screw head |

## What changed in v2.0, and why

| | v1.2 | v2.0 |
|---|---:|---:|
| Frame, prints solid | 567.8 g | **456.5 g** |
| Screws fitted | 72 | **38**, the camera's own 2 included |
| Printed pieces | 24 | **14** |
| Lowest arm mode, layers slipping, 3D study | 131 Hz, motor's height left out | **190 Hz** at the most the checks allow on an arm, height counted (196 without it) |
| Side load on an arm's joint, bolts free to tilt | 1183 N | **2082 N** |
| Upward load on an arm's joint, bolts free to tilt | 571 N | **612 N** |
| View blocked at 30 degrees by the frame and its gear | 40 % | **0 %** (props: 13.2 %) |
| Screws to a USB plug | 8 | **0** |
| Screws to a broken arm, motor moved over | 20 front, 18 rear | **6** |
| Screws to a motor | 15, and 3 solder joints | **4**, and a plug |
| Screws to the stack | 12 | **4** |

Three things in v1.2 were wrong, not only heavy:

- **The arm's 253 Hz was not real.** It came from a beam with a rigid root. A 3D study of the bolted sandwich
  ([`studies/arm_fea.py`](studies/arm_fea.py)) puts more than half of an arm's flex in the root once the layers slip,
  and finds v1.2 at 131 Hz, right beside the hover band. v2.0 closes the middle of the plates, cuts them with their
  fibres along the arms and takes weight off the tips.
- **It could not be serviced as described.** The deck kept a socket off the inner arm nuts, and even a USB plug began
  with eight screws and the hull off.
- **Plastic sat in the grip of load-carrying screws,** and many threads had no lock.

The two joints are judged by the same sum, see [the joint and what else it could have been](#the-joint-and-what-else-it-could-have-been).

What got **worse**: an arm is softer sideways (510 N/mm at the motor against 857 in the 3D study, layers slipping), the
camera takes 6 screws to come out instead of 2, the belly sits lower, 13.8 mm over the ground instead of 23.5, and
the floor plate and the deck are thinner, 2 mm instead of 2.5.
A 19 mm camera had shims in v1.2 and has none here.

## How it is built

![Exploded: the carbon and the prints lifted apart](exports/renders/frame_exploded.png)

**A sandwich with loose arms.** The arms butt against an 8 mm core between the floor and the clamp plate. Four bolts
through the core carry the stack; an arm swap leaves them alone. Each arm hangs on two bolts of its own: M4 far out,
into a nyloc nut on the carbon, and M3 far in, into the hex post that also carries the deck. Undo those two and the
arm slides out with its motor and its boot.

**Nothing printed is in a structural grip.** Every screw head and nut that carries load bears on carbon. The prints
only keep nuts from turning. Every thread has a lock: a nyloc nut, or a screw with a nylon patch.

**The skin hangs on four screws.** Two come up through the floor into the canopy's nose, two into the tail pod. The
pod holds the canopy's rear edge down. The shrouds, the boots, both trays and the front stop have no screws at all:
their shape traps them in all six directions, and they may shake 0.15 mm at most. A
tongue on each of the canopy's roots closes the 0.5 mm seam to the shroud over its whole width. On both sides of the
nut's block it also runs on under the shroud's end, so the shrouds go on after the canopy and come off before it.

**The deck is a lid.** It drops through the canopy's roof with its TPU saddle glued on. Four screws and the stack is
open, skin still on.

**The boot** is bumper, foot and vibration pad in one, around the motor pad and hooked at toe and heel. The motor's
screws are reached through its open leg and bear on carbon.

**The tail pod** carries everything that listens or plugs in: XT60 facing up behind the pack, GPS, receiver, both its
antennas and the video antenna. The VTX lies under it on the floor plate, over an inlet, with four outlets behind.

| Part | What holds it |
|---|---|
| Arms | M4 × 20 into a nyloc on the clamp plate, M3 × 20 into a hex post, both through floor and clamp plate |
| Core, ESC, FC | 4× M3 × 35 from below: one nyloc on the clamp plate, a second on top of the FC with 0.5 mm of thread past it |
| Deck | 4× M3 × 8 into the hex posts |
| Canopy | 2× M3 × 8 from below into its inserts at the nose; the tail pod over its rear edge |
| Tail pod | 2× M3 × 8 from below into its inserts; a lip under the floor's tail edge |
| Shrouds | four lips under the arm, the clamp plate, the outer bolt, two nubs on the boot |
| Boots | hooks at toe and heel, round the pad |
| Stack tray | between the clamp plate and the ESC; it keys 4 nuts and 4 posts and holds the capacitor |
| VTX tray | under the clamp plate, the pod and its ledges |
| Front stop | barbs under the canopy's roof |
| Saddle | contact adhesive or 3M VHB, 1849 mm² of contact |
| Camera | its own 2 screws, M2 × 6, through the canopy's cheeks |
| GPS | snaps into the pod |
| VTX, capacitor | cable ties to their trays |
| Receiver | double-sided foam tape in the pod |
| XT60, receiver antennas | their pocket and bores in the pod, and **hot glue** |

![Every screw, in orange, through the ghosted skin](exports/renders/fastening.png)

## Service

Each job is carried out on the model, step by step on the whole aircraft: the key reaches the screw, nothing still
holds the part, its way out is clear every 2 mm. The count is a limit in `griffin check`, not a report.

| Job | Screws | Also | Tools |
|---|---:|---|---|
| Battery swapped | 0 | straps, 1 plug | none |
| USB plugged in | 0 | through either flank | none |
| Front stop changed for another pack | 0 | battery off | none |
| Boot swapped | 0 | motor stays on | none |
| Motor screws re-torqued | 4 | through the boot | 2.0 |
| Motor swapped | 4 | shroud up, 1 motor plug | 2.0 |
| **Arm swapped with its motor and boot** | **2** | shroud up, 1 motor plug | 2.0, 2.5 |
| Arm swapped, motor moved over | 6 | shroud up, 1 motor plug | 2.0, 2.5 |
| Stack opened | 4 | battery off, lid up | 2.0 |
| Flight controller and ESC lifted | 8 | 4 loose nuts; the ESC's motor wires and power leads stay soldered | 2.0, 5.5 socket |
| Capacitor swapped | 4 | 2 solder joints, 1 cable tie | 2.0 |
| Tail pod off: GPS, receiver, antennas, XT60 | 2 | battery off, 3 more plugs | 2.0 |
| VTX out | 2 | after the tail pod | 2.0 |
| Skin off | 4 | after the tail pod; the four shrouds unclipped | 2.0 |
| Camera tilted | 2 | through the ports in the flanks | 1.5 ball end |
| Camera out | 6 | skin and shrouds off first | 1.5, 2.0 |
| Stack tray out | 12 | shrouds, skin, lid and boards off first, 4 loose nuts | 2.0, 5.5 socket |

Tools in mm: hex keys 1.5 (ball end), 2.0 and 2.5, and a 5.5 mm socket for the four nuts on the flight controller. The
motor and arm counts hold for front and rear arms. The motor jobs need a plug between motor and ESC, see
[the hardware it is sized for](#the-hardware-it-is-sized-for); without one add three solder joints.

## The hardware it is sized for

These are envelopes, not manufacturers' drawings. **Measure your own parts against them before you print.**

| What | Modelled, mm | Notes |
|---|---|---|
| FC | 42 × 40 × 8 | 30.5 mounting, **USB socket facing right or left**: set the board's yaw in the firmware |
| 4-in-1 ESC | 46 × 44.5 × 8.5 | 30.5 mounting, under the FC |
| Grommets | ESC and FC together 12.5 high | from the lower nut's face at 18 mm to the FC's upper grommet at 30.5 mm above the floor's underside. **12.5 mm is also the most the bolt takes,** see [the stack bolts](#the-stack-bolts) |
| Capacitor | Ø13 × 27 | lying across, in front of the stack |
| Motor plug | 28 × 12 × 5, mated | three-way, one per arm, under the shroud. **No product confirmed** |
| Wires | Ø2.4 motor, Ø4.5 battery | 18 and 12 AWG silicone, assumed |
| ELRS receiver | 18 × 13 × 4 | taped inside the pod's right flank |
| Receiver antennas | Ø3 tubes | through two bores in the pod |
| GPS | 25 × 25 × 8, corners rounded 0.5 | M10 class |
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, a class size and not a drawing |
| Video antenna | SMA, stem 30, head Ø26 × 12 | one lollipop, raked 35° back; its nut sits in the open and a socket up to 12 mm across reaches it |
| Camera | 22 wide, lens Ø14 | a 19 mm camera has no shims in this version |
| XT60 | 16.4 × 8.6 × 16.5 | with a finger's room on both sides of the plug |

Not modelled: the coax to the camera and to the SMA, and the thin leads of GPS, receiver and capacitor.

### The stack bolts

The first plan of v2.0 had M3 × 40 bolts. They are M3 × 35 because the battery straps run 37 to 39 mm above the floor's
underside, right over them under the deck: a 40 mm bolt would stand in the straps. What that costs is reserve, and the
thicker clamp plate has used up the rest of it. A nyloc nut is 4 mm high and the check wants 0.5 mm of thread past it,
so the FC's upper grommet may end 30.5 mm above the floor's underside at most: **12.5 mm from the nut on the clamp plate
to the top of the FC's grommet,** and that is what is drawn. If your boards and grommets are taller, press thinner
grommets in, or use a plain M3 nut (2.4 mm) with a drop of threadlocker kept off the plastic: that reaches 32.1 mm. Do
not fit a longer bolt.

### Packs

Any pack up to **45 mm wide**. The pack always sits against the tail pod; the stop in front of it moves.

| Pack length, up to | Stop | Slots in the roof |
|---:|---|---|
| 75.3 mm | `front_stop` with `front_shim` behind it | rear |
| 85.5 mm | `front_stop` (as in the pictures) | rear |
| 93.3 mm | `front_stop_long` | rear |
| 95.5 mm | `front_stop` | front |
| 103.3 mm | `front_stop_long` | front |

Checked as solids: 75 × 66 high (430 g), 85 × 45 (300 g) and 103 × 45 (430 g). With them the centre of gravity lies
3.1 to 7.6 mm behind the middle and at most 4.1 mm from the props' plane, inside the limit of 10 mm; the masses of the
electronics in that sum are assumed. The stop's front slots are closed by a 0.4 mm skin, so that no hole is left open
in the roof. If you fly one of the two longest packs, cut it out with a knife, and with it the equally thin skin on the
inside of the two camera cheeks, where the stop's barbs go. The pack covers 12.2 % of the GPS' sky
above 10 degrees.

## The arms

One arm fits every corner. Its fibres run along it, and floor, core and clamp plate are cut with theirs along the
arms too. A two-bolt sandwich is soft at the root, so the model has a spring there, fitted to the 3D study.

| Arms | Layers | k up, N/mm | Flex in the root | First mode |
|---|---|---:|---:|---:|
| in phase | slip | 150.8 | 59 % | 199 Hz |
| in phase | bonded | 194.4 | 47 % | 225 Hz |
| **one diagonal pair against the other** | **slip** | **139.2** | **62 %** | **191 Hz** |
| one diagonal pair against the other | bonded | 180.3 | 51 % | 217 Hz |

"Slip" ties the layers only round their bolts, "bonded" over their whole faces; a real joint lies between the two.
The lowest of the four is the gate. A rigid root would have promised 305 Hz. From `exports/analysis/studies.txt`:

- **The load** is what is really there: 76.0 g on the pad (motor, prop, nut, boot, screws) and 12.9 g along the arm.
  With the most the checks allow, 10.5 g besides motor and prop and 13 g along the arm, the lowest mode is 190 Hz.
- **The motor stands on the arm, not in it.** Its mass sits above the arm's middle and swings as the arm bends. That
  costs 6.0 Hz on the lowest mode and up to 10.4 Hz on the others, and both the study and the model count it.
- **The arm was cut leaner to pay for that.** The first plan of v2.0 had a 7 mm bore under the motor, 8 mm windows in
  the pad and 14 g allowed on the pad besides motor and prop. The motor's height was not counted then. To win the
  frequency back, the bore is now 8.4 mm, the windows 9.0 mm, and 10.5 g are allowed. The arm's narrowest web is
  2.30 mm.
- **The hover band**, once per revolution, is 125 to 148 Hz for this frame, with an assumed thrust coefficient of 0.12
  to 0.15. The lowest mode is 29 % above it.
- **In a fast cruise the props pass through the arms' modes,** as on any 7" frame of this mass. The flight
  controller's RPM filter is part of this build, not an option.
- **Twist** is 266 Hz, on a root fitted to the same study.
- **The two arm bolts bend before anything shears.** The hand model lets them: each hole's wall presses with its bearing
  strength, 300 or 400 MPa, both assumed, and the bolt with the strength of class 10.9. For each load there are two
  figures. In the lower one the bolts' heads and nuts are free to tilt. In the higher one they stay square on the
  carbon, as they do while the bolts are tight. The truth lies between them, and **the lower one is the gate.**
- **Up**, the joint is the limit, not the arm. The bare arm would take 1993 N at the motor. The plates give way where
  the stack bolts' holes narrow them, at 612 to 666 N (682 to 773 N with 400 MPa), and the outer bolt starts to give at
  270 to 325 N (360 to 434 N). In a flat landing on all four feet, with nothing but the arms to bend, that is a drop of
  75 to 109 mm until the outer bolt starts to give, and 386 to 458 mm until the joint is used up. The boots' cushion
  is not counted.
- **Sideways**, the joint takes 2082 to 2438 N (2553 to 2987 N with 400 MPa). The outer bolt's hole gives in the floor
  while the bolt bends in the thicker clamp plate.
- **Stainless arm bolts are too soft.** With class A2-70 the lower figures are 572 N up and 1644 N sideways, under both
  limits. Order the class in the list below.

### The joint, and what else it could have been

An arm's joint must take **2000 N sideways and 600 N up** at the motor, with bolts free to tilt. v2.0's first joint,
two 2.5 mm plates with the bolts 40 mm apart, took 1583 and 477 N: it had been drawn with a sum that left out how a bolt
bends and how narrow the plates are at the stack bolts. The limits stayed and the joint was changed. These are the ways
that were compared, all by the same sum ([`studies/joint_options.py`](studies/joint_options.py)). The lower figure is
with bolts free to tilt, the higher one with clamped heads. The grams are the joint's alone, against v2.0's first one:

| Joint | Sideways, N | Up, N | Grams more | Both limits |
|---|---:|---:|---:|---|
| v1.2: 28 mm wide, three M3 bolts | 1183 to 1624 | 571 to 656 | - | no |
| v2.0 at first: plates 2.5 and 2.5 mm | 1583 to 2051 | 477 to 571 | 0 | no |
| an M4 inner bolt | 1779 to 2051 | 514 to 646 | 7.6 | no |
| both plates 3 mm | 1643 to 2173 | 588 to 679 | 15.8 | no |
| both plates 3 mm, M4 inner bolt | 1804 to 2462 | 628 to 756 | 23.4 | no |
| outer bolt 7 mm further out | 2045 to 2410 | 477 to 571 | 5.6 | no |
| ears and arms 30 mm wide | 1583 to 2051 | 515 to 609 | 35.2 | no |
| both plates 3 mm, outer bolt out | 2119 to 2809 | 588 to 679 | 22.6 | no |
| both plates 3 mm, outer bolt out, M4 inner bolt | 2119 to 2892 | 628 to 756 | 30.2 | yes |
| both plates 3.5 mm, outer bolt out | 2169 to 2809 | 720 to 804 | 39.6 | yes |
| floor 2.5, clamp plate 4 mm, outer bolt out | 2163 to 2679 | 660 to 759 | 25.2 | yes |
| **floor 2, clamp plate 4 mm, outer bolt out** | **2082 to 2438** | **612 to 666** | **14.8** | **yes** |

- **The last one is built in:** it is the lightest that passes, and it has the same number of parts, the same one arm
  file and the same steps of service. With the outer bolt further out, two plates of 3 mm reach 588 N up where these
  reach 612 N, and weigh 7.8 g more: the floor is the larger plate.
- **Washers and bushings do not save the first joint.** Washers can at best hold every bolt's head square: 2051 N
  sideways and 571 N up. Bushings bonded into the arm, as hard as can be, give 2051 N sideways and 592 N up. Metal
  sleeves of 5 and 7 mm through both plates and the arm would do it on paper, 2165 N sideways and 630 N up, but they
  are eight more parts at the least, and the hex post (5.5 mm) and the M4 nut (7 mm) would stand on the sleeve and not
  on carbon.
- **What it costs.** The whole frame went from 448.2 to 456.5 g, and its limit from 450 to **460 g**. A thinner deck, a
  larger bore in the core and a wider slot in the arms gave some of the joint's grams back. The floor plate and the
  deck have 64 % of the bending strength they had at 2.5 mm. In an upward load the outer bolt starts to give a little
  earlier, at 270 N instead of 289, though the joint as a whole takes 28 % more.
- **The figures for v1.2 flatter it.** They take class 10.9 bolts, which its list did not ask for, and full strength
  along the arms, although its plates' fibres did not run along them.

## What to order

### Carbon (`exports/cnc/`)

| File | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `arm_8mm_x4_weave0` | 8 mm | 4 | 36.1 g |
| `core_8mm_x1_weave0` | 8 mm | 1 | 14.7 g |
| `floor_2mm_x1_weave0` | 2 mm | 1 | 41.8 g |
| `clamp_4mm_x1_weave0` | 4 mm | 1 | 52.3 g |
| `deck_2mm_x1_weave0` | 2 mm | 1 | 9.8 g |

Three stocks: 2, 4 and 8 mm.

> [!IMPORTANT]
> **Do not let the cutter rotate the parts.** The drawings are already turned: the sheet's 0/90 fibres must run along
> X and Y of the file. That is what `weave0` in the name means. Turned by 45 degrees for a tighter nest, the arms and
> plates lose the stiffness that this page promises.

![Cut sheet: every carbon part](exports/renders/cut_sheet.png)

### Hardware (from `exports/manifest.json`)

| Item | Qty | Mass, g | Where |
|---|---:|---:|---|
| M4 × 20 button head screw, black, **class 10.9** | 4 | 8.8 | outer arm bolts |
| M4 nyloc nut, black | 4 | 4.7 | on them |
| M3 × 35 button head screw, black | 4 | 7.4 | stack bolts |
| M3 nyloc nut, black | 8 | 4.8 | two on each stack bolt |
| M3 × 20 button head screw, black, nylon patch, **class 10.9** | 4 | 4.6 | inner arm bolts, into the posts |
| M3 × 12 button head screw, black, nylon patch | 16 | 12.7 | motors |
| M3 × 8 button head screw, black, nylon patch | 8 | 4.9 | deck 4, tail pod 2, canopy nose 2 |
| M3 heat-set insert, 5.7 mm long, for a 4 mm bore | 4 | 1.5 | tail pod 2, canopy nose 2 |
| M3 × 25 hex post, female-female, 5.5 mm flats, aluminium | 4 | 5.7 | between clamp plate and deck |
| Cable tie, 2.5 mm wide | 3 | - | capacitor 1, VTX 2 |
| Battery strap, 20 mm wide | 2 | - | through the deck |

Also: contact adhesive or 3M VHB for the saddle, double-sided foam tape, hot glue. The 456.5 g do not include the
ties, straps, tape and glue, the camera's own screws, or the shim and the second front stop. Black means black oxide
or black zinc. For the arm bolts the class matters and not the colour: 10.9 or better, never stainless. For the other
screws plain steel does the same work.

### Prints (`exports/print/`)

The files lie the right way up. **No supports anywhere.** Two materials: PETG or ASA, and TPU 95A.

| Part | Material | Qty | Mass each, solid | On the bed | Longest bridge (limit) |
|---|---|---:|---:|---|---:|
| `canopy` | PETG/ASA | 1 | 38.3 g | roof down | 11.6 mm (12) |
| `tail_pod` | PETG/ASA | 1 | 23.7 g | roof down | 8.7 mm (12) |
| `shroud` | PETG/ASA | 4 | 8.0 g | standing on its root end | 4.3 mm (12) |
| `tray` | PETG/ASA | 1 | 3.3 g | flat | none (12) |
| `boot` | TPU 95A | 4 | 6.4 g | foot down | 7.7 mm (8) |
| `saddle` | TPU 95A | 1 | 9.4 g | flat | none (8) |
| `vtx_tray` | TPU 95A | 1 | 2.8 g | flat | 3.4 mm (8) |
| `front_stop` | TPU 95A | 1 | 3.5 g | standing on one end, **with a brim** | none (8) |
| `front_stop_long` | TPU 95A | 1, spare | 3.5 g | standing on one end, **with a brim** | none (8) |
| `front_shim` | TPU 95A | 1, spare | 4.1 g | standing on one end | none (8) |

![Every printed part](exports/renders/accessories.png)

## Printing and cutting notes

- **Print one shroud, one boot and one front stop first.** They are the parts whose fit nobody has felt yet. Clip the
  shroud on an arm, pull it off again, swing the boot on and off, then print the rest.
- **The canopy** is the largest print: 118 × 141 × 43 mm. Its sill under the camera is the longest bridge, 0.4 mm
  under the limit. The boot's shelf is 0.3 mm under its own.
- **Both front stops stand on 65 and 62 mm² of first layer.** Use a brim and print slowly.
- **Clearances** are drawn in: 0.35 mm between the skins and the carbon, 0.1 mm where a print locates on carbon or
  steel. If your printer runs tight, tune the flow before you scale a part.
- **Inserts** go in from below, flush with their bosses: those faces touch the floor plate, and a proud insert lifts
  the skin.
- **Deburr the carbon** and break the edges of the deck's strap slots. Carbon dust is harmful and conductive: cut and
  sand it wet, with a mask.

## Assembly

![From below: the bare carbon floor and the four boots](exports/renders/belly.png)

**On the bench**

1. **Inserts:** press four M3 × 5.7 inserts from below, two into the canopy's nose bosses and two into the tail pod's.
2. **Lid:** glue the saddle to the deck, all eight fastener holes in line, and thread both straps down through the
   deck's slots and across underneath.
3. **Tray:** lay the capacitor in its cradle and tie it down, the tie under the cradle's web. It is easier now than
   with the stack in.
4. **ESC:** solder the capacitor, the two XT60 leads (long enough to set the tail pod down beside the frame) and one
   half of a three-way plug on each motor output. The plug lies on the arm from 94 to 122 mm out from the stack's
   centre: cut the wires for that. Solder the other halves to the motors.
5. **Canopy:** hang the camera between the cheeks on its own two M2 × 6 screws, set the tilt, and clip the front stop
   into the rear slots of the roof.
6. **Tail pod:** GPS up from below until it snaps. Receiver on foam tape on the right flank. The SMA socket through
   the raked wall, its nut outside. The two receiver antennas through their bores, each with a drop of hot glue inside.
7. **VTX:** into its tray with two cable ties.

**The skeleton**

8. Lay the core and the four arms on the floor plate, the clamp plate on top. The four arms are the same part.
9. Push the four M3 × 35 bolts up through floor, core and clamp plate. Set the tray on the clamp plate, capacitor to
   the nose, drop four M3 nylocs into its rings and hold the tray down while you tighten from below.
10. Stand the four hex posts in the tray's sockets and tighten an M3 × 20 into each from below.
11. **Motors:** four M3 × 12 each from below. Four millimetres go in: check your motor's thread depth. Then hook each
    boot over the arm's toe tab and press its heel up over the arm.

**The aircraft**

12. **ESC and FC** on the stack bolts with their grommets, the USB socket facing a flank, and four M3 nylocs on top.
    At least half a millimetre of thread must show above each nut: see [the stack bolts](#the-stack-bolts).
13. **VTX:** slide its tray in from behind, under the clamp plate, and connect it.
14. **Canopy:** plug the camera in, lower the canopy over the stack, the motor wires under its four roots, and fix its
    nose with two M3 × 8 from below.
15. **Arms:** close the motor plugs and lay them flat on the arms. Set an M4 nyloc on the clamp plate over each outer
    hole, turn it until the shroud's pocket goes over it, press the shroud straight down over the canopy's tongue until
    its lips snap, and run the M4 × 20 in from below. The pocket keeps the nut from turning. Until then each arm hangs
    on one bolt: handle the frame with care.
16. **Tail pod:** feed the XT60 leads up through the pod's pocket, solder the socket to them above the roof, seat it
    and glue it against the pull of the plug. Connect GPS, receiver and video antenna. Lower the pod 8 mm behind its
    place, push it forward until the lip is under the floor and the cheeks are over the canopy's edge, and fix it with
    two M3 × 8 from below.
17. **Lid:** down through the canopy's roof, four M3 × 8 into the posts.
18. Check that nothing rattles, that the arms are tight, and that every motor turns the right way. **Props last.**

This order follows from the jobs that the model carries out, run backwards. The soldering, the plugs and the cables
are not in the model.

There are no torque figures here because none has been tested. Stop if a nut starts to turn in its printed pocket. Use
no liquid thread locker near the prints, it attacks PETG and ASA; that is what the patch screws and nylocs are for.
Check every screw again after the first flights.

> [!WARNING]
> Props off on the bench, always. Seven-inch props on 6S do not forgive. Charge and store LiPo and Li-ion packs in a
> fire-safe bag, never leave them charging unattended, and retire puffy ones. The VTX sits inside the tail pod: do not
> run it at full power on the ground. Check your local rules for long-range and beyond-line-of-sight flying before you
> go looking for the horizon.

## What is not proven

Nobody has built this version. The checks prove that the parts fit together as drawn and come apart again. They do not
prove these:

- **The arms' modes.** 191 Hz rests on assumed laminate constants and leaves out bolt preload, friction and damping.
  Tap-test the first arm in the finished frame.
- **One motion stays under the 175 Hz limit in the worst case.** If the body could not turn at all, as on a bench vice,
  the arms of one side against the other would swing at **166 Hz** (layers slipping, the most mass the checks allow).
  A body in the air turns with them: with its inertia added up from the parts, that motion lies at 229 Hz. The gate
  uses the free aircraft; 166 Hz is the lower bound, 12 % above the hover band.
- **The upward load.** 612 N is 12 N over its limit, by hand, with an assumed bearing strength, and a landing on one
  foot loads one arm with what the drop figures share among four.
- **The side load.** 2082 N is 82 N over its limit, by hand, with an assumed bearing strength. Pull one arm.
- **A crash.** There is no drop test and no figure for the boot's force or stroke.
- **The clips.** Pulling a shroud off takes about 41 N by a hand formula, with friction assumed. Not tested: fifty
  cycles, frost, summer heat. The force on the front stop's barbs and on the boot's hooks is not known either.
- **Plastic pockets that hold nuts and posts from turning:** tray and shroud have no torque test.
- **The camera's hold.** It hangs in the canopy, which hangs on two inserts at the nose. No pull-out or vibration test.
- **TPU over time:** the VTX tray's ears and the saddle's edge are pressed all the time and may take a set.
- **Glue and tape:** the XT60, both receiver antennas, the receiver and the saddle hang on them. The glue only has to
  take the pull of a plug or the weight of an antenna, but nobody has measured it in summer heat.
- **Bridges and first layers** are measured on the model, not on a printer. The canopy's sill and the boot's shelf
  are close to their limits.
- **The electronics' fit.** Envelopes, not drawings: motor plug, grommet heights, solder pads, antenna tubes, VTX.
- **Heat.** There is no thermal analysis of the VTX in the pod or of the ESC under the lid.
- **Radio:** receiver range with the antennas beside the pack, and the GPS above the VTX. The two receiver antennas
  stand 50 degrees apart, right at the roof's edge: further in the GPS or a finger at the plug is in their way.
- **Mass.** 3.5 g is left under the limit, from volumes and calculated screw masses. Weigh your parts. Prints with
  infill instead of solid walls will be lighter, and weaker.

## The checks

`griffin check` runs four groups, 144 checks in all: the carbon skeleton (25), the arms with shroud, boot, bolts and
stiffness (41), the whole aircraft with every joint, job, view, balance and print (75), and the lists you order from
(3). They take about 10 minutes of processor time, and longer on a busy machine, because every job is swept through the
whole aircraft.
The tests run all of them again and then break the frame on purpose: a print shifted into another, a screw too short,
a lock missing, a pack moved, a bridge too long. Each time the right check must fail.

The closest calls of the latest run: upward load 612 of 600 N, side load 2082 of 2000 N, frame mass 456.5 of
460 g, skeleton 268.5 of 270 g, lowest arm mode 191 of 175 Hz (190 with the most mass the checks allow), the deck's web 2.00 of 2.0 mm between its strap
slots, the boot's bridge 7.7 of 8 mm, the canopy's 11.6 of 12 mm, 5.9 of 6 % thin wall on `front_stop_long`.

### Checks that v2.0 replaced

Each line is a gate of v1.2 that measured something the frame no longer has, or measured it badly. The new one is in
`griffin check`, and a test makes it fail.

| Check | v1.2 | v2.0 | Why |
|---|---|---|---|
| Arm mode | first bending and twisting mode of a beam with a rigid root, at least 250 Hz | the lowest of four modes on a root spring: at least 10 % clear of the hover band **and** never below 175 Hz; twist still at least 250 Hz | The old figure was not real. The 3D study finds v1.2 at 131 Hz, not 253: v1.2 fails the new gate |
| Side load | the arm alone, reported, not gated | the arm's joint with bolts that may bend and tilt, at least 2000 N | the joint gives way before the arm |
| Upward load | the arm alone, reported, not gated | the arm's joint with its plates, holes and bolts that may bend and tilt, at least 600 N | the plates give way at about a third of what the bare arm takes |
| Tip load | counted into the mode | the same, and at most 10.5 g on a pad and 13 g along an arm | the mode is only as good as its load |
| Carbon and posts | at most 300 g | at most 270 g | tighter |
| The whole frame | not checked | at most 460 g, prints solid | new. It was 450 g until the arms' joint was made stronger |
| Arm cut files | front and rear arms, left ones turned over | one file for all four, symmetric, and its fibres along the arm | one spare arm fits every corner |
| A printed part is held | by a chain of screws to the carbon | by at least two screws, glue, or shapes that stop it in all six directions, and it may shake 0.15 mm at most | most prints have no screw any more |
| The glued battery pad | at least 2000 mm² of contact | the saddle, at least 1500 mm² (it has 1849) | the saddle is open over the lid's screws and window. The glue holds only the pad: the straps pull the pack onto the carbon |
| A printed part goes on | pulled back along one line in steps up to 48 mm | taken off step by step in a job of `griffin service`, on the whole aircraft, every 2 mm of its way | the same question, asked with everything else in place |
| Prints without supports | flat ceilings and overhangs by area, up to 9 % thin wall, a flat face of 20 mm² | the same with tighter limits, up to 6 % thin wall, 60 mm² on the bed, and every 0.2 mm layer: nothing starts in mid air, no bridge over 12 mm (TPU 8 mm) | an area hides how long a bridge is |
| Hole, thread, length, seat, head, key | every screw | the same, and no gap in a grip, no plastic in a structural grip, a lock on every thread, 4.5 mm of thread, half a millimetre of it past a second nut, a way to every nut, the video antenna's too | v1.2 had all five faults |
| What a job costs | 8 screws to a USB plug, 20 to an arm: reported | a limit on every job: 0 to a USB plug, 2 to an arm with its motor | a report stops nobody |
| The camera's view | 40 % hidden at 30 degrees: reported | no part of the frame or its gear in it at 20, 30 and 45 degrees, and the props' discs cross at most 18 % of the picture | the bull-bar is gone; props are seen on any true X, so their share is published |
| The skin is closed | not checked | seen from nine directions, and the tail pod from below as well: no opening into the canopy, the pod or the seams at the arms but the declared ones. Those are the camera, USB, tilt ports, roof lid, slots, the 0.5 mm seam to the tail pod, and on the pod the XT60's mouth, three antenna bores and four outlets | a slit beside each arm's root had gone unseen, and later a hole over the video antenna's nut |

**The limits on the arm's joint are the first plan's, 2000 and 600 N, judged by a stricter sum.** That plan's figures
left out that a bolt bends, and that the plates are narrowest at the stack bolts. For a while the limits were lowered to
1500 and 450 N to fit the joint; now
[the joint fits the limits](#the-joint-and-what-else-it-could-have-been). In the same sum v1.2's joint takes 1183 N
sideways and 571 N up and fails both. Stainless bolts or a thinner outer bolt fail both as well, and a test shows it.

## The Armor Line

Ten durable 7-inch frames. Griffin is the reference for v2.0, and [Eagle 7"](../eagle/README.md) is the second frame on
it. Four modules draw a frame and no other: `params.py`, `layout.py`, `body.py` (the canopy) and `tail.py` (the tail
pod). Everything else in `src/griffin/` knows no frame's name or measure, and a sibling uses it byte for byte: the arm,
the shroud, the boot, the trays, the joints, the jobs and the checks. `tests/test_shared.py` fails here and in the sibling
as soon as one of them differs. The arm model's root springs belong to one set of plates and arm angles: they stand in
`layout.py`, every frame needs its own study for them, and a test fails until it has one.

Griffin's closest siblings: [Badger 7"](../badger/README.md), [Vulcan 7"](../vulcan/README.md) and
[Mirage 7"](../mirage/README.md). The line grew out of the Shell Line code behind [Swift 7"](../swift/README.md).

## Rebuild it

Everything is generated from the Python in `src/griffin/`. From this directory, with the processor time each takes; a busy
machine needs up to twice as long:

```sh
uv sync --frozen
uv run --frozen griffin check        # all 144 checks: about 10 min
uv run --frozen griffin service      # only the jobs and the camera's view
uv run --frozen griffin analyse      # the arm study's tables
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen griffin export   # about 5 min
xvfb-run -a uv run --frozen griffin render                                          # pictures and GALLERY.md, 5 min
xvfb-run -a uv run --frozen pytest -q                                               # 19 to 24 min
```

`griffin all` runs them all but the tests. Without `FREECAD_APPRUN` the export still writes everything except the
`.FCStd` document. The two studies in `studies/` need a mesher and a solver that are not among the frame's
dependencies; the command is at the top of each file.

## Exports

```
exports/
  cnc/          arm, core, floor, clamp, deck: DXF (turned to the sheet's fibres), STEP and STL each
  print/        stl/, 3mf/, step/: the 10 printed parts, the way they lie on the bed
  assembly/     griffin_frame (carbon and posts), griffin_complete (with prints and screws): STEP and STL;
                Griffin-7inch.FCStd: 124 objects in four groups, frame, accessories, hardware and gear
  analysis/     studies.json, studies.txt (the arm study)
  renders/      hero and detail shots, fastening.png, cut_sheet.png, accessories.png, parts/
  GALLERY.md    every render with a caption
  manifest.json the numbers: motors, heights, weave, arm modes, masses, balance, every job, the hardware list,
                and every screw, trapped part and glued face
```

See [the gallery](exports/GALLERY.md) for every picture.

## Licence

Code (`src/`, `tests/`, `studies/`) is GPL-3.0-or-later ([LICENSE](../../LICENSE)). The design files and exports
(DXF, STEP, STL, 3MF, FCStd, renders) are CERN-OHL-S-2.0 ([LICENSE-HARDWARE](../../LICENSE-HARDWARE)).
Part of [frameworx](../../README.md): code in, carbon out.
