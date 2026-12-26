"""Stage 2: turn a frame's triangulated hero assembly (mesh.py) into a glTF binary plus metadata.

    python tools/web3d/compose.py --cache tools/web3d/.cache/<slug> --glb out.glb --json out.json

Only numpy is needed. What it decides:

- Axes and units: glTF is Y-up with the model's front facing +Z. CAD (Z up, nose +Y) maps as
  glTF (X, Y, Z) = (-x, z, y), a proper rotation. Units stay millimetres (recorded in the metadata
  and in the glTF asset extras). The assembled model's bounding box is centred on the origin.
- Nodes: one named node per part, under one root node named after the frame. Each node sits at
  its part's bounding-box centre (so a prop can spin about its own axis), the mesh is local to it.
- Materials: PBR, from the frame's own render palette (VTK colours are display colours: they are
  converted from sRGB to linear). Carbon dark and rough, printed shells satin, TPU matte, clear
  PETG and prop discs transparent, motors and standoffs metallic.
- Explode: one offset per part (glTF axes, millimetres) for the site's exploded view. The frame's
  own exploded view supplies the lift of every layer it moves; the rest is placed around it:
  parts out on the arms slide radially, motors rise above their arm, props above the motors,
  the battery leaves on its own side, everything else rides with the layer it sits in.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
from pathlib import Path

import numpy as np

# --------------------------------------------------------------------------------------------- materials


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex(rgb) -> str:
    return "#" + "".join(f"{round(max(0.0, min(1.0, c)) * 255):02x}" for c in rgb)


def material_for(key: str, note: str, opacity: float, rgb) -> dict:
    """A PBR description for one palette colour. `note` is the frame's material text, if any."""
    k, n = key.lower(), (note or "").lower()
    m = {"metallic": 0.0, "roughness": 0.5, "alpha": 1.0, "emissive": None, "kind": "printed"}
    if k == "prop":
        m.update(kind="prop", roughness=0.3, alpha=0.2, emissive=[c * 0.6 for c in rgb])  # a faint glow on dark pages
    elif k == "clear" or "polycarbonate" in n or "clear" in n:
        m.update(kind="clear", roughness=0.08, alpha=0.5 if opacity >= 1 else max(0.35, opacity * 0.75))
    elif k == "carbon" or n == "carbon":
        m.update(kind="carbon", roughness=0.62, metallic=0.0)
    elif k in ("aluminium", "aluminum") or n in ("aluminium", "aluminum"):
        m.update(kind="metal", roughness=0.32, metallic=1.0)
    elif k == "motor":
        m.update(kind="metal", roughness=0.36, metallic=0.85)
    elif k == "hardware":  # black steel screws and nuts
        m.update(kind="metal", roughness=0.45, metallic=0.6)
    elif k == "pcb":
        m.update(kind="pcb", roughness=0.55, metallic=0.05)
    elif k == "battery":
        m.update(kind="battery", roughness=0.6)
    elif k == "camera":
        m.update(kind="camera", roughness=0.35, metallic=0.15)
    elif k == "light":
        m.update(kind="light", roughness=0.3, emissive=[c * 0.8 for c in rgb])
    elif "tpu" in n or k.startswith(("tpu", "soft")):
        m.update(kind="tpu", roughness=0.86)
    elif "pa-cf" in n or "pacf" in k or "-cf" in n:
        m.update(kind="printed", roughness=0.72)  # carbon-filled filament prints matte
    else:  # PETG / ASA / PLA shells and the like: a satin print
        m.update(kind="printed", roughness=0.48)
    if opacity < 1.0 and m["kind"] not in ("prop", "clear"):
        m["alpha"] = opacity
    return m


# --------------------------------------------------------------------------------------------- explode


