"""The skin: two body shells, eight arm sleeves, eight motor pods. PETG or ASA, one colour."""

from pebble import params as P
from pebble import shell as S
from pebble.accessories.base import Accessory

FIRST = P.QUADS[0]
REST = P.QUADS[1:]


def build() -> list[Accessory]:
    return [
        Accessory(
            "shell_top",
            "Top shell",
            S.shell_top(),
            bridges=1500.0,
            overhang=150.0,
            thin_share=0.06,
            notes="prints standing on its rim; the bridges are the ceiling's flat terraces; camera window, vent holes",
        ),
        Accessory(
            "shell_belly",
            "Belly shell",
            S.shell_belly(),
            overhang=20.0,
            thin_share=0.06,
            notes="prints sole-down: a flat sole, a 45 degree chamfer, a straight skirt",
        ),
        Accessory(
            "sleeve_top",
            "Arm sleeve, top",
            S.sleeve(FIRST, False),
            qty=4,
            instances=tuple(S.sleeve(q, False) for q in REST),
            bridges=1000.0,
            overhang=40.0,
            notes="a channel inside carries the motor wires",
        ),
        Accessory(
            "sleeve_bottom",
            "Arm sleeve, bottom",
            S.sleeve(FIRST, True),
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(S.sleeve(q, True) for q in REST),
            bridges=1100.0,
            overhang=40.0,
        ),
        Accessory(
            "pod_top",
            "Motor cup",
            S.pod_top(FIRST),
            qty=4,
            instances=tuple(S.pod_top(q) for q in REST),
            bridges=140.0,
            overhang=20.0,
        ),
        Accessory(
            "pod_foot",
            "Motor foot",
            S.pod_foot(FIRST),
            qty=4,
            instances=tuple(S.pod_foot(q) for q in REST),
            overhang=20.0,
            notes="prints foot-down: a 45 degree chamfer",
        ),
    ]
