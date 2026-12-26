# Safety

The short, practical version: props, batteries, the workshop, first flights, the law, and the limits of what a passing check can promise. No lecture, just the habits that keep fingers and houses intact.

## Props off on the bench

The single rule that matters most. A quad on the bench with a battery plugged in and props fitted is a set of blades waiting for a configurator glitch, a bumped switch or a receiver that binds at the wrong moment.

- **Fit props at the field**, after the quad is configured and you mean to fly.
- **First power-up through a current limiter** ("smoke stopper"), not straight off a pack. A pinched wire or a screw in a winding shows up as a fault, not as a fire.
- **Arm only when you mean to fly.** Know where your arm switch is, and that the failsafe works, before the props go on.
- **Seven-inch props on 6S do not forgive.** The seven-inch frames here (Droplet, Stingray, Swift, the ten Armor Line frames, Raptor, Orb, Tiger Beetle, Tigerbee 7" LR, Longbow) spin big blades with a lot of energy.

## Batteries

LiPo and Li-ion packs store a lot of energy in a small, soft package.

- **Balance-charge**, on a charger set to the right chemistry and cell count.
- **Never leave a pack charging unattended.** Charge on a non-flammable surface, ideally in a fire-safe bag or box.
- **Store at storage voltage**, not full, and not in a hot car.
- **Retire puffy, damaged or crashed packs.** Discharge and dispose of them through a battery recycling point, not the household bin.
- **Strap it down.** Every frame has a battery pad and strap slots; a pack that leaves the quad in flight lands somewhere you did not choose.

## The workshop

- **Carbon dust is not something to breathe.** Let the CNC shop cut the plates. If you sand, drill or file carbon yourself, do it wet, wear a mask, and clean up with a damp cloth rather than a brush or compressed air.
- **Epoxy and glue** (Longbow's box beams, light pipes, belly pads): ventilate, wear gloves, follow the label.
- **Printers and dryers get hot.** Swan's PA-CF wants drying for 8 hours at 80 °C, and Coral's README asks for dry filament too. Use a dryer made for filament, not a kitchen oven you also cook in.

## First flights

- An open area, away from people, buildings, roads and anything you would mind hitting.
- Hover and land before you fly anywhere. Listen for rubbing and look for anything loose.
- After a crash, **inspect the arms**, not just the props. Carbon can crack without showing it from the top; look at the edges and the underside near the root, where the checks say the stress peaks.

## Heat

No frame in this repository has a thermal model. The Shell Line encloses its VTX inside a printed body, with a grille over the fan and a slot under it, and the Armor Line puts its VTX under the tail pod, over an inlet in the floor plate, and its ESC under the lid; nothing calculates how hot any of them gets.

> [!WARNING]
> **Do not run a VTX at full power on the bench**, and especially not inside a Shell Line or Armor Line body. Use low power or pit mode until the quad is in the air, where it gets airflow.

## The law

Rules for flying differ from place to place and change over time: registration, weight classes, pilot tests, line-of-sight requirements, altitude limits, restricted zones, rules for video transmitters and their power. **Check the rules where you fly before you fly**, especially for long range and anything beyond line of sight. This documentation does not tell you what your local rules are, and nothing here should be read as legal advice.

## What a green check does not promise

Every frame passes its checks. That proves the geometry is consistent, not that the quad is safe. In particular:

- **Nothing here has been flown.** The frame READMEs say so: none of these frames has been cut, printed or flown yet. You are, quite possibly, the first.
- **Strength is statics.** Arm loads and frequencies come from beam models and FEA with assumed material properties (woven carbon at 600 MPa, PA-CF at 60 MPa), not from breaking parts. A crash is a dynamic event none of them model.
- **Armor is not a safety feature.** The Armor Line's thick arms and TPU boots are there to save the frame, not to make a 7" quad harmless to anyone it hits.
- **Know where your arms ring.** The Armor Line's lowest mode is worked out at about 190 Hz and the Shell Line's at 87 to 159 Hz, [an open defect](../concepts/arm-engineering.md#the-shell-lines-open-defect). In a fast cruise the props pass through such modes. Turn on the flight controller's RPM filter, and watch for jello and hot motors on the first flights.
- **Arm bolts have a class.** The Armor Line's joint holds its limits with class 10.9 bolts and fails both with stainless ones.
- **Fibre direction matters.** An arm cut at 45 degrees to the weave is several times weaker than its numbers. Tell your shop to cut along the fibres.
- **Payloads are not rated.** Orb's README states that neither the cargo plate's strength nor the motors' thrust was calculated for its payload figures. Do not hang anything you cannot afford to drop.
- **Your parts are not the envelopes.** A fit check passes on a modelled box. Test-fit your real electronics.

If you find a design flaw that makes a frame unsafe to fly, report it privately: see [`SECURITY.md`](../../SECURITY.md).

## No warranty

The code is GPL-3.0-or-later and the design files are CERN-OHL-S-2.0. Both licences provide the work **as is, without warranty**. You build it, you fly it, you are responsible for it. See [Licensing and credits](licensing-and-credits.md).
