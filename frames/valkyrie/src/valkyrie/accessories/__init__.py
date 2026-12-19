"""Printed case and internal accessory registry for Valkyrie 7"."""

from functools import lru_cache

from build123d import Cylinder, Kind, Pos, offset

from valkyrie import gear as G
from valkyrie import geometry as GEO
from valkyrie import params as P
from valkyrie import shell as S
from valkyrie.accessories.base import Accessory, box, check, cyl, disc, prism  # noqa: F401
from valkyrie.checks import overlap

FIRST = P.QUADS[0]
REST = P.QUADS[1:]


def _camera_cradle() -> list[Accessory]:
    in_w = G.CAMERA[0] / 2 + 0.35
    t = 2.2
    z0 = P.T_PLATE
    part = box(-(in_w + t), 46.0, z0, in_w + t, 54.0, z0 + 2.2)
    top = G.CAM_PIVOT[2] + 3.2
    for sx in (1, -1):
        lo, hi = sorted((sx * in_w, sx * (in_w + t)))
        part = part + box(lo, 48.0, z0, hi, 58.0, top)
    part = part - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(P.D_M2 / 2, 2 * (in_w + t + 2), rotation=(0, 90, 0))
    for xy in P.CRADLE_HOLES:
        part = part - cyl(*xy, z0 - 1, z0 + 4, 1.8)
    shim_t = (G.CAMERA[0] - 19.0) / 2
    shim = box(in_w - shim_t, 49.0, z0 + 3.0, in_w, 57.0, top)
    shim = shim - Pos(0, G.CAM_PIVOT[1], G.CAM_PIVOT[2]) * Cylinder(P.D_M2 / 2 + 0.2, 40, rotation=(0, 90, 0))
    return [
        Accessory(
            "camera_cradle",
            "Camera cradle",
            part,
            holds=("camera",),
            bridges=15.0,
            overhang=15.0,
            color="soft",
            hardware="2x M2 from below through the plate (1.8 mm pilot holes); 2x M2 camera side screws",
            notes="takes a 22 mm camera, or a 19 mm one with the two TPU shims; tilt 20-45 deg",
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
            notes="only for a 19 mm camera, one each side; not in the assembly",
        ),
    ]


def _vtx_tray() -> Accessory:
    vx, vy, _vh = G.VTX
    wall, base, h = 1.6, 1.5, 6.0
    x0, x1 = -vx / 2 - 0.3 - wall, vx / 2 + 0.3 + wall
    y0, y1 = P.VTX_Y - vy / 2 - 0.3 - wall, P.VTX_Y + vy / 2 + 0.3 + wall
    z0 = P.T_PLATE
    out = box(x0, y0, z0, x1, y1, z0 + base + h) - box(
        x0 + wall, y0 + wall, z0 + base, x1 - wall, y1 - wall, z0 + base + h + 1
    )
    for xy in P.VTX_TRAY_HOLES:
        out = out + cyl(*xy, z0, z0 + base, 5.4) - cyl(*xy, z0 - 1, z0 + base + 1, 1.8)
    out = out - box(-6.0, P.VTX_Y - 12.0, z0 - 1, 6.0, P.VTX_Y + 12.0, z0 + base + 1)
    out = out - box(-6.0, y0 - 1, z0 + base, 6.0, y0 + wall + 1, z0 + base + h + 1)
    out = out - S.carbon_room()
    return Accessory(
        "vtx_tray",
        "VTX tray",
        out,
        holds=("vtx",),
        color="soft",
        bridges=25.0,
        overhang=15.0,
        hardware="4x M2 from below through the plate (1.8 mm pilot holes)",
        notes="sized for a Rush Tank Max Solo class VTX (25 x 41 x 12 envelope): test-fit yours first",
    )