def _isotonic(z: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Non-decreasing fit of v over sorted z (pool adjacent violators): layers keep their order."""
    blocks = [[float(x), 1.0] for x in v]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            a, b = blocks[i], blocks[i + 1]
            w = a[1] + b[1]
            blocks[i] = [(a[0] * a[1] + b[0] * b[1]) / w, w]
            del blocks[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = []
    for val, w in blocks:
        out += [val] * int(round(w))
    return np.array(out)


def _unnest(dz: np.ndarray, lo, hi, ctr, known: list[int], roles: list[str], pieces: list[dict], gap: float) -> None:
    """A skin lifts clear of what it covers.

    A big part that the explode moves up (a top shell, a canopy) must end above everything whose
    centre it encloses and that moves less; one that moves down (a belly) must end below such
    parts. When a skin has to go further than the frame's own view says, whatever rides on it
    goes too: parts that sit on its top (a deck, a battery pad, the battery), and parts of the same
    group that the frame lifts by exactly the same amount (an antenna tube or a light pipe fixed to
    that skin). Only parts
    the frame's own exploded view moves count as skins; motors and props keep their own offsets."""
    n = len(dz)
    vol = np.prod(np.maximum(hi - lo, 1e-6), axis=1)
    order = sorted(range(n), key=lambda i: ctr[i][2])
    for a in order:
        if a not in known or abs(dz[a]) < 1e-6:
            continue
        up = dz[a] > 0
        inside = [
            b
            for b in range(n)
            if b != a
            and vol[b] < 0.5 * vol[a]
            and np.all(ctr[b] > lo[a] + 0.5)
            and np.all(ctr[b] < hi[a] - 0.5)
            and (dz[b] < dz[a] - 1e-6 if up else dz[b] > dz[a] + 1e-6)
        ]
        if not inside:
            continue
        if up:
            need = max(hi[b][2] + dz[b] for b in inside) - lo[a][2] + gap
            shift = need - dz[a]
        else:
            need = min(lo[b][2] + dz[b] for b in inside) - hi[a][2] - gap
            shift = need - dz[a]
        if (up and shift <= 0) or (not up and shift >= 0):
            continue
        same = pieces[a]["lift"]
        for c in range(n):
            if c == a or c in inside or roles[c] in ("prop", "motor"):
                continue
            over = lo[a][0] <= ctr[c][0] <= hi[a][0] and lo[a][1] <= ctr[c][1] <= hi[a][1]
            rides = over and (lo[c][2] >= hi[a][2] - 3.0 if up else hi[c][2] <= lo[a][2] + 3.0)
            attached = (
                same is not None
                and c in known
                and pieces[c]["group"] == pieces[a]["group"]  # a carbon plate is not fixed to a skin
                and abs(pieces[c]["lift"] - same) < 1e-9
            )
            if rides or attached:
                dz[c] += shift
        dz[a] += shift


ROLE_ORDER = ("prop", "motor", "battery", "arm", "tip", "core")
# The motor itself (motor_front_left), a guard or a pod round it: they rise together. Its plug and its wires do not
# count: they run along the arm, and would pull the measured motor circle inwards.
_MOTOR = re.compile(r"motor(?!_(plug|wire)s?(_|$))(_|$)")


def role_of(p: dict, rho: float, reach: float) -> str:
    name = p["name"]
    if name.startswith("prop") or p["color"] == "prop":
        return "prop"
    if _MOTOR.match(name) or p["color"] == "motor":
        return "motor"
    if re.fullmatch(r"battery(_\d+)?", name):
        return "battery"
    if p["group"] == "frame" and name.startswith("arm"):
        return "arm"
    if rho > 0.62:
        return "tip"
    if reach > 0.85 and rho > 0.3:  # reaches out to the motor from the body: an arm, a sleeve, a beam
        return "arm"
    return "core"


def explode(pieces: list[dict]) -> tuple[list[np.ndarray], list[str], dict]:
    """Explode offsets in CAD axes (mm, Z up) and the role of every part."""
    lo = np.array([p["bbox"][0] for p in pieces])
    hi = np.array([p["bbox"][1] for p in pieces])
    ctr = (lo + hi) / 2
    whole_c = (lo.min(axis=0) + hi.max(axis=0)) / 2
    motors = [i for i, p in enumerate(pieces) if _MOTOR.match(p["name"])]
    if motors:
        r_m = float(np.mean([np.hypot(*(ctr[i][:2] - whole_c[:2])) for i in motors]))
    else:
        r_m = 0.35 * float(np.max(hi.max(axis=0)[:2] - lo.min(axis=0)[:2]))
    D = 2 * r_m  # about the wheelbase
    rel = ctr - whole_c
    rho = np.hypot(rel[:, 0], rel[:, 1]) / r_m
    corners = np.stack([lo[:, :2], hi[:, :2], np.c_[lo[:, 0], hi[:, 1]], np.c_[hi[:, 0], lo[:, 1]]], axis=1)
    reach = np.max(np.hypot(corners[..., 0] - whole_c[0], corners[..., 1] - whole_c[1]), axis=1) / r_m
    known = [i for i, p in enumerate(pieces) if p["lift"] is not None]
    roles = []
    for i, p in enumerate(pieces):
        r = role_of(p, float(rho[i]), float(reach[i]))
        if r == "tip" and i in known and rho[i] < 0.75:  # a standoff the frame lifts with its plate: body part
            r = "core"
        roles.append(r)

    # the body: the frame's own parts that are not arms; its footprint scales how far body parts open up
    body = [i for i, p in enumerate(pieces) if p["group"] == "frame" and roles[i] == "core"] or list(range(len(pieces)))
    half = np.maximum(
        np.maximum(np.abs(lo[body, :2] - whole_c[:2]), np.abs(hi[body, :2] - whole_c[:2])).max(axis=0), 1.0
    )

    # vertical: the frame's own exploded view first, scaled so the whole stack spreads about 0.48 D
    lifts = np.array([pieces[i]["lift"] for i in known], dtype=float)
    spread = float(lifts.max() - lifts.min()) if len(known) else 0.0
    scale = min(max(0.48 * D / spread, 0.6), 3.5) if spread > 1e-6 else 1.0
    dz = np.full(len(pieces), np.nan)
    for i in known:
        dz[i] = pieces[i]["lift"] * scale
    given = ~np.isnan(dz)

    frame_vol = [(i, max(pieces[i]["volume"], 1e-9)) for i, p in enumerate(pieces) if p["group"] == "frame"]
    if frame_vol:
        datum = sum(ctr[i][2] * w for i, w in frame_vol) / sum(w for _i, w in frame_vol)
    else:
        datum = float(whole_c[2])

    def interp(i: int, pool: list[int], away: float) -> float:
        """The lift of the layer a part sits in: isotonic in Z through the parts the frame lifts."""
        pool = [j for j in pool if given[j]]
        if not pool:
            return away * (1 if ctr[i][2] >= datum else -1)
        zs = np.array([ctr[j][2] for j in pool])
        order = np.argsort(zs, kind="stable")
        zs = zs[order]
        vs = _isotonic(zs, np.array([dz[pool[k]] for k in order]))
        z = ctr[i][2]
        if z > zs[-1] + 0.5:
            return float(vs[-1] + away)  # above the top layer: lift clear of it
        if z < zs[0] - 0.5:
            return float(vs[0] - away)
        return float(np.interp(z, zs, vs))

    core_known = [j for j in known if roles[j] == "core"]
    motor_xy = [ctr[j][:2] for j in motors]

    def near_motor(j: int, m: int) -> bool:
        return float(np.hypot(*(ctr[j][:2] - ctr[m][:2]))) < 0.3 * r_m

    def quadrant(j):
        return (rel[j][0] >= 0, rel[j][1] >= 0)

    for i, r in enumerate(roles):  # body parts, arms and arm tips without a lift of their own
        if given[i]:
            continue
        if r == "core":
            dz[i] = interp(i, core_known, 0.07 * D)
        elif r in ("arm", "tip"):
            same = [j for j in known if roles[j] in ("tip", "arm") and quadrant(j) == quadrant(i)]
            dz[i] = interp(i, same, 0.06 * D) if same else (0.06 * D if ctr[i][2] >= datum else -0.06 * D)
    for i, r in enumerate(roles):  # motors rise clear of everything at the end of their arm
        if r == "motor":
            col = [
                j
                for j, rr in enumerate(roles)
                if rr in ("tip", "arm") and lo[j][2] < hi[i][2] and (rr == "arm" or near_motor(j, i))
                and quadrant(j) == quadrant(i)
            ]
            base = max([dz[j] for j in col if not math.isnan(dz[j])] + [0.0])
            dz[i] = base + 0.15 * D
    for i, r in enumerate(roles):  # props above their motor
        if r == "prop":
            near = [j for j in motors if quadrant(j) == quadrant(i)]
            dz[i] = (dz[near[0]] if near else float(np.nanmax(dz))) + 0.17 * D
    for i, r in enumerate(roles):  # the battery leaves on its own side of the frame
        if r == "battery":
            others = [dz[j] for j, rr in enumerate(roles) if rr == "core" and not math.isnan(dz[j]) and j != i]
            if ctr[i][2] >= datum:
                dz[i] = max(others + [0.0]) + 0.14 * D
            else:
                dz[i] = min(others + [0.0]) - 0.14 * D
    dz = np.nan_to_num(dz)
    _unnest(dz, lo, hi, ctr, known, roles, pieces, gap=0.02 * D)

    def mounted_on_layer(i: int) -> bool:
        """Sits flat on (or hangs flat under) a part the frame lifts straight up or down: a pad on a
        plate, a skid under a brace. Such a part explodes along Z only, so it stays over its holes."""
        size = hi[i] - lo[i]
        d = rel[i][:2]
        n = float(np.hypot(*d))
        if n > 1e-6:  # its extent in the direction it would slide, against its height
            u = np.abs(d / n)
            across = size[0] * u[0] + size[1] * u[1]
            if across < 0.8 * size[2]:
                return False  # a wall or a panel standing at the side: it opens outwards
        for j in known:
            if roles[j] == "arm":
                continue
            inside = lo[j][0] - 0.5 <= ctr[i][0] <= hi[j][0] + 0.5 and lo[j][1] - 0.5 <= ctr[i][1] <= hi[j][1] + 0.5
            touching = lo[i][2] <= hi[j][2] + 1.5 and hi[i][2] >= lo[j][2] - 1.5
            if inside and touching:
                return True
        return False

    # radial: what is out on the arms slides out; the body opens up around its centre
    r_max = 0.15 * D
    out = []
    for i, r in enumerate(roles):
        d = rel[i][:2]
        n = float(np.hypot(*d))
        u = d / n if n > 1e-6 else np.zeros(2)
        if r in ("prop", "motor", "arm", "tip"):
            radial = r_max
        elif given[i] or mounted_on_layer(i):
            radial = 0.0  # plates and standoffs stay on their axis, the way the frame's own view stacks them
        else:
            rb = float(np.hypot(d[0] / half[0], d[1] / half[1]))
            radial = r_max * min(rb, 1.0)
        out.append(np.array([u[0] * radial, u[1] * radial, dz[i]]))
    info = {"wheelbase_est_mm": round(D, 1), "lift_scale": round(scale, 3), "datum_z": round(float(datum), 2)}
    del motor_xy
    return out, roles, info


# --------------------------------------------------------------------------------------------- glTF


def to_gltf(v: np.ndarray) -> np.ndarray:
    """CAD (x, y, z), Z up, nose +Y  ->  glTF (-x, z, y), Y up, front +Z."""
    v = np.asarray(v, dtype=np.float64)
    return np.stack([-v[..., 0], v[..., 2], v[..., 1]], axis=-1)


class _Bin:
    def __init__(self):
        self.chunks: list[bytes] = []
        self.size = 0
        self.views: list[dict] = []
        self.accessors: list[dict] = []

    def add(self, arr: np.ndarray, comp: int, typ: str, target: int, minmax: bool = False) -> int:
        data = np.ascontiguousarray(arr).tobytes()
        pad = (-self.size) % 4
        if pad:
            self.chunks.append(b"\0" * pad)
            self.size += pad
        self.views.append({"buffer": 0, "byteOffset": self.size, "byteLength": len(data), "target": target})
        self.chunks.append(data)
        self.size += len(data)
        acc = {"bufferView": len(self.views) - 1, "componentType": comp, "count": int(len(arr)), "type": typ}
        if minmax:
            acc["min"] = [float(x) for x in arr.min(axis=0)]
            acc["max"] = [float(x) for x in arr.max(axis=0)]
        self.accessors.append(acc)
        return len(self.accessors) - 1

    def blob(self) -> bytes:
        b = b"".join(self.chunks)
        return b + b"\0" * ((-len(b)) % 4)


def write_glb(path: Path, gltf: dict, binary: bytes) -> None:
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    total = 12 + 8 + len(js) + 8 + len(binary)
    with path.open("wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON"))
        f.write(js)
        f.write(struct.pack("<I4s", len(binary), b"BIN\0"))
        f.write(binary)


