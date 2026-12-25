"""The bought parts in their places: boards, wires, plugs, camera, packs, motors and props, and the room that the
owner's hands need. Shared: relative imports, no frame's data. Places come from layout.py, the arms' directions and
the motors from params.py.

The sizes are envelopes, not drawings: check yours against them. Not modelled: the coax to the camera and the SMA,
and the thin leads of the GPS, the receiver and the capacitor."""

from dataclasses import dataclass
from functools import lru_cache

from build123d import Axis, Circle, Cylinder, Part, Plane, Pos, RectangleRounded, Rot, Sphere, extrude

from . import layout as L
from . import params as P
from .shapes import MIN_Z, box, cyl, poly, prism

ESC = (46.0, 44.5, 8.5)  # across, along, high
FC = (42.0, 40.0, 8.0)
VTX = (25.0, 41.0, 12.0)
GPS = (25.0, 25.0, 8.0)
CAP = (13.0, 27.0)  # the ESC's capacitor: diameter, length
CAMERA = (
    22.0,
    5.0,
    9.0,
    14.0,
    12.0,
)  # the body's side; its reach ahead of and behind the pivot; the lens' d and length
TILT = (20.0, 45.0)  # degrees the camera can be set to
LOLLIPOP = (30.0, 26.0, 12.0)  # the video antenna: stem, head's diameter, head's height
PROP_ROOM = (P.MOTOR_H + 0.5, P.MOTOR_H + 8.5)  # what a prop sweeps, above the arm it stands on


def along(p0, d, s0: float, s1: float, dia: float) -> Part:
    """A rod from s0 to s1 mm past p0 along the unit vector d."""
    o = tuple(p0[i] + s0 * d[i] for i in range(3))
    return extrude(Plane(origin=o, z_dir=d) * Circle(dia / 2), amount=s1 - s0)


# ---- the camera ----------------------------------------------------------------------------------------------------
def camera(tilt: float = 30.0, grow: float = 0.0) -> Part:
    w, ahead, behind, lens_d, lens_l = CAMERA
    h = w / 2 + grow
    body = box(-h, -behind - grow, -h, h, ahead + grow, h)
    lens = Pos(0, ahead, 0) * Cylinder(lens_d / 2 + grow, lens_l + grow, rotation=(-90, 0, 0), align=MIN_Z)
    return (body + lens).rotate(Axis.X, tilt).translate(L.CAM_PIVOT)


def camera_sweep(grow: float = 0.3) -> Part:
    """The camera at every tilt it can be set to, `grow` mm larger all round."""
    out = camera(TILT[0], grow)
    for a in range(int(TILT[0]) + 5, int(TILT[1]) + 1, 5):
        out += camera(a, grow)
    return out


# ---- the props -----------------------------------------------------------------------------------------------------
def keepout(xy) -> Part:
    """A prop's disc with its margin: nothing but the prop may be in it."""
    return cyl(*xy, L.Z_CLAMP + PROP_ROOM[0], L.Z_CLAMP + PROP_ROOM[1], 2 * P.PROP_KEEPOUT)


def prop_plane() -> float:
    return L.Z_CLAMP + sum(PROP_ROOM) / 2


@lru_cache(maxsize=1)
def props() -> dict[str, Part]:
    """The discs that the blades sweep: for the pictures."""
    out = {}
    for q, xy in L.MOTORS.items():
        z = prop_plane()
        out[f"prop_{q}"] = cyl(*xy, z - 3.5, z + 3.5, P.PROP_D)
        out[f"prop_{q}"].label = f"prop_{q}"
    return out


# ---- packs, plugs and wires ----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Pack:
    """A battery envelope; the mass is an assumption for the balance, not a data sheet."""

    width: float
    length: float
    height: float
    mass_g: float


