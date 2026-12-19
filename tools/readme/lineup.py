"""Draw the README's pictures: the lineup contact sheet and one table thumbnail per frame.

    cd frames/dart && uv run --frozen python ../../tools/readme/lineup.py      # any frame venv has Pillow
    uv run --no-project --with pillow python tools/readme/lineup.py           # or bring your own

Writes assets/lineup.webp (every frame on one dark sheet, grouped by line), assets/thumbs/<slug>.webp
(a light card per frame for the README table) and assets/armor.webp (Griffin 7" twice: bare carbon, then
armored). Each frame is its hero shot: the transparent cutout the microsite uses
(site/public/cutouts/<slug>.webp, made by tools/web3d from the frame's own hero render) when it exists,
otherwise the frame's own exports/renders/hero.png on a white card. The armor picture uses the two story
layers tools/web3d renders for the Armor Line (site/public/cutouts/layers/<slug>/), same camera, same crop.

Type is Inter and JetBrains Mono from the site's node_modules when they are installed (`npm ci` in site/),
otherwise DejaVu, otherwise Pillow's own font. Names, order and numbers come from readme_data.py, the same
module the README table generator uses.
"""

from __future__ import annotations

import argparse
import contextlib
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - a message beats a traceback
    sys.exit("lineup.py needs Pillow: run it from a frame venv or with `uv run --with pillow`")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from readme_data import ROOT, TIGER_NOTE, Frame, Stats, by_line, load_frames, number_word, stats

INK = (10, 10, 11)
TILE = (22, 22, 25)
PAPER = (245, 245, 247)
WHITE = (255, 255, 255)
SNOW = (245, 245, 247)
MUTE = (134, 134, 139)
ORANGE = (255, 106, 19)
AMBER = (245, 158, 11)  # the Armor Line's colour on the microsite

FONT_DIRS = [
    ROOT / "site/node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
    ROOT / "site/node_modules/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2",
]
FALLBACK_SANS = ["/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FALLBACK_MONO = ["/usr/share/fonts/TTF/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]


# ------------------------------------------------------------------------------------------------ type


class Fonts:
    def __init__(self, sans: Path | None, mono: Path | None):
        self.sans, self.mono = sans, mono
        self._cache: dict = {}

    def get(self, kind: str, size: int, weight: int = 400) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        key = (kind, size, weight)
        if key not in self._cache:
            path = self.sans if kind == "sans" else self.mono
            fallbacks = FALLBACK_SANS if kind == "sans" else FALLBACK_MONO
            font = None
            for candidate in [path, *map(Path, fallbacks)]:
                if candidate and candidate.exists():
                    try:
                        font = ImageFont.truetype(str(candidate), size)
                    except OSError:
                        continue
                    with contextlib.suppress(OSError, ValueError):  # a static font is the weight it is
                        font.set_variation_by_axes([weight])
                    break
            self._cache[key] = font or ImageFont.load_default(size)
        return self._cache[key]


def text(draw: ImageDraw.ImageDraw, xy, s: str, font, fill, tracking: float = 0.0, anchor: str = "ls") -> float:
    """Draw s with letter-spacing (em) from a baseline-left (or baseline-right with anchor 'rs') point."""
    x, y = xy
    size = getattr(font, "size", 16)
    width = font.getlength(s) + tracking * size * max(len(s) - 1, 0)
    if anchor == "rs":
        x -= width
    if not tracking:
        draw.text((x, y), s, font=font, fill=fill, anchor="ls")
        return width
    for i, ch in enumerate(s):
        draw.text((x + font.getlength(s[:i]) + i * tracking * size, y), ch, font=font, fill=fill, anchor="ls")
    return width


# ----------------------------------------------------------------------------------------------- shapes


def rounded_mask(size: tuple[int, int], radius: int, scale: int = 4) -> Image.Image:
    """An anti-aliased rounded-rectangle alpha mask (drawn big, then shrunk)."""
    w, h = size
    big = Image.new("L", (w * scale, h * scale), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * scale - 1, h * scale - 1), radius * scale, fill=255)
    return big.resize(size, Image.Resampling.LANCZOS)


