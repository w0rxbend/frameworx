"""Capture the complete, coloured assembly a frame draws for its own hero render.

Nothing is re-modelled here. Every frame already lists its assembled quad as `Item(part, colour,
opacity)` for its VTK pictures. This module swaps the frame's `render()` for a recorder, lets the
frame's own gallery code run through its overview shots (no pixels are drawn), and keeps two of
them: `hero` (the complete quad) and `frame_exploded` (the frame's own exploded view, which says
how far each layer of the frame lifts). A stable name for every part comes from the frame's own
builders (geometry / gear / accessories), matched by object identity.

Runs inside the frame's own virtual environment (cwd = frames/<slug>).
"""

from __future__ import annotations

import functools
import importlib
import json
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


class _Stop(Exception):
    pass


@dataclass
class Piece:
    """One part of the assembly, as the hero render shows it."""

    name: str
    part: object  # build123d Part / Solid / Compound
    color: str  # palette key ("" when the frame passed a raw RGB tuple)
    rgb: tuple[float, float, float]
    opacity: float
    group: str = ""  # where the name came from: frame, gear, accessory, extra
    material: str = ""  # material note from the frame (carbon, aluminium, "TPU 95A", "PETG", ...)
    lift: float | None = None  # mm, from the frame's own exploded view (None: the frame does not move it)
    tags: dict = field(default_factory=dict)


class _Recorder:
    """Stands in for render(): remembers the items of every shot, draws nothing."""

    def __init__(self, stop_at=("cut_sheet",)):
        self.shots: dict[str, list] = {}
        self.stop_at = stop_at

    def __call__(self, items, png, *args, **kwargs):
        png = Path(png)
        if png.parent.name in ("parts", "installed") or png.stem.startswith("_tile_") or png.stem in self.stop_at:
            raise _Stop
        self.shots.setdefault(png.stem, list(items))
        return png


def _cache_zero_arg(module, names):
    """Make the frame's no-argument builders return the same objects on every call, so parts can be
    matched by identity. Builders that are already cached are left alone."""
    for n in names:
        fn = getattr(module, n, None)
        if fn is None or not callable(fn) or hasattr(fn, "cache_info"):
            continue
        setattr(module, n, functools.lru_cache(maxsize=None)(fn))


def _cache_by_args(module, names):
    for n in names:
        fn = getattr(module, n, None)
        if fn is None or not callable(fn) or hasattr(fn, "cache_info"):
            continue
        memo = {}

        def wrapped(*a, _fn=fn, _memo=memo, **k):
            key = (repr(a), repr(sorted(k.items())))
            if key not in _memo:
                _memo[key] = _fn(*a, **k)
            return _memo[key]

        setattr(module, n, wrapped)


def _add_accessories(names, assembly):
    for a in assembly:
        copies = (a.part, *a.instances)
        for i, p in enumerate(copies):
            nm = a.name if len(copies) == 1 else f"{a.name}_{i + 1}"
            names.setdefault(id(p), (nm, "accessory", str(getattr(a, "material", "") or "")))


# --------------------------------------------------------------------------------------------- standalone


def _standalone(pkg: str):
    """Frames with their own gallery.py / render.py (Item, PALETTE)."""
    gallery = importlib.import_module(f"{pkg}.gallery")
    render = importlib.import_module(f"{pkg}.render")
    GEO = importlib.import_module(f"{pkg}.geometry")
    G = importlib.import_module(f"{pkg}.gear")
    ACC = importlib.import_module(f"{pkg}.accessories")
    _cache_zero_arg(GEO, ("build", "parts"))
    _cache_zero_arg(G, ("build", "lollipop"))
    _cache_zero_arg(ACC, ("build_all", "assembly"))

    names: dict[int, tuple[str, str, str]] = {}  # id(part) -> (name, group, material)
    if hasattr(GEO, "build"):
        for n, (p, mat) in GEO.build().items():
            names[id(p)] = (n, "frame", str(mat))
    if hasattr(GEO, "parts"):
        for n, p in GEO.parts().items():
            names.setdefault(id(p), (n, "frame", ""))
    for n, (p, _c, _o) in G.build().items():
        names.setdefault(id(p), (n, "gear", ""))
    if hasattr(G, "lollipop"):
        names.setdefault(id(G.lollipop()), ("vtx_antenna", "gear", ""))
    _add_accessories(names, ACC.assembly())

    rec = _Recorder()
    gallery.render = rec
    gallery.OUT = Path(tempfile.mkdtemp(prefix="web3d-"))
    try:
        gallery.frame_renders()
    except _Stop:
        pass
    return rec.shots, names, dict(render.PALETTE)


# --------------------------------------------------------------------------------------------- engine


