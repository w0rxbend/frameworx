"""XT60 socket at the tail, tilted up and back, so the battery lead plugs in with one hand.

`socket()` is the socket itself: a block behind the top plate with a pocket for the connector, leaning
back 30 deg, and an opening under it for the two wires. The tail parts that carry it share it: the GPS
tray (fitted by default) and this holder without a GPS. The wires drop through the top plate's tail
notch and run forward along the bay floor to the ESC; the connector stands on the pocket's floor, so a
pull on the wires from below does not reach the solder joints. A zip tie in the groove round the socket
squeezes the TPU onto the connector's body, which is what unplugging pulls on.
"""

from math import cos, radians, tan

from build123d import Pos, Rectangle, loft

from stinger import checks as C
from stinger import equipment as E
from stinger import frame as F
from stinger.accessories.kit import FIT, Accessory, P, box, cylinder, hull, poly, prism, prism_x
from stinger.joints import DOWN, Joint, seats

FITTED = False  # a design with no GPS part sets this
GRIP_H = 11.0  # of the connector's 16 mm
WALL_T = 2.4
FLOOR_T = 1.6
EAR_T = 3.0
EAR_R = 5.0
SCREW_FREE = 3.4
HEAD_FREE = 7.2
WIRES = (E.CUPS[0] + 2 * FIT, E.CUPS[1] + 0.8)  # the solder cups go down through it with the wires on
TIE = (6.5, 3.0, 1.0)  # groove for a 2.5 mm zip tie: from the pocket's floor, width, depth
TIE_T = 1.2  # thickness of the tie's strap
Z0 = P.Z_ROOF


def socket(y_front: float):
    """(solid to add, solid to cut) for a tail part whose own body reaches back to `y_front` at the plate."""
    w, t = E.XT60[0] + 2 * FIT, E.XT60[1] + 2 * FIT
    x_out, half = w / 2 + WALL_T, t / 2 + WALL_T
    a = radians(E.XT60_TILT)
    y, z = E.xt60_seat()

    def at(v: float, s: float):
        """Side view: v across the connector (towards the nose), s along it -> (y, z)."""
        return y + v * cos(a) - s * cos(a) * tan(a), z + v * cos(a) * tan(a) + s * cos(a)

    rear, front = at(-half, -FLOOR_T), at(half, GRIP_H)
    foot = rear[0] + (rear[1] - Z0) * tan(a)
    side = poly([(foot, Z0), (y_front, Z0), (y_front, Z0 + EAR_T), front, at(-half, GRIP_H), rear])
    solid = prism_x(side, -x_out, x_out)
    cut = E.along_plug(box(-w / 2, -t / 2, 0.0, w / 2, t / 2, 40.0))
    cut += E.along_plug(box(-WIRES[0] / 2, -WIRES[1] / 2, -30.0, WIRES[0] / 2, WIRES[1] / 2, 0.01)) & box(
        -50, -400, Z0 - 1, 50, 0, 400
    )
    return solid, cut + tie_groove()


def _tie_ring(depth: float, out: float, lip: float = 0.0):
    """What lies between `depth` inside the socket's walls and `out` outside them, over the tie's width; with `lip`
    the inner face comes out again above it at 45 deg, so the groove prints without support."""
    x, half = E.XT60[0] / 2 + FIT + WALL_T, E.XT60[1] / 2 + FIT + WALL_T
    s0, s1 = TIE[0], TIE[0] + TIE[1]
    ring = box(-x - out, -half - out, s0, x + out, half + out, s1 + lip)
    ring -= box(-x + depth, -half, s0 - 1, x - depth, half - depth, s1)

    def section(s: float, d: float):
        return Pos(0, -d / 2, s) * Rectangle(2 * (x - d), 2 * half - d)

    ring -= loft([section(s1 - 0.01, depth), section(s1 + depth, 0.0)])
    return E.along_plug(ring)


def tie_groove():
    """The rear wall is left whole: the strap pulls straight across it."""
    x, half = E.XT60[0] / 2 + FIT + WALL_T, E.XT60[1] / 2 + FIT + WALL_T
    behind = E.along_plug(box(-x - 5, -half - 5, 0.0, x + 5, -half, GRIP_H + 1))
    return _tie_ring(TIE[2], 2.5, TIE[2]) - behind


def ears():
    return prism(hull([((-P.R[0], P.R[1]), EAR_R), ((P.R[0], P.R[1]), EAR_R)]), Z0, Z0 + EAR_T)


def drill(part):
    for x, y in P.pair(P.R):
        part -= cylinder(x, y, Z0 - 1, Z0 + EAR_T + 1, SCREW_FREE)
        part -= cylinder(x, y, Z0 + EAR_T, Z0 + EAR_T + 60, HEAD_FREE)  # the head, and the key above it
    return part


def tail_joint(name: str, thick: float = EAR_T) -> Joint:
    return Joint(
        name,
        seats(P.pair(P.R), Z0 + thick),
        thick + P.T_TOP,
        "standoff",
        into="standoff_rear",
        axis=DOWN,
        first=(name,),
        replaces=("top_rear",),
        where="tail part and top plate into the rear standoffs",
    )


def socket_checks(part) -> list:
    plug, lead = E.xt60(), E.power_lead()
    cuts = {n: round(v, 2) for n, p in F.parts().items() if (v := C.overlap(plug, p) + C.overlap(lead, p)) > C.EPS}
    seat = E.along_plug(box(-E.XT60[0] / 2, -E.XT60[1] / 2, -0.4, E.XT60[0] / 2, E.XT60[1] / 2, 0.0))
    share = C.overlap(part, seat) / seat.volume
    return [
        ("plug and lead pass the frame", not cuts, str(cuts or "clear")),
        ("the connector stands on the pocket's floor", share >= 0.4, f"{100 * share:.0f}% of its lower face"),
        tie_row(part),
    ]


def tie_row(part) -> tuple[str, bool, str]:
    """The strap has a free way round the socket, and lies round the connector's body, not below or above it."""
    strap = _tie_ring(TIE[2], TIE_T - TIE[2])
    solids = {"the part itself": part, **F.parts(), "battery": E.battery()}
    hits = {n: round(v, 2) for n, p in solids.items() if (v := C.overlap(p, strap)) > C.EPS}
    wall = WALL_T - TIE[2]
    return (
        "a zip tie goes round the socket and squeezes it onto the connector",
        not hits and wall >= 1.2 and TIE[0] + TIE[1] <= GRIP_H,
        f"blocked by {hits}" if hits else f"strap {TIE[1] - 0.5:g} x {TIE_T:g} mm, {wall:.1f} mm of TPU under it",
    )


SOCKET_NOTE = (
    "Solder the XT60, push it down into the pocket until it stands on the floor, put a drop of CA beside it and pull "
    "a 2.5 mm zip tie tight in the groove round the socket: unplugging pulls the connector upwards. "
)


TIE_ITEM = "2.5 mm zip tie round the socket"


def build() -> list[Accessory]:
    add, cut = socket(P.R[1])
    part = drill(ears() + add - cut)
    return [
        Accessory(
            "xt60_mount",
            "XT60 socket",
            part,
            holds=("xt60", "power_lead"),
            checks=socket_checks(part),
            in_assembly=FITTED,
            joints=(tail_joint("xt60_mount"),),
            hardware=TIE_ITEM,
            notes=SOCKET_NOTE
            + "For a quad without a GPS: it takes the place of the GPS part, which has the same socket.",
        )
    ]
