# Blizzard 7"

**A 7-inch orbiter in arctic white: a soft shell with the lens in one round port, a low snout, a tall fin at the tail, and
four identical 8 mm carbon arms underneath. An arm comes off with its motor after two screws, USB and the battery need no
tool, and no part of the frame stands in front of the camera.**

![Blizzard 7" without its electronics: the tall fin at the tail, the round port, the low snout](exports/renders/skin.png)

Blizzard is the orbiter of the [Armor Line](#the-armor-line): a white shuttle with a black belly, built for long, cold,
uneventful cruises to the horizon and back. The black belly is bare carbon. With **v2.0** it takes over the architecture
of [Griffin 7"](../griffin/README.md): the same arm, the same joint, the same shrouds, boots, trays, jobs and checks, byte
for byte. What is its own is the floor plate's outline, the canopy and the tail pod. No plate, arm or print of v1.2 fits
it, and the motors stand on 306 mm instead of 300.

`blizzard check` passes **144 of 144** checks and the test suite has **221 tests**. All of that is geometry and
arithmetic. **No Blizzard v2.0 has been cut, printed or flown yet:** read [what is not proven](#what-is-not-proven)
before you order carbon.

## At a glance

| | |
|---|---|
| Class | 7" long range, orbiter styling, part of the Armor Line |
| Layout | true X, wheelbase 306 mm |
| Props | 7" (177.8 mm), 38.6 mm between tips; the frame stays 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), slots for 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3, on real stack bolts (M3 × 35, black): 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2 mm floor, 8 mm core and four 8 mm arms, 4 mm clamp plate, four hex posts, 2 mm deck |
| Arms | one cut file, four times, the same as Griffin's; one M4 and one M3 bolt each |
| Lowest arm mode | **191 Hz** (layers slipping), hover band 126 to 148 Hz; limit 175 Hz and 10 % clear of the band |
| An arm's joint | **2082 N** sideways and **612 N** up at the motor, by hand, bolts free to tilt; limits 2000 and 600 N |
| Mass | **459.3 g** with prints solid and hardware (limit 460 g): carbon 261.7, posts 5.7, prints 142.4, screws 49.4 |
| Screws | 38 fitted: 36 bought, 2 come with the camera |
| Prints | 10 designs, 14 pieces on the aircraft, 2 spares, no supports |
| Camera | 22 mm wide, 20 to 45 degrees; 0 % of the picture hidden by the frame at 20, 30 and 45 degrees |
| Props in the picture | 16.8 % at 20 degrees, 14.3 % at 30, 6.7 % at 45; limit 18 % |
| Video | analog VTX (Rush Tank Max Solo class), one lollipop, raked 35° back |
| GPS | M10 class (25 × 25 × 8), flat inside the fin's foot; the pack covers 12.2 % of its sky above 10 degrees |
| Battery | 45 mm wide, 75 to 103 mm long, two 20 mm straps |
| Stance | four TPU boots, 16 mm under the floor plate, 13.8 mm under the lowest screw head |

## The shape

![From the side: the fin with its tip over the tail](exports/renders/complete_side.png)

- **The skin** is soft: the upright flanks roll into the flat roof over 13.8 mm of their 42.8,
  and every opening in the flanks, the nose and the tail is round or has round ends.
- **The nose.** The roof falls over the lens like an orbiter's windshield and runs out in a low, round snout, whose
  underside rises again ahead of the floor plate. The lens looks out of one round port, 27 mm wide and
  28 high; its rim lies on the windshield alone, ahead of the flat roof.
- **The fin.** The canopy's shoulder runs on along the tail and sweeps up to the rear, and a fin with hollow flanks grows
  out of it. Its level top is 19.2 mm above the canopy's roof; Griffin's pod ends 9.5 mm lower. The round tip overhangs the
  tail, and its underside runs parallel to the video antenna below it. The two receiver antennas rise from the fin's flanks.
  In plan the tail closes like a drop.
- **The outline, measured.** It differs from Griffin's in the side view and in the top view, **and not from the front,
  from behind or from a rear three-quarter:** there arms, motors, pack and antennas, which are Griffin's, make the
  outline, and only the form inside it and the colour tell the two apart. The most by which the whole aircraft leaves
  Griffin's outline, props left out:

  | Seen from | mm |
  |---|---:|
  | the side | 12.4 |
  | above | 6.4 |
  | the front, three-quarter and high | 9.7, on 1.7 % of the picture's outline area |
  | the front, three-quarter and low | 1.2 |
  | behind, three-quarter | 1.2 |
  | straight ahead or straight behind | 0.4 |

  The canopy and the tail pod by themselves leave Griffin's side view by 15.7 mm at the tail and Eagle's by 34.9. Tests
  hold the side view to at least 8 mm, with and without the gear. The snout is the smaller difference, 6.6 mm from
  Griffin's nose, and from straight aside the front motors hide it.
- **The colours** are arctic white with one stroke of vermilion, the battery's front stop.

The windshield's slope is set by the camera and by the printer: it stays outside the picture at every tilt, and it falls
by at least 45 degrees because the canopy prints on its roof.

![Assembled, from the front](exports/renders/hero.png)

![The nose: no part of the frame in front of the camera](exports/renders/nose.png)

## What changed in v2.0

| | v1.2 | v2.0 |
|---|---:|---:|
| Wheelbase | 300 mm | 306 mm |
| Arms | two pairs, three screws each | four, one cut file, 2 screws each |
| Floor plate | 2.5 mm | 2 mm, under a 4 mm clamp plate |
| Carbon | 278.1 g | **261.7 g** |
| Prints, solid, with the spares | 185.4 g | **150.1 g** |
| Hardware, posts included in v2.0 | 69.1 g, and 7.5 g of standoffs | **55.1 g** |
| Screws fitted | 70 | **38**, the camera's own 2 included |
| Lowest arm mode | 262 Hz, on a rigid root | **190 Hz** at the most the checks allow on an arm, from a 3D study with slipping layers |
| Belly over the ground | 14.0 mm | 13.8 mm |

v1.2's 262 Hz is not comparable: it came from the same kind of sum, a beam with a rigid root, that promised Griffin v1.2
253 Hz where a 3D study found 131. In that sum this frame's arm would have 305 Hz. v1.2 of Blizzard itself was never
studied in 3D.

What got **worse**: the floor plate is 2 mm instead of 2.5, the belly tub and the four landing skids are gone (the
belly is bare carbon, each boot is bumper and foot in one), and a 19 mm camera has no shims.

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
| GPS | snaps into the pod over two lips |
| VTX, capacitor | cable ties to their trays |
| Receiver | double-sided foam tape in the pod |
| XT60, receiver antennas | their pocket and bores in the pod, and **hot glue** |

![Every screw, in orange, through the ghosted skin](exports/renders/fastening.png)

## Service

Each job is carried out on the model, step by step on the whole aircraft: the key reaches the screw, nothing still
holds the part, its way out is clear every 2 mm. The count is a limit in `blizzard check`, not a report.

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

The GPS leaves the pod only after the video antenna's socket, tilted, the way it went in
([step 6](#assembly)). That way is carried out in the tests and is not one of the jobs above.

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

They are M3 × 35 because the battery straps run right over them. The FC's upper grommet may end **12.5 mm above the nut on
the clamp plate** at most, and that is what is drawn. If your boards and grommets are taller, press thinner grommets in;
do not fit a longer bolt. [Griffin's page](../griffin/README.md#the-stack-bolts) has the whole sum.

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
3.2 to 7.7 mm behind the middle of the four motors and at most 4.0 mm from the props' plane, inside
the limit of 10 mm; the masses of the electronics in that sum are assumed. The stop's front slots are closed by a 0.4 mm
skin. If you fly one of the two longest packs, cut it out with a knife, and with it the equally thin skin on the inside of
the two camera cheeks, where the stop's barbs go.

## The arms

One arm fits every corner, and it is Griffin's: a spare serves both frames. Its fibres run along it, and floor, core and
clamp plate are cut with theirs along the arms too.

A two-bolt sandwich is soft at the root, so the arm model has a spring there. Its stiffness belongs to one set of plates,
so Blizzard has a 3D study of its own ([`studies/arm_fea.py`](studies/arm_fea.py)): the right half of the frame, a front and
a rear arm with half of every plate.

| Arms | Layers | k up, N/mm | Flex in the root | First mode |
|---|---|---:|---:|---:|
| in phase | slip | 150.6 | 59 % | 199 Hz |
| in phase | bonded | 194.0 | 47 % | 225 Hz |
| **one diagonal pair against the other** | **slip** | **138.7** | **62 %** | **191 Hz** |
| one diagonal pair against the other | bonded | 179.8 | 51 % | 217 Hz |

"Slip" ties the layers only round their bolts, "bonded" over their whole faces; a real joint lies between the two. The
lowest of the four is the gate. From `exports/analysis/studies.txt`:

- **The load** is what is really there: 76.0 g on the pad (motor, prop, nut, boot, screws) and 12.9 g along the arm. With
  the most the checks allow, 10.5 g besides motor and prop and 13 g along the arm, the lowest mode is 190 Hz.
- **The hover band**, once per revolution, is 126 to 148 Hz for this frame, with an assumed thrust coefficient of 0.12 to
  0.15. The lowest mode is 29 % above it.
- **In a fast cruise the props pass through the arms' modes,** as on any 7" frame of this mass. The flight controller's
  RPM filter is part of this build, not an option.
- **Twist** is 266 Hz, on a root fitted to the same study.
- **Up**, the plates give way where the stack bolts' holes narrow them, at 612 to 666 N, and the outer bolt starts to give
  at 269 to 324 N (bearing strength 300 MPa, assumed). In a flat landing on all four feet, with nothing but the arms to
  bend, that is a drop of 75 to 108 mm until the outer bolt starts to give, and 386 to 458 mm until the joint is used up.
- **Sideways**, the joint takes 2082 to 2438 N. In both, the lower figure is with bolts free to tilt, the higher one with
  heads that stay square; the lower one is the gate.
- **Stainless arm bolts are too soft.** Order class 10.9 or better.

The joint is Griffin's, bolt for bolt. Which others were weighed against it is on
[Griffin's page](../griffin/README.md#the-joint-and-what-else-it-could-have-been).

## What to order

### Carbon (`exports/cnc/`)

| File | Thickness | Qty | Mass each |
|---|---:|---:|---:|
| `arm_8mm_x4_weave0` | 8 mm | 4 | 36.1 g |
| `core_8mm_x1_weave0` | 8 mm | 1 | 14.7 g |
| `floor_2mm_x1_weave0` | 2 mm | 1 | 40.7 g |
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

Also: contact adhesive or 3M VHB for the saddle, double-sided foam tape, hot glue. The 459.3 g do not include the
ties, straps, tape and glue, the camera's own screws, or the shim and the second front stop. Black means black oxide
or black zinc. For the arm bolts the class matters and not the colour: 10.9 or better, never stainless. For the other
screws plain steel does the same work.

### Prints (`exports/print/`)

The files lie the right way up. **No supports anywhere.** Two materials: PETG or ASA, and TPU 95A.

| Part | Material | Qty | Mass each, solid | On the bed | Longest bridge (limit) |
|---|---|---:|---:|---|---:|
| `canopy` | PETG/ASA | 1 | 39.6 g | roof down | 8.9 mm (12) |
| `tail_pod` | PETG/ASA | 1 | 26.3 g | roof down | 8.7 mm (12) |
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
- **The canopy** is the largest print: 118 × 146 × 43 mm, on its roof with the snout's underside on top. **The tail
  pod** stands 64 mm high on the fin's level top. The boot's shelf is 0.3 mm under its limit.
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
6. **Tail pod, the GPS first,** while the pod is still empty: straight up it does not go in. Tilt its front edge down
   by a good 20 degrees and bring it up just ahead of the video antenna's boss. Once its rear edge is above the boss,
   slide it back over it, then swing the front edge up until the GPS snaps over the two lips. It comes out the same way,
   and only while the antenna's socket is not in. Then the receiver on foam tape on the right flank, and the SMA socket
   through the tail's wall, its nut outside. The two receiver antennas through their bores, each with a drop of hot
   glue inside.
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
  A body in the air turns with them: with its inertia added up from the parts, that motion lies at 228 Hz. The gate
  uses the free aircraft; 166 Hz is the lower bound, 12 % above the hover band.
- **The upward load.** 612 N is 12 N over its limit, by hand, with an assumed bearing strength, and a landing on one
  foot loads one arm with what the drop figures share among four.
- **The side load.** 2082 N is 82 N over its limit, by hand, with an assumed bearing strength. Pull one arm.
- **The snout** is the canopy's own wall, 1.6 mm thick, and nobody has run it into anything. **Against a wall it does not
  touch first:** the discs of the front props reach 111 mm further forward and the front boots 41 mm. A branch or a post
  that passes between the props meets it, and there is no load figure for that.
- **The fin** stands 19.2 mm over the canopy's roof on walls of 1.4 mm. Nobody has dropped the aircraft on it, and what
  it does to the airflow behind the pack is not known.
- **The tail pod's thin places.** The walls of the XT60's pocket and beside the GPS are 1.2 mm thick, the pack's rear
  stop 2.2 mm. Nobody has loaded them.
- **A crash.** There is no drop test and no figure for the boot's force or stroke.
- **The GPS' clip.** Its way in is clear on the model but for the two lips, which hold it by 0.4 mm on each side. How hard
  it snaps, and how it feels to do that inside the pod, nobody has tried.
- **The clips.** Pulling a shroud off takes about 41 N by a hand formula, with friction assumed. Not tested: fifty
  cycles, frost, summer heat. The force on the front stop's barbs and on the boot's hooks is not known either.
- **Plastic pockets that hold nuts and posts from turning:** tray and shroud have no torque test.
- **The camera's hold.** It hangs in the canopy, which hangs on two inserts at the nose. No pull-out or vibration test.
- **TPU over time:** the VTX tray's ears and the saddle's edge are pressed all the time and may take a set.
- **Glue and tape:** the XT60, both receiver antennas, the receiver and the saddle hang on them. The glue only has to
  take the pull of a plug or the weight of an antenna, but nobody has measured it in summer heat.
- **Bridges and first layers** are measured on the model, not on a printer. The boot's shelf is close to its limit.
- **The electronics' fit.** Envelopes, not drawings: motor plug, grommet heights, solder pads, antenna tubes, VTX.
- **Heat.** There is no thermal analysis of the VTX in the pod or of the ESC under the lid.
- **Radio:** receiver range with the antennas beside the pack, and the GPS above the VTX. The two receiver antennas
  stand 50 degrees apart.
- **Mass.** 0.7 g are left under the limit of 460 g, from volumes and calculated screw masses. Weigh your parts. Prints with
  infill instead of solid walls will be lighter, and weaker.

## The checks

`blizzard check` runs four groups, 144 checks in all: the carbon skeleton (25), the arms with shroud, boot, bolts and
stiffness (41), the whole aircraft with every joint, job, view, balance and print (75), and the lists you order from
(3). They are Griffin's checks with Griffin's limits. They take about 10 minutes of processor time. The tests run all of
them again and then break the frame on purpose. Each time the right check must fail.

The closest calls of the latest run: frame mass 459.3 of 460 g, skeleton 267.5 of 270 g, upward load 612 of 600 N, side
load 2082 of 2000 N, lowest arm mode 191 of 175 Hz (190 with the most mass the checks allow), the deck's web 2.00 of
2.0 mm between its strap slots, the boot's bridge 7.7 of 8 mm, 5.9 of 6 % thin wall on `front_stop_long`, the GPS' sky
12.2 of 13 %, the balance with the short pack 7.7 of 10 mm, the props'
discs in the camera's picture 16.8 of 18 %.

What each check replaced since v1.2 is on [Griffin's page](../griffin/README.md#checks-that-v20-replaced).

## The Armor Line

Ten durable 7-inch frames. [Griffin 7"](../griffin/README.md) holds the master of everything the frames on v2.0 share.
Four modules draw this frame and no other: `params.py`, `layout.py` (with the root springs of its own arm study),
`body.py` (the canopy) and `tail.py` (the tail pod). The other modules in `src/blizzard/` are Griffin's, byte for byte, and
`tests/test_shared.py` fails in both frames when they are not. Closest siblings: [Griffin 7"](../griffin/README.md) and
[Badger 7"](../badger/README.md), on the same true X.

## Rebuild it

Everything is generated from the Python in `src/blizzard/`. From this directory:

```sh
uv sync --frozen
uv run --frozen blizzard check          # all 144 checks: about 10 min
uv run --frozen blizzard service        # only the jobs and the camera's view
uv run --frozen blizzard analyse        # the arm study's tables
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen blizzard export
xvfb-run -a uv run --frozen blizzard render                                          # pictures and GALLERY.md
xvfb-run -a uv run --frozen pytest -q                                              # about 20 min
```

`blizzard all` runs them all but the tests. Without `FREECAD_APPRUN` the export still writes everything except the `.FCStd`
document. The two studies in `studies/` need a mesher and a solver that are not among the frame's dependencies; the
command is at the top of each file.

## Exports

```
exports/
  cnc/          arm, core, floor, clamp, deck: DXF (turned to the sheet's fibres), STEP and STL each
  print/        stl/, 3mf/, step/: the 10 printed parts, the way they lie on the bed
  assembly/     blizzard_frame (carbon and posts), blizzard_complete (with prints and screws): STEP and STL;
                Blizzard-7inch.FCStd: 124 objects in four groups, frame, accessories, hardware and gear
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
