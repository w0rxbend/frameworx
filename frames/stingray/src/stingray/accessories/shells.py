"""The skin: two body shells, eight arm sleeves, four motor cups, four feet with legs, four TPU boots.

PETG or ASA in one colour; the motor cups in the accent colour, the boots in teal TPU."""

from stingray import params as P
from stingray import shell as S
from stingray.accessories.base import ARM_TURNS, HALF_TURN, Accessory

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
            notes="prints standing on its rim; the bridges are the ceiling's flat terraces; camera window, vent holes",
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
            notes="prints sole down: a flat sole, a 45 degree chamfer, a straight skirt",
        ),
        *(
            Accessory(
                f"sleeve_top_{hand}",
                f"Arm sleeve, top, {hand.upper()}: {spots(quads)}",
                S.sleeve(quads[0], False),
                qty=2,
                moves=(HALF_TURN,),
                places=quads,
                bridges=1100.0,
                overhang=40.0,
                notes="a sharp crest; inside, a channel for the motor wires under a flat, bridged ceiling",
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
                bridges=1800.0,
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
            moves=ARM_TURNS,
            bridges=75.0,  # the ledge under the bottom sleeve's end, a 17 mm span between its two ribs
            overhang=20.0,
            material="PETG-CF or PA-CF",
            hardware="the motor's own 4x M3x10 button head with M3 washers clamp it; 2x M2x6 from the cup's lugs",
            notes="prints on its clamped face, leg up. It carries the motor screws' preload: do not print it in plain "
            "PETG or PLA",
        ),
        Accessory(
            "leg_boot",
            "Leg boot",
            S.leg_boot(FIRST),
            qty=4,
            moves=ARM_TURNS,
            material="TPU 95A",
            color="accent",
            overhang=8.0,  # the roof of the groove for the spigot's bead: a 0.45 mm step
            notes="prints sole down; push it onto the leg's spigot until it snaps over the bead",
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
