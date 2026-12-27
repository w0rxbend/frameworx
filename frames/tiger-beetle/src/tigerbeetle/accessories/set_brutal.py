"""Protection set "brutal": arm covers, body sides with an air intake and nose panels as cast concrete.

The model is the inverted ziggurat of a 1960s town hall: masses that are widest at the top and step back
below on 45 degree planes. That is also the shape a part has to have to print on its top face without
supports, so nothing here is decoration laid over a different shape.

  arm_brutal    on the hooks and wire tunnel of `arm_armor`: a sawtooth roof, four times the same block
  side_brutal   on the two arm standoffs, like the other side panels: one hood a side. Its mouth is as high and
                as deep as the panel allows and is raked back at 45 degrees under a visor. The air meets a
                45 degree floor and is turned inboard through the missing skin beside it, onto the stack
  nose_brutal   on the ring and tabs of `nose_panel`: a cornice over two deep bays. The bolts stand in the bays,
                and the wall behind them is open to the VTX. These are side vents, not intakes: the air
                leaves (or enters) sideways. The bow is a closed pillar beside the camera

One step (STEP) sets the massing in plan: the side hood stands two steps out from its rear block, and the nose
comes in by one step at each bay on the way to the camera, so it stays out of the hood's way. Both panels
stand on a column at each end; what is between them hangs above one line (SILL). Nothing is rounded except
the mounts. The only texture is corduroy: vertical board marks on the big faces, never fewer than three.

The slabs look solid and are hollow, open downwards, which is upwards on the printer.
"""

import numpy as np
from stinger.accessories.kit import FIT, WALL, Accessory, box, disc, mirror_x, poly, prism, prism_x, prism_y
from stinger.meshcheck import mesh

from tigerbeetle import frame as F
from tigerbeetle import model as M
from tigerbeetle.accessories import arm_armor as A
from tigerbeetle.accessories import nose_panel as N
from tigerbeetle.accessories.panel_variants import SKIN, _clips, _place, _skin, _wire_gap, chord
from tigerbeetle.accessories.side_panel import GAP_H, R_OUT, Z0, Z1
from tigerbeetle.accessories.wire_clip import TUNNEL
from tigerbeetle.measure import overlap

STEP = 3.5  # the massing module
LIP = 3.2  # apparent thickness of the slabs, shown at the mouth of the hood
ROOF = 2.0
BOARD_W, BOARD_D, BOARD_PITCH, BOARD_EDGE = 1.8, 0.8, 4.0, 1.3  # board marks; the least land beside an outer one
SLAB = WALL + BOARD_D  # outer walls keep a full WALL behind the board marks
SILL = Z0 + GAP_H  # the underside of everything that hangs between two columns
DIAG = 2**0.5
CORNER = DIAG - 1  # how far an inset by 1 moves the corner between a straight and a 45 degree plane

ARM_TOP = 12.9  # over the arm's underside; frame Z 14.9: just under SILL, so a side panel slides over it
ARM_EAVE = 7.5  # the 45 degree planes start here
ARM_NARROW, ARM_WIDE = 8.95, 11.4  # half widths of the two blocks: the arm's own plan plus a wall
TEETH = 4  # the last one, at the root, is the wide block
LIGHT = 2.6  # length of the slot at the foot of each 45 degree plane, down into the wire tunnel


