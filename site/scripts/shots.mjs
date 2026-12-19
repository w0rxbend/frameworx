#!/usr/bin/env node
// SPDX-License-Identifier: GPL-3.0-or-later
//
// shots.mjs: QA screenshots of the built site (run `npm run build && npm run preview` first).
//
//   node scripts/shots.mjs [baseUrl] [outDir]
//     baseUrl  default http://localhost:4321/frameworx/   (env SHOTS_BASE)
//     outDir   default ./shots                             (env SHOTS_OUT)
//   env CHROMIUM_PATH  use this Chromium binary instead of Playwright's own download
//   env SHOTS_ONLY     comma-separated subset: landing,armor,pages,reduced,interact
//   env SHOTS_PAGES    comma-separated subset of the page names in ALL_PAGES
//   env SHOTS_VIEWPORTS comma-separated subset: desktop,phone
//
// Desktop (1440x900) and phone (390x844) shots of the landing page at several scroll depths, the Armor Line
// scene step by step, the catalogue (also filtered to the Armor Line), a frame page from each collection, compare,
// seven docs pages and the 404 page; a reduced-motion pass; and a few
// interactions (filters, lightbox, compare query string). Console errors, page errors and failed
// requests are collected into report.json; the exit code is 1 if there were any.

import { existsSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import path from 'node:path';
import { chromium } from 'playwright-core';

const BASE = (process.argv[2] ?? process.env.SHOTS_BASE ?? 'http://localhost:4321/frameworx/').replace(/\/?$/, '/');
const OUT = path.resolve(process.argv[3] ?? process.env.SHOTS_OUT ?? 'shots');
const ONLY = new Set((process.env.SHOTS_ONLY ?? 'landing,armor,pages,reduced,interact').split(',').map((s) => s.trim()));
mkdirSync(OUT, { recursive: true });

function findChromium() {
  if (process.env.CHROMIUM_PATH) return process.env.CHROMIUM_PATH;
  try {
    const p = chromium.executablePath();
    if (p && existsSync(p)) return p;
  } catch {
    /* not downloaded for this Playwright version */
  }
  const cache = path.join(homedir(), '.cache', 'ms-playwright');
  if (existsSync(cache)) {
    const dirs = readdirSync(cache)
      .filter((d) => /^chromium-\d+$/.test(d))
      .sort((a, b) => Number(b.split('-')[1]) - Number(a.split('-')[1]));
    for (const d of dirs) {
      for (const sub of ['chrome-linux64/chrome', 'chrome-linux/chrome', 'chrome-mac/Chromium.app/Contents/MacOS/Chromium']) {
        const p = path.join(cache, d, sub);
        if (existsSync(p)) return p;
      }
    }
  }
  return undefined;
}

const VIEWPORTS = {
  desktop: { width: 1440, height: 900, deviceScaleFactor: 1 },
  phone: { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
};
// one frame page per collection, docs pages with tables, alerts and Mermaid diagrams
const ALL_PAGES = [
  ['frames', 'frames/'],
  ['frames-armor', 'frames/?collection=armor'],
  ['frame-swift', 'frames/swift/'],
  ['frame-griffin', 'frames/griffin/'],
  ['frame-fastback', 'frames/fastback/'],
  ['frame-coral', 'frames/coral/'],
  ['frame-dart', 'frames/dart/'],
  ['frame-tiger-beetle', 'frames/tiger-beetle/'],
  ['frame-longbow', 'frames/longbow/'],
  ['compare', 'compare/'],
  ['compare-armor', 'compare/?frames=griffin,badger,comet'],
  ['docs-index', 'docs/'],
  ['docs-getting-started', 'docs/getting-started/'],
  ['docs-shell-line', 'docs/concepts/the-shell-line/'],
  ['docs-armor-line', 'docs/concepts/the-armor-line/'],
  ['docs-carbon-cutting', 'docs/guides/carbon-cutting/'],
  ['docs-cli-reference', 'docs/hacking/cli-reference/'],
  ['docs-ci-cd', 'docs/project/ci-cd/'],
  ['404', 'this-page-does-not-exist/'],
];
// env SHOTS_PAGES: comma-separated names from the list above (default: all of them)
const PAGES = process.env.SHOTS_PAGES
  ? ALL_PAGES.filter(([n]) => process.env.SHOTS_PAGES.split(',').map((s) => s.trim()).includes(n))
  : ALL_PAGES;

const report = { base: BASE, errors: [], warnings: [], failed: [], skipped: [], shots: [] };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function watch(page, label) {
  page.on('console', (msg) => {
    const t = msg.type();
    // the 404 page is served with status 404 on purpose: that one failed load is the point of the page
    if (t === 'error' && label.startsWith('404-') && /status of 404/.test(msg.text())) report.warnings.push({ page: label, text: msg.text() });
    else if (t === 'error') report.errors.push({ page: label, text: msg.text() });
    else if (t === 'warning') report.warnings.push({ page: label, text: msg.text() });
  });
  page.on('pageerror', (err) => report.errors.push({ page: label, text: `pageerror: ${err.message}` }));
  page.on('requestfailed', (req) => {
    const f = req.failure()?.errorText ?? '';
    if (!/ERR_ABORTED/.test(f)) report.failed.push({ page: label, url: req.url(), error: f });
  });
  page.on('response', (res) => {
    if (res.status() >= 400 && !res.url().includes('this-page-does-not-exist')) {
      report.failed.push({ page: label, url: res.url(), error: `HTTP ${res.status()}` });
    }
  });
}

// Software WebGL on a busy machine can hold a frame for a long time: wait, and if a shot still fails,
// note it and carry on rather than losing the rest of the run.
async function shot(page, name) {
  const file = path.join(OUT, `${name}.png`);
  try {
    await page.screenshot({ path: file, fullPage: false, animations: 'allow', timeout: 120_000 });
    report.shots.push(file);
    console.log(`  ${name}.png`);
  } catch (err) {
    report.skipped.push({ shot: name, error: String(err?.message ?? err).split('\n')[0] });
    console.log(`  ${name}.png SKIPPED (${String(err?.message ?? err).split('\n')[0]})`);
  }
}

async function settle(page, ms = 900) {
  await page.evaluate(() => document.fonts?.ready);
  await sleep(ms);
}

async function scrollTo(page, y) {
  await page.evaluate((top) => {
    window.scrollTo({ top, behavior: 'instant' });
  }, y);
}

async function landing(browser, vp, reduced = false) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: vp.deviceScaleFactor, isMobile: vp.isMobile, hasTouch: vp.hasTouch, reducedMotion: reduced ? 'reduce' : 'no-preference' });
  ctx.setDefaultTimeout(120_000);
  const page = await ctx.newPage();
  const tag = `landing-${reduced ? 'reduced-' : ''}${vp.width}`;
  watch(page, tag);
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await settle(page, 2500); // let the hero model load and the intro animations finish
  const total = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  const step = Math.round(vp.height * (reduced ? 1 : 0.85));
  const depths = [];
  for (let y = 0; y <= total; y += step) depths.push(y);
  if (depths[depths.length - 1] !== total) depths.push(total);
  const max = reduced ? 14 : 48;
  const picks = depths.length > max ? depths.filter((_, i) => i % Math.ceil(depths.length / max) === 0) : depths;
  let i = 0;
  for (const y of picks) {
    await scrollTo(page, y);
    await settle(page, reduced ? 300 : 1100);
    await shot(page, `${tag}-${String(i++).padStart(2, '0')}-y${y}`);
  }
  await ctx.close();
}