def compose(cache: Path, glb: Path, meta_out: Path) -> dict:
    doc = json.loads((cache / "pieces.json").read_text())
    frame, pieces = doc["frame"], doc["pieces"]
    arrays = np.load(cache / "mesh.npz")
    keep = [i for i, p in enumerate(pieces) if p["triangles"] > 0]

    lo = np.array([pieces[i]["bbox"][0] for i in keep]).min(axis=0)
    hi = np.array([pieces[i]["bbox"][1] for i in keep]).max(axis=0)
    centre_cad = (lo + hi) / 2
    vecs, roles, info = explode([pieces[i] for i in keep])

    b = _Bin()
    materials: list[dict] = []
    mat_index: dict[tuple, int] = {}
    mat_meta: dict[str, dict] = {}
    meshes, nodes, parts = [], [], []
    ex_lo, ex_hi = np.full(3, np.inf), np.full(3, -np.inf)
    total_tris = 0
    for k, i in enumerate(keep):
        p = pieces[i]
        key = p["color"] or "part"
        m = material_for(key, p["material"], p["opacity"], p["rgb"])
        mkey = (key, m["kind"], round(m["alpha"], 3), m["roughness"])
        if mkey not in mat_index:
            name = key if key not in mat_meta else f"{key}_{m['kind']}"
            base = [_lin(c) for c in p["rgb"]] + [m["alpha"]]
            mat = {
                "name": name,
                "pbrMetallicRoughness": {
                    "baseColorFactor": [round(c, 5) for c in base],
                    "metallicFactor": m["metallic"],
                    "roughnessFactor": m["roughness"],
                },
                "doubleSided": False,  # every part is a closed solid: its back faces are inside
            }
            if m["alpha"] < 1.0:
                mat["alphaMode"] = "BLEND"
            if m["emissive"]:
                mat["emissiveFactor"] = [round(_lin(c), 5) for c in m["emissive"]]
            mat_index[mkey] = len(materials)
            materials.append(mat)
            mat_meta[name] = {
                "kind": m["kind"],
                "color": _hex(p["rgb"]),
                "metallic": m["metallic"],
                "roughness": m["roughness"],
                "opacity": round(m["alpha"], 3),
            }
        mi = mat_index[mkey]
        mname = materials[mi]["name"]

        pos = to_gltf(arrays[f"p{i}"].astype(np.float64) - centre_cad)
        nrm = to_gltf(arrays[f"n{i}"].astype(np.float64))
        tri = arrays[f"t{i}"].astype(np.int64)
        pmin, pmax = pos.min(axis=0), pos.max(axis=0)
        origin = (pmin + pmax) / 2
        local = (pos - origin).astype(np.float32)
        nrm = (nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)).astype(np.float32)
        ia = b.add(local, 5126, "VEC3", 34962, minmax=True)
        na = b.add(nrm, 5126, "VEC3", 34962)
        if len(local) < 65536:
            xa = b.add(tri.astype(np.uint16).reshape(-1), 5123, "SCALAR", 34963)
        else:
            xa = b.add(tri.astype(np.uint32).reshape(-1), 5125, "SCALAR", 34963)
        meshes.append(
            {"name": p["name"], "primitives": [{"attributes": {"POSITION": ia, "NORMAL": na}, "indices": xa, "material": mi}]}
        )
        ex = to_gltf(vecs[k])
        ex = [round(float(c), 2) + 0.0 for c in ex]
        nodes.append(
            {
                "name": p["name"],
                "mesh": len(meshes) - 1,
                "translation": [round(float(c), 4) for c in origin],
                "extras": {"explode": ex, "material": mname, "role": roles[k], "group": p["group"]},
            }
        )
        parts.append({"name": p["name"], "material": mname, "explode": ex, "role": roles[k], "group": p["group"]})
        ex_lo = np.minimum(ex_lo, pmin + ex)
        ex_hi = np.maximum(ex_hi, pmax + ex)
        total_tris += len(tri)

    size_g = to_gltf(hi - lo)
    half = np.abs(size_g) / 2
    root = {
        "name": frame["slug"],
        "children": list(range(len(nodes))),
        "extras": {"units": "mm", "up": "+Y", "front": "+Z"},
    }
    nodes.append(root)
    radius = float(np.linalg.norm(half))
    fov = 30.0
    direction = to_gltf(np.array([1.0, 1.25, 0.75]))  # the frames' own front-three-quarter hero view
    direction /= np.linalg.norm(direction)
    dist = radius / math.sin(math.radians(fov) / 2) * 0.85
    camera = {
        "position": [round(float(c), 1) for c in direction * dist],
        "target": [0.0, 0.0, 0.0],
        "fov": fov,
        "near": round(dist / 50, 2),
        "far": round(dist * 8, 1),
    }
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "frameworx tools/web3d",
            "copyright": "w0rxbend, CERN-OHL-S-2.0",
            "extras": {
                "title": frame.get("display_name", frame["slug"]),
                "units": "mm",
                "up": "+Y",
                "front": "+Z",
                "source": f"frames/{frame['slug']}: the hero assembly of the frame's own render pipeline",
            },
        },
        "scene": 0,
        "scenes": [{"name": frame["slug"], "nodes": [len(nodes) - 1]}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": b.accessors,
        "bufferViews": b.views,
        "buffers": [{"byteLength": 0}],
    }
    binary = b.blob()
    gltf["buffers"][0]["byteLength"] = len(binary)
    glb.parent.mkdir(parents=True, exist_ok=True)
    write_glb(glb, gltf, binary)

    meta = {
        "slug": frame["slug"],
        "name": frame.get("display_name", frame["slug"]),
        "file": f"{frame['slug']}.glb",
        "units": "mm",
        "up": "+Y",
        "front": "+Z",
        "bbox": {"min": [round(float(-c), 2) for c in half], "max": [round(float(c), 2) for c in half]},
        "bbox_exploded": {
            "min": [round(float(c), 2) for c in ex_lo],
            "max": [round(float(c), 2) for c in ex_hi],
        },
        "triangles": int(total_tris),
        "bytes": glb.stat().st_size,
        "compression": "none",
        "parts": parts,
        "materials": mat_meta,
        "camera": camera,
        "explode": {
            "units": "mm",
            "axes": "glTF (Y up, front +Z)",
            "how": "node.position += explode * t, t from 0 (assembled) to 1 (exploded)",
            **info,
        },
    }
    meta_out.write_text(json.dumps(meta, indent=1) + "\n")
    return meta


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--glb", type=Path, required=True)
    ap.add_argument("--json", type=Path, required=True)
    a = ap.parse_args()
    m = compose(a.cache, a.glb, a.json)
    print(f"[web3d] {m['slug']}: {len(m['parts'])} parts, {m['triangles']} triangles, {m['bytes'] / 1e6:.2f} MB raw")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
