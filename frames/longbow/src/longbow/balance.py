"""Where Longbow balances with each of its two packs.

Carbon, aluminium and the printed parts are weighed from their own solids; everything bought is an assumed typical
mass, spread evenly through its envelope in gear.py. The answer is an estimate: good for telling whether a pack
sits in the right place, not for replacing a finger under each side of the finished quad.
"""

from dataclasses import dataclass

from build123d import CenterOf

from longbow import accessories as ACC
from longbow import arm_fe as FE
from longbow import gear as G
from longbow import geometry as GEO
from longbow import params as P
from longbow.checks import ALUMINIUM, CARBON

TPU, PA_CF = 1.21e-3, 1.2e-3  # g / mm3, as if printed solid: an upper bound
STEEL = 7.85e-3
MASS = {"esc": 20.0, "fc": 10.0, "vtx": 15.0, "rx": 5.0, "camera": 9.0}  # g, assumed typical masses
XT60_LEAD = (30.0, (0.0, -105.0, 40.0))  # g: the XT60 and its lead, at the tail; where it is taken to sit
GPS = (8.0, (0.0, 69.0, 54.0))  # the same for the GPS, on its tray at the nose
LIPO_WH_PER_KG = 150.0  # a typical 6S pack, wrap and leads included (assumed)
CELL_G = 70.0  # a 21700 cell
BLOCK_G = 20.0  # the Li-ion block's strips, wrap and leads (assumed)
SHOCK = 10.0  # g: the knock the straps' load is quoted at


@dataclass
class Balance:
    pack: str
    pack_g: float
    total_g: float  # ready to fly
    x: float
    y: float  # ahead of the motors' centre
    z: float  # above the underside of the lower skin
    shift: float  # move the pack this far along y and the quad balances on the motors' centre
    strap_n: float  # what the pack pulls on its two straps together in a knock of SHOCK g


def _lump(solids: list[tuple[float, tuple]]) -> tuple[float, list[float]]:
    m = sum(g for g, _c in solids)
    return m, [sum(g * c[k] for g, c in solids) / m for k in range(3)]


def _at(part) -> tuple:
    return tuple(part.center(CenterOf.MASS))


def airframe() -> list[tuple[float, tuple]]:
    """(g, centre) of everything but the pack and its seat."""
    density = {"carbon": CARBON, "aluminium": ALUMINIUM}
    out = [(p.volume * density[m], _at(p)) for p, m in GEO.build().values()]
    seats = {"battery_pad", "li_ion_tray"}
    for a in ACC.assembly():
        if a.name not in seats:
            out += [(p.volume * TPU, _at(p)) for p in (a.part, *a.instances)]
    gear = G.build()
    out += [(g, _at(gear[n][0])) for n, g in MASS.items()]
    bolts = gear["stack_bolts"][0]
    out.append((bolts.volume * STEEL, _at(bolts)))
    out += [(FE.TIP_MASS, (*xy, P.Z_DECK + P.MOTOR_H / 2)) for xy in P.MOTORS.values()]
    return [*out, XT60_LEAD, GPS]


def packs() -> dict[str, tuple[float, object, str, float]]:
    """name -> (g, envelope, its seat, the seat's density)."""
    lipo = G.LIPO_MAH / 1000 * 6 * 3.7 / LIPO_WH_PER_KG * 1000
    return {
        f"6S LiPo, {G.LIPO_MAH} mAh": (lipo, G.battery(), "battery_pad", TPU),
        "6S1P 21700 block": (6 * CELL_G + BLOCK_G, G.li_ion(), "li_ion_tray", PA_CF),
    }


def study() -> list[Balance]:
    bare = airframe()
    seats = {a.name: a.part for a in ACC.build_all()}
    out = []
    for name, (g, envelope, seat, density) in packs().items():
        total, (x, y, z) = _lump([*bare, (g, _at(envelope)), (seats[seat].volume * density, _at(seats[seat]))])
        out.append(Balance(name, g, total, x, y, z, -y * total / g, g / 1000 * 9.81 * SHOCK))
    return out


def tables() -> str:
    lines = [
        "Balance, ready to fly (assumed masses for what is bought; printed parts as if solid)",
        f"{'pack':24s} {'pack g':>7s} {'all g':>6s} {'x':>6s} {'y':>6s} {'z':>6s} {'shift the pack':>15s}"
        f" {f'straps at {SHOCK:g} g':>16s}",
    ]
    for b in study():
        lines.append(
            f"{b.pack:24s} {b.pack_g:7.0f} {b.total_g:6.0f} {b.x:6.1f} {b.y:6.1f} {b.z:6.1f} {b.shift:+12.1f} mm"
            f" {b.strap_n:14.0f} N"
        )
    lines.append(
        f"x, y from the motors' centre (+y is the nose), z above the lower skin; the props turn at about"
        f" Z {(P.PROP_Z[0] + P.PROP_Z[1]) / 2:g}"
    )
    lines.append("shift: how far to slide the pack along y so that it balances on the motors' centre")
    return "\n".join(lines)
