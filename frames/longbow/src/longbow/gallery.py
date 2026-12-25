"""Pictures of the quad: renders/ and GALLERY.md."""

from pathlib import Path

from build123d import Pos

from longbow import accessories as ACC
from longbow import gear as G
from longbow import geometry as GEO
from longbow.render import Item, render

OUT = Path(__file__).resolve().parents[2] / "exports" / "renders"


def _frame(explode: float = 0.0) -> list[Item]:
    items = []
    lift = {"skin_lower": -2, "web": -1, "spacer": -1, "skin_upper": 0, "standoff": 1, "plate_top": 2}
    for name, (part, mat) in GEO.build().items():
        k = next(v for key, v in lift.items() if name.startswith(key))
        p = part.translate((0, 0, k * explode)) if explode else part
        items.append(Item(p, "carbon" if mat == "carbon" else "aluminium"))
    return items


def _accessories(explode: float = 0.0, faded: bool = False) -> list[Item]:
    items = []
    for a in ACC.assembly():
        for p in (a.part, *a.instances):
            items.append(Item(p.translate((0, 0, 3 * explode)) if explode else p, a.color, 0.35 if faded else 1.0))
    return items


def _gear(props: bool = True) -> list[Item]:
    items = []
    for name, (part, color, opacity) in G.build().items():
        if name.startswith("prop") and not props:
            continue
        items.append(Item(part, color, opacity, edges=not name.startswith("prop")))
    return items


def frame_renders() -> list[Path]:
    full = _frame() + _accessories() + _gear()
    shots = [
        (full, "hero.png", "front_iso", 1.0),
        (full, "complete_rear.png", "rear_iso", 1.0),
        (full, "complete_top.png", "top", 1.0),
        (full, "complete_side.png", "side", 1.0),
        (full, "low.png", "low", 1.0),
        (_frame() + _accessories() + _gear(False), "belly.png", "under", 1.0),
        (_frame(), "frame.png", "iso", 1.0),
        (_frame(), "frame_top.png", "top", 1.0),
        (_frame(14.0), "frame_exploded.png", "iso", 1.0),
    ]
    out = [render(items, OUT / name, view, zoom=zoom) for items, name, view, zoom in shots]
    # the tail: antennas, close up
    tail = [a for a in ACC.assembly() if a.name == "tail_trident"][0]
    out.append(render(full, OUT / "tail.png", "tail", zoom=1.0, focus=[tail.part]))
    cam = [a for a in ACC.assembly() if a.name == "camera_pod"][0]
    out.append(render(full, OUT / "nose.png", "front_iso", zoom=1.0, focus=[cam.part]))
    out.append(render(*li_ion_shot()))
    return out


def li_ion_shot() -> tuple:
    """The quad with the Li-ion block in its tray, in place of the LiPo and its pad."""
    tray = next(a for a in ACC.build_all() if a.name == "li_ion_tray")
    items = _frame() + [Item(tray.part, "accent")]
    items += [Item(p, a.color) for a in ACC.assembly() if a.name not in tray.replaces for p in (a.part, *a.instances)]
    items += [Item(p, c, o, not n.startswith("prop")) for n, (p, c, o) in G.build().items() if n != "battery"]
    return items + [Item(G.li_ion(), "battery")], OUT / "li_ion.png", "front_iso"


def cut_sheet() -> Path:
    items, x = [], 0.0
    for key, make in GEO.PLATES.items():
        plate = make()
        solid = plate.solid()
        bb = solid.bounding_box()
        copies = 1 if plate.count == 1 else min(plate.count, 8)
        for k in range(copies):
            dy = k * (bb.size.Y + 4) if key == "web" else 0
            items.append(Item(Pos(x - bb.min.X, dy - bb.min.Y, 0) * solid, "carbon"))
        x += bb.size.X + 12
    return render(items, OUT / "cut_sheet.png", "top", size=(1800, 900))


def accessory_renders() -> list[Path]:
    out = []
    base = _frame() + _gear(False)
    for a in ACC.build_all():
        out.append(
            render(
                [Item(ACC.base.lay_on_bed(a.part, a.bed), a.color)],
                OUT / "parts" / f"{a.name}.png",
                "iso",
                size=(800, 600),
            )
        )
        if a.in_assembly:
            fade = [Item(i.part, i.color, 0.35, False) for i in base]
            out.append(
                render(
                    fade + [Item(p, a.color) for p in (a.part, *a.instances)],
                    OUT / "installed" / f"{a.name}.png",
                    "front_iso",
                    size=(1000, 750),
                    focus=[a.part, *a.instances] if a.qty == 1 else None,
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
        '# Longbow 7.5" gallery\n',
        img("hero.png", "Assembled, from the front"),
        img("complete_rear.png", "From behind"),
        img("tail.png", "Tail: the video antenna SMA and two RX antennas 90° apart"),
        img("nose.png", "Nose: the 19 mm camera"),
        img("complete_top.png", "From above"),
        img("complete_side.png", "From the side"),
        img("li_ion.png", "With the 6S1P 21700 block in its tray"),
        img("low.png", "Low angle"),
        img("belly.png", "Underneath"),
        img("frame.png", "Bare carbon"),
        img("frame_top.png", "Bare carbon from above"),
        img("frame_exploded.png", "Exploded: lower skin, webs, upper skin, standoffs, battery plate"),
        img("cut_sheet.png", "Cut sheet"),
        img("accessories.png", "Every printed part"),
        "## Every part in place\n",
    ]
    for a in ACC.build_all():
        if a.in_assembly:
            parts.append(img(f"installed/{a.name}.png", a.title))
    path = OUT.parent / "GALLERY.md"
    path.write_text("\n".join(parts))
    return path


def render_all() -> list[Path]:
    out = frame_renders()
    out.append(cut_sheet())
    out += accessory_renders()
    out.append(montage())
    out.append(gallery_md())
    return out
