# Glossary

Every term the READMEs, check reports and these docs use, in one place: FPV hardware, frame anatomy, manufacturing, and the words the code uses for its own ideas.

## A to C

**3MF**: A 3D print file format that, unlike STL, carries units and can carry several objects. Every printed part is exported as 3MF and STL.

**Accessory**: Any printed part on an open frame (side panel, camera mount, bumper, foot). In the code, an `Accessory` record holds the installed part, its print face, quantity, hardware, notes and its own checks.

**Allowable**: The stress a material is assumed to survive: 600 MPa for woven carbon, 60 MPa for PA-CF along its print lines. Arm loads in these docs are "the load at which the peak stress reaches the allowable".

**Analog / digital (video)**: Two families of FPV video system. Analog VTXs are small and simple (TX800 class, Rush Tank). Digital "air units" are larger, often with a fan, and want a taller bay (Tiger Beetle V2's 36 x 36 x 15 envelope).

**Arm coordinates (u, v)**: A station `u` along an arm and an offset `v` across it. Arm features are written in these, so they stay right when the wheelbase changes.

**Bay**: The space between the deck and the top plate, split into front bay, stack and rear bay.

**Beam model**: Euler-Bernoulli bending of the arm as a cantilever. Fast, good for comparing shapes, about 15 % optimistic on frequency. See [Arm engineering](../concepts/arm-engineering.md).

**Belly**: The underside shell of a Shell Line frame. A flat sole with a 45 degree chamfer, not a dome.

**Bite**: In `outline.py`, an arc that follows the inside of a circle, making a concave notch in an outline. The opposite of a lobe.

**Box beam**: Two skins held apart by webs. Longbow's arms: two 2 mm carbon skins 14 mm apart, two 2 mm webs between them.

**BREP (B-rep)**: Boundary representation: exact solids made of faces, edges and vertices, as opposed to triangle meshes. Every check measures B-rep geometry.

**Bridge**: A flat downward-facing surface a printer has to span in mid-air. Each printed part has a budget for them in mm².

**build123d**: The Python CAD library every frame is written in, on top of the Open CASCADE kernel.

**Cantilever**: A beam fixed at one end and loaded at the other. An arm is one.

**CERN-OHL-S**: CERN Open Hardware Licence, strongly reciprocal: the licence of the design files.

**Chine**: A sharp longitudinal edge on a body. Stingray's faceted shell has one, flared out by 20 % of its half-width.

**Clad skeleton**: The Shell Line's construction: a minimal carbon skeleton fully covered by printed shells.

**Clip bore**: The bore of a TPU part that snaps onto a 5 mm standoff of a finished frame: 5.1 mm with a 3.9 mm mouth.

**Core**: A piece of arm-thickness carbon that fills the sandwich at the nose or tail (Dart, Raptor, the Tiger Line).

## D to H

**Datum**: The coordinate origin: the centre of the 30.5 stack, +X right, +Y forward, +Z up, Z = 0 the underside of the lowest carbon.

**Deck**: The plate the stack stands on (engine frames, also called the mid plate or upper skin), or the Shell Line's 2 mm top plate flush with the shell.

**Design (engine)**: A frame package that configures the Stinger engine: Hornet, Dart, Raptor, Orb and the Tiger Line designs.

**DXF**: The 2D drawing format CNC shops cut from. All DXFs here are millimetres and contain only lines, arcs and circles (Tiger Beetle excepted).

**Envelope**: The modelled box (or sweep) a piece of gear occupies: published outer dimensions rounded up.

**ESC (4-in-1)**: Electronic speed controller for four motors on one board, the bottom of the stack.

**FC**: Flight controller, the top of the stack.

**FCStd**: FreeCAD's document format. Here, always an output.

**FEA**: Finite-element analysis: the arm meshed in 3D (gmsh) and solved as orthotropic carbon (scikit-fem).

**First natural frequency**: The lowest frequency at which the arm, with its motor, vibrates on its own. It should sit well above the motor's cruise rpm; Raptor's first arm (203 Hz, 12,200 rpm) did not.

**Fit allowance (`FIT`)**: The gap per side left round a rigid part that has to slide into a printed one: 0.2 mm.

**Fully stressed taper**: An arm whose width follows the bending moment, so every section reaches the allowable at the same load.

**Gable**: A roof with two sloping faces meeting at a ridge. Stingray's arm sleeves.

**Hard point**: A position the rest of the design hangs off: the stack, motor centres, bolt axes, standoffs. Hornet keeps every one of Stinger's.

## I to P

**Keep-out disc**: The volume a spinning prop sweeps. Everything must stay a set margin outside it (2.5 mm on Stinger).

**Lobe**: In `outline.py`, an arc round the outside of a circle; plate outlines are belts of lobes, bites and tangent lines.

**Lollipop**: A circularly polarised 5.8 GHz antenna with a round head on a stem. Droplet, Stingray and Swift carry one on the tail's SMA, raked 45 degrees up.

**Manifest**: `exports/manifest.json`, the machine-readable summary of a frame.

**Mid-plane**: Half the thickness of the Shell Line's 5 mm plate (Z = 2.5): the parting line.

**Motor pattern**: The motor's mounting holes: 16 x 16 M3 on 22xx and 23xx motors, 19 x 19 M3 on 28xx, 12 x 12 M2 on Swan's 18xx to 20xx.

**OCCT**: Open CASCADE Technology, the geometry kernel under build123d and FreeCAD.

**Orthotropic**: Having different stiffness along different directions. Woven 0/90 carbon is stiff along both fibre directions and much less so at 45 degrees.

**Overhang**: A downward-facing surface leaning more than 50 degrees from upright. Budgeted per part in mm², like bridges.

**PA-CF**: Nylon filled with chopped carbon fibre. Swan's structural material.

**Parting line**: The single horizontal seam where a Shell Line frame's upper and lower shells meet, on the plate's mid-plane.

**Pod**: The printed cup round a motor's base (`pod_top`) and the foot under it (`pod_foot`).

**Prop tip gap**: The distance between the tips of neighbouring props.

**Puck**: A small arm-thickness carbon spacer under a standoff, keeping the sandwich apart (Raptor, Orb).

## Q to Z

**Quadrant**: `front_right`, `front_left`, `rear_right`, `rear_left`: how parts that come four to a frame are named.

**Sandwich**: The arm roots clamped between two plates. On Dart and later, a two-skin floor with the arms and cores between them.

**Scallop**: In `outline.py`, a concave arc joining two lobes. The source of Stinger's bee-like outlines.

**Skin**: The printed shells of a Shell Line frame, as a whole. Also the carbon skins of a sandwich or box beam.

**Sleeve**: A printed clam half round an arm (`sleeve_top`, `sleeve_bottom`), or a TPU bore that slides over a standoff.

**SMA**: The threaded RF connector between a VTX's pigtail and its antenna.

**Stack**: The flight controller and ESC on 30.5 x 30.5 M3 (Swan: 20 x 20 M2).

**Standoff**: An aluminium M3 spacer, 5 mm round, holding the top plate or deck up.

**STEP**: The exact 3D exchange format. Every part and assembly is exported as STEP.

**Stinger engine**: The reusable frame builder in `frames/stinger/src/stinger/`: eight frames are built on it, and the Tiger Beetle reconstruction borrows its toolkit. See [The Stinger engine](../concepts/the-stinger-engine.md).

**Tenon**: A tab on one part that fits a slot in another. Longbow's webs have three 10 mm tenons per edge in 2.15 mm slots.

**TPU 95A**: A flexible filament of Shore hardness 95A: what bumpers, feet, mounts and pads are printed in.

**Truss**: A structure of chords and diagonals. Swan's printed arms, and the windows in Longbow's skins.

**True X / wide X**: Motor layouts. A true X has its motors on a square; a wide X spreads them sideways, which moves props out of the camera's view (Stinger: motors at plus or minus 88 x 70.1 mm).

**uv**: The Python package manager every frame uses; `uv.lock` pins each frame's environment.

**VTX**: Video transmitter.

**Web**: The narrowest strip of carbon between two edges of a plate (at least 2.0 mm). In a box beam, the vertical wall between the skins.

**Wheelbase**: Motor-to-motor distance across the diagonal. The size class follows the prop: 5" frames here run 214 to 235 mm, 7" frames 290 to 354 mm.

**xvfb-run**: Runs a program with a virtual X display, so VTK and FreeCAD can render on a machine without a monitor.
