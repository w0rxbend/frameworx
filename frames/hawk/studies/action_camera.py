"""The action camera on its base: what it hides of the FPV picture, what the props take of its own, how close its strap
passes to the blades, where it moves the centre of gravity, and a picture.

    xvfb-run -a uv run --frozen python studies/action_camera.py            (from frames/hawk)

It writes action_camera.png and action_camera.json beside itself. The camera is an envelope, body.ACTION, and not a
product; its mass, body.ACTION_G, and its lens, body.ACTION_VIEWS, are assumed. `hawk check` and the drawings fly
without it, because the list of what an Armor Line frame carries is one text in every frame. The tests hold the same
figures to their limits."""

import json
from pathlib import Path

from hawk import aircraft as X
from hawk import arm_module as M
from hawk import body
from hawk import carbon as C
from hawk import gear as G
from hawk import layout as L
from hawk import render as R
from hawk.hardware import overlap
from hawk.service import check_fov
from hawk.shapes import box

OUT = Path(__file__)


def carried(pack: str) -> dict:
    """With this pack: how far the camera stands from it, what it hides of the FPV picture, what it runs into, and the
    centre of gravity with it on the base."""
    camera, strap, world = body.action_camera(), body.action_strap(), X.world(pack)
    seen = {n: p for n, p in world.items() if n != "camera"} | {"on top": camera, "its strap": strap}
    view = check_fov(seen, L.CAM_PIVOT, X.FOV_REACH)
    total, (_x, y, z) = X.balance(pack)
    at, both = camera.center(), total + body.ACTION_G
    middle = sum(b for _a, b in L.MOTORS.values()) / len(L.MOTORS)
    return {
        "from_the_pack_mm": round(camera.bounding_box().min.Y - world["battery"].bounding_box().max.Y, 1),
        "fpv_picture_hidden_percent": {f"{t:g} deg": v["blocked"] for t, v in view.items()},
        "runs_into": sorted(n for n, p in world.items() if overlap(camera, p) + overlap(strap, p) > 1e-3),
        "balance_fore_aft_mm": round((total * y + body.ACTION_G * at.Y) / both - middle, 1),
        "balance_up_mm": round((total * z + body.ACTION_G * at.Z) / both - G.prop_plane(), 1),
        "all_up_g": round(both),
    }


def own_view() -> dict:
    """What crosses its own picture, in percent, level as the base holds it: the props' discs, and the finished aircraft
    under it."""
    pivot, world = body.action_view(), X.world("standard")
    out = {}
    for view in body.ACTION_VIEWS:
        look = lambda solids, v=view: check_fov(solids, pivot, 0.0, (0.0,), v)[0.0]["blocked"]  # noqa: E731
        out["{:g} x {:g} deg".format(*view)] = {"props": look(G.props()), "aircraft": look(world)}
    return out


def places() -> dict:
    """Read off the finished solids: how close the strap passes to the front blades' discs, how far the flags stand
    ahead of the roof's front edge over the FPV camera, and how far the envelope stands out over that edge."""
    skin, strap = body.canopy(), body.action_strap()
    roof = skin & box(-10.0, 55.0, L.Z_ROOF - 0.01, 10.0, 95.0, L.Z_ROOF)
    edge = roof.bounding_box().max.Y
    return {
        "strap_to_the_blades_mm": round(min(strap.distance_to(p) for p in G.props().values()), 1),
        "flags_ahead_of_the_roof_mm": round(skin.bounding_box().max.Y - edge, 1),
        "envelope_over_the_edge_mm": round(body.action_camera().bounding_box().max.Y - edge, 1),
    }


def picture() -> None:
    items = [R.Item(p, m) for p, m in C.build().values()]
    items += [R.Item(p, "shell" if n.startswith("shroud") else "soft") for n, p in M.placed().items()]
    items += [R.Item(p, c, o) for p, c, o in G.build().values()]
    items += [R.Item(p, "soft") for p in G.straps().values()]
    items += [R.Item(p, c) for p, c in dressed()]
    R.render(items, OUT.with_suffix(".png"), ((0.75, 1.3, 0.75), (0, 0, 1), False), size=(1100, 760))


def dressed() -> list:
    placed = X.prints_in_place()
    soft = {"saddle": "soft", "vtx_tray": "soft", "front_stop": "accent"}
    return [
        *((p, soft.get(n, "shell")) for n, p in placed.items()),
        (body.action_camera(), "soft"),
        (body.action_strap(), "accent"),
    ]


if __name__ == "__main__":
    found = {
        "envelope_mm": body.ACTION,
        "assumed_g": body.ACTION_G,
        "strap_slot_mm": [round(body.STRAP_SLOT[2] - body.STRAP_SLOT[1], 1), body.STRAP_SLOT[3]],
        **places(),
        "crosses_its_own_picture_percent": own_view(),
        "with": {pack: carried(pack) for pack in ("standard", "short")},
    }
    OUT.with_suffix(".json").write_text(json.dumps(found, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(found, indent=2))
    picture()
