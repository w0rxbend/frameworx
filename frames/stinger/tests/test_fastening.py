"""The dressed quad: every joint, the front line and the power parts; and proof that each rule can fail."""

from dataclasses import replace

import pytest
from build123d import Pos

from stinger import accessories as A
from stinger import design, structure
from stinger import dressed as D
from stinger import equipment as E
from stinger import fastening as T
from stinger import frame as F
from stinger import joints as J
from stinger import params as P
from stinger.accessories import gps_mast, xt60_mount

ACCESSORIES = {acc.name: acc for acc in A.build_all()}
ASSEMBLY = A.assembly()
JOINTS = {j.name: j for j in T.joints()}


@pytest.fixture(scope="module")
def world():
    return T.world(ASSEMBLY, list(T.joints()))


@pytest.fixture(scope="module")
def plastic():
    return T.polymers(ASSEMBLY)


class Short(J.Joint):
    """A joint whose screw somebody picked by hand: one millimetre past the grip."""

    @property
    def length(self) -> float:
        return self.grip + 1.0


def _kinds(joint, world, plastic) -> set[str]:
    return {kind for j, s in T.fit([joint], world) for kind, _text in T.faults(j, s, world, plastic)}


def _one(name: str) -> J.Joint:
    j = JOINTS[name]
    return j.under(j.at[0])


def test_every_check_of_the_dressed_quad_passes():
    failed = [row for row in D.checks() if not row[1]]
    assert not failed, failed


def test_joints_are_clean_as_declared(world, plastic):
    for name in ("arm_inner", "arm_outer", "stack"):
        assert _kinds(_one(name), world, plastic) == set(), name


# --- each rule bites -----------------------------------------------------------------------------------
def test_plastic_under_an_arm_bolts_head_is_a_fault(world, plastic):
    bolt = _one("arm_outer")
    x, y, z = bolt.at[0]
    shim = E.cylinder(x, y, z - 2.0, z, 12.0) - E.cylinder(x, y, z - 3.0, z + 1.0, 3.4)
    padded = replace(bolt, at=((x, y, z - 2.0),), grip=bolt.grip + 2.0, first=("shim",))
    assert "clamp" in _kinds(padded, {**world, "shim": shim}, plastic | {"shim"})
    assert "clamp" not in _kinds(padded, {**world, "shim": shim}, plastic)  # the same ring in metal is fine


def test_a_foot_without_its_sleeve_is_a_fault():
    from stinger.accessories import tiger_foot

    feet = tiger_foot.build()
    joint = tiger_foot.joint()
    joint = joint.under(joint.at[0])
    wd, soft = T.world(feet, [joint]), T.polymers(feet)
    assert _kinds(joint, wd, soft) == set()
    washer = next(b for b in joint.bushes if "washer" in b.name)
    bare = replace(joint, bushes=(washer,), first=("foot_washer",))
    assert "clamp" in _kinds(bare, T.world(feet, [bare]), soft)
    # and a sleeve without its washer drops the foot: the head is narrower than the sleeve's hole
    sleeve = next(b for b in joint.bushes if "sleeve" in b.name)
    loose = replace(joint, bushes=(sleeve,), first=("foot_sleeve",))
    assert "bush" in _kinds(loose, T.world(feet, [loose]), soft)


@pytest.mark.parametrize("name", ["arm_outer", "arm_inner"])
def test_a_short_bolt_is_a_fault(name, world, plastic):
    j = _one(name)
    short = Short(**{f: getattr(j, f) for f in j.__dataclass_fields__})
    assert "length" in _kinds(short, world, plastic)


def test_a_blocked_head_and_a_blocked_driver_are_faults(world, plastic):
    bolt = _one("arm_outer")
    x, y, z = bolt.at[0]
    near = E.cylinder(x, y, z - 6.0, z - 0.5, 20.0)
    far = E.cylinder(x, y, z - 26.0, z - 20.0, 20.0)
    assert "head" in _kinds(bolt, {**world, "lump": near}, plastic)
    assert _kinds(bolt, {**world, "lump": far}, plastic) == {"driver"}


def test_a_bolt_through_something_undeclared_is_a_fault(world, plastic):
    bolt = _one("arm_outer")
    x, y, _z = bolt.at[0]
    lump = E.cylinder(x, y, P.Z_DECK + 4.2, P.Z_DECK + 5.0, 8.0)
    assert _kinds(bolt, {**world, "lump": lump}, plastic)


def test_two_screws_in_one_place_are_a_fault(world):
    j = _one("arm_outer")
    x, y, z = j.at[0]
    twin = replace(j, name="twin", at=((x + 2.0, y, z),))
    assert not T.collision_row([j, twin], world)[1]


def test_a_bolt_hole_without_a_screw_is_a_fault():
    js = list(T.joints())
    assert T.hole_row(js)[1]
    assert not T.hole_row([j for j in js if j.name != "arm_inner"])[1]


def test_a_screw_head_lower_than_the_feet_is_a_fault(world, plastic):
    js = list(T.joints())
    assert T.ground_row(js, world, plastic)[1]
    assert not T.ground_row(js, world, {"camera_mount_19"})[1]


