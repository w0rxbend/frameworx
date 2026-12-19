---
name: 3d-print-dfm
description: "Design-for-Manufacturability (DFM) guide for 3D-printed FDM parts (PETG, ASA, TPU 95A, PA-CF) and CNC-routed carbon-fiber plates built with build123d for FPV drone frames. Use when designing or reviewing print orientations (lay_on_bed), bed contact area (>= 20 mm^2), 220x220 mm bed envelopes, bridge/overhang budgets, wall thickness (0.9 mm print / 2.0 mm carbon web), M3/M2 heat-set inserts, self-tapping pilots, hex nyloc pockets, rotational symmetry (same_print vs accidental mirror images), or watertight 2-manifold STL/3MF meshes."
license: GPL-3.0-or-later
source: frameworx-workspace
---

# 3D Printing and CNC Carbon DFM (build123d / FPV Frames)

Actionable Design-for-Manufacturability rules for parametric `build123d` FPV frame parts that must print cleanly without supports on standard FDM printers and route cleanly on 3-axis CNC mills.

## 1. FDM Print Orientation (`lay_on_bed`)

Design every printable part in its **installed aircraft coordinates**, then declare its build-plate face via `bed` (the unit normal pointing into the print bed):

```python
def lay_on_bed(part: Part, bed: tuple[float, float, float]) -> Part:
    n, down = Vector(*bed).normalized(), Vector(0, 0, -1)
    axis = n.cross(down)
    if axis.length > 1e-9:
        out = part.rotate(Axis((0, 0, 0), axis), n.get_signed_angle(down, axis))
    elif n.Z > 0:
        out = part.rotate(Axis.X, 180)
    else:
        out = part.moved(Pos(0, 0, 0))
    bb = out.bounding_box()
    return out.translate(
        Vector(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)
    )
```

- **Export pre-oriented files**: Every STL, 3MF, and print STEP is exported **after** `lay_on_bed(part, acc.bed)` so slicers load it flat on `Z = 0` with zero manual rotation.
- **Standard poses**:
  - `fuselage_top`: rim down `(0, 0, -1)` on the parting plane (`Z_SPLIT`).
  - `belly_tub`: sole down `(0, 0, -1)`.
  - `landing_leg`: top flange down `(0, 0, 1)` so motor screw pockets sit cleanly at the bed end and cones taper inward upward.
  - `side_panel`: top edge down `(0, 0, 1)`.
  - `arm_fairing`: open channel side or flat back down to keep wire-tunnel bridges short and straight.
- **Layer-bond anisotropy**: FDM tensile strength across Z layer lines is roughly 40–60% of in-plane XY strength. Orient bending arms, load-bearing clips, and PA-CF unibodies so continuous XY perimeters carry primary bending stresses; verify layer-bond planes explicitly on structural prints.

## 2. Bed Contact Face (`>= 20 mm^2`) and Envelope (`220 x 220 mm`)

- **Flat bed contact minimum (`>= 20.0 mm^2`)**:
  - After `lay_on_bed`, sum the areas of all planar faces sitting at `Z = 0` (`f.bounding_box().size.Z < 1e-4`, `abs(f.center().Z) < 1e-4`, `f.normal_at().Z < -0.999`).
  - Require `contact >= 20.0 mm^2`. If a curved or narrow part falls below `20 mm^2`, add a flat chamfered landing pad or rim—do not rely on slicer rafts.
- **Bed envelope**:
  - **Armor Line**: `max(bb.size.X, bb.size.Y) <= 220.0 mm` (typical largest part: fuselage top `<= 167 mm`, so most parts also fit `180 x 180 mm` mini beds).
  - **Shell / Stinger / Tiger / Specials**: `<= 180.0 x 180.0 mm`.
  - **All-printed 5" unibody (Coral)**: `<= 256.0 x 256.0 mm`, checked against `220.0 mm` as well.

## 3. Support-Free Bridges and Overhangs

Every printed part is checked on its bedded triangle mesh (`printcheck.down_faces`) to print **without supports**:

