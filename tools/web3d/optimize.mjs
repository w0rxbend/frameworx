#!/usr/bin/env node
// Stage 3: make a raw frame GLB web-ready, keeping one named node per part.
//
//   node optimize.mjs <in.glb> <out.glb> [--meta raw.json --meta-out out.json] [--max-triangles N] [--max-error E]
//
// dedup + weld, then (only when the model is over its triangle budget) meshoptimizer simplify,
// then meshopt compression (EXT_meshopt_compression, level "high": reorder, quantize to
// KHR_mesh_quantization, octahedral normals). Nothing is joined, flattened or instanced: the site
// moves every part on its own for the exploded view. With --meta, the metadata compose.py wrote is
// completed with the final size, triangle count and compression and written to --meta-out.
// Prints a JSON line with the result.

import { Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { readFileSync, statSync, writeFileSync } from 'node:fs';

const args = process.argv.slice(2);
const [input, output] = args.filter((a, i) => !a.startsWith('--') && !(args[i - 1] || '').startsWith('--'));
const str = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : fallback;
};
const opt = (name, fallback) => Number(str(name, fallback));
const maxTriangles = opt('max-triangles', 220000);
const maxError = opt('max-error', 0.002);
if (!input || !output) {
  console.error('usage: node optimize.mjs <in.glb> <out.glb> [--max-triangles N] [--max-error E]');
  process.exit(2);
}

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });

// triangles drawn for one frame of the whole model: a mesh two nodes share counts twice
const triangles = (doc) => {
  let n = 0;
  for (const node of doc.getRoot().listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    for (const prim of mesh.listPrimitives()) {
      const idx = prim.getIndices();
      n += idx ? idx.getCount() / 3 : prim.getAttribute('POSITION').getCount() / 3;
    }
  }
  return Math.round(n);
};

const doc = await io.read(input);
doc.setLogger(new Logger(Logger.Verbosity.WARN)); // stdout carries the JSON result line only
const before = triangles(doc);
await doc.transform(dedup(), weld());
let simplified = false;
if (before > maxTriangles) {
  // aim for the budget, but never past the error limit (a fraction of each mesh's radius)
  await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio: maxTriangles / before, error: maxError }));
  simplified = true;
}
await doc.transform(
  prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }),
  meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 8 }),
);
await io.write(output, doc);

const nodes = doc.getRoot().listNodes().filter((n) => n.getMesh()).map((n) => n.getName());
const result = {
  input,
  output,
  triangles_in: before,
  triangles: triangles(doc),
  simplified,
  nodes: nodes.length,
  bytes: statSync(output).size,
};
const metaIn = str('meta', null);
if (metaIn) {
  const meta = JSON.parse(readFileSync(metaIn, 'utf8'));
  const missing = meta.parts.map((p) => p.name).filter((n) => !nodes.includes(n));
  if (missing.length) {
    console.error(`parts without a node after optimisation: ${missing.join(', ')}`);
    process.exit(1);
  }
  meta.triangles = result.triangles;
  meta.bytes = result.bytes;
  meta.compression = 'meshopt';
  meta.quantization = { position_bits: 14, normal_bits: 8, extension: 'KHR_mesh_quantization' };
  if (simplified) meta.simplified = { from_triangles: before, max_error: maxError };
  writeFileSync(str('meta-out', metaIn), `${JSON.stringify(meta, null, 1)}\n`);
}
console.log(JSON.stringify(result));
