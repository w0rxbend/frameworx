// SPDX-License-Identifier: GPL-3.0-or-later
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import sitemap from '@astrojs/sitemap';
import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';
import { NumberWord } from './scripts/words.mjs';

const REPO = 'https://github.com/w0rxbend/frameworx';
const SITE = 'https://w0rxbend.github.io';
const BASE = '/frameworx/';

// written by scripts/sync-content.mjs from docs/nav.json (predev / prebuild / precheck)
const sidebarFile = fileURLToPath(new URL('./src/content/generated/sidebar.json', import.meta.url));
const sidebar = existsSync(sidebarFile)
  ? JSON.parse(readFileSync(sidebarFile, 'utf8'))
  : [{ label: 'Overview', slug: 'docs' }];

// the docs' meta description counts the frames the repository holds today
const framesDir = fileURLToPath(new URL('../frames/', import.meta.url));
const frameCount = existsSync(framesDir)
  ? readdirSync(framesDir, { withFileTypes: true }).filter((d) => d.isDirectory() && existsSync(`${framesDir}${d.name}/frame.json`)).length
  : 0;
const docsDescription = `${frameCount ? `${NumberWord(frameCount)} parametric` : 'Parametric'} FPV drone frames, written in Python, checked by tests, exported to carbon and print.`;

export default defineConfig({
  site: SITE,
  base: BASE,
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  prefetch: { prefetchAll: false, defaultStrategy: 'hover' },
  image: {
    layout: 'constrained',
    responsiveStyles: true,
    breakpoints: [480, 768, 1080, 1440, 1600],
  },
  integrations: [
    // before Starlight, which otherwise adds its own copy
    sitemap({ filter: (page) => !page.includes('/404') }),
    starlight({
      title: 'frameworx',
      description: docsDescription,
      logo: { src: './src/assets/logo-mark.svg', alt: '' },
      favicon: '/favicon.svg',
      social: [{ icon: 'github', label: 'GitHub', href: REPO }],
      editLink: { baseUrl: `${REPO}/edit/main/docs/` },
      lastUpdated: false,
      pagination: true,
      disable404Route: true,
      tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 3 },
      // The docs collection reads the synced copies, not src/content/docs: without this, Starlight's
      // Markdown processing (asides from GitHub alerts, heading anchor links) skips every page.
      markdown: { processedDirs: ['./src/content/generated/docs'] },
      sidebar,
      customCss: [
        '@fontsource-variable/inter/wght.css',
        '@fontsource-variable/jetbrains-mono/wght.css',
        './src/styles/starlight.css',
      ],
      components: {
        SocialIcons: './src/components/docs/SocialIcons.astro',
        Head: './src/components/docs/Head.astro',
      },
      head: [
        { tag: 'meta', attrs: { name: 'theme-color', content: '#0a0a0b' } },
        { tag: 'meta', attrs: { property: 'og:image', content: `${SITE}${BASE}og/frameworx.jpg` } },
        { tag: 'meta', attrs: { name: 'twitter:card', content: 'summary_large_image' } },
        { tag: 'meta', attrs: { name: 'twitter:image', content: `${SITE}${BASE}og/frameworx.jpg` } },
      ],
      expressiveCode: {
        themes: ['github-dark-default', 'github-light-default'],
        styleOverrides: { borderRadius: '0.75rem' },
      },
    }),
  ],
  vite: {
    build: { assetsInlineLimit: 2048 },
  },
});