PACKS = {
    "short": Pack(45.0, 75.0, 66.0, 430.0),
    "standard": Pack(45.0, 85.0, 45.0, 300.0),
    "long": Pack(45.0, 103.0, 45.0, 430.0),
}
WIRE_D = 2.4  # an 18 AWG silicone wire
LEAD_D = 4.5  # a 12 AWG silicone wire
PLUG = (28.0, 12.0, 5.0)  # a three-way motor plug, mated: length, width, height. No drawing confirmed
PLUG_U = (87.0, 115.0)
PLUG_Z = 0.2  # above the arm
WIRE_PITCH = 3.2  # between the plug's wires
XT60 = (16.4, 8.6, 16.5)
XT60_MATE = (16.2, 8.2, 22.0)  # the pack's plug above the socket
BOARD_BORE = 3.4  # through a board's grommets
NUT_ROOM = 8.8  # round a stack bolt, above and below the boards: the nut and its socket
FOOT_D = 8.0  # a grommet
ANTENNA_D = 3.0  # a receiver antenna in its tube
SMA_D = 6.35
SMA_NUT = (9.2, 2.0)  # the round that its flange and its nut fit in: diameter, height
SMA_SOCKET = (12.0, 40.0)  # a thin 8 mm socket on that nut: outside diameter, length
USB_PLUG = (12.35, 6.5, 25.0)  # a USB-C plug with its overmould: width, height, depth
STRAP_T = 2.0
FINGER = 16.0  # room for a finger beside the battery plug
MASS_G = {  # grams, assumed, for the balance: by the longest name that fits. The packs carry their own
    "esc": 16.0,
    "fc": 10.0,
    "capacitor": 10.0,
    "camera": 10.0,
    "vtx": 35.0,
    "rx": 3.0,
    "rx_antenna_": 1.0,
    "gps": 10.0,
    "xt60": 5.0,
    "xt60_plug": 0.0,  # belongs to the pack
    "power_lead_": 5.0,
    "lollipop": 9.0,
    "motor_": 55.0,
    "motor_plug_": 4.0,
    "motor_wire_": 0.0,  # counted with the motor
}
RHO_NYLON = 1.1e-3  # g/mm3: straps and ties


def gear_mass(name: str) -> float:
    """Grams of a bought part, by its name on the aircraft."""
    return MASS_G[max((k for k in MASS_G if name.startswith(k)), key=len)]


def sweep(points, d: float) -> Part:
    """A round wire through `points`, with a ball at every bend."""
    out = None
    for a, b in zip(points, points[1:], strict=False):
        run = tuple(q - p for p, q in zip(a, b, strict=True))
        n = sum(c * c for c in run) ** 0.5
        leg = along(a, tuple(c / n for c in run), 0.0, n, d)
        out = leg if out is None else out + leg
    for p in points[1:-1]:
        out = out + Pos(*p) * Sphere(d / 2)
    return out


def stack_board(size, z: float, feet, room) -> Part:
    """A board on the four stack bolts: its envelope, grommets with a bore from feet[0] to feet[1], and round
    each bolt the `room` (two Z levels) that is kept free for a nut."""
    w, length, h = size
    out = box(-w / 2, -length / 2, z, w / 2, length / 2, z + h)
    at = [(sx * L.STACK / 2, sy * L.STACK / 2) for sx in (1, -1) for sy in (1, -1)]
    for x, y in at:
        out = out - cyl(x, y, room[0] - 1.0, room[1], NUT_ROOM) if room[0] <= z else out
        out = out - cyl(x, y, room[0], room[1] + 1.0, NUT_ROOM) if room[1] >= z + h else out
        out = out + cyl(x, y, *feet, FOOT_D)
    for x, y in at:
        out = out - cyl(x, y, feet[0] - 1.0, feet[1] + 1.0, BOARD_BORE)
    return out


