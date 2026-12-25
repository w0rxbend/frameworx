"""What stands ahead of the vision camera when the nose meets a wall. Part of the checks on the dressed frame."""

from stinger import checks as C
from stinger import fastening

from raptor import payload

AHEAD = 3.0  # mm: the least the chin bar stands ahead of the lens
CONE = 38.0  # deg: half of the field that must stay clear


def rows(bar) -> list[tuple[str, bool, str]]:
    lo, hi = payload.TILT_RANGE
    tilts = [lo + (hi - lo) * k / 21 for k in range(22)]
    camera = payload.cv_camera_local()
    lens = max(payload.tilted(camera, t).bounding_box().max.Y for t in tilts)
    ahead = bar.bounding_box().max.Y - lens
    seen = {f"{t:.0f} deg": round(v, 1) for t in tilts if (v := C.overlap(payload.view_cone(t, CONE), bar)) > C.EPS}
    return [
        (
            "the chin bar meets a wall before the vision camera",
            ahead >= AHEAD,
            f"{ahead:.1f} mm ahead of the lens at worst from {hi:g} to {lo:g} deg, {AHEAD:g} wanted",
        ),
        (
            f"the chin bar stays out of the {2 * CONE:g} deg view",
            not seen,
            str(seen or "clear over the whole travel"),
        ),
    ]


def checks() -> list[tuple[str, bool, str]]:
    from stinger import accessories as A

    return rows(fastening.placed(A.assembly())["chin_bar"])