def test_two_parts_cannot_claim_one_screw():
    with pytest.raises(ValueError, match="both take over"):
        T.fitted([ACCESSORIES["gps_mast"], ACCESSORIES["xt60_mount"]])


def test_an_arm_that_cannot_come_out_is_a_fault(world):
    js = list(T.joints())
    assert T.arm_release_row(js, world)[1]
    x, y = P.on_arm(-6.0)
    peg = E.cylinder(x + 6.0, y - 2.0, P.Z_ARM, P.Z_MID, 3.0)
    behind = {**world, "plate_mid": world["plate_mid"] + E.cylinder(*P.on_arm(28.0), P.Z_ARM, P.Z_MID, 3.0)}
    assert not T.arm_release_row(js, {**behind, "peg": peg})[1]


@pytest.mark.parametrize("quad", sorted(P.MOTORS))
def test_every_one_of_the_four_arms_is_tried(quad, world):
    """The row used to try the front right arm only: a peg behind any other one went unseen."""
    js = list(T.joints())
    sx, sy = (1 if P.MOTORS[quad][i] > 0 else -1 for i in (0, 1))
    x, y = P.on_arm(28.0)
    peg = E.cylinder(sx * (x + 9.0 * P.ARM_DIR[0]), sy * (y + 9.0 * P.ARM_DIR[1]), P.Z_ARM, P.Z_MID, 3.0)
    away = peg.translate((sx * 40.0 * P.ARM_DIR[0], sy * 40.0 * P.ARM_DIR[1], 0.0))
    _name, passed, detail = T.arm_release_row(js, {**world, "peg": away})
    assert not passed and f"arm_{quad}" in detail and detail.count("arm_") == 1, detail


def test_only_the_battery_itself_is_out_of_the_drivers_way(world, plastic):
    """`covered_by=("battery",)` was matched by prefix, so a battery pad closed over a screw went unseen."""
    joint = _one("top_stack_front")
    x, y, z = joint.at[0]
    roof = E.cylinder(x, y, z + 1.85, z + 3.0, 12.0)
    assert _kinds(joint, {**world, "battery": roof}, plastic) == set()  # comes off by hand
    assert _kinds(joint, {**world, "battery_pad": roof}, plastic) == {"driver"}


def test_the_cameras_side_screws_are_checked(world, plastic):
    names = {j.name for j in T.joints()}
    assert {"camera_mount_19_right", "camera_mount_19_left"} <= names
    joint = _one("camera_mount_19_right")
    assert _kinds(joint, world, plastic) == set()
    narrow = replace(E.CAM_MICRO, width=15.0)  # the thread end hangs in the air beside a camera this narrow
    assert "thread" in _kinds(joint, {**world, "camera": E.camera(narrow)}, plastic)


def test_nobody_types_a_screw_length():
    """The shopping list, the parts' hardware lines and the checks read the same computed lengths."""
    items = {row["item"]: row["qty"] for row in T.shopping_list()}
    for j in T.joints():
        assert j.length - j.grip >= J.THREAD[j.kind], j.name
        assert j.item in items, j.item
    assert sum(q for i, q in items.items() if i.startswith("M3")) == sum(
        j.qty for j in T.joints() if j.size.startswith("M3")
    )
    for acc in ASSEMBLY:
        for j in acc.joints:
            assert f"{'M2' if j.kind == 'camera' else 'M3'}x{j.length:g}" in acc.hardware, acc.name


def test_a_lens_ahead_of_the_line_is_a_fault():
    parts = [p for n, p in {**F.parts(), **T.placed(ASSEMBLY)}.items() if not n.startswith("standoff")]
    assert all(row[1] for row in D.lens_rows(parts))
    cut_back = [Pos(0, -10.0, 0) * p for p in parts]
    assert not any(row[1] for row in D.lens_rows(cut_back))


def test_the_front_line_sees_a_bar_with_no_corner_in_the_corridor():
    bar = E.box(-40.0, 90.0, 0.0, 40.0, 95.0, 10.0)
    assert max(y for y, _z in D.front_line([bar])) == pytest.approx(95.0)


def test_a_low_gps_sits_in_the_batterys_shadow():
    behind = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2 - 15.0
    top = E.battery().bounding_box().max.Z
    assert D.sky_mask((behind, top)) == 0.0
    assert D.sky_mask((behind, P.Z_ROOF + 8.0)) > 45.0


def test_power_parts_are_part_of_the_quad():
    gear = E.build()
    assert {"xt60", "power_lead", "capacitor"} <= set(gear)
    held = {h for a in ASSEMBLY for h in a.holds}
    assert {"xt60", "capacitor"} <= held
    assert E.cap_to_esc() <= 25.0


def test_a_gps_deeper_in_the_shadow_than_allowed_is_a_fault(monkeypatch):
    assert D.gps_rows()[0][1]
    y, z = D.gps()
    monkeypatch.setattr(D, "gps", lambda: (y, z - 15.0))
    assert not D.gps_rows()[0][1]


# --- the power socket and the mast -------------------------------------------------------------------------
def _row(rows, start: str):
    return next(r for r in rows if r[0].startswith(start))


