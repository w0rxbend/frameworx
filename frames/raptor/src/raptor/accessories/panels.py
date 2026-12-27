"""Side panels: four TPU skins, a front and a rear one on each side, between the floor and the top plate.

Each snaps onto two standoffs from outside: one of the stack's four, and the front or the tail one. The stack bay
between them stays open: that is where the motor wires come in and the flight controller's USB socket is reached.
Where an arm leaves the frame the lower edge steps up over the clamp plate, so an arm slides out past a fitted panel.

The front panel covers the VTX bay and runs on past the front standoff as a horn; the rear panel covers the companion
computer and runs on past the tail standoff as a fin beside its plugs. The face is paint: slots that run down from
the top edge like drips (they are also the vents), and the frame's name sunk 0.6 mm into the rear panels.
"""

from math import hypot

from stinger.accessories.kit import (
    CLIP_BORE,
    CLIP_WALL,
    PANEL_BAND,
    SEAT,
    SLEEVE_OD,
    Accessory,
    P,
    belt,
    c_ring,
    disc,
    face,
    lobe,
    mirror_x,
    poly,
    polygon,
    prism,
    prism_x,
)
from stinger.outline import slot

from raptor import profiles, sizing
from raptor.accessories import talon

SKIN = 1.8  # of the rear panels: the tag is sunk into it
SKIN_F = 1.6  # of the front ones: what hangs on the nose is kept light
Z0 = P.Z_BAY + SEAT  # the panels stand on the floor
Z_STEP = P.Z_DECK + SEAT  # but step over the clamp plate and the arms, which slide out under them
Z1 = P.Z_TOP - SEAT
STEP_Y = (52.5, 61.0)  # the lower edge comes down from the clamp plate to the floor between these stations: far enough
# out that the foot passes the plate's legs on the panel's way off
Z_LIP = talon.LIP_H + 0.4  # and it steps up over the rear talon's lip, which it has to pass on that way too
LIP_Y = (P.R[1] - talon.THICK / 2 - 0.6, P.R[1] + talon.THICK / 2 + 0.6)
Z_NUT, NUT_Y = 8.5, 94.5  # the front ones step up from this station on: over the front talons and the chin bar
OFF = {"front": (16.0, 45.0), "rear": (12.0, 45.0)}  # the way off: this far outward, then up
R_OUT = CLIP_BORE / 2 + CLIP_WALL
R_NOSE = SLEEVE_OD / 2 + 0.4 + SKIN_F  # at the front standoffs the skin passes outside the camera mount's sleeves
Z_HOOK = P.Z_TOP - PANEL_BAND  # and the panel's ring has the band above them
FRONT = ((profiles.B_F, R_OUT, Z_STEP), (P.F, R_NOSE, Z_HOOK))  # standoff, reach of the skin, foot of the ring
BULGE = (sizing.SHOULDER, P.STANDOFF_OD / 2 + 0.4 + SKIN_F)  # and outside the shoulder posts, which stand further out
REAR = ((P.R, R_OUT, Z_LIP), (profiles.B_R, R_OUT, Z_STEP))  # both run up the right-hand side
FLANGE, FLANGE_T = 3.0, 1.6  # the top edge turns inwards: it keeps the long skin straight
BLADE = 22.0  # how far the horn and the fin run on past their standoff
BLADE_OUT = 0.6  # and how far outboard they lean on the way
BLADE_TIP = 3.5  # height left at their tip

DRIP_W = 3.2
DRIP_PITCH = 6.4
DRIP_TOP = Z1 - 3.0
DRIP_LEN = (9.0, 20.0, 12.0, 25.0, 7.0, 16.0, 23.0, 10.0, 18.0, 13.0)  # they repeat in this order
DRIP_FOOT = 3.5  # and between its foot and the panel's lower edge
KEEP = 1.8  # least TPU left between a drip and a snap ring

TAG = "RAPTOR"
TAG_DEPTH = 0.6
TAG_H = 15.0
TAG_Z = Z0 + 4.0
TAG_SLANT = 0.18
TAG_Y = -92.0  # middle of the tag
TAG_STROKE = 2.4
TAG_W = 6.8  # condensed block letters
TAG_GAP = 1.5


