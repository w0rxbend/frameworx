"""What a screwed joint is, and how long its screw has to be.

A `Joint` is one kind of screw in one job ("arm_outer": four of them): where the heads sit, which way
the screws point, what lies between the head and the thread, and what the thread goes into. The
engine declares the joints of the carbon in `fastening.py`; a printed part declares the joints it adds
or takes over (`Accessory.joints`).

Nobody types a screw length. `Joint.length` is computed here, and the bill of materials, the text in a
printed part's `hardware` line and the geometric check all read that one number.

This module imports nothing of the engine, so the accessory kit can use it.
"""

from dataclasses import dataclass, replace

STOCK = (4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 25.0, 30.0, 35.0, 40.0)
DOWN = (0.0, 0.0, -1.0)
PITCH = 0.5  # M3 coarse: one full thread must show past a nyloc's ring
NYLOC_H = 4.0
PLAIN_NUT_H = 2.4

# kind -> least thread past the grip, mm
THREAD = {
    "nut": NYLOC_H + PITCH,
    "plain_nut": PLAIN_NUT_H + PITCH,
    "standoff": 4.5,  # 1.5 d in aluminium
    "arm_standoff": 6.0,  # 2 d: these also clamp an arm
    "motor": 3.0,
    "camera": 2.0,  # M2 in a camera's side thread
}
LABEL = {
    "nut": "M3 x {l:g} button head + nyloc",
    "plain_nut": "M3 x {l:g} button head + M3 nut",
    "standoff": "M3 x {l:g} button head",
    "arm_standoff": "M3 x {l:g} button head",
    "motor": "M3 x {l:g}",
    "camera": "M2 x {l:g} pan head",
}


@dataclass(frozen=True)
class Bush:
    """A metal ring round a screw (a sleeve or a washer): it carries the clamp load past a printed part.
    `s0` and `s1` are distances from the head's seat along the screw."""

    name: str
    s0: float
    s1: float
    od: float
    bore: float = 3.2
    item: str = ""  # how it is called in the bill of materials


@dataclass(frozen=True)
class Joint:
    name: str
    at: tuple  # (x, y, z) of every screw's seat: where the underside of its head bears
    grip: float  # from the seat to where the thread starts
    kind: str  # a key of THREAD
    into: str = "nut"  # name prefix of the part with the thread, or "nut"
    axis: tuple = (0.0, 0.0, 1.0)  # from the head into the thread
    first: tuple = ()  # printed parts and bushes under the head, in order, ahead of the carbon
    last: tuple = ()  # and between the carbon and the nut
    arm: bool = False  # it clamps an arm: metal and carbon only between head and thread
    bushes: tuple[Bush, ...] = ()
    traps: str = ""  # printed part held only by the washer in `bushes`, never by the head itself
    replaces: tuple[str, ...] = ()  # joints whose screws, where they sit on the same axis, this one takes over
    where: str = ""
    size: str = "M3"
    head: str = "button"
    extra: float = 0.0  # length wanted past the thread (a stack bolt goes on through the stack)
    covered_by: tuple = ("battery",)  # comes off by hand before a driver goes in
    bench: bool = False
    note: str = ""  # added to the hardware line of the printed part

    @property
    def length(self) -> float:
        """The shortest stock screw that fills the thread."""
        need = self.grip + THREAD[self.kind] + self.extra
        return next(s for s in STOCK if s >= need - 1e-6)

    @property
    def item(self) -> str:
        return LABEL[self.kind].format(l=self.length)

    @property
    def qty(self) -> int:
        return len(self.at)

    def under(self, *points) -> "Joint":
        """The same joint at other seats."""
        return replace(self, at=tuple(points))


SLEEVE_OD, SLEEVE_BORE = 6.0, 3.2
WASHER_OD, WASHER_T = 9.0, 0.8  # DIN 9021 M3: wide enough to hold a printed part on


def sleeve_and_washer(name: str, s0: float, length: float, washer_first: bool = True) -> tuple[Bush, Bush]:
    """An aluminium sleeve as long as the printed part is thick, and the washer that holds that part on.
    The screw then clamps metal on carbon, and the plastic is only trapped. `s0`: where the pair starts."""
    w = f"steel washer, 9 mm x {WASHER_T:g} (DIN 9021 M3)"
    a = f"aluminium spacer, OD {SLEEVE_OD:g} / ID {SLEEVE_BORE:g} x {length:g} mm"
    if washer_first:
        return (
            Bush(f"{name}_washer", s0, s0 + WASHER_T, WASHER_OD, SLEEVE_BORE, w),
            Bush(f"{name}_sleeve", s0 + WASHER_T, s0 + WASHER_T + length, SLEEVE_OD, SLEEVE_BORE, a),
        )
    return (
        Bush(f"{name}_sleeve", s0, s0 + length, SLEEVE_OD, SLEEVE_BORE, a),
        Bush(f"{name}_washer", s0 + length, s0 + length + WASHER_T, WASHER_OD, SLEEVE_BORE, w),
    )


TRAPPED_WEB = 2.0  # thickness of a printed part under such a washer: the sleeve's length
TRAPPED_BORE = SLEEVE_OD + 0.2  # its hole: the sleeve drops through
TRAPPED_RECESS = WASHER_OD + 0.6  # and the counterbore the washer sits in


def seats(points, z: float) -> tuple:
    return tuple((x, y, z) for x, y in points)


def camera_screws(name: str, pivot, x: float, grip: float) -> tuple[Joint, Joint]:
    """A camera's own two side screws, through the cheeks of the mount `name` (their outer faces at +-x) into its
    body. They go in with the camera in the mount and the mount still in the hand."""
    _px, py, pz = pivot
    return tuple(
        Joint(
            f"{name}_{side}",
            ((sx * x, py, pz),),
            grip,
            "camera",
            into="camera",
            axis=(-float(sx), 0.0, 0.0),
            first=(name,),
            where="camera, through the cheeks of its mount",
            size="M2",
            head="pan",
            bench=True,
        )
        for sx, side in ((1, "right"), (-1, "left"))
    )


def describe(joints) -> str:
    """The screws of a printed part, for its `hardware` line."""
    count: dict[tuple[str, str], int] = {}
    for j in joints:
        text = j.item.replace(" x ", "x").replace(" button head", "").replace(" pan head", "")
        for b in j.bushes:
            text += f" + {b.item}"
        if j.replaces:
            text += " (in place of the frame's own)"
        if j.kind == "camera":
            text += " (the camera's own side screws)"
        key = (text, j.note)
        count[key] = count.get(key, 0) + j.qty
    return "; ".join(f"{n}x {text}" + (f" ({note})" if note else "") for (text, note), n in count.items())
