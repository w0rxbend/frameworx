# frameworx site

The microsite at <https://w0rxbend.github.io/frameworx/>: an animated product page for every frame, a
catalogue, a compare view and the documentation, built with [Astro](https://astro.build) and
[Starlight](https://starlight.astro.build).

Nothing in here is hand-copied from the rest of the repository. `scripts/sync-content.mjs` runs before
`dev`, `build` and `check` and reads:

| Source | Becomes |
|---|---|
| `../frames/*/frame.json` | the catalogue, the product pages, the landing page's numbers |
| `../frames/*/README.md` | the long-form story on each product page |
| `../frames/*/exports/` | renders (optimised to AVIF/WebP), file lists, counts of parts and cut files |
| `../frames/*/tests/` | test names and counts for "Tested like it matters" |
| `../docs/**/*.md`, `../docs/nav.json` | the Starlight docs under `/docs/` and their sidebar |
| `public/models/` (from `tools/web3d`) | the 3D viewers; without a model the hero render stands in |
| `public/cutouts/` (from `tools/web3d`) | transparent hero shots for dark sections, and the Armor Line's registered skeleton / armor layers |

Everything it writes goes to `src/content/generated/` (gitignored), plus the Open Graph image in `public/og/`.

## Commands

Node 24 (see `.nvmrc`), npm.

```sh
npm ci              # install exactly what package-lock.json says
npm run dev         # sync, then a dev server on http://localhost:4321/frameworx/
npm run build       # sync, then a static build in dist/
npm run check       # sync, then astro check (TypeScript strict)
npm run preview     # serve dist/ on http://localhost:4321/frameworx/
npm run shots       # QA screenshots of a running preview (see scripts/shots.mjs)
```

`npm run shots` needs a Chromium: it uses Playwright's own download if there is one, otherwise the newest
`~/.cache/ms-playwright/chromium-*`, or `CHROMIUM_PATH`.

## How it is put together

- `src/pages/index.astro`: the landing page's scroll story (`src/components/landing/*`,
  `src/scripts/landing.ts`), one chapter per line: Shell, Armor, the Stinger engine, Tiger, Specials. GSAP
  ScrollTrigger pins and scrubs; Lenis smooths the scroll; three.js loads only after the first paint. With
  `prefers-reduced-motion` there is no pinning and no scrubbing.
- Counts in the copy ("twenty-eight frames", "five lines") are computed at build time from
  `../frames/*/frame.json` (`scripts/words.mjs` spells them out); the lines, their order, kickers and accents
  live in `COLLECTIONS` at the top of `scripts/sync-content.mjs`.
- `src/pages/frames/[slug].astro`: a product page per frame, themed by its `accent`, with the 3D viewer
  (`src/scripts/frame-viewer.ts`, `src/scripts/three/stage.ts`), specs, gallery and lightbox, the README
  and downloads.
- `src/pages/frames/index.astro` and `src/pages/compare/index.astro`: catalogue and compare; their state
  lives in the query string.
- Docs are Starlight, themed in `src/styles/starlight.css`. GitHub alerts become asides, Mermaid blocks
  are drawn in the browser (`src/scripts/mermaid.ts`, loaded only when a diagram is near the viewport).
- Page transitions are the browser's own cross-document view transitions (`@view-transition`), so every
  page is a fresh document and nothing needs re-initialising after a navigation.

Software licence: GPL-3.0-or-later. The renders and models it shows are CERN-OHL-S-2.0.