def _glyph(ch: str) -> tuple[float, list, list]:
    """(advance width, outline, hole or []) of a letter in a box TAG_H tall, stroke TAG_STROKE."""
    h, t, w = TAG_H, TAG_STROKE, TAG_W
    bar = 6.0  # underside of the bar that closes the bowl of P and R
    bowl = [(t, bar + t), (w - t, bar + t), (w - t, h - t), (t, h - t)]
    if ch == "R":
        leg = [(t + 1.4, bar), (t + 2.2, 0), (w, 0), (w - 1.0, bar + 0.2), (w, bar + 1.4)]  # 1.4 mm clear of the stem
        return w, [(0, 0), (t, 0), (t, bar), *leg, (w, h), (0, h)], bowl
    if ch == "P":
        return w, [(0, 0), (t, 0), (t, bar), (w, bar), (w, h), (0, h)], bowl
    if ch == "A":
        bar_a, apex = 4.6, w / 2
        outer = [(0, 0), (t, 0), (t, bar_a), (w - t, bar_a), (w - t, 0), (w, 0), (w, h - 3.4)]
        outer += [(w - t, h), (t, h), (0, h - 3.4)]
        hole = [(t, bar_a + t), (w - t, bar_a + t), (w - t, h - 4.2), (apex, h - 2.8), (t, h - 4.2)]
        return w, outer, hole
    if ch == "T":
        stem = (w - t) / 2
        outer = [(stem, 0), (stem + t, 0), (stem + t, h - t), (w, h - t), (w, h), (0, h), (0, h - t), (stem, h - t)]
        return w, outer, []
    if ch == "O":
        c = 1.2  # chamfered corners
        outer = [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]
        return w, outer, [(t, t), (w - t, t), (w - t, h - t), (t, h - t)]
    raise ValueError(ch)


def _tag_faces(reads_forward: bool) -> list:
    """The letters as faces in (y, z). On the right-hand panel the tag reads towards the nose, on the left
    one towards the tail, so that it reads left to right from outside on both."""
    glyphs = [_glyph(ch) for ch in TAG]
    total = sum(g[0] for g in glyphs) + TAG_GAP * (len(glyphs) - 1)
    out, s0 = [], -total / 2
    for width, outer, hole in glyphs:

        def at(p, s0=s0):
            s = s0 + p[0] + TAG_SLANT * (p[1] - TAG_H / 2)
            return (TAG_Y + s if reads_forward else TAG_Y - s, TAG_Z + p[1])

        out.append(face(polygon([at(p) for p in outer]), [polygon([at(p) for p in hole])] if hole else []))
        s0 += width + TAG_GAP
    return out


def _loop(rings, shrink: float = 0.0):
    """The skin's outer edge round both standoffs, or a line `shrink` mm inside it."""
    nodes, stations = [], [(c, r) for c, r, _z in rings]
    if rings is FRONT:
        stations.insert(1, BULGE)
    for (x, y), r in stations:
        keep = max(r - shrink, 0.6)
        nodes.append(lobe((x - (shrink - (r - keep)), y), keep))
    return face(belt(nodes))


def _band(rings, depth: float):
    """The outer `depth` of the skin, in plan: everything inboard of the line through the standoffs is cut off."""
    (x0, y0), (x1, y1) = rings[0][0], rings[-1][0]
    d = hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    a, b = (x0 - 60 * ux, y0 - 60 * uy), (x1 + 60 * ux, y1 + 60 * uy)
    inboard = poly([a, b, (b[0] - 80 * uy, b[1] + 80 * ux), (a[0] - 80 * uy, a[1] + 80 * ux)])
    return (_loop(rings) - _loop(rings, depth)) - inboard


def _blade(ring, forward: bool, t: float):
    """Plan of the strip that runs on past the end standoff."""
    ((x, y), r, _z), s = ring, 1.0 if forward else -1.0
    quad = [
        (x + r - t, y),
        (x + r, y),
        (x + r + BLADE_OUT, y + s * BLADE),
        (x + r + BLADE_OUT - t, y + s * BLADE),
    ]
    return poly(quad if forward else quad[::-1])


def lower_edge(y: float) -> float:
    """Z of the skin's lower edge at a station between the standoffs."""
    a, b = STEP_Y
    foot = Z_STEP + (Z0 - Z_STEP) * min(max((abs(y) - a) / (b - a), 0.0), 1.0)
    return max(foot, Z_NUT) if y > NUT_Y - (Z_NUT - Z0) else foot


def _drips(rings, limit: float = 99.0, skip: tuple[float, float] | None = None) -> list[tuple[float, float]]:
    """(station y, length) of every drip between the two rings of a panel."""
    y0, y1 = sorted(c[1] for c, _r, _z in rings)
    n = int((y1 - y0) / DRIP_PITCH)
    start = (y0 + y1) / 2 - n * DRIP_PITCH / 2
    out = []
    for k in range(n + 1):
        y = start + k * DRIP_PITCH
        if min(y - y0, y1 - y) < R_OUT + DRIP_W / 2 + KEEP:
            continue
        length = min(DRIP_LEN[k % len(DRIP_LEN)], round(DRIP_TOP - lower_edge(y) - DRIP_FOOT, 1))
        if skip and skip[0] - DRIP_W <= y <= skip[1] + DRIP_W:
            length = min(length, round(limit, 1))
        out.append((y, length))
    return out


