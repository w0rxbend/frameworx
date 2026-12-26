# Armor Line v2.0: the design record

> [!IMPORTANT]
> **This is the plan the redesign started from, kept as it was written. It is not a description of the frames.** The
> build left it in many places. What was built is in the [frame READMEs](../../frames/griffin/README.md) and on
> [The Armor Line](../concepts/the-armor-line.md); every figure there is printed by the code. Where the build differs,
> the plan is marked **Built:** below, and the table sums it up.

## Where the build departed from the plan

"Built" figures are Griffin's, from its README and `frame.json`.

| The plan | Built | Why |
|---|---|---|
| Floor, clamp plate and deck of 2.5 mm; two carbon stocks | **2, 4 and 2 mm**; three stocks (2, 4, 8) | the first joint took 1583 N sideways and 477 N up, once a sum let the bolts bend and saw how narrow the plates are at the stack bolts |
| Outer arm bolt at u 76, ears to u 82 | **u 83, ears to u 89** | the same: the lightest of twelve joints compared that passes both limits |
| Side load of the joint 2.05 to 2.2 kN, up load 1812 N | **2082 to 2438 N and 612 to 666 N** | the plan's sums left out bolt bending and the plates' narrowest section. For a while the limits stood at 1500 and 450 N; they are back at 2000 and 600 |
| Arm bolts of no stated class | **class 10.9** | stainless A2-70 fails both limits |
| Whole frame 443 g, limit 450 g | **456.5 g, limit 460 g** (Valkyrie 470, Hawk 475) | the stronger joint |
| Lowest arm mode 183 Hz | **191 Hz**, 190 at the most mass allowed | the motor's height over the arm was not counted in the plan; the arm was made leaner to pay for it |
| Tip mass besides motor and prop up to 14 g | **up to 10.5 g on the pad, 13 g along the arm** | the same |
| Motor bore 7 mm, windows in the pad 8 mm, core bore 28 mm | **8.4, 9.0 and 34 mm** | grams at the tip cost the most; the core's paid for the joint |
| Canopy held by two snap latches at the nose | **two M3 x 8 screws** into inserts | Amendment 1 at the end: the canopy carries the camera |
| 36 fitted screws, 2 inserts, skin off with 2, camera out with 4 | **38, 4, 4 and 6** | the same |
| Stack bolts M3 x 40 | **M3 x 35** | the pack's straps pass between the bolt's end and the deck |
| Prop discs not mentioned in the camera's picture | **7 to 14 % of the picture at 30 degrees**, limit 18 % | seen on any frame of this layout; now published |
| Saddle bonded over at least 2000 mm2 (v1.2's rule) | **at least 1500 mm2**, 1849 built | the saddle is open over the lid's screws. This limit got looser |
| Belly at 13.35 mm over the ground | **13.8 mm** under the lowest screw head | |
| Every frame's signature in section 9 | most changed | section 9 says "none is modelled"; each README shows what was |
| Coupons measured before the shared modules freeze (steps 10 and 12) | **not done** | nothing has been cut or printed. Section 10 is still open in full |
| Eagle as the second frame, then eight | as planned | all ten are on v2.0 |
| The studies under `tools/` | in `frames/<slug>/studies/` | every frame needs its own |

The rest of this page is the plan. Its appendices are the sketches it was checked with; they are not the frames' code,
and the folder of sketches and logs that section 11 lists is not in the repository.

---

# The plan

Base: the "One Body" concept, with the boot of the light concept, the upward battery plug of the service concept, and further changes where the reviews found faults. Modelled and checked in sketches outside the repository (`c.py` carbon, `s.py` printed parts; both are copied in the appendices). Reference frame: Griffin 7".

Datum: stack centre, underside of the floor plate at Z 0, +Y nose, mm. In arm axes, `u` runs outward from the centre and `v` across.

Words used for evidence: **computed** = from the scratch model or repo code; **FEA** = the 3D quadrant model; **hand** = a formula; **assumed** = an input nobody measured.

---

## 1. Before and after (Griffin)

> **Built:** 456.5 g, 38 fitted screws, 14 pieces of 10 designs, lowest mode 191 Hz, joint 2082 N sideways and 612 N up,
> camera view clear of the frame at 20, 30 and 45 degrees. The table is the plan's.

| | v1.2 | v2.0 | Basis |
|---|---|---|---|
| Frame, complete | 567.8 g | **443 g (-124 g, -22 %)** | computed, prints solid |
| - carbon | 290.5 | 257.6 | computed |
| - printed | 197.9 | 131.2 | computed |
| - hardware and posts | 71.9 + 7.5 | 54.6 | repo mass formula |
| Fitted screws | 72 | **36** (16 motor, 2 camera's own) | counted |
| Frame screw types | 13 | **5**, plus the camera's M2 x 6 | counted |
| Loose nuts, inserts, washers | 16, 12, 10 | 12, 2, 0 | counted |
| Printed pieces | 24 | **14** of 8 designs | counted |
| Lowest arm mode (diagonal pairs opposed), slip / bonded | 131 / 145 Hz | **183 / 205 Hz** | FEA |
| Arms in phase, slip / bonded | 174 / 191 Hz | 189 / 213 Hz | FEA |
| Hover once-per-rev | 136-153 Hz | 130-145 Hz | hand, Ct 0.12-0.15 assumed |
| Side load limit of the arm joint | 1.42 kN (README says 5720 N for the arm alone) | **2.05-2.2 kN** | hand, 300-400 MPa bearing assumed |
| Up load at the arm root | 1845 N | 1812 N | repo formula, net section |
| Side stiffness at the motor | 857 N/mm | **488 N/mm (worse)** | FEA |
| FPV view blocked, 110 x 85 deg | 40 % at 30 deg | **0 %** at 20, 30 and 45 deg | ray cast |
| GPS sky hidden by the pack, above 10 deg | 21.4 % | 12.1 % | ray cast |
| Prop disc covered by the arm | 10.7 % | 7.4 % | computed |
| Ground to top of pack | 119 mm | 104 mm | computed |
| Clashes / prop disc intrusions / screw faults in the scratch model | - | 0 / 0 / 0 of 34 | computed |

Today the lowest arm mode lies just under the hover band, 4 % from its edge. In v2.0 it is 26 % above it. That matters more than the old 250 Hz figure, which came from a beam with a rigid root: 51-72 % of today's flex is in the root the beam ignores.

---

## 2. Decisions

> **Built:** decisions 1 to 6, 8, 9, 11 to 15, 17 and 18 stand. Changed: 7 (M3 x 35), 10 (screws at the nose, Amendment 1),
> 16 (16 low heads under the belly now) and 19 (three stocks: 2, 4 and 8 mm).

| # | Decision | Reason |
|---|---|---|
| 1 | **One arm file, 153.0 mm to the motor, cut four times, for all ten frames.** Badger and Vulcan get no wider arm. | One spare fits everything. 27 mm arms with 30 mm ears gave +5 to +7 Hz in the concept's runs for 10 g more carbon. |
| 2 | **Arms butt against an 8 mm core; no tongue or fork.** | A tongue would save about 7 g of carbon and gain 2-4 Hz (a reviewer's FEA, slip), but the stack would have to be disturbed to swap an arm, and it does not fit the angles of Hawk, Eagle and Valkyrie. |
| 3 | **No window in the centre of floor and clamp.** | 3 g of carbon moves the lowest mode from 154 to 183 Hz (FEA, slip). It is the best gram in the frame. |
| 4 | **Plates cut with the weave along the arms.** | FEA of today's frame with only its plates turned, lowest mode: 131 to 158 Hz slip, 145 to 189 bonded. |
| 5 | **Outer arm bolt M4 x 20 into an M4 nyloc on the carbon clamp.** The shroud only stops it turning. | Metal on carbon. The concept's insert was held by PETG alone. |
| 6 | **Inner arm bolt M3 x 20 into a hex post;** the post's other end takes the deck. | One post does two jobs. Hex sockets in the tray stop it turning, which round posts cannot. |
| 7 | **Real stack bolts, M3 x 40,** each with a nyloc on the clamp and one on the board. | v1.2 never declared them. 40 mm accepts board stacks up to z 36. The deck has 8 mm holes over the nuts. |
| 8 | **No plastic or TPU under any structural screw head.** | Creep. The deck screws sit on carbon; the pod inserts pull directly against the floor. |
| 9 | **The deck is a lid:** carbon with a bonded TPU saddle, dropped into the canopy roof. | Stack open = 4 screws, canopy and tail stay on. |
| 10 | **Canopy has no screws:** nose latches plus a rear edge held by the tail pod. | Skin off = 2 screws. |
| 11 | **Shroud clips on, no screws,** seam square to the arm at u 68. | It lifts straight up for the motor plug. A raked seam would trap it under the canopy. |
| 12 | **Boot: one TPU piece, no screws,** hooked at toe and heel; motor screws reached through it. | 4 screws per motor, boot stays on. |
| 13 | **XT60 fixed in the tail pod, facing up, behind the pack.** | 16 mm of finger room on both sides (computed). |
| 14 | **GPS flat under the rear roof, VTX on the floor below, no fin.** | Lower, quieter form; the sky view is still nearly twice as good as today. |
| 15 | **The camera hangs in the canopy,** not on the frame. | The gap round the lens is set by one part; no feet through the belly; one part fewer. Cost: camera out is 4 screws, not 2. |
| 16 | **The pack covers the board nuts, not the four deck screws:** those show at its corners in black, in 2.6 mm wells. The belly shows 14 low heads. | "No visible screws" was false in the concept, and hiding these would put plastic back in the grip. |
| 17 | **Bull-bar, collars, rails, belly tub, fairing pins and M2 self-tappers are deleted.** | They cause the blocked view, the bare ears and most of the screws. |
| 18 | **Eagle, Valkyrie and Comet move to the sandwich.** | Otherwise a broken arm scraps the whole plate. |
| 19 | **Two carbon stocks: 2.5 and 8 mm.** Badger and Vulcan lose their 3 mm floor. | Shared arms, screws and posts need one stack height. |

Not reached, and accepted: 440 g (443), 10 % GPS shading (12.1 %), 115 mm packs (103 mm).

---

## 3. Z stack

> **Built:** floor 0 to 2, arms and core 2 to 10, clamp plate 10 to 14, posts 14 to 39, deck 39 to 41, roof 42.8, pack 43.6,
> pod roof 52.5. Ground unchanged at -16.

| Z | What |
|---|---|
| -16.0 | ground (`Z_GROUND`) |
| -2.65 | tail pod lip; -2.2 M4 heads; -1.65 M3 heads; -1.35 latch tips |
| 0-2.5 | floor, `T_BOTTOM` 2.5 |
| 2.5-10.5 | arms and core, `T_ARM` 8 |
| 10.5-13.0 | clamp, `T_CLAMP` 2.5 |
| 13.0-17.0 | M3 nylocs in the tray's hex rings; the ESC's grommets rest at 17.0 |
| 15.5-24.0 | ESC envelope |
| 25.5-33.5 | FC envelope; board nut 31-35, bolt tip 40 |
| 13.0-38.0 | hex posts, `BAY_H` 25 |
| 38.0-40.5 | deck, `T_DECK` 2.5 |
| 40.5-42.3 | canopy roof opening round the deck; roof top `ZR` 42.3 |
| 43.1 | pack underside |
| 52.0 | tail pod roof, `Z_POD` |
| 31-39 | prop discs with margin (unchanged) |

---

## 4. Geometry per module

### 4.1 Carbon (`c.py`)

> **Built:** arm 36.1 g with its outer bolt at u 83, the clamped width to u 89, bore 8.4, windows 9 and the weight slot at
> u 47.5 to 71.5; core bore 34; no latch slots in the floor, but two more screw holes at the nose; plates of 2, 4 and 2 mm.

| Part | Mass | Qty | Narrowest web |
|---|---|---|---|
| arm | 37.0 g | 4 | 2.76 mm |
| core | 18.3 | 1 | 3.83 |
| floor | 49.2 | 1 | 3.86 |
| clamp | 29.8 | 1 | 3.90 |
| deck | 12.1 | 1 | 2.00 |

**Arm:** `U_ROOT` 27 (0.3 gap to the core), `U_BOLT` 36 (3.2 hole), `U_BOLT2` 76 (4.2 hole), `U_CLAMP` 82, `U_MOTOR` 153. Width `W_CLAMP` 26 to u 82, straight taper to `W_MIN` 15 at u 137. Pad `PAD_D` 35.6. Toe tab 8 wide, 2.0 beyond the pad. Motor slots 3.2 wide for 16 x 16 to 19 x 19, centre hole 7, four 8 mm holes at radius 11. Weight slot 9 wide, u 46.5-65.5. Corner radius 1.6.

**Core:** four 26 mm strips from u -2 to 27, inner radius 3, 28 mm centre hole, four stack holes, trimmed 0.3 mm off each arm outline.

**Floor:** plan curve (below) inset by 1.95, plus four 26 mm ears to u 82. Holes: stack 3.2, inner 3.2, outer 4.2, pod 3.2 at (+-19, -52). VTX inlet: slot 12 wide, y -50..-66. Two latch slots at x +-18.6, y 55-62.5. Nose drain slot 8 wide, y 58-66. No centre window.

**Clamp:** the four ears only, radius 6. No centre window.

**Deck:** 60.4 x 80.4, y -44..36.4. Four 3.2 holes on the inner arm bolts, four 8 mm holes on the stack bolts. Strap slots 3.2 wide at x +-26.3, y 1.0-21.8 and -1.0..-21.8, for two 20 mm straps. Window 28 x 39.

**Plan curve `HALF`** (y, half width), monotone cubic, sampled every 4 mm, every 2 mm on the nose:
(-101, 15.2) (-93, 17.0) (-86, 19.2) (-76, 22.4) (-64, 26.6) (-52, 31.0) (-42, 34.2) (-32, 36.0) (+-20, 36.4) (32, 36.0) (42, 34.0) (52, 30.6) (62, 26.0) (70, 21.4) (76, 16.6) (79.5, 12.0)

**Cut files:** the arm is drawn along X. Floor, clamp and core are turned 45 deg in the DXF. The deck is not. File names carry `weave0`.

### 4.2 Printed parts (`s.py`)

> **Built:** canopy 38.3 g, tail pod 23.7, shroud 8.0, tray 3.3, boot 6.4, saddle 9.4, VTX tray 2.8, front stop 3.5, and
> two spares: a longer stop and a shim. No part needs a support. The canopy has no latches.

| Part | Mass | Qty | Material | Printed |
|---|---|---|---|---|
| canopy | 35.0 g | 1 | PETG/ASA | roof down |
| tail pod | 22.2 | 1 | PETG/ASA | roof down |
| shroud | 6.7 | 4 | PETG/ASA | standing on its root end |
| tray | 3.4 | 1 | PETG/ASA | flat |
| boot | 7.5 | 4 | TPU 95A | foot down |
| saddle | 9.0 | 1 | TPU | flat |
| front stop | 2.5 | 1 | TPU | on its pack face, with support |
| VTX tray | 2.4 | 1 | TPU | flat |

No supports, except under the front stop's two blades (46 mm2 of overhang, 3.3 mm). The 0.2 mm layer test finds no floating start above 1 mm2 on any part. Two filaments. The stop and strap tab may use the one accent colour; nothing else does.

**Canopy.** Wall 1.6, roof 1.8, gap 0.35. Lofted from `HALF` with one section: vertical flank, then a roof edge 4.4 wide and 11.4 high following a 2.4 power curve. Roof z 42.3 to y 62, then the nose falls 21.3 over 13 mm. Arm roots reach the seam at u 68.
- Roof opening: deck outline + 0.5.
- Camera cheeks at x 11.5-13.2, y 45.5-56.7, from the roof to z 20.7. Pivot (0, 52.5, 24.5). Window 27 x 27, radius 6, on an axis 31.4 deg up.
- Tilt ports: 4.2 mm bores 20 deg above horizontal, aimed at the pivot screws, for a ball-end 1.5 mm key.
- USB window 15 x 8.5 at (y 0, z 29.5), both sides. Four 2.6 x 8 vent slots per side.
- Nose latches: legs 2.0 x 6.5 at x +-18.6, y 55.5-62, tied to the flank above z 19, hook 1.05 under the floor. Pinch both inward to release (hand: strain 0.8 %, 3.4 N each).
- Grip: flanks y +-17, six horizontal 45 deg grooves 0.55 deep, z 5-20; body 72.8 wide there.
- Stop slots: 10.4 x 2.2 at x +-14, y 43.5 and 52.0.

**Tail pod.** Wall 1.4, y -48.5 to a tail plane raked from y -93 (z 0) to -99 (z 52). Lower tier continues the canopy flank; the upper tier steps in 0.8 at z 42.3, so the canopy's roof line runs to the tail as one shadow line.
- Front wall above z 40.7 is the pack's rear datum. Two cheeks cup the pack's corners and hold the canopy's rear edge down.
- Lip 2.65 deep hooks under the floor's tail edge.
- Fixing: two M3 x 8 from below at (+-19, -52) into M3 x 5.7 inserts whose faces touch the floor.
- XT60: pocket 16.4 x 8.6 x 16.5, centre y -64, mouth at z 52. Lead channel 10 x 6 below it.
- GPS: 25 x 25 x 8 pocket centred y -82.8, z 42.3-50.3, snaps in from below past two 45 deg lips. Allow 0.5 mm corner radius on the module.
- SMA bore 6.6 at (0, -96.5, 34), raked 35 deg. Two 4.2 mm receiver-antenna bores from (+-17, -63.5, 44.5), leaning out and back.
- Outlet: four slots 4.8 x 19.5, 374 mm2.

**Shroud.** Wall 1.25, u 68.5-136, roof falling from z 22.7 to 16.3. Four lips 10 long at u 90-100 and 119-129, 0.75 under the arm (hand: strain 0.7-1.0 %, 2.7-4.2 N each). Hex pocket 7.3 across flats, z 13-18.6, over the M4 nut, in a block that starts at the root end. Bay for a 28 x 12 x 5 motor plug at u 87-115 and three 2.4 mm wires, two on one side of the bolt and one on the other.

**Boot.** Ring 16.6-18.5 radius below, 19.6 round the pad, height -16 to 12, 45 deg load cone under the pad. Toe hook 11.8 wide with a slot for the arm's tab; two heel hooks at u 131-135.4 reaching 1.1 over the arm. The arm neck is a slide fit, 0.1.

**Tray.** 1.4 plate on the clamp. Four 8.4 mm rings with 5.7 hex holes (M3 nylocs), four 9.4 mm sockets with 5.7 hex holes to z 19 (posts), a saddle for a 13 x 27 capacitor at y 31. Held between the clamp and the boards.

**Saddle.** 2.6 thick, bonded to the deck, 0.05 larger than the roof opening all round so that its edge seals and stops rattle. Open over all eight fasteners. Side lips 12 high at x +-23.1.

**Front stop.** Wall 12.5 high. Two barbed blades in the roof slots. Two versions are exported, one is fitted: `stop` holds packs of 85.4 and 93.9 mm, `stop_long` 94.8 and 103.3. A 10 mm TPU shim, still to be drawn, serves 75 mm packs. The blades grip in the roof and also hold with no pack on.

**VTX tray.** 25 x 41 x 12 module, 0.2 clearance, two zip-tie slots, inlet over the floor's. The pod's side ribs hold its tabs down.

### 4.3 Packs that fit
45 wide, 75-103 long, up to 66 high, two 20 mm straps. The claim "6S2P 21700" is deleted everywhere. CG: y -8.0 to -3.3, z 29.8 to 36.9 against the prop plane at 35 (300 and 430 g packs, assumed electronics).

---

## 5. Joints

> **Built:** arm bolts of class 10.9; the stack bolts M3 x 35; four M3 x 8 through the floor instead of two. The side-load sum
> below was replaced by one that lets the bolts bend and tilt, see
> [Griffin's README](../../frames/griffin/README.md#the-joint-and-what-else-it-could-have-been).

| Screw | Qty | From | Clamps | Into | Lock |
|---|---|---|---|---|---|
| M4 x 20 button | 4 | below | floor, arm, clamp | M4 nyloc on carbon | nyloc |
| M3 x 20 button | 4 | below | floor, arm, clamp | post, 7.0 mm | nylon patch |
| M3 x 40 button | 4 | below | floor, core, clamp | M3 nyloc on carbon; second nyloc on the FC | nyloc |
| M3 x 8 button | 4 | above | deck | post, 5.5 mm | nylon patch |
| M3 x 8 button | 2 | below | floor | pod insert, 5.5 mm | nylon patch |
| M3 x 12 button | 16 | below | arm | motor, 4.0 mm | nylon patch |
| M2 x 6 | 2 | sides | canopy cheeks | camera | camera's own |

Posts: M3 female-female hex, 5.5 across flats, 25 long, aluminium. Tools: 2.0 and 2.5 mm keys, 5.5 mm socket (FC nuts only), 1.5 mm ball-end key (camera only). No liquid threadlocker near PETG.

Starting torques (assumed, confirm on coupons): M4 1.0 N m, M3 0.5 N m. At those values the plastic sees 25 MPa (M4 pocket), 17 MPa (post) and 25 MPa (M3 ring) by hand.

**Captures, no screws:** canopy (latches + pod), shroud (four lips), boot (toe + heels), VTX tray (pod ribs), tray (boards), stop (barbs). **Bond:** saddle to deck.

**Side load on the arm joint:** outer bolt share (153-36)/(76-36) = 2.925 F, inner 1.925 F. Weakest at 300 MPa bearing is the 4 mm hole in the two 2.5 mm plates: 2 x 2.5 x 4 x 300 / 2.925 = 2051 N. At 400 MPa the inner bolt's double shear governs: 2 x 5.03 x 420 / 1.925 = 2195 N.

---

## 6. Mass, frequency and service: how the numbers arise

> **Built:** 262.8 g carbon, 138.6 g prints, 55.1 g hardware with the posts, 191 Hz on root springs fitted to the final
> plates (2820 N m/rad in phase, 2470 opposed, layers slipping), and a service table with limits: skin off 4, camera out 6.

**Mass:** carbon volume x 1.55e-3, PETG 1.27e-3, TPU 1.21e-3, screws by `hardware.masses`. 257.6 + 131.2 + 54.6 = 443.4 g. Non-motor mass on each tip: 3.2 g of screws + 7.5 g boot = 10.7 g.

**Frequency:** quadrant mesh, orthotropic plies (E 60, G12 4.5, G13 3.5 GPa), 77.9 g on the motor, 7 g along the arm. "Slip" ties the layers at the bolts only; "bonded" ties them everywhere; the real frame lies between. With 13 g of shroud, wires and plug the lowest mode is 181 Hz. The repo's rigid-root beam gives 297 Hz for the same arm. The in-code model must use a root spring fitted to the FEA: **2610 N m/rad in phase, 2340 opposed** (slip).

**Hover once-per-rev:** sqrt(m g / 4 / (Ct rho D^4)) at 1.264 kg. Cruise will cross the arm modes, as on any 7" frame of this mass. RPM filtering is part of the build and the README must say so.

**Service** (screws undone; v1.2 figures are the auditors' counts):

| Task | v1.2 | v2.0 | Steps in v2.0 |
|---|---|---|---|
| Battery | 0 | 0 | two straps, plug lifts straight up |
| USB | 8 | **0** | side window |
| Motor screws re-torqued | 6 | **4** | through the boot |
| Motor swapped | 15-19 | **4** | shroud up, unplug, 4 screws |
| Arm swapped with its motor | - | **2** | M4 out, shroud up, unplug, M3 out, slide out |
| Arm swapped, motor moved over | 18-20 | **6** | the two rows above |
| Stack open | 12 | **4** | lid off; + 4 nuts to lift the boards |
| VTX, GPS, antenna, XT60 | 8 | **2** | pod slides 6 mm aft and lifts |
| Skin off | 8 | **2** | pod, then pinch the nose |
| Camera tilt | 2 | 2 | through the ports |
| Camera out | 2 | **4 (worse)** | skin off, 2 camera screws |

Motor swap needs a motor plug; without one add three solder joints. All paths were swept in the model: pod aft and up, canopy up after the latches, lid up, shroud up past its lips, arm module out by 55 mm. No other contact was found.

---

## 7. Checks

> **Built:** 144 checks (143 on the frames without a GPS). Limits as in the table at the top; what replaced what, and why, is in
> [Griffin's README](../../frames/griffin/README.md#checks-that-v20-replaced).

### 7.1 Changed (record before, after and reason in the PR and README)

| Check | Before | After | Why |
|---|---|---|---|
| Arm mode | rigid-root beam >= 250 Hz | supported-root model; lowest mode at least 10 % from the hover band **and** never below 175 Hz | The old number was not real. This replaces a gate; it is not a relaxation to pass. On FEA figures v1.2 fails the new gate (131 Hz) and v2.0 passes (183). |
| `MASS_LIMIT`, skeleton with posts | 300 g | **270 g** (263.3 with the deck) | tighter |
| Ground clearance | >= 10 mm | >= 10 mm (13.35 at the pod lip) | unchanged |
| `MIN_WEB` | 2.0 | 2.0 | unchanged |
| Published side strength | arm alone, 5720 N | the joint, `f_side_joint` >= 2000 N | the joint fails first |
| `fixings` count per part | screws | screws or a proven capture | captures replace screws |

### 7.2 New, each with a test that makes it fail

| Check | Pass line | Griffin now | Bite test |
|---|---|---|---|
| `FRAME_LIMIT`, everything | <= 450 g | 443 | add 10 g |
| Tip mass beyond motor, prop, nut | <= 14 g | 10.7 | v1.2 collar and leg |
| Weave | within 7 deg of every arm | 0 | today's plates (45) |
| Joint closed | gap in a grip <= 0.05 mm | 0 | shim removed |
| No creep in a grip | no plastic between head and nut of a structural screw | none | canopy tab under a deck screw |
| Rattle | a capture's play <= 0.15 mm or a declared TPU squeeze | **to do**: gaps are 0.35 | boot at 0.6 |
| Lock | no thread without `lock` | all | `lock="none"` |
| Thread | >= 4.5 mm, motors exempt | 5.5 | M3 x 6 deck screw |
| Nut access | nut keyed, or an 8 x 45 mm clear corridor | clear | nut under the canopy roof |
| Driver, including tilted ports | clear | clear | port blocked |
| `check_fov` | 0 % blocked at 20, 30, 45 deg, 110 x 85, with 85 and 103 mm packs | 0 % | v1.2 bull-bar |
| Layer test, 0.2 mm | no new region > 1 mm2; bridge <= 12 mm PETG, 8 mm TPU; lip <= 1.1 mm; supports only where declared | 0 floats; **bridge lengths still to measure**; stop declared | today's hull, Fastback's wing |
| Wires, plug, XT60 lead, fingers | declared solids clear | clear | plug 14 wide |
| `service.py` | each task's path clear, counts <= section 6 | as section 6 | canopy screwed down |
| Loads for boards and gear | every item reaches carbon | written in step 7 | capacitor undeclared |
| CG | within 10 mm of the centre in y and of the prop plane in z | -8.0 / -5.2 worst | pack moved 20 forward |
| GPS sky | <= 13 % hidden | 12.1 % | v1.2 position |
| Prop coverage | <= 9 % | 7.4 % | v1.2 fairing |
| Shared modules | byte-identical across the ten | - | one byte changed |

---

## 8. Implementation plan

> **Built:** all but step 10. No coupon has been printed or cut.

Work on a branch. Steps 1-7 add new modules beside the old ones, so `just check griffin` stays green on v1.2 until step 8 switches over. Each step ends when its own command passes.

1. **Baseline.** Add `service.py` with v1.2's real counts and `check_fov` in report mode. *Passes:* `just test griffin -k "service or fov"`, asserting today's bad numbers.
2. **`hardware.py`.** M4 (head 7.6 x 2.2, key 2.5, nut 7 x 5, hole 4.2 in carbon), M3 x 5.7 insert, hex posts, `lock`, closed, creep, rattle, nut access, tilted drivers. *Passes:* `-k bite`, every new check failing on purpose.
3. **`gear.py`.** Boards with holes, wires, motor plug, XT60, lead, receiver antennas, named packs. *Passes:* a test that none of them clash with each other.
4. **`layout.py` and `carbon.py`** from appendix A. *Passes:* webs, single solids, masses within 1 g of section 4.1, 0 overlaps, weave.
5. **`analysis.py`.** Root spring, both modes, `f_side_joint`, hover band. Keep the FEA script and its result file under `tools/`. *Passes:* model within 3 % of the four FEA figures.
6. **`arm_module.py`** (shroud, boot, motor screws). *Passes:* captures, drivers through the boot, shroud lift, arm slide-out.
7. **`body.py`** (canopy, saddle, stop, tray) and **`tail.py`** (pod, VTX tray). Close the rattle row: add 0.3 mm crush ribs to the canopy's floor edge and the shroud's sides. *Passes:* fit, field of view, layer test, printed gaps, load paths for gear.
8. **Switch over.** `PLATES`, `accessories`, `fastening.screws()` point to the new modules; delete hull, belly, collar, leg, fairing, bumper, rails and their checks; set the new limits; run `service.py` and the clash test on the full assembly. *Passes:* `just check griffin` and `just test griffin`.
9. **Outputs.** Exports, renders, gallery, manifest keys (`weave`, `modes_hz`, `f_side_joint`, `service`), README, `frame.json`, CHANGELOG. *Passes:* `just frame griffin`, `just ci`.
10. **Print and cut coupons** (section 10). *Passes:* measured values written into `params.py`. Do not freeze shared modules before this.
11. **Eagle as pilot,** the most different layout. *Passes:* `just frame eagle` with the same shared files.
12. **Freeze** `hardware`, `carbon`, `arm_module`, `service`, `printcheck` and the analysis as byte-identical files. *Passes:* the identity test in CI.
13. **The other eight,** in order: Badger, Vulcan, Blizzard, Mirage, Fastback, Hawk, Valkyrie, Comet. *Passes:* `just frame <slug>` for each.
14. **Shared documents:** remove "6S2P 21700" and the 250 Hz claim everywhere, including `docs/concepts/the-armor-line.md`, `docs/concepts/arm-engineering.md`, `docs/guides/electronics-fit.md`, and the Longbow and tiger-beetle pages. *Passes:* a text search with no hits, `just ci`.

---

## 9. The nine siblings

> **Built:** the angles and tip gaps stand (Fastback's tip gap came out at 30.6 mm). The shapes are other ones: see
> [the ten bodies](../concepts/the-armor-line.md#the-ten-bodies).

Shared without change: arm, core rule, shroud, boot, tray, VTX tray, screws, service. Each frame owns its `HALF` table, roof curve, tail pod, `Z_POD`, colours and one signature. The signature must change the side view by at least 8 mm.

Computed for all ten at u 153: one-piece plates, webs >= 3.6 mm on core, floor and clamp, post to ESC >= 1.5 mm, tip gap >= 28.8 mm (limit 25), motors move at most 3.0 mm.

| Frame | Arm angle front / rear | Tip gap | Character kept, and how |
|---|---|---|---|
| **Badger** | 45.0 / 45.0 | 38.6 | The basher: blunt nose (`HALF` 24 at y 76), shroud wall 2.0, optional TPU chin with its top at z 22 or lower. Loses its 3 mm floor. |
| **Mirage** | 42.9 / 42.9 | 30.6 | Wide-X cruiser: smooth flanks without grooves, roof lowered at both ends, long tail tier. |
| **Vulcan** | 45.0 / 45.0 | 38.6 | Industrial: 45 deg flat roof edge in place of the curve, twin rear pylons grown from the pod. |
| **Blizzard** | 45.0 / 45.0 | 38.6 | Softest section (power 3.0 edge), receiver antennas as the visible feature. Motors move 3.0 mm out. |
| **Hawk** | 39.4 / 46.2 | 30.1 | Deadcat with a real action-camera base: nose crest 8 mm lower, 8 mm to the pack, own strap. Pod tier step 0 so that the GPS fits. |
| **Fastback** | 42.9 / 42.9 | 30.3 | Pod roof falls from z 52 behind the pack to about z 38 at the tail, no GPS as today; wing on the pod, printed rear face down. |
| **Comet** | 45.8 / 45.8 | 35.6 | Low tail and round outlet as the nozzle. Leaves the unibody. |
| **Eagle** | 39.1 / 46.2 | 29.6 | Long nose, high brow over the lens, pod falling to about z 44 (no GPS as today). Leaves the unibody. |
| **Valkyrie** | 39.1 / 45.8 | 28.8 | Deadcat, split tail pod in two fins below z 60. Leaves the unibody. |

**Eagle's layout was run through the same code.** Arm, shroud, boot, tray, canopy, pod and VTX tray came out as single valid solids, with 0 clashes, 0 mm3 in the prop discs, and the arms sliding out. It needed three changes, which apply to Hawk and Valkyrie as well, and the second and third to Comet:
- Deck and canopy 2.6 mm wider per side. Strap slots 17.4 mm long, shifted 1.2 aft: use two 16 mm straps.
- Narrower tail, or the pod enters the rear prop discs: `HALF` (-101, 14.0) (-93, 15.7) (-86, 17.5) (-76, 20.8).
- `RIB_AFT = True`: the rear arm cuts the pod's side rib free, so a second rib runs aft.

The signatures are intent. None is modelled.

---

## 10. What a computer cannot settle

> **Built:** all of it is still open. Point 4's latch is gone, replaced by the two screws it suggests.

1. **Frequencies.** Tap-test one arm in the finished frame. Expect 180-215 Hz.
2. **Side strength.** Pull one arm sideways to 2 kN. Laminate bearing strength is assumed.
3. **Crash.** One metre is 3.1 J per foot; all of it on one arm is about 12.6 J, the same as the arm can store, so a one-foot landing from 1 m is at the limit, as today. The boot's force and stroke are unknown: press one, and drop a loaded frame.
4. **Clips.** Shroud lips and nose latches: 50 cycles, then at -10 and +50 deg C. The canopy latch is the riskiest new detail. If it fails, add two M3 x 8 at the nose; budget +2 screws and record it.
5. **Hex pockets.** 25 MPa in PETG at the assumed torque. Test for rounding.
6. **Motor plug.** The 28 x 12 x 5 bay fits a generic plug. No plug's drawing or current rating was confirmed.
7. **Boards.** Grommet heights vary; the stack is right only if the FC's top grommet lies between z 31 and 36.
8. **VTX and ESC temperature,** receiver range, GPS noise next to the VTX (26 mm apart).
9. **Hand feel.** Grip and grooves need a printed body and several hands. "Better than Apple or DJI" is a goal that no check can certify.
10. **Look of the pack.** It is still a bare brick on top. A printed cover would cost 20-25 g (estimate) and cooling; left out on purpose.

---

## 11. Evidence

> **Built:** these files were sketches and are not in the repository. What replaced them is each frame's `studies/`,
> `analysis.py`, `service.py` and `printcheck.py`.

| What | File |
|---|---|
| Carbon, prints, assembly | `c.py`, `s.py`, `w.py` |
| Clashes, prop discs / motion, room, view / stop positions | `ck1.py` / `ck2.py`, `F_ck2.log` / `stp.py` |
| Repo's own `check_screw` on 34 screws | `j.py` |
| Layer test | `sl.py`, `F_sl.log` |
| FEA | `f9.py`, `r2.log` (v1.2 and variants), `r3.log` (v2.0) |
| Hardware, side load, beam and root spring | `hw.py`, `bm.py` |
| GPS, CG, totals | `misc.py` |
| Ten layouts, Eagle | `fam.py`, `sib2.py` |
| Renders | `out/r_front_iso.png`, `r_side`, `r_tail`, `r_top`, `r_under`, `r_low` |

Known gaps in the model: 0.4 mm3 of GPS corner touches the pod (hence the 0.5 radius); the 1.0-1.1 mm latch is swept rigid, so its release is by hand calculation; prop, pack and board shapes are envelopes. The FEA mesh predates two small deck edits (0.3 g). The FEA has no bolt preload or damping.

---

## Appendix A: carbon, a sketch, not the frames' code (`c.py`)

```python
"""v2.0 merged spec, carbon. u along the arm, v across it. Scratch, not repo code."""
import math, numpy as np
from build123d import *
from griffin import params as P, geometry as GEO
T_B,T_A,T_C,T_D=2.5,8.0,2.5,2.5
ZA=T_B; ZC=ZA+T_A; ZF=ZC+T_C; BAY=25.0; ZD=ZF+BAY; ZT=ZD+T_D
UM=153.0; U_ROOT=27.0; U1=36.0; U2=76.0; U_EAR=82.0; W0=26.0; W1=15.0; PAD=35.6; U_PAD=16.0; U_IN=-2.0
TOE=(2.0,8.0)                 # catch tab outboard of the pad: reach past the disc, width
RHO=1.55e-3; WALL,GAP=1.6,0.35
CWIN=0.0                      # centre window half size, 0 = closed
CORE_HOLE=28.0
def aw(u):
    a,b=U_EAR,UM-U_PAD
    return W0 if u<=a else W1 if u>=b else W0+(W1-W0)*(u-a)/(b-a)
HALF=[(-101,15.2),(-93,17.0),(-86,19.2),(-76,22.4),(-64,26.6),(-52,31.0),(-42,34.2),(-32,36.0),(-20,36.4),(20,36.4),(32,36.0),(42,34.0),(52,30.6),(62,26.0),(70,21.4),(76,16.6),(79.5,12.0)]
def bw(y):
    ys=[p[0] for p in HALF]; bs=[p[1] for p in HALF]
    h=np.diff(ys); d=np.diff(bs)/h; m=np.zeros(len(ys)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(ys)-1):
        if d[i-1]*d[i]>0:
            w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    i=min(max(int(np.searchsorted(ys,y))-1,0),len(ys)-2); t=(y-ys[i])/h[i]
    return float((2*t**3-3*t**2+1)*bs[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*bs[i+1]+(t**3-t**2)*h[i]*m[i+1])
def ax(q): return math.degrees(math.atan2(*reversed(P.arm_dir(q))))
def strip(u0,u1,w): return GEO.rect(u0,-w/2,u1,w/2)
def arm_local():
    us=[U_ROOT+.3,U_EAR,UM-U_PAD,UM]
    f=GEO.poly([(u,aw(u)/2) for u in us]+[(u,-aw(u)/2) for u in reversed(us)])
    f+=Pos(UM,0)*Circle(PAD/2)
    f+=GEO.rect(UM+8,-TOE[1]/2,UM+PAD/2+TOE[0],TOE[1]/2)
    f=GEO.soften(f,1.6)
    f-=GEO.disc((U1,0),3.2)+GEO.disc((U2,0),4.2)+GEO.disc((UM,0),7.0)
    a,b=8.0,9.5
    for s in (1,-1):
        for t in (1,-1): f-=GEO.slot((UM+s*a,t*a),(UM+s*b,t*b),3.2)
    for x,y in ((11,0),(-11,0),(0,11),(0,-11)): f-=GEO.disc((UM+x,y),8.0)
    f-=GEO.slot((46.5,0),(65.5,0),9.0)
    return f
def core():
    f=None
    for q in ("front_right","front_left","rear_right","rear_left"):
        s=Rot(0,0,ax(q))*strip(-2,U_ROOT,26.0); f=s if f is None else f+s
    f=GEO.soften(f,3.0)
    for x,y in GEO.stack_holes(): f-=GEO.disc((x,y),3.2)
    if CORE_HOLE: f-=GEO.disc((0,0),CORE_HOLE)
    for q in P.QUADS:                      # trimmed 0.3 mm off every arm root: matters where front and rear arms are not in line
        f-=Rot(0,0,ax(q))*GEO.rect(U_ROOT,-W0/2-.3,U_ROOT+30,W0/2+.3)
    return f
def ears(u1=None,w=None):
    f=None; u1=u1 or U_EAR; w=w or W0
    for q in P.QUADS:
        s=Rot(0,0,ax(q))*strip(U_IN,u1,w); f=s if f is None else f+s
    return f
def bolts(f):
    for x,y in GEO.stack_holes(): f-=GEO.disc((x,y),3.2)
    for q in P.QUADS: f-=GEO.disc(P.on_arm(q,U1),3.2)+GEO.disc(P.on_arm(q,U2),4.2)
    return f
POD_SCR=[(19.0,-52.0),(-19.0,-52.0)]
LATCH=(18.6,55.5,62.0,2.0)      # centre x of the hook leg, y0, y1, leg thickness
def floor():
    in_=WALL+GAP
    ys=[-88+4*i for i in range(42)]; ys=[y for y in ys if y<=76]
    r=[(bw(y)-in_,y) for y in ys]
    f=GEO.poly(r+[(-x,y) for x,y in reversed(r)])+ears()
    f=GEO.soften(f,3.0); f=bolts(f)
    if CWIN: f-=GEO.soften(GEO.rect(-CWIN,-CWIN,CWIN,CWIN),4)
    f-=GEO.slot((0,-50),(0,-66),12.0)
    for x,y in POD_SCR: f-=GEO.disc((x,y),3.2)
    x,y0,y1,t=LATCH
    for s in (1,-1): f-=GEO.soften(GEO.rect(min(s*(x-t/2-1.7),s*(x+t/2+.15)),y0-.5,max(s*(x-t/2-1.7),s*(x+t/2+.15)),y1+.5),.8)
    f-=GEO.slot((0,58),(0,66),8.0)
    return f
def clamp():
    f=GEO.soften(ears(),6.0); f=bolts(f)
    if CWIN: f-=GEO.soften(GEO.rect(-CWIN,-CWIN,CWIN,CWIN),4)
    return f
def deck_outline():
    return GEO.rect(-30.2,-23.5,30.2,23.5)+GEO.poly([(-29.4,-29),(29.4,-29),(29.4,29),(-29.4,29)])+GEO.poly([(-24,-44),(24,-44),(29.4,-28),(29.4,28.5),(24,36.4),(-24,36.4),(-29.4,28.5),(-29.4,-28)])
def deck():
    f=GEO.soften(deck_outline(),3)
    for q in P.QUADS: f-=GEO.disc(P.on_arm(q,U1),3.2)
    for sx in (1,-1):
        for sy in (1,-1): f-=GEO.slot((sx*26.3,sy*2.6),(sx*26.3,sy*20.2),3.2)   # two 20 mm straps, side by side
    for x,y in GEO.stack_holes(): f-=GEO.disc((x,y),8.0)      # the stack's nuts: reached with the deck on, room for M3 x 40
    f-=GEO.soften(GEO.rect(-14,-39,14,0),4)
    return f
def masses():
    r=dict(arm=arm_local().area*T_A*RHO,core=core().area*T_A*RHO,floor=floor().area*T_B*RHO,clamp=clamp().area*T_C*RHO,deck=deck().area*T_D*RHO)
    r['skeleton']=4*r['arm']+r['core']+r['floor']+r['clamp']; r['total']=r['skeleton']+r['deck']; return r
def solids():
    o={"floor":GEO.prism(floor(),0,ZA),"clamp":GEO.prism(clamp(),ZC,ZF),"core":GEO.prism(core(),ZA,ZC),"deck":GEO.prism(deck(),ZD,ZT)}
    for q in P.QUADS: o["arm_"+q]=GEO.prism(Rot(0,0,ax(q))*arm_local(),ZA,ZC)
    return o
if __name__=="__main__":
    from griffin.checks import plate_web
    import itertools
    print({k:round(v,1) for k,v in masses().items()})
    for n,f in dict(arm=arm_local(),core=core(),floor=floor(),clamp=clamp(),deck=deck()).items():
        print(n,"pieces",len(f.faces()),"web",round(plate_web(f),2),"bbox",[round(x,1) for x in f.bounding_box().size])
    s=solids(); print("overlaps",[(a,b,round((x&y).volume,2)) for (a,x),(b,y) in itertools.combinations(s.items(),2) if (x&y) and (x&y).volume>.01])
```

## Appendix B: printed parts, a sketch, not the frames' code (`s.py`)

```python
"""v2.0 merged spec, printed parts. Scratch, not repo code."""
import math
from build123d import *
from griffin import params as P, geometry as GEO, gear as G
import c as C
from c import *
from griffin import gear as G
ZR=42.3; ROOF=1.8; Y_SPLIT=-48.0; Z_POD=52.0; U_SEAM=68.0; SEAM=0.5; Z_GROUND=-16.0
PIV=(0.0,52.5,24.5); XT_Y=-64.0; XT=(16.4,8.6,16.5)
box,cyl,prism,poly,rect=GEO.box,GEO.cyl,GEO.prism,GEO.poly,GEO.rect
P.MOTORS_V2={q:P.on_arm(q,UM) for q in P.QUADS}
def sbox(x0,y0,z0,x1,y1,z1): return box(min(x0,x1),y0,z0,max(x0,x1),y1,z1)
def roof(y): return ZR if y<=62 else ZR-(y-62)*(21.3/13) if y<=75 else 21.0-(y-75)*2.0
EDGE=(4.4,11.4,2.4)      # roof edge: width, height, exponent. 45 deg at the roof (prints roof down), rolls into the flank
def edge(b,zt,k=1.0,n=6):
    w,h,p=EDGE; w*=k; h*=k
    return [(b-w*(i/n)**p,zt-h+h*i/n) for i in range(n+1)]
def hsec(b,zt,ins=0.0,zb=0.0,ke=1.0):
    b-=ins; zt-=ins*1.1; k=ke*min(1.0,(zt-zb)/14.0)
    foot=[(b-.8,zb),(b,zb+.8)] if ins==0 else [(b,zb),(b,zb+.8)]
    return foot+edge(b,zt,k)+[(0,zt)]
def wire_y(y,h): return Wire.make_polygon([Vector(x,y,z) for x,z in h]+[Vector(-x,y,z) for x,z in reversed(h[:-1])],close=True)
def loft(ys,ins=0.0,zb=0.0,rf=roof,ke=1.0): return Solid.loft([wire_y(y,hsec(bw(y),rf(y),ins,zb,ke)) for y in ys],ruled=True)
TIER=0.8                 # the pod's upper tier steps in at the canopy's roof line: one shadow line, nose to tail
def psec(b,zt,ins=0.0,zb=0.0):
    e=edge(b-ins-TIER,zt-ins*1.1,.6); b-=ins
    foot=[(b-.8,zb),(b,zb+.8)] if ins==0 else [(b,zb),(b,zb+.8)]
    return foot+[(b,ZR-ins),(b-TIER,ZR+TIER-ins)]+e+[(0,zt-ins*1.1)]
def ploft(ys,ins=0.0,zb=0.0): return Solid.loft([wire_y(y,psec(bw(y),Z_POD,ins,zb)) for y in ys],ruled=True)
def yrange(a,b,extra=(),step=4):
    n=max(1,round(abs(b-a)/step)); return sorted({round(a+(b-a)*i/n,3) for i in range(n+1)}|{e for e in extra if a<e<b})
FLOW=[(36,48.5,7.0),(44,41.6,7.6),(50,36.2,8.1),(56,31.2,8.6),(61,27.3,9.0),(67.3,22.8,9.3),(68,22.7,9.4),(136,16.3,5.8)]
def flow(u):
    for a,b in zip(FLOW,FLOW[1:]):
        if a[0]<=u<=b[0]:
            t=(u-a[0])/(b[0]-a[0]); return a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])
T_SH=1.25                # shroud wall
def side(u): return aw(u)/2+.35+(1.75 if u<=U_SEAM else T_SH+.5-.5*min(1,max(0,(u-68)/14)))
def asec(q,u,ins=0.0,zb=0.0,n=5):
    zt,a=flow(u); s=side(u)-ins; zt-=ins; a-=ins*.5; c=s-a; h=1.4*c; zb=zb if not callable(zb) else zb(u)
    p=[(s,zb)]+[(a+c*(1-(i/n)**1.45),max(zt-h+h*i/n,zb+.2+.01*i)) for i in range(n+1)]+[(0,zt)]
    return Wire.make_polygon([Vector(*P.on_arm(q,u,v),z) for v,z in p]+[Vector(*P.on_arm(q,u,-v),z) for v,z in reversed(p[:-1])],close=True)
def aloft(q,us,**k): return Solid.loft([asec(q,u,**k) for u in us],ruled=True)
def aprism(q,u0,v0,u1,v1,z0,z1): return prism(Rot(0,0,ax(q))*rect(min(u0,u1),min(v0,v1),max(u0,u1),max(v0,v1)),z0,z1)
def room(g=GAP):
    k=Kind.ARC
    ps=[prism(offset(floor(),g,kind=k),-g,ZA+g),prism(offset(clamp(),g,kind=k),ZC-g,ZF+g)]
    ps+=[prism(offset(Rot(0,0,ax(q))*arm_local(),g,kind=k),ZA-g,ZC+g) for q in P.QUADS]
    ps.append(prism(offset(GEO.soften(deck_outline(),3),.5,kind=k),ZD-g,60))      # the deck lifts out through the roof
    ps+=[cyl(*P.on_arm(q,U1),ZF,ZD,7.0) for q in P.QUADS]
    return ps
def eye(grow=0.0):
    a=math.radians(31.4); return extrude(Plane(origin=(0,68.5,31.2),x_dir=(1,0,0),z_dir=(0,math.cos(a),math.sin(a)))*RectangleRounded(27+grow*2,27+grow*2,6+grow),amount=30,both=True)
SW=side(60)
STOP_SLOTS=(43.5,52.0); STOP_SX=14.0
def tilt_port(sx,d,s0=14.5,s1=60.0):
    a=math.radians(20); return G.along((sx*0.0+0,PIV[1],PIV[2]-14.0*math.tan(a)),(sx*math.cos(a),0,math.sin(a)),s0,s1,d)
def canopy():
    ys=yrange(-62.0,62)+yrange(62,79.5,step=2)[1:]
    foot=rect(-60,Y_SPLIT,60,90)
    for q in ("rear_right","rear_left"): foot=foot+poly([P.on_arm(q,u,v) for u,v in ((30,-SW),(90,-SW),(90,SW),(30,SW))])
    foot=prism(foot,-5,60)
    o=loft(ys)&foot
    c=loft([-63]+[y for y in ys if y<76.5]+[76.8],ins=WALL,zb=-1.0)
    us=[36,44,50,56,61,67.3,68]
    for q in P.QUADS: o=o+(aloft(q,us)&box(-90,-90,-5,90,90,ZR))
    out=o-c
    for q in P.QUADS: out=out-(aloft(q,us,ins=1.75,zb=-1.0)&box(-90,-90,-5,90,90,ZR-1.8))-aprism(q,66.2,-13.35,70,13.35,-1,18.5)
    # nose latch: two legs from the roof, stiffened to the flank, hook under the floor
    x,y0,y1,t=LATCH
    lg=None
    for s in (1,-1):
        l=sbox(s*(x-t/2),y0,-1.35,s*(x+t/2),y1,ZR-.5)+sbox(s*x,y0+2.2,19,s*(x+12),y0+3.8,ZR-.5)
        b=extrude(Plane(origin=(0,y0,0),x_dir=(1,0,0),z_dir=(0,-1,0))*Polygon(*[(s*a,z) for a,z in ((x,-1.35),(x+t/2-.3,-1.35),(x+t/2+1.2,-.55),(x+t/2+1.2,-.12),(x,-.12))][::s],align=None),amount=-(y1-y0))
        l=(l&(loft(ys,ins=.8,zb=-1.5)))+b; lg=l if lg is None else lg+l
    out=out-Compound(children=room())
    out=out+lg
    out=out-eye()-(eye().translate((0,-2.5,1.0)))
    usb=Plane(origin=(0,0,29.5),x_dir=(0,1,0),z_dir=(1,0,0))*RectangleRounded(15,8.5,2)
    out=out-extrude(usb,amount=60,both=True)
    for y in (-13,-18,13,18): out=out-box(-60,y-1.3,25.5,60,y+1.3,33.5)
    for sx in (1,-1):
        out=out+sbox(sx*11.5,PIV[1]-7,PIV[2]-3.8,sx*13.2,PIV[1]+4.2,ZR-.5)
    out=out-Pos(*PIV)*Cylinder(1.15,40,rotation=(0,90,0))
    for sx in (1,-1):
        out=out-tilt_port(sx,4.2,22.0)
        for y in STOP_SLOTS: out=out-box(sx*STOP_SX-5.2,y-1.1,ZR-3,sx*STOP_SX+5.2,y+1.1,ZR+1)
        for i in range(6):                                                              # grip grooves
            z=5+3*i; g=Polygon((36.4-.55,z),(37.5,z-.95-.4),(37.5,z+.95+.4),align=None)
            e=Pos(0,17,0)*extrude(Plane.XZ*g,amount=34); out=out-(e if sx>0 else mirror(e,Plane.YZ))
    return out
def shroud(q="front_right"):
    dr=lambda u: 0.0 if u<=U_EAR+1 else min(1.1,(u-U_EAR-1)/6*1.1)
    us=[68,76,82,83,89,95,110,124,136]
    o=aloft(q,us,zb=dr); i=aloft(q,us,ins=T_SH,zb=-1.0)
    out=(o-i)&aprism(q,U_SEAM+SEAM,-30,136,30,-2,40)
    pk=Rot(0,0,ax(q))*Pos(U2,0)
    boss=(prism(pk*Circle(6.0),ZF+.1,22.6)+aprism(q,U_SEAM+SEAM,-6.0,U2,6.0,ZF+.1,22.6))&o
    out=out+boss
    for u0,u1 in ((90,100),(119,129)):                        # snap lips under the arm
        for s in (1,-1):
            w0,w1=aw(u0)/2,aw(u1)/2
            def ring(z,r): 
                pts=[(u0,s*(w0+.35+.5)),(u1,s*(w1+.35+.5)),(u1,s*(w1-r)),(u0,s*(w0-r))]
                return Wire.make_polygon([Vector(*P.on_arm(q,u,v),z) for u,v in pts],close=True)
            out=out+Solid.loft([ring(1.1,-.3),ring(2.05,.75)],ruled=True)+Solid.loft([ring(2.05,.75),ring(2.42,.65)],ruled=True)
    out=out-prism(pk*Rot(0,0,0)*RegularPolygon(7.3/2,6,major_radius=False),ZF-1,18.6)-prism(pk*Circle(2.4),ZF,20.7)
    out=out-Compound(children=room())
    x,y=P.MOTORS_V2[q]
    out=out-cyl(x,y,12.3,60,2*19.0)-cyl(x,y,-5,12.3,2*20.1)-aprism(q,130.0,-20,150,20,-5,12.3)
    # relief slots beside the lips, so the wall flexes
    return out
RP=PAD/2
def boot0():
    m=UM; zg=Z_GROUND
    prof=[(RP,ZA),(RP,ZC+1.5),(RP+1.8,ZC+1.5),(RP+1.8,1.0),(18.7,-1.6),(18.5,zg+1.4),(17.6,zg+.2),(17.2,zg),(16.6,zg),(16.6,ZA-(RP-16.6))]
    b=Pos(m,0,0)*revolve(Plane.XZ*Polygon(*prof,align=None),Axis.Z)
    b=b-prism(offset(arm_local(),.1,kind=Kind.ARC)&rect(60,-40,m-5,40),ZA,ZC+3)
    h=lambda u,s,a: s*(aw(u)/2+a)
    for s in (1,-1):
        for lo,z0,a0,u1 in ((0,ZA,.35,m-15.0),(1,ZC+.1,-1.1,m-17.6)):
            u0=m-22.0; b=b+prism(poly([(u0,h(u0,s,a0)),(u1,h(u1,s,a0)),(u1,h(u1,s,2.0)),(u0,h(u0,s,2.0))]),z0,ZC+1.5)
    tb=revolve(Plane.XZ*Polygon((RP+.05,ZC+1.5),(RP+3.0,ZC+1.5),(RP+3.6,ZC+.9),(RP+3.6,ZA-.6),(RP+.05,ZA-4.2),align=None),Axis.Z)&prism(rect(5,-5.9,40,5.9),-10,20)
    b=b+Pos(m,0,0)*tb
    b=b-box(m+10,-TOE[1]/2-.1,ZA,m+RP+TOE[0]+.1,TOE[1]/2+.1,ZC+.1)
    b=b-prism(offset(arm_local(),.02,kind=Kind.ARC)&(rect(60,-40,m-10,40)+rect(m+14,-9,m+40,9)),ZA,ZC+.02)
    b=b-Pos(m,0,ZC)*Cylinder(17.25,10,align=GEO.MIN_Z)-Pos(m,0,ZA-30)*Cylinder(16.6,30,align=GEO.MIN_Z)
    return b
def boot(q="front_right"): return Rot(0,0,ax(q))*boot0()
def saddle():
    """TPU pad glued to the deck: the pair is the lid. Its edge fills the roof opening (0.1 squeeze). Prints flat."""
    z=ZT; op=GEO.soften(deck_outline(),3)
    s=prism(offset(op,.5+.05,kind=Kind.ARC),z,z+2.6)
    for sx in (1,-1):
        s=s-prism(rect(min(sx*24.4,sx*28.2),-22.0,max(sx*24.4,sx*28.2),22.0),z-1,z+20)
        s=s+sbox(sx*23.1,-21.5,z,sx*24.7,21.5,z+12)
    s=s-prism(GEO.soften(rect(-20.3,2,20.3,33.0),3),z-1,z+5)
    s=s-prism(GEO.soften(rect(-11.5,-34,11.5,-5),3),z-5,z+5)
    for q in P.QUADS: s=s-cyl(*P.on_arm(q,U1),z-1,z+20,6.4)
    for x,y in GEO.stack_holes(): s=s-cyl(x,y,ZD-3,z+20,8.0)
    return s
def front_stop(long=False,ys=STOP_SLOTS[0]):
    """Two prints of one part: the wall behind its blades (packs 85 and 94) or ahead of them (95 and 103)."""
    z=ZR+.02; w0,gl=(-6.5,5.5) if not long else (2.9,3.5)
    b=box(-20,w0,z,20,w0+3.6,z+12.5)+box(-20,min(w0,-2.5),z,20,w0+3.6+gl,z+.78)
    for sx in (1,-1):
        b=b+box(sx*STOP_SX-5,-.95,ZR-ROOF-.1,sx*STOP_SX+5,.95,z+.2)
        for t in (1,-1): b=b+(sbox(sx*STOP_SX+t*5.0,-.95,ZR-ROOF-1.5,sx*STOP_SX+t*3.4,.95,ZR-ROOF)+sbox(sx*STOP_SX+t*5.7,-.95,ZR-ROOF-1.2,sx*STOP_SX+t*3.4,.95,ZR-ROOF-.15))
        g=extrude(Plane(origin=(sx*17,0,0),x_dir=(0,1,0),z_dir=(1,0,0))*Polygon((w0+3.5,z),(w0+3.6+gl,z),(w0+3.5,z+9),align=None),amount=1.2,both=True)
        b=b+g
    b=b-box(-8,w0+4.7,z-3,8,w0+30,z+20)
    if long: b=b-box(-8,-20,z-3,8,w0-1,z+20)
    return Pos(0,ys,0)*b
YR=lambda z: -93.0-6.0*z/Z_POD         # raked tail plane
SMA=(0.0,-96.5,34.0)
def tail_cut(off=0.0):  # everything aft of the raked plane
    return extrude(Plane(origin=(-60,0,0),x_dir=(0,1,0),z_dir=(1,0,0))*Polygon((YR(-10)+off,-10),(YR(80)+off,80),(-140,80),(-140,-10),align=None),amount=120)
VT=dict(x=12.5,y0=-79.0,y1=-38.0,z0=4.3,z1=16.3)
GPSB=(-12.4,-95.2,42.3,12.4,-70.4,50.3)
RXB=[(15.6,-77.5,20.5,19.6,-59.5,33.5)]
def rx_bore(sx,s0,s1,d): 
    v=(sx*.42,-.50,.757); n=math.sqrt(sum(a*a for a in v)); return G.along((sx*17.0,-63.5,44.5),tuple(a/n for a in v),s0,s1,d)
def lip():
    r=lambda i:[(max(bw(y)-i,1.),y) for y in yrange(-92,-78)]
    def w(i,z):
        p=[(x,max(y,-92+i)) for x,y in r(i)]; p=p+[(-x,y) for x,y in reversed(p)]; return Wire.make_polygon([Vector(x,y,z) for x,y in p],close=True)
    out=prism(poly((lambda p:p+[(-x,y) for x,y in reversed(p)])(r(0))),-2.65,0.02)
    return out-Solid.loft([w(1.7,.05),w(4.4,-2.7)],ruled=True)
RIB_AFT=False
def pod():
    y0,y1=Y_SPLIT-SEAM,-100.0; rf=lambda y:Z_POD
    ys=yrange(y1,y0); T=1.4
    o=ploft(ys); i=ploft([y for y in ys]+[y0+1],ins=T,zb=-1)-tail_cut(1.5)
    out=o-i
    # front wall above the canopy's roof: the pack's rear datum; open below for the lead and the air
    out=out+(o&box(-40,y0-2.2,ZR-1.6,40,y0,60))
    # cheeks: cup the pack's rear corners and hold the canopy's rear rim down
    for sx in (1,-1):
        ck=extrude(Plane(origin=(0,y0+3.6,0),x_dir=(1,0,0),z_dir=(0,-1,0))*Polygon(*[(sx*a,z) for a,z in ((23.3,ZR+.1),(28.4,ZR+.1),(27.6,ZR+3),(25.4,ZR+6),(23.3,ZR+6))][::sx],align=None),amount=6.0)
        out=out+ck
    out=out+(lip()&box(-40,-93,-3,40,-77,.05))
    # XT60 well: walls, a ledge under the socket, zip-tie slots
    w,h,l=XT; zt=Z_POD
    well=box(-w/2-1.6,XT_Y-h/2-1.6,zt-l-1.6,w/2+1.6,XT_Y+h/2+1.6,zt-.2)
    well=well+Solid.loft([Wire.make_polygon([Vector(x,y,zt-l-1.6) for x,y in ((-w/2-1.6,XT_Y-h/2-1.6),(w/2+1.6,XT_Y-h/2-1.6),(w/2+1.6,XT_Y+h/2+1.6),(-w/2-1.6,XT_Y+h/2+1.6))],close=True),Wire.make_polygon([Vector(x,y,zt-l-1.61) for x,y in ((-w/2-1.6,XT_Y-h/2-1.6),(w/2+1.6,XT_Y-h/2-1.6),(w/2+1.6,XT_Y+h/2+1.6),(-w/2-1.6,XT_Y+h/2+1.6))],close=True)],ruled=True)
    out=out+well-box(-w/2,XT_Y-h/2,zt-l,w/2,XT_Y+h/2,zt+2)-box(-6.6,XT_Y-h/2,zt-l-5,6.6,XT_Y+h/2,zt)
    # GPS shelf hung from the roof
    x0,gy0,z0,x1,gy1,z1=GPSB
    for sx in (1,-1):
        pr=[(12.65,zt-1),(14.05,zt-1),(14.05,z0-1.6),(12.65,z0-1.6),(11.5,z0-.45),(12.65,z0+.7)]
        g_=extrude(Plane(origin=(0,gy1-3,0),x_dir=(1,0,0),z_dir=(0,1,0))*Polygon(*[(-sx*a,z) for a,z in pr],align=None),amount=-18.0)
        out=out+(g_&o)
    # columns for the two inserts: a boss, a 45 deg cap and one rib to the flank (prints roof down)
    for sx in (1,-1):
        c1=cyl(sx*19,-52,ZA,13.0,8.0)+Pos(sx*19,-52,13)*Cone(4.0,.4,3.6,align=GEO.MIN_Z)
        rb=extrude(Plane(origin=(0,-53.2,0),x_dir=(1,0,0),z_dir=(0,-1,0))*Polygon(*[(sx*a,z) for a,z in ((19,ZA+3),(34,ZA+3),(34,32.5),(19,17.5))],align=None),amount=-2.4)
        if RIB_AFT:                                    # rear arms steeper than 45 deg cut the side rib free: a second one runs aft
            d=Vector(sx*8.5,-13.5,0); L=d.length; d=d/L; o_=Vector(sx*19,-52,0)
            pl=Plane(origin=o_,x_dir=d,z_dir=d.cross(Vector(0,0,1)))
            c1=c1+extrude(pl*Polygon((2,ZA+5),(L,ZA+5),(L,17.5+L),(2,19.0),align=None),amount=1.2,both=True)
        out=out+((c1+rb)&ploft(ys,ins=.4,zb=-.5))
    for sx in (1,-1): out=out-cyl(sx*19,-52,-1,11.5,3.4)-cyl(sx*19,-52,ZA-.1,11.5,4.0)
    out=out-tail_cut()
    d=P.sma_dir()
    out=out+(G.along(SMA,d,-9.0,-2.0,12.0)&o)-G.along(SMA,d,-16,20,6.6)
    out=out-tail_cut()
    for x in (-9.9,-3.3,3.3,9.9): out=out-box(x-2.4,-105,6,x+2.4,-88,25.5)
    for sx in (1,-1): out=(out+(rx_bore(sx,-11,6,7.0)&o))-rx_bore(sx,-14,20,4.2)
    out=out-box(-9,Y_SPLIT-6,ZR-6,9,Y_SPLIT+1,ZR-1.6)
    for q in ('rear_right','rear_left'): out=out-aprism(q,20,-SW-.45,90,SW+.45,-1,ZR+.05)
    k=Kind.ARC
    out=out-prism(offset(floor(),GAP,kind=k),-GAP,ZA+GAP)-prism(offset(clamp(),GAP,kind=k),ZC-GAP,ZF+GAP)
    return out
def vtray():  # noqa
    v=VT; x,y0,y1=v["x"],v["y0"],v["y1"]; z=ZA+.02
    t=prism(GEO.soften(rect(-x-1.8,y0-1.8,x+1.8,y1-3),1.5),z,ZA+1.7)
    for sx in (1,-1): t=t+sbox(sx*(x+.1),y0-1.8,z,sx*(x+1.6),y1-10,ZA+7.0)+sbox(sx*(x+1),-51.9,z,sx*27.4,-47.5,ZA+1.7)+sbox(sx*23.6,-53.0,z,sx*27.4,-47.5,ZA+2.98)
    t=t+box(-x-1.6,y0-1.6,z,x+1.6,y0-.1,ZA+7.0)-prism(GEO.slot((0,-50),(0,-72),13.0),0,9)
    for sx in (1,-1):
        t=t-cyl(sx*19,-52,0,9,8.6)-sbox(sx*14.95,-62,0,sx*23.4,-52,9)
        for y in (-55,-73): t=t-sbox(sx*(x-1.6),y-1.6,0,sx*(x+3),y+1.6,ZA+1.0)-sbox(sx*(x-1.6),y-1.6,0,sx*(x-.1),y+1.6,9)-sbox(sx*(x+0),y-1.6,0,sx*(x+3),y+1.6,ZA+3.4)
    return t
HEX=lambda af,x,y,z0,z1,rot=0: prism(Pos(x,y)*Rot(0,0,rot)*RegularPolygon(af/2,6,major_radius=False),z0,z1)
def tray():
    """hidden: post sockets, stack spacers with nut pockets, capacitor saddle, camera cheeks. No screws of its own."""
    s=None
    for x,y in GEO.stack_holes():
        b=cyl(x,y,ZF,17.0,8.4); s=b if s is None else s+b
    h=15.25
    for p0,p1 in (((h,h),(-h,h)),((h,-h),(-h,-h)),((h,h),(h,-h)),((-h,h),(-h,-h))): s=s+prism(GEO.slot(p0,p1,2.4),ZF,ZF+1.4)
    for q in P.QUADS:
        x,y=P.on_arm(q,U1); sg=P.sign(q)
        s=s+prism(GEO.slot((sg[0]*h,sg[1]*h),(x,y),3.0),ZF,ZF+1.6)+cyl(x,y,ZF,19.0,9.4)
    y=31.0; zc=ZF+1.5+6.5
    s=s+prism(rect(-9,14,9,38.5),ZF,ZF+1.4)+box(-9,y-7.2,ZF,9,38.5,zc-1.0)
    s=s-Pos(0,y,zc)*Cylinder(6.7,40,rotation=(0,90,0))-box(-1.8,y-9,ZF+.0,1.8,y+9,ZF+1.4)-box(-6.5,16.5,ZF-1,6.5,y-8.5,ZF+5)
    for x,yy in GEO.stack_holes(): s=s-cyl(x,yy,ZF-1,20,3.4)-HEX(5.7,x,yy,ZF-1,20)
    for q in P.QUADS: s=s-HEX(5.7,*P.on_arm(q,U1),ZF-1,30)
    s=s-box(-23.3,-22.55,15.3,23.3,22.55,40)+Compound(children=[cyl(x,yy,15.0,17,8.4)-HEX(5.7,x,yy,14,20) for x,yy in GEO.stack_holes()])
    s=s-prism(offset(clamp(),.35,kind=Kind.ARC),ZC-1,ZF)
    return s
RH=dict(canopy=1.27e-3,pod=1.27e-3,shroud=1.27e-3,tray=1.27e-3,boot=1.21e-3,saddle=1.21e-3,stop=1.21e-3,vtray=1.21e-3)
def allparts(only=None):
    f=dict(canopy=canopy,pod=pod,saddle=saddle,stop=front_stop,tray=tray,vtray=vtray)
    for q in P.QUADS: f["shroud_"+q]=(lambda q=q:shroud(q)); f["boot_"+q]=(lambda q=q:boot(q))
    return {n:g() for n,g in f.items() if not only or n.split('_')[0] in only or n in only}
```

---

## Amendment 1 (overrides decision 10, section 4.2 and every count that follows from it)

The canopy carries the FPV camera, so its nose is not held by snap latches. Two M3 x 8 button screws go up
through the floor at the nose into M3 x 5.7 inserts in canopy bosses whose faces touch the floor (same joint
as the tail pod). Delete the two latches and their floor slots. Expected: 38 fitted screws, about 445 g,
skin off = 4 screws, camera out = 6. Recompute every figure; publish what the code gives.