/** The Armor Line scene, step by step through its pinned scroll range, then the grid after it. */
async function armor(browser, vp) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: vp.deviceScaleFactor, isMobile: vp.isMobile, hasTouch: vp.hasTouch });
  ctx.setDefaultTimeout(120_000);
  const page = await ctx.newPage();
  const tag = `armor-${vp.width}`;
  watch(page, tag);
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await settle(page, 1500);
  const range = await page.evaluate(() => {
    const el = document.querySelector('[data-armor]');
    if (!el) return null;
    const spacer = el.parentElement?.classList.contains('pin-spacer') ? el.parentElement : el;
    const top = spacer.getBoundingClientRect().top + scrollY;
    return { top, pinned: spacer.offsetHeight - innerHeight, after: top + spacer.offsetHeight };
  });
  if (!range) {
    report.skipped.push({ shot: tag, error: 'no [data-armor] section' });
    await ctx.close();
    return;
  }
  const n = 12;
  for (let k = 0; k <= n; k++) {
    await scrollTo(page, Math.round(range.top + (Math.max(0, range.pinned) * k) / n));
    await settle(page, 1300);
    await shot(page, `${tag}-${String(k).padStart(2, '0')}`);
  }
  await scrollTo(page, Math.round(range.after));
  await settle(page, 1300);
  await shot(page, `${tag}-grid`);
  await scrollTo(page, Math.round(range.after + vp.height * 0.6));
  await settle(page, 1300);
  await shot(page, `${tag}-grid-2`);
  await ctx.close();
}

