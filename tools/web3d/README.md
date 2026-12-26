# tools/web3d: the frames, as web models

Every frame in this repo already knows how to draw itself: its render pipeline assembles the whole
quad, part by part, in colour, for the hero picture. This tool asks for exactly that assembly and
turns it into a small glTF binary for the microsite's three.js viewer and its scroll-driven,
exploding hero. Nothing is re-modelled, nothing is traced by hand: if a part is in the hero render,
it is in the web model, with the same colour, in the same place.

```sh
tools/web3d/build.sh                 # every frame
tools/web3d/build.sh swift swan      # just these
just web3d swift                     # the same, through the justfile
```

Output, for each frame `<slug>`:

| file | what |
|---|---|
| `site/public/models/<slug>.glb` | glTF 2.0 binary, meshopt-compressed, one named node per part |
| `site/public/models/<slug>.json` | metadata: units, bounding boxes, parts, materials, explode offsets, camera |
| `site/public/models/index.json` | every model in the folder (`slugs`, plus size and triangle count per model) |
| `site/public/cutouts/<slug>.webp` | optional (`WEB3D_CUTOUTS=1`): the hero shot with a real alpha channel, 1600 px wide, for dark sections |
| `site/public/cutouts/layers/<slug>/skeleton.webp`, `armored.webp` | with the cutouts, for the Armor Line (every frame with `WEB3D_LAYERS=1`): two pictures that register pixel for pixel, the bare skeleton and the armored quad |

The site works without any of these: a frame without a model falls back to its hero render.

## How it works

```mermaid
flowchart LR
  A["frames/&lt;slug&gt;<br/>gallery / previews"] -->|"render() swapped<br/>for a recorder"| B["mesh.py<br/>hero parts, triangulated"]
  B -->|".cache/&lt;slug&gt;/mesh.npz"| C["compose.py<br/>glTF, materials, explode"]
  C -->|"raw.glb + raw.json"| D["optimize.mjs<br/>weld, meshopt, quantize"]
  D --> E["site/public/models"]
  B -.->|"WEB3D_CUTOUTS=1"| F["cutout.py<br/>frame's own VTK, alpha"]
  F --> G["site/public/cutouts"]
```

