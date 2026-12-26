# Eagle 7"

**A 7-inch stealth deadcat in graphite: a level brow that ends in a hook, a long beak below it, a tail that falls away at
45 degrees, and four identical 8 mm carbon arms underneath. The front motors stand wide of the picture, an arm comes off
with its motor after two screws, and no part of the frame stands in front of the camera.**

![Eagle 7", assembled, from the front](exports/renders/hero.png)

Eagle is the deadcat of the [Armor Line](#the-armor-line). With **v2.0** it leaves the one-piece unibody plate behind and
takes over the architecture of [Griffin 7"](../griffin/README.md): the same arm, the same joint, the same shrouds, boots,
trays, jobs and checks, byte for byte. What is its own is the stance, the plates, the canopy and the tail. No plate or
print of v1.2 fits it.

`eagle check` passes **143 of 143** checks and the test suite has **207 tests**. All of that is geometry and
arithmetic. **No Eagle v2.0 has been cut, printed or flown yet:** read [what is not proven](#what-is-not-proven) before
you order carbon.

## At a glance

| | |
|---|---|
| Class | 7" long range deadcat, stealth styling, part of the Armor Line |
| Layout | deadcat: front motors at ±118.7 / +96.6 mm, rear motors at ±105.9 / -110.4 mm; all four 153 mm from the centre, 305.4 mm motor to motor across the diagonal |
| Arm angles | 39.1 degrees in front, 46.2 behind, from the line across the frame |
| Props | 7" (177.8 mm), 29.6 mm between tips; the frame stays 2.5 mm outside every disc |
| Motors | 2806.5 / 2807 (34 mm bell), slots for 16 × 16 and 19 × 19 M3, on M3 × 12 |
| Stack | 30.5 × 30.5 M3, on real stack bolts (M3 × 35, black): 4-in-1 ESC 46 × 44.5 and FC 42 × 40 |
| Skeleton | 2 mm floor, 8 mm core and four 8 mm arms, 4 mm clamp plate, four hex posts, 2 mm deck |
| Arms | one cut file, four times, the same as Griffin's; one M4 and one M3 bolt each |
| Lowest arm mode | **191 Hz** (layers slipping), hover band 125 to 147 Hz; limit 175 Hz and 10 % clear of the band |
| An arm's joint | **2082 N** sideways and **612 N** up at the motor, by hand, bolts free to tilt; limits 2000 and 600 N |
| Mass | **459.9 g** with prints solid and hardware (limit 460 g): carbon 263.6, posts 5.7, prints 141.1, screws 49.4 |
| Screws | 38 fitted: 36 bought, 2 come with the camera |
| Prints | 10 designs, 14 pieces on the aircraft, 2 spares, no supports |
| Camera | 22 mm wide, 20 to 45 degrees; 0 % of the picture hidden by the frame at 20, 30 and 45 degrees |
| Props in the picture | 9.3 % at 20 degrees, 8.4 % at 30, 2.2 % at 45 (Griffin's true X: 15, 13 and 4.5 %) |
| Video | analog VTX (Rush Tank Max Solo class), one lollipop, raked 45° back; no GPS |
| Battery | 45 mm wide, 75 to 103 mm long, two **16 mm** straps |

## The shape

![From the side](exports/renders/complete_side.png)

- **The hooked brow.** The roof's edges run level and straight out past the lens and end in two pointed brows. Under their
  tips the front edge turns back 4.5 mm and then sweeps down to the beak. From the side the hook stands in the open above
  the front motors, up to 14.7 mm outside Griffin's nose.
- **The beak.** Between the brows a trough falls away under the lens to a long beak, 13.5 mm ahead of the brows' tips. It
  shows from the front and from above. **From straight abeam the front motors and their boots hide it.**
- **The falling tail.** The pod is level only round the XT60. Behind it the roof falls at 45 degrees, straight through the
  canopy's own roof line, to a low, narrow tail. The video antenna stands square on that slope, the two receiver antennas
  come out of it on either side. In the side view it lies up to 19.2 mm inside Griffin's tail. A test holds this figure
  and the brow's to at least 8 mm, and counts only what the arms, motors, boots and shrouds leave in sight.
- **The facets.** One flat facet on each flank leans from a low chine to the roof. The shadow line under the pod's upper
  tier runs on from the roof's edge.
- **The colours** are graphite with one stroke of gold, the battery's front stop.

The camera sets how far the brows reach and how far apart they stand: they end just outside its picture at every tilt.

![The nose: no part of the frame in front of the camera](exports/renders/nose.png)

## What changed in v2.0

| | v1.2 | v2.0 |
|---|---:|---:|
| Arms | one 8 mm plate, all four in one piece | four, one cut file, 2 screws each |
| Carbon | 304.5 g | **263.6 g** |
| Prints, solid, with the spares | 171.5 g | **148.7 g** |
| Screws fitted | 70 | **38**, the camera's own 2 included |
| Lowest arm mode | 251 Hz, on a rigid root | **190 Hz** at the most the checks allow on an arm, from a 3D study with slipping layers |
| Belly over the ground | 18.2 mm | 13.8 mm |

v1.2's 251 Hz is not comparable: it came from the same kind of sum, a beam with a rigid root, that promised Griffin v1.2
253 Hz where a 3D study found 131. In that sum this frame's arm would have 305 Hz. v1.2 of Eagle itself was never
studied in 3D.

What got **worse**: the belly sits lower, the frame has no V-fins and no landing claws any more (each boot is bumper and
foot in one), and a 19 mm camera has no shims.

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

**The tail pod** carries everything that listens or plugs in: XT60 facing up behind the pack, receiver, both its antennas
and the video antenna. The VTX lies under it on the floor plate, over an inlet, with four outlets behind.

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
| Saddle | contact adhesive or 3M VHB, 2092 mm² of contact |
| Camera | its own 2 screws, M2 × 6, through the canopy's cheeks |
| VTX, capacitor | cable ties to their trays |
| Receiver | double-sided foam tape in the pod |
| XT60, receiver antennas | their pocket and bores in the pod, and **hot glue** |

![Every screw, in gold, through the ghosted skin](exports/renders/fastening.png)

## Service

Each job is carried out on the model, step by step on the whole aircraft: the key reaches the screw, nothing still
holds the part, its way out is clear every 2 mm. The count is a limit in `eagle check`, not a report.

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
| Tail pod off: receiver, antennas, XT60 | 2 | battery off, 3 more plugs | 2.0 |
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
| VTX | 25 × 41 × 12 | Rush Tank Max Solo class, a class size and not a drawing |
| Video antenna | SMA, stem 30, head Ø26 × 12 | one lollipop, raked 45° back; its nut sits in the open and a socket up to 12 mm across reaches it |
| Camera | 22 wide, lens Ø14 | a 19 mm camera has no shims in this version |
| XT60 | 16.4 × 8.6 × 16.5 | with a finger's room on both sides of the plug |

Not modelled: the coax to the camera and to the SMA, and the thin leads of receiver and capacitor.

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
between 1.9 mm behind and 2.6 mm ahead of the middle of the four motors, and at most 4.4 mm from the props' plane, inside
the limit of 10 mm; the masses of the electronics in that sum are assumed. The stop's front slots are closed by a 0.4 mm
skin. If you fly one of the two longest packs, cut it out with a knife, and with it the equally thin skin on the inside of
the two camera cheeks, where the stop's barbs go.

The straps are **16 mm wide**, not 20: the wide front arms put their posts where a wider slot would run.

## The arms

One arm fits every corner, and it is Griffin's: a spare serves both frames. The four cannot all lie along fibres that are
square to each other. Floor, core and clamp plate are cut with theirs at 45 degrees, **5.9 degrees off the front arms and
1.2 off the rear ones**; the limit is 7.

A two-bolt sandwich is soft at the root, so the arm model has a spring there. Its stiffness belongs to one set of plates
and angles, so Eagle has a 3D study of its own ([`studies/arm_fea.py`](studies/arm_fea.py)): the right half of the frame,
a front and a rear arm with half of every plate. Run on Griffin with the same mesh size, that half model gives the figures
of Griffin's published quarter model within 0.2 Hz for the gating motions.

| Arms | Layers | k up, N/mm | Flex in the root | First mode |
|---|---|---:|---:|---:|
| in phase | slip | 149.1 | 59 % | 198 Hz |
| in phase | bonded | 191.3 | 48 % | 223 Hz |
| **one diagonal pair against the other** | **slip** | **139.1** | **62 %** | **191 Hz** |
| one diagonal pair against the other | bonded | 179.1 | 51 % | 216 Hz |

"Slip" ties the layers only round their bolts, "bonded" over their whole faces; a real joint lies between the two. The
lowest of the four is the gate. From `exports/analysis/studies.txt`:

- **The load** is what is really there: 76.0 g on the pad (motor, prop, nut, boot, screws) and 12.9 g along the arm. With
  the most the checks allow, 10.5 g besides motor and prop and 13 g along the arm, the lowest mode is 190 Hz.
- **The hover band**, once per revolution, is 125 to 147 Hz for this frame, with an assumed thrust coefficient of 0.12 to
  0.15. The lowest mode is 30 % above it.
- **In a fast cruise the props pass through the arms' modes,** as on any 7" frame of this mass. The flight controller's
  RPM filter is part of this build, not an option.
- **Twist** is 268 Hz, on a root fitted to the same study.
- **Up**, the plates give way where the stack bolts' holes narrow them, at 612 to 666 N, and the outer bolt starts to give
  at 270 to 325 N (bearing strength 300 MPa, assumed). In a flat landing on all four feet, with nothing but the arms to
  bend, that is a drop of 77 to 111 mm until the outer bolt starts to give, and 394 to 468 mm until the joint is used up.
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
| `floor_2mm_x1_weave0` | 2 mm | 1 | 41.8 g |
| `clamp_4mm_x1_weave0` | 4 mm | 1 | 52.2 g |
| `deck_2mm_x1_weave0` | 2 mm | 1 | 10.5 g |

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
| Battery strap, **16 mm wide** | 2 | - | through the deck |

Also: contact adhesive or 3M VHB for the saddle, double-sided foam tape, hot glue. The 459.9 g do not include the
ties, straps, tape and glue, the camera's own screws, or the shim and the second front stop. Black means black oxide
or black zinc. For the arm bolts the class matters and not the colour: 10.9 or better, never stainless. For the other
screws plain steel does the same work.

### Prints (`exports/print/`)

The files lie the right way up. **No supports anywhere.** Two materials: PETG or ASA, and TPU 95A.

| Part | Material | Qty | Mass each, solid | On the bed | Longest bridge (limit) |
|---|---|---:|---:|---|---:|
| `canopy` | PETG/ASA | 1 | 43.3 g | roof down | 11.1 mm (12) |
| `tail_pod` | PETG/ASA | 1 | 20.8 g | roof down | 8.7 mm (12) |
| `shroud` | PETG/ASA | 4 | 8.0 g | standing on its root end | 4.3 mm (12) |
| `tray` | PETG/ASA | 1 | 3.3 g | flat | none (12) |
| `boot` | TPU 95A | 4 | 6.4 g | foot down | 7.7 mm (8) |
| `saddle` | TPU 95A | 1 | 9.9 g | flat | none (8) |
| `vtx_tray` | TPU 95A | 1 | 2.7 g | flat | 3.4 mm (8) |
| `front_stop` | TPU 95A | 1 | 3.5 g | standing on one end, **with a brim** | none (8) |
| `front_stop_long` | TPU 95A | 1, spare | 3.5 g | standing on one end, **with a brim** | none (8) |
| `front_shim` | TPU 95A | 1, spare | 4.1 g | standing on one end | none (8) |

![Every printed part](exports/renders/accessories.png)

## Printing and cutting notes

- **Print one shroud, one boot and one front stop first.** They are the parts whose fit nobody has felt yet. Clip the
  shroud on an arm, pull it off again, swing the boot on and off, then print the rest.
- **The canopy** is the largest print: 126 × 154 × 43 mm, printed on its roof with the beak standing free.
  Its longest bridge is 0.9 mm under the limit. The boot's shelf is 0.3 mm under its own.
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
6. **Tail pod:** receiver on foam tape on the right flank. The SMA socket through the falling roof, its nut outside. The
   two receiver antennas through their bores, each with a drop of hot glue inside.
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
    and glue it against the pull of the plug. Connect receiver and video antenna. Lower the pod 8 mm behind its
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
  the two nose arms against the two tail arms would swing at **167 Hz** (layers slipping, the most mass the checks allow).
  A body in the air turns with them: with its inertia added up from the parts, that motion lies at 226 Hz. The gate
  uses the free aircraft; 167 Hz is the lower bound, 14 % above the hover band.
- **The upward load.** 612 N is 12 N over its limit, by hand, with an assumed bearing strength, and a landing on one
  foot loads one arm with what the drop figures share among four.
- **The side load.** 2082 N is 82 N over its limit, by hand, with an assumed bearing strength. Pull one arm.
- **The beak and the brows.** The beak is a 1.6 mm shell that stands 10 mm further out than the floor plate. It touches a
  wall first. The brows' tips stand free beside the lens and are 1.6 mm wide at the end. There is no crash test of either.
- **A crash.** There is no drop test and no figure for the boot's force or stroke.
- **The clips.** Pulling a shroud off takes about 41 N by a hand formula, with friction assumed. Not tested: fifty
  cycles, frost, summer heat. The force on the front stop's barbs and on the boot's hooks is not known either.
- **Plastic pockets that hold nuts and posts from turning:** tray and shroud have no torque test.
- **The camera's hold.** It hangs in the canopy, which hangs on two inserts at the nose. No pull-out or vibration test.
- **TPU over time:** the VTX tray's ears and the saddle's edge are pressed all the time and may take a set.
- **Glue and tape:** the XT60, both receiver antennas, the receiver and the saddle hang on them. The glue only has to
  take the pull of a plug or the weight of an antenna, but nobody has measured it in summer heat.
- **Bridges and first layers** are measured on the model, not on a printer. The canopy's longest bridge and the
  boot's shelf are close to their limits.
- **The electronics' fit.** Envelopes, not drawings: motor plug, grommet heights, solder pads, antenna tubes, VTX.
- **Heat.** There is no thermal analysis of the VTX in the pod or of the ESC under the lid.
- **Radio:** receiver range with the antennas behind the pack and beside the video antenna. The two receiver antennas
  stand 50 degrees apart.
- **Mass.** 0.1 g is left under the limit, from volumes and calculated screw masses. Weigh your parts. Prints with
  infill instead of solid walls will be lighter, and weaker.

## The checks

`eagle check` runs four groups, 143 checks in all: the carbon skeleton (25), the arms with shroud, boot, bolts and
stiffness (41), the whole aircraft with every joint, job, view, balance and print (74), and the lists you order from (3).
They are Griffin's checks, with its limits; the 144th there is the GPS' sky, and Eagle has no GPS. They take about 7
minutes. The tests run all of them again and then break the frame on purpose. Each time the right check must fail.

The closest calls of the latest run: frame mass 459.9 of 460 g, skeleton 269.4 of 270 g, upward load 612 of 600 N, side
load 2082 of 2000 N, lowest arm mode 191 of 175 Hz (190 with the most mass the checks allow), the deck's web 2.00 of
2.0 mm beside its strap slots, the core's 2.20, fibres 5.9 of 7 degrees off an arm, the boot's bridge 7.7 of 8 mm, the
canopy's 11.1 of 12 mm, 5.9 of 6 % thin wall on `front_stop_long`.

What each check replaced since v1.2 is on [Griffin's page](../griffin/README.md#checks-that-v20-replaced).

## The Armor Line

Ten durable 7-inch frames. Eagle is the second on v2.0, after [Griffin 7"](../griffin/README.md), which holds the master
of everything the two share. Four modules draw this frame and no other: `params.py`, `layout.py` (with the root springs
of its own arm study), `body.py` (the canopy) and `tail.py` (the tail pod). The other modules in `src/eagle/` are Griffin's,
byte for byte, and `tests/test_shared.py` fails in both frames when they are not.

## Rebuild it

Everything is generated from the Python in `src/eagle/`. From this directory:

```sh
uv sync --frozen
uv run --frozen eagle check          # all 143 checks: about 7 min
uv run --frozen eagle service        # only the jobs and the camera's view
uv run --frozen eagle analyse        # the arm study's tables
FREECAD_APPRUN=/path/to/FreeCAD/AppRun xvfb-run -a uv run --frozen eagle export
xvfb-run -a uv run --frozen eagle render                                          # pictures and GALLERY.md
xvfb-run -a uv run --frozen pytest -q                                             # about 15 min
```

`eagle all` runs them all but the tests. Without `FREECAD_APPRUN` the export still writes everything except the `.FCStd`
document. The two studies in `studies/` need a mesher and a solver that are not among the frame's dependencies; the
command is at the top of each file.

## Exports

```
exports/
  cnc/          arm, core, floor, clamp, deck: DXF (turned to the sheet's fibres), STEP and STL each
  print/        stl/, 3mf/, step/: the 10 printed parts, the way they lie on the bed
  assembly/     eagle_frame (carbon and posts), eagle_complete (with prints and screws): STEP and STL;
                Eagle-7inch.FCStd: 123 objects in four groups, frame, accessories, hardware and gear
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
