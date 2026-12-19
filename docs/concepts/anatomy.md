# Anatomy

The vocabulary of a frameworx frame: plates and skins, arms and sandwiches, standoffs and decks, shells, parting lines, sleeves, pods and feet. Learn these words once and every README, check report and file name reads like plain English.

![Two side sections: the open sandwich and the clad skeleton](../assets/anatomy.svg)

## The datum: where zero is

Every frame uses the same coordinate system, written at the top of its `params.py` and repeated in `manifest.json` as `datum`:

| Axis | Direction | Zero |
|---|---|---|
| X | to the right (looking from behind) | the centre of the 30.5 x 30.5 stack |
| Y | forward, towards the camera | the centre of the stack |
| Z | up | the underside of the lowest carbon (bottom plate, lower skin, or the unibody's floor on Swan); on Coral, the flat top of its printed unibody, where the battery and motors sit |

All lengths are millimetres. Once you know this, a manifest line like `"plate_top": [37.5, 39.5]` means "the top plate's underside sits 37.5 mm above the bottom plate's underside, and it is 2 mm thick".

## The carbon skeleton

Carbon parts are flat sheets cut on a CNC router. In the code each one is a 2D face (outline, holes, windows) plus a thickness: the same face goes to the DXF and is extruded for the 3D model.

| Part | What it does | Where you will meet it |
|---|---|---|
| **Bottom plate** | The floor. Takes ground strikes, carries the bay standoffs | Stinger, Hornet (2.5 mm); Dart, Raptor, Orb, Tiger Line (2 mm, as the lower skin of a sandwich); the Armor Line sandwich frames (2.5 or 3 mm) |
| **Arm** | Carries a motor. One shape cut four times, the left arms being the right ones turned over | Most frames; Apex and the seven Armor Line sandwich frames have separate front and rear arm shapes. The Armor Line's are the thickest here: 6 to 8 mm |
| **Mid plate / deck** | The upper half of the sandwich that clamps the arm roots; also the floor the stack stands on | 2 mm on Stinger, 1.5 mm on Dart and the Tiger Line |
| **Clamp plate** | The upper half of an Armor Line sandwich: grips each arm root on two M3 bolts and carries the stack | The seven Armor Line sandwich frames, 2 or 2.5 mm |
| **Top plate** | The battery deck at the top of the standoffs | Nearly every open frame, 2 mm; on the clad frames it is the deck set into the shell (2 or 2.5 mm on the Armor Line) |
| **Brace** | Ties the front and rear arm of one side together so an arm cannot twist in its root | Stinger, Hornet (2 mm), Raptor (3 mm) |
| **Core (nose, tail)** | A frame cut from arm stock that fills the sandwich at the nose and tail | Dart, Raptor, Tiger Line |
| **Puck** | A short carbon insert under a standoff, cut from arm stock, that keeps the sandwich spaced | Raptor (4), Orb (10) |
| **Skins and webs** | Two 2 mm skins 14 mm apart with 2 mm webs between them: a box beam | Longbow |
| **Plate (one piece)** | Body, all four arms and the motor pads in a single sheet | Shell Line (5 mm); Comet, Eagle and Valkyrie (`main_plate`, 6 or 6.5 mm) |

### The sandwich

On the Stinger engine the arm roots are clamped between two plates. That is the sandwich. It buys three things:

- **Arms come out without touching the stack.** The stack bolt passes through an open slot in the arm root. Undo the arm's own two bolts and slide it out along its axis (Stinger, Hornet, Dart).
- **Roots bear on each other.** The four roots meet along the X and Y axes with a 0.2 mm gap (Stinger), so a hit on one arm is shared with its neighbours.
- **A stiffer floor.** Dart replaced Stinger's single 2.5 mm bottom plate with two thin skins (2 mm and 1.5 mm) 6 mm apart, the arms and nose and tail cores between them. The second moment of area of the two separated skins is roughly twenty times that of one 3 mm plate; that is an upper bound, since bolted skins slip a little and nobody has measured how much (Dart README).

### Standoffs

Round aluminium M3 standoffs, 5 mm across, hold the top plate up. Two flavours:

- **Stack standoffs** stand on the mid plate around the 30.5 stack.
- **Bay standoffs** stand at the nose and tail. On Stinger and Hornet they start on the bottom plate and are longer (35 mm against 28 mm); on Dart and its descendants every standoff stands on the same deck and they are all identical (eight M3 x 28 on Dart).

Printed accessories that "clip on" (side panels, skirts, camera mounts) snap onto the outside of the standoffs, which is why many of them come off an assembled quad without tools.

### Bays

The space between the deck and the top plate is split into bays along Y: a **front bay** (camera, and on some frames a small VTX), the **stack** in the middle (flight controller and 4-in-1 ESC on 30.5 x 30.5 M3), and a **rear bay** (VTX). Raptor adds a whole rear bay for a single-board computer; Orb adds two side bays under its gills.

## The clad skeleton (Shell Line)

The Shell Line hides the carbon completely. The skeleton is just two carbon parts: a **5 mm plate** (body, four arms, motor pads) and a **2 mm deck** on four standoffs. Everything you see is printed.

![Pebble through its skin: the carbon skeleton inside the printed shells](../../frames/pebble/exports/renders/xray.png)

### The parting line

The single most important idea in the Shell Line: **every printed part sits on the plate's mid-plane** (`Z_MID`, which is Z = 2.5 on a 5 mm plate). Upper parts stand on it from above, lower parts hang from it below. So:

- From outside you see one horizontal line running round the whole quad, like the seam of a phone case.
- The carbon edge is hidden under skirts from both sides (the skin checks count how many sample points round the plate's edge are covered: 1172 of 1176 on Swift, 1184 of 1184 on Stingray).
- Each shell prints **standing on that rim**, with its walls never leaning in faster than 45 degrees, so nothing needs support.

### The printed parts

| Part | File name | What it is |
|---|---|---|
| **Top shell** | `shell_top` | The cocoon over the stack: camera window, VTX fan grille, a rebate the deck sits in flush |
| **Belly** | `shell_belly` | The underside. A flat sole with a 45 degree chamfer, not a dome (a dome left an 8 mm eave by the pad window on Pebble's first pass) |
| **Sleeves** | `sleeve_top`, `sleeve_bottom` | Clam halves round each arm; the top one has a channel for the motor wires |
| **Pods** | `pod_top`, `pod_foot` | A cup round each motor's base, and a foot under it |
| **Deck** | (carbon) | The only carbon you see from above, flush with the shell, like a glass insert |
| **Pads** | `belly_pad`, `battery_pad` | TPU: the belly's landing pad (pockets for screw heads) and the battery's grip mat |
| **Cradles and trays** | `camera_cradle`, `cap_cradle`, `vtx_tray` | PETG seats for the camera, the ESC's capacitor and a VTX with no standard holes |
| **Antenna tubes** | `rx_tube` | TPU tubes that carry the receiver's antennas up and out of the tail |
| **Legs** | `leg` (Swift), `pod_foot` with leg + `leg_boot` (Stingray) | What it stands on, when it does not stand on its belly |
| **Light pipe** | `light_pipe` | Swift only: a clear PETG strip under the camera window, an LED strip behind it |

### Standing on five points, four legs, or four boots

How a frame meets the ground is a design decision with a check behind it:

| Frame | Stands on | Ground at | Belly clearance |
|---|---|---|---|
| Pebble, Pearl, Droplet | belly pad + four motor feet, all in one plane | Z = -4.4 (Pebble) | none: the belly pad *is* a foot |
| Stingray | four printed legs with teal TPU boots, 27 mm, splayed 12 degrees | Z = -31.6 | 27.2 mm |
| Swift | four hollow TPU cones, 12 mm, under the motor feet | Z = -16.4 | 12.0 mm |
| Armor Line | four TPU legs, skis, pods or claws under the motors | Z = -28.0 (Griffin) to -16.0 (Fastback, Comet) | 12.2 mm (Comet) to 23.5 mm (Griffin) |
| Coral | four TPU leg tips on printed shins splayed 10 degrees | Z = -38.5, the tips 2.5 mm under the printed feet | 7.5 mm (keel bottom at Z = -31) |

## The armored sandwich (Armor Line)

The Armor Line wears printed shells like the Shell Line above, but over a sandwich like the Stinger engine's, and a much thicker one. On seven of its ten frames the skeleton is a bottom plate, four separate arms, a **clamp plate** and a deck on six M3 standoffs (four round the stack, two at the tail). Each arm root is a quarter of the clamp outline, stopping 1 mm short of the centre lines, gripped between the bottom and clamp plates on two M3 bolts: the stack bolt and one 36 mm out along the arm. A broken arm is unbolted and replaced; nothing else is cut.

Comet, Eagle and Valkyrie use a one-piece **main plate** instead (body, arms and pads in a single 6 or 6.5 mm sheet, the Shell Line's way), plus the deck.

Over either skeleton sits the armor, split on a seam through the arms' thickness on the sandwich frames (2.5 mm above the top of the bottom plate) and on the plate's mid-plane on the one-piece ones:

| Part | File name | What it is |
|---|---|---|
| **Fuselage** | `fuselage_top` | The body over the stack, lofted through cross-section stations; its section profile is most of each frame's face. The carbon deck sits flush in an opening in its roof |
| **Belly** | `belly_tub` (`thermal_belly` on Blizzard) | The underside, round the bottom plate |
| **Tail unit** | `tail_unit` (`dorsal_fin` on Blizzard) | The tail: GPS, SMA and receiver antennas, wings, fins or cowls, per frame |
| **Arm fairings** | `arm_fairing` (`arm_fairing_front` and `arm_fairing_rear` on Eagle and Valkyrie) | A cover over each arm with a tunnel for the motor wires |
| **Motor pods** | `motor_pod` | TPU rings round each motor base, standing proud of the arm |
| **Landing legs** | `landing_leg` (`orbiter_skid` on Blizzard) | TPU legs, skis, pods or claws under each motor |
| **Signature parts** | `nose_bumper`, `roof_rail`, `side_accent`, `thermal_stripe`, `action_shoe`, `front_splitter`, `halo_visor` | Bumpers, rails, strakes, stripes, an action-camera pad, a splitter, a visor: what makes each frame look like itself |
| **Cradles, tray, pad** | `camera_cradle`, `camera_shim`, `vtx_tray`, `cap_cradle`, `battery_pad` | As on the Shell Line: seats for the camera, VTX and capacitor; a TPU grip mat for the battery |

How each frame wears it is in [The Armor Line](the-armor-line.md#the-ten-shells).

## Printed accessories on open frames

Open frames carry a kit of printed accessories instead of a skin. On the engine they all follow the same print rules (TPU 95A, 1.6 mm minimum walls, a 0.2 mm fit allowance, a 180 mm bed).

| Family | Examples | Job |
|---|---|---|
| Side panels and skirts | `side_panel_left/right` (Stinger), `skirt_left/right` (Dart, Tiger Line), `side_pod_*` (Hornet), `hull_a/b` (Orb) | Close the bays, keep grass and grit out, carry the look |
| Camera mounts | `camera_mount_19`, `camera_mount_22`, `head_19/22` (Hornet), `camera_mount_hd20` (V2) | Hold a 19 mm micro, 22 mm mini or 20 mm HD camera at a set tilt range |
| Noses and bumpers | `nose_bumper`, `nose_shoe`, `front_splitter` (Apex) | Take the frontal hit before the camera does (the Armor Line's Griffin and Badger carry a TPU `nose_bumper` too) |
| Arm guards | `arm_guard`, `claw` (Hornet), `motor_guard` (Longbow), `motor_bumper` (Swan) | Protect arm tips and motor bells |
| Feet and legs | `foot`, `brace_skid`, `motor_skid` (Apex), `leg` (Orb), `talon_*` (Raptor) | Land on something cheaper than carbon or screw heads |
| Tail and antenna mounts | `tail_mount`, `tail_fins` (Hornet), `tail_trident` (Longbow), `rear_wing` (Apex), `twin_antenna` (V2), `crown` (Raptor, Tiger Beetle) | Hold the VTX SMA and receiver antennas at a set angle, clear of the props |
| Deck furniture | `battery_pad`, `gps_mount`, `gps_mast`, `xt60_mount`, `gopro_mount`, `cap_holder`, `wire_clip` | The small stuff that makes a frame a quad |

Variants share a place with another part and are exported but not shown in the assembly (`in_assembly: false` in the manifest): for example `camera_mount_22` next to `camera_mount_19`, or `xt60_mount` instead of `gps_mount`.

## Stack-ups, compared

Heights in mm, straight from each manifest (`stack_up_z` or `heights_z`):

| Layer | Stinger 5" | Dart 5" | Apex 5" | Longbow 7.5" | Swift 7" | Griffin 7" |
|---|---|---|---|---|---|---|
| Bottom plate / lower skin | 0 - 2.5 | 0 - 2 | 0 - 2 | 0 - 2 | plate 0 - 5 | 0 - 2.5 |
| Arms (or box cavity) | 2.5 - 7.5 | 2 - 8 | 2 - 8 | cavity and webs 2 - 16 | in the plate | 2.5 - 9.5 |
| Mid plate / press plate / clamp plate / upper skin | 7.5 - 9.5 | 8 - 9.5 | press plate 8 - 10 | 16 - 18 | parting line at 2.5 | clamp plate 9.5 - 12; shell seam at 5 |
| Bay or stack | 9.5 - 37.5 | 9.5 - 37.5 | 10 - 32 | 18 - 44 | standoffs 5 - 32 | 12 - 40 |
| Top plate / deck | 37.5 - 39.5 | 37.5 - 39.5 | 32 - 34 | 44 - 46 | deck 32 - 34 | deck 40 - 42.5 |

Next: how a whole line of frames grew from one idea in [The Shell Line](the-shell-line.md), how one template dresses ten armored frames in [The Armor Line](the-armor-line.md), or how one codebase builds eight frames in [The Stinger engine](the-stinger-engine.md).