def test_a_holder_that_cuts_into_its_connector_is_a_fault():
    """The way out for the wires was 11.7 mm wide, the solder cups are 12: `holds` hid the overlap."""
    acc = ACCESSORIES["xt60_mount"]
    gear = {n: p for n, (p, _c, _o) in E.build().items()}
    assert A.held_row(acc, gear)[1]
    lips = [E.along_plug(E.box(sx * 5.925 - 0.075, -2.0, -4.0, sx * 5.925 + 0.075, 2.0, -0.5)) for sx in (1, -1)]
    tight = replace(acc, part=acc.part + lips[0] + lips[1])
    assert not A.held_row(tight, gear)[1]


def test_a_part_in_the_hands_way_is_a_fault():
    """The check used to look at the battery alone, and passed with the mast's flare in the hand's place."""
    solids = {n: p for n, p in T.placed(ASSEMBLY).items()}
    assert D.hand_rows(solids)[0][1]
    back = {**solids, "gps_mast": Pos(0, -8.0, 0) * solids["gps_mast"]}
    assert not D.hand_rows(back)[0][1]


def test_a_blocked_or_missing_zip_tie_groove_is_a_fault():
    part = ACCESSORIES["xt60_mount"].part
    assert xt60_mount.tie_row(part)[1]
    assert not xt60_mount.tie_row(part + xt60_mount.tie_groove())[1]


def test_a_plug_that_does_not_pass_the_frame_is_a_fault(monkeypatch):
    part = ACCESSORIES["xt60_mount"].part
    assert _row(xt60_mount.socket_checks(part), "plug and lead")[1]
    y, z = E.xt60_seat()
    monkeypatch.setattr(E, "XT60_SEAT", (y + 9.0, z))
    assert not _row(xt60_mount.socket_checks(part), "plug and lead")[1]


def test_a_mast_the_battery_pushes_on_is_a_fault():
    part = ACCESSORIES["gps_mast"].part
    rear = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2
    assert _row(gps_mast.mast_checks(part, rear - 5.5), "a pack strapped")[1]
    assert not _row(gps_mast.mast_checks(part, rear - 4.5), "a pack strapped")[1]


def test_a_whippy_mast_and_a_missing_seat_are_faults(monkeypatch):
    part = ACCESSORIES["gps_mast"].part
    assert _row(gps_mast.mast_checks(part, 0.0), "the column does not sway")[1]
    under = E.along_plug(E.box(-9.0, -5.0, -1.0, 9.0, 5.0, 0.0))
    assert not _row(xt60_mount.socket_checks(part - under), "the connector stands")[1]
    monkeypatch.setattr(gps_mast, "HEIGHT", 90.0)
    assert not _row(gps_mast.mast_checks(part, 0.0), "the column does not sway")[1]


def test_a_gps_pocket_that_does_not_fit_its_module_is_a_fault():
    part = ACCESSORIES["gps_mast"].part
    assert gps_mast.module_row(part, *gps_mast.antenna(), gps_mast.GPS)[1]
    assert not gps_mast.module_row(part, *gps_mast.antenna(), (25.0, 25.0, 8.0))[1]  # too big: it cuts the walls
    assert not gps_mast.module_row(part, *gps_mast.antenna(), (16.0, 12.0, 6.0))[1]  # too small: no ledge under it


# --- the camera fork ---------------------------------------------------------------------------------------
def test_the_off_axis_angle_is_measured_from_the_lens():
    cam = E.CAM_MICRO
    y, z = E.CAM_PIVOT[1] + cam.body_front + cam.lens_len, E.CAM_PIVOT[2]
    assert D.off_axis(cam, [(0.0, y + 50.0, z)], tilt=0.0) == pytest.approx(0.0)
    assert D.off_axis(cam, [(50.0, y + 50.0, z), (0.0, y, z + 10.0)], tilt=0.0) == pytest.approx(45.0)


def test_prongs_closer_to_the_middle_of_the_picture_are_a_fault(monkeypatch):
    assert D.view_rows()[0][1]
    edge = D._edge_points
    monkeypatch.setattr(D, "_edge_points", lambda part, step=1.0: [(0.6 * x, y, z) for x, y, z in edge(part, step)])
    assert not D.view_rows()[0][1]


def test_a_prong_too_weak_for_its_load_is_a_fault(monkeypatch):
    now = D.prong_loads()
    assert D.prong_rows()[0][1]
    monkeypatch.setattr(P, "T_TOP", P.T_TOP / 2)
    thin = D.prong_loads()
    assert thin["up"] == pytest.approx(now["up"] / 4) and thin["side"] == pytest.approx(now["side"] / 2)
    assert (thin["up"] >= design.PRONG_LOAD) == D.prong_rows()[0][1] and not D.prong_rows()[0][1]
    assert structure.MATERIAL.strength == 600.0


def test_every_part_has_a_colour_of_this_designs_palette():
    """The engine's mast asked for "accent", which Stinger does not have: the FreeCAD export stopped on it."""
    assert {a.color for a in A.build_all()} <= set(design.colors())
