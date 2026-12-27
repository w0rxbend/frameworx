"""Pictures of the quad: renders/ and GALLERY.md."""

from pathlib import Path

from build123d import Pos

from . import accessories as ACC
from . import fastening as FS
from . import gear as G
from . import geometry as GEO
from . import params as P
from .hardware import body
from .render import Item, render

OUT = Path(__file__).resolve().parents[2] / "exports" / "renders"


def _frame(explode: float = 0.0) -> list[Item]:
    items = []
    lift = {
        "lower_skin": -2.2,
        "web": -1.1,
        "spacer": -1.0,
        "upper_skin": 0,
        "stack_nut": 0.5,
        "stack_washer": 0.8,
        "stack_shim": 1.0,
        "standoff": 1.2,
        "deck": 2,
    }
    for name, (part, mat) in GEO.build().items():
        k = next(v for key, v in lift.items() if name.startswith(key))
        p = part.translate((0, 0, k * explode)) if explode else part
        items.append(Item(p, mat if mat in ("carbon", "steel") else "aluminium"))
    return items


LIFT = {
    "shell_top": 1.6,
    "rx_tube": 1.6,
    "light_pipe": -3.6,
    "vtx_tray": 0.6,
    "cap_cradle": 0.6,
    "cover": 2.0,
    "battery_pad": 2.6,
    "camera_cradle": 0.6,
    "hull": -3.6,
    "boot": -3.4,
    "lead_grommet": 2.6,
    "usb_plug": 1.6,
}
SCREW_LIFT = {"stack/bolt": -3.0, "stack/deck": 3.2, "motor": -1.4, "hull": -4.4}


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
        (
            [Item(p, "carbon") for n, p in GEO.parts().items() if n.startswith(("lower_skin", "web"))],
            "box_open.png",
            "iso",
            1.0,
        ),
        (_frame(20.0) + _accessories(20.0) + _screws(20.0), "frame_exploded.png", "iso", 0.8),
        ([Item(p, "shell", 0.35, False) for i in _accessories() for p in (i.part,)] + _frame(), "xray.png", "iso", 1.0),
    ]
    out = [render(items, OUT / name, view, zoom=zoom) for items, name, view, zoom in shots]
    # the tail: antennas, close up
    top = [a.part for a in ACC.assembly() if a.name == "shell_top"]
    out.append(render(full, OUT / "nose.png", "low", zoom=1.0, focus=top))
    tail = [a.part for a in ACC.assembly() if a.name == "rx_tube"]
    out.append(render(full, OUT / "tail.png", "tail", zoom=1.0, focus=tail))
    pipe = [a.part for a in ACC.assembly() if a.name == "light_pipe"]
    out.append(render(full, OUT / "light_bar.png", ((0.45, 1.0, 0.12), (0, 0, 1), False), zoom=0.6, focus=pipe))
    pod = [a.part for a in ACC.assembly() if a.name in ("cover", "boot")]
    bare = _frame() + _accessories() + _gear(False) + _screws()
    out.append(render(bare, OUT / "pod.png", "front_iso", zoom=1.0, focus=pod))
    out.append(render(bare, OUT / "boot.png", "under", zoom=1.0, focus=pod))
    return out


def cut_sheet() -> Path:
    """Every cut part as often as it is needed, as it lies on the sheet: its fibres left to right."""
    items, x = [], 0.0
    for make in GEO.PLATES.values():
        plate = make()
        solid = plate.solid()
        bb = solid.bounding_box()
        step = 1.55 * (P.WEB_H + P.T_UPPER + P.T_LOWER)  # the webs lie slanted, one beside the other
        for k in range(plate.count):
            items.append(Item(Pos(x + k * step - bb.min.X, -(bb.min.Y + bb.max.Y) / 2, 0) * solid, "carbon"))
        x += bb.size.X + (plate.count - 1) * step + 14
    return render(items, OUT / "cut_sheet.png", "top", size=(1800, 700), zoom=1.9)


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
        img("complete_rear.png", "From the rear"),
        img("nose.png", "Nose: the camera window"),
        img("light_bar.png", "The light bar under the camera window"),
        img("complete_top.png", "From above: the carbon deck sits flush with the shell"),
        img("complete_side.png", "From the side"),
        img("low.png", "Low angle"),
        img("belly.png", "From below: the carbon X in the hull's open floor, and the four landing legs"),
        img("skin.png", "No electronics: the whole skin"),
        img("xray.png", "X-ray: the carbon box inside the skin"),
        img("pod.png", "A cover with the motor's cup on its end"),
        img("boot.png", "Under a motor: its four screws stay in reach through the landing leg"),
        img("tail.png", "Tail: the video SMA, the receiver's two antenna tubes, the grille over the VTX fan"),
        img("frame.png", "The carbon box"),
        img("box_open.png", "The box without its upper skin: eight identical webs"),
        img("frame_top.png", "The skeleton from above"),
        img("frame_exploded.png", "Exploded"),
        img("cut_sheet.png", "Cut sheet, the fibres left to right"),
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
    for old in OUT.rglob("*.png"):  # the pictures of parts that are gone go too
        old.unlink()
    out = frame_renders()
    out.append(cut_sheet())
    out += accessory_renders()
    out.append(montage())
    out.append(gallery_md())
    return out
