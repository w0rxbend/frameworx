// SPDX-License-Identifier: GPL-3.0-or-later
// Both collections read what scripts/sync-content.mjs generated from ../docs and ../frames.
import { docsSchema } from '@astrojs/starlight/schema';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { defineCollection } from 'astro:content';

export const collections = {
  // Starlight: docs/**/*.md, converted (frontmatter, asides, site links); routes under /docs/
  docs: defineCollection({
    loader: glob({ base: './src/content/generated/docs', pattern: '**/*.md' }),
    schema: docsSchema(),
  }),
  // each frame's README.md, rendered as the long-form story on its product page
  readmes: defineCollection({
    loader: glob({ base: './src/content/generated/frames', pattern: '*.md' }),
    schema: z.object({ slug: z.string(), title: z.string() }),
  }),
};