def arm_box(quad: str, u0: float, v0: float, z0: float, u1: float, v1: float, z1: float) -> Part:
    corners = [P.on_arm(quad, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    return prism(poly(corners), z0, z1)


def motor_plug(quad: str) -> Part:
    _length, w, h = PLUG
    z = L.Z_CLAMP + PLUG_Z
    return arm_box(quad, PLUG_U[0], -w / 2, z, PLUG_U[1], w / 2, z + h)


def motor_wires(quad: str) -> list[Part]:
    """Three wires from the motor to the plug, and three from the plug to the ESC: they fan out past the outer
    arm bolt's nut, two on one side and one on the other, run over the clamp plate, and end at the ESC's edge."""
    sx, sy = P.sign(quad)
    s = sx * sy  # the pair runs on the nose or tail side of every arm
    z_out, z_in, z_pad = L.Z_CLAMP + 3.2, L.Z_FLOOR + 1.4, L.ESC_Z + 3.5
    gap = 0.1
    out = []
    for v in (WIRE_PITCH, 0.0, -WIRE_PITCH):
        ends = [(*P.on_arm(quad, u, s * v), z_out) for u in (L.U_MOTOR - P.MOTOR_D / 2 - 0.4, PLUG_U[1] + gap)]
        out.append(sweep(ends, WIRE_D))
    esc_x, esc_y = ESC[0] / 2 + WIRE_D / 2 + gap, ESC[1] / 2 + WIRE_D / 2 + gap
    u0 = PLUG_U[0] - gap
    lanes = [  # v at the plug, u of the bend, u and v of the lane, u where it leaves the lane, x and y at the ESC
        (WIRE_PITCH, u0 - 1.3, u0 - 5.0, 10.2, L.U_BOLT, (15.3, esc_y)),
        (0.0, u0 - 2.6, u0 - 6.6, 7.6, L.U_BOLT + 1.0, (17.9, esc_y)),
        (-WIRE_PITCH, u0 - 1.3, u0 - 5.7, -7.6, L.U_BOLT + 12.0, (esc_x, 12.0)),
    ]
    for v0, u1, u2, v2, u3, (x, y) in lanes:
        way = [(*P.on_arm(quad, u, s * v), z_in) for u, v in ((u0, v0), (u1, v0), (u2, v2), (u3, v2))]
        out.append(sweep([*way, (sx * x, sy * y, z_pad)], WIRE_D))
    return out


def power_leads() -> list[Part]:
    """Two wires from under the XT60 socket, over the VTX, down to the ESC's rear edge."""
    top = L.Z_POD - XT60[2] - 0.1
    y, y_esc = L.XT60_Y, -ESC[1] / 2 - 0.1
    z_run, z_esc = 26.0, L.ESC_Z + 3.5
    y_drop = y_esc - 4.2
    return [
        sweep(
            [
                (sx * 3.6, y, top),
                (sx * 3.6, y, top - 4.0),
                (sx * 2.3, y, z_run),
                (sx * 2.3, y_drop, z_run),
                (sx * 2.3, y_drop, z_esc),
                (sx * 2.3, y_esc, z_esc),
            ],
            LEAD_D,
        )
        for sx in (1, -1)
    ]


def xt60(mate: bool = False) -> Part:
    w, d, h = XT60_MATE if mate else XT60
    z0 = L.Z_POD + 0.1 if mate else L.Z_POD - h
    return box(-w / 2, L.XT60_Y - d / 2, z0, w / 2, L.XT60_Y + d / 2, z0 + h)


def rx_antenna(i: int) -> Part:
    at, d = L.RX_ANTENNAS[i]
    n = sum(c * c for c in d) ** 0.5
    return along(at, tuple(c / n for c in d), *L.RX_ANTENNA_S, ANTENNA_D)


def _module(size, at, r: float = 0.5, turn: float = 0.0) -> Part:
    """A module by the centre of its underside, its upright corners rounded, turned about Z."""
    return Pos(*at) * Rot(0, 0, turn) * extrude(RectangleRounded(size[0], size[1], r), amount=size[2])


def straps(pack_name: str = "standard") -> dict[str, Part]:
    """The pack's two straps, closed: down through the deck's slots and across under it, over the stack bolts."""
    z0, z1, t = L.Z_DECK, L.Z_PACK + PACKS[pack_name].height, STRAP_T
    x0, x1 = L.STRAP_X - t / 2, L.STRAP_X + t / 2
    out = {}
    for i, y in enumerate(L.STRAP_Y):
        a, b = y - L.STRAP_W / 2, y + L.STRAP_W / 2
        out[f"strap_{i}"] = box(-x1, a, z0 - t, x1, b, z1 + t) - box(-x0, a - 1.0, z0, x0, b + 1.0, z1)
    for name, part in out.items():
        part.label = name
    return out


def video_antenna() -> Part:
    """The SMA socket through the pod's wall, a flange inside and a nut outside, and the lollipop screwed on it."""
    d = P.sma_dir()
    stem, head_d, head_t = LOLLIPOP
    s0, s1 = L.SMA_WALL
    out = along(L.SMA_SEAT, d, s0 - 6.0, L.SMA_OUT, SMA_D)
    nut_d, nut_h = SMA_NUT
    out = out + along(L.SMA_SEAT, d, s0 - nut_h, s0, nut_d) + along(L.SMA_SEAT, d, s1, s1 + nut_h, nut_d)
    s = L.SMA_OUT
    return out + along(L.SMA_SEAT, d, s, s + stem, 8.0) + along(L.SMA_SEAT, d, s + stem, s + stem + head_t, head_d)


def sma_socket() -> Part:
    """The socket that turns the video antenna's nut, before the antenna is screwed on."""
    d, length = SMA_SOCKET
    s = L.SMA_WALL[1] + 0.05
    return along(L.SMA_SEAT, P.sma_dir(), s, s + length, d)


def pack(name: str = "standard") -> Part:
    p = PACKS[name]
    return box(-p.width / 2, L.PACK_REAR, L.Z_PACK, p.width / 2, L.PACK_REAR + p.length, L.Z_PACK + p.height)


def build(pack_name: str = "standard") -> dict[str, tuple[Part, str, float]]:
    """Everything bought that flies on the frame, in its place, without props and straps: {name: (solid, colour,
    opacity)}. The same objects on every call."""
    return _build(pack_name)


@lru_cache
def _build(pack_name: str) -> dict[str, tuple[Part, str, float]]:
    cx, cy, cz = L.CAP_POS
    out = {
        "esc": (stack_board(ESC, L.ESC_Z, L.ESC_FEET, (L.ESC_Z, L.ESC_FEET[0])), "pcb", 1.0),
        "fc": (stack_board(FC, L.FC_Z, L.FC_FEET, (L.FC_FEET[1], L.FC_Z + FC[2])), "pcb", 1.0),
        "capacitor": (Pos(cx, cy, cz) * Cylinder(CAP[0] / 2, CAP[1], rotation=(0, 90, 0)), "battery", 1.0),
        "camera": (camera(), "camera", 1.0),
        "vtx": (_module(VTX, L.VTX_POS), "pcb", 1.0),
        "rx": (_module(L.RX_SIZE, L.RX_POS, 0.4, L.RX_TURN), "pcb", 1.0),
        "xt60": (xt60(), "battery", 1.0),
        "xt60_plug": (xt60(mate=True), "battery", 1.0),
        "battery": (pack(pack_name), "battery", 1.0),
        "lollipop": (video_antenna(), "camera", 1.0),
    }
    if P.HAS_GPS:
        out["gps"] = (_module(GPS, L.GPS_POS), "pcb", 1.0)
    for i, side in enumerate(("right", "left")):
        out[f"rx_antenna_{side}"] = (rx_antenna(i), "camera", 1.0)
        out[f"power_lead_{side}"] = (power_leads()[i], "battery", 1.0)
    for q, (x, y) in L.MOTORS.items():
        top = L.Z_CLAMP + P.MOTOR_H
        out[f"motor_{q}"] = (cyl(x, y, L.Z_CLAMP, top, P.MOTOR_D) + cyl(x, y, top, top + 12, 5.0), "motor", 1.0)
        out[f"motor_plug_{q}"] = (motor_plug(q), "battery", 1.0)
        for i, w in enumerate(motor_wires(q)):
            out[f"motor_wire_{q}_{i}"] = (w, "battery", 1.0)
    return out


def carried(pack_name: str = "standard") -> float:
    """Grams of everything bought but the motors and the pack: boards, camera, antennas, plugs, leads and straps."""
    boxes = set(build(pack_name)) - {"battery", *(f"motor_{q}" for q in P.QUADS)}
    return sum(map(gear_mass, boxes)) + sum(p.volume for p in straps(pack_name).values()) * RHO_NYLON


def hands() -> dict[str, Part]:
    """Room the owner needs on the finished aircraft: a finger on each side of the battery plug, a USB plug in
    either flank, and the two straps on their way up beside the pack."""
    out = {}
    w, d, h = XT60_MATE
    uw, uh, ud = USB_PLUG
    uy, uz = L.USB_POS
    for sx, side in ((1, "right"), (-1, "left")):
        x0, x1 = sorted((sx * (w / 2 + 0.1), sx * (w / 2 + 0.1 + FINGER)))
        out[f"finger_{side}"] = box(x0, L.XT60_Y - FINGER / 2, L.Z_POD + 0.1, x1, L.XT60_Y + FINGER / 2, L.Z_POD + 20.0)
        if sx in L.USB_SIDES:
            x0, x1 = sorted((sx * (FC[0] / 2 + 0.1), sx * (FC[0] / 2 + 0.1 + ud)))
            out[f"usb_{side}"] = box(x0, uy - uw / 2, uz - uh / 2, x1, uy + uw / 2, uz + uh / 2)
        for i, y in enumerate(L.STRAP_Y):
            x0, x1 = sorted((sx * (L.STRAP_X - STRAP_T / 2), sx * (L.STRAP_X + STRAP_T / 2)))
            out[f"strap_{side}_{i}"] = box(
                x0, y - L.STRAP_W / 2, L.Z_DECK - 1.0, x1, y + L.STRAP_W / 2, L.Z_PACK + 45.0
            )
    return out
