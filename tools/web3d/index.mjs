#!/usr/bin/env node
// Write <models>/index.json: every frame that has both <slug>.glb and <slug>.json in the folder.
//   node index.mjs <models-dir>
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const dir = process.argv[2];
if (!dir) {
  console.error('usage: node index.mjs <models-dir>');
  process.exit(2);
}
const models = [];
const slugs = readdirSync(dir)
  .filter((f) => f.endsWith('.glb'))
  .map((f) => f.slice(0, -4))
  .sort();
for (const slug of slugs) {
  const f = `${slug}.glb`;
  const metaFile = path.join(dir, `${slug}.json`);
  if (!existsSync(metaFile)) continue;
  const meta = JSON.parse(readFileSync(metaFile, 'utf8'));
  models.push({
    slug,
    name: meta.name ?? slug,
    file: f,
    meta: `${slug}.json`,
    bytes: statSync(path.join(dir, f)).size,
    triangles: meta.triangles ?? null,
    parts: Array.isArray(meta.parts) ? meta.parts.length : null,
    compression: meta.compression ?? null,
  });
}
const index = {
  generator: 'frameworx tools/web3d',
  units: 'mm',
  up: '+Y',
  front: '+Z',
  slugs: models.map((m) => m.slug),
  total_bytes: models.reduce((a, m) => a + m.bytes, 0),
  models,
};
writeFileSync(path.join(dir, 'index.json'), `${JSON.stringify(index, null, 1)}\n`);
console.log(`index.json: ${models.length} models, ${(index.total_bytes / 1e6).toFixed(2)} MB`);
