"""Side protection of the nose, two lengths of the same idea:

  camera_guard   a solid cheek beside the camera, with raised tiger stripes
  nose_panel     the same cheek carried back along the VTX bay, with slanted vents over the VTX

Both snap round the camera mount's sleeve on the front standoff and hang from the top plate: a tab
goes under the plate at its Ø5.3 hole (the nose panel uses the hole behind it too), on the bolts that
hold the action-camera mount. They end behind the plane of the lens over the whole tilt range, so they
cannot show in the picture; the last few millimetres of the lens therefore stay ahead of them.
"""

from math import cos, radians, sin

from stinger.accessories.kit import (
    D_M3_FREE,
    FIT,
    SEAT,
    SLEEVE_OD,
    Accessory,
    Row,
    box,
    c_ring,
    cylinder,
    disc,
    hull,
    mirror_x,
    poly,
    prism,
    prism_x,
)
from stinger.joints import Bush, Joint, seats

from tigerbeetle import equipment as E
from tigerbeetle import frame as F
from tigerbeetle import model as M
from tigerbeetle.accessories.gopro_mount import BASE_T, HEAD_RECESS
from tigerbeetle.measure import overlap

SKIN = 2.0
Z0, Z1 = M.Z_CAMERA + M.T_PLATE + SEAT, M.Z_TOP - SEAT
TAB_T, TAB_R = 2.6, 5.0
RING_BORE, RING_MOUTH = SLEEVE_OD + FIT, 7.4
WEB_TOP = 15.6  # below this the camera mount's web is in the way of the ring's lips
X_WALL = 21.0  # inner face of the wall along the bay: outboard of the VTX, inboard of the bolts
Y_FRONT = 123.0
REAR = {"camera_guard": 84.0, "nose_panel": 44.0}
RIB, RIB_PITCH = 1.6, 16.0
VENT_W, VENT_RUN, VENT_PITCH = 3.4, 6.0, 8.0
NUT_R = 3.5  # the washer under the nut, 7 mm; the nut itself is 6.4 mm across its corners


def bolts() -> list[tuple[float, float]]:
    """The top plate's accessory holes on the right, front to rear: (27.3, 91.1) and (31.3, 63.3)."""
    holes = [h for h in M.plates()["top_plate"].holes if h.x > 20.0 and h.y > 50.0 and h.d > 4.0]
    return [(h.x, h.y) for h in sorted(holes, key=lambda h: -h.y)]


def _front_edge():
    """What is taken off ahead of the standoff, in (y, z): both corners, at a slope that prints."""
    y = Y_FRONT
    return (
        poly([(y - 6.0, Z1 + 0.01), (y + 5, Z1 + 0.01), (y + 5, Z1 - 7.0), (y, Z1 - 7.0)]),
        poly([(y - 8.0, Z0 - 0.01), (y, Z0 + 6.0), (y + 5, Z0 + 6.0), (y + 5, Z0 - 0.01)]),
    )


def _slanted(y: float, w: float, run: float, z0: float, z1: float):
    return poly([(y - w / 2, z0), (y + w / 2, z0), (y + w / 2 - run, z1), (y - w / 2 - run, z1)], 0.8)


def used_bolts(kind: str) -> list[tuple[float, float]]:
    return bolts() if kind == "nose_panel" else bolts()[:1]


def nose_joints(name: str, kind: str) -> tuple[Joint, ...]:
    """The action-camera mount's bolts on this side, longer for the tab under the plate. The nut's washer is the
    small one, 7 mm: the tab's own hole is 3.4 mm, so it needs no wide washer, and the wall leaves no room for one."""
    side = 1.0 if name.endswith("_right") else -1.0
    top = M.Z_TOP + M.T_PLATE + BASE_T - HEAD_RECESS
    under = top - (Z1 - TAB_T)
    washer = Bush(f"{name}_washer", under, under + 0.5, 2 * NUT_R, 3.2, "steel washer, 7 mm x 0.5 (DIN 125 M3)")
    return (
        Joint(
            name,
            seats([(side * x, y) for x, y in used_bolts(kind)], top),
            under + 0.5,
            "nut",
            axis=(0.0, 0.0, -1.0),
            first=("gopro_mount",),
            last=(name, washer.name),
            bushes=(washer,),
            where="action-camera mount, top plate and the tab of the nose's side panel",
            note="in place of the action-camera mount's own on that side",
        ),
    )


def mount_nose(part, kind: str):
    """Any right-hand cheek (its wall over X_WALL..X_WALL + SKIN and Z0..Z1 at the bolts) -> one that fits:
    room for the camera mount's sleeve and web, the snap ring round the sleeve, the tabs under the top plate."""
    s = F.standoffs()["standoff_front_right"]
    c = (s[0], s[1])
    part -= cylinder(*c, Z0 - 1, Z1 + 1, RING_BORE)
    part += prism(c_ring(c, 180.0, wall=SKIN, bore=RING_BORE, mouth=RING_MOUTH), Z0, Z1)
    part -= box(0, c[1] - 9, Z0 - 1, c[0], c[1] + 9, WEB_TOP)
    for x, y in used_bolts(kind):
        inboard = X_WALL + SKIN / 2
        part -= cylinder(x, y, Z0 - 1, Z1 + 1, 2 * NUT_R + 0.6)  # a straight way in for the nut and its driver
        part += prism(hull([((x, y), TAB_R), ((inboard, y + 4.0), 1.0), ((inboard, y - 4.0), 1.0)]), Z1 - TAB_T, Z1)
        part -= cylinder(x, y, Z1 - TAB_T - 1, Z1 + 1, D_M3_FREE)
    return part.clean()


