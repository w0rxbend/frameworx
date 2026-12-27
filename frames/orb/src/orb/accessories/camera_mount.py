"""Camera mount for a low bay: the engine's two sleeves and two cheeks, cut to the 25 mm between deck and top plate.

A camera that is tilted up needs more height than this bay has. It gets it at both ends: its tail dips into a window in
the deck, and its nose rises between the prongs of the top plate's fork. So the mount has no floor under the
camera, only a bar behind it, and its sleeves run up to the top plate.
"""

from stinger import checks as C
from stinger import equipment as E
from stinger import frame as F
from stinger.accessories.camera_mount import CHEEK_T, camera_joints
from stinger.accessories.kit import (
    D_M2_FREE,
    FIT,
    SEAT,
    SLEEVE_BORE,
    SLEEVE_OD,
    Accessory,
    P,
    box,
    cylinder,
    disc,
    mirror_x,
    poly,
    prism_x,
)

Z0, Z1 = P.Z_DECK, P.Z_TOP - SEAT
BAR = (4.6, 2.4)  # length and height of the bar that joins the two sides
WEB = 3.0  # thickness of the web between a cheek and its sleeve
Y_REAR, Y_FRONT = P.F[1] - SLEEVE_OD / 2, E.CAM_PIVOT[1] + 6.0


def _mount(cam: E.Camera):
    _px, py, pz = E.CAM_PIVOT
    x_in = cam.width / 2 + FIT
    x_out = x_in + CHEEK_T
    cheek = [
        (Y_REAR, Z0),
        (py + 0.5, Z0),
        (Y_FRONT, pz - 5.0),
        (Y_FRONT, pz + 3.5),
        (py + 1.5, pz + 6.0),
        (Y_REAR, pz + 6.0),
    ]
    right = prism_x(poly(cheek, 2.0), x_in, x_out) + cylinder(*P.F, Z0, Z1, SLEEVE_OD)
    right += box(x_out - 0.5, P.F[1] - WEB / 2, Z0, P.F[0], P.F[1] + WEB / 2, pz + 6.0)
    right -= prism_x(disc((py, pz), D_M2_FREE), x_in - 1, x_out + 1)
    body = right + mirror_x(right) + box(-x_out, Y_REAR, Z0, x_out, Y_REAR + BAR[0], Z0 + BAR[1])
    for sx in (1, -1):
        body -= cylinder(sx * P.F[0], P.F[1], Z0 - 1, Z1 + 1, SLEEVE_BORE)
        body -= box(
            sx * x_in - (x_in if sx > 0 else 0.0),
            Y_REAR + BAR[0],
            Z0 - 1,
            sx * x_in + (0.0 if sx > 0 else x_in),
            Y_FRONT + 1,
            Z1 + 1,
        )
    return body, x_in, x_out


def _accessory(cam: E.Camera, tag: str, in_assembly: bool) -> Accessory:
    part, x_in, x_out = _mount(cam)
    _px, py, pz = E.CAM_PIVOT
    lo, hi = E.CAM_TILT_RANGE
    swept = C.overlap(part, E.camera_sweep(cam, grow=0.0))
    around = {**{n: p for n, p in F.parts().items() if n.startswith(("plate", "standoff"))}, "battery": E.battery()}
    around["vtx"] = E.build()["vtx"][0]
    cuts = {n: round(v, 2) for n, p in around.items() if (v := C.overlap(E.camera_sweep(cam), p)) > C.EPS}
    screw = C.overlap(part, prism_x(disc((py, pz), 1.8), -x_out - 1, x_out + 1))
    gap = P.F[0] - SLEEVE_BORE / 2 - x_in
    own = [
        (
            f"{cam.name} camera swings {lo:.0f}-{hi:.0f} deg without touching the mount",
            swept < C.EPS,
            f"{swept:.3f} mm3",
        ),
        (
            "and without touching the plates, the VTX or the pack",
            not cuts,
            str(cuts or "clear, with 0.3 mm all round"),
        ),
        (
            "side screw holes are on the tilt axis",
            screw < C.EPS,
            f"{screw:.3f} mm3 in a 1.8 mm pin through both cheeks",
        ),
        ("TPU left between the camera and each standoff", gap >= 1.5, f"{gap:.2f} mm"),
    ]
    name = f"camera_mount_{tag}"
    return Accessory(
        name,
        f"Camera mount, {cam.name}",
        part,
        holds=("camera",),
        wears={"camera": E.camera(cam)},
        camera=cam,
        in_assembly=in_assembly,
        joints=camera_joints(name, cam),
        checks=own,
        ceilings=6.0,
        overhang=8.0,
        notes=(
            "Slide the two sleeves over the front standoffs before the top plate goes on. Set the tilt, then "
            "tighten the camera's side screws. Tilt range 15-45 deg."
        ),
    )


def build() -> list[Accessory]:
    return [_accessory(E.CAM_MICRO, "19", True), _accessory(E.CAM_MINI, "22", False)]
