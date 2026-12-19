"""Printed shell and internal accessory registry for Hawk 7"."""

from functools import lru_cache

from build123d import Cylinder, Kind, Pos, offset

from hawk import gear as G
from hawk import geometry as GEO
from hawk import params as P
from hawk import shell as S
from hawk.accessories.base import N_CHECKS, Accessory, box, check, cyl, disc, prism  # noqa: F401
from hawk.checks import overlap
from hawk.hardware import SIZES

FIRST = P.QUADS[0]
REST = P.QUADS[1:]
M2 = SIZES["M2"]
CRADLE_T = 2.2  # the camera cradle's cheeks
CRADLE_BOSS = 5.0  # height of the bosses its two base screws thread into
PILOT = 4.0  # depth of an M2 pilot


def cradle_cheek() -> float:
    """Outer face of a cradle cheek: where the heads of the camera's two pivot screws sit."""
    return G.CAMERA[0] / 2 + 0.35 + CRADLE_T


def _camera_cradle() -> list[Accessory]:
    in_w = G.CAMERA[0] / 2 + 0.35
    t = CRADLE_T
    z0 = P.Z_ARM
    part = box(-(in_w + t), 46.0, z0, in_w + t, 54.0, z0 + 2.2)
    top = G.CAM_PIVOT[2] + 3.2
    for sx in (1, -1):
        lo, hi = sorted((sx * in_w, sx * (in_w + t)))
        part = part + box(lo, 48.0, z0, hi, 58.0, top)
    for xy in P.CRADLE_HOLES:
        part = part + cyl(*xy, z0, z0 + CRADLE_BOSS, 6.0)
    part = part - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(
        M2.clear / 2, 2 * (in_w + t + 2), rotation=(0, 90, 0)
    )
    for xy in P.CRADLE_HOLES:
        part = part - cyl(*xy, z0 - 1, z0 + PILOT, M2.pilot[0])
    shim_t = (G.CAMERA[0] - 19.0) / 2
    shim = box(in_w - shim_t, 49.0, z0 + 3.0, in_w, 57.0, top)
    shim = shim - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(M2.clear / 2 + 0.15, 40, rotation=(0, 90, 0))
    return [
        Accessory(
            "camera_cradle",
            "Camera cradle",
            part,
            holds=("camera",),
            bridges=15.0,
            overhang=15.0,
            color="soft",
            hardware="2x M2 x 6 from below through the bottom plate into its bosses; 2x M2 x 6 through the cheeks "
            "into the camera's pivot threads",
            notes="screw it down before the top shell goes on. The camera goes in last, through the nose window; its "
            "pivot screws go in through the ports in the hull's flanks, so the tilt can be set with the shell on",
        ),
        Accessory(
            "camera_shim",
            "Shim for a 19 mm camera",
            shim,
            bed=(1, 0, 0),
            qty=2,
            material="TPU 95A",
            color="soft",
            in_assembly=False,
            holds=("camera",),
            hardware="the camera's pivot screw passes through it",
            notes="only for a 19 mm camera: one each side, inside the cradle's cheeks",
        ),
    ]


def _vtx_tray() -> Accessory:
    vx, vy, _vh = G.VTX
    wall, base, h = 1.6, G.VTX_TRAY_BASE, 6.0
    x0, x1 = -vx / 2 - 0.3 - wall, vx / 2 + 0.3 + wall
    y0, y1 = P.VTX_Y - vy / 2 - 0.3 - wall, P.VTX_Y + vy / 2 + 0.3 + wall
    z0 = P.Z_ARM
    out = box(x0, y0, z0, x1, y1, z0 + base + h) - box(
        x0 + wall, y0 + wall, z0 + base, x1 - wall, y1 - wall, z0 + base + h + 1
    )
    for xy in P.VTX_TRAY_HOLES:  # pilots right through the floor: the screws stop 0.1 mm short of the VTX
        out = out - cyl(*xy, z0 - 1, z0 + base + 1, M2.pilot[0])
    out = out - box(-5.0, P.VTX_Y - 12.0, z0 - 1, 5.0, P.VTX_Y + 12.0, z0 + base + 1)
    out = out - box(-6.0, y0 - 1, z0 + base, 6.0, y0 + wall + 1, z0 + base + h + 1)
    out = out - S.carbon_room()
    return Accessory(
        "vtx_tray",
        "VTX tray",
        out,
        holds=("vtx",),
        before=("top_deck",),
        color="soft",
        bridges=25.0,
        overhang=15.0,
        hardware="4x M2 x 6 from below through the bottom plate, self-tapping into its 3.6 mm floor",
        notes="sized for a 25 x 41 x 12 mm VTX envelope (Rush Tank Max Solo class): test-fit yours",
    )