- **Bed exemption**: Triangles with `min_z <= 0.3 mm` lie on the first layer and are ignored.
- **Bridge face**: Lifted downward triangle with `normal.Z < -0.985` (horizontal ceiling, within ~10° of flat).
- **Overhang face**: Lifted non-bridge downward triangle leaning steeper than `50°` from vertical (`normal.Z < -sin(50°)`).
- **Pass rule**: `bridges <= acc.bridges + tol` and `overhang <= acc.overhang + tol` (`tol = 5.0 mm^2` Armor Line, `3.0 mm^2` Shell/Engine).

### Design Tactics to Eliminate Supports

- **Chamfer `<= 45°` instead of stepping horizontally**: Replace internal ledges and counterbore roofs with 45° chamfers or stepped bridge pockets (sequential one-layer bridge slots around a bolt hole).
- **Teardrop horizontal bores**: Horizontal holes `> 6–10 mm` sag at the crown; crown them with a 45° teardrop peak or reorient the bore vertically.
- **Shell inner walls**: Keep lofted inner profiles leaning inward no steeper than 45° where possible (Shell Line zero-bridge rule); when box-carved internal bays leave flat ceilings (Armor Line), test-print the hardest small bridge part first (`arm_fairing`) before committing to the fuselage.
- **Honest budgets**: Start every new part with `bridges=0, overhang=0`, measure actual values, reduce geometry where practical, and set tight budgets with an explicit note explaining where the bridge lives. Never pad budgets loosely.

## 4. Minimum Wall Thickness (Print vs CNC Carbon)

### Printed Parts (0.4 mm Nozzle Baseline)

| Parameter | Target / Floor | Notes |
| --- | --- | --- |
| Ray-cast minimum wall floor (`THIN`) | **`0.9 mm`** | Minimum 2+ extruded lines (`0.4 mm` nozzle). Measured via 800–1200 inward Möller-Trumbore rays; share `< 0.9 mm` must be `<= thin_share` (`2%` default; `5–9%` on sculpted shells with fin tips/chamfers). |
| Nominal rigid shell wall (PETG/ASA) | **`1.3–1.8 mm`** | `1.8 mm` on Armor Line (4 perimeters + room); `1.3 mm` on Shell Line skins. |
| Nominal TPU 95A structural wall | **`1.6–2.4 mm`** | At least four `0.4 mm` perimeters (`1.6 mm`); `2.4 mm` on motor pod walls. |
| Clearance to carbon skeleton (`GAP`) | **`0.30–0.35 mm`** | Always subtract `carbon_room()` so printed armor never rubs or binds on carbon tolerances. |
| Clearance between mating prints | **`0.20–0.35 mm`** | `0.20 mm` per side for sliding TPU sleeves; `5.3 mm` bore slides over a `5.0 mm` standoff, `5.1 mm` bore with `3.9 mm` mouth snaps onto it. |
| Knife-edge avoidance | **`>= 45°` included angle** | Blunt acute convex edges to `>= 0.9 mm` flat land so tips do not curl or drop from slicer paths. |

### CNC Carbon Plates

| Parameter | Target / Floor | Notes |
| --- | --- | --- |
| Minimum carbon web (`MIN_WEB`) | **`>= 2.0 mm`** | Measured as the smallest distance between any two wires (`outer_wire`, `inner_wires`) on each `Plate` face via `plate_web(face)`. |
| Material ring around bolt bores | **`>= 1.2 mm`** | Radial wall ring outside every M3/M2 hole verified by `bore()`. |
| Inside corner fillet radius | **`>= R1.0 mm`** | Sized for a `2.0 mm` CNC router bit; apply `soften(shape, r, kind=Kind.ARC)` (`R1.8–R3.0 mm` typical). |
| Carbon bolt holes | **M3: `3.2 mm`, M2: `2.2 mm`** | Cut directly in DXF; never countersink or chamfer carbon plates. |
| Fiber weave orientation | **`0° / 90°` along arm axis** | Cut arms along the carbon weave; 45° bias cuts drastically reduce bending stiffness and strength. |

## 5. Fastener Geometry in Printed Parts

