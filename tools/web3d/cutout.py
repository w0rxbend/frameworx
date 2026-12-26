"""Transparent hero cutout for dark page sections, drawn by the frame's own VTK renderer.

    cd frames/<slug> && xvfb-run -a uv run --frozen --no-sync python ../../tools/web3d/cutout.py \
        --cache ../../tools/web3d/.cache/<slug> --out ../../site/public/cutouts/<slug>.webp

The frame's `render()` is called with the same parts, colours and opacities as its hero shot (from
the stage-1 cache, so nothing is rebuilt), once over white and once over black. The two pictures
give the true coverage of every pixel (difference matting), so anti-aliased edges and the
see-through prop discs keep their alpha. The result is cropped to the quad and saved 1600 px wide. The
only change from the hero shot: prop discs are drawn fainter, since over a dark page they would otherwise
outshine the frame.

With `--layers DIR` it also writes two pictures that register pixel for pixel, for the microsite's Armor
Line story (a printed shell landing on its carbon skeleton):

    DIR/skeleton.webp   the frame's own parts (carbon, standoffs) and the motors
    DIR/armored.webp    the whole quad as the hero shows it, minus the prop discs, the battery, its straps and its plug

Both are drawn from the hero's camera with the same framing (every part is in the scene; the ones a layer
leaves out are fully transparent) and cropped to the same box, so one can be laid over the other.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

PROP_OPACITY = 0.08


class _V:
    __slots__ = ("X", "Y", "Z")

    def __init__(self, x, y, z):
        self.X, self.Y, self.Z = float(x), float(y), float(z)

    def to_tuple(self):
        return (self.X, self.Y, self.Z)


class _Box:
    def __init__(self, lo, hi):
        self.min, self.max = _V(*lo), _V(*hi)
        self.size = _V(*(np.asarray(hi) - np.asarray(lo)))


class CachedPart:
    """Quacks like a build123d Part as far as the frames' renderers need: tessellate, bounding_box."""

    def __init__(self, pos: np.ndarray, tri: np.ndarray):
        self.pos, self.tri = pos, tri

    def tessellate(self, *_args, **_kw):
        return [_V(*p) for p in self.pos], [tuple(int(k) for k in t) for t in self.tri]

    def bounding_box(self, *_args, **_kw):
        return _Box(self.pos.min(axis=0), self.pos.max(axis=0))


def _renderer(meta: dict):
    src = Path.cwd() / "src"
    sys.path.insert(0, str(src))
    pkg = meta["package"]
    if meta.get("engine") == "standalone":
        mod = importlib.import_module(f"{pkg}.render")
        return mod.Item, mod.render, "front_iso", 1.0
    importlib.import_module(pkg)  # configures the engine's palette
    mod = importlib.import_module("stinger.render")
    from stinger.previews import FRONT_ISO

    return mod.Item, mod.render, FRONT_ISO, 1.0


def _force_background(rgb):
    """Every vtkRenderer the frame makes from now on draws over a flat `rgb`."""
    import vtk

    base = getattr(vtk, "_web3d_renderer", vtk.vtkRenderer)
    vtk._web3d_renderer = base

    class Flat(base):
        def SetBackground(self, *_a):
            base.SetBackground(self, *rgb)

        def SetBackground2(self, *_a):
            base.SetBackground2(self, *rgb)

        def GradientBackgroundOn(self):
            base.GradientBackgroundOff(self)

    vtk.vtkRenderer = Flat


def _matte(render, items, view, zoom, tmp: Path, tag: str) -> np.ndarray:
    """RGBA (floats, straight alpha) of `items`, from one render over white and one over black."""
    from PIL import Image

    shots = {}
    for name, rgb in (("white", (1.0, 1.0, 1.0)), ("black", (0.0, 0.0, 0.0))):
        _force_background(rgb)
        png = render(items, tmp / f"{tag}-{name}.png", view, size=(2000, 1500), zoom=zoom)
        with Image.open(png) as im:
            shots[name] = np.asarray(im.convert("RGB"), dtype=np.float64) / 255.0
    w, k = shots["white"], shots["black"]
    alpha = np.clip(1.0 - (w - k).mean(axis=2), 0.0, 1.0)
    colour = np.where(alpha[..., None] > 1e-3, k / np.maximum(alpha[..., None], 1e-3), 0.0)
    return np.dstack([np.clip(colour, 0, 1), alpha])


def _crop_box(alpha: np.ndarray, pad: int = 24) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(alpha > 0.01)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, alpha.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, alpha.shape[1])
    return y0, y1, x0, x1


def _save(rgba: np.ndarray, box, width: int, out: Path) -> None:
    from PIL import Image

    y0, y1, x0, x1 = box
    img = Image.fromarray((rgba[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8), "RGBA")
    h = round(img.height * width / img.width)
    img = img.resize((width, h), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=88, method=6, exact=False)
    print(f"[web3d] cutout {out} {img.width}x{img.height}")


def _layer_of(p: dict) -> str | None:
    """Which story layer a piece belongs to: skeleton, shell, or None (left out of both)."""
    name = p["name"]
    gear = p["group"] == "gear"
    if p["color"] == "prop" or name.startswith("prop") or (gear and name.startswith("battery")):  # not battery pads
        return None
    if p["group"] != "frame" and name.startswith(("strap", "xt60_plug")):  # nothing to hold or feed without the battery
        return None
    motor = gear and p["color"] == "motor"  # not a motor pod, and not the motor's plug and wires
    if p["group"] == "frame" or motor:
        return "skeleton"
    return "shell"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--layers", type=Path, help="also write DIR/skeleton.webp and DIR/armored.webp")
    a = ap.parse_args()

    doc = json.loads((a.cache / "pieces.json").read_text())
    arrays = np.load(a.cache / "mesh.npz")
    Item, render, view, zoom = _renderer(doc["frame"])
    items, story = [], []
    for i, p in enumerate(doc["pieces"]):
        if not p["triangles"]:
            continue
        part = CachedPart(arrays[f"p{i}"].astype(np.float64), arrays[f"t{i}"])
        color = p["color"] or tuple(p["rgb"])
        opacity = p["opacity"]
        if p["color"] == "prop":  # over a dark page the hero's prop discs would drown the frame: keep a hint
            opacity = min(opacity, PROP_OPACITY)
        items.append(Item(part, color, opacity, edges=p["opacity"] >= 1.0))
        layer = _layer_of(p)
        if layer:
            story.append((layer, part, color, p["opacity"]))

    tmp = Path(tempfile.mkdtemp(prefix="web3d-cutout-"))
    rgba = _matte(render, items, view, zoom, tmp, "hero")
    _save(rgba, _crop_box(rgba[..., 3]), a.width, a.out)

    if a.layers and story:
        # every story part is in both scenes, so both share one camera; a layer's other parts are invisible
        mattes = {}
        for want in ("skeleton", "armored"):
            scene = []
            for layer, part, color, op in story:
                shown = want == "armored" or layer == "skeleton"
                scene.append(Item(part, color, op if shown else 0.0, edges=shown))
            mattes[want] = _matte(render, scene, view, zoom, tmp, want)
        box = _crop_box(np.maximum(mattes["skeleton"][..., 3], mattes["armored"][..., 3]))
        for want, m in mattes.items():
            _save(m, box, a.width, a.layers / f"{want}.webp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