def _panel(rings, forward_blade: bool, drips):
    end = rings[-1] if forward_blade else rings[0]
    bores = [disc(c, CLIP_BORE) for c, _r, _z in rings]
    t = SKIN_F if forward_blade else SKIN
    skin = _band(rings, t) + _blade(end, forward_blade, t)
    flange = _band(rings, t + FLANGE)
    for c, _r, _z in rings:
        flange -= disc(c, 2 * R_OUT)
    for post in (P.A1, sizing.SHOULDER):  # these stand inside the front panels, free of them
        flange -= disc(post, P.STANDOFF_OD + 2 * 0.8)
        skin -= disc(post, P.STANDOFF_OD + 2 * 0.4)
    wall = prism(skin, Z0, Z1) + prism(flange, Z1 - FLANGE_T, Z1)
    # the lower edge: over the arms and the clamp plate, then down to the floor
    s = 1.0 if forward_blade else -1.0
    a, b = STEP_Y
    cut = [(0.0, Z0 - 1.0), (0.0, Z_STEP), (s * a, Z_STEP), (s * b, Z0), (s * b, Z0 - 1.0)]
    wall -= prism_x(poly(cut if forward_blade else cut[::-1]), 8.0, 70.0)
    if forward_blade:
        a, foot = NUT_Y, Z_NUT
        cut = [(a - foot + Z0 - 1.0, Z0 - 1.0), (P.F[1] + 60.0, Z0 - 1.0), (P.F[1] + 60.0, foot), (a, foot)]
    else:
        (a, b), d, foot = LIP_Y, Z_LIP - Z0, Z0
        cut = [(a - d, Z0 - 1.0), (b + d + 1.0, Z0 - 1.0), (b, Z_LIP), (a, Z_LIP)]
    wall -= prism_x(poly(cut), 8.0, 70.0)
    # the blade: its top edge stays level, its lower edge rises to the tip
    y0, y1 = end[0][1] + s * (R_OUT + 0.5), end[0][1] + s * (BLADE + 1.0)
    rise = (Z1 - BLADE_TIP - foot) / (BLADE - R_OUT - 0.5)
    cut = [(y0, Z0 - 1.0), (y0, foot), (y1, foot + rise * abs(y1 - y0)), (y1, Z0 - 1.0)]
    wall -= prism_x(poly(cut if forward_blade else cut[::-1]), 8.0, 70.0)
    for (c, r, z), bore in zip(rings, bores, strict=True):
        root = _band(rings, r - CLIP_BORE / 2) & disc(c, 2 * r)  # fills the way from the ring out to the skin
        wall = wall - prism(bore, z - 0.01, Z1 + 1) + prism(root - bore, z, Z1) + prism(c_ring(c, 180.0), z, Z1)
    r = DRIP_W / 2
    for y, length in drips:
        wall -= prism_x(face(slot((y, DRIP_TOP - length + r), (y, DRIP_TOP - r), DRIP_W)), 8.0, 70.0)
    return wall


def _tag(reads_forward: bool):
    """The cutter that sinks the tag into the right-hand rear panel (mirror it for the left one)."""
    band = prism(_band(REAR, TAG_DEPTH), Z0, Z1)
    out = None
    for f in _tag_faces(reads_forward):
        piece = prism_x(f, 8.0, 70.0) & band
        out = piece if out is None else out + piece
    return out


def build() -> list[Accessory]:
    tag_span = (TAG_Y - 26.0, TAG_Y + 26.0)
    front_drips = _drips(FRONT)
    rear_drips = _drips(REAR, Z1 - 3.0 - (TAG_Z + TAG_H) - 2.5, tag_span)
    front = _panel(FRONT, True, front_drips)
    rear = _panel(REAR, False, rear_drips)
    parts = {
        "panel_front_right": front,
        "panel_front_left": mirror_x(front),
        "panel_rear_right": rear - _tag(True),
        "panel_rear_left": mirror_x(rear - _tag(False)),
    }
    notes = (
        "Push it on from outside: both rings open inboard. To take it off, pull it straight out past the rings, "
        f"{OFF['rear'][0]:g} mm at the rear and {OFF['front'][0]:g} mm at the front, then up, with the blades turned "
        "away; no screw has to come out. Print it upside down, top edge on the bed, so the "
        "drips and the blade need no support. The stack bay between the front and the rear panel stays open."
    )
    out = []
    for name, part in parts.items():
        end, side = name.split("_")[1:]
        drips = front_drips if end == "front" else rear_drips
        own = [
            (
                "drips",
                len(drips) >= 6,
                f"{len(drips)} slots, {DRIP_W:g} mm wide, {min(d[1] for d in drips):g} to "
                f"{max(d[1] for d in drips):g} mm long",
            )
        ]
        if end == "rear":
            own.append(
                (
                    f'"{TAG}" sunk into the skin',
                    SKIN - TAG_DEPTH >= 1.2,
                    f"{TAG_DEPTH} mm deep, {SKIN - TAG_DEPTH:.1f} mm left",
                )
            )
        out.append(
            Accessory(
                name,
                f"Side panel, {end} {side}",
                part,
                bed=(0, 0, 1),
                notes=notes,
                checks=own,
                ceilings=len(drips) * 1.2 + (32.0 if end == "rear" else 0.0),
                overhang=len(drips) * 3.6 + (10.0 if end == "rear" else 0.0),
            )
        )
    return out
