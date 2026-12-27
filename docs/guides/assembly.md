# Assembly

How a frameworx frame goes together: where the hardware list lives, the build order for each construction (clad skeleton, armored body, open sandwich, sandwich floor, box beam, printed unibody), and a bench checklist before the first battery.

> [!CAUTION]
> **Props off on the bench. Always.** Fit them at the field, after the quad is configured and you mean to fly. Everything else on this page can be undone; a prop strike cannot. See [Safety](../project/safety.md).

## Before you start

You need four things, and every frame lists them:

| What | Where to find it |
|---|---|
| Carbon parts | the cut list in the frame README, or [Carbon cutting](carbon-cutting.md#cut-lists) |
| Printed parts | `exports/print/`, see [3D printing](3d-printing.md) |
| Standoffs, screws, nuts | engine frames: `exports/manifest.json` under `bom`, also in the README's "Hardware" table. Shell and Armor Line: `exports/manifest.json` under `hardware`, and the README's "Hardware" table. Specials: the README's assembly section |
| The pictures | `exports/renders/frame_exploded.png` (the stack-up), `exports/renders/installed/` (each printed part in place, where a frame renders them) |

> [!TIP]
> Open `exports/assembly/<slug>_complete.step` (or the `.FCStd`) next to you. Every part is where it goes, and you can hide things to see behind them. That beats any drawing.

### Screws: read the "where" column

Screw lengths are chosen for each joint, and the bill of materials says why. Three examples from the manifests:

- **Motor screws follow the arm.** Stinger's 5 mm arm takes M3 x 8. Dart's 6 mm arm takes M3 x 10, because "M3 x 8 leaves only 2 mm in the motor". The 8 mm arms of Orb, Tigerbee LR and the Armor Line take M3 x 12 and Raptor's 10 mm arms M3 x 14, which puts 4 mm of thread in the motor. In every case: **check your motor's thread depth** before you tighten. A screw that bottoms out on a winding ruins a motor.
- **Accessories change lengths.** Dart's outer arm bolts are M3 x 18 through the feet, each foot with a metal sleeve and a washer so that no TPU sits in the clamp. Orb's inner arm bolts are M3 x 22 through the cargo plate, M3 x 18 without it. The code works the lengths out from the joints, and the bill of materials reads the same numbers.
- **Stack bolts come with the stack.** M3 x 30 through the 9.5 mm floor on the 5" engine frames; M3 x 35 through the 11.5 mm floor on Orb and through Raptor's 14.5 mm of floor, core and clamp plate.

## Clad skeleton: the Shell Line

The order matters, because some screws and wires disappear once a shell goes on. This is Swift's, shortened; Pebble, Pearl, Droplet and Stingray follow the same pattern, and each README has its own:

1. **The holders.** A nyloc nut into each pocket of the camera cradle and the VTX tray, then both, and the capacitor cradle, onto the plate from below.
2. **The stack.** Solder the battery lead to the ESC first, with **no XT60 on it yet**. Four M3 x 28 bolts up through the plate, each locked with a thin nut. Grommets, ESC, washers, FC, shims until the pile has the height the README gives. Four hex standoffs on top with a drop of threadlocker: the deck sits on them.
3. The capacitor into its cradle, the VTX into its tray. The camera into its cradle; **the side screws go in now** (with the two shims for a 19 mm camera).
4. **The motors.** The lower sleeve and the foot under the arm, the motor on top, four screws with washers up through foot and plate. Sleeve A goes on the front right and rear left arms, B on the other two.
5. Swift's and Stingray's legs or boots.
6. **The belly:** four M3 x 12 from below, into the waiting nuts. The belly pad clips in, without glue.
7. Swift's light pipe and LED strip. The USB plugs into their windows. The SMA pigtail through the boss in the tail, the receiver antennas into their tubes.
8. **From above:** the top sleeves over the wires, the cups (two M2 screws each, into the foot), the top shell. The battery lead through the grommet in the deck's slot, the deck onto the standoffs with four M3 x 5. **Solder the XT60 on last:** it does not pass the slot.
9. The mat onto the deck, the pack on the mat, two straps.
10. After two or three packs, tighten the motor screws again. They clamp a printed floor, and plastic settles.

> [!WARNING]
> The stack's clamp depends on your boards. If they are thinner or thicker than the modelled ones, the pile of shims changes, and with it whether the deck clamps at all. The README's section "The clamp depends on your boards" gives the heights.

## Armored body: the Armor Line

All ten frames share one build order, because they share everything but the canopy and the tail pod. Shortened from [Griffin's README](../../frames/griffin/README.md#assembly), which has the full text:

**On the bench**

1. Press four M3 x 5.7 inserts from below: two into the canopy's nose, two into the tail pod.
2. Glue the saddle to the deck and thread both battery straps through it. Lay the capacitor in the stack tray and tie it down.
3. Solder the capacitor, the XT60 leads and one half of a three-way plug on each motor output to the ESC; the other halves go on the motors.
4. Hang the camera in the canopy on its own two screws and set the tilt. Clip the front stop into the roof.
5. Fit the tail pod with GPS (where the frame has one), receiver, antennas and the SMA socket. Tie the VTX into its tray.

**The skeleton**

6. The core and the four arms on the floor plate, the clamp plate on top. The four arms are the same part: any arm fits any corner.
7. Four M3 x 35 up through floor, core and clamp plate; the tray on top, a nyloc in each of its rings. Then the four hex posts, with an M3 x 20 into each from below, through the arm.
8. The motors, four M3 x 12 each from below: 4 mm go in, check your motor. A boot over each motor pad.

**The aircraft**

9. ESC and FC on the stack bolts, the USB socket facing a flank. At least half a millimetre of thread must show above each nut.
10. The VTX tray in from behind, under the clamp plate. The canopy down over the stack, two M3 x 8 from below into its nose.
11. Close the motor plugs. An M4 nyloc on the clamp plate over each outer hole, the shroud straight down over it until its lips snap, then the M4 x 20 from below. The shroud's pocket keeps the nut from turning. **Until this step each arm hangs on one bolt.**
12. The tail pod: leads through, XT60 soldered and glued in, down, forward, two M3 x 8 from below. The lid down through the roof, four M3 x 8 into the posts.
13. Nothing rattles, every motor turns the right way. Props last.

**Swapping an arm later:** pull the shroud's clips, open the motor plug, undo the arm's two bolts from below and slide the arm out with its motor and boot. The stack bolts stay tight. The spare goes on the same way, on any corner.

> [!IMPORTANT]
> The arm bolts must be **class 10.9 or better**, never stainless: with A2-70 the joint fails its strength limits. There are no torque figures, because none has been tested. Keep liquid threadlocker away from the prints; the nylocs and the patch screws do that job.

## Open sandwich: Stinger and Hornet

From Stinger's README:

1. Bottom plate, then the four arms, then the mid plate. Insert the stack bolts (M3 x 30, plain nuts: a nyloc is too tall to go under the ESC) and the outer arm bolts. Lay the `nut_keeper` ring round the four stack nuts.
2. Screw the inner arm bolts into the 28 mm standoffs. Tighten everything in a cross pattern.
3. The 35 mm standoffs go on the nose and the tail. Slide `camera_mount` and `tail_mount` over them.
4. Stack, VTX, camera, wiring. The capacitor goes into its saddle ahead of the ESC. Braces onto the arm lugs.
5. The XT60 into the socket of `gps_mast` or `xt60_mount`, a zip tie tight round it and a drop of CA glue, because unplugging pulls it upwards.
6. Top plate, then the tail part. The side panels snap on last.

**Swapping an arm later:** undo the arm's own two bolts and its brace bolt. The stack bolts pass through open slots in the arm roots and clamp them too, so slacken those four half a turn from below, then slide the arm out along its axis. The stack stays where it is, and the `nut_keeper` holds its nuts.

## Sandwich floor: Dart, Raptor, Orb and the Tiger Line

The same idea with a two-skin floor and every standoff on one deck:

1. Lower skin, the four arms and the nose and tail cores (Orb uses pucks instead of cores; Raptor has one core in the middle, round the stack bolts, and its upper skin is a clamp plate that ends with the arm roots), then the upper skin. Stack bolts up through the floor with a nut on the deck.
2. Inner arm bolts and the nose and tail bolts from below through the floor into the standoffs. Outer arm bolts with nylocs.
3. Printed parts that sleeve over standoffs go on **before** the top plate: the camera mount over the front standoffs, the tail or XT60 mount over the rear ones.
4. Stack, VTX, receiver, camera, wiring.
5. Top plate (M3 x 8 into the standoffs). Side panels or skirts push on from outside, last, and come off a finished quad.

**Swapping an arm later:** the arm's two bolts, then the four stack bolts half a turn slack, then slide it out. On Raptor the stack bolts stay tight: they clamp the core, not the arms. On Orb the cargo plate comes off first, because its bolts are the inner arm bolts.

Frame-specific steps worth knowing:

- **Raptor's turret:** bracket, servo, horn, cradle, pivot screw, spacer, in that order. The servo covers the bracket's left bolt. The chin bar hooks round the nose before the front talons, whose bolts hold it.
- **Orb's cargo plate:** drop the 21 M3 nuts into their pockets first; the plate then holds them captive against the floor.
- **Tiger Beetle reconstruction** (two plates rather than a full sandwich, but the same order): the nose bumper goes under the camera plate's nose on the two front-standoff bolts (2 mm longer), the feet under each arm's inner root bolt and the two tail-standoff bolts. Push the 2 mm aluminium sleeve through each foot and lay the washer on it: the bolt must clamp metal on carbon, never TPU. The crown sits on the two rear top-plate screws (swap them for M3 x 10). The arm guards stretch over the arm tips with the motors off.

## Box beam: Longbow

From Longbow's README:

1. Glue the eight webs into the lower skin (30-minute epoxy), lay the upper skin on straight away and clamp it with the six bolts and their spacers. Check the frame lies flat, then let the glue set. Keep glue out of the arms: the motor wires still have to pass. Nothing else goes in the box.
2. A `wire_grommet` into each of the eight slots. Fish the motor wires down through the arms and up beside the ESC.
3. The stack: four M3 x 25 up through the lower skin and the deck, the ESC on grommets, the FC over it, nuts on top. The tips must stay under the battery plate.
4. The standoffs; slide the `camera_pod` and the `tail_trident` onto them; then the VTX and receiver, the side fairings and the roof.
5. The `battery_pad` for a LiPo, or the `li_ion_tray` for a 6S1P 21700 block, and the straps.

To change the ESC: roof off, four screws out from below, unsolder, lift. The box stays shut.

The glue is structural: the webs are what make the two skins a beam. Give it the full cure time before anything loads the arms.

## Printed unibodies: Swan and Coral

### Swan

From Swan's README:

1. Motors and legs together: a `landing_leg` under each pad, a `leg_clamp` up over it, four M2 x 10 from below (M2 x 6 without the legs). They leave 2.6 mm of thread in the motor: check yours. Wires through the collar's slot towards the body, over the arm; stretch a `motor_bumper` over each collar.
2. The 20 x 20 stack onto the unibody bosses: ESC, FC, VTX, on rubber grommets.
3. The camera between the cheeks: M2 screws from the sides through the canopy and the cheeks; friction holds the tilt.
4. The receiver on the floor in the tail; push the `antenna_boot` fin into the tail socket and fix the antennas to it.
5. The canopy onto the tub, 4 x M2 x 16 from below. The `battery_pad` under the floor, the battery on its strap.

### Coral

From Coral's README:

1. Four short (4 mm) brass M3 heat-set inserts into the stack bosses, with a soldering iron, from below.
2. Motors: M3 through the 5 mm pads. Pick the length for your motor so the screw cannot reach a winding.
3. The stack, ESC under FC, on grommets: four M3 come up from below through both boards into the inserts (about 24 mm from the bottom of the ESC to the insert in the model; check your own with your grommets).
4. The 20 x 20 VTX: M2 self-tapping screws into its bosses (1.8 mm pilot holes).
5. The camera between the nose's cheeks, a TPU washer either side, on two M2 side screws. Tilt 20 to 45 degrees.
6. The SMA through the 6.6 mm hole in the deck's tail, nut on top. The receiver antenna into its TPU tube, the tube up from below through the deck's tail.
7. The XT60 into its pocket under the tail, a zip tie through the two slots. The receiver onto the belly plate, then the belly plate on with six M2 self-tapping screws into the keel's pilasters.
8. A `leg_foot` up into each shin, one M2 x 10 self-tapping screw across it, **no glue**. A TPU tip over each foot with a drop of CA. The mat on the deck, the battery on it, a 20 mm strap through the slots beside the keel.

The feet are fuses: the neck of a foot breaks at 71 N sideways, and the shin behind it holds twice that. Undo one screw and fit a new foot. The shins are still part of the unibody.

## Separate arms: Apex

From Apex's README:

1. Bottom plate, four arms (front and rear; the second of each pair turned over), press plate. Clamp with the stack, standoff and arm screws.
2. Motor wires into the `arm_cover`; slide the cover onto the arm up to the motor. A `motor_skid` under each motor: push its `skid_tread` up through the plate, hold the plate against the arm and drive M3 x 12 with small washers (M3 x 10 without the skids).
3. The VTX onto the tail (2 mm nylon spacers), the `tail_light` into the engine cover, then the cover with one M2 screw from below.
4. The rear wing through the roof of the engine cover, 2 x M3 from below. VTX antennas into the tubes at the wing's ends, the receiver antenna in the middle.
5. Stack, receiver, camera into the body's cheeks; the body down over the standoffs; the top plate.

## Bench checklist

Before the first battery, props still off:

- [ ] Every screw from the bill of materials is in, and none is left over.
- [ ] Spin each motor by hand: nothing rubs, no screw tip touches a winding.
- [ ] Nothing (antenna, strap end, wire) can reach a prop disc. The checks guarantee the printed parts and the modelled antennas clear the discs, not your zip ties.
- [ ] The camera moves through its full tilt range without hitting anything.
- [ ] Motor wires are clipped down or in their channels, away from the arm edges.
- [ ] The battery strap holds the pack firmly on its pad.
- [ ] First power-up through a current limiter ("smoke stopper"), not straight off a pack.

And then: tell us how it went. A [build report](../../CONTRIBUTING.md#build-reports) is the most valuable contribution this project can get.
