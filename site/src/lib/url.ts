// SPDX-License-Identifier: GPL-3.0-or-later
// Every internal link goes through here so the /frameworx/ base is never forgotten.
const BASE = import.meta.env.BASE_URL.replace(/\/?$/, '/');

/** `url('frames/swift/')` -> `/frameworx/frames/swift/`. Absolute URLs pass through. */
export function url(path = ''): string {
  if (/^[a-z][a-z0-9+.-]*:/i.test(path) || path.startsWith('//')) return path;
  if (path.startsWith(BASE)) return path;
  return BASE + path.replace(/^\/+/, '');
}

export const frameUrl = (slug: string) => url(`frames/${slug}/`);
