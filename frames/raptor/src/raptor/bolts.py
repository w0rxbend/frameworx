"""The two arm bolts the engine does not know: Raptor's outer one is an M4, and both are class 10.9.

The engine declares every joint of the carbon with M3 screws. This module teaches its tables the M4 and hands it the
frame's joints with the outer arm bolt replaced. Every check the engine makes of a joint then runs on the M4 too.
"""

from dataclasses import replace

from stinger import fastening, joints
from stinger import hardware as H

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
            j = replace(j, size="M4", kind="arm_nut", where="outer arm bolts, from below, nut on the clamp plate")
        elif j.name == "stack":
            j = replace(j, where=f"stack bolts: through floor, core and clamp plate, {j.grip:g} mm, then the stack")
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