def _cap_cradle() -> Accessory:
    d, _length, y = G.CAP
    z0, zc = P.Z_FLOOR, G.CAP_Z + d / 2
    part = box(-9.0, y - 7.8, z0, 9.0, y + 7.8, zc - 1.6)
    part = part - Pos(0, y, zc) * Cylinder(d / 2 + 0.2, 20.0, rotation=(0, 90, 0))
    part = part - box(-1.8, y - 9.0, z0 + 1.0, 1.8, y + 9.0, z0 + 2.5)
    for xy in P.CAP_HOLES:
        part = part - cyl(*xy, z0 - 1, z0 + 4.0, M2.pilot[0])
    return Accessory(
        "cap_cradle",
        "Capacitor cradle",
        part,
        holds=("capacitor",),
        before=("top_deck", "esc", "fc", "rx"),
        color="soft",
        bridges=60.0,
        overhang=60.0,
        hardware="4x M2 x 16 from below through the bottom plate, the front arm roots and the clamp plate; one zip "
        "tie through the tunnel under the capacitor",
    )


def _battery_pad() -> Accessory:
    bw, bl, _bh = G.BATTERY
    region = GEO.rect(-bw / 2 - 1, G.BATTERY_Y - bl / 2 + 2, bw / 2 + 1, G.BATTERY_Y + bl / 2 - 2) & offset(
        GEO.deck_outline(), -0.5, kind=Kind.ARC
    )
    length, w = P.STRAP
    for sx in (1, -1):
        region = region - GEO.rect(
            sx * P.STRAP_X - w / 2 - 0.8,
            P.STRAP_Y - length / 2 - 0.8,
            sx * P.STRAP_X + w / 2 + 0.8,
            P.STRAP_Y + length / 2 + 0.8,
        )
    grip = prism(region, P.Z_TOP, P.Z_TOP + G.PAD_T)
    for xy in P.STANDOFFS:  # right through: the deck screws stay reachable with the pad glued down
        grip = grip - prism(disc(xy, 6.6), P.Z_TOP - 1, P.Z_TOP + G.PAD_T + 1)
    return Accessory(
        "battery_pad",
        "Battery pad",
        grip,
        bed=(0, 0, 1),
        material="TPU 95A",
        color="soft",
        hardware="contact adhesive or 3M VHB to the top deck",
        notes="glue to the top deck; its holes leave the deck screws reachable, the strap slots stay open",
    )


