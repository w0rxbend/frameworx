"""The motors Longbow takes, and how its deck holds them: screws up through the keel's ring, a washer under each head.

Read on 2026-12-27, one row for each maker's drawing: name, class, bell, the DIAMETER of the screws' circle, the foot's
thickness, its reach from the axis, the recess in its middle, the bell's lower edge above the mount face and, where
drawn, the windings'. Circles and bells are printed on the drawings; reach, recess, heights and some of the feet were
measured on them, scaled by the bell, and are good to about 0.3 mm. No motor was measured by hand.
"""

from longbow import geometry as GEO
from longbow import params as P
from longbow.motorfit import M3, Motor, Mount, Row, pad_rows, room_rows, thread_row

MOTORS = (
    Motor("iFlight XING2 2506", "2506", 31.7, 16.0, 2.5, 11.0, 10.9, 6.7),
    Motor("BrotherHobby Avenger 2806.5", "2806.5", 32.9, 19.0, 2.5, 13.0, 12.9, 5.5),
    Motor("T-Motor F90 2806.5", "2806.5", 33.4, 19.0, 3.2, 12.8, 12.0, 6.5),
    Motor("iFlight XING 2806.5", "2806.5", 35.1, 19.0, 3.6, 12.5, 12.0, 8.1),
    Motor("iFlight XING2 2806.5", "2806.5", 35.0, 19.0, 3.5, 12.5, 12.0, 8.25),
    Motor("Hobbywing RTF-2807SL", "2807", 34.0, 19.0, 3.0, 12.4, 13.2, 6.2, 5.4),
    Motor("Hobbywing XRotor 2807 PRO", "2807", 33.6, 19.0, 3.6, 12.5, 13.2, 6.9, 6.3),
    Motor("T-Motor 2807 1250KV", "2807", 32.9, 19.0, 3.0, 12.6, 13.2, 6.4),
    Motor("iFlight NIDICI 2807", "2807", 33.6, 19.0, 3.0, 12.7, 13.4, 6.7),
)


def mount() -> Mount:
    from longbow.accessories.wire_grommet import FLANGE

    r, length, w = P.WIRE_SLOT
    return Mount(
        motors=MOTORS,
        kind=M3,
        centres=P.MOTORS,
        out={q: P.arm_dir(q) for q in P.QUADS},
        z_face=P.Z_DECK,
        t_pad=P.T_SKIN,
        hole_d=P.D_M3,
        bore_d=P.MOTOR_BORE,
        wall=2.0,
        z_seat=P.Z_UPPER,
        washer=P.M3_WASHER,
        head=P.M3_HEAD,
        screw=P.MOTOR_SCREW,
        driver_d=3.0,
        leads_to=P.ARM_R - (r + length / 2 + w / 2 + FLANGE) - 0.1,  # to the rim of the grommet they go down through
    )


def pads() -> dict:
    return dict.fromkeys(P.QUADS, GEO.parts()["skin_upper"])


def world() -> dict:
    """Everything fitted, by name: the frame's parts and every printed part in its place."""
    from longbow import accessories as ACC

    out = dict(GEO.parts())
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            out[f"{a.name} {i}"] = p
    return out


def motor_checks() -> list[Row]:
    mt = mount()
    return [*pad_rows(mt, pads()), thread_row(mt), *room_rows(mt, world())]
