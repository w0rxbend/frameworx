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
| **Print the long bridges** | Shell Line (sleeve wire channels up to 24.6 mm on Swift), Stingray's bottom sleeve, Longbow's trident (28 mm) | bridges and overhangs are computed from the mesh, not proven on a printer |
| **Tune TPU fits** | engine frames | `FIT` and `CLIP_BORE` are set for a typical TPU 95A; real filaments vary |
| **Measure the Rush Tank Max Solo** | Pearl, Droplet, Stingray, Swift | its envelope comes from sellers' figures, marked medium confidence |
| **Measure the original parts** | Tiger Beetle | plate thickness (2 mm assumed), the camera-plate-to-deck gap (25 mm assumed) and the large holes cannot be read from a tracing |

## 2. Strength, tested

| Item | Frames | Why it matters |
|---|---|---|
| **Break an arm on a bench** | Stinger, Dart, Raptor | every load in [Arm engineering](../concepts/arm-engineering.md) uses an assumed 600 MPa; real plates run from 450 to 850 MPa depending on fibre, resin and layup |
| **Test the glued box beam** | Longbow | the glue joint between webs and skins is the model's least-known part |
| **Test printed arms across the layers** | Swan | the weakest spot of a printed arm is delamination when a hit lands at an angle to the layers |
| **Drop tests** | all | every model is statics; a crash is dynamics, delamination and fatigue |
| **Consider a 7 mm arm** | Tiger Beetle V2 | its 317 Hz first frequency (about 19,000 rpm) has the least headroom of the engine frames; its README's study gives a 7 mm arm about a fifth more in the beam model (472 against 392 Hz) |

## 3. Heat and radio

| Item | Frames | Why it matters |
|---|---|---|
| **A thermal check** | Shell Line especially | the VTX lives in a closed shell with a grille and a slot, and nothing calculates how hot it gets |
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
| **Faster Shell Line checks** | Swift's check takes about 40 minutes; contributors deserve a quicker loop |
| **More platforms tested** | CI runs on Ubuntu only; macOS and Windows reports welcome |

## Not on the roadmap

To save everyone a discussion:

- **Hand-edited CAD files.** The Python is the source of truth. Exports are outputs.
- **Product photos or logos of commercial frames.** The Tiger Line is in the style of a commercial frame, and that is as far as it goes.
- **Untested strength claims.** Numbers stay labelled with what they assume until something has been broken to prove them.