@lru_cache(maxsize=1)
def build_all() -> tuple[Accessory, ...]:
    out = [
        Accessory(
            "fuselage_top",
            "Upper fuselage",
            S.fuselage_top(),
            color="shell",
            before=("camera",),
            bridges=2800.0,
            overhang=600.0,
            thin_share=0.09,
            hardware="6x M3 heat-set inserts in its lugs, pressed in from the split",
            notes="lowered over the finished frame; it sits on the four clamp-plate ears, and the six hull screws "
            "through the belly's lugs pull it down onto them. Fit the action-camera pad and teal flank strips "
            "from inside first",
        ),
        Accessory(
            "belly_tub",
            "Belly tub",
            S.belly_tub(),
            bed=(0, 0, -1),
            mount=(0, 0, 1),
            color="dark",
            bridges=1500.0,
            overhang=180.0,
            thin_share=0.09,
            hardware="6x M3 x 10 socket head up through its counterbored lugs into the top shell's inserts",
            notes="goes on from below, last; it bears on the underside of the bottom plate's ears. Every other "
            "screw under the bottom plate stays reachable through its window, except the four inner arm bolts",
        ),
        Accessory(
            "tail_unit",
            "Tail pod (GPS + SMA)",
            S.tail_unit(),
            color="shell",
            holds=("gps", "lollipop"),
            bridges=350.0,
            overhang=220.0,
            thin_share=0.08,
            hardware="2x M3 x 10 button head through its lugs and the deck into the rear standoffs",
            notes="sits on the deck behind the battery: M10 GPS in its top pocket, SMA at 35 deg; its two lugs "
            "take the rear deck screws",
        ),
        Accessory(
            "arm_fairing_front",
            "Front arm fairing",
            S.arm_fairing("front_right"),
            bed=(0, 0, 1),
            qty=2,
            instances=(S.arm_fairing("front_left"),),
            tags=("front_right", "front_left"),
            color="shell",
            bridges=40.0,
            overhang=60.0,
            thin_share=0.08,
            hardware="1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm",
            notes="printed roof down; sized for the deadcat front arms. Drops over the arm between the clamp ear "
            "and motor collar; the pin under the arm keeps it down and motor wires run in its tunnel",
        ),
        Accessory(
            "arm_fairing_rear",
            "Rear arm fairing",
            S.arm_fairing("rear_right"),
            bed=(0, 0, 1),
            qty=2,
            instances=(S.arm_fairing("rear_left"),),
            tags=("rear_right", "rear_left"),
            color="shell",
            bridges=40.0,
            overhang=60.0,
            thin_share=0.08,
            hardware="1x M3 heat-set insert in the boss; 1x M3 x 30 button head as a cross pin under the arm",
            notes="printed roof down; sized for the deadcat rear arms. Drops over the arm between the clamp ear "
            "and motor collar; the pin under the arm keeps it down and motor wires run in its tunnel",
        ),
        Accessory(
            "motor_pod",
            "Motor bumper collar",
            S.motor_pod(FIRST),
            qty=4,
            instances=tuple(S.motor_pod(q) for q in REST),
            tags=P.QUADS,
            material="TPU 95A",
            color="dark",
            bridges=260.0,
            overhang=60.0,
            thin_share=0.06,
            hardware="2x M3 x 14 button head with washers, down through its ears and the ski's into nyloc nuts",
            notes="goes over the motor pad from above; with the arched ski below it clamps the pad. Snug the "
            "bolts, do not crush the TPU",
        ),
        Accessory(
            "landing_leg",
            "Arched landing ski",
            S.landing_leg(FIRST),
            bed=(0, 0, 1),
            mount=(0, 0, 1),
            qty=4,
            instances=tuple(S.landing_leg(q) for q in REST),
            tags=P.QUADS,
            material="TPU 95A",
            color="soft",
            bridges=200.0,
            overhang=120.0,
            thin_share=0.06,
            hardware="2x M3 nyloc nuts in the hexagonal pockets under its ears",
            notes="printed flange down, aligned along the arm so all four share one print; holds the belly 16 mm "
            "off the ground. Four blind pockets in the flange clear the heads of the motor's M3 screws "
            "(16 x 16 and 19 x 19): the motor screws go in first, and the ski comes off to reach them",
        ),
        Accessory(
            "action_shoe",
            "Action-camera pad",
            S.action_shoe(),
            bed=(0, 0, -1),
            material="TPU 95A",
            color="dark",
            holds=("action_cam",),
            bridges=10.0,
            overhang=10.0,
            hardware="2x M2 x 6 pan head up through the hull's front roof into its pilots",
            notes="screwed on from inside the top shell, on the bench, before the shell goes on the frame; carries "
            "an action camera up to 38 x 26 x 30 mm ahead of the battery (strap the camera on)",
        ),
        Accessory(
            "side_accent",
            "Side accent strip",
            S.side_accent(True),
            bed=(-1, 0, 0),
            qty=2,
            instances=(S.side_accent(False),),
            tags=("right", "left"),
            color="accent",
            bridges=10.0,
            overhang=10.0,
            hardware="2x M2 x 6 pan head driven horizontally from inside the top shell into its pilots",
            notes="one each side in teal, screwed on from inside the top shell on the bench before the shell goes "
            "on the frame",
        ),
        *_camera_cradle(),
        _vtx_tray(),
        _cap_cradle(),
        _battery_pad(),
    ]
    for acc in out:
        acc.part.label = acc.name
    return tuple(out)


def assembly() -> list[Accessory]:
    return [a for a in build_all() if a.in_assembly]


def placed(everything: bool = False) -> dict:
    """Every printed piece in its place, by name (see Accessory.placed)."""
    out = {}
    for a in build_all() if everything else assembly():
        out.update(a.placed())
    return out


def clashes() -> list:
    pieces = list(placed().items())
    return [
        [na, nb, round(v, 2)]
        for i, (na, pa) in enumerate(pieces)
        for nb, pb in pieces[i + 1 :]
        if (v := overlap(pa, pb)) > 1e-3
    ]
