"""The joints of Orb's carbon that the engine does not know.

The engine declares the joints of a frame whose bay standoffs stand on both skins and whose arm bolts are all M3. Here
the outer arm bolt is an M4, both are class 10.9, and the camera's standoffs stand on the deck alone. This
module teaches the engine's tables the M4 and hands it the frame's own joints; every check the engine makes of a joint
then runs on these.
"""

from dataclasses import replace

from stinger import fastening, joints
from stinger import hardware as H
from stinger import params as P

M4 = H.Size(  # only ever through carbon into a nyloc: no insert and no pilot
    d=4.0,
    clear=4.4,
    heads={"button": (7.6, 2.2, 3.5)},
    insert=(0.0, 0.0, 0.0),
    pilot=(0.0, 0.0, 0.0),
    nut=(7.0, 5.0),
    washer=(9.0, 0.8),
    tapped=4.0,
)
COLUMN = (4.6, 7.0)  # the clamp load of an M4 runs down this ring round the shank; an M3's is 3.6 to 5.5
GRADE = "10.9"

_engine_joints, _engine_clamp = fastening.frame_joints, fastening.arm_clamp_faults


def frame_joints() -> list[joints.Joint]:
    out = []
    for j in _engine_joints():
        if j.name == "arm_outer":
            j = replace(j, size="M4", kind="arm_nut", where="outer arm bolts, from below, nut on the deck")
        elif j.name == "stack":
            j = replace(j, where=f"stack bolts: through belly, puck and deck, {j.grip:g} mm, then the stack")
        elif j.name in ("front_standoff", "middle_standoff", "rear_standoff"):
            seats = joints.seats([(x, y) for x, y, _z in j.at], P.Z_MID)
            tag = j.name.removesuffix("_standoff").replace("front", "camera")
            j = replace(j, at=seats, grip=P.T_MID, where=f"{tag} standoffs, from under the deck")
            if tag == "middle":  # they are the deck's and go in before anything hangs under the belly
                j = replace(j, covered_by=(*j.covered_by, "cargo_plate"))
        out.append(j)
    return out


def arm_clamp_faults(j, s, wd, plastic) -> list[tuple[str, str]]:
    """The engine's own check, its ring as wide as this bolt's head."""
    keep = fastening.COLUMN
    try:
        fastening.COLUMN = COLUMN if j.size == "M4" else keep
        return _engine_clamp(j, s, wd, plastic)
    finally:
        fastening.COLUMN = keep


def register() -> None:
    H.SIZES["M4"] = M4
    joints.THREAD["arm_nut"] = M4.nut[1] + 0.7  # one full thread past the nyloc
    joints.LABEL["arm_nut"] = "M4 x {l:g} button head, class 10.9 + nyloc"
    joints.LABEL["arm_standoff"] = "M3 x {l:g} button head, class 10.9"
    fastening._THREAD["arm_nut"] = "nut"
    fastening.frame_joints = frame_joints
    fastening.arm_clamp_faults = arm_clamp_faults