def _engine(pkg: str):
    """Frames built by the Stinger engine (stinger itself and its siblings)."""
    importlib.import_module(pkg)  # configures the engine; must come first
    if pkg == "tigerbeetle":  # the reconstruction has its own frame, gear and previews on the engine's renderer
        mods = ("tigerbeetle.previews", "tigerbeetle.frame", "tigerbeetle.equipment", "tigerbeetle.accessories")
    else:
        mods = ("stinger.previews", "stinger.frame", "stinger.equipment", "stinger.accessories")
    previews, F, E, A = (importlib.import_module(m) for m in mods)
    from stinger import design

    _cache_zero_arg(F, ("build", "parts"))
    _cache_zero_arg(E, ("build",))
    _cache_zero_arg(A, ("build_all", "assembly"))
    _cache_by_args(E, ("prop",))

    names: dict[int, tuple[str, str, str]] = {}
    for n, (p, mat) in F.build().items():
        names[id(p)] = (n, "frame", str(mat))
    for n, (p, _c, _o) in E.build().items():
        names.setdefault(id(p), (n, "gear", ""))
    motors = F.motors() if hasattr(F, "motors") else importlib.import_module("stinger.params").MOTORS
    for q, xy in motors.items():
        names.setdefault(id(E.prop(xy)), (f"prop_{q}", "gear", ""))
    _add_accessories(names, A.assembly())

    rec = _Recorder()
    previews.render = rec
    try:
        previews.render_all(Path(tempfile.mkdtemp(prefix="web3d-")))
    except _Stop:
        pass
    return rec.shots, names, dict(design.colors())


# --------------------------------------------------------------------------------------------- lift


def _bb(part):
    b = part.bounding_box()
    return (b.min.X, b.max.X, b.min.Y, b.max.Y, b.min.Z, b.max.Z)


def _lifts(hero, exploded) -> dict[int, float]:
    """How far the frame's own exploded view moves each hero part, in mm along Z.

    The exploded shot holds translated copies of some of the hero's parts, in the same order the
    frame built them. A copy is matched to the next unused hero part with the same footprint (X/Y
    extent), the same height and the same colour."""
    out: dict[int, float] = {}
    boxes = [(it, _bb(it.part)) for it in hero]
    used: set[int] = set()
    start = 0
    for ex in exploded:
        e = _bb(ex.part)
        for k in list(range(start, len(boxes))) + list(range(0, start)):
            it, h = boxes[k]
            if k in used or it.color != ex.color:
                continue
            same = all(abs(a - b) < 1e-3 for a, b in zip(e[:4], h[:4], strict=True))
            if same and abs((e[5] - e[4]) - (h[5] - h[4])) < 1e-3:
                out[id(it.part)] = round(e[4] - h[4], 4)
                used.add(k)
                start = k + 1
                break
    return out


# --------------------------------------------------------------------------------------------- public


def capture(frame_dir: Path) -> tuple[dict, list[Piece], dict]:
    meta = json.loads((frame_dir / "frame.json").read_text())
    pkg = meta["package"]
    src = frame_dir / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    if meta.get("engine") == "standalone":
        shots, names, palette = _standalone(pkg)
    else:
        shots, names, palette = _engine(pkg)
    if "hero" not in shots:
        raise RuntimeError(f"{meta['slug']}: the gallery never rendered its hero (shots: {sorted(shots)})")
    items = shots["hero"]
    lift = _lifts(items, shots.get("frame_exploded", []))

    pieces: list[Piece] = []
    used: dict[str, int] = {}
    for it in items:
        key = it.color if isinstance(it.color, str) else ""
        rgb = tuple(float(c) for c in (palette[key] if key else it.color))
        name, group, material = names.get(id(it.part), ("", "extra", ""))
        if not name:
            name = getattr(it.part, "label", "") or key or "part"
        base = "".join(ch if ch.isalnum() else "_" for ch in name.lower()).strip("_") or "part"
        used[base] = used.get(base, 0) + 1
        pieces.append(Piece(base, it.part, key, rgb, float(it.opacity), group, material, lift.get(id(it.part))))
    counts: dict[str, int] = {}
    for p in pieces:  # every node name unique: a second "prop" makes prop_1 and prop_2
        if used[p.name] > 1:
            counts[p.name] = counts.get(p.name, 0) + 1
            p.name = f"{p.name}_{counts[p.name]}"
    return meta, pieces, palette


if __name__ == "__main__":  # probe: list what the hero shows
    meta, pieces, palette = capture(Path.cwd())
    print(meta["slug"], len(pieces), "pieces")
    for p in pieces:
        b = _bb(p.part)
        lift = "" if p.lift is None else f"lift={p.lift:+.1f}"
        print(
            f"{p.name:28s} {p.group:9s} {p.color:10s} a={p.opacity:.2f} "
            f"x[{b[0]:7.1f},{b[1]:7.1f}] y[{b[2]:7.1f},{b[3]:7.1f}] z[{b[4]:6.1f},{b[5]:6.1f}] "
            f"faces={len(p.part.faces())} mat={p.material} {lift}"
        )