Exact nominal sizing from `hardware.py` (`SIZES`) for `0.4 mm` nozzle FDM prints:

| Feature | M3 | M2 | Design Rules |
| --- | --- | --- | --- |
| **Printed clearance hole** | `3.4 mm` | `2.3 mm` | `+0.3–0.4 mm` over nominal thread OD (carbon uses `3.2 / 2.2 mm`). |
| **Heat-set insert bore** | `4.0 mm` | `3.2 mm` | For standard knurled brass inserts (`4.6 mm` OD x `4.0 mm` L for M3; `3.0 mm` L for M2). |
| **Heat-set insert radial wall** | `>= 1.5 mm` | `>= 1.3 mm` | Minimum boss OD `>= 7.0 mm` (M3, use `8.0 mm` lugs) / `>= 5.8 mm` (M2). At least `85%` of ring must be solid material. |
| **Heat-set insert depth & engagement** | `L = 4.0 mm`; engage `2.8–7.0 mm` | `L = 3.0 mm`; engage `2.1–6.0 mm` | Extend blind shank clearance past insert bottom so the screw tip never bottoms out against solid plastic. |
| **Self-tapping pilot bore** | `2.6 mm` | `1.8 mm` | Drill pilot `>= screw_length + 0.3 mm` deep; thread engagement `>= 4.0 mm` (M3) / `>= 3.0 mm` (M2). |
| **Self-tapping radial wall** | `>= 1.5 mm` | `>= 1.2 mm` | Measured outside `d + 0.2 mm` (`>= 85%` solid ring) so thread-forming hoop stress does not crack PETG/ASA layers. |
| **Hex nyloc nut pocket** | `AF = 5.5 mm`, `H = 4.0 mm` | `AF = 4.0 mm`, `H = 1.6 mm` | Build hex with `RegularPolygon(AF / 2 * 1.1547 + 0.15, 6)` (`NUT_CORNERS = 2/sqrt(3) = 1.1547`, `+0.15 mm` radial fit). Depth ~`3.0 mm` in a `6.0 mm` ear traps wrench flats; ensure screw extends `>= H` past clamped stack to engage the nylon ring and nut bears on `>= 60%` of its underside. |
| **Socket head / counterbore** | `Ø5.5 x 3.0 mm` (driver `Ø3.5`) | `Ø3.8 x 2.0 mm` (driver `Ø2.5`) | Counterbore diameter `>= seat_d + 0.4–0.6 mm`. |
| **Button / pan head** | Button `Ø5.7 x 1.65 mm` (driver `Ø3.0`) | Pan `Ø4.0 x 1.6 mm` (driver `Ø3.0`) | Head/washer seat must bear on `>= 60%` of its ring on `clamps[0]`. |
| **Washer (required on soft TPU)** | `Ø7.0 x 0.5 mm` | `Ø5.0 x 0.3 mm` | Use under heads bearing on TPU ears or nose bumpers so tightening does not pull the head through. |

### Material Selection Quick Guide

- **PETG / ASA**: Rigid armor, fuselages, bellies, tail units, arm fairings, cradles, turrets (`1.27 g/cm^3` solid upper bound; ASA for UV/heat resistance; 4 perimeters, 20–40% infill).
- **TPU 95A**: Impact-absorbing motor pods, landing legs, bumpers, battery pads, camera shims, snap-on clips (`1.21 g/cm^3`; 4 perimeters, slow 20–25 mm/s, zero retractions where stringing hurts bores).
- **PA-CF (Carbon-filled Nylon)**: Structural printed unibodies (`1.20 g/cm^3`; dry 8 h at 80 °C before printing, hardened `0.4 mm` nozzle, enclosed chamber, 4 walls, 40–60% gyroid infill).

## 6. Rotational Symmetry (`same_print`, Never Accidental Mirror Images)

Multi-copy printed parts (`qty > 1`, such as 4x `landing_leg`, 4x `motor_pod`, 4x `arm_fairing`, 2x `roof_rail`) export **one** STL/3MF file printed `qty` times:

