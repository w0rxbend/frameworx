"""The motors Swan takes, and how its pads hold them: four M2 up through the leg's clamp plate and its posts.

Read on 2026-12-27, one row for each maker's drawing: name, class, bell, the DIAMETER of the screws' circle, the foot's
thickness, its reach from the axis, the recess in its middle, the bell's lower edge above the mount face and, where
drawn, the windings'. Circles and bells are printed on the drawings; reach, recess, heights and some of the feet were
measured on them, scaled by the bell, and are good to about 0.3 mm. No motor was measured by hand.
"""

from swan import geometry as GEO
from swan import params as P
from swan.motorfit import GAP, M2, Motor, Mount, Row, cyl, near, pad_rows, room_rows, thread_row

MOTORS = (
    Motor("T-Motor P1804", "1804", 22.9, 12.0, 2.4, 8.5, 6.6, 4.9),
    Motor("iFlight XING2 1806", "1806", 25.2, 12.0, 2.5, 8.6, 7.6, 5.1),
    Motor("T-Motor F2004", "2004", 24.3, 12.0, 2.5, 8.4, 8.2, 5.0),
    Motor("iFlight XING 2005", "2005", 26.8, 12.0, 2.0, 8.5, 8.8, 4.45),
)


def mount() -> Mount:
    from swan.accessories.landing_leg import SQUEEZE

    return Mount(
        motors=MOTORS,
        kind=M2,
        centres=P.MOTORS,
        out={q: GEO.arm_axes(q)[1] for q in P.QUADS},
        z_face=P.Z_PAD,
        t_pad=P.Z_PAD,
        hole_d=P.D_M2,
        bore_d=P.MOTOR_BORE,
        wall=1.2,
        z_seat=SQUEEZE - P.T_FLANGE - P.T_CLAMP,  # bolted up, the clamp's posts close the 0.1 mm to the pad
        washer=(P.M2_HEAD[0], 0.0),
        head=P.M2_HEAD,
        screw=P.MOTOR_SCREW,
        driver_d=2.6,
        leads_to=P.PAD_R + 1.0,  # out through the collar; there they climb onto the arm
    )


def pads() -> dict:
    return dict.fromkeys(P.QUADS, GEO.parts()["unibody"])


def clamps() -> dict:
    """The clamps as bolted up: SQUEEZE higher than they are drawn, their posts against the pad."""
    from swan import accessories as ACC
    from swan.accessories.landing_leg import SQUEEZE

    acc = next(a for a in ACC.assembly() if a.name == "leg_clamp")
    return {q: p.translate((0, 0, SQUEEZE)) for q, p in zip(P.QUADS, (acc.part, *acc.instances), strict=True)}


def world() -> dict:
    """Everything fitted, by name: the frame's parts and every printed part in its place."""
    from swan import accessories as ACC

    out = dict(GEO.parts())
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            out[f"{a.name} {i}"] = p
    for i, q in enumerate(P.QUADS):
        out[f"leg_clamp {i}"] = clamps()[q]
    return out


def bell_row(mt: Mount, unibody) -> Row:
    """How far each motor's turning bell stays from the collar and the arm, measured on the unibody."""
    q = P.QUADS[0]
    collar, gaps = near(unibody, mt.centres[q]), {}
    for m in mt.motors:
        bell = cyl(*mt.centres[q], mt.z_face + m.bell_z, mt.z_face + 16.0, m.bell_d)
        gaps[m] = bell.distance_to(collar)
    text = ", ".join(
        f"{m.size}: {m.bell_d:g} mm across, {mt.z_face + m.bell_z - P.Z_COLLAR:.2f} mm above the rim, {d:.2f} mm away"
        for m, d in gaps.items()
    )
    return (f"each bell turns clear of its {2 * P.COLLAR_R:g} mm collar", min(gaps.values()) >= GAP, text)


def motor_checks() -> list[Row]:
    mt = mount()
    seats = pads()
    return [*pad_rows(mt, seats, clamps()), thread_row(mt), *room_rows(mt, world()), bell_row(mt, seats[P.QUADS[0]])]
