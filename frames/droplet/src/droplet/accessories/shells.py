"""The skin: two body shells, eight arm sleeves, eight motor pods. PETG or ASA, one colour."""

from droplet import params as P
from droplet import shell as S
from droplet.accessories.base import ARM_TURNS, HALF_TURN, Accessory

FIRST = P.QUADS[0]
# a sleeve's root follows the body, so the left and the right arms need mirror images: two prints of each sleeve,
# and each of them goes on two arms across from each other, a half turn apart
HANDS = {"a": ("front_right", "rear_left"), "b": ("front_left", "rear_right")}


def spots(quads: tuple) -> str:
    return " and ".join(quads).replace("_", " ")


def sleeve_at(kind: str, quad: str) -> str:
    """The name of the sleeve ("top" or "bottom") that sits on this arm."""
    hand = next(h for h, quads in HANDS.items() if quad in quads)
    return f"sleeve_{kind}_{hand}:{quad}"


def build() -> list[Accessory]:
    return [
        Accessory(
            "shell_top",
            "Top shell",
            S.shell_top(),
            bridges=2000.0,
            overhang=240.0,
            thin_share=0.06,
            notes="prints standing on its rim; bridges are the flat ceiling terraces; camera window, vent holes",
        ),
        Accessory(
            "shell_belly",
            "Belly shell",
            S.shell_belly(),
            bridges=95.0,  # the ceilings of the four screw-head recesses, 6.4 mm across
            overhang=20.0,
            thin_share=0.06,
            hardware="4x M3x12 button head from below, through the plate, into nyloc nuts held by the camera cradle "
            "and the VTX tray",
            notes="prints sole-down: a flat sole, a 45 degree chamfer, a straight skirt",
        ),
        *(
            Accessory(
                f"sleeve_top_{hand}",
                f"Arm sleeve, top, {hand.upper()}: {spots(quads)}",
                S.sleeve(quads[0], False),
                qty=2,
                moves=(HALF_TURN,),
                places=quads,
                bridges=1600.0,  # the wire channel's ceiling: spans the arm + 0.6 mm (14.6-24.6 mm), ~80 mm long
                overhang=40.0,
                notes="a channel for the motor wires runs inside; its ceiling is a 14.6-24.6 mm bridge",
            )
            for hand, quads in HANDS.items()
        ),
        *(
            Accessory(
                f"sleeve_bottom_{hand}",
                f"Arm sleeve, bottom, {hand.upper()}: {spots(quads)}",
                S.sleeve(quads[0], True),
                bed=(0, 0, 1),
                qty=2,
                moves=(HALF_TURN,),
                places=quads,
                bridges=1780.0,  # its face on the arm's underside: the same 14.6-24.6 mm span
                overhang=40.0,
            )
            for hand, quads in HANDS.items()
        ),
        Accessory(
            "pod_top",
            "Motor cup",
            S.pod_top(FIRST),
            qty=4,
            moves=ARM_TURNS,
            bridges=155.0,  # the 1.1 mm ring over the motor's pad and the wire channel's end
            overhang=20.0,
        ),
        Accessory(
            "pod_foot",
            "Motor foot",
            S.pod_foot(FIRST),
            qty=4,
            moves=ARM_TURNS,
            bridges=190.0,  # the ceilings of the four open recesses, 7.6 mm across
            overhang=20.0,
            material="PETG-CF or PA-CF",
            hardware="the motor's own 4x M3x10 button head with M3 washers clamp it; 2x M2x6 from the cup's lugs",
            notes="prints foot-down. It carries the motor screws' preload: do not print it in plain PETG or PLA",
        ),
        Accessory(
            "usb_plug",
            "USB window plug",
            S.usb_plug(1),
            bed=tuple(S.usb_plane(1).z_dir),
            qty=2,
            moves=(HALF_TURN,),
            material="TPU 95A",
            color="soft",
            bridges=12.0,  # the two beads behind the wall
            notes="one for each flank's window; pull it out for the USB plug",
        ),
    ]
