"""The skin: two body shells, eight arm sleeves, eight motor pods, the light bar's pipe and four landing legs.
PETG or ASA in graphite; the top sleeves in orange; the light pipe in clear PETG; the legs in TPU."""

from swift import params as P
from swift import shell as S
from swift.accessories.base import Accessory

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
            notes="prints sole-down: a flat sole, a 45 degree chamfer, a straight skirt",
        ),
        Accessory(
            "sleeve_top",
            "Arm sleeve, top",
            S.sleeve(FIRST, False),
            qty=4,
            instances=tuple(S.sleeve(q, False) for q in REST),
            color="accent",
            bridges=1600.0,  # the wire channel's ceiling: spans the arm + 0.6 mm (14.6-24.6 mm), ~80 mm long
            overhang=40.0,
            notes="the motor wires run in a channel inside; its ceiling is a 14.6-24.6 mm bridge",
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
            hardware="4x M2x6 low-head, from above through the ring into the landing leg",
            notes="prints foot-down: a 45 degree chamfer",
        ),
        Accessory(
            "leg",
            "Landing leg",
            S.leg(FIRST),
            bed=(0, 0, 1),
            qty=4,
            instances=tuple(S.leg(q) for q in REST),
            material="TPU 95A",
            color="soft",
            bridges=12.0,  # the four blind pilot holes' ends
            notes="prints flange-down on the bed; the cone narrows 23 degrees going up",
        ),
        Accessory(
            "light_pipe",
            "Light bar light pipe",
            S.light_pipe(),
            bed=(0, -1, 0),
            material="PETG, clear",
            color="clear",
            notes="prints on the flange's back face; push it in from inside before the shell goes on, "
            "glue it along the flange; a short LED strip on tape sits behind it",
        ),
    ]
