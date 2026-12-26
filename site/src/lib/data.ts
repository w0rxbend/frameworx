// SPDX-License-Identifier: GPL-3.0-or-later
// Typed access to the data scripts/sync-content.mjs writes. Nothing here reads the repository itself.
import raw from '../content/generated/site-data.json';

export type CollectionId = 'shell' | 'armor' | 'stinger' | 'tiger' | 'specials';

export interface Spec {
  label: string;
  value: string;
}
export interface GalleryItem {
  image: string;
  caption: string;
}
export interface DownloadFile {
  file: string;
  name: string;
  url: string;
  bytes: number;
}
export interface Relation {
  slug: string;
  relation: string;
}
export interface CheckItem {
  pass: number;
  total: number;
  label: string;
}
export interface Frame {
  slug: string;
  name: string;
  baseName: string;
  sizeLabel: string;
  displayName: string;
  sizeIn: number | null;
  propsIn: number | null;
  wheelbaseMm: number | null;
  collection: CollectionId;
  collectionName: string;
  engine: string;
  engineLabel: string;
  package: string;
  cli: string;
  role: string;
  summary: string;
  tagline: string;
  highlights: string[];
  specs: Spec[];
  accent: string;
  materials: string[];
  tags: string[];
  hero: string | null;
  cutout: string | null;
  /** Registered story pictures from tools/web3d (Armor Line): the bare skeleton and the armored quad. */
  layers: { skeleton: string; armored: string } | null;
  gallery: GalleryItem[];
  downloads: { cnc: DownloadFile[]; print: DownloadFile[]; assembly: DownloadFile[] };
  lineage: Relation[];
  descendants: Relation[];
  verified: { checks: string; checkItems: CheckItem[]; openDefects: number; tests: number | null; date: string } | null;
  tests: { file: string; name: string }[];
  counts: {
    tests: number;
    testsVerified: boolean;
    testFunctions: number;
    printParts: number;
    cncFiles: number;
    stepFiles: number;
    threeMf: number;
    fcstd: number;
    renders: number;
    exportFiles: number;
  };
  massCarbonG: number | null;
  readme: boolean;
  model: { glb: string; meta: string; bytes: number; triangles: number | null; parts: number | null; compression: string | null } | null;
  links: { release: string; browse: string; readme: string };
}
export interface Collection {
  id: CollectionId;
  name: string;
  kicker: string;
  blurb: string;
  accent: string;
  slugs: string[];
}
export interface SiteData {
  generatedAt: string;
  repo: string;
  collections: Collection[];
  frames: Frame[];
  stats: {
    frames: number;
    /** `frames` in words: "twenty-eight". */
    framesWord: string;
    /** Lines (collections) that hold at least one frame, and the same in words. */
    lines: number;
    linesWord: string;
    tests: number;
    testsAllVerified: boolean;
    testFunctions: number;
    printParts: number;
    cncFiles: number;
    stepFiles: number;
    renders: number;
    exportFiles: number;
    checks: number;
    /** Frames whose own check prints a known defect that is not fixed. */
    openDefectFrames: number;
    sizeMin: number | null;
    sizeMax: number | null;
    engineFrames: number;
    models: number;
  };
  snippet: { file: string; url: string; code: string; firstLine: number } | null;
  story: { name: string; image: string; caption: string }[];
  docs: { available: boolean; pages: { id: string; title: string; description: string; route: string }[] };
}

export const site = raw as unknown as SiteData;
export const frames: Frame[] = site.frames;
export const collections: Collection[] = site.collections;
export const stats = site.stats;
export const REPO = site.repo;

export function frameBySlug(slug: string): Frame | undefined {
  return frames.find((f) => f.slug === slug);
}

export function framesIn(id: CollectionId): Frame[] {
  return frames.filter((f) => f.collection === id);
}

export function collectionById(id: string): Collection | undefined {
  return collections.find((c) => c.id === id);
}

/** Inches as the frames write them: 3.5", 5", 7.5". */
/** "twenty-eight" -> "Twenty-eight", for the start of a sentence. */
export function capital(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

export function inches(n: number | null | undefined): string {
  if (n === null || n === undefined) return '';
  return `${Number.isInteger(n) ? n : n.toFixed(1)}"`;
}

export function fmt(n: number): string {
  return new Intl.NumberFormat('en-GB').format(n);
}

export function bytes(n: number): string {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(0)} KB`;
  return `${(n / 1024 / 1024).toFixed(1)} MB`;
}

// ---------------------------------------------------------------- accent colours that stay readable

function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)) as [number, number, number];
}
function rgbToHex([r, g, b]: [number, number, number]): string {
  return `#${[r, g, b].map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('')}`;
}
function luminance([r, g, b]: [number, number, number]): number {
  const f = (c: number) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}
export function contrast(a: string, b: string): number {
  const la = luminance(hexToRgb(a));
  const lb = luminance(hexToRgb(b));
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}
function mix(a: string, b: string, t: number): string {
  const x = hexToRgb(a);
  const y = hexToRgb(b);
  return rgbToHex([x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t, x[2] + (y[2] - x[2]) * t]);
}
/** The accent, nudged towards white or black until it reads at `ratio` on `bg`. */
export function readable(accent: string, bg: string, ratio = 4.5): string {
  const toward = luminance(hexToRgb(bg)) < 0.5 ? '#ffffff' : '#000000';
  for (let t = 0; t <= 1.0001; t += 0.04) {
    const c = mix(accent, toward, t);
    if (contrast(c, bg) >= ratio) return c;
  }
  return toward;
}

/** CSS custom properties that theme a page or a card by a frame's accent. */
export function accentVars(accent: string): string {
  const onDark = readable(accent, '#0a0a0b', 4.6);
  const onLight = readable(accent, '#f5f5f7', 4.6);
  const fill = contrast(accent, '#0a0a0b') >= 3 ? accent : onDark;
  return `--accent:${fill};--accent-on-dark:${onDark};--accent-on-light:${onLight};--accent-raw:${accent}`;
}

/** Ink or white, whichever reads better on the accent (for buttons filled with it). */
export function onAccent(accent: string): string {
  return contrast(accent, '#0a0a0b') >= contrast(accent, '#ffffff') ? '#0a0a0b' : '#ffffff';
}
