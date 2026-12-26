#!/usr/bin/env node
// SPDX-License-Identifier: GPL-3.0-or-later
//
// sync-content.mjs: the site's single source of truth is the repository, not this folder.
//
// Runs before `astro dev`, `astro build` and `astro check`. It reads
//   ../frames/*/frame.json, README.md, exports/ (renders, manifest, cut and print files), tests/
//   ../docs/**/*.md, ../docs/nav.json, ../docs/assets/**
//   public/models/ and public/cutouts/ (written by tools/web3d, including the Armor Line's story layers)
// and writes everything the site needs into src/content/generated/ (gitignored):
//   site-data.json    every frame, normalised, plus the numbers the landing page counts up
//   sidebar.json      the Starlight sidebar, from docs/nav.json
//   frames/<slug>.md  each frame README, rewritten for the site
//   docs/docs/**.md   each doc page, with Starlight frontmatter, asides and site links
//   media/**          the images astro:assets optimises (renders, doc figures, cutouts)
//
// Anything may be missing while the rest of the repository is still being produced: optional
// frame.json fields, the docs, the web models. The site then falls back instead of failing.

import { createHash } from 'node:crypto';
import { existsSync, promises as fs, readFileSync, readdirSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { NumberWord, numberWord } from './words.mjs';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = path.resolve(SITE, '..');
const FRAMES_DIR = path.resolve(process.env.FRAMEWORX_FRAMES_DIR ?? path.join(ROOT, 'frames'));
const DOCS_DIR = path.resolve(process.env.FRAMEWORX_DOCS_DIR ?? path.join(ROOT, 'docs'));
const OUT = path.join(SITE, 'src', 'content', 'generated');
const MEDIA = path.join(OUT, 'media');
const PUBLIC = path.join(SITE, 'public');
const CACHE = path.join(SITE, 'node_modules', '.cache', 'frameworx-sync');

const REPO = 'https://github.com/w0rxbend/frameworx';
const BRANCH = 'main';
const BASE = '/frameworx/';
const IMAGE_EXT = new Set(['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.avif']);

const written = new Set();
const warnings = [];
const warn = (msg) => warnings.push(msg);

// ------------------------------------------------------------------------------------------ catalogue

/**
 * Collections in the order the site tells the story, with the frames in their family order. A kicker may be
 * a function of the frames in the line (and of every frame), so its counts are never typed by hand.
 */
const COLLECTIONS = [
  {
    id: 'shell',
    name: 'Shell Line',
    kicker: 'Carbon inside. Hardly a screw in sight.',
    blurb:
      'Carbon skeletons dressed head to toe in printed shells: one parting line, a flush deck, and parts that print without supports.',
    order: ['pebble', 'pearl', 'droplet', 'stingray', 'swift'],
    accent: '#ff6a13',
  },
  {
    id: 'armor',
    name: 'Armor Line',
    kicker: (line) => `${NumberWord(line.length)} personalities. One spare arm for all of them.`,
    blurb:
      'Durable 7-inch frames on one skeleton: four identical 8 mm carbon arms, each off with its motor after two screws, under a printed canopy, tail pod and clip-on shrouds. Same bones, ten very different faces.',
    order: ['griffin', 'badger', 'mirage', 'vulcan', 'blizzard', 'hawk', 'fastback', 'comet', 'eagle', 'valkyrie'],
    accent: '#f59e0b',
  },
  {
    id: 'stinger',
    name: 'Stinger Line',
    kicker: (_line, all) =>
      `One engine. ${NumberWord(all.filter((f) => f.engine === 'stinger' || f.engine === 'engine').length)} frames.`,
    blurb:
      'Open carbon sandwiches built by the Stinger engine: give it hard points, sheets and outlines, and it hands back plates, arms, a printed kit, checks, cut files and a gallery.',
    order: ['stinger', 'hornet', 'dart', 'orb', 'raptor'],
    accent: '#f5b301',
  },
  {
    id: 'tiger',
    name: 'Tiger Line',
    kicker: 'A careful reconstruction, and three new designs in its style.',
    blurb:
      'A measured reconstruction of a commercial 7-inch frame, traced from the owner’s own parts, and three new designs that borrow its look.',
    order: ['tiger-beetle', 'tigerbee', 'tigerbee-lr', 'tiger-beetle-v2'],
    accent: '#14b8a6',
  },
  {
    id: 'specials',
    name: 'Specials',
    kicker: 'The ones that refused to fit in.',
    blurb:
      'Two all-printed frames (a 3.5-inch and its bionic 5-inch sibling), a supercar 5-inch and a box-beam 7.5-inch long-ranger.',
    order: ['swan', 'coral', 'apex', 'longbow'],
    accent: '#a78bfa',
  },
];

const ENGINE_LABEL = {
  standalone: 'Standalone',
  stinger: 'Stinger engine',
  engine: 'Home of the Stinger engine',
};

/** English captions for the render names every frame's gallery code uses. */
const RENDER_CAPTIONS = {
  hero: 'Assembled, front three-quarter',
  complete_side: 'Assembled, from the side',
  complete_top: 'Assembled, from above',
  complete_rear: 'Assembled, from behind',
  complete_back: 'Assembled, straight from behind',
  complete_front: 'Assembled, straight from the front',
  fastening: 'Every screw, through the ghosted skin',
  fastening_under: 'Every screw, from below',
  frame: 'The bare frame',
  frame_exploded: 'The frame, exploded',
  frame_top: 'The bare frame, from above',
  accessories: 'The printed kit',
  nose: 'The nose',
  belly: 'The belly',
  tail: 'The tail',
  low: 'Low angle',
  xray: 'X-ray: everything inside',
  cut_sheet: 'Cut sheet for the carbon',
  skin: 'The shell',
  light_bar: 'The light bar',
  pod: 'A motor pod',
  frame_low: 'The bare frame, low',
  unibody: 'The unibody',
  print_plate: 'On the print bed',
};
const GALLERY_ORDER = [
  'hero',
  'complete_side',
  'complete_top',
  'complete_rear',
  'low',
  'nose',
  'frame',
  'frame_exploded',
  'frame_top',
  'accessories',
  'xray',
  'belly',
  'cut_sheet',
];

// ------------------------------------------------------------------------------------------ helpers

const posix = (p) => p.split(path.sep).join('/');
const repoRel = (abs) => posix(path.relative(ROOT, abs));

function readJson(file, fallback = null) {
  try {
    return JSON.parse(readFileSync(file, 'utf8'));
  } catch (err) {
    if (existsSync(file)) warn(`could not parse ${repoRel(file)}: ${err.message}`);
    return fallback;
  }
}

function readText(file) {
  try {
    return readFileSync(file, 'utf8').replace(/\r\n?/g, '\n');
  } catch {
    return null;
  }
}

function listFiles(dir, { recursive = false, filter = () => true } = {}) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, ent.name);
    if (ent.isDirectory()) {
      if (recursive && !ent.name.startsWith('.') && ent.name !== 'node_modules') {
        out.push(...listFiles(abs, { recursive, filter }));
      }
    } else if (filter(abs)) {
      out.push(abs);
    }
  }
  return out.sort();
}

