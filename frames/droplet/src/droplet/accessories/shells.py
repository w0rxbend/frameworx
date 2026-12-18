"""The skin: two body shells, eight arm sleeves, eight motor pods. PETG or ASA, one colour."""

from droplet import params as P
from droplet import shell as S
from droplet.accessories.base import Accessory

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
            notes="prints standing on its rim; bridges are the flat ceiling terraces; camera window, vent holes",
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
            bridges=1600.0,  # the wire channel's ceiling: spans the arm + 0.6 mm (14.6-24.6 mm), ~80 mm long
            overhang=40.0,
            notes="a channel for the motor wires runs inside; its ceiling is a 14.6-24.6 mm bridge",
        ),
        Accessory(
            "sleeve_bottom",
            "Arm sleeve, bottom",
            S.sleeve(FIRST, True),
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(S.sleeve(q, True) for q in REST),
            bridges=1780.0,  # its face on the arm's underside: the same 14.6-24.6 mm span
            overhang=40.0,
        ),
        Accessory(
            "pod_top",
            "Motor cup",
            S.pod_top(FIRST),
            qty=4,
            instances=tuple(S.pod_top(q) for q in REST),
            bridges=155.0,  # the 1.1 mm ring over the motor's pad and the wire channel's end
            overhang=20.0,
        ),
        Accessory(
            "pod_foot",
            "Motor foot",
            S.pod_foot(FIRST),
            qty=4,
            instances=tuple(S.pod_foot(q) for q in REST),
            overhang=20.0,
            notes="prints foot down: a 45 degree chamfer",
        ),
    ]