def glow(size: tuple[int, int], colour: tuple[int, int, int], strength: float) -> Image.Image:
    """A soft elliptical glow of `colour`, transparent at the edges."""
    g = Image.radial_gradient("L").resize(size, Image.Resampling.BICUBIC)  # 0 in the middle, 255 outside
    alpha = g.point(lambda v: int(max(0.0, 1.0 - v / 200.0) ** 1.6 * 255 * strength))
    layer = Image.new("RGBA", size, (*colour, 0))
    layer.putalpha(alpha)
    return layer


def hex_rgb(value: str, default=ORANGE) -> tuple[int, int, int]:
    try:
        v = value.lstrip("#")
        return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
    except (AttributeError, ValueError, IndexError):
        return default


# ----------------------------------------------------------------------------------------------- source


def cutout(frame: Frame) -> Image.Image | None:
    p = ROOT / "site/public/cutouts" / f"{frame.slug}.webp"
    if not p.exists():
        return None
    im = Image.open(p).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    return im.crop(box) if box else im


def hero(frame: Frame) -> Image.Image | None:
    p = frame.dir / frame.meta.get("hero", "exports/renders/hero.png")
    if not p.exists():
        return None
    im = Image.open(p).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, WHITE)).convert("L").point(lambda v: 255 if v > 6 else 0)
    box = diff.getbbox()
    return im.crop(box).convert("RGBA") if box else im.convert("RGBA")


def fit(im: Image.Image, box: tuple[int, int]) -> Image.Image:
    w, h = box
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.Resampling.LANCZOS)


def picture(frame: Frame, source: str) -> tuple[Image.Image | None, str]:
    if source in ("auto", "cutout"):
        im = cutout(frame)
        if im is not None or source == "cutout":
            return im, "cutout"
    return hero(frame), "hero"


# ------------------------------------------------------------------------------------------------ sheet

COLS = 5
W = 2400
MARGIN = 96
GAP = 32
TILE_W = (W - 2 * MARGIN - (COLS - 1) * GAP) // COLS
IMG_H = 262
TILE_H = IMG_H + 116


