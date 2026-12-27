"""The motors Coral takes, and how its printed pads hold them: four screws from below, beside the web and the shin.

Read on 2026-12-27, one row for each maker's drawing: name, class, bell, the DIAMETER of the screws' circle, the foot's
thickness, its reach from the axis, the recess in its middle, the bell's lower edge above the mount face and, where
drawn, the windings'. Circles and bells are printed on the drawings; reach, recess, heights and some of the feet were
measured on them, scaled by the bell, and are good to about 0.3 mm. No motor was measured by hand.
"""

from math import sqrt

from coral import geometry as GEO
from coral import params as P
from coral.motorfit import M3, Motor, Mount, Row, pad_rows, room_rows, thread_row

MOTORS = (
    Motor("Hobbywing XRotor 2207.5SL", "2207", 28.0, 16.0, 3.1, 10.3, 11.0, 5.9, 5.0),
    Motor("T-Motor F60 Pro V 2207.5", "2207", 26.8, 16.0, 2.8, 10.8, 10.0, 6.4),
    Motor("iFlight XING-E Pro 2207", "2207", 28.5, 16.0, 2.5, 11.0, 9.8, 6.0),
    Motor("iFlight XING2 2207", "2207", 29.1, 16.0, 2.5, 11.0, 11.0, 5.8),
    Motor("iFlight XING-E Pro 2306", "2306", 29.5, 16.0, 2.6, 11.0, 9.8, 6.2),
)


def mount() -> Mount:
    return Mount(
        motors=MOTORS,
        kind=M3,
        centres=P.MOTORS,
        out={q: tuple(s / sqrt(2) for s in P.sign(q)) for q in P.QUADS},
        z_face=0.0,
        t_pad=P.T_PAD,
        hole_d=P.D_M3,
        bore_d=P.MOTOR_BORE,
        wall=2.0,
        z_seat=-P.T_PAD,
        washer=(P.M3_HEAD[0], 0.0),
        head=P.M3_HEAD,
        screw=P.MOTOR_SCREW,
        driver_d=3.0,
        leads_to=22.0,  # beyond the bell they lie on the open flange, all the way to the slot by the keel
    )


def pads() -> dict:
    return dict.fromkeys(P.QUADS, GEO.parts()["unibody"])


def world() -> dict:
    """Everything fitted, by name: the frame's parts and every printed part in its place."""
    from coral import accessories as ACC

    out = dict(GEO.parts())
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            out[f"{a.name} {i}"] = p
    return out


def motor_checks() -> list[Row]:
    mt = mount()
    return [*pad_rows(mt, pads()), thread_row(mt), *room_rows(mt, world())]