1. **Capture and triangulate** (`capture.py`, `mesh.py`), inside the frame's own virtual environment
   (`uv run --frozen --no-sync` in `frames/<slug>`, so the frame's locked build123d and OpenCascade
   do the work). The frame's `render()` is replaced by a recorder and its gallery code runs through
   its overview shots without drawing a pixel. Two shots are kept: `hero` (the complete quad) and
   `frame_exploded` (the frame's own exploded view). Part names come from the frame's builders
   (geometry, gear, accessories), matched by object identity, so a node is called `shell_top` or
   `arm_front_left`, never `part_17`. Each part is meshed face by face with OpenCascade's mesher:
   CAD edges stay crisp (vertices are split between faces) and the normals inside a face come from
   the true surface, so a curved shell shades smoothly at a web-sized triangle count. The chord
   tolerance is 0.08 mm, coarser for big parts (0.04 % of the part's size, at most 0.25 mm); the
   angle between neighbouring facets is at most 0.35 rad. This is the slow stage (a minute for a
   light frame, much longer for the shell line, which builds every printed skin), so its result is
   cached in `tools/web3d/.cache/<slug>/` and reused until the frame's code changes.
2. **Compose** (`compose.py`, numpy only): axes, units, nodes, materials and explode offsets, written
   as a plain glTF binary (no library needed). Details below.
3. **Optimise** (`optimize.mjs`, glTF-Transform + meshoptimizer): dedup and weld; meshoptimizer
   simplification only if a model is over its triangle budget (none is today); then meshopt
   compression at level `high` (vertex reordering, 14-bit positions and 8-bit octahedral normals
   through `KHR_mesh_quantization`, `EXT_meshopt_compression`). Nothing is joined or flattened:
   the site moves every part on its own (identical parts, such as four standoffs, may share one
   mesh, each on its own node). The script fails if any part lost its node.
4. **Index** (`index.mjs`): `index.json` from whatever models are in the folder.
5. **Cutouts** (`cutout.py`, optional): the cached parts go back through the frame's own VTK
   `render()` (a small stand-in object answers `tessellate()` and `bounding_box()`), once over white
   and once over black. The difference between the two gives every pixel's true coverage, so
   anti-aliased edges keep their alpha. Prop discs are drawn fainter than in the hero, since over a
   dark page they would outshine the frame.
6. **Story layers** (`cutout.py --layers`, with the cutouts, Armor Line frames): the landing page's
   Armor Line scene prints each frame's armor over its bare carbon. For that it needs two pictures that
   line up exactly: `skeleton` (the frame's own parts, that is carbon and standoffs, plus the motors)
   and `armored` (the whole quad minus the prop discs, the battery, its straps and its plug). Both scenes hold every one of
   those parts, so the camera frames them identically; the parts a layer leaves out are drawn fully
   transparent. Both are cropped to the same box (the union of the two) and saved 1600 px wide.

## Conventions (the contract the site reads)

**Axes and units.** glTF is Y-up; the model's front (the camera end) faces +Z, its right side −X,
as the glTF spec recommends. The frames' CAD is Z-up with the nose towards +Y, so
`glTF (X, Y, Z) = CAD (−x, z, y)`, a proper rotation (no mirror). Units stay **millimetres**,
recorded in `<slug>.json` (`"units": "mm"`) and in the glTF `asset.extras`. The assembled model's
bounding box is centred on the origin.

**Nodes.** One root node named after the frame (`swift`), one child node per part, named after the
part (`[a-z0-9_]` only, unique within the model: copies get `_1`, `_2`, ...). Each part's node sits
at its part's bounding-box centre, so a prop can spin about its own axis; the translation is in
the root's space, in millimetres. After quantisation a part's node also carries a uniform scale
(the dequantisation factor); move nodes by translation only and leave the scale alone.

**Materials.** PBR, one per palette colour, named after the frame's palette key (`carbon`,
`shell`, `tpu`, `accent`, `prop` ...). The frames' VTK colours are display colours, so they are
converted from sRGB to linear for `baseColorFactor`.

| kind | when | metallic | roughness | alpha |
|---|---|---|---|---|
| carbon | palette key or material `carbon` | 0 | 0.62 | 1 |
| metal | aluminium standoffs | 1 | 0.32 | 1 |
| metal | motors | 0.85 | 0.36 | 1 |
| metal | black steel screws and nuts | 0.6 | 0.45 | 1 |
| printed | PETG and other hard prints | 0 | 0.48 (satin) | 1 |
| printed | carbon-filled prints (PA-CF) | 0 | 0.72 | 1 |
| tpu | TPU parts (by the frame's material note) | 0 | 0.86 (matte) | 1 |
| clear | clear PETG, polycarbonate | 0 | 0.08 | about 0.5, blended |
| prop | prop discs | 0 | 0.3 | 0.2, blended, faint emissive |
| pcb, battery, camera, light | electronics and the like | 0 to 0.15 | 0.3 to 0.6 | 1 |

**Explode offsets.** Every part has `explode: [dx, dy, dz]`, in millimetres and in glTF axes,
both in `<slug>.json` (`parts[]`) and on the node (`extras.explode`, which three.js exposes as
`userData.explode`). The exploded view is `node.position = assembled + explode * t`, `t` from 0
(assembled) to 1 (fully exploded). `bbox_exploded` is the bounding box at `t = 1`, for framing.
How the offsets are chosen:

- The frame's own exploded view comes first: every part it lifts (plates, standoffs, shells, pads)
  keeps that lift, scaled per frame so the whole stack spreads about half a wheelbase.
- Parts out on the arms (motor pods, boots, shrouds, legs, guards, sleeves, arms) slide radially outwards; motors
  rise clear of everything on their arm; props rise above their motors.
- The battery leaves on its own side of the frame (up from the top deck, down from a belly mount).
- Everything else rides with the layer it sits in (interpolated, in order, through the parts the
  frame lifts) and opens out a little from the centre, unless it is mounted flat on a plate.
- A skin (a top shell, a canopy) lifts clear of everything it covers, and whatever sits on top of
  it (deck, battery pad, battery) goes with it, so the electronics are visible at `t = 1`.

`role` on each part (`core`, `arm`, `tip`, `motor`, `prop`, `battery`) and `group` (`frame`,
`gear`, `accessory`) say how it was treated; the site can use them, for example to spin the props.

**Camera.** `camera.position` / `camera.target` reproduce the frames' own front three-quarter hero
view (CAD direction `(1, 1.25, 0.75)`) for a vertical field of view of `camera.fov` = 30 degrees,
with the assembled model filling the view. `near` and `far` are suggestions.

### `<slug>.json`, abridged

```json
{
  "slug": "swan", "name": "Swan 3.5\"", "file": "swan.glb",
  "units": "mm", "up": "+Y", "front": "+Z",
  "bbox": {"min": [-106.4, -40.47, -96.45], "max": [106.4, 40.47, 96.45]},
  "bbox_exploded": {"min": [-124.99, -80.94, -112.04], "max": [124.95, 100.3, 112.04]},
  "triangles": 35744, "bytes": 210680, "compression": "meshopt",
  "quantization": {"position_bits": 14, "normal_bits": 8, "extension": "KHR_mesh_quantization"},
  "parts": [
    {"name": "canopy", "material": "canopy", "explode": [0, 62.73, 0], "role": "core", "group": "frame"},
    {"name": "battery", "material": "battery", "explode": [0, -40.47, 0], "role": "battery", "group": "gear"},
    {"name": "prop_front_left", "material": "prop", "explode": [18.59, 51.77, 15.6], "role": "prop", "group": "gear"}
  ],
  "materials": {"canopy": {"kind": "printed", "color": "#dbdee3", "metallic": 0, "roughness": 0.48, "opacity": 1}},
  "camera": {"position": [-277.2, 207.9, 346.5], "target": [0, 0, 0], "fov": 30, "near": 9.8, "far": 3920},
  "explode": {"units": "mm", "axes": "glTF (Y up, front +Z)",
              "how": "node.position += explode * t, t from 0 (assembled) to 1 (exploded)",
              "wheelbase_est_mm": 161.8, "lift_scale": 1.273, "datum_z": 12.41}
}
```

`triangles` counts what is drawn (a mesh two nodes share counts twice); `bytes` is the GLB's size.
`wheelbase_est_mm` is twice the mean motor distance from the centre (the motor-to-motor diagonal),
which sizes the explode; `lift_scale` is the factor applied to the frame's own exploded lifts;
`datum_z` is the CAD height (volume-weighted, over the frame's own parts) that separates parts that
move up from parts that move down.

## Budgets

At most 2.5 MB per model (4 MB for the shell line: swift, stingray, droplet, pearl, pebble), at most
45 MB in all, and a triangle count a phone can draw. The Armor Line frames (griffin, badger, mirage, vulcan,
blizzard, hawk, fastback, comet, eagle, valkyrie) use the default budget and sit far below it, although their models
hold every screw, nut and wire: about 120 parts each. `optimize.mjs` simplifies a model only above
180 000 triangles (300 000 for the shell line), within 0.2 % of each mesh's radius.

Where they stand (built 2026-12-26):

| model | parts | triangles | size |
|---|---:|---:|---:|
| apex | 44 | 46 606 | 0.31 MB |
| badger | 120 | 85 828 | 0.62 MB |
| blizzard | 120 | 90 916 | 0.66 MB |
| comet | 119 | 95 160 | 0.70 MB |
| coral | 30 | 50 594 | 0.33 MB |
| dart | 108 | 71 224 | 0.41 MB |
| droplet | 112 | 119 330 | 0.69 MB |
| eagle | 119 | 83 316 | 0.59 MB |
| fastback | 119 | 83 922 | 0.59 MB |
| griffin | 120 | 85 382 | 0.61 MB |
| hawk | 120 | 82 822 | 0.60 MB |
| hornet | 104 | 80 616 | 0.46 MB |
| longbow | 62 | 72 278 | 0.45 MB |
| mirage | 120 | 89 724 | 0.65 MB |
| orb | 160 | 107 444 | 0.60 MB |
| pearl | 111 | 114 386 | 0.65 MB |
| pebble | 103 | 101 684 | 0.59 MB |
| raptor | 138 | 102 932 | 0.59 MB |
| stinger | 106 | 83 540 | 0.48 MB |
| stingray | 116 | 129 798 | 0.77 MB |
| swan | 30 | 47 048 | 0.27 MB |
| swift | 134 | 146 391 | 0.81 MB |
| tiger-beetle | 49 | 129 662 | 0.66 MB |
| tiger-beetle-v2 | 107 | 75 438 | 0.43 MB |
| tigerbee | 108 | 72 976 | 0.42 MB |
| tigerbee-lr | 108 | 77 938 | 0.45 MB |
| valkyrie | 119 | 83 698 | 0.59 MB |
| vulcan | 120 | 78 164 | 0.54 MB |
| **all 28** | | | **15.51 MB** |

`site/public/models/index.json` always has the current numbers.

## Requirements

- `uv`, with each frame's environment synced (`cd frames/<slug> && uv sync --frozen`). The tool
  runs in those environments and never changes a frame's lock file.
- Node 20 or newer. The first run installs the optimiser with `npm ci` in `tools/web3d`
  (`package.json` and `package-lock.json` pin glTF-Transform and meshoptimizer).
- For cutouts only: `xvfb-run` (VTK renders off screen) and the frame's `vtk` and `pillow`.

## Options

| variable | default | effect |
|---|---|---|
| `WEB3D_OUT` | `site/public/models` | where models, metadata and `index.json` go |
| `WEB3D_CACHE` | `tools/web3d/.cache` | the triangulation cache (git-ignored) |
| `WEB3D_FRESH=1` | off | ignore the cache: capture and triangulate again |
| `WEB3D_REUSE=1` | off | trust any cached triangulation, however old: fast re-runs of stages 2 and 3 |
| `WEB3D_CUTOUTS=1` | off | also write `site/public/cutouts/<slug>.webp` (and, for the Armor Line, `cutouts/layers/<slug>/`) |
| `WEB3D_LAYERS=1` | off | with `WEB3D_CUTOUTS=1`: write the story layers for every frame, not just the Armor Line |

The cache is considered fresh while `mesh.npz` is newer than every `.py`, `.json`, `.csv` and
`.npz` under the frame's `src/` (and the Stinger engine's, for frames built on it) and its
`frame.json`.

## Checking a model

```sh
npx @gltf-transform/cli inspect site/public/models/swift.glb
npx @gltf-transform/cli validate site/public/models/swift.glb
```

Every model built on 2026-12-18 and 2026-12-19 validated with no errors and no warnings (the validator only notes that
it cannot look inside `EXT_meshopt_compression`). To look at one, load it in any three.js page with
`GLTFLoader` and `MeshoptDecoder`, apply `explode * t` to each named node, and use the camera from
the metadata; that is what the site's `src/scripts/three/stage.ts` does.

## Troubleshooting

- **A shell-line frame takes ages in stage 1.** Expected: it builds every printed skin, as its own
  `check` does. Later runs reuse the cache; `WEB3D_REUSE=1` skips the freshness check entirely.
- **Node hangs while loading modules on a busy machine.** libuv's io_uring backend can stall for
  minutes under heavy load; `build.sh` sets `UV_USE_IO_URING=0`, which avoids it. Do the same when
  running `optimize.mjs` by hand.
- **`parts without a node after optimisation`.** A part name collided or a mesh was empty; look at
  `.cache/<slug>/raw.json` and the frame's builder names.
- **A part explodes the wrong way.** The rules live in `explode()` in `compose.py`; change them, then
  `WEB3D_REUSE=1 tools/web3d/build.sh <slug>` rebuilds in seconds.

## Licences

The code in this folder is GPL-3.0-or-later, like the rest of the repo's software (`LICENSE`).
The models and cutouts it produces are renderings of the hardware designs and fall under
CERN-OHL-S-2.0 (`LICENSE-HARDWARE`); each GLB says so in `asset.copyright`.