def tile(frame: Frame, fonts: Fonts, source: str) -> Image.Image:
    accent = hex_rgb(frame.meta.get("accent", ""))
    t = Image.new("RGBA", (TILE_W, TILE_H), (*TILE, 255))
    t.alpha_composite(glow((int(TILE_W * 1.1), int(IMG_H * 1.15)), accent, 0.30), (int(-TILE_W * 0.05), 0))
    im, kind = picture(frame, source)
    if im is not None:
        if kind == "hero":  # a white render: give it its own inset card
            card = Image.new("RGBA", (TILE_W - 40, IMG_H - 28), (*WHITE, 255))
            pic = fit(im, (card.width - 24, card.height - 24))
            card.alpha_composite(pic, ((card.width - pic.width) // 2, (card.height - pic.height) // 2))
            card.putalpha(rounded_mask(card.size, 18))
            t.alpha_composite(card, (20, 20))
        else:
            pic = fit(im, (TILE_W - 36, IMG_H - 30))
            t.alpha_composite(pic, ((TILE_W - pic.width) // 2, 22 + (IMG_H - 30 - pic.height) // 2))
    d = ImageDraw.Draw(t)
    y = IMG_H + 52
    d.ellipse((28, y - 23, 42, y - 9), fill=accent)
    text(d, (56, y), frame.meta.get("name", frame.slug), fonts.get("sans", 40, 650), SNOW, tracking=-0.015)
    sub = [frame.meta.get("size_label", "")]
    wb = frame.meta.get("wheelbase_mm")
    if isinstance(wb, int | float):
        sub.append(f"{wb:g} mm")
    text(d, (57, y + 40), " \u00b7 ".join(s for s in sub if s), fonts.get("mono", 25, 400), MUTE)
    t.putalpha(ImageChops.multiply(t.getchannel("A"), rounded_mask(t.size, 26)))
    ImageDraw.Draw(t).rounded_rectangle((0, 0, TILE_W - 1, TILE_H - 1), 26, outline=(255, 255, 255, 18), width=2)
    return t


def note_card(size: tuple[int, int], fonts: Fonts, title: str, body: str) -> Image.Image:
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), 26, outline=(255, 255, 255, 30), width=2)
    font = fonts.get("sans", 27, 450)
    lines = wrap(body, font, size[0] - 76)
    y = (size[1] - 52 - 37 * len(lines)) // 2 + 34
    text(d, (38, y), title, fonts.get("mono", 22, 500), ORANGE, tracking=0.14)
    y += 52
    for line in lines:
        text(d, (38, y), line, font, (200, 200, 205))
        y += 37
    return c


def stats_card(size: tuple[int, int], fonts: Fonts, st: Stats) -> Image.Image:
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), 26, outline=(255, 255, 255, 30), width=2)
    text(d, (38, 64), "THE RECEIPTS", fonts.get("mono", 22, 500), ORANGE, tracking=0.14)
    cells = [
        (f"{st.tests:,}", "tests"),
        (f"{st.frame_checks:,}", "frame checks"),
        (f"{st.printed_parts:,}", "printed parts"),
        (f"{st.export_files:,}", "generated files"),
    ]
    if size[0] < 2 * TILE_W:  # one tile wide: a list, number then label on one baseline
        top = 96
        rh = (size[1] - top - 30) / len(cells)
        for i, (num, label) in enumerate(cells):
            base = top + rh * (i + 0.78)
            w = text(d, (38, base), num, fonts.get("sans", 54, 750), SNOW, tracking=-0.03)
            text(d, (38 + w + 14, base), label, fonts.get("sans", 27, 500), MUTE)
        return c
    cols = 2 if size[0] < 3 * TILE_W else 4
    cw = (size[0] - 80) / cols
    rows = (len(cells) + cols - 1) // cols
    top = 30 if rows == 1 else 84  # two rows: start below the title
    rh = (size[1] - top - 30) / rows
    for i, (num, label) in enumerate(cells):
        cx = 40 + (i % cols) * cw
        cy = top + (i // cols) * rh
        text(d, (cx, cy + rh * 0.58), num, fonts.get("sans", 72, 750), SNOW, tracking=-0.03)
        text(d, (cx + 2, cy + rh * 0.58 + 42), label, fonts.get("sans", 27, 500), MUTE)
    return c


def sheet(frames: list[Frame], fonts: Fonts, source: str) -> Image.Image:
    st = stats(frames)
    groups = by_line(frames)
    row_heights = []
    for _, fs in groups:
        rows = (len(fs) + COLS - 1) // COLS
        row_heights.append(78 + rows * TILE_H + (rows - 1) * GAP)
    header = 250
    band = 0 if groups and len(groups[-1][1]) % COLS else TILE_H + 64  # no free tile at the end: a band of its own
    h = header + sum(row_heights) + (len(groups) - 1) * 64 + band + MARGIN
    im = Image.new("RGBA", (W, h), (*INK, 255))
    im.alpha_composite(glow((1800, 900), ORANGE, 0.10), (W - 1500, -420))
    d = ImageDraw.Draw(im)

    # header: wordmark left, the count right
    wm = fonts.get("sans", 96, 800)
    x = MARGIN - 4 + text(d, (MARGIN - 4, 150), "framewor", wm, SNOW, tracking=-0.045)
    text(d, (x - 0.045 * 96 + 0.5, 150), "x", wm, ORANGE)
    text(d, (MARGIN, 210), "Code in. Carbon out.", fonts.get("sans", 38, 600), MUTE, tracking=-0.01)
    text(d, (W - MARGIN, 112), "THE LINEUP", fonts.get("mono", 24, 500), ORANGE, tracking=0.14, anchor="rs")
    count = f"{number_word(st.frames).capitalize()} frames, {number_word(st.lines)} lines"
    text(d, (W - MARGIN, 172), count, fonts.get("sans", 50, 700), SNOW, tracking=-0.02, anchor="rs")
    text(d, (W - MARGIN, 214), "Every one of them a Python package", fonts.get("sans", 30, 500), MUTE, anchor="rs")

    y = header
    has_tiger_beetle = any(f.meta.get("name", "").lower().startswith("tiger beetle") for f in frames)
    stats_placed = False
    for gi, (line, fs) in enumerate(groups):
        lx = MARGIN + text(d, (MARGIN, y + 46), line.name, fonts.get("sans", 44, 700), SNOW, tracking=-0.02)
        text(d, (lx + 22, y + 46), line.short, fonts.get("sans", 30, 500), MUTE)
        text(d, (W - MARGIN, y + 46), f"{len(fs):02d}", fonts.get("mono", 26, 500), MUTE, anchor="rs")
        ty = y + 78
        for i, f in enumerate(fs):
            r, c = divmod(i, COLS)
            im.alpha_composite(tile(f, fonts, source), (MARGIN + c * (TILE_W + GAP), ty + r * (TILE_H + GAP)))
        free = (-len(fs)) % COLS
        if free:
            r = (len(fs) - 1) // COLS
            fx = MARGIN + (COLS - free) * (TILE_W + GAP)
            size = (free * TILE_W + (free - 1) * GAP, TILE_H)
            card = None
            if line.key == "tiger" and has_tiger_beetle:
                body = f"Tiger Beetle 7\" is a measured reconstruction, traced from the owner's own parts. {TIGER_NOTE}"
                card = note_card(size, fonts, "HONEST LABEL", body)
            elif not stats_placed and gi == len(groups) - 1:
                card, stats_placed = stats_card(size, fonts, st), True
            if card is not None:
                im.alpha_composite(card, (fx, ty + r * (TILE_H + GAP)))
        y += row_heights[gi] + 64
    if not stats_placed:
        im.alpha_composite(stats_card((W - 2 * MARGIN, TILE_H), fonts, st), (MARGIN, y))

    im.putalpha(ImageChops.multiply(im.getchannel("A"), rounded_mask(im.size, 48)))
    return im


def wrap(s: str, font, max_width: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and font.getlength(trial) > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return [*lines, cur] if cur else lines


# ------------------------------------------------------------------------------------------------ armor

ARMOR_W, ARMOR_H = 2400, 1060
ARMOR_STORY = "griffin"  # the captions below are true of it: a sandwich frame with arms that unbolt


def layer(frame: Frame, name: str) -> Image.Image | None:
    p = ROOT / "site/public/cutouts/layers" / frame.slug / f"{name}.webp"
    return Image.open(p).convert("RGBA") if p.exists() else None


def armor_story(frames: list[Frame], fonts: Fonts) -> Image.Image | None:
    """ARMOR_STORY twice, from the same camera with the same crop: bare carbon on the left, armored on the right."""
    frame = next((f for f in frames if f.slug == ARMOR_STORY), None)
    if frame is None:
        return None
    skeleton, armored = layer(frame, "skeleton"), layer(frame, "armored")
    if skeleton is None or armored is None or skeleton.size != armored.size:
        return None
    # one crop box for both (the union of what each shows), so the armor sits exactly on its skeleton
    boxes = [pic.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox() for pic in (skeleton, armored)]
    boxes = [b for b in boxes if b] or [(0, 0, *skeleton.size)]
    crop = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))

    accent = hex_rgb(frame.meta.get("accent", ""), AMBER)
    im = Image.new("RGBA", (ARMOR_W, ARMOR_H), (*INK, 255))
    half = ARMOR_W // 2
    im.alpha_composite(glow((1500, 1000), (120, 130, 150), 0.16), (half - 1300, 120))
    im.alpha_composite(glow((1500, 1000), accent, 0.20), (half - 200, 120))
    d = ImageDraw.Draw(im)

    text(d, (MARGIN, 118), "THE ARMOR LINE", fonts.get("mono", 26, 500), AMBER, tracking=0.14)
    text(d, (MARGIN, 196), "Thick carbon underneath. Printed armor on top.", fonts.get("sans", 64, 750), SNOW, -0.025)
    n = sum(1 for f in frames if f.meta.get("collection") == "armor")
    count = f"{number_word(n).capitalize()} frames, one template, {number_word(n)} personalities"
    text(d, (MARGIN, 254), count, fonts.get("sans", 38, 500), MUTE, tracking=-0.01)
    name = f"{frame.meta.get('name', frame.slug)} {frame.meta.get('size_label', '')}".strip()
    text(d, (ARMOR_W - MARGIN, 118), f"{name}, same camera, same crop", fonts.get("mono", 26, 400), MUTE, 0.04, "rs")

    box = (half - MARGIN - 48, ARMOR_H - 300 - 160)
    sides = (
        (skeleton, "THE SKELETON", "Carbon, cut flat. Arms you can unbolt.", MUTE),
        (armored, "THE ARMOR", "Printed over it. Crack it, reprint it.", accent),
    )
    for i, (pic, label, caption, colour) in enumerate(sides):
        x0 = MARGIN + i * (half - MARGIN + 48)
        fitted = fit(pic.crop(crop), box)
        im.alpha_composite(fitted, (x0 + (box[0] - fitted.width) // 2, 300 + (box[1] - fitted.height) // 2))
        base = ARMOR_H - 96
        text(d, (x0, base - 52), label, fonts.get("mono", 26, 500), colour, tracking=0.14)
        text(d, (x0, base), caption, fonts.get("sans", 40, 600), SNOW, tracking=-0.01)

    # the seam between the two: a faint rule (drawn on its own layer so it blends) and an amber arrow head
    seam = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(seam).line((half, 330, half, ARMOR_H - 170), fill=(255, 255, 255, 40), width=2)
    im.alpha_composite(seam)
    ImageDraw.Draw(im).polygon([(half - 16, 600), (half + 18, 620), (half - 16, 640)], fill=AMBER)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), rounded_mask(im.size, 48)))
    return im


