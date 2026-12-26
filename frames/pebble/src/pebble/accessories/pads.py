"""The soft parts: the belly's clip-in pad, the battery mat and the battery lead's grommet."""

from math import hypot

from build123d import Kind, offset

from pebble import gear as G
from pebble import geometry as GEO
from pebble import params as P
from pebble import shell as S
from pebble.accessories.base import Accessory, box, cyl, disc, prism

HEAD_M3, HEAD_M2 = 6.4, 4.4
FLOOR = 1.6  # the pad's sole; round it a rim and a field of posts reach up to the carbon
RIM = 2.4
POST_D, POST_PITCH = 7.0, 15.0
TAB = (9.0, 1.0, 1.2)  # the pad's clips: length, bite over the belly's sole, thickness
TAB_Y = (49.5, -50.0)  # ahead of and behind the arms' sleeves
PLUG = (0.2, 0.5)  # amidships two split plugs snap through the plate's side windows: slack, bead
PLUG_X = 15.4  # they take the inner part of each window: the pad ends there
MAT_HOLE = 6.6  # over each deck screw: the head passes, so the deck comes off with the mat on it


def _heads() -> list:
    """(xy, diameter) of every screw head that sits under the plate over the pad."""
    m3 = [(xy, HEAD_M3) for xy in P.STANDOFFS]
    return m3 + [(xy, HEAD_M2) for xy in GEO.vtx_holes() + list(P.CRADLE_HOLES)]


def belly_pad() -> object:
    """A shallow tray, open upwards: the heads under the plate sit in it, the posts between them."""
    bosses = [disc(xy, S.BELLY_BOSS_D + 0.6) for xy in P.BELLY_SCREWS]
    face = offset(S.belly_window(), -0.25, kind=Kind.ARC)
    inner = offset(face, -RIM, kind=Kind.ARC)
    for b in bosses:
        face, inner = face - b, inner - offset(b, RIM, kind=Kind.ARC)
    pad = prism(face, P.Z_FOOT, 0.0) - prism(inner, P.Z_FOOT + FLOOR, 1.0)
    room = offset(inner, -POST_D / 2 - 1.0, kind=Kind.ARC).faces()
    for i in range(-3, 4):
        for j in range(-5, 6):
            x, y = i * POST_PITCH, j * POST_PITCH
            clear = all(hypot(x - hx, y - hy) > (POST_D + d) / 2 + 0.5 for (hx, hy), d in _heads())
            if clear and any(f.is_inside((x, y, 0)) for f in room):
                pad = pad + cyl(x, y, P.Z_FOOT + FLOOR - 0.5, 0.0, POST_D)
    for xy, d in _heads():
        pad = pad - cyl(*xy, P.Z_FOOT + FLOOR, 1.0, d)
    # the clips: they snap over the belly's sole from below, and pull out again by hand
    length, bite, t = TAB
    z0 = P.Z_FOOT + P.T_SHELL + 0.1
    lips = offset(S.belly_window(), bite, kind=Kind.ARC)
    for y in TAB_Y:
        tabs = prism(lips & GEO.rect(-60, y - length / 2, 60, y + length / 2), z0, z0 + t)
        pad = pad + (tabs - prism(inner, z0 - 1, z0 + t + 1))
    snug, bead = PLUG
    for sx in (1, -1):
        window = GEO.side_window(sx)
        reach = GEO.rect(min(0, sx * PLUG_X), -20, max(0, sx * PLUG_X), 20)
        z1 = P.T_PLATE + 0.1
        pad = pad + prism(offset(window, -snug, kind=Kind.ARC) & reach, P.Z_FOOT + 0.5, z1)
        pad = pad + prism(offset(window, bead, kind=Kind.ARC) & reach, z1, z1 + 1.0)
        x = sx * (GEO.SIDE_WINDOW[0] - 1.0)
        pad = pad - box(x - 0.7, -GEO.SIDE_WINDOW[1], P.Z_FOOT + FLOOR, x + 0.7, GEO.SIDE_WINDOW[1], z1 + 2)
    return pad


def battery_mat() -> object:
    """The grip under the pack, glued to the deck: open over the deck's screws and its air slot, with two
    channels across it so the air under the pack has a way out."""
    bw, bl, _bh = G.BATTERY
    y0, y1 = G.BATTERY_Y - bl / 2 + 2.5, G.BATTERY_Y + bl / 2 - 2
    region = GEO.rect(-bw / 2 - 1, y0, bw / 2 + 1, y1) & GEO.deck_outline()
    length, w = P.STRAP
    for y in P.STRAP_YS:
        for sx in (1, -1):
            region = region - GEO.rect(sx * P.STRAP_X - w / 2 - 0.6, y - length / 2 - 0.6,
                                       sx * P.STRAP_X + w / 2 + 0.6, y + length / 2 + 0.6)  # fmt: skip
    region = region - GEO.slot(*P.AIR, P.AIR_W)
    for xy in P.STANDOFFS:
        region = region - GEO.slot(xy, (1.5 * xy[0], xy[1]), MAT_HOLE)  # open to the side: the edge is too near
    mat = prism(region, P.Z_FLAT, P.Z_FLAT + G.PAD_T)
    for y in (-6.0, 6.0):
        mat = mat - box(-60, y - 3.5, P.Z_FLAT + 1.0, 60, y + 3.5, P.Z_FLAT + G.PAD_T + 1)
    return mat


GROMMET = (1.2, 1.5, 1.0)  # its flange's thickness, how far the flange reaches out, how far the lip under the deck


def lead_grommet() -> object:
    t, out, lip = GROMMET
    neck = prism(GEO.lead_slot(-0.1), P.Z_DECK - 0.5, P.Z_FLAT + 0.5)
    part = neck + prism(GEO.lead_slot(out), P.Z_FLAT, P.Z_FLAT + t)
    under = GEO.lead_slot(lip) & offset(GEO.deck_outline(), -2.8, kind=Kind.ARC)  # beside the shell's own lip
    part = part + prism(under, P.Z_DECK - 0.1 - t, P.Z_DECK - 0.1)
    return part - prism(GEO.lead_slot(-1.25), P.Z_DECK - 5, P.Z_FLAT + 5)


def build() -> list[Accessory]:
    return [
        Accessory(
            "belly_pad",
            "Belly pad",
            belly_pad(),
            material="TPU 95A",
            color="soft",
            bridges=90.0,  # the undersides of its clips and beads: steps of 1.25 and 0.5 mm
            notes="clips into the belly's window and the plate's side windows from below; pull it out by hand to "
            "reach the stack's bolts",
        ),
        Accessory(
            "battery_pad",
            "Battery mat",
            battery_mat(),
            material="TPU 95A",
            color="soft",
            hardware="contact adhesive",
            notes="glue it to the deck; the deck's four screws stay open through its holes",
        ),
        Accessory(
            "lead_grommet",
            "Battery lead grommet",
            lead_grommet(),
            bed=(0, 0, 1),
            material="TPU 95A",
            color="soft",
            bridges=40.0,  # the lip that snaps under the deck: a 1.1 mm step out
            notes="push it into the deck's tail slot from above, then feed the lead's two wires through",
        ),
    ]
