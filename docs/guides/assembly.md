# Assembly

How a frameworx frame goes together: where the hardware list lives, the build order for each construction (clad skeleton, armored sandwich, open sandwich, sandwich floor, box beam, printed unibody), and a bench checklist before the first battery.

> [!CAUTION]
> **Props off on the bench. Always.** Fit them at the field, after the quad is configured and you mean to fly. Everything else on this page can be undone; a prop strike cannot. See [Safety](../project/safety.md).

## Before you start

You need four things, and every frame lists them:

| What | Where to find it |
|---|---|
| Carbon parts | the cut list in the frame README, or [Carbon cutting](carbon-cutting.md#cut-lists) |
| Printed parts | `exports/print/`, see [3D printing](3d-printing.md) |
| Standoffs, screws, nuts | engine frames: `exports/manifest.json` under `bom`, also in the README's "Hardware" table. Standalone frames: the README's hardware and assembly sections |
| The pictures | `exports/renders/frame_exploded.png` (the stack-up), `exports/renders/installed/` (each printed part in place, where a frame renders them) |

> [!TIP]
> Open `exports/assembly/<slug>_complete.step` (or the `.FCStd`) next to you. Every part is where it goes, and you can hide things to see behind them. That beats any drawing.

### Screws: read the "where" column

Screw lengths are chosen for each joint, and the bill of materials says why. Three examples from the manifests:

- **Motor screws follow the arm.** Stinger's 5 mm arm takes M3 x 8. Dart's 6 mm arm takes M3 x 10, because "M3 x 8 leaves only 2 mm in the motor". Raptor's and Orb's 8 mm arms take M3 x 12, which "puts 4 mm of thread in the motor". In every case: **check your motor's thread depth** before you tighten. A screw that bottoms out on a winding ruins a motor.
- **Accessories change lengths.** Dart's outer arm bolts are M3 x 14, or M3 x 16 with the feet fitted. Orb's inner arm bolts are M3 x 22 through the cargo plate, M3 x 16 without it.
- **Stack bolts come with the stack.** M3 x 30 through the 9.5 mm floor on the 5" engine frames; M3 x 35 through the 11.5 mm floor on Raptor and Orb.

## Clad skeleton: the Shell Line

The order matters, because some screws disappear forever once a shell goes on. From Swift's README (Pebble, Pearl, Droplet and Stingray follow the same pattern):

1. Motors onto the plate. The camera and capacitor cradles and the VTX tray go on with M2 screws from below.
2. Deck standoffs through the stack. The capacitor into its cradle, zip tie. The VTX into its tray, strap.
3. The camera into its cradle; **the side screws go in now** (with the two shims for a 19 mm camera).
4. Swift only: the light pipe from inside into the nose's slot, glued along its flange; the LED strip on tape behind it.
5. From below: the feet, the bottom sleeves, the belly, the pad (glued). Swift's legs: 4 x M2 x 6 through each foot's ring.
6. The SMA pigtail through the boss in the tail. The receiver antennas into the tubes, the tubes into the tail.
7. From above: the cups, the top sleeves (motor wires into the channel), the top shell. The deck onto the standoffs. The mat onto the deck.

> [!NOTE]
> Pearl was designed to show **no screws at all** from outside: the deck is covered by the mat, and the camera's side screws go in before the shell. If you can see a screw head on a finished Pearl, a step was skipped.

## Armored sandwich: the Armor Line

From Griffin's README; the other sandwich frames follow the same order with their own signature parts, and Comet, Eagle and Valkyrie start from the one-piece main plate instead of steps 1 and 2:

1. On the bottom plate: the VTX tray (4 x M2 from below) and the camera cradle (2 x M2 from below). The two rear standoffs stand on the floor.
2. The four arms on the floor, front arms forward (front and rear arms are different parts: the clamp plate reaches further forward than back, and each root is a quarter of it). The clamp plate on top, then the eight M3 bolts: four through the stack corners, four 36 mm out along the arms.
3. The capacitor cradle on the clamp plate (4 x M2), the capacitor in, one zip tie through the tunnel.
4. The stack on its standoffs, the receiver on top. The VTX into its tray, the camera into its cradle with the two side screws (a 19 mm camera gets the two shims).
5. Motors on the pads. The belly from below, the top shell from above: they meet at the parting line. The arm fairings over the arms, the motor collars over the pads.
6. The deck on its six standoffs, the battery pad on the deck. The tail unit behind it, with the GPS in its pocket (where fitted) and the SMA through the raked bore. Then the frame's own extras: Griffin's roof rails and bull-bar, for example.
7. The four legs under the motors.

**Swapping an arm later:** "Break an arm, undo two bolts, fit a new one" (Griffin's README). On a front corner use a front arm, on a rear corner a rear one.

> [!IMPORTANT]
> Griffin's README is candid about what the model does not settle. **How the armor is held:** only the cradles and the VTX tray have screw holes; the shells meet at the parting line without bosses, and the legs, rails, bumper and tail unit have no holes, so you will bond, tape or tie them. Check that against your own parts before you print. The **motor screw heads** are settled: every leg carries a pocket for each of its motor's four M3 heads (5.5 x 3 mm socket heads; check yours are no bigger).

## Open sandwich: Stinger and Hornet

From Stinger's README:

1. Bottom plate, then the four arms, then the mid plate. Insert the stack bolts (M3 x 30) and the outer arm bolts.
2. Screw the inner arm bolts into the 28 mm standoffs. Tighten everything in a cross pattern.
3. The 35 mm standoffs go on the nose and the tail. Slide `camera_mount` and `tail_mount` over them.
4. Stack, VTX, camera, wiring. Braces onto the arm lugs.
5. Top plate. The side panels snap on last.

**Swapping an arm later:** the stack bolt passes through an open slot in the arm root. Undo the arm's own two bolts and slide it out along its axis; the stack stays where it is.

## Sandwich floor: Dart, Raptor, Orb and the Tiger Line

The same idea with a two-skin floor and every standoff on one deck:

1. Lower skin, the four arms and the nose and tail cores (Orb uses pucks instead of cores, Raptor has both), then the upper skin. Stack bolts up through the floor with a nut on the deck.
2. Inner arm bolts and the nose and tail bolts from below through the floor into the standoffs. Outer arm bolts with nylocs.
3. Printed parts that sleeve over standoffs go on **before** the top plate: the camera mount over the front standoffs, the tail or XT60 mount over the rear ones.
4. Stack, VTX, receiver, camera, wiring.
5. Top plate (M3 x 8 into the standoffs). Side panels or skirts push on from outside, last, and come off a finished quad.

Frame-specific steps worth knowing:

- **Raptor's turret:** bracket, servo, horn, cradle, pivot screw, spacer, in that order. The servo covers the bracket's left bolt.
- **Orb's cargo plate:** drop the 21 M3 nuts into their pockets first; the plate then holds them captive against the floor.
- **Tiger Beetle reconstruction** (two plates rather than a full sandwich, but the same order): the nose bumper goes under the camera plate's nose on the two front-standoff bolts (2 mm longer), the feet under each arm's inner root bolt and the two tail-standoff bolts (3 mm longer). The crown sits on the two rear top-plate screws (swap them for M3 x 12). The arm guards stretch over the arm tips with the motors off.

## Box beam: Longbow

From Longbow's README:

1. Glue the eight webs into the lower skin (30-minute epoxy), lay the upper skin on straight away and clamp it with the six bolts and their spacers. Check the frame lies flat, then let the glue set.
2. The ESC goes into the cavity on grommets, the motor wires through the arms, a `wire_grommet` into each hole.
3. The standoffs; slide the `camera_pod` and the `tail_trident` onto the standoffs; then the FC, VTX and receiver, the side fairings and the roof.

The glue is structural: the webs are what make the two skins a beam. Give it the full cure time before anything loads the arms.

## Printed unibodies: Swan and Coral

### Swan

From Swan's README:

1. Motors: M2 screws from below through the pads (3.5 mm of pad plus 2 to 3 mm into the motor). Wires through the collar's slot towards the body, over the arm; stretch a `motor_bumper` over each collar.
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
8. The TPU tips over the ends of the legs, with a drop of CA. The mat on the deck, the battery on it, a 20 mm strap through the slots beside the keel.

The legs are part of the unibody. Coral's README names a sideways blow on a foot (97 N in its study) as the weakest point, and a broken leg cannot be replaced on its own.

## Separate arms: Apex

From Apex's README:

1. Bottom plate, four arms (front and rear; the second of each pair turned over), press plate. Clamp with the stack, standoff and arm screws.
2. Motor wires into the `arm_cover`; slide the cover onto the arm up to the motor. A `motor_skid` under each motor (motor screws 3 mm longer).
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
