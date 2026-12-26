"""Pictures of the quad: renders/ and GALLERY.md."""

from pathlib import Path

from build123d import Pos

from swift import accessories as ACC
from swift import fastening as FS
from swift import gear as G
from swift import geometry as GEO
from swift.hardware import body
from swift.render import Item, render

OUT = Path(__file__).resolve().parents[2] / "exports" / "renders"


def _frame(explode: float = 0.0) -> list[Item]:
    items = []
    lift = {"plate": 0, "stack_nut": 0.5, "stack_washer": 0.8, "stack_shim": 1.0, "standoff": 1.2, "deck": 2}
    for name, (part, mat) in GEO.build().items():
        k = next(v for key, v in lift.items() if name.startswith(key))
        p = part.translate((0, 0, k * explode)) if explode else part
        items.append(Item(p, mat if mat in ("carbon", "steel") else "aluminium"))
    return items


LIFT = {
    "shell_top": 1.6,
    "rx_tube": 1.6,
    "vtx_tray": 0.6,
    "cap_cradle": 0.6,
    "sleeve_top_a": 1.0,
    "sleeve_top_b": 1.0,
    "pod_top": 1.0,
    "battery_pad": 2.6,
    "camera_cradle": 0.6,
    "shell_belly": -1.6,
    "sleeve_bottom_a": -1.0,
    "sleeve_bottom_b": -1.0,
    "pod_foot": -1.0,
    "leg": -1.8,
    "light_pipe": 1.6,
    "belly_pad": -2.6,
    "lead_grommet": 2.6,
    "usb_plug": 1.6,
}
SCREW_LIFT = {"stack/bolt": -1.4, "stack/deck": 3.2, "motor": -2.6, "cup": 1.6, "leg": -2.6, "belly": -2.2}


def _screws(explode: float = 0.0) -> list[Item]:
    """Every screw that is fitted (one motor pattern, not both)."""
    items = []
    for s in FS.screws():
        if not s.alt:
            k = next((v for key, v in SCREW_LIFT.items() if s.name.startswith(key)), -0.6 if s.axis[2] > 0 else 0.6)
            items.append(Item(body(s).translate((0, 0, k * explode)) if explode else body(s), "steel"))
    return items


def _accessories(explode: float = 0.0, faded: bool = False) -> list[Item]:
    items = []
    for a in ACC.assembly():
        dz = LIFT.get(a.name, 1.0) * explode
        for p in (a.part, *a.instances):
            alpha = 0.7 if a.color == "clear" else 1.0
            items.append(Item(p.translate((0, 0, dz)) if explode else p, a.color, 0.35 if faded else alpha))
    return items


def _gear(props: bool = True) -> list[Item]:
    items = []
    for name, (part, color, opacity) in G.build().items():
        if name.startswith("prop") and not props:
            continue
        items.append(Item(part, color, opacity, edges=not name.startswith("prop")))
    return items


def frame_renders() -> list[Path]:
    full = _frame() + _accessories() + _gear() + _screws()
    shots = [
        (full, "hero.png", "front_iso", 1.0),
        (full, "complete_rear.png", "rear_iso", 1.0),
        (full, "complete_top.png", "top", 1.0),
        (full, "complete_side.png", "side", 1.0),
        (full, "low.png", "low", 1.0),
        (_frame() + _accessories() + _gear(False) + _screws(), "belly.png", "under", 1.0),
        (_frame() + _accessories(), "skin.png", "front_iso", 1.0),
        (_frame(), "frame.png", "iso", 1.0),
        (_frame(), "frame_top.png", "top", 1.0),
        (_frame(14.0) + _accessories(14.0) + _screws(14.0), "frame_exploded.png", "iso", 1.0),
        ([Item(p, "shell", 0.35, False) for i in _accessories() for p in (i.part,)] + _frame(), "xray.png", "iso", 1.0),
    ]
    out = [render(items, OUT / name, view, zoom=zoom) for items, name, view, zoom in shots]
    # the tail: antennas, close up
    top = [a.part for a in ACC.assembly() if a.name == "shell_top"]
    out.append(render(full, OUT / "nose.png", "low", zoom=1.0, focus=top))
    tail = [a.part for a in ACC.assembly() if a.name == "rx_tube"]
    out.append(render(full, OUT / "tail.png", "tail", zoom=1.0, focus=tail))
    pipe = [a.part for a in ACC.assembly() if a.name == "light_pipe"]
    out.append(render(full, OUT / "light_bar.png", ((0.45, 1.0, 0.12), (0, 0, 1), False), zoom=1.6, focus=pipe))
    pod = [a.part for a in ACC.assembly() if a.name in ("pod_top", "pod_foot", "leg")]
    bare = _frame() + _accessories() + _gear(False) + _screws()
    out.append(render(bare, OUT / "pod.png", "front_iso", zoom=1.0, focus=pod))
    out.append(render(bare, OUT / "foot.png", "under", zoom=1.0, focus=pod))
    return out


def cut_sheet() -> Path:
    items, x = [], 0.0
    for make in GEO.PLATES.values():
        plate = make()
        solid = plate.solid()
        bb = solid.bounding_box()
        copies = 1 if plate.count == 1 else min(plate.count, 8)
        for k in range(copies):
            dy = k * (bb.size.Y + 6)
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
        '# Swift 7" gallery\n',
        img("hero.png", "Assembled, from the front"),
        img("complete_rear.png", "From behind"),
        img("nose.png", "The nose: the camera window"),
        img("light_bar.png", "The light bar under the camera window"),
        img("complete_top.png", "From above: the carbon deck flush with the shell"),
        img("complete_side.png", "From the side"),
        img("low.png", "Low angle"),
        img("belly.png", "From below: the belly and the four landing legs"),
        img("skin.png", "Without the electronics: the whole skin"),
        img("xray.png", "Through the skin: the carbon skeleton inside"),
        img("pod.png", "A motor's cup, foot and landing leg"),
        img("tail.png", "The tail: the video antenna's SMA, the receiver's two antenna tubes, the VTX fan's grille"),
        img("frame.png", "The carbon skeleton"),
        img("frame_top.png", "The skeleton from above"),
        img("frame_exploded.png", "Exploded: the skin lifted up and down from the parting line"),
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