const isStr = (v) => typeof v === 'string' && v.trim().length > 0;
const isNum = (v) => typeof v === 'number' && Number.isFinite(v);
const strArr = (v) => (Array.isArray(v) ? v.filter(isStr).map((s) => s.trim()) : []);
const humanize = (s) =>
  s
    .replace(/[_-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .replace(/^./, (c) => c.toUpperCase());
const fmtNum = (n) => (Number.isInteger(n) ? String(n) : String(Math.round(n * 10) / 10));

function slugify(s) {
  return s
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9/._-]+/g, '-')
    .replace(/-+/g, '-')
    .replace(/(^|\/)-|-(\/|$)/g, '$1$2');
}

/**
 * Drop HTML from a string: everything between angle brackets goes, and so does every bracket, so no
 * tag can survive (a single regex pass would let nested input such as `<<b>script>` through).
 */
function stripTags(s) {
  let out = '';
  let depth = 0;
  for (const ch of s) {
    if (ch === '<') depth++;
    else if (ch === '>') depth = Math.max(0, depth - 1);
    else if (depth === 0) out += ch;
  }
  return out;
}

/** Strip Markdown to plain text for meta descriptions. */
function plain(md) {
  const text = md
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/(\*\*|__)(.+?)\1/g, '$2')
    .replace(/(\*|_)(.+?)\1/g, '$2');
  return stripTags(text).replace(/\s+/g, ' ').trim();
}

function clip(s, n = 200) {
  if (s.length <= n) return s;
  const cut = s.slice(0, n);
  return `${cut.slice(0, cut.lastIndexOf(' ')).replace(/[,;:.\s]+$/, '')}…`;
}

const escapeHtml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** The file's bytes, or null when it does not exist (read directly: no exists-then-read race). */
function readIfExists(file) {
  try {
    return readFileSync(file);
  } catch (err) {
    if (err?.code === 'ENOENT') return null;
    throw err;
  }
}

async function writeOut(file, content) {
  written.add(path.resolve(file));
  await fs.mkdir(path.dirname(file), { recursive: true });
  const prev = readIfExists(file);
  const next = Buffer.isBuffer(content) ? content : Buffer.from(content);
  if (prev && prev.equals(next)) return; // keep mtimes stable for the dev server
  await fs.writeFile(file, next);
}

/** Copy a repository file into media/ (mirroring its repo path) and return the absolute target. */
async function copyMedia(absSrc) {
  const rel = repoRel(absSrc);
  const target = path.join(MEDIA, rel);
  written.add(path.resolve(target));
  const s = statSync(absSrc);
  if (existsSync(target)) {
    const t = statSync(target);
    if (t.size === s.size && t.mtimeMs >= s.mtimeMs) return target;
  }
  await fs.mkdir(path.dirname(target), { recursive: true });
  await fs.copyFile(absSrc, target);
  return target;
}

// ------------------------------------------------------------------------------------------ cutouts

let sharpMod;
async function getSharp() {
  if (sharpMod === undefined) {
    try {
      sharpMod = (await import('sharp')).default;
    } catch {
      sharpMod = null;
      warn('sharp is not installed: no cutouts, no Open Graph images');
    }
  }
  return sharpMod;
}

/**
 * The renders sit on pure white. For the dark sections the site needs them on transparency.
 * Flood-fill the white that touches the border (so white shells inside the quad stay opaque),
 * then rebuild the anti-aliased rim from the nearest solid pixel. Cached by content hash.
 */