def nose_checks(part, kind: str) -> list[Row]:
    """What every side protector of the nose has to prove, whatever it looks like."""
    ahead = ahead_of_lens(part)
    body = E.cam_pivot()[1] + E.CAM_MICRO.body_front
    reach = part.bounding_box().max.Y
    nut = sum(overlap(part, cylinder(x, y, Z0 - 1, Z1 - TAB_T - 0.01, 2 * NUT_R)) for x, y in used_bolts(kind))
    return [
        ("never in the camera's picture", ahead < 0, f"ends {-ahead:.1f} mm behind the plane of the lens"),
        ("covers the camera body", reach > body, f"to Y {reach:.1f}, camera body to Y {body:.1f}"),
        ("a straight way in for the nuts", nut < 1e-3, f"{nut:.3f} mm3 in the way"),
    ]


def _right(kind: str):
    s = F.standoffs()["standoff_front_right"]
    c = (s[0], s[1])
    r_in, y0 = RING_BORE / 2, REAR[kind]
    x_front = c[0] + r_in  # the cheek ahead of the standoff, in line with the ring's outside
    plan = poly([(X_WALL, y0), (X_WALL + SKIN, y0), (X_WALL + SKIN, c[1]), (X_WALL, c[1])])
    plan += poly([(x_front, c[1]), (x_front + SKIN, c[1]), (x_front + SKIN, Y_FRONT), (x_front, Y_FRONT)])
    plan += disc(c, RING_BORE + 2 * SKIN) & poly([(c[0], 0), (90, 0), (90, 200), (c[0], 200)])
    part = prism(plan, Z0, Z1)
    vents = 0
    if kind == "nose_panel":
        y_ribs = [y0 + 0.8 + k * RIB_PITCH for k in range(4)]
        for y in y_ribs:
            part += box(X_WALL + SKIN - 0.01, y - 0.8, Z0, X_WALL + SKIN + RIB, y + 0.8, Z1)
        for a, b in zip(y_ribs, y_ribs[1:], strict=False):
            mid = (a + b) / 2 + VENT_RUN / 2
            for y in (mid - VENT_PITCH / 2 + 1.0, mid + VENT_PITCH / 2 - 1.0):
                part -= prism_x(_slanted(y, VENT_W, VENT_RUN, Z0 + 4.0, Z1 - 5.0), X_WALL - 1, X_WALL + SKIN + 0.01)
                vents += 1
    else:
        for y in (92.0, 99.0):
            part += prism_x(_slanted(y, 2.6, 5.0, Z0 + 2.0, Z1 - 4.5), X_WALL + SKIN - 0.01, X_WALL + SKIN + 0.8)
        y = 119.5
        part += prism_x(_slanted(y, 2.6, 3.0, Z0 + 6.0, Z1 - 7.0), x_front + SKIN - 0.01, x_front + SKIN + 0.8)
    for cut in _front_edge():
        part -= prism_x(cut, x_front - 1, x_front + SKIN + 2)
    return mount_nose(part, kind), used_bolts(kind), vents


def ahead_of_lens(part) -> float:
    """How far any corner of the part reaches past the plane of the lens' front, over the tilt range (mm)."""
    cam, (_x, py, pz) = E.CAM_MICRO, E.cam_pivot()
    reach = cam.body_front + cam.lens_len
    lo, hi = E.CAM_TILT_RANGE
    worst = -1e9
    for tilt in (lo + k * (hi - lo) / 12 for k in range(13)):
        a = radians(tilt)
        worst = max(worst, max((v.Y - py) * cos(a) + (v.Z - pz) * sin(a) - reach for v in part.vertices()))
    return worst


def build() -> list[Accessory]:
    out = []
    for kind, title, color in (
        ("camera_guard", "Camera side guard", "accent"),
        ("nose_panel", "Nose side panel (VTX bay and camera)", "tpu"),
    ):
        right, used, vents = _right(kind)
        own = nose_checks(right, kind)
        if vents:
            own.append(("vents over the VTX", vents >= 4, f"{vents} slanted vents"))
        for side, part in (("right", right), ("left", mirror_x(right))):
            out.append(
                Accessory(
                    f"{kind}_{side}",
                    f"{title}, {side}",
                    part,
                    bed=(0, 0, 1),
                    in_assembly=False,
                    checks=list(own),
                    ceilings=vents * 8.0 + 10.0,
                    overhang=vents * 12.0 + 20.0,
                    color=color,
                    joints=nose_joints(f"{kind}_{side}", kind),
                    notes="Snap it round the camera mount's sleeve from outside, then bolt the tab"
                    + ("s" if len(used) > 1 else "")
                    + " up under the top plate. Fits only with the printed camera mount in place.",
                )
            )
    return out
