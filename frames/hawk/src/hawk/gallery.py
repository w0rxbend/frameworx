"""Hawk's gallery: every render in exports/renders/ and the captions in exports/GALLERY.md."""

from pathlib import Path

from build123d import Pos

from hawk import accessories as ACC
from hawk import gear as G
from hawk import geometry as GEO
from hawk.export import screw_solids
from hawk.render import Item, render

OUT = Path(__file__).resolve().parents[2] / "exports" / "renders"

FRAME_LIFT = {"bottom_plate": -1, "arm_": 0, "clamp_plate": 1, "standoff": 2, "top_deck": 3}
ACC_LIFT = {
    "landing_leg": -3.2,
    "belly_tub": -2.2,
    "motor_pod": 0.6,
    "arm_fairing_front": 1.2,
    "arm_fairing_rear": 1.2,
    "camera_cradle": 0.8,
    "vtx_tray": 0.8,
    "cap_cradle": 1.4,
    "fuselage_top": 2.4,
    "side_accent": 2.4,
    "battery_pad": 3.8,
    "action_shoe": 4.2,
    "tail_unit": 4.4,
}


def _frame(explode: float = 0.0) -> list[Item]:
    items = []
    for name, (part, mat) in GEO.build().items():
        k = next((v for key, v in FRAME_LIFT.items() if name.startswith(key)), 0)
        p = part.translate((0, 0, k * explode)) if explode else part
        items.append(Item(p, "carbon" if mat == "carbon" else "aluminium"))
    return items


def _accessories(explode: float = 0.0) -> list[Item]:
    items = []
    for a in ACC.assembly():
        dz = ACC_LIFT.get(a.name, 1.5) * explode
        for p in (a.part, *a.instances):
            items.append(Item(p.translate((0, 0, dz)) if explode else p, a.color))
    return items


def _hardware(color: str = "hardware") -> list[Item]:
    """Every screw that is fitted, head and shank (and nut)."""
    return [Item(part, color, edges=False) for part in screw_solids().values()]


def _gear(props: bool = True) -> list[Item]:
    items = []
    for name, (part, color, opacity) in G.build().items():
        if (name.startswith("prop") and not props) or name.startswith("motor_screws"):
            continue
        items.append(Item(part, color, opacity, edges=not name.startswith("prop")))
    return items


def frame_renders() -> list[Path]:
    full = _frame() + _accessories() + _gear() + _hardware()
    ghost = [Item(i.part, i.color, 0.22, False) for i in _accessories()]
    shots = [
        (full, "hero.png", "front_iso", 1.05),
        (full, "complete_rear.png", "rear_iso", 1.05),
        (full, "complete_top.png", "top", 1.0),
        (full, "complete_side.png", "side", 1.05),
        (full, "low.png", "low", 1.05),
        (_frame() + _accessories() + _gear(False) + _hardware(), "belly.png", "under", 1.05),
        (_frame() + _accessories() + _hardware(), "skin.png", "front_iso", 1.05),
        (ghost + _frame() + _hardware("accent"), "fastening.png", "front_iso", 1.05),
        (ghost + _frame() + _hardware("accent"), "fastening_under.png", "under", 1.05),
        (_frame(), "frame.png", "iso", 1.05),
        (_frame(), "frame_top.png", "top", 1.0),
        (_frame(13.0) + _accessories(13.0), "frame_exploded.png", "iso", 1.0),
        ([Item(i.part, i.color, 0.30, False) for i in _accessories()] + _frame(), "xray.png", "iso", 1.05),
    ]
    out = [render(items, OUT / name, view, zoom=zoom) for items, name, view, zoom in shots]
    tail = [a.part for a in ACC.assembly() if a.name == "tail_unit"]
    out.append(render(full, OUT / "tail.png", "tail", zoom=1.1, focus=tail))
    body = [a.part for a in ACC.assembly() if a.name == "fuselage_top"]
    out.append(render(full, OUT / "nose.png", "low", zoom=1.15, focus=body))
    return out


def cut_sheet() -> Path:
    items, x = [], 0.0
    for make in GEO.PLATES.values():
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
    out = []
    for a in ACC.build_all():
        out.append(
            render(
                [Item(ACC.base.lay_on_bed(a.part, a.bed), a.color)],
                OUT / "parts" / f"{a.name}.png",
                "iso",
                size=(700, 525),
            )
        )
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
        '# Hawk 7" gallery\n',
        img("hero.png", "Assembled, from the front"),
        img("complete_rear.png", "From behind: the tail pod with the GPS and the SMA"),
        img("nose.png", "The nose: the camera window under the action-camera pad"),
        img("complete_top.png", "From above: the deadcat stance, front arms swept wide"),
        img("complete_side.png", "From the side"),
        img("low.png", "A low angle"),
        img("belly.png", "From below: the belly tub, the six hull screws and the four arched skis"),
        img("skin.png", "Without the electronics: the titanium-silver studio shell"),
        img("xray.png", "Through the shell: the 8 mm sandwich skeleton inside"),
        img("fastening.png", "Every screw, in teal, through the ghosted studio shell"),
        img("fastening_under.png", "The same from below: the hull screws, the cradle screws, the motor screws"),
        img("tail.png", "The tail: the GPS pod and the 35-deg SMA"),
        img("frame.png", "The carbon skeleton"),
        img("frame_top.png", "The skeleton from above: two front arms, two rear arms"),
        img("frame_exploded.png", "Exploded: carbon sandwich and studio shell lifted apart"),
        img("cut_sheet.png", "The carbon cut sheet"),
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