async function makeCutout(absSrc, outAbs, { trim = true } = {}) {
  const sharp = await getSharp();
  if (!sharp) return null;
  const buf = readFileSync(absSrc);
  const key = createHash('sha1').update(buf).update(trim ? 'trim2' : 'full2').digest('hex').slice(0, 16);
  const cached = path.join(CACHE, `${key}.png`);
  written.add(path.resolve(outAbs));
  if (!existsSync(cached)) {
    const { data, info } = await sharp(buf).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
    const { width: w, height: h } = info;
    const n = w * h;
    const BG = 1;
    const RIM = 2;
    const state = new Uint8Array(n);
    const isWhite = (i) => data[i * 4] >= 246 && data[i * 4 + 1] >= 246 && data[i * 4 + 2] >= 246;
    const stack = new Int32Array(n);
    let sp = 0;
    const seed = (i) => {
      if (!state[i] && isWhite(i)) {
        state[i] = BG;
        stack[sp++] = i;
      }
    };
    for (let x = 0; x < w; x++) {
      seed(x);
      seed((h - 1) * w + x);
    }
    for (let y = 0; y < h; y++) {
      seed(y * w);
      seed(y * w + w - 1);
    }
    while (sp > 0) {
      const i = stack[--sp];
      const x = i % w;
      const y = (i - x) / w;
      if (x > 0) seed(i - 1);
      if (x < w - 1) seed(i + 1);
      if (y > 0) seed(i - w);
      if (y < h - 1) seed(i + w);
    }
    // rim: solid pixels that touch the background
    for (let i = 0; i < n; i++) {
      if (state[i]) continue;
      const x = i % w;
      const y = (i - x) / w;
      if (
        (x > 0 && state[i - 1] === BG) ||
        (x < w - 1 && state[i + 1] === BG) ||
        (y > 0 && state[i - w] === BG) ||
        (y < h - 1 && state[i + w] === BG)
      ) {
        state[i] = RIM;
      }
    }
    const out = Buffer.alloc(n * 4);
    let minX = w;
    let minY = h;
    let maxX = -1;
    let maxY = -1;
    for (let i = 0; i < n; i++) {
      const o = i * 4;
      if (state[i] === BG) {
        out[o + 3] = 0;
        continue;
      }
      let r = data[o];
      let g = data[o + 1];
      let b = data[o + 2];
      let a = 255;
      if (state[i] === RIM) {
        // colour of the nearest solid neighbour, coverage from how far towards white the rim went
        const x = i % w;
        const y = (i - x) / w;
        let best = -1;
        for (let dy = -2; dy <= 2 && best < 0; dy++) {
          for (let dx = -2; dx <= 2; dx++) {
            const xx = x + dx;
            const yy = y + dy;
            if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
            const j = yy * w + xx;
            if (!state[j]) {
              best = j;
              break;
            }
          }
        }
        if (best >= 0) {
          const q = best * 4;
          const or = data[q];
          const og = data[q + 1];
          const ob = data[q + 2];
          const span = Math.max(255 - or, 255 - og, 255 - ob, 1);
          const cov = Math.max(255 - r, 255 - g, 255 - b) / span;
          a = Math.round(Math.max(0, Math.min(1, cov)) * 255);
          r = or;
          g = og;
          b = ob;
        } else {
          a = 255 - Math.min(r, g, b);
        }
      }
      out[o] = r;
      out[o + 1] = g;
      out[o + 2] = b;
      out[o + 3] = a;
      if (a > 8) {
        const x = i % w;
        const y = (i - x) / w;
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
    }
    let img = sharp(out, { raw: { width: w, height: h, channels: 4 } });
    if (trim && maxX > minX && maxY > minY) {
      const pad = Math.round(Math.max(maxX - minX, maxY - minY) * 0.03);
      const left = Math.max(0, minX - pad);
      const top = Math.max(0, minY - pad);
      img = img.extract({
        left,
        top,
        width: Math.min(w, maxX + pad + 1) - left,
        height: Math.min(h, maxY + pad + 1) - top,
      });
    }
    await fs.mkdir(CACHE, { recursive: true });
    await img.png({ compressionLevel: 6 }).toFile(cached);
  }
  const want = readFileSync(cached);
  const have = readIfExists(outAbs);
  if (!have || !have.equals(want)) {
    await fs.mkdir(path.dirname(outAbs), { recursive: true });
    await fs.writeFile(outAbs, want);
  }
  return outAbs;
}

/** A cutout the web3d tooling made for a frame, if there is one (any of a few sensible names). */
function findWeb3dCutout(slug) {
  const dir = path.join(PUBLIC, 'cutouts');
  if (!existsSync(dir)) return null;
  const candidates = [];
  for (const ext of ['png', 'webp', 'avif']) {
    candidates.push(
      path.join(dir, `${slug}.${ext}`),
      path.join(dir, `${slug}-hero.${ext}`),
      path.join(dir, `${slug}_hero.${ext}`),
      path.join(dir, slug, `hero.${ext}`),
      path.join(dir, slug, `${slug}.${ext}`),
    );
  }
  return candidates.find((f) => existsSync(f)) ?? null;
}

/** The registered skeleton / armored pictures tools/web3d draws for the Armor Line story, if any. */
async function web3dLayers(slug) {
  const dir = path.join(PUBLIC, 'cutouts', 'layers', slug);
  const out = {};
  for (const name of ['skeleton', 'armored']) {
    const src = ['webp', 'png', 'avif'].map((ext) => path.join(dir, `${name}.${ext}`)).find((f) => existsSync(f));
    if (!src) return null;
    const target = path.join(MEDIA, 'cutouts', 'layers', slug, `${name}${path.extname(src)}`);
    written.add(path.resolve(target));
    await fs.mkdir(path.dirname(target), { recursive: true });
    if (!existsSync(target) || !readFileSync(target).equals(readFileSync(src))) await fs.copyFile(src, target);
    out[name] = posix(path.relative(OUT, target));
  }
  return out;
}

// ------------------------------------------------------------------------------------------ markdown

const ALERT = { NOTE: 'note', TIP: 'tip', IMPORTANT: 'important', WARNING: 'warning', CAUTION: 'caution' };
const STARLIGHT_ASIDE = {
  note: ['note', ''],
  tip: ['tip', ''],
  important: ['note', 'Important'],
  warning: ['caution', 'Warning'],
  caution: ['danger', 'Caution'],
};

/**
 * Rewrites one Markdown file for the site.
 *   repoFile: absolute path of the source (links resolve against it)
 *   outFile:  absolute path the result is written to (images are linked relative to it)
 *   mode:     'docs' (Starlight asides) or 'frame' (HTML callouts)
 */
async function transformMarkdown(src, { repoFile, outFile, mode, ctx }) {
  const lines = src.replace(/\r\n?/g, '\n').split('\n');
  let title = null;
  let i = 0;
  while (i < lines.length && lines[i].trim() === '') i++;
  const h1 = lines[i]?.match(/^#\s+(.+?)\s*#*\s*$/);
  if (h1) {
    title = plain(h1[1]);
    lines.splice(i, 1);
  }

  // the description: the first real paragraph after the title
  let description = '';
  {
    let j = 0;
    let fenced = false;
    while (j < lines.length) {
      const l = lines[j];
      if (/^\s*(```|~~~)/.test(l)) fenced = !fenced;
      if (!fenced && l.trim() && !/^\s*([#>|<!\-*+]|\d+\.|```|~~~)/.test(l)) {
        const para = [];
        while (j < lines.length && lines[j].trim()) para.push(lines[j++]);
        description = plain(para.join(' '));
        if (description) break;
      }
      j++;
    }
  }

  const out = [];
  const images = [];
  let fence = null; // { marker, lang, buf }
  let droppedHero = false;
  for (let k = 0; k < lines.length; k++) {
    const line = lines[k];
    const fm = line.match(/^(\s*)(```+|~~~+)\s*([\w+-]*)/);
    if (fence) {
      if (fm && fm[2].startsWith(fence.marker[0]) && fm[2].length >= fence.marker.length && !fm[3]) {
        if (fence.lang === 'mermaid') {
          // data-pagefind-ignore: diagram source (node ids, arrows) is noise in the search index
          out.push(`<pre class="mermaid not-content" data-mermaid data-pagefind-ignore>${escapeHtml(fence.buf.join('\n'))}</pre>`);
        } else {
          out.push(...fence.raw, line);
        }
        fence = null;
      } else {
        fence.buf.push(line);
        fence.raw.push(line);
      }
      continue;
    }
    if (fm) {
      fence = { marker: fm[2], lang: fm[3].toLowerCase(), buf: [], raw: [line] };
      if (fence.lang !== 'mermaid') fence.raw = [line];
      continue;
    }

    // GitHub alerts -> asides
    const alert = line.match(/^\s*>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$/i);
    if (alert) {
      const kind = ALERT[alert[1].toUpperCase()];
      const body = [];
      if (alert[2].trim()) body.push(alert[2]);
      while (k + 1 < lines.length && /^\s*>/.test(lines[k + 1])) {
        k++;
        body.push(lines[k].replace(/^\s*>\s?/, ''));
      }
      const inner = [];
      for (const b of body) inner.push(await rewriteLine(b, { repoFile, outFile, images, ctx }));
      if (mode === 'docs') {
        const [type, label] = STARLIGHT_ASIDE[kind];
        out.push(`:::${type}${label ? `[${label}]` : ''}`, ...inner, ':::');
      } else {
        out.push(
          `<aside class="callout callout-${kind}" aria-label="${humanize(kind)}">`,
          `<p class="callout-title">${humanize(kind)}</p>`,
          '',
          ...inner,
          '',
          '</aside>',
        );
      }
      continue;
    }

    // a frame page already shows the hero: drop the README's own hero picture near the top
    if (mode === 'frame' && !droppedHero && k < 12 && /^!\[[^\]]*\]\((\.\/)?exports\/renders\/hero\.png\)\s*$/.test(line.trim())) {
      droppedHero = true;
      continue;
    }
    out.push(await rewriteLine(line, { repoFile, outFile, images, ctx }));
  }
  if (fence) out.push(...fence.raw); // unterminated fence: leave it as it was

  // collapse runs of blank lines
  const body = out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
  return { title, description, body, images };
}

const LINK_RE = /(`+)[\s\S]*?\1|(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(\s+"[^"]*")?\s*\)|(<img\b[^>]*?\bsrc=")([^"]+)(")/g;
const REF_RE = /^(\s*\[[^\]]+\]:\s*)(\S+)(.*)$/;

async function rewriteLine(line, opts) {
  const ref = line.match(REF_RE);
  if (ref && !line.trim().startsWith('[!')) {
    const target = await rewriteTarget(ref[2], { ...opts, image: false });
    return `${ref[1]}${target}${ref[3]}`;
  }
  const parts = [];
  let last = 0;
  for (const m of line.matchAll(LINK_RE)) {
    parts.push(line.slice(last, m.index));
    last = m.index + m[0].length;
    if (m[1]) {
      parts.push(m[0]); // inline code: untouched
    } else if (m[6]) {
      const t = await rewriteTarget(m[7], { ...opts, image: true, html: true });
      parts.push(`${m[6]}${t}${m[8]}`);
    } else {
      const isImg = m[2] === '!';
      const t = await rewriteTarget(m[4], { ...opts, image: isImg });
      parts.push(`${m[2]}[${m[3]}](${t}${m[5] ?? ''})`);
    }
  }
  parts.push(line.slice(last));
  return parts.join('');
}

function docRoute(docId) {
  const id = docId.replace(/(^|\/)(README|index)$/i, '').replace(/\/$/, '');
  return `${BASE}docs/${id ? `${slugify(id)}/` : ''}`;
}

async function rewriteTarget(target, { repoFile, outFile, image, html, images, ctx }) {
  if (!target || /^([a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) return target;
  if (target.startsWith('/')) return target; // already site-absolute
  const m = target.match(/^([^#?]*)([?#].*)?$/);
  const pathPart = decodeURI(m[1]);
  const suffix = m[2] ?? '';
  if (!pathPart) return target;
  const abs = path.resolve(path.dirname(repoFile), pathPart);
  const rel = repoRel(abs);
  if (rel.startsWith('..')) return target; // outside the repository: leave it
  const ext = path.extname(abs).toLowerCase();

  if (IMAGE_EXT.has(ext) && existsSync(abs)) {
    if (image && !html) {
      const copied = await copyMedia(abs);
      images.push(rel);
      let r = posix(path.relative(path.dirname(outFile), copied));
      if (!r.startsWith('.')) r = `./${r}`;
      return r;
    }
    return `https://raw.githubusercontent.com/w0rxbend/frameworx/${BRANCH}/${rel}`;
  }
  // frame READMEs and frame folders -> the frame's product page
  const fr = rel.match(/^frames\/([^/]+)(\/README\.md|\/)?$/i);
  if (fr && ctx.frameSlugs.has(fr[1])) return `${BASE}frames/${fr[1]}/${suffix.startsWith('#') ? suffix : ''}`;
  // docs -> doc routes
  if (rel.startsWith('docs/') && ext === '.md' && existsSync(abs)) {
    return `${docRoute(rel.slice(5, -3))}${suffix}`;
  }
  if (rel === 'docs' || rel === 'docs/') return `${BASE}docs/`;
  // anything else in the repository -> GitHub
  const isDir = existsSync(abs) && statSync(abs).isDirectory();
  return `${REPO}/${isDir ? 'tree' : 'blob'}/${BRANCH}/${encodeURI(rel)}${suffix}`;
}

// ------------------------------------------------------------------------------------------ frames

/** "44/44 frame checks, 14/14 printed parts (7/7 each)" -> its counts; what stands in brackets counts nothing twice. */
function parseChecks(s) {
  if (!isStr(s)) return [];
  const out = [];
  for (const m of s.replace(/\([^()]*\)/g, '').matchAll(/(\d+)\s*\/\s*(\d+)\s*([^,;:.]*)/g)) {
    out.push({ pass: Number(m[1]), total: Number(m[2]), label: m[3].trim() || 'checks' });
  }
  return out;
}

function testNames(frameDir) {
  const files = listFiles(path.join(frameDir, 'tests'), { recursive: true, filter: (f) => f.endsWith('.py') });
  const names = [];
  for (const f of files) {
    const src = readText(f) ?? '';
    for (const m of src.matchAll(/^(?:async\s+)?def\s+(test_\w+)\s*\(/gm)) {
      names.push({ file: repoRel(f), name: m[1] });
    }
  }
  return names;
}

function count(dir, exts) {
  return listFiles(dir, { filter: (f) => exts.includes(path.extname(f).toLowerCase()) }).length;
}

function cleanDisplay(name, sizeLabel, display) {
  // "Tigerbee LR" + "7\" LR" -> "Tigerbee 7\" LR": words of the size label are not repeated in the name
  const sizeWords = new Set(sizeLabel.split(/\s+/).filter((w) => /^[A-Za-z]+$/.test(w)));
  const base = name
    .split(/\s+/)
    .filter((w) => !sizeWords.has(w))
    .join(' ');
  if (isStr(display) && !/(\b[A-Za-z]{2,}\b).*\b\1\b/.test(display)) return { base, display };
  return { base, display: `${base} ${sizeLabel}`.trim() };
}

async function loadFrame(dir, ctx) {
  const slug = path.basename(dir);
  const fj = readJson(path.join(dir, 'frame.json'));
  if (!fj) {
    warn(`frames/${slug}: no readable frame.json, skipped`);
    return null;
  }
  const name = isStr(fj.name) ? fj.name : humanize(slug);
  const sizeLabel = isStr(fj.size_label) ? fj.size_label : isNum(fj.size_in) ? `${fmtNum(fj.size_in)}"` : '';
  const { base, display } = cleanDisplay(name, sizeLabel, fj.display_name);
  const collection = COLLECTIONS.some((c) => c.id === fj.collection) ? fj.collection : 'specials';
  if (collection !== fj.collection) warn(`frames/${slug}: unknown collection ${JSON.stringify(fj.collection)}, shown with the Specials`);
  const coll = COLLECTIONS.find((c) => c.id === collection);
  const exportsDir = path.join(dir, 'exports');
  const rendersDir = path.join(exportsDir, 'renders');
  const manifest = readJson(path.join(exportsDir, 'manifest.json'), {});

  // images: hero, gallery
  const heroRel = isStr(fj.hero) ? fj.hero : 'exports/renders/hero.png';
  const heroAbs = path.join(dir, heroRel);
  let hero = null;
  if (existsSync(heroAbs)) hero = posix(path.relative(OUT, await copyMedia(heroAbs)));
  else warn(`frames/${slug}: hero render ${heroRel} is missing`);

  const gallery = [];
  const seen = new Set();
  const pushGallery = async (relFile, caption) => {
    const abs = path.join(dir, relFile);
    if (seen.has(abs) || !existsSync(abs) || !IMAGE_EXT.has(path.extname(abs).toLowerCase())) return;
    seen.add(abs);
    const copied = await copyMedia(abs);
    gallery.push({ image: posix(path.relative(OUT, copied)), caption: caption || RENDER_CAPTIONS[path.parse(abs).name] || humanize(path.parse(abs).name) });
  };
  if (Array.isArray(fj.gallery) && fj.gallery.length) {
    for (const g of fj.gallery) {
      if (isStr(g)) await pushGallery(g, '');
      else if (g && isStr(g.file)) await pushGallery(g.file, isStr(g.caption) ? g.caption.trim() : '');
    }
  } else {
    for (const n of GALLERY_ORDER) {
      if (gallery.length >= 10) break;
      await pushGallery(`exports/renders/${n}.png`, RENDER_CAPTIONS[n]);
    }
  }

  // cutouts for dark sections: web3d's if it made one, else our own
  let cutout = null;
  const web3d = findWeb3dCutout(slug);
  if (web3d) {
    const target = path.join(MEDIA, 'cutouts', 'web3d', `${slug}${path.extname(web3d)}`);
    written.add(path.resolve(target));
    await fs.mkdir(path.dirname(target), { recursive: true });
    if (!existsSync(target) || !readFileSync(target).equals(readFileSync(web3d))) await fs.copyFile(web3d, target);
    cutout = posix(path.relative(OUT, target));
  } else if (existsSync(heroAbs)) {
    const made = await makeCutout(heroAbs, path.join(MEDIA, 'cutouts', slug, 'hero.png'));
    if (made) cutout = posix(path.relative(OUT, made));
  }

  const layers = await web3dLayers(slug);

  // downloads
  const downloads = { cnc: [], print: [], assembly: [] };
  const fromJson = fj.downloads && typeof fj.downloads === 'object' ? fj.downloads : null;
  for (const key of Object.keys(downloads)) {
    const listed = fromJson ? strArr(fromJson[key]) : [];
    const files = listed.length
      ? listed.filter((f) => existsSync(path.join(dir, f)))
      : key === 'cnc'
        ? listFiles(path.join(exportsDir, 'cnc'), { filter: (f) => f.endsWith('.dxf') }).map((f) => posix(path.relative(dir, f)))
        : key === 'print'
          ? listFiles(path.join(exportsDir, 'print', 'stl'), { filter: (f) => f.endsWith('.stl') }).map((f) => posix(path.relative(dir, f)))
          : listFiles(path.join(exportsDir, 'assembly')).map((f) => posix(path.relative(dir, f)));
    downloads[key] = files.map((f) => ({
      file: f,
      name: path.basename(f),
      url: `${REPO}/raw/${BRANCH}/frames/${slug}/${encodeURI(f)}`,
      bytes: existsSync(path.join(dir, f)) ? statSync(path.join(dir, f)).size : 0,
    }));
  }

  // numbers
  const tests = testNames(dir);
  // a verified block counts only once it holds a real run: "PENDING" or zero tests means not yet
  const rawVerified = fj.verified && typeof fj.verified === 'object' ? fj.verified : null;
  const verified =
    rawVerified && isNum(rawVerified.tests) && rawVerified.tests > 0 && !/pending/i.test(String(rawVerified.checks ?? ''))
      ? rawVerified
      : null;
  const counts = {
    tests: verified && isNum(verified.tests) ? verified.tests : tests.length,
    testsVerified: Boolean(verified && isNum(verified.tests)),
    testFunctions: tests.length,
    printParts: count(path.join(exportsDir, 'print', 'stl'), ['.stl']),
    cncFiles: count(path.join(exportsDir, 'cnc'), ['.dxf']),
    stepFiles: listFiles(exportsDir, { recursive: true, filter: (f) => /\.(step|stp)$/i.test(f) }).length,
    threeMf: count(path.join(exportsDir, 'print', '3mf'), ['.3mf']),
    fcstd: listFiles(exportsDir, { recursive: true, filter: (f) => /\.fcstd$/i.test(f) }).length,
    renders: listFiles(rendersDir, { recursive: true, filter: (f) => f.endsWith('.png') }).length,
    exportFiles: listFiles(exportsDir, { recursive: true }).length,
  };

  // specs: frame.json's, else the few facts frame.json and the exports state themselves
  let specs = [];
  if (fj.specs && typeof fj.specs === 'object' && !Array.isArray(fj.specs)) {
    specs = Object.entries(fj.specs)
      .filter(([k, v]) => isStr(k) && (isStr(v) || isNum(v)))
      .map(([k, v]) => ({ label: k, value: String(v) }));
  }
  if (!specs.length) {
    if (isNum(fj.wheelbase_mm)) specs.push({ label: 'Wheelbase', value: `${fmtNum(fj.wheelbase_mm)} mm` });
    if (isNum(fj.props_in)) specs.push({ label: 'Props', value: `${fmtNum(fj.props_in)}"` });
    if (isStr(fj.role)) specs.push({ label: 'Class', value: fj.role });
    specs.push({ label: 'Collection', value: coll.name });
    specs.push({ label: 'Built by', value: ENGINE_LABEL[fj.engine] ?? 'Standalone' });
    if (counts.cncFiles) specs.push({ label: 'Carbon cut files', value: `${counts.cncFiles} DXF` });
    if (counts.printParts) specs.push({ label: 'Printed parts', value: `${counts.printParts} STL / 3MF` });
  }

  // lineage: frame.json's, plus the engine relation frame.json states with `engine`
  const lineage = [];
  if (Array.isArray(fj.lineage)) {
    for (const l of fj.lineage) {
      if (l && isStr(l.slug) && ctx.frameSlugs.has(l.slug) && l.slug !== slug) {
        lineage.push({ slug: l.slug, relation: isStr(l.relation) ? l.relation.trim() : 'related to' });
      }
    }
  }
  if (fj.engine === 'stinger' && !lineage.some((l) => l.slug === 'stinger') && ctx.frameSlugs.has('stinger')) {
    lineage.push({ slug: 'stinger', relation: 'built on the engine of' });
  }

  // the README
  let readme = null;
  const readmeSrc = readText(path.join(dir, 'README.md'));
  if (readmeSrc) {
    const outFile = path.join(OUT, 'frames', `${slug}.md`);
    const t = await transformMarkdown(readmeSrc, { repoFile: path.join(dir, 'README.md'), outFile, mode: 'frame', ctx });
    const fm = ['---', `slug: ${JSON.stringify(slug)}`, `title: ${JSON.stringify(t.title ?? display)}`, '---', ''];
    await writeOut(outFile, `${fm.join('\n')}${t.body}\n`);
    readme = { title: t.title ?? display, description: t.description };
  } else {
    warn(`frames/${slug}: no README.md`);
  }

  // model from tools/web3d
  let model = null;
  if (ctx.models.has(slug)) {
    const meta = readJson(path.join(PUBLIC, 'models', `${slug}.json`), {});
    const glbName = isStr(meta.file) ? meta.file : `${slug}.glb`;
    if (existsSync(path.join(PUBLIC, 'models', glbName))) {
      model = {
        glb: `${BASE}models/${glbName}`,
        meta: `${BASE}models/${slug}.json`,
        bytes: statSync(path.join(PUBLIC, 'models', glbName)).size,
        triangles: isNum(meta.triangles) ? meta.triangles : null,
        parts: Array.isArray(meta.parts) ? meta.parts.length : null,
        compression: isStr(meta.compression) ? meta.compression : null,
      };
    }
  }

  const summary = isStr(fj.summary) ? fj.summary.trim() : readme?.description ?? '';
  return {
    slug,
    name,
    baseName: base,
    sizeLabel,
    displayName: display,
    sizeIn: isNum(fj.size_in) ? fj.size_in : null,
    propsIn: isNum(fj.props_in) ? fj.props_in : null,
    wheelbaseMm: isNum(fj.wheelbase_mm) ? fj.wheelbase_mm : null,
    collection,
    collectionName: coll.name,
    engine: isStr(fj.engine) ? fj.engine : 'standalone',
    engineLabel: ENGINE_LABEL[fj.engine] ?? 'Standalone',
    package: isStr(fj.package) ? fj.package : slug,
    cli: isStr(fj.cli) ? fj.cli : slug,
    role: isStr(fj.role) ? fj.role.trim() : '',
    summary,
    tagline: isStr(fj.tagline) ? fj.tagline.trim() : '',
    highlights: strArr(fj.highlights),
    specs,
    accent: isStr(fj.accent) && /^#[0-9a-f]{6}$/i.test(fj.accent.trim()) ? fj.accent.trim() : coll.accent,
    materials: strArr(fj.materials),
    tags: strArr(fj.tags),
    hero,
    cutout,
    layers,
    gallery,
    downloads,
    lineage,
    verified: verified
      ? {
          checks: isStr(verified.checks) ? verified.checks.trim() : '',
          checkItems: parseChecks(verified.checks),
          openDefects: Number(/(\d+) open defects?\b/.exec(String(verified.checks ?? ''))?.[1] ?? 0),
          tests: isNum(verified.tests) ? verified.tests : null,
          date: isStr(verified.date) ? verified.date : '',
        }
      : null,
    tests: tests.slice(0, 40),
    counts,
    massCarbonG: isNum(manifest.carbon_mass_g)
      ? manifest.carbon_mass_g
      : isNum(manifest?.mass_g?.carbon)
        ? manifest.mass_g.carbon
        : null,
    readme: Boolean(readme),
    model,
    links: {
      release: `${REPO}/releases/latest/download/${slug}-exports.zip`,
      browse: `${REPO}/tree/${BRANCH}/frames/${slug}`,
      readme: `${REPO}/blob/${BRANCH}/frames/${slug}/README.md`,
    },
  };
}

function discoverModels() {
  const dir = path.join(PUBLIC, 'models');
  const slugs = new Set();
  if (!existsSync(dir)) return slugs;
  const idx = readJson(path.join(dir, 'index.json'));
  const fromIndex = Array.isArray(idx)
    ? idx
    : Array.isArray(idx?.models)
      ? idx.models
      : Array.isArray(idx?.slugs)
        ? idx.slugs
        : Array.isArray(idx?.frames)
          ? idx.frames
          : null;
  if (fromIndex) {
    for (const e of fromIndex) {
      const s = typeof e === 'string' ? e : e?.slug;
      if (isStr(s)) slugs.add(s);
    }
  } else {
    for (const f of listFiles(dir, { filter: (f) => f.endsWith('.glb') })) slugs.add(path.basename(f, '.glb'));
  }
  return slugs;
}

/** A real params.py excerpt for the "from code to carbon" panel. */
function codeSnippet() {
  const rel = 'frames/swift/src/swift/params.py';
  const src = readText(path.join(ROOT, rel));
  if (!src) return null;
  const lines = src.split('\n');
  const from = lines.findIndex((l) => /^PROP_D\s*=/.test(l));
  const to = lines.findIndex((l) => /^MOTOR_BORE\s*=/.test(l));
  const fn = lines.findIndex((l) => /^def arm_width\(/.test(l));
  const pick = [];
  if (from >= 0 && to >= from) pick.push({ start: from + 1, lines: lines.slice(from, to + 1) });
  if (fn >= 0) {
    let end = fn + 1;
    while (end < lines.length && (lines[end].startsWith(' ') || lines[end].trim() === '')) end++;
    while (end > fn && lines[end - 1].trim() === '') end--;
    pick.push({ start: fn + 1, lines: lines.slice(fn, end) });
  }
  if (!pick.length) {
    const start = lines.findIndex((l, k) => k > 0 && /^[A-Z_]+\s*=/.test(l));
    if (start < 0) return null;
    pick.push({ start: start + 1, lines: lines.slice(start, start + 18) });
  }
  const code = pick.map((p) => p.lines.join('\n')).join('\n\n\n');
  return { file: rel, url: `${REPO}/blob/${BRANCH}/${rel}`, code, firstLine: pick[0].start };
}

// ------------------------------------------------------------------------------------------ docs

async function syncDocs(ctx) {
  const docsOut = path.join(OUT, 'docs', 'docs');
  if (!existsSync(DOCS_DIR)) {
    warn('docs/ is missing: the docs section shows a placeholder');
    return { pages: [], sidebar: [] };
  }
  const files = listFiles(DOCS_DIR, { recursive: true, filter: (f) => f.endsWith('.md') });
  const pages = [];
  for (const f of files) {
    const relDoc = posix(path.relative(DOCS_DIR, f)).slice(0, -3); // e.g. guides/3d-printing
    const isIndex = /^(README|index)$/i.test(relDoc);
    const id = isIndex ? '' : slugify(relDoc);
    const outFile = isIndex ? path.join(docsOut, 'index.md') : path.join(docsOut, `${id}.md`);
    const src = readText(f) ?? '';
    const t = await transformMarkdown(src, { repoFile: f, outFile, mode: 'docs', ctx });
    const title = t.title ?? humanize(path.basename(relDoc));
    const description = clip(t.description || `${title}: frameworx documentation.`, 200);
    const fm = [
      '---',
      `title: ${JSON.stringify(isIndex ? 'Documentation' : title)}`,
      `description: ${JSON.stringify(description)}`,
      `editUrl: ${JSON.stringify(`${REPO}/edit/${BRANCH}/${repoRel(f)}`)}`,
      ...(isIndex ? ['sidebar:', '  label: "Overview"'] : []),
      '---',
      '',
    ];
    await writeOut(outFile, `${fm.join('\n')}${t.body}\n`);
    pages.push({ key: relDoc, id: isIndex ? 'docs' : `docs/${id}`, title, description, route: docRoute(relDoc) });
  }

  if (!pages.some((p) => p.id === 'docs')) {
    // no docs/README.md: an index made from the pages that exist
    const outFile = path.join(docsOut, 'index.md');
    const body = pages.map((p) => `- [${p.title}](${p.route}) — ${p.description}`).join('\n');
    await writeOut(
      outFile,
      `---\ntitle: "Documentation"\ndescription: "Guides, concepts and reference for the frameworx FPV frames."\nsidebar:\n  label: "Overview"\neditUrl: false\n---\n\nEverything about building, checking, exporting and flying the frameworx frames.\n\n${body}\n`,
    );
    pages.push({ key: 'README', id: 'docs', title: 'Documentation', description: '', route: `${BASE}docs/` });
  }

  // sidebar from docs/nav.json; pages it does not list go into "More"
  const nav = readJson(path.join(DOCS_DIR, 'nav.json'), null);
  const byKey = new Map(pages.map((p) => [p.key.toLowerCase(), p]));
  const used = new Set(['readme', 'index']);
  const sidebar = [{ label: 'Overview', slug: 'docs' }];
  if (Array.isArray(nav)) {
    for (const group of nav) {
      if (!group || !isStr(group.label) || !Array.isArray(group.items)) continue;
      const items = [];
      for (const it of group.items) {
        const key = (isStr(it) ? it : isStr(it?.path) ? it.path : isStr(it?.slug) ? it.slug : '').replace(/\.md$/, '');
        const page = byKey.get(key.toLowerCase());
        if (!page) {
          if (key) warn(`docs/nav.json lists "${key}" but docs/${key}.md does not exist`);
          continue;
        }
        used.add(key.toLowerCase());
        items.push(isStr(it?.label) ? { label: it.label, slug: page.id } : { slug: page.id });
      }
      if (items.length) sidebar.push({ label: group.label, items });
    }
  }
  const rest = pages.filter((p) => !used.has(p.key.toLowerCase()) && p.id !== 'docs');
  if (rest.length) {
    if (!Array.isArray(nav)) {
      // group by folder
      const groups = new Map();
      for (const p of rest) {
        const g = p.key.includes('/') ? humanize(p.key.split('/')[0]) : 'Start here';
        if (!groups.has(g)) groups.set(g, []);
        groups.get(g).push({ slug: p.id });
      }
      for (const [label, items] of groups) sidebar.push({ label, items });
    } else {
      sidebar.push({ label: 'More', collapsed: true, items: rest.map((p) => ({ slug: p.id })) });
    }
  }
  sidebar.push({
    label: 'The frames',
    collapsed: true,
    items: ctx.frameOrder.map((f) => ({ label: f.displayName, link: `/frames/${f.slug}/` })),
  });
  return { pages, sidebar };
}

// ------------------------------------------------------------------------------------------ Open Graph image

async function openGraphImage(frames) {
  const sharp = await getSharp();
  const target = path.join(PUBLIC, 'og', 'frameworx.jpg');
  const flagship = frames.find((f) => f.slug === 'swift') ?? frames[0];
  if (!sharp || !flagship?.hero) return;
  const src = path.join(OUT, flagship.hero);
  const key = createHash('sha1').update(readFileSync(src)).update('og3').digest('hex').slice(0, 16);
  const cached = path.join(CACHE, `og-${key}.jpg`);
  if (!existsSync(cached)) {
    await fs.mkdir(CACHE, { recursive: true });
    await sharp(src)
      .resize(1200, 630, { fit: 'contain', background: '#ffffff' })
      .jpeg({ quality: 84, mozjpeg: true })
      .toFile(cached);
  }
  await fs.mkdir(path.dirname(target), { recursive: true });
  const want = readFileSync(cached);
  const have = readIfExists(target);
  if (!have || !have.equals(want)) await fs.writeFile(target, want);
}

async function prune(dir) {
  if (!existsSync(dir)) return;
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    const abs = path.join(dir, ent.name);
    if (ent.isDirectory()) {
      await prune(abs);
      if (!readdirSync(abs).length) await fs.rmdir(abs);
    } else if (!written.has(path.resolve(abs))) {
      await fs.unlink(abs);
    }
  }
}

// ------------------------------------------------------------------------------------------ main

async function main() {
  const t0 = Date.now();
  await fs.mkdir(OUT, { recursive: true });
  const frameDirs = existsSync(FRAMES_DIR)
    ? readdirSync(FRAMES_DIR, { withFileTypes: true })
        .filter((d) => d.isDirectory() && existsSync(path.join(FRAMES_DIR, d.name, 'frame.json')))
        .map((d) => path.join(FRAMES_DIR, d.name))
    : [];
  const ctx = { frameSlugs: new Set(frameDirs.map((d) => path.basename(d))), models: discoverModels(), frameOrder: [] };

  const loaded = [];
  for (const d of frameDirs) {
    const f = await loadFrame(d, ctx);
    if (f) loaded.push(f);
  }
  const rank = (f) => {
    const ci = COLLECTIONS.findIndex((c) => c.id === f.collection);
    const oi = COLLECTIONS[ci].order.indexOf(f.slug);
    return ci * 100 + (oi < 0 ? 50 : oi);
  };
  const frames = loaded.sort((a, b) => rank(a) - rank(b) || a.slug.localeCompare(b.slug));
  ctx.frameOrder = frames;

  // reverse lineage: who derives from whom, so both pages link
  for (const f of frames) {
    f.descendants = frames
      .filter((g) => g.lineage.some((l) => l.slug === f.slug))
      .map((g) => ({ slug: g.slug, relation: g.lineage.find((l) => l.slug === f.slug).relation }));
  }

  const docs = await syncDocs(ctx);

  // landing story stills: Swift's own renders on transparency, one canvas so they cross-fade in register
  const story = [];
  const swiftDir = path.join(FRAMES_DIR, 'swift', 'exports', 'renders');
  for (const n of ['hero', 'frame', 'frame_exploded']) {
    const abs = path.join(swiftDir, `${n}.png`);
    if (!existsSync(abs)) continue;
    const made = await makeCutout(abs, path.join(MEDIA, 'cutouts', 'swift', `story-${n}.png`), { trim: false });
    if (made) story.push({ name: n, image: posix(path.relative(OUT, made)), caption: RENDER_CAPTIONS[n] });
  }

  const sizes = frames.map((f) => f.sizeIn).filter(isNum);
  const lines = COLLECTIONS.filter((c) => frames.some((f) => f.collection === c.id)).length;
  const stats = {
    frames: frames.length,
    framesWord: numberWord(frames.length),
    lines,
    linesWord: numberWord(lines),
    tests: frames.reduce((s, f) => s + f.counts.tests, 0),
    testsAllVerified: frames.length > 0 && frames.every((f) => f.counts.testsVerified),
    testFunctions: frames.reduce((s, f) => s + f.counts.testFunctions, 0),
    printParts: frames.reduce((s, f) => s + f.counts.printParts, 0),
    cncFiles: frames.reduce((s, f) => s + f.counts.cncFiles, 0),
    stepFiles: frames.reduce((s, f) => s + f.counts.stepFiles, 0),
    renders: frames.reduce((s, f) => s + f.counts.renders, 0),
    exportFiles: frames.reduce((s, f) => s + f.counts.exportFiles, 0),
    checks: frames.reduce((s, f) => s + (f.verified?.checkItems ?? []).reduce((a, c) => a + c.pass, 0), 0),
    openDefectFrames: frames.filter((f) => f.verified?.openDefects).length,
    sizeMin: sizes.length ? Math.min(...sizes) : null,
    sizeMax: sizes.length ? Math.max(...sizes) : null,
    engineFrames: frames.filter((f) => f.engine === 'stinger' || f.engine === 'engine').length,
    models: frames.filter((f) => f.model).length,
  };

  const data = {
    generatedAt: new Date().toISOString(),
    repo: REPO,
    collections: COLLECTIONS.map(({ order, kicker, ...c }) => {
      const line = frames.filter((f) => f.collection === c.id);
      return { ...c, kicker: typeof kicker === 'function' ? kicker(line, frames) : kicker, slugs: line.map((f) => f.slug) };
    }),
    frames,
    stats,
    snippet: codeSnippet(),
    story,
    docs: { available: docs.pages.length > 1 || existsSync(DOCS_DIR), pages: docs.pages.map(({ key, ...p }) => p) },
  };
  await writeOut(path.join(OUT, 'site-data.json'), `${JSON.stringify(data, null, 1)}\n`);
  await writeOut(path.join(OUT, 'sidebar.json'), `${JSON.stringify(docs.sidebar, null, 1)}\n`);
  await openGraphImage(frames);
  await prune(OUT);

  const ms = Date.now() - t0;
  console.log(
    `[sync] ${frames.length} frames in ${lines} lines, ${docs.pages.length} doc pages, ${stats.models} web models, ${stats.tests} tests, ${stats.printParts} printed parts, ${stats.cncFiles} cut files (${ms} ms)`,
  );
  for (const w of warnings) console.warn(`[sync] warning: ${w}`);
}

main().catch((err) => {
  console.error('[sync] failed:', err);
  process.exit(1);
});