# ----------------------------------------------------------------------------------------------- thumbs

THUMB = (480, 300)


def thumb(frame: Frame, source: str) -> Image.Image:
    card = Image.new("RGBA", THUMB, (*PAPER, 255))
    im, kind = picture(frame, source)
    if im is not None:
        if kind == "hero":
            card = Image.new("RGBA", THUMB, (*WHITE, 255))
        pic = fit(im, (THUMB[0] - 36, THUMB[1] - 32))
        card.alpha_composite(pic, ((THUMB[0] - pic.width) // 2, (THUMB[1] - pic.height) // 2))
    card.putalpha(rounded_mask(THUMB, 22))
    return card


# ------------------------------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "assets", help="output folder (default: assets/)")
    ap.add_argument("--source", choices=("auto", "cutout", "hero"), default="auto", help="which picture per frame")
    ap.add_argument("--quality", type=int, default=90, help="WebP quality of the sheet (default 90)")
    ap.add_argument("--sans", type=Path, default=FONT_DIRS[0], help="sans font file (Inter variable)")
    ap.add_argument("--mono", type=Path, default=FONT_DIRS[1], help="mono font file (JetBrains Mono variable)")
    ap.add_argument("--no-sheet", action="store_true", help="skip the lineup sheet")
    ap.add_argument("--no-thumbs", action="store_true", help="skip the thumbnails")
    ap.add_argument("--no-armor", action="store_true", help="skip the Armor Line picture")
    args = ap.parse_args(argv)

    frames = load_frames()
    fonts = Fonts(args.sans, args.mono)
    args.out.mkdir(parents=True, exist_ok=True)

    def shown(p: Path) -> Path:
        return p.relative_to(ROOT) if p.is_relative_to(ROOT) else p

    missing = [f.slug for f in frames if picture(f, args.source)[0] is None]
    if missing:
        print(f"warning: no picture for {', '.join(missing)}", file=sys.stderr)
    if not args.no_sheet:
        out = args.out / "lineup.webp"
        sheet(frames, fonts, args.source).save(out, "WEBP", quality=args.quality, method=6)
        print(f"{shown(out)}: {out.stat().st_size / 1e6:.2f} MB")
    if not args.no_armor:
        story = armor_story(frames, fonts)
        if story is None:
            print(f"warning: no story layers for {ARMOR_STORY}; assets/armor.webp left as it was", file=sys.stderr)
        else:
            out = args.out / "armor.webp"
            story.save(out, "WEBP", quality=args.quality, method=6)
            print(f"{shown(out)}: {out.stat().st_size / 1e6:.2f} MB")
    if not args.no_thumbs:
        folder = args.out / "thumbs"
        folder.mkdir(exist_ok=True)
        total = 0
        for f in frames:
            p = folder / f"{f.slug}.webp"
            thumb(f, args.source).save(p, "WEBP", quality=86, method=6)
            total += p.stat().st_size
        print(f"{shown(folder)}: {len(frames)} thumbnails, {total / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