def _marks(lo: float, hi: float) -> list[float]:
    """Where the board marks of a face from lo to hi start: centred on it, three at least or none."""
    n = int((hi - lo - 2 * BOARD_EDGE - BOARD_W) // BOARD_PITCH) + 1
    first = (lo + hi - (n - 1) * BOARD_PITCH - BOARD_W) / 2
    return [first + i * BOARD_PITCH for i in range(n)] if n >= 3 else []


# --- body sides -----------------------------------------------------------------------------------
# drawn in the panel frame of `panel_variants`: x forward, y inboard (outward is negative), z up
TAIL = 0.5
FACE = 16.5  # the hood's outer face is at y = -FACE
REAR = FACE - 2 * STEP  # and the block behind it
REAR_END = 14.0  # where the plane between the two starts
MOUTH = 62.0  # the visor's front edge
VISOR = 4.0  # height of the visor's front face; under it the mouth is raked back at 45 degrees
HEEL = 17.0
SILL_X = MOUTH - (Z1 - SILL - VISOR)  # the mouth's sill
FLOOR = 1.2  # the floor starts this far up the rake: the two planes meet there at a right angle
BUTTRESS = 6.0  # 45 degree foot of the front column, which also shortens the bridge under the opening
INTAKE_MIN = 100.0  # mm2 per side


def _hood_plan(t: float, back: float):
    """Plan of the two blocks shrunk by t on the outer side, back to y = `back`."""
    k = t * CORNER
    return poly(
        [
            (TAIL + t * DIAG - (R_OUT + back), back),
            (TAIL + REAR - R_OUT + k, -REAR + t),
            (REAR_END + k, -REAR + t),
            (REAR_END + FACE - REAR + k, -FACE + t),
            (MOUTH + 1, -FACE + t),
            (MOUTH + 1, back),
        ]
    )


def _hood_side(t: float = 0.0):
    """(x, z) outline: heel, underside, raked mouth (moved back by t) and visor."""
    heel = [(TAIL + HEEL - (Z1 - SILL), Z1), (TAIL + HEEL, SILL)]
    return poly([*heel, (SILL_X - t * DIAG, SILL), (MOUTH - t, Z1 - VISOR + t * CORNER), (MOUTH - t, Z1)])


def _ramp(lift: float, z_end: float):
    """(x, z) region over (or, with z_end below, under) the floor that climbs back from the sill at 45 degrees."""
    x, z = SILL_X + FLOOR, SILL + FLOOR + lift
    if z_end > z:
        return poly([(99, z), (x, z), (x - (z_end - z), z_end), (99, z_end)])
    return poly([(x, z), (x - 60, z + 60), (x - 60, z_end), (x, z_end)])


def _side():
    _a, _ang, length = chord()
    inner = R_OUT - SKIN
    part = _skin(length) - _wire_gap(length)
    for x in (0.0, length):  # square columns round the outboard half of the clips
        part += box(x - R_OUT, -R_OUT, Z0, x + R_OUT, 0, Z1)
    part += prism(_hood_plan(0.0, -inner), Z0, Z1) & prism_y(_hood_side(), -60, 0)
    for g in _marks(REAR_END + FACE - REAR, MOUTH):
        part -= box(g, -FACE - 1, Z0 - 1, g + BOARD_W, -FACE + BOARD_D, Z1 + 1)
    # the air: over the floor; at the mouth the walls and the roof are LIP thick
    air = prism(_hood_plan(SLAB, -R_OUT), Z0, Z1) & prism_y(_ramp(0.0, Z1 - ROOF), -60, 0)
    air -= (box(-60, -60, Z0, 99, 0, Z1) - box(-60, -FACE + LIP, Z0, 99, 0, Z1 - LIP)) - prism_y(
        _hood_side(LIP), -60, 0
    )
    part -= air
    # the missing skin: over the floor as far as the front column, which stands on a 45 degree foot
    end, z = length - R_OUT, SILL + LIP
    part -= prism_y(
        _ramp(0.0, Z1 - ROOF) & poly([(0, z), (end - BUTTRESS, z), (end, z + BUTTRESS), (end, Z1), (0, Z1)]),
        -R_OUT - 0.01,
        0.0,
    ) & box(0, -R_OUT - 0.01, Z0, end, 0.1 - inner, Z1)
    # the hollow under the floor; the rear block has no board marks and needs less wall
    rear = box(TAIL + REAR - R_OUT + WALL * CORNER, -REAR + WALL, Z0, REAR_END, -R_OUT, Z1 - ROOF)
    part -= (
        (prism(_hood_plan(SLAB, -R_OUT), Z0, Z1 - ROOF) + rear)
        & prism_y(_ramp(-WALL * DIAG, Z0 - 1), -60, 0)
        & box(-60, -60, Z0 - 1, SILL_X - LIP / 2, 0, Z1)
    )
    part = _clips(part).clean()
    return part, _seen(part), _open_skin(part)


def _seen(*parts) -> float:
    """mm2 of the mouth that a line of sight from straight ahead reaches: a ray grid against the finished parts.
    A ray counts if it passes the raked plane of the mouth before it meets anything."""
    e = 0.25
    a, ang, _length = chord()
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    ys, zs = np.meshgrid(np.arange(-FACE + e / 2, -R_OUT, e), np.arange(SILL + e / 2, Z1, e))
    y, z = ys.ravel()[:, None], zs.ravel()[:, None]
    first = np.full(y.shape[0], -np.inf)  # the most forward surface on each ray
    for part in parts:
        v, t = mesh(part)
        d = v[:, :2] - a
        v = np.column_stack([d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c, v[:, 2]])
        p, q, r = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        det = (q[:, 1] - p[:, 1]) * (r[:, 2] - p[:, 2]) - (r[:, 1] - p[:, 1]) * (q[:, 2] - p[:, 2])
        keep = np.abs(det) > 1e-9
        p, q, r, det = p[keep], q[keep], r[keep], det[keep]
        m = ((y - p[:, 1]) * (r[:, 2] - p[:, 2]) - (r[:, 1] - p[:, 1]) * (z - p[:, 2])) / det
        n = ((q[:, 1] - p[:, 1]) * (z - p[:, 2]) - (y - p[:, 1]) * (q[:, 2] - p[:, 2])) / det
        x = p[:, 0] + m * (q[:, 0] - p[:, 0]) + n * (r[:, 0] - p[:, 0])
        first = np.maximum(first, np.where((m >= 0) & (n >= 0) & (m + n <= 1), x, -np.inf).max(axis=1))
    rake = SILL_X + np.minimum(z[:, 0], Z1 - VISOR) - SILL
    return float((first < rake - 0.1).sum() * e * e)


def _open_skin(part) -> float:
    """mm2 open through the skin of the finished part, over the hood's length."""
    e, y = 0.05, -(R_OUT - SKIN / 2)
    probe = _place(box(R_OUT, y, SILL, chord()[2] - R_OUT, y + e, Z1))
    return (probe.volume - overlap(part, probe)) / e


# --- nose -----------------------------------------------------------------------------------------
# drawn in frame coordinates. Front to rear it is three lengths of one cornice, each a STEP further out
W_IN, W_OUT = N.X_WALL, N.X_WALL + N.SKIN
PLANE = 29.5  # the face of the piers and of the bow, all in one plane
CORNICE = ((44.0, 69.0, PLANE + 2 * STEP), (69.0, 97.0, PLANE + STEP), (97.0, 123.0, PLANE))  # y0, y1, face
FASCIA = 4.0
FLANK = 1.8
PIERS = ((44.0, 58.0), (66.8, 86.0))  # at the wall; each bay is square at its rear, at 45 degrees in front
BOW_Y = 95.0  # where the plane of the bow leaves the wall
BOW_CUT = 5.0  # off the top front edge: the camera's picture
BOW_IN = 23.6  # inner face of the bow's pillar, clear of the camera
VENTS = ((58.8, 66.4), (86.8, 94.6))
VENT_Z = (SILL + 4.5, 29.0)
VENT_MIN = 100.0


def _cornice(face: float, t: float, top: float, bottom: float):
    """(x, z) section shrunk by t: upright front, 45 degree soffit back to PLANE, upright pier."""
    z = Z1 - FASCIA - (face - PLANE)  # where the soffit meets the pier
    front = [(face - t, top), (face - t, Z1 - FASCIA + t * CORNER)] if face > PLANE else [(PLANE - t, top)]
    return poly([(W_IN - 1, top), *front, (PLANE - t, z + t * CORNER), (PLANE - t, bottom), (W_IN - 1, bottom)])


def _nose():
    cx, cy = F.standoffs()["standoff_front_right"][:2]
    r = N.RING_BORE / 2 + N.SKIN
    beams = [
        (prism_y(_cornice(f, 0.0, Z1, Z0), a, b), prism_y(_cornice(f, SLAB, Z1 - ROOF, Z0 - 1), a, b), f, a, b)
        for a, b, f in CORNICE
    ]
    part = beams[0][0] + beams[1][0] + beams[2][0]
    part -= box(0, 0, Z0 - 1, W_IN, 200, Z1 + 1)
    # the two bays: under a roof as thick as the tabs, behind the fascia
    far = PLANE + 3 * STEP
    for (_, y0), y1 in zip(PIERS, (PIERS[1][0], BOW_Y), strict=True):
        bay = prism(poly([(W_OUT, y0), (W_OUT, y1), (far, y1 + far - W_OUT), (far, y0)]), Z0 - 1, Z1 - N.TAB_T)
        for _solid, _hollow, f, a, b in beams:
            part -= bay & box(W_OUT, a, Z0 - 1, f - (FLANK if f > PLANE else -1), b, Z1)
    z0, z1 = VENT_Z  # the sill falls outwards at 45 degrees: no bridge
    for a, b in VENTS:
        part -= prism_y(poly([(W_IN - 1, z0 + 1), (W_OUT + 1, z0 - N.SKIN - 1), (W_OUT + 1, z1), (W_IN - 1, z1)]), a, b)
    # the piers are folded walls: hollow, open inboard and downwards; the second one hangs
    (a0, a1), (b0, b1) = PIERS
    d = FLANK * DIAG
    hollow = beams[0][1] + beams[1][1]
    part -= hollow & box(0, a0 + FLANK, Z0 - 1, 99, a1 - FLANK, Z1)
    y = b1 - FLANK
    reveal = poly([(W_IN - 1, b0 + d - 3.0), (W_OUT + y - b0 - d, y), (W_IN - 1, y)])
    part -= hollow & prism(reveal, Z0 - 1, Z1)
    part -= box(0, a1, Z0 - 1, 99, BOW_Y, SILL)
    # the bow: one closed pillar, from the 45 degree plane round the standoff to the front
    y1 = CORNICE[-1][1]
    part -= box(0, cy - r, Z0 - 1, BOW_IN, 200, Z1 + 1)
    part += box(cx, cy - r, Z0, BOW_IN + 0.01, cy + r, Z1)
    cut = [(y1 - BOW_CUT, Z1), (y1 + 1, Z1 - BOW_CUT - 1), (y1 + 1, Z1 + 1), (y1 - BOW_CUT, Z1 + 1)]
    part -= prism_x(poly(cut), 0, 60)
    room = poly(
        [
            (W_IN - 1, BOW_Y + d - 3.0),
            (PLANE - SLAB, BOW_Y + d + PLANE - SLAB - W_OUT),
            (PLANE - SLAB, y1 - FLANK),
            (BOW_IN + WALL, y1 - FLANK),
            (BOW_IN + WALL, cy),
            (W_IN - 1, cy),
        ]
    ) - disc((cx, cy), 2 * r)
    part -= prism(room, Z0 - 1, Z1 - ROOF) - prism_x(poly([(y - d, z) for y, z in cut[:2]] + cut[2:]), 0, 60)
    # board marks, up to the soffit of the cornice, which stays bare
    faces = (PIERS[0], (b0 + PLANE - W_OUT, b1), (BOW_Y + PLANE - W_OUT, y1))
    for (lo, hi), (_a, _b, f) in zip(faces, CORNICE, strict=True):
        top = Z1 - FASCIA - (f - PLANE) if f > PLANE else Z1 + 1
        for g in _marks(lo, hi):
            part -= box(PLANE - BOARD_D, g, Z0 - 1, PLANE + 0.01, g + BOARD_W, top)
    part = N.mount_nose(part, "nose_panel")
    return part, _open_wall(part)


def _open_wall(part) -> float:
    """mm2 open through the wall of the finished nose, in the two bays only."""
    e, x = 0.05, (W_IN + W_OUT) / 2
    probes = [box(x, y0, SILL, x + e, y1, Z1) for (_, y0), y1 in zip(PIERS, (PIERS[1][0], BOW_Y), strict=True)]
    return sum(p.volume - overlap(part, p) for p in probes) / e


# --- arms -----------------------------------------------------------------------------------------
def _section(w: float, top: float, z0: float):
    rise = top - ARM_EAVE
    return poly([(-w, z0), (w, z0), (w, ARM_EAVE), (w - rise, top), (-w + rise, top), (-w, ARM_EAVE)])


def _arm(half):
    pitch = (A.U1 - A.U0) / TEETH
    rise = ARM_TOP - ARM_EAVE
    body = prism_x(_section(ARM_NARROW, ARM_TOP, -A.HOOK_T), A.U0, A.U1)
    body += prism_x(_section(ARM_WIDE, ARM_TOP, -A.HOOK_T), A.U1 - pitch, A.U1)
    roof = M.T_ARM + FIT + TUNNEL[1]
    tw = TUNNEL[0] / 2
    for i in range(TEETH):
        x = A.U0 + i * pitch
        body -= prism_y(poly([(x, ARM_EAVE), (x + rise + 1, ARM_TOP + 1), (x, ARM_TOP + 1)]), -20, 20)
        body -= box(x, -tw, roof - 1, x + LIGHT, tw, ARM_TOP)
        # hollow behind the slope: parallel to it, a wall thick everywhere
        z0, z1, t = M.T_ARM + FIT, ARM_TOP - ROOF, WALL * 1.41421
        a = x + t - ARM_EAVE  # the inner slope is z = x - a
        hollow = [(a + z0, z0), (x + pitch - ROOF, z0), (x + pitch - ROOF, z1), (a + z1, z1)]
        # and no wider than the arm: the side walls below would otherwise start on a ledge
        body -= (
            prism_y(poly(hollow), -20, 20)
            & prism_x(_section(ARM_NARROW - WALL, ARM_TOP - t + WALL, 0), A.U0, A.U1)
            & prism(A.plan(half), 0, ARM_TOP)
        )
    for g in _marks(A.U1 - pitch, A.U1):  # board marks on the wide block only
        for y in (-ARM_WIDE - 1, ARM_WIDE - BOARD_D):
            body -= box(g, y, -5, g + BOARD_W, y + 1 + BOARD_D, ARM_TOP + 1)
    return A.mount_cover(body, half)


def build() -> list[Accessory]:
    mid, half, slack = A.half_widths()
    arm = _arm(half)
    arms = A.place_cover(arm, mid)
    side, mouth, outlet = _side()
    wires = overlap(side, _place(_wire_gap(chord()[2])))
    nose, vents = _nose()
    out = [
        Accessory(
            "arm_brutal",
            "Brutal arm cover, sawtooth roof over the wire tunnel",
            arms["front_right"],
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(arms[q] for q in A.QUADS[1:]),
            in_assembly=False,
            checks=[
                ("follows the traced arm", slack < 1.0, f"at most {slack:.2f} mm of extra play on the narrower side"),
                A.one_print(arm, mid),
            ],
            ceilings=6 * A.HOOK * A.HOOK_LEN,  # the hooks: 1.4 mm cantilevers
            color="concrete",
            notes="Fit the side panels first. Lay the motor wires on the arm, then press it down from above until "
            "the hooks snap under. It replaces the wire clip.",
        )
    ]
    for tag, title, part, checks, notes in (
        (
            "side",
            "Brutal body side with an air intake",
            side,
            [
                ("intake area", mouth >= INTAKE_MIN, f"{mouth:.0f} mm2 of open mouth, seen from straight ahead"),
                ("open through to the stack", outlet >= INTAKE_MIN, f"{outlet:.0f} mm2 open through the skin"),
                ("room for the motor wires", wires < 1e-3, f"{wires:.3f} mm3 in the gap under the panel"),
            ],
            "Push it on from outside, the mouth towards the camera, before the arm covers: they are in its way. "
            "To take it off, take the covers of that side off first.",
        ),
        (
            "nose",
            "Brutal nose panel (VTX bay and camera)",
            nose,
            [
                *N.nose_checks(nose, "nose_panel"),
                ("vents over the VTX", vents >= VENT_MIN, f"{vents:.0f} mm2 open through the wall in two bays"),
            ],
            "Snap it round the camera mount's sleeve from outside, then bolt the tabs up under the top plate.",
        ),
    ):
        for hand, p in (("right", part), ("left", mirror_x(part))):
            out.append(
                Accessory(
                    f"{tag}_brutal_{hand}",
                    f"{title}, {hand}",
                    p,
                    bed=(0, 0, 1),
                    in_assembly=False,
                    checks=list(checks),
                    # the side: the strip of skin under the opening, from the floor to the column's foot
                    ceilings=(chord()[2] - R_OUT - BUTTRESS - SILL_X - 2 * FLOOR + LIP) * SKIN
                    if tag == "side"
                    else 0.0,
                    color="concrete",
                    joints=N.nose_joints(f"{tag}_brutal_{hand}", "nose_panel") if tag == "nose" else (),
                    notes=f"{notes} Left and right are different prints.",
                )
            )
    return out
