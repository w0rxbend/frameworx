// SPDX-License-Identifier: GPL-3.0-or-later
// Every image sync-content.mjs copied into src/content/generated/media, as astro:assets metadata, so
// pages can hand them to <Picture> / getImage() and get AVIF/WebP with responsive srcsets.
import type { ImageMetadata } from 'astro';

const files = import.meta.glob<{ default: ImageMetadata }>(
  '../content/generated/media/**/*.{png,jpg,jpeg,webp,avif,gif}',
  { eager: true },
);

/** `key` is a path relative to src/content/generated, as site-data.json stores it. */
export function media(key: string | null | undefined): ImageMetadata | undefined {
  if (!key) return undefined;
  return files[`../content/generated/${key}`]?.default;
}

export function mustMedia(key: string): ImageMetadata {
  const m = media(key);
  if (!m) throw new Error(`media not found: ${key}`);
  return m;
}
