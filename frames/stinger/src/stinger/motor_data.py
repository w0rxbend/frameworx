"""What the makers' drawings say of a motor's mounting. Numbers only: `motors.py` holds them against the pad.

Read on 2026-12-27, one row for each drawing. The circle, and the foot's height where it is a round figure, are printed
on the drawing; the rest was measured on it, scaled by the printed bell, and is good to about 0.3 mm. Pages:

  2207   Hobbywing XRotor 2207.5SL, T-Motor F60 Pro V, iFlight XING-E Pro 2207 and XING2 2207
  2306   iFlight XING-E Pro 2306
  2506   iFlight XING2 2506
  2806.5 BrotherHobby Avenger, T-Motor F90, iFlight XING and XING2
  2807   Hobbywing RTF-2807SL and XRotor 2807 PRO, T-Motor 2807 1250KV, iFlight NIDICI
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Motor:
    name: str
    size: str  # the class a frame names
    bell_d: float
    circle_d: float  # DIAMETER of the circle the four screws stand on: opposite holes are this far apart
    foot_t: float  # height of the threaded foot: all the thread there is
    foot_r: float  # farthest point of its four lobes from the axis
    recess_d: float  # inside this the foot does not touch the arm
    bell_z: float  # lower edge of the bell above the mount face
    windings: float | None = None  # where the windings begin, if the drawing shows them


MOTORS = (
    Motor("Hobbywing XRotor 2207.5SL", "2207", 28.0, 16.0, 3.1, 10.3, 11.0, 5.9, 5.0),
    Motor("T-Motor F60 Pro V 2207.5", "2207", 26.8, 16.0, 2.8, 10.8, 10.0, 6.4),
    Motor("iFlight XING-E Pro 2207", "2207", 28.5, 16.0, 2.5, 11.0, 9.8, 6.0),
    Motor("iFlight XING2 2207", "2207", 29.1, 16.0, 2.5, 11.0, 11.0, 5.8),
    Motor("iFlight XING-E Pro 2306", "2306", 29.5, 16.0, 2.6, 11.0, 9.8, 6.2),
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


def named(sizes) -> tuple[Motor, ...]:
    """The motors of these classes. A class nobody has a drawing of is an error, not an empty list."""
    missing = [s for s in sizes if not any(m.size == s for m in MOTORS)]
    assert not missing, f"no drawing of a {missing} motor"
    return tuple(m for m in MOTORS if m.size in sizes)
