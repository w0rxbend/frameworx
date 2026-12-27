# Tiger Beetle 7" — rebuilt from the ink

**A seven-inch frame reverse-engineered from a red pen line: traced, vectorised, averaged, laid back
onto the scans and measured. Nothing eyeballed, nothing "inspired by".**

> [!IMPORTANT]
> This is a **measured reconstruction**, not an original design. "Tiger Beetle" is a commercial
> 7-inch frame made by a third party; this model was traced from the owner's own parts to study and
> extend it. **Not affiliated with or endorsed by the maker of the Tiger Beetle frame.** The owner's
> new designs in its style are [Tigerbee 5"](../tigerbee/), [Tigerbee 7" LR](../tigerbee-lr/) and
> [Tiger Beetle V2 6" HD](../tiger-beetle-v2/).

![Tiger Beetle 7" reconstruction, fully assembled](exports/renders/hero.png)

The owner laid each carbon part on a sheet of A4 and ran a red pen round it. This project takes the
outlines **straight from that ink** instead of redrawing them: the red line is separated from the paper,
turned into material, mirror-averaged, and only then handed to CAD. The model is then drawn back onto
the scans and the deviation is measured along every outline (section 1). On top of that sit assembly
checks and a complete kit of printed accessories.

> [!NOTE]
> **Status.** A CAD model verified by code: every frame check and every test passes. Nothing has been
> cut or printed yet. The plate thicknesses, the height between the plates and the sizes of the large
> holes are assumptions, flagged in section 2 under
> [What to check against the frame in hand](#what-to-check-against-the-frame-in-hand).

Every image lives in the [gallery](exports/GALLERY.md). Files for the CNC shop are in `exports/cnc/`,
for the printer in `exports/print/`, assemblies and the FreeCAD document in `exports/assembly/`.

## At a glance

| | |
|---|---|
| Parts | bottom plate, camera plate, top deck (2 mm each), arm 5 mm × 4 |
| Motors | diagonal **304.2 mm**; front arms at 33.4° to the X axis, rear arms at 40.2° |
| Standoffs | 6 × 25 mm (on the camera plate) + 2 × 32 mm (at the rear, on the bottom plate) |
| Stack | 30.5 × 30.5, and its centre is the origin of the whole model |
| Front bay | 30.5 × 30.5 and 20 × 20 patterns on the camera plate (VTX), 19 mm camera |
| Battery | a box of 40 × 110 × 42 mm on the top plate: a 6S LiPo of about 2000 mAh, at an assumed 250 Wh/l |
| Props | 7"; the closest pair of discs keeps 4.8 mm between them |
| Carbon | **141 g** (plus 8.5 g of aluminium standoffs) |
| Printed kit | 43 parts: the 16 of the stock kit (≈ 55 g in the assembly) and 27 of four protection sets: Tiger, Studio, Brutal, Crawler |
| Checks | 48 frame checks and 7 on the kit's screws; each of the 43 printed parts checked on its own; no two installed parts overlap, in the stock kit or any protection set |

## 1. How it was rebuilt, and how accurately

Three earlier attempts at this frame (in the owner's old workshop repository, now retired) redrew the
outlines with lines and arcs "after" the scan and nudged them by hand until they looked right. This one
does the opposite: the machine takes the geometry from the ink itself.

1. **Ink.** The red is separated from the paper. The scan is 300 dpi, so one pixel is 0.0847 mm.
2. **Material.** The pen was held pressed against the part, so the part's edge is the *inner* edge of
   the outline's ink and the *outer* edge of every cut-out's ink. Double strokes and gaps in the line
   up to 1.4 mm are closed.
3. **Mirror axis.** Each plate's axis of symmetry is found by making the plate agree best with its own
   reflection.
4. **Averaging.** A plate's outline is the mean of its left half and its mirrored right half; a cut-out
   traced on even one side exists on both (that is how the holes the pen skipped came back). The arm
   was traced twice, once per face: the two tracings are laid onto each other and averaged. The edge is
   smoothed by 0.3 mm (the wobble of a hand).
5. **Assembly.** The plates sit on their shared stack square; the arm is placed so that its two root
   holes land on the two holes the plates give for them.

The model drawn back onto the scans (black: the model, red: the owner's tracing):

| Sheet 1 | Sheet 2 |
|---|---|
| ![Sheet 1: camera plate and both arm tracings with the model overlaid](exports/renders/overlay_scan_1.png) | ![Sheet 2: bottom plate and top deck with the model overlaid](exports/renders/overlay_scan_2.png) |

Distance from the model's outline to the nearest ink:

| Part | Mean | 95 % of points within | Worst |
|---|---|---|---|
| Camera plate | 0.06 mm | 0.17 mm | 0.30 mm |
| Arm, tracing 1 | 0.14 mm | 0.57 mm | 1.63 mm |
| Arm, tracing 2 | 0.11 mm | 0.68 mm | 1.02 mm |
| Bottom plate | 0.06 mm | 0.17 mm | 0.42 mm |
| Top deck | 0.05 mm | 0.17 mm | 0.30 mm |

The largest deviations on the arm are at the tips of the root, where the two tracings disagree most
(and where the arm is also trimmed 0.1 mm short of the centre line, see below).

What else backs the model up:

- The left and right halves of each plate, as traced, agree on 95–98 % of their area; the two arm
  tracings agree on 94 %.
- Before averaging, the holes of one bolt on different plates were never more than 0.31 mm apart.
- Both arm placements (the front one, and the mirrored rear one) put the stack bolt at **the same
  point** of the arm root, to within 0.1 mm. That is independent evidence that the arms sit where
  they should.

## 2. What was decided on top of the tracing

A tracing gives shapes; a frame also needs decisions. Every one of them lives in
`src/tigerbeetle/model.py`, written down, so it can be checked against the real thing and changed.

| Decision | Why |
|---|---|
| Origin = centre of the 30.5 stack | The most precise and most important pattern on the frame |
| A hole that traces smaller than 3.4 mm is M3 (Ø3.2) | A pen cannot reach the edge of a small hole: an M3 hole traces as 2.6–2.8 mm |
| A bigger hole = its traced size + 0.5 mm | The same pen correction. **Check it with calipers** |
| The holes of one bolt on different plates share one position | A bolt has to pass through every layer |
| Pairs of holes within 0.7 mm of 20 / 25.5 / 30.5 snap exactly to the standard | Boards have standard holes |
| A Ø3.4 relief in the arm root for the stack bolt | In the tracing, the root's notch is 0.4 mm too tight for the bolt |
| The root is trimmed 0.1 mm short of the centre line | The left and right root tips barely touched; factory frames do the same |
| Motor: 4 × M3 on a Ø19 mm circle | As traced. It is neither 16×16 nor 19×19: **check against your motor** |

### What to check against the frame in hand

- **Plate thickness.** Taken as 2 mm (what the owner's notes from an earlier attempt record); another
  earlier attempt assumed 3 mm. It is a single parameter: `model.T_PLATE`.
- **Height between the camera plate and the top deck.** Taken as 25 mm; the scans cannot show it.
  `model.TOP_GAP`.
- **Large holes** (Ø5–6.3 and Ø18.4 on the camera plate, Ø5.3 on the deck): traced size plus the pen
  correction.
- **Camera.** In a 25 mm bay only a 19 mm camera has room to tilt. If your frame has taller standoffs,
  a 22 mm one fits too.

## 3. Why this model beats the earlier attempts

| | Earlier attempts | Here |
|---|---|---|
| Where the outlines come from | redrawn by hand from the scan | vectorised from the ink, the mean of two sides / two tracings |
| Arm root | one attempt shrank it to 35 × 29 mm "so it would not overlap" | as traced; only 0.1 mm trimmed at the centre line |
| Layout | another forced a square 305 mm X | what the holes say: front arms at 33.4°, rear arms at 40.2° |
| Proof | individual points compared | the model laid onto both scans, deviation measured along the whole outline |
| Accessories | arm guards, GoPro | 43 parts, among them five side-panel variants and four protection sets; each one checked for fit and for printing without supports |

## 4. The checks

`tigerbeetle check` verifies that:

- every part is one valid solid, and no two parts overlap;
- every bolt passes through every layer it crosses (41 axes), and the stack bolt stays clear of the arms;
- all 8 standoffs stand on carbon and reach the deck;
- the 7" props clear each other (closest gap 4.8 mm) and the body;
- the 30.5 stack, a 30.5 VTX, a 19 mm camera across its whole tilt range and the battery all fit;
- the narrowest carbon web is no thinner than 1.5 mm (the thinnest, 1.87 mm, is on the bottom plate);
- the reconstruction is as faithful as section 1 says.

The screws the printed feet take over are checked too: thread, length, the seat of the head, a path for the driver, and
nothing printed in the clamp of a bolt that holds an arm.

The carbon mass is the volume inside the cut outlines times 1.55 g/cm³. Earlier versions of this page said 165 g: the
CAD kernel's default volume samples a face at a fixed number of points, and that is too few for an outline that is one
long spline. `measure.py` integrates until the figure settles, and a test compares it with the area of the DXF files,
measured without the CAD kernel. The checks that look for overlaps use the same measure.

The printed parts go through the same mill as on every other frame in the repository: they do not cut
into the frame, do not touch the electronics or the props, lie on the bed on a flat face, print without
supports, have no walls thinner than 0.9 mm, and do not overlap each other once installed.

## 5. The printed kit

![All printed parts](exports/renders/accessories.png)

### Side panels: five variants on the same two standoffs

All of them come off without tools: two rings snap onto the standoffs from outside. A cut-out in the
middle of the lower edge lets the motor wires through.

| Variant | What it is | What it is for |
|---|---|---|
| Vented (`side_panel`) | TPU, six slanted chevron vents | everyday flying; this is the one in the assembly |
| Honeycomb (`side_honeycomb`) | TPU, honeycomb over the full height | the most air to the stack, for summer |
| Armor (`side_armor`) | TPU, no openings, raised tiger stripes | sand, dust, grass, landing on its side |
| Composite (`side_frame` + `side_insert_carbon`) | TPU frame + 1.5 mm carbon insert with the stripes cut out | the stiffest, and the lightest-looking; insert: `cnc/side_insert_carbon_1.5mm.dxf` |
| LED (`side_frame` + `side_insert_clear`) | the same frame + clear 1.5 mm polycarbonate | a 5 mm LED strip behind the insert makes the side glow; `cnc/side_insert_clear_1.5mm.dxf` |

| Composite | LED |
|---|---|
| ![Composite side panel](exports/renders/side_composite.png) | ![LED side panel](exports/renders/side_led.png) |
| ![Armor side panel](exports/renders/side_armor.png) | ![Honeycomb side panel](exports/renders/side_honeycomb.png) |

The insert goes into the frame from inside: 1.4 mm TPU lips reach over its top and bottom edges. Frame
and insert are checked against each other (no overlap) and, together, against the frame and the stack.

### Protection sets: four looks, one set of mounts

A set covers the parts of the quad that the stock kit leaves bare: the arms, both sides of the stack and
both sides of the VTX bay and camera. It takes the place of the vented side panels and the wire clips;
everything else in the kit stays on.

| Set | Arm covers | Body sides with air intakes | Nose sides |
|---|---|---|---|
| **Tiger** | `arm_armor` | `side_scoop_*`: three stepped scoops | `nose_panel_*`: slanted vents |
| **Studio** | `arm_studio` | `side_studio_*`: one smooth skin that lifts off the body into a shadow-gap intake | `nose_studio_*`: a centred row of eight pill slots |
| **Brutal** | `arm_brutal` | `side_brutal_*`: one board-marked monolithic hood | `nose_brutal_*`: a stepped cornice over two deep bays |
| **Crawler** | `arm_crawler`: mud-terrain tread | `side_crawler_*`: rock slider, two louvres and a snorkel | `nose_crawler_*`: exo-cage and bash plate |

| Tiger | Studio |
|---|---|
| ![Tiger protection set](exports/renders/set_tiger.png) | ![Studio protection set](exports/renders/set_studio.png) |
| ![Brutal protection set](exports/renders/set_brutal.png) | ![Crawler protection set](exports/renders/set_crawler.png) |
| **Brutal** | **Crawler** |

Extras: `arm_skid` guards the underside of an arm instead of its top (use one or the other);
`camera_guard_*` and `camera_guard_studio_*` are short cheeks for the camera alone; `side_plain_studio_*`
is the Studio body side with no openings.

How they go on:

- **Body sides** snap onto the two arm standoffs from outside, mouths towards the camera. Fit them before
  the arm covers: with the Brutal arm covers on, a side panel can be neither fitted nor removed.
- **Arm covers** press down over the arm and the motor wires until the hooks snap under. One print fits all
  four arms.
- **Nose sides** snap round the sleeve of the printed camera mount, then bolt up under the top deck on the
  action-camera mount's bolts (the short camera guards use only the front two). Those bolts become **M3×12 with a
  nyloc and a 7 mm washer** (DIN 125) instead of M3×10 with a 9 mm one; thread, seat, nut and a path for the driver
  are checked for every set. With the Studio set,
  take the body side off before the nose side.

What to know before you print:

- The nose sides end behind the plane of the lens over the whole 15-45° tilt range, so they never show in the
  picture. For the same reason they guard the camera from the side, not from a head-on hit.
- Intake sizes are open areas measured on the model. No airflow has been simulated or measured.
- Nothing here has been printed or flown: check the snap fits with one arm cover and one side first.

### Every printed part

| Part | Material | Qty | Mass, g | Size, mm | Hardware |
|---|---|---|---|---|---|
| `camera_mount` — FPV camera mount, 19 mm | TPU 95A | 1 | 4.8 | 47 × 18 × 25 | 2x M2x5 (the camera's own side screws) |
| `side_panel_right` — Side panel, right | TPU 95A | 1 | 3.7 | 12 × 74 × 25 | — |
| `side_panel_left` — Side panel, left | TPU 95A | 1 | 3.7 | 12 × 74 × 25 | — |
| `side_honeycomb` — Side panel, honeycomb *(variant)* | TPU 95A | 2 | 3.4 | 10 × 74 × 25 | — |
| `side_armor` — Side panel, armor *(variant)* | TPU 95A | 2 | 4.1 | 10 × 74 × 25 | — |
| `side_frame` — Composite side panel, TPU frame *(variant)* | TPU 95A | 2 | 3.7 | 28 × 75 × 7 | — |
| `side_insert_carbon` — Composite side panel, carbon insert (CNC) *(variant)* | Carbon 1.5 mm | 2 | 1.8 | 18 × 55 × 2 | — |
| `side_insert_clear` — LED side panel, clear insert (CNC or laser) *(variant)* | Polycarbonate 1.5 mm | 2 | 1.5 | 18 × 55 × 2 | — |
| `side_scoop_right` — Side panel with air intakes, right | TPU 95A | 1 | 4.7 | 16 × 74 × 25 | — |
| `side_scoop_left` — Side panel with air intakes, left | TPU 95A | 1 | 4.7 | 16 × 74 × 25 | — |
| `camera_guard_right` — Camera side guard, right *(variant)* | TPU 95A | 1 | 3.4 | 17 × 39 × 25 | 1x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `camera_guard_left` — Camera side guard, left *(variant)* | TPU 95A | 1 | 3.4 | 17 × 39 × 25 | 1x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_panel_right` — Nose side panel (VTX bay and camera), right | TPU 95A | 1 | 5.6 | 21 × 79 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_panel_left` — Nose side panel (VTX bay and camera), left | TPU 95A | 1 | 5.6 | 21 × 79 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `arm_guard` — Arm guard | TPU 95A | 4 | 1.1 | 29 × 27 × 7 | — |
| `arm_armor` — Arm armor with a wire tunnel | TPU 95A | 4 | 6.1 | 68 × 51 × 12 | — |
| `arm_skid` — Arm skid (underside protector) *(variant)* | TPU 95A | 4 | 4.6 | 68 × 51 × 9 | — |
| `arm_studio` — Studio arm cover with a wire tunnel | TPU 95A | 4 | 5.9 | 68 × 51 × 12 | — |
| `side_studio_right` — Studio body side with an air intake, right | TPU 95A | 1 | 6.6 | 19 × 87 × 25 | — |
| `side_studio_left` — Studio body side with an air intake, left | TPU 95A | 1 | 6.6 | 19 × 87 × 25 | — |
| `side_plain_studio_right` — Studio body side, closed, right *(variant)* | TPU 95A | 1 | 5.9 | 13 × 80 × 25 | — |
| `side_plain_studio_left` — Studio body side, closed, left *(variant)* | TPU 95A | 1 | 5.9 | 13 × 80 × 25 | — |
| `nose_studio_right` — Studio nose side (VTX bay and camera), right | TPU 95A | 1 | 6.7 | 23 × 77 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_studio_left` — Studio nose side (VTX bay and camera), left | TPU 95A | 1 | 6.7 | 23 × 77 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `camera_guard_studio_right` — Studio camera guard, right *(variant)* | TPU 95A | 1 | 4.7 | 19 × 43 × 25 | 1x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `camera_guard_studio_left` — Studio camera guard, left *(variant)* | TPU 95A | 1 | 4.7 | 19 × 43 × 25 | 1x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `arm_brutal` — Brutal arm cover, sawtooth roof over the wire tunnel | TPU 95A | 4 | 7.3 | 69 × 53 × 14 | — |
| `side_brutal_right` — Brutal body side with an air intake, right | TPU 95A | 1 | 7.9 | 22 × 74 × 25 | — |
| `side_brutal_left` — Brutal body side with an air intake, left | TPU 95A | 1 | 7.9 | 22 × 74 × 25 | — |
| `nose_brutal_right` — Brutal nose panel (VTX bay and camera), right | TPU 95A | 1 | 9.3 | 22 × 79 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_brutal_left` — Brutal nose panel (VTX bay and camera), left | TPU 95A | 1 | 9.3 | 22 × 79 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `arm_crawler` — Arm cover, tyre tread | TPU 95A | 4 | 8.0 | 70 × 54 × 14 | — |
| `side_crawler_right` — Body side with rock slider and snorkel, right | TPU 95A | 1 | 7.8 | 21 × 74 × 25 | — |
| `side_crawler_left` — Body side with rock slider and snorkel, left | TPU 95A | 1 | 7.8 | 21 × 74 × 25 | — |
| `nose_crawler_right` — Nose exo-cage with bash plate, right | TPU 95A | 1 | 9.5 | 21 × 82 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_crawler_left` — Nose exo-cage with bash plate, left | TPU 95A | 1 | 9.5 | 21 × 82 × 25 | 2x M3x12 + nyloc + steel washer, 7 mm x 0.5 (DIN 125 M3) (in place of the action-camera mount's own on that side) |
| `nose_bumper` — Nose bumper | TPU 95A | 1 | 1.8 | 52 × 18 × 4 | the two front-standoff bolts, 2 mm longer |
| `foot` — Foot | TPU 95A | 6 | 0.7 | 14 × 14 × 6 | 4x M3x18 + nyloc + steel washer, 9 mm x 0.8 (DIN 9021 M3) + aluminium spacer, OD 6 / ID 3.2 x 2 mm; 2x M3x10 + steel washer, 9 mm x 0.8 (DIN 9021 M3) + aluminium spacer, OD 6 / ID 3.2 x 2 mm |
| `battery_pad` — Battery pad | TPU 95A | 1 | 6.1 | 40 × 110 × 2 | — |
| `gopro_mount` — Action-camera mount (GoPro prongs) | TPU 95A | 1 | 16.3 | 74 × 39 × 23 | 4x M3x10 + nyloc + steel washer, 9 mm x 0.8 (DIN 9021 M3); M5 nut + thumbscrew |
| `crown` — Crown (GPS tray and antenna holder) | TPU 95A | 1 | 5.3 | 57 × 33 × 19 | 2x M3x10 (in place of the two rear top-plate screws); the SMA socket's own nut |
| `xt60_holder` — XT60 holder | TPU 95A | 1 | 3.2 | 42 × 16 × 20 | a zip tie round the socket and the holder |
| `wire_clip` — Motor-wire clip | TPU 95A | 4 | 0.5 | 17 × 19 × 6 | — |

## 6. Printing and cutting

**Carbon.** Four sheets to order:

| Part | Thickness | Qty | File |
|---|---|---|---|
| Bottom plate | 2 mm | 1 | `cnc/plate_bottom_2mm.dxf` |
| Camera plate | 2 mm | 1 | `cnc/plate_camera_2mm.dxf` |
| Top deck | 2 mm | 1 | `cnc/plate_top_2mm.dxf` |
| Arm | 5 mm | 4 | `cnc/arm_5mm_x4.dxf` |

The DXFs contain smooth splines: that is how the tracing is reproduced most faithfully, and most CNC
shops accept them. If yours insists on arcs and lines only, ask them to convert: it is one command in
their CAM.

**Prints.** TPU 95A with a 0.4 mm nozzle. Every part is exported already lying on its bed face
(`print/stl`, `print/3mf`, `print/step`). Orange is the tiger accent; black is for the panels and the
battery pad. The two side-panel inserts are cut from sheet rather than printed: carbon on a CNC,
polycarbonate on a CNC or a laser.

## 7. Assembly notes

- **Hardware.** Standoffs: 6 × M3×25 and 2 × M3×32, Ø5. Root bolts: M3 through the bottom plate, the
  arm and the camera plate (2 + 5 + 2 = 9 mm), so **M3×14 with a nyloc** (M3×12 only with a plain nut
  and thread-lock: it ends 1 mm short of filling a nyloc). Where a foot goes on, M3×18 with a nyloc.
  The stack bolts are M3×30 through the same layers.
- **The camera first.** Its two M2 side screws go in through the round ports in the mount's sleeves, which the
  standoffs fill afterwards. So hang the camera in the mount and set the tilt before the mount goes on.
- **Before the top deck goes on.** Slide the camera mount's sleeves over the front standoffs and the
  XT60 holder over the two rear ones. The nose bumper goes under the nose of the camera plate, held by
  the two front-standoff bolts (2 mm longer); the feet go under the inner root bolt of each arm and
  the two tail-standoff bolts.
- **Feet, safely.** Push the 2 mm aluminium sleeve through the foot, lay the washer on it, then run the
  bolt through both. The bolt must clamp metal on carbon. A foot on its bolt without the sleeve puts TPU
  into the clamp of an arm: it creeps, the bolt goes slack and the arm rocks.
- **On top.** The crown sits on the two rear top-plate screws (swap them for M3×10); the battery pad's
  openings line up with the deck's windows, so the strap threads through both.
- **Last.** The side panels push on from outside, both rings opening inboard, and come off a finished
  quad. The arm guards stretch over the arm tips with the motors off (the left arms take the same
  print, turned over); the wire clips press down over the motor wires until both hooks snap under.
- **On the bench.** Props off until the quad is configured and you mean to fly. Treat the 6S pack with
  respect (balance-charge it, never leave it charging unattended, store it at storage voltage), and
  check your local rules before a seven-inch goes anywhere far.

### Faults of the reconstructed frame, left as they are

This is a measured model, so its carbon is not improved here. Worth knowing before you build or fly one:

- **An arm does not come out with two bolts.** The stack bolt runs through the fork of the arm's root and
  clamps it as well. To change an arm, slacken the four stack bolts too; their nuts are under the ESC, so
  hold them with a drop of glue or a printed ring when you build the stack.
- **The lens is the first thing to hit.** The 19 mm camera reaches about 14 mm ahead of the carbon and
  11 mm ahead of the nose bumper. This is recorded, not fixed: the carbon is a measured one. Tilt it up, or fit a guard of your own. The newer frames in this style
  reach ahead of the lens with the top plate's fork.
- **The arms are 5 mm** and their strength was not calculated here.

One of the kit's own checks changed for the same reason as the feet: "TPU under each bolt head, at least
1.5 mm" asked for the fault. It is now "no polymer between the head and the carbon on an arm bolt", and a
test takes the sleeve out and expects it to fail.

The kit's other screws used to be text, and measuring them found two faults. The sleeves of the camera mount
stood in the driver's way to the camera's side screws, and the crown's antenna tubes leaned over its two
screws. The sleeves now have ports, and the tubes stand on pads ahead of the screws. Measured with a screw
in place: the feet's, the camera's, the crown's and the action-camera mount's. Not measured: the frame's own
bolts, which are checked only as holes that line up, the two longer bolts of the nose bumper, the VTX's
screws, the thumbscrew and the SMA nut.

## 8. Rebuild it

```bash
cd frames/tiger-beetle
uv sync
uv run tigerbeetle trace    # scans -> src/tigerbeetle/data/reconstruction.json (about 5 minutes)
uv run tigerbeetle check    # every check
uv run tigerbeetle all      # exports/: DXF, STEP, STL, 3MF, FreeCAD, renders, overlays, gallery
uv run pytest
```

The FreeCAD document is written only when FreeCAD is found: a `freecad` or `freecadcmd` binary on the
`PATH`, or whatever `FREECAD_CMD` points at (for colours, run the GUI binary on a virtual display, e.g.
`FREECAD_CMD="xvfb-run -a freecad"`). Pass `--no-freecad` to skip the document. Rendering needs a
display; `xvfb-run` is used automatically when there is none.

> [!TIP]
> Headless box? Point `FREECAD_CMD` at FreeCAD's GUI binary (an extracted AppImage's `AppRun` works) and
> run the export under `xvfb-run -a`. The exporter starts FreeCAD with `QT_XCB_GL_INTEGRATION=none` and
> saves the document without a thumbnail: a bundled Qt cannot always get GLX from Xvfb and would abort.

`trace.py` reads nothing but the scans; `model.py` holds every decision from section 2, and each one can
be changed. Renders, exports and print rules are shared with the other frames of the repository through
the [Stinger engine](../stinger/) (the `stinger` package); the geometry is this frame's own.

## 9. Map of the exports

| Path | What |
|---|---|
| `exports/cnc/` | each carbon part as DXF (cut outline, mm), STEP and STL, plus DXFs of the two side-panel inserts |
| `exports/print/stl`, `print/3mf`, `print/step` | each printed part, lying on its bed face; a test reads each STEP and STL back and expects one whole solid and a closed mesh (the earlier `nose_bumper.step` and `battery_pad.step` held no solid, and the `arm_guard` mesh had open edges) |
| `exports/assembly/` | `tigerbeetle_frame` (15 solids) and `tigerbeetle_complete` as STEP and STL; `TigerBeetle-7inch.FCStd`. A test reads both STEP files back and expects every part, by name and in its place (the earlier `tigerbeetle_frame.step` held one solid of the 15) |
| `exports/renders/` | the quad from every side, the bare and the exploded frame, the cut sheet, the overlays on the scans, every part on its own (`parts/`) and in place (`installed/`) |
| `exports/GALLERY.md` | every render on one page |
| `exports/manifest.json` | masses, bolts, standoffs, every check with its measured value, the FreeCAD report |
| `references/` | the owner's two tracings, `Scan_1.jpeg` and `Scan_2.jpeg` |

## Licence

Code: [GPL-3.0-or-later](../../LICENSE). Design files and exports (DXF, STEP, STL, 3MF, FCStd, renders):
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). The tracings in `references/` are the owner's own work.
"Tiger Beetle" is the name of a third-party product, used here only to say what was measured.
