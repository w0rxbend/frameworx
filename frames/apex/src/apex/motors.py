"""The motors Apex takes, and how its arm holds them: one skid plate under the arm, a washer under each head.

Read on 2026-12-27, one row for each maker's drawing: name, class, bell, the DIAMETER of the screws' circle, the foot's
thickness, its reach from the axis, the recess in its middle, the bell's lower edge above the mount face and, where
drawn, the windings'. Circles and bells are printed on the drawings; reach, recess, heights and some of the feet were
measured on them, scaled by the bell, and are good to about 0.3 mm. No motor was measured by hand.
"""

from build123d import Pos, extrude

from apex import geometry as GEO
from apex import params as P
from apex.motorfit import EPS, M3, Motor, Mount, Row, common, cut, cyl, pad_rows, room_rows, thread_row

MOTORS = (
    Motor("Hobbywing XRotor 2207.5SL", "2207", 28.0, 16.0, 3.1, 10.3, 11.0, 5.9, 5.0),
    Motor("T-Motor F60 Pro V 2207.5", "2207", 26.8, 16.0, 2.8, 10.8, 10.0, 6.4),
    Motor("iFlight XING-E Pro 2207", "2207", 28.5, 16.0, 2.5, 11.0, 9.8, 6.0),
    Motor("iFlight XING2 2207", "2207", 29.1, 16.0, 2.5, 11.0, 11.0, 5.8),
    Motor("iFlight XING-E Pro 2306", "2306", 29.5, 16.0, 2.6, 11.0, 9.8, 6.2),
)
U_EDGE = P.U_CLAMP + P.W_CLAMP / 2  # the press plate's edge, a step as high as the plate is thick
CLIMB = 8.0  # mm before that edge in which the leads come up from the arm
U_IN = 28.0  # behind the body's wall, short of the ESC's corner


def mount() -> Mount:
    return Mount(
        motors=MOTORS,
        kind=M3,
        centres=P.MOTORS,
        out={q: P.arm_dir(q) for q in P.QUADS},
        z_face=P.Z_PRESS,
        t_pad=P.T_ARM,
        hole_d=P.D_M3,
        bore_d=P.MOTOR_BORE,
        wall=2.0,
        z_seat=P.Z_ARM - P.SKID_PLATE,
        washer=P.M3_WASHER,
        head=P.M3_HEAD,
        screw=P.MOTOR_SCREW,
        driver_d=3.0,
        leads_to=P.U_MOTOR - U_EDGE,  # on the arm, in its cover, to the press plate's edge; lane() goes on from there
    )


def pads() -> dict:
    return {q: GEO.parts()[f"arm_{q}"] for q in P.QUADS}


def skids() -> dict:
    from apex import accessories as ACC

    acc = next(a for a in ACC.assembly() if a.name == "motor_skid")
    return dict(zip(P.QUADS, (acc.part, *acc.instances), strict=True))


def world() -> dict:
    """Everything fitted, by name: the frame's parts and every printed part in its place."""
    from apex import accessories as ACC

    out = dict(GEO.parts())
    for a in ACC.assembly():
        for i, p in enumerate((a.part, *a.instances)):
            out[f"{a.name} {i}"] = p
    return out


def lane(quad: str):
    """The rest of the leads' way: up the press plate's edge under the cover's roof, over the arm bolt's nut and through
    the port into the body. As wide as their sleeve, with room for its full height wherever it has to climb."""
    width, top, _r = M3.sleeve

    def block(u0, u1, z0, z1):
        ends = ((u0, -width / 2), (u1, -width / 2), (u1, width / 2), (u0, width / 2))
        return Pos(0, 0, z0) * extrude(GEO.poly([P.on_arm(quad, u, v) for u, v in ends]), amount=z1 - z0)

    d, h = P.BOLT_END
    step = block(U_EDGE, U_EDGE + CLIMB, P.Z_PRESS + 0.01, P.Z_BAY + top)
    over = block(U_IN, U_EDGE, P.Z_BAY + 0.01, P.Z_BAY + h + top)
    return step + cut(over, cyl(*P.on_arm(quad, P.U_BOLT), P.Z_BAY - 1, P.Z_BAY + h, d))


def lane_row(things: dict) -> Row:
    hits: dict[str, float] = {}
    for q in P.QUADS:
        way = lane(q)
        for n, part in things.items():
            if (v := common(part, way)) > EPS:
                hits[n] = round(max(v, hits.get(n, 0.0)), 2)
    text = f"{M3.sleeve[0]:g} x {M3.sleeve[1]:g} mm, up the plate's {P.T_PRESS:g} mm step at u {U_EDGE:g} and over"
    text += f" the arm bolt's {P.BOLT_END[1]:g} mm nut, to u {U_IN:g} in the body"
    title = "the leads go on over the press plate, through the port into the body"
    return (title, not hits, f"cuts into {hits} mm3" if hits else text)


def gear() -> dict:
    """What is bought and stands near the leads. The motors and props have rows of their own."""
    from apex import gear as G

    return {n: p for n, (p, _c, _o) in G.build().items() if not n.startswith(("motor_", "prop_"))}


def motor_checks() -> list[Row]:
    mt, fitted = mount(), world()
    return [
        *pad_rows(mt, pads(), skids()),
        thread_row(mt),
        *room_rows(mt, fitted),
        lane_row({**fitted, **gear()}),
    ]
