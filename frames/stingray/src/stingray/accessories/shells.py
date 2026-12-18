"""The skin: two body shells, eight arm sleeves, four motor cups, four feet with legs, four TPU boots.

PETG or ASA in one colour; the motor cups in the accent colour, the boots in teal TPU."""

from stingray import params as P
from stingray import shell as S
from stingray.accessories.base import Accessory

FIRST = P.QUADS[0]
REST = P.QUADS[1:]


def build() -> list[Accessory]:
    return [
        Accessory(
            "shell_top",
            "Top shell",
            S.shell_top(),
            bridges=2000.0,
            overhang=230.0,
            thin_share=0.06,
            notes="prints standing on its rim; the bridges are the ceiling's flat terraces; camera window, vent holes",
        ),
        Accessory(
            "shell_belly",
            "Belly shell",
            S.shell_belly(),
            overhang=20.0,
            thin_share=0.06,
            notes="prints sole down: a flat sole, a 45 degree chamfer, a straight skirt",
        ),
        Accessory(
            "sleeve_top",
            "Arm sleeve, top",
            S.sleeve(FIRST, False),
            qty=4,
            instances=tuple(S.sleeve(q, False) for q in REST),
            bridges=1100.0,
            overhang=40.0,
            notes="a sharp crest; inside, a channel for the motor wires under a flat, bridged ceiling",
        ),
        Accessory(
            "sleeve_bottom",
            "Arm sleeve, bottom",
            S.sleeve(FIRST, True),
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(S.sleeve(q, True) for q in REST),
            bridges=1800.0,
            overhang=40.0,
        ),
        Accessory(
            "pod_top",
            "Motor cup",
            S.pod_top(FIRST),
            qty=4,
            instances=tuple(S.pod_top(q) for q in REST),
            bridges=160.0,
            overhang=20.0,
            color="accent_hard",
            notes="accent colour: the same PETG/ASA from a second spool; the bridges are a 1.1 mm ring shelf over the "
            "motor pad's edge and the wire channel's ceiling",
        ),
        Accessory(
            "pod_foot",
            "Motor foot with leg",
            S.pod_foot(FIRST),
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(S.pod_foot(q) for q in REST),
            bridges=1000.0,
            overhang=20.0,
            notes="prints standing on its rim, leg up; the bridge is the screw-head pocket's ring ceiling (10 mm span)",
        ),
        Accessory(
            "leg_boot",
            "Leg boot",
            S.leg_boot(FIRST),
            qty=4,
            instances=tuple(S.leg_boot(q) for q in REST),
            material="TPU 95A",
            color="accent",
            notes="prints sole down; push it onto the leg's spigot, with a drop of glue if needed",
        ),
    ]