async function pages(browser, vp) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: vp.deviceScaleFactor, isMobile: vp.isMobile, hasTouch: vp.hasTouch });
  ctx.setDefaultTimeout(120_000);
  const page = await ctx.newPage();
  for (const [name, rel] of PAGES) {
    const tag = `${name}-${vp.width}`;
    watch(page, tag);
    await page.goto(BASE + rel, { waitUntil: 'networkidle', timeout: 120_000 });
    await settle(page, 1500);
    await shot(page, `${tag}-00-top`);
    const total = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
    const n = name.startsWith('frame-') ? 6 : name.startsWith('frames') ? 3 : name.startsWith('docs') ? 2 : 1;
    for (let k = 1; k <= n && total > 0; k++) {
      await scrollTo(page, Math.round((total * k) / n));
      await settle(page, 900);
      await shot(page, `${tag}-${String(k).padStart(2, '0')}`);
    }
    page.removeAllListeners('console');
    page.removeAllListeners('pageerror');
    page.removeAllListeners('requestfailed');
    page.removeAllListeners('response');
  }
  await ctx.close();
}

async function interact(browser) {
  const vp = VIEWPORTS.desktop;
  const ctx = await browser.newContext({ viewport: vp });
  ctx.setDefaultTimeout(120_000);
  const page = await ctx.newPage();
  watch(page, 'interact');
  // catalogue: filter by family and sort by size
  await page.goto(`${BASE}frames/`, { waitUntil: 'networkidle' });
  await page.click('[data-filter="collection"][data-value="armor"]');
  await page.selectOption('[data-sort]', 'size-desc');
  await settle(page, 1200);
  await shot(page, 'interact-frames-filtered');
  report.catalogueUrl = page.url();
  // compare via query string
  await page.goto(`${BASE}compare/?frames=swan,apex,longbow`, { waitUntil: 'networkidle' });
  await settle(page, 800);
  await shot(page, 'interact-compare-query');
  // frame page: lightbox by keyboard, then the viewer
  await page.goto(`${BASE}frames/swift/`, { waitUntil: 'networkidle' });
  const thumb = page.locator('[data-lightbox-open]').first();
  if (await thumb.count()) {
    await thumb.scrollIntoViewIfNeeded();
    await thumb.focus();
    await page.keyboard.press('Enter');
    await settle(page, 800);
    await page.keyboard.press('ArrowRight');
    await settle(page, 800);
    await shot(page, 'interact-lightbox');
    await page.keyboard.press('Escape');
    report.lightboxFocusReturned = await page.evaluate(() => document.activeElement?.hasAttribute('data-lightbox-open') ?? false);
  }
  const stage = page.locator('[data-viewer] [data-stage]').first();
  if (await stage.count()) {
    await stage.scrollIntoViewIfNeeded();
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
    await settle(page, 2500);
    await stage.focus();
    await page.keyboard.press('e');
    await settle(page, 1200);
    await shot(page, 'interact-viewer-exploded');
    report.viewerReady = await page.evaluate(() => document.querySelector('[data-viewer]')?.classList.contains('is-ready') ?? false);
  }
  await ctx.close();
}

const executablePath = findChromium();
console.log(`[shots] ${BASE} -> ${OUT}${executablePath ? ` (chromium: ${executablePath})` : ''}`);
const browser = await chromium.launch({
  executablePath,
  args: ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
try {
  const vps = (process.env.SHOTS_VIEWPORTS ?? 'desktop,phone').split(',').map((s) => s.trim());
  for (const vp of vps.map((v) => VIEWPORTS[v]).filter(Boolean)) {
    if (ONLY.has('landing')) await landing(browser, vp);
    if (ONLY.has('armor')) await armor(browser, vp);
    if (ONLY.has('pages')) await pages(browser, vp);
  }
  if (ONLY.has('reduced')) {
    await landing(browser, VIEWPORTS.desktop, true);
    await landing(browser, VIEWPORTS.phone, true);
  }
  if (ONLY.has('interact')) await interact(browser);
} catch (err) {
  report.errors.push({ page: 'runner', text: String(err?.message ?? err).split('\n')[0] });
} finally {
  await browser.close();
  writeFileSync(path.join(OUT, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
}
console.log(
  `[shots] ${report.shots.length} screenshots (${report.skipped.length} skipped), ${report.errors.length} console errors, ${report.failed.length} failed requests`,
);
for (const e of report.errors) console.log(`  error [${e.page}] ${e.text}`);
for (const f of report.failed) console.log(`  failed [${f.page}] ${f.url} ${f.error}`);
process.exit(report.errors.length || report.failed.length ? 1 : 0);
