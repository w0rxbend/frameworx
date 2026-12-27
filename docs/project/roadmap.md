# Roadmap

Where frameworx goes next: mostly turning "verified by computation" into "verified on the bench and in the air". Every item here comes from a "what is not verified" list in a frame README. No dates, no promises, just the honest to-do list.

> [!NOTE]
> Want to move an item forward? The fastest way is a [build report](../../CONTRIBUTING.md#build-reports) or a pull request. Each item names the frames it concerns, so you know which README to read first.

## 1. From models to parts

Nothing here has been cut, printed or flown yet. Each of these closes a gap the checks cannot:

| Item | Frames | Why it matters |
|---|---|---|
| **First builds and flights** | all | proves the assembly order, the screw lengths and the fits on real parts |
| **Test-fit plates in PLA, then carbon** | all carbon frames | confirms the hole patterns and bays against real stacks, motors and cameras |
| **Print the long bridges** | Shell Line (sleeve wire channels up to 24.6 mm on Swift), Stingray's bottom sleeve, Longbow's trident (28 mm), the Armor Line's canopies (up to 12 mm, the limit) and boots (up to 8 mm in TPU) | bridges and overhangs are computed from the mesh, not proven on a printer |
| **Clip a shroud on and off fifty times** | the Armor Line | the shrouds, boots and front stops hold by shape alone; their force after wear and in frost is calculated at best |
| **Find a motor plug** | the Armor Line | the two-screw arm swap assumes a three-way plug of 28 x 12 x 5 mm. No product is confirmed |
| **Tune TPU fits** | engine frames | `FIT` and `CLIP_BORE` are set for a typical TPU 95A; real filaments vary |
| **Measure the Rush Tank Max Solo** | Pearl, Droplet, Stingray, Swift, the Armor Line | its envelope comes from sellers' figures, marked medium confidence |
| **Measure the original parts** | Tiger Beetle | plate thickness (2 mm assumed), the camera-plate-to-deck gap (25 mm assumed) and the large holes cannot be read from a tracing |

## 2. Strength, tested

| Item | Frames | Why it matters |
|---|---|---|
| **Break an arm on a bench** | Stinger, Dart, Raptor | every load in [Arm engineering](../concepts/arm-engineering.md) uses an assumed 600 MPa; real plates run from 450 to 850 MPa depending on fibre, resin and layup |
| **Test the glued box beam** | Longbow | the glue joint between webs and skins is the model's least-known part |
| **Test printed arms across the layers** | Swan, Coral | the weakest spot of a printed arm is delamination when a hit lands at an angle to the layers; Coral's layer strengths (25 MPa across, 18 MPa in shear) come from datasheets of the material class, not measurements |
| **Break a Coral foot on purpose** | Coral | the foot is now a separate print meant to break first, at 71 N by the sums; whether it really spares the shin (154 N) needs a test |
| **Raise the Shell Line's first mode** | Pebble, Pearl, Droplet, Stingray, Swift | an open defect: 87 to 159 Hz with all the arms carry, against a target of 250 Hz. It needs a thicker or shorter arm or a stiffer root, and a new skin (see [Arm engineering](../concepts/arm-engineering.md#the-shell-lines-open-defect)) |
| **Tap-test an Armor arm** | the Armor Line | the root spring behind the 190 Hz rests on assumed laminate constants and leaves out preload, friction and damping (see [The Armor Line](../concepts/the-armor-line.md#the-lowest-arm-mode)) |
| **A core round the stack bolts** | the Stinger engine | the stack bolts still clamp the arm roots, so they have to be slackened for an arm swap; a core as thick as the arms would end that. It redraws the floor and the arms and needs their analysis again. Done on Raptor, not started on the other engine frames |
| **A root spring for the engine's arms** | the Stinger engine except Raptor, Shell Line, Apex | their frequencies assume a rigid root. On the Armor Line that assumption was off by more than a third, and on Raptor's former frame 310 Hz turned out to be 96 |
| **Pull an Armor arm** | the Armor Line | the joint passes its limits (2000 N sideways, 600 N up) by 4 % and 2 %, on an assumed bearing strength of 300 MPa |
| **Drop tests** | all | every model is statics; a crash is dynamics, delamination and fatigue |
| **Consider a 7 mm arm** | Tiger Beetle V2 | its 317 Hz first frequency (about 19,000 rpm) has the least headroom of the engine frames; its README's study gives a 7 mm arm about a fifth more in the beam model (472 against 392 Hz) |

## 3. Heat and radio

| Item | Frames | Why it matters |
|---|---|---|
| **A thermal check** | Shell Line and Armor Line especially | the VTX lives in a closed shell (on the Armor Line, under the tail pod, and the ESC under the lid), and nothing calculates how hot it gets |
| **Range tests of antenna placements** | Pebble (antennas inside the PETG tail), Pearl, Longbow, Apex | positions are chosen for prop clearance and direction; reception is not modelled |

## 4. Payloads and loads

| Item | Frames | Why it matters |
|---|---|---|
| **Rate the cargo plate and release** | Orb | neither the PETG plate's strength nor the motors' thrust was calculated for its payload |
| **Weigh a real build** | Raptor (about 1.35 kg all-up, estimated with a Raspberry Pi 4 and a 6S 3300 mAh pack), Orb (hover power table from 1.5 to 2.5 kg) | the flight-time and power figures depend on the real all-up weight |

## 5. The project itself

| Item | Why it matters |
|---|---|
| **Build reports in the docs** | real numbers (weights, fits, flight times) next to the computed ones |
| **Faster checks** | Swift's check takes about 25 minutes and an Armor frame's 5 to 10; contributors deserve a quicker loop |
| **One fix, ten frames** | eighteen modules of the Armor Line are copies of Griffin's. A test catches a copy that lags behind, but carrying a fix over and rebuilding ten frames is still work |
| **More platforms tested** | CI runs on Ubuntu only; macOS and Windows reports welcome |

## Not on the roadmap

To save everyone a discussion:

- **Hand-edited CAD files.** The Python is the source of truth. Exports are outputs.
- **Product photos or logos of commercial frames.** The Tiger Line is in the style of a commercial frame, and that is as far as it goes.
- **Untested strength claims.** Numbers stay labelled with what they assume until something has been broken to prove them.
