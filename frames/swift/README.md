# Swift 7"

> Long-range bones in a camera-drone suit: faceted graphite, orange arms, a light bar across the nose, four short legs.

![Swift 7", assembled, from the front](exports/renders/hero.png)

Swift is a 7" long-range frame that looks like a camera drone: a wide, low graphite body with crisp facets and a flat top,
arms cut to the same facets in one bright orange, a light bar under the camera and four short TPU legs. It carries the
same hardware as [Droplet 7"](../droplet/).

This revision has a new skeleton. The 5 mm plate with its soft arms is gone. In its place stands a **glued carbon box**, the
arms' lowest mode, an open defect until now, meets its gate with the numbers assumed here, and the frame weighs 39 g less.

> [!IMPORTANT]
> Every figure here is geometry and arithmetic with assumed material values. **Nothing has been cut, glued, printed or
> flown.** Read [what is not proven](#what-is-not-proven) before you order carbon.

## At a glance

| | |
|---|---|
| Class | 7" long range, camera-drone styling (Shell Line) |
| Props | 7" (177.8 mm), 27.3 mm between tips |
| Wheelbase | 290 mm, true X |
| Motors | 2807, M3 on a 19 mm circle, leads towards the body |
| Skeleton | a glued box: 2 mm upper skin, 1.5 mm lower skin, eight identical 2 mm webs; a 2 mm deck on 4 standoffs |
| Lowest arm mode | **264 Hz** with 59 g motors and a 450 g pack; the gate is 250 Hz. Hover: 108 to 138 Hz |
| An arm holds | **1205 N** up and **2592 N** sideways at the motor, every glue line in shear left out |
| Frame mass | **285.8 g**: 130.9 g carbon, 4.3 g glue (an estimate), 32.4 g hardware, 118.3 g prints (solid) |
| Stack | 30.5 × 30.5, SpeedyBee F405 V4 + BLS 55A class |
| Video | analog, Rush Tank Max Solo class VTX, one SMA pigtail, one lollipop antenna |
| Camera | 19-22 mm analog, 20-45° tilt, inside the nose |
| Battery | on the deck, two straps: a 6S LiPo up to 45 × 80 × 45 mm, or a 6S1P 21700 Li-ion pack (3 × 2 cells, 66 × 72 × 45 mm) |
| Arms' prints | one cover and one boot with its landing leg, the same on all four arms, no screws |
| Stance | four TPU legs; everything else rides at least 10.4 mm above the ground |
| Light bar | 24 × 3.2 mm across the nose: a clear PETG light pipe, a short LED strip on its back |
| Print bed | everything fits 180 × 180 mm |
| Checks | skeleton 55/55, box 11/11, joints 17/17, skin 3/3, service 11/11, arms 6/6, 13 printed parts (9 with 7/7, 4 with 8/8), no clashes |

Masses are what `swift check` prints. [`exports/manifest.json`](exports/manifest.json) rounds part by part, so its carbon reads
130.8 g and its prints 118.9 g.

## What changed, and why

| | The 5 mm plate | The box |
|---|---:|---:|
| Lowest mode of the free aircraft, 3D study, 55 g motors and a 320 g pack | 58 Hz | **270 Hz** |
| Upward load on an arm | 571 N | **1205 N** |
| Sideways load on an arm | 1602 N | **2592 N** |
| Frame, prints solid | 324.5 g, no glue in it | **285.8 g**, glue included |
| Skeleton: carbon, spacers, standoffs, glue | 129.8 g | 139.3 g, limit 140 g |
| Prints, solid | 155.9 g | **118.3 g** |
| Screws fitted | 64 of 7 kinds | **40 of 4 kinds** |
| Prints on the arms | 20 pieces, 7 designs | **8 pieces, 2 designs** |
| Screws to a cracked motor cup | 2 | **0** |
| Screws to a worn leg | 4 | **0** |
| Top shell's limit for walls under 0.9 mm | 6 % of its surface | **3 %**; it has 1.3 % |

The box costs something too:

- **An arm is wide and deep**: 31 mm over the cover and 24 to 27 mm deep. It shades more of the prop's disc and shows a
  larger front than the old arm, which tapered to 14 mm of carbon.
- **Somebody has to glue it.** An evening's work, and the glue decides more than any dimension.
- **A broken arm still costs the whole skeleton**, as it did before.
- **More cutting**: 12.9 m of cut edge, most of it in the webs.
- **The hull rides a little lower**: 10.4 mm over the ground, where the old belly had 12.

Four things were wrong before, not only weak:

- **The arms' 87 Hz was too kind.** It came from a beam on a rigid root. The plate between the arms gives as well, and
  the 3D study finds 58 Hz for the same plate.
- **The motor holes did not fit a motor.** They were drilled on the corners of a 16 and a 19 mm *square*. Makers put them
  on a *circle* of 19 mm (2807), 9.5 mm from the axis and not 13.4. The pads now fit that circle, and only that one.
- **The top shell did not lift off.** The light pipe and its LED strip sat under the camera's window and met the lens on the
  way up. Nobody had tried the path. The light bar has moved down into the hull's nose, right under the seam, and the shell
  comes off over the camera.
- **Half of the arms' prints came in a left and a right hand.** One cover now fits all four arms.

![The box without its upper skin: eight identical webs between the skins](exports/renders/box_open.png)

## The carbon box

- **Upper skin, 2 mm:** the body, the arms, the motor pads. The stack, the motors and the prints stand on it.
- **Lower skin, 1.5 mm:** the arms' X alone, with wide rounds in its crotches at nose and tail.
- **Eight webs, 2 mm, all alike:** straight strips on edge, two to an arm. They stand *outside* the motor's screws, so the
  box reaches the motor whole, and draw together towards the hub, where neighbours meet with 0.24 mm between their corners.
- **Tabs:** 15 on each web, 8 mm long, through both skins. Beside each one the cutter dips 1 mm into the web's edge. A 2 mm
  bit leaves no round in the tab's root that way, and the web sits flat on the skin.
- **Windows** between the webs, three to an arm in both skins, take the weight out where it does least.
- **The motor bolts to the upper skin alone**, with four M3 × 5 from below. The lower skin has a hole under each for the
  head and the key. No plastic in the grip, no washer.

**Mind the fibres.** Every file in [`exports/cnc/`](exports/cnc/) is `weave0`: the cloth runs along the drawing's X axis.
The skins are already turned by 45 degrees, so their arms lie along X and Y, and the web is turned so that its cloth runs
at 45 degrees to its length. The cutter must not rotate a part to save sheet.

![Cut sheet, the fibres left to right](exports/renders/cut_sheet.png)

### How the arms ring

A 7" prop shakes its arm once per turn. In a hover that is 108 to 138 Hz with this frame, from the lightest pack to the
heaviest. The gate is 250 Hz, and at least 27 % above the top of that band, whichever is higher, **with the heaviest
motor and pack the frame names**. `swift check` fails if an arm misses it.

| Lowest mode of the free aircraft | 3D study | Beam on fitted root springs |
|---|---:|---:|
| 55 g motors, 320 g pack | 270 Hz | 270 Hz |
| **59 g motors, 450 g pack: the gate** | **264 Hz** | **264 Hz** |
| The same, every tab slot empty (gate 175 Hz) | 245 Hz | |
| The same, a laminate of 50 GPa instead of 60 | 244 Hz | |
| The old 5 mm plate, 55 g motors, 320 g pack | 58 Hz | |

The study is [`studies/arm_fea.py`](studies/arm_fea.py): the right half of the aircraft, free in the air, with each
motor and prop, and the boot with its leg, as rigid bodies at their real heights. `swift check` uses the beam in
[`src/swift/arm.py`](src/swift/arm.py), whose root springs are fitted to the study, and takes the lower of the two. A
test fails if the box and the study no longer belong together.

What the gate does not say:

- **A softer laminate misses it.** At 50 GPa the mode falls to 244 Hz. That is **open**, and the check prints it so. It
  is still well above the hover. A tap test on a real skeleton decides.
- **Fast flight comes closer.** By an estimate, the 27 % last up to a level speed of 23 m/s. At 25 m/s the props turn at
  232 Hz, 12 % below the lowest mode. At full throttle they pass through the modes, as on every 7" frame of this
  mass. The flight controller's RPM filter belongs to the build.
- **The blades' own beat**, three per turn, covers 325 to 413 Hz in a hover. The mode in which all four arms move
  together lies at 336 Hz, inside it. How loud that is depends on the damping, which nobody knows.

### What an arm holds

By hand, at the motor, with 600 MPa for the carbon and Longbow's figures for tabs and slots. "Bare tabs" means no glue holds
in shear anywhere; only the slots' round ends are filled.

| Part | Gives at, N |
|---|---:|
| Up: lower tabs, bare | 1205 |
| Up: upper tabs, bare | 1550 |
| Up: lower skin | 2171 |
| Up: upper skin | 2922 |
| Up: pad, from the screws to the webs | 7537 |
| Up: webs in shear | 8850 |
| Side: both skins, slots empty | 2592 |

Every tab is counted with its own load, not with an equal share: the outermost lower one carries 0.75 N for each newton at
the motor. The limits are 1000 N up and 1600 N sideways.

## The skin

- **Faceted, not round.** The body's section runs up a straight skirt over the carbon's edge, then a side drafted in at 8
  degrees, then a bevel, then a flat top 72 % as wide as the body. The arms are cut to the same facets: an upright side, a
  bevel at 45 degrees, a flat top that falls from a high root to the motor.
- **One limb from the body to the motor.** The body's graphite shells grow out into each arm's root, and the orange
  cover goes on from there. The seam between them is an arc, and the parting line runs on as a fine groove to the
  motor's cup.
- **One cover, one boot, four places.** The body is not the same fore and aft, so its shells carry the roots, and what
  is left of an arm is the same everywhere.
- **The seam is flush.** Root and cover are cut from the same solid, and `swift check` measures their heights on both
  sides of the seam at eleven places on each arm: less than 0.01 mm apart. A printer adds its own error to that.
- **The cover** snaps over both skins from above. Four small hooks, 0.8 mm deep, reach under the lower skin's edge. Both
  their faces lean at 45 degrees: one leads the hook in, the other lets it go again. By a solid model
  ([`studies/snap_fea.py`](studies/snap_fea.py), printed PETG at 1.9 GPa, friction 0.3, both assumed) 16 N on the roof
  push a cover on, 13 N pull it off, and its walls see 0.21 % of strain. Prop off, pull at the cup, and the motor's
  leads lie open from the motor to the body.
- **The boot and the leg are one TPU part.** Its rim snaps over the lower skin's edge from below. Under the cup it runs
  down in a hollow cone at 45 degrees to a foot 16 mm across. Four wells go through it: the carbon stands on their
  walls, and the motor's screws stay in reach through them. It goes on before the cover: the cup leaves its rim only
  0.15 mm, and the rim has to open by 1 mm.
- **The hull** replaces the belly shell and its pad: a flat sole, a chamfer that sweeps up at nose and tail, a skirt.
  Its floor is open along the carbon X, so every stack bolt is in reach with everything fitted, and holes in the tail
  let air to the VTX's fan. The sole closes round the four screws' recesses.
- **The light bar** is an opening in the hull's nose, up against the seam. The top shell closes it from above, so
  nothing has to bridge it in the print. The light pipe is its own part in clear PETG: a flat-backed block glued behind
  the wall, with a tongue that ends flush with the outside. The LED strip is taped to its back, and its plug goes up to
  the boards through a slot in the upper skin.
- **Colour:** graphite body, orange arms, near-black TPU, a clear pipe. The accent is a spool swap, nothing more. No
  particular product or brand was copied, only the general character of a modern camera drone.

![The light bar under the camera window](exports/renders/light_bar.png)

![From below: the carbon X in the hull's open floor, and the four landing legs](exports/renders/belly.png)

![Tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan](exports/renders/tail.png)

## The hardware it is sized for

Every envelope is a published size, rounded up a little.

| Part | Modelled, mm | Source | Confidence |
|---|---|---|---|
| FC | 42 × 40 × 8; 8.0 at the bolt holes | SpeedyBee F405 V4: 41.6 × 39.4 × 7.8, 30.5 | high |
| 4-in-1 ESC | 46 × 44.5 × 8.5; 8.1 at the bolt holes | SpeedyBee BLS 55A: 45.6 × 44 × 8.1 | high |
| Rush Tank Max Solo | 25 × 41 × 12 | seller: ~40 × 24 × 10.5; plus its fan | **medium** |
| Camera | 22 × 22, lens Ø14 | the largest 22 mm analog; 19 mm with TPU shims | high |
| ELRS receiver | 18 × 13 × 4 | typical | medium |
| Capacitor | Ø13 × 27 | 1000 µF 35 V or 680 µF 50 V, Ø12.5 × 25 | high |
| Lollipop antenna | stem Ø8 × 30, head Ø26 × 12 | typical 5.8 GHz | medium |
| Motor | Ø34 × 20, four M3 on a 19 mm circle, lead sleeve 7.4 wide out to 22.5 from the axis | drawing of a Hobbywing 2807; T-Motor states the same circle for its 2807 | high |
| Motor leads | three, Ø2.4, side by side | 18 AWG silicone | medium |
| LED strip | 24 × 5 × 2.2 | WS2812-2020, 4 LEDs, 5 mm wide, on tape | medium |
| LiPo battery | 45 × 80 × 45 | the largest 6S LiPo the deck is checked with | medium |
| Li-ion battery | 66 × 72 × 45 | 6S1P: 3 × 2 cells of 21.7 × 70 mm, plus their wrap | medium |
| Battery lead | two Ø4.5 wires, XT60 pair 16.4 × 8.6 × 34 | 12 AWG silicone wire | medium |

**Check your motor.** Its screws must lie 9.5 mm from the axis and at 45 degrees to its leads. Not checked: 2806.5 motors.
Heavier ones than 59 g are outside what was calculated.

**There is no "SpeedyBee F407".** No such model could be found: SpeedyBee makes the F405 (V4, V5, Mini, AIO). The frame
takes a 30.5 stack of the F405 V4 / BLS 55A class.

**Rush Tank Max Solo:** the dimensions come from a seller, and the VTX has no standard mounting holes. It lies in a printed
tray on four M2 screws and is held by a strap. **Test-fit your VTX before you print the tray.**

## Design decisions, and why

- **290 mm wheelbase.** The smallest round size at which the prop discs stay off the skin
  ([`exports/analysis/studies.txt`](exports/analysis/studies.txt)):

  | Wheelbase, mm | Prop tip gap, mm | Skin to prop disc, mm |
  |---:|---:|---:|
  | 280 | 20.2 | −2.4 (overlaps) |
  | 285 | 23.7 | −0.1 (overlaps) |
  | **290** | **27.3** | **+2.2** |
  | 300 | 34.3 | +6.9 |
  | 310 | 41.4 | +11.6 |

- **A box and not a thicker plate.** The plate's hub was as soft as its arms. A box is 16.5 mm deep, grows downward and
  leaves the stack, the props and the deck where they were.
- **The webs outside the motor's screws.** Between them the box would end short of the motor. That makes the arm 28 mm wide.
- **The body is wider than Droplet's**, 58 mm of carbon at the middle and not 54, and its crest stands less than 1 mm
  over the deck. It reads low and wide, with a flat top.
- **The parting line** stays at half the height of the old plate. The top shell sits on it from above, the hull hangs
  under it.
- **The SMA is raked 45° up**, so the lollipop runs back and up and touches no prop disc.
- **The camera** sits in a cradle on the nose, tilting 20-45°. Its side screws go in before the top shell does, which is why
  the nose has no screws. A 19 mm camera gets two 1.5 mm TPU shims.
- **It stands on four legs.** Their feet lie in one plane. The hull rides 10.4 mm over it, the light bar 21.5 mm, the
  lower edge of the camera's window 31.6 mm.

## How it is held together

`swift check` tests every joint: the hole, the thread, the screw's length, its seat, room for its head and a straight path
for its driver. A part without screws is shaken 0.6 mm in six directions and must run into something every time. Every
printed piece (20 of them) has to trace a chain of joints back to the carbon.

| Joint | How it holds | What locks it |
|---|---|---|
| Webs to skins | 8 mm tabs through both skins, epoxy on tabs and edges | the glue |
| Hub | four M3 × 40 stack bolts from below: washer, lower skin, 13 mm aluminium spacer, upper skin | a thin nut on the upper skin |
| Stack | the same bolts go on through the ESC, a 1 mm nylon washer, the FC and shims into 7 mm hex standoffs. [The clamp depends on your boards](#the-clamp-depends-on-your-boards) | the standoff |
| Motors | four M3 × 5 each, from below, into the motor through the upper skin | medium threadlocker |
| Hull | four M3 × 12 from below, through the upper skin, into nuts that wait in the camera cradle and the VTX tray | nyloc |
| Top shell | trapped under the deck's edge; four M3 × 5 pull the deck down onto the standoffs | medium threadlocker |
| Cover | four hooks under the lower skin's edge, the motor's cup, the body's root | its shape |
| Boot with its leg | a rim over the lower skin's edge; the cup round it keeps it from opening | its shape |
| Battery mat | contact adhesive on the deck | |
| Light pipe | clear CA or epoxy, 48 mm² behind the hull's nose | the glue |
| Camera cradle, capacitor cradle, VTX tray | M2 × 5 screws from below, into printed bosses | |

### Hardware

The motors, the electronics, the zip tie and the straps are not in this list. Each M2 screw cuts its own thread in the
plastic; the camera's go into threads the maker put there.

| What | Qty | g | Where |
|---|---:|---:|---|
| M2 x 5 pan head screw | 12 | 2.6 | camera, vtx, cap |
| M3 x 5 button head screw | 20 | 9.5 | stack, motor |
| M3 x 12 button head screw | 4 | 3.2 | hull |
| M3 x 40 button head screw | 4 | 8.3 | stack |
| M3 nyloc nut | 4 | 2.4 | hull |
| M3 washer, 7 mm | 4 | 0.5 | stack |
| contact adhesive | - | - | battery_pad |
| clear CA or epoxy | - | - | light_pipe |
| M3 thin nut, 2.4 mm (locks each stack bolt to the carbon) | 4 | 1.4 | stack |
| M3 nylon washer, 1 mm (between the boards) | 4 | 0.1 | stack |
| M3 shim, 3 x 6 mm, DIN 988, 0.5 mm (on the FC; pick them to your own boards) | 4 | 0.3 | stack |
| aluminium spacer, 6 x 13 mm, for M3 (between the skins) | 4 | 2.8 | stack |
| M3 x 7 mm aluminium hex standoff, 5 mm across flats | 4 | 1.3 | stack |

That is 32.4 g in all, and 4.3 g of epoxy on top.

### The clamp depends on your boards

A bolt does not clamp a board at its overall height. It clamps the silicone grommet in the board's hole, which also
soft-mounts it. The standoffs carry the deck, so their height is fixed, and what lies under them has to fill the space:

| Between the lock nut and the standoff | mm | Where the number comes from |
|---|---:|---|
| the ESC, at its grommets | 8.1 | sellers' packing lists for the SpeedyBee F405 V4 / BLS 55A stack |
| nylon washer | 1.0 | |
| the FC, at its grommets | 8.0 | the same lists, and 16.1 mm for the two boards together |
| shims, 3 × 6 mm, DIN 988 | 0.5 | they come in 0.1, 0.2, 0.3 and 0.5 mm |
| **together** | **17.6** | the check fails on any gap over 0.02 mm |

**Measure your own boards** and pick shims to reach 17.6 mm. A stack that is already taller than that without shims does
not fit. How firmly the soft grommets hold is not proven.

![Under a motor: its four screws stay in reach through the landing leg](exports/renders/boot.png)

## Getting at things

| Job | What comes off |
|---|---|
| A cracked cover or cup | the prop. Pull the cover straight up by its cup: no screw |
| A worn leg | the prop and the cover. Then peel the boot off downward, leg and all: no screw |
| Tighten a motor's screws, the stack's bolts or the hull's | nothing |
| A motor off its arm | the prop, the cover, its four screws |
| Its leads off the ESC | the same, and the battery, the deck and the top shell |
| The hull | its four screws, then straight down, as far as the LED strip's plug lets it |
| USB to the flight controller | one TPU plug, on either flank |
| Deck screws | the battery: they are open through holes in the mat |
| The camera, its tilt and the boards | the battery, the deck, the top shell |
| A broken arm | everything: it moves over to a new box |

**The top shell does not come straight up**: the camera's lens reaches out over the sill of its window. Lift it 10 mm,
push it 3 mm forward, then lift it off. Fitting it is the same way back. `swift check` moves the shell along that path,
and the hull, a cover and a boot along theirs, in steps of 2 mm past everything that is still fitted. The camera stands
at 20, 30 and 45 degrees.

The VTX's SMA pigtail and the receiver's two antennas still pass through the top shell: it lifts off, but it stays on a
tether until the SMA nut is undone and the antennas are pulled out of their tubes. The deck stays on the battery lead for
good: once its XT60 is soldered on, the plug does not pass the deck's slot.

## Checks

`uv run --frozen swift check` ends with every row passed: skeleton 55/55, box 11/11, joints 17/17, skin 3/3, service
11/11, arms 6/6, 13 printed parts (9 with 7/7, 4 with 8/8), no clashes.

- **Skeleton:** solids, overlaps, bolt holes, props, gear, mass with the glue.
- **Box:** no carbon narrower than 2 mm, no inside corner a 2 mm bit cannot cut, every tab in its slot and flush, the
  webs closed round the hub, the fibres, the motor's own hole circle, heads and keys, the maker's lead sleeve, nothing
  else opening into the closed box.
- **Joints:** 40 screw positions, 14 trapped parts, 20 printed pieces traced back to the carbon.
- **Printed parts:** one valid solid, clear of carbon and gear, flat on the bed, printable without support, no walls under
  0.9 mm beyond its allowance, and the one print fits at every place it goes.
- **Skin:** upper skin 456/456, lower skin 384/388, halfway 384/388 points hidden, looking level at both edges and
  halfway; the walls by exact line cuts, 1.26 mm on the top shell and 1.32 mm on the hull; the four legs in one plane
  and everything else at least 10 mm up.
- **Service:** the hooks' slopes and the walls' strain, the way on and off for a boot, a cover, the hull and the top
  shell, the flush seams, the closed recesses in the hull, the vents clear of the arms' roots.
- **Arms:** the gate, the empty slots, the grams an arm may carry, both strengths.

110 tests hold the checks to their word: skins laid square on the sheet, a tab without its slot, a web without its half
rounds, motor holes on a square or on the arm's axes, webs that stop short in the hub, a cover without its hooks or with a
square lip, a cover 0.3 mm proud at its seam, a boot without its rim, 20 g more on a pad: each of them has to fail.

### The declared print limits

| Part | Bridges, mm² | Overhang, mm² | Under 0.9 mm | What it is |
|---|---:|---:|---:|---|
| `shell_top` | 1824 of 2000 | 43 of 240 | 1.3 % of 3 % | the ceiling's flat terraces, the ceilings over the leads, the window's edges |
| `hull` | 84 of 95 | 0 of 20 | 1.4 % of 3 % | the seats of its four screws |
| `cover` | 1567 of 1600 | 4 of 40 | 1.1 % of 2 % | the ceiling over the leads, 15 to 21 mm wide |
| `boot` | 59 of 120 | 0 of 5 | 1.9 % of 2 % | the rim that snaps over the carbon |
| `usb_plug` | 5 of 12 | 0 of 0 | 1.4 % of 2 % | the beads behind the wall |
| `light_pipe` | 0 of 0 | 0 of 0 | 0.0 % of 2 % |  |
| `camera_shim` | 0 of 0 | 0 of 0 | 1.2 % of 2 % |  |
| `camera_cradle` | 39 of 38 | 5 of 5 | 0.6 % of 2 % | two nut pockets |
| `battery_pad` | 0 of 0 | 0 of 0 | 1.8 % of 2 % |  |
| `lead_grommet` | 34 of 40 | 0 of 0 | 0.0 % of 2 % | the lip under the deck |
| `rx_tube` | 35 of 40 | 0 of 40 | 0.0 % of 2 % | the collar and the bead inside the shell |
| `vtx_tray` | 129 of 135 | 0 of 10 | 0.2 % of 2 % | the strap slots, two nut pockets |
| `cap_cradle` | 41 of 50 | 0 of 60 | 1.4 % of 2 % | the zip tie's tunnel, the bottom of the saddle |

The first figure is what the part has, the second what it may have. The two body shells' thin-wall limit went down from
6 to 3 %. No limit of an older part went up. The check allows 3 mm² on top of both areas for the measuring, as it did
before; the camera cradle uses 1 of them.

## Printing and cutting

**Carbon:** [`exports/cnc/`](exports/cnc/): the upper skin and the deck from 2 mm, the eight webs from the same sheet,
the lower skin from 1.5 mm. 0/90 cloth, a bit of 2 mm or less, **no part turned on the sheet**.

**Prints:** STL, 3MF and STEP in [`exports/print/`](exports/print/), already in their print pose.

| Part | Material | Qty | Prints |
|---|---|---:|---|
| `shell_top` | PETG / ASA, graphite | 1 | standing on its rim |
| `hull` | PETG / ASA, graphite | 1 | sole down |
| `cover` | PETG / ASA, **orange** | 4 | standing on its rim |
| `boot` | TPU 95A, black | 4 | as it stands, on the leg's foot |
| `light_pipe` | PETG, **clear** | 1 | on its flat back |
| `camera_cradle` | PETG | 1 | flat |
| `camera_shim` | TPU 95A | 2 | flat, only for a 19 mm camera |
| `vtx_tray` | PETG | 1 | flat |
| `cap_cradle` | PETG | 1 | flat |
| `battery_pad` | TPU 95A | 1 | upside down |
| `rx_tube` | TPU 95A | 2 | tip down |
| `lead_grommet` | TPU 95A | 1 | flat |
| `usb_plug` | TPU 95A | 2 | outside down |

**Handle the loose hull by its nose or tail.** Its two flanks hang on the floor straps under the arms, 2.1 mm thick. By
the same solid model, 10 N on a flank's top edge push it 3.2 mm aside. Screwed on, it lies against the carbon.

![Every printed part](exports/renders/accessories.png)

## Assembly

**The box.** Use a toughened two-part epoxy with a glass transition above 80 °C, not a 5 or 30 minute hobby epoxy: the box
lives in the sun and under a warm ESC.

1. Dry-fit the eight webs. Every edge touches both skins, every tab ends flush. If one stands off, look for a root that the
   cutter left round.
2. Sand and degrease the faces. Break the windows' edges: the motors' leads pass over them. Put the four M3 × 40 bolts with
   their washers through the lower skin and lay it on a flat, waxed board with a hole under each head. The bolts are the jig,
   and they stay.
3. Glue in the webs, the longer tabs up. A drop in each corner of the hub where neighbours meet. Fillet both sides of each
   web, but not within 6 mm of a motor screw. Fill the slots' ends: a tab bears on its slot through that glue.
4. Spacers onto the bolts. Glue the upper edges, lay on the upper skin, thin nuts on, weights over the pads. All four pads
   within 0.3 mm of one plane. Fill the upper slots.
5. Clear the glue from the motors' screw holes and key holes. Weigh the box: 127 g of carbon and glue and 2.8 g of
   spacers, bolts left out. Cure as the glue's sheet says. **Tap each arm, record it, and write the frequency down**:
   that is the test this page cannot do.

**The aircraft.**

1. An M3 nyloc nut into each of the two pockets in the camera cradle and in the VTX tray. Screw both, and the capacitor
   cradle, on from below with M2 × 5.
2. Solder the battery lead to the ESC, with **no XT60 on it yet**. Press the grommets into both boards. On each bolt:
   the ESC, a 1 mm nylon washer, the FC, and shims until the pile on each nut is 17.6 mm high. Screw the four 7 mm
   standoffs on with medium threadlocker until their tops are 27.0 mm above the upper skin.
3. The capacitor into its cradle, zip tie. The VTX into its tray, strap. The camera into its cradle with its side screws.
4. The motors, leads towards the body, 4 × M3 × 5 each from below with medium threadlocker. They reach 3 mm into the motor.
   Lay the leads along the arms in a braided sleeve and solder them to the ESC.
5. The light pipe from inside into the opening in the hull's nose, glued round its rim. The LED strip on its back, its
   plug up through the slot in the upper skin's nose. The hull, four M3 × 12 into the waiting nuts. Then into the loose
   top shell: the USB plugs into their windows, the SMA pigtail through the boss in the tail, nut on the outside, the
   receiver's antennas into the tubes, the tubes into the tail.
6. The top shell: hold it 10 mm up and 3 mm forward, so that its nose passes the lens, then back and down. The grommet
   into the deck's tail slot, the battery lead's wires through it, the deck onto the standoffs with
   four M3 × 5. **Solder the XT60 on last**: it does not pass the slot.
7. **The boots first**, from below, until each rim sits over the carbon's edge all round. Then the covers over the
   motors from above: press on the roof until all four hooks click. Glue the mat to the deck, its holes over the deck's
   screws. Props last.

![Exploded](exports/renders/frame_exploded.png)

> [!CAUTION]
> Props off on the bench, always. Charge and store LiPo and Li-ion packs in a safe bag or box, and never leave a charging pack
> alone. A 7" long-range quad carries a lot of energy: know and follow your local rules for where and how far you may fly.

## What is not proven

- **Every material value is assumed**: 60 GPa and 600 MPa for the carbon, the glue, the bearing of a tab on its slot.
- **The glue decides.** With every slot empty the arms still pass their gate for that case, but the long bond along the
  webs' edges must hold. Nobody has glued one of these, and epoxy ages. Its 4.3 g are an estimate; a careless hand
  doubles part of it.
- **The skeleton stands 0.7 g under its 140 g limit.** There is no mass left to buy a stiffer box.
- **Crashes are not calculated.** Two thin skins with windows may split where a 5 mm plate only chips.
- **The covers may buzz.** They have 0.3 mm of air round the carbon and sit on an arm that shakes. Their hooks'
  force is calculated, for a perfect print; what a real one takes, and how often it lasts, only a print shows.
- **The legs are not calculated.** They are hollow TPU and will soften a hard landing; how much they give under the
  pack, or tip on a slope, nobody has tried.
- **The light bar:** clear PETG prints cloudy, so the light will be soft. Its strip is only an envelope; brightness,
  heat and the wire to the boards are not worked out.
- **The wide arms cost thrust and speed.** How much is not measured, and not claimed here.
- **Rush Tank Max Solo:** seller dimensions. Test-fit it before printing the tray.
- **Heat:** the VTX is enclosed by the skin. The grille, the slot under its tray and the holes in the hull's tail give
  its fan air, but there is no thermal model. Do not run full power on the ground.
- **No battery strap is modelled.** The 21700 pack hangs 12 mm over the deck on each side.
- **The joints are checked as geometry, not as strength.**

## Rebuild it yourself

Everything in `exports/` is generated by the code in `src/swift/`. From this directory:

```bash
uv sync
uv run --frozen swift check          # about 11 minutes, with nothing else running
uv run --frozen swift analyse        # the wheelbase and the arms
FREECAD_APPRUN=/path/to/FreeCAD/AppRun uv run --frozen swift export   # without the variable: everything but the .FCStd
xvfb-run -a uv run --frozen swift render
uv run --frozen pytest -q            # about 25 minutes; six files that do not need each other
```

The two studies need a mesher and a solver that are not among the frame's dependencies. Run the first after any change to the
carbon, the second after any change to the cover or the hull, and copy the lines they print into `src/swift/params.py`:

```bash
uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 python studies/arm_fea.py
uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 python studies/snap_fea.py
```

```
exports/
  cnc/          DXF + STEP + STL of both skins, the web and the deck, as they lie on the sheet
  print/        stl/, 3mf/, step/: the printed parts, in their print pose
  assembly/     swift_frame.*, swift_complete.*, Swift-7inch.FCStd (FreeCAD 1.1)
  analysis/     studies.json / studies.txt: the wheelbase and the arms
  renders/      every picture, plus parts/ and installed/ for each printed part
  GALLERY.md    the full gallery (generated)
  manifest.json masses, sizes, modes, hardware and notes for every part (generated)
```

Browse the full [gallery](exports/GALLERY.md), or grab everything in one zip from the latest release:
[`swift-exports.zip`](https://github.com/w0rxbend/frameworx/releases/latest/download/swift-exports.zip).

![X-ray: the carbon box inside the skin](exports/renders/xray.png)

## Family

Swift belongs to the Shell Line: carbon skeletons fully clad in printed shells. It wears its own suit over the glued box of
[Droplet 7"](../droplet/). The [Stingray 7"](../stingray/) and the smaller ones are its other relatives.

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE).