- **Invariant (`same_print`)**: Every placed instance must match the master `acc.part` up to a pure **Z-axis rotation + translation** (`0°`, `90°`, `-90°`, `180°`, or `atan2(y1, x1) - atan2(y0, x0)`), with `< 1%` unmatched volume.
- **Never put a mirrored copy into `instances`**: Unlike flat 2D carbon plates (which can be flipped upside down on the bench), a 3D-printed part with top/bottom features turned over becomes a different chirality—printing 4 copies of one STL will leave 2 parts unable to fit!
- **When asymmetry is unavoidable** (e.g., deadcat front/rear arm fairings, left/right side panels with asymmetric USB gates): create two distinct `Accessory` entries (`arm_fairing_front` / `arm_fairing_rear`, or `side_panel_left` / `side_panel_right`), each exporting its own STL and 3MF.
- **Test both directions**: Assert `same_print(acc)` passes for every registered accessory and write a negative test confirming `same_print` rejects a `part.mirror(Plane.YZ)` copy.

## 7. Watertight 2-Manifold STL and 3MF Mesh Validation

Before shipping any printable mesh:

1. **B-rep soundness first**: Require `len(part.solids()) == 1 and part.is_valid` and positive volume. Resolve Boolean slivers, self-intersections, or coincident-face tangencies in CAD—never rely on slicer auto-repair.
2. **Tessellation tolerance**: Export STLs at `tolerance=0.04 mm, angular_tolerance=0.25 rad` (tighten to `0.02 mm / 0.15 rad` for small snap fits or bearings).
3. **3MF export resilience**: OCCT occasionally emits a degenerate sliver triangle that `lib3mf` rejects. Always wrap `Mesher(unit=Unit.MM)` in a tolerance retry ladder:
   ```python
   for lin, ang in ((0.04, 0.25), (0.02, 0.15), (0.08, 0.35)):
       m = Mesher(unit=Unit.MM)
       try:
           m.add_shape(part, linear_deflection=lin, angular_deflection=ang)
       except RuntimeError:
           continue
       m.write(str(three_mf))
       break
   else:
       raise RuntimeError(f"no valid 3mf mesh for {three_mf.name}")
   ```
4. **Watertight 2-manifold mesh checks**:
   - **Closed & manifold**: Every undirected triangle edge `(min(a,b), max(a,b))` appears in **exactly 2** triangles (0 boundary/naked edges, 0 non-manifold edges with count `> 2`).
   - **Consistent outward orientation**: Signed mesh volume `V = sum(v0 . (v1 x v2)) / 6` is strictly positive and agrees with B-rep `part.volume` within ~`1%`.
   - **Clean geometry**: Zero NaN/Inf vertices, zero zero-area degenerate triangles, resting on `Z = 0` (`abs(min_z) < 0.05 mm`), units explicitly millimetres (`Unit.MM`).
   - **Binary cleanliness**: STL 80-byte header and 3MF XML members contain ASCII/English only (`just guard` scans both).

## Pre-Export DFM Checklist

- [ ] Part builds as 1 valid solid (`len(solids) == 1`, `is_valid`) and clears `carbon_room()` + all gear envelopes.
- [ ] `lay_on_bed(part, bed)` yields `>= 20 mm^2` flat contact at `Z = 0` and fits the bed (`220 x 220 mm` Armor Line / `180 x 180 mm` standard).
- [ ] Bridges and overhangs (`> 50°`) stay within honest documented budgets; no unbudgeted flat ceilings.
- [ ] Ray-cast thin walls (`< 0.9 mm`) stay within `thin_share`; CNC carbon webs `>= 2.0 mm` with `>= R1` inside corners.
- [ ] Heat-set insert bores (`4.0 / 3.2 mm`), self-tap pilots (`2.6 / 1.8 mm`), and hex nyloc pockets (`AF * 1.1547 + 0.30 mm` dia) meet wall, depth, and bearing rules.
- [ ] Every multi-copy accessory passes `same_print` (pure Z rotation, zero accidental mirrors).
- [ ] Exported STL and 3MF meshes are watertight 2-manifold solids resting on `Z = 0`.
