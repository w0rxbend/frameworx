"""The skin: the body's two shells and the light bar's pipe, and the cover and the boot that each arm wears. PETG or
ASA: the body in graphite, the covers in orange, the pipe clear. The boots, with the landing legs under them, in TPU."""

from .. import covers as K
from .. import shell as S
from .base import ARM_TURNS, HALF_TURN, Accessory


def build() -> list[Accessory]:
    return [
        Accessory(
            "shell_top",
            "Top shell",
            S.shell_top(),
            bridges=2000.0,
            overhang=240.0,
            thin_share=0.03,
            notes="prints standing on its rim; bridges are the flat ceiling terraces and the ceilings over the leads; "
            "the four arms' roots are part of it",
        ),
        Accessory(
            "hull",
            "Hull",
            K.hull(),
            bridges=95.0,  # the ceilings of the four screw-head recesses, 6.2 mm across
            overhang=20.0,
            thin_share=0.03,
            hardware="4x M3x12 button head from below, through the upper skin, into nyloc nuts held by the camera "
            "cradle and the VTX tray",
            notes="prints sole-down: a flat sole open along the carbon X, a 45 degree chamfer, a straight skirt",
        ),
        Accessory(
            "cover",
            "Arm cover",
            K.cover(),
            qty=4,
            moves=ARM_TURNS,
            color="accent",
            bridges=1600.0,  # the ceiling over the motor's leads: 15 to 21 mm wide between flanks at 45 degrees
            overhang=40.0,
            notes="prints standing on its rim. One file for all four arms. Boot on and prop off first, then press it "
            "down over both skins until its four hooks click; it comes off straight up, pulled by the cup",
        ),
        Accessory(
            "boot",
            "Motor boot and landing leg",
            K.boot(),
            qty=4,
            moves=ARM_TURNS,
            material="TPU 95A",
            color="soft",
            bridges=120.0,  # the underside of the rim that snaps over the lower skin: a step of 1.1 mm
            overhang=5.0,
            notes="prints as it stands, on the leg's foot; the cone opens at 45 degrees. "
            "Goes on before the cover: push it up from below until its rim snaps over the "
            "carbon's edge all round; the motor's screws stay in reach through its wells",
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
        Accessory(
            "light_pipe",
            "Light bar light pipe",
            K.light_pipe(),
            bed=(0, -1, 0),
            material="PETG, clear",
            color="clear",
            notes="prints on its flat back; push it into the hull's nose from inside, "
            "glue it to the wall; a short LED strip on tape sits on its back",
        ),
    ]
