// SPDX-License-Identifier: GPL-3.0-or-later
// The compare page: pick 2-3 frames, the table follows, the choice is kept in ?frames=a,b,c.
import { boot } from './motion';

boot();

interface Item {
  slug: string;
  name: string;
  url: string;
  img: string;
  accent: string;
  tagline: string;
  values: Record<string, string>;
}
interface Data {
  table: Item[];
  rows: { key: string; label: string }[];
}

const raw = document.getElementById('compare-data')?.textContent;
const data = raw ? (JSON.parse(raw) as Data) : null;
const selects = Array.from(document.querySelectorAll<HTMLSelectElement>('[data-pick]'));
const head = document.querySelector<HTMLTableRowElement>('[data-head]');
const body = document.querySelector<HTMLTableSectionElement>('[data-body]');
const share = document.querySelector<HTMLButtonElement>('[data-share]');

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function current(): string[] {
  const seen = new Set<string>();
  return selects
    .map((s) => s.value)
    .filter((v) => v && !seen.has(v) && seen.add(v));
}

function render(slugs: string[]): void {
  if (!data || !head || !body) return;
  const picked = slugs.map((s) => data.table.find((t) => t.slug === s)).filter((x): x is Item => Boolean(x));
  head.replaceChildren(el('td'));
  for (const p of picked) {
    const th = el('th', { scope: 'col', style: p.accent });
    const a = el('a', { href: p.url, class: 'th-card' });
    if (p.img) a.append(el('img', { src: p.img, alt: '', width: '640', height: '480', decoding: 'async' }));
    a.append(el('span', { class: 'th-name' }, p.name), el('span', { class: 'th-tag' }, p.tagline));
    th.append(a);
    head.append(th);
  }
  body.replaceChildren(
    ...data.rows.flatMap((r) => {
      const vals = picked.map((p) => p.values[r.key] || '—');
      // a spec none of the picked frames has is noise: leave the row out
      if (vals.every((v) => v === '—')) return [];
      const tr = el('tr', new Set(vals).size > 1 ? { class: 'differs' } : {});
      tr.append(el('th', { scope: 'row' }, r.label));
      for (const v of vals) tr.append(el('td', { class: 'mono' }, v));
      return [tr];
    }),
  );
}

function sync(push: boolean): void {
  const slugs = current();
  render(slugs);
  if (push) {
    const url = new URL(location.href);
    url.searchParams.set('frames', slugs.join(','));
    history.replaceState(null, '', url);
  }
}

if (data) {
  const q = new URLSearchParams(location.search).get('frames');
  const wanted = (q ?? '')
    .split(',')
    .map((s) => s.trim())
    .filter((s) => data.table.some((t) => t.slug === s))
    .slice(0, 3);
  if (wanted.length >= 1) {
    selects.forEach((s, i) => {
      s.value = wanted[i] ?? (i === 2 ? '' : s.value);
    });
    sync(false);
  }
  selects.forEach((s) => s.addEventListener('change', () => sync(true)));
  share?.addEventListener('click', async () => {
    sync(true);
    try {
      await navigator.clipboard.writeText(location.href);
      share.textContent = 'Link copied';
    } catch {
      share.textContent = 'Copy the address bar';
    }
    window.setTimeout(() => (share.textContent = 'Copy link'), 1600);
  });
}
