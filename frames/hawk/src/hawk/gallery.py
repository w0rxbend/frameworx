"""Every render of the frame and the GALLERY.md that captions them. Shared: the names come from params.py."""

import shutil
from pathlib import Path

from build123d import Pos

from . import accessories as ACC
from . import bay as B
from . import carbon as C
from . import gear as G
from .export import NAME, screw_solids
from .render import Item, render

OUT = Path(__file__).resolve().parents[2] / "exports" / "renders"

PROP_HAZE = 0.08  # opacity of the props' discs: they show where the blades turn, and hide nothing
STEP = 13.0  # mm, one step of the exploded view
LIFT = {  # steps up from its place, by the start of the name
    "floor": -1.5,
    "core": 0.0,
    "arm_": 0.0,
    "clamp": 1.5,
    "post_": 3.0,
    "deck": 5.0,
    "boot": -1.5,
    "shroud": 1.5,
    "vtx_tray": 0.0,
    "tray": 3.0,
    "saddle": 6.0,
    "canopy": 11.0,
    "tail_pod": 11.0,
    "front_stop": 12.5,
}


def _lifted(name: str, part, explode: float):
    if not explode:
        return part
    return part.translate((0, 0, explode * next(v for k, v in LIFT.items() if name.startswith(k))))


def _frame(explode: float = 0.0) -> list[Item]:
    return [Item(_lifted(n, p, explode), mat) for n, (p, mat) in C.build().items()]


def _accessories(explode: float = 0.0) -> list[Item]:
    return [Item(_lifted(a.name, p, explode), a.color) for a in ACC.assembly() for p in a.placed().values()]


def _hardware(color: str = "hardware") -> list[Item]:
    """Every screw that is fitted, head and shank (and nut)."""
    return [Item(part, color, edges=False) for part in screw_solids().values()]


def _gear(props: bool = True) -> list[Item]:
    out = [Item(part, color, opacity) for part, color, opacity in G.build().values()]
    out += [Item(p, "soft") for p in (G.straps() | B.ties()).values()]
    return out + [Item(p, "prop", PROP_HAZE, False) for p in G.props().values() if props]


def frame_renders() -> list[Path]:
    full = _frame() + _accessories() + _gear() + _hardware()
    ghost = [Item(i.part, i.color, 0.22, False) for i in _accessories()]
    shots = [
        (full, "hero.png", "front_iso", 1.05),
        (full, "complete_rear.png", "rear_iso", 1.05),
        (full, "complete_front.png", "front", 1.3),
        (full, "complete_back.png", "rear", 1.3),
        (full, "complete_top.png", "top", 1.1),
        (full, "complete_side.png", "side", 1.3),
        (full, "low.png", "low", 1.15),
        (_frame() + _accessories() + _gear(False) + _hardware(), "belly.png", "under", 1.05),
        (_frame() + _accessories() + _hardware(), "skin.png", "front_iso", 1.05),
        (ghost + _frame() + _hardware("accent"), "fastening.png", "front_iso", 1.05),
        (ghost + _frame() + _hardware("accent"), "fastening_under.png", "under", 1.05),
        (_frame(), "frame.png", "iso", 1.05),
        (_frame(), "frame_top.png", "top", 1.0),
        (_frame(STEP) + _accessories(STEP), "frame_exploded.png", "iso", 0.76),
        ([Item(i.part, i.color, 0.30, False) for i in _accessories()] + _frame(), "xray.png", "iso", 1.05),
    ]
    haze = {id(p) for p in G.props().values()}  # the camera frames the aircraft, not the discs round it
    out = []
    for items, name, view, zoom in shots:
        focus = [i.part for i in items if id(i.part) not in haze]
        out.append(render(items, OUT / name, view, zoom=zoom, focus=focus))
    tail = [a.part for a in ACC.assembly() if a.name == "tail_pod"]
    out.append(render(full, OUT / "tail.png", "tail", zoom=0.8, focus=tail))
    body = [a.part for a in ACC.assembly() if a.name == "canopy"]
    out.append(render(full, OUT / "nose.png", "low", zoom=1.15, focus=body))
    return out


def cut_sheet() -> Path:
    items, x = [], 0.0
    for make in C.PLATES.values():
        plate = make()
        solid = plate.solid()
        bb = solid.bounding_box()
        copies = 1 if plate.count == 1 else min(plate.count, 4)
        for k in range(copies):
            dy = k * (bb.size.Y + 6)
            items.append(Item(Pos(x - bb.min.X, dy - bb.min.Y, 0) * solid, "carbon"))
        x += bb.size.X + 12
    return render(items, OUT / "cut_sheet.png", "top", size=(1600, 900))


def accessory_renders() -> list[Path]:
    shutil.rmtree(OUT / "parts", ignore_errors=True)
    out = []
    for a in ACC.build_all():
        part = a.design.part
        size = part.bounding_box().size
        zoom = 0.7 if size.Z > max(size.X, size.Y) else 0.9  # a tall part must fit a wide picture
        png = OUT / "parts" / f"{a.name}.png"
        out.append(render([Item(part, a.color)], png, "iso", size=(700, 525), zoom=zoom))
    return out


def montage() -> Path:
    from PIL import Image

    files = sorted((OUT / "parts").glob("*.png"))
    cols = 4
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 400, rows * 300), "white")
    for i, f in enumerate(files):
        with Image.open(f) as im:
            sheet.paste(im.resize((400, 300), Image.LANCZOS), ((i % cols) * 400, (i // cols) * 300))
    path = OUT / "accessories.png"
    sheet.save(path, optimize=True)
    return path


def gallery_md() -> Path:
    def img(rel, title):
        return f"### {title}\n\n![{title}](renders/{rel})\n"

    parts = [
        f"# {NAME} gallery\n",
        img("hero.png", "Assembled, from the front"),
        img("complete_rear.png", "From behind"),
        img("complete_front.png", "Straight from the front"),
        img("complete_back.png", "Straight from behind"),
        img("nose.png", "The nose and the camera's window"),
        img("complete_top.png", "From above"),
        img("complete_side.png", "From the side"),
        img("low.png", "Low angle"),
        img("belly.png", "From below: the bare floor plate and the four boots it stands on"),
        img("skin.png", "Without the electronics: the frame on its own"),
        img("xray.png", "Through the skin: the carbon skeleton inside"),
        img("fastening.png", "Every screw, in the accent colour, through the ghosted skin"),
        img("fastening_under.png", "The same from below: the bare floor, and the screws that come up through it"),
        img("tail.png", "The tail pod: the XT60, the receiver's antennas and the raked video antenna"),
        img("frame.png", "The carbon skeleton"),
        img("frame_top.png", "The skeleton from above"),
        img("frame_exploded.png", "Exploded: the carbon and the prints lifted apart"),
        img("cut_sheet.png", "Carbon cut sheet"),
        img("accessories.png", "Every printed part"),
        "## Every printed part, on the bed\n",
    ]
    for a in ACC.build_all():
        parts.append(img(f"parts/{a.name}.png", f"{a.title} (`{a.name}`, {a.material}, x{a.qty})"))
    path = OUT.parent / "GALLERY.md"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def render_all() -> list[Path]:
    out = frame_renders()
    out.append(cut_sheet())
    out += accessory_renders()
    out.append(montage())
    out.append(gallery_md())
    return out