def _cap_cradle() -> Accessory:
    d, _length, y = G.CAP
    z0, zc = P.Z_FLOOR, G.CAP_Z + d / 2
    part = box(-8.0, y - 7.8, z0, 8.0, y + 7.8, zc - 1.6)
    part = part - Pos(0, y, zc) * Cylinder(d / 2 + 0.2, 20.0, rotation=(0, 90, 0))
    part = part - box(-1.8, y - 9.0, z0 + 1.0, 1.8, y + 9.0, z0 + 2.5)
    for xy in P.CAP_HOLES:
        part = part - cyl(*xy, z0 - 1, z0 + 3.0, 1.8)
    return Accessory(
        "cap_cradle",
        "Capacitor cradle",
        part,
        holds=("capacitor",),
        color="soft",
        bridges=60.0,
        overhang=60.0,
        hardware="4x M2 from below through the plate (1.8 mm pilot holes); one zip tie through the tunnel",
        notes="for a capacitor up to 13 mm across and 27 mm long, lying across the frame",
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
    for xy in P.STANDOFFS:
        grip = grip - prism(disc(xy, 6.4), P.Z_TOP - 1, P.Z_TOP + 1.6)
    return Accessory(
        "battery_pad",
        "Battery pad",
        grip,
        bed=(0, 0, 1),
        material="TPU 95A",
        color="soft",
        notes="grip mat on the deck, cut clear of the strap slots and the standoff screw heads",
    )


@lru_cache(maxsize=1)
def build_all() -> tuple[Accessory, ...]:
    out = [
        Accessory(
            "fuselage_top",
            "Top fuselage shell",
            S.fuselage_top(),
            color="shell",
            bridges=2800.0,
            overhang=520.0,
            thin_share=0.09,
            notes="prints standing on its rim (the plate's mid-plane); the deck comes up through its roof",
        ),
        Accessory(
            "belly_tub",
            "Belly tub",
            S.belly_tub(),
            bed=(0, 0, -1),
            color="dark",
            bridges=1500.0,
            overhang=180.0,
            thin_share=0.09,
            notes="prints sole-down; its floor is open under the stack and the VTX",
        ),
        Accessory(
            "tail_unit",
            "Antenna tail unit",
            S.tail_unit(),
            color="shell",
            holds=("lollipop",),
            bridges=350.0,
            overhang=520.0,
            thin_share=0.08,
            hardware="the SMA bulkhead of the video antenna through its raked 6.6 mm bore",
        ),
        *(
            Accessory(
                f"arm_fairing_{end}",
                f"Arm fairing, {end}",
                S.arm_fairing(f"{end}_right"),
                qty=2,
                instances=(S.arm_fairing(f"{end}_left"),),
                color="shell",
                bridges=2200.0,
                overhang=140.0,
                thin_share=0.08,
                notes=(
                    "drops over the arm from above; the motor wires run in the channel over the carbon. The deadcat's"
                    f" front arms reach {P.arm_len('front_right'):.1f} mm, the rear ones"
                    f" {P.arm_len('rear_right'):.1f} mm: print two front and two rear fairings"
                ),
            )
            for end in ("front", "rear")
        ),
        Accessory(
            "motor_pod",
            "Motor bumper collar",
            S.motor_pod(FIRST),
            qty=4,
            instances=tuple(S.motor_pod(q) for q in REST),
            material="TPU 95A",
            color="accent",
            bridges=260.0,
            overhang=60.0,
            thin_share=0.06,
            notes="TPU bumper round the edge of the motor pad",
        ),
        Accessory(
            "landing_leg",
            "Landing leg",
            S.landing_leg(FIRST),
            bed=(0, 0, -1),
            qty=4,
            instances=tuple(S.landing_leg(q) for q in REST),
            material="TPU 95A",
            color="soft",
            bridges=180.0,
            overhang=240.0,
            thin_share=0.06,
            notes="its top carries a pocket for each of the motor's four M3 screw heads (16 x 16 or 19 x 19)",
        ),
        Accessory(
            "side_accent",
            "Side accent strake",
            S.side_accent(True),
            qty=2,
            instances=(S.side_accent(False),),
            color="accent",
            bridges=80.0,
            overhang=80.0,
            notes="the file is the right-hand strake: mirror it in the slicer for the left one",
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


def clashes() -> list:
    placed = []
    for a in assembly():
        placed += [(a.name if i == 0 else f"{a.name}#{i + 1}", p) for i, p in enumerate((a.part, *a.instances))]
    return [
        [na, nb, round(v, 2)]
        for i, (na, pa) in enumerate(placed)
        for nb, pb in placed[i + 1 :]
        if (v := overlap(pa, pb)) > 1e-3
    ]
