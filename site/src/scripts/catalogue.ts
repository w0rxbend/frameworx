// SPDX-License-Identifier: GPL-3.0-or-later
// Catalogue filters and sorting. State lives in the query string (?collection=&size=&sort=), so a
// filtered view can be shared. Cards glide to their new places with GSAP Flip (instantly when the
// visitor prefers reduced motion).
import { gsap } from 'gsap';
import { Flip } from 'gsap/Flip';
import { boot } from './motion';

gsap.registerPlugin(Flip);
boot();

const grid = document.querySelector<HTMLElement>('[data-grid]');
const cards = Array.from(document.querySelectorAll<HTMLElement>('[data-card]'));
const chips = Array.from(document.querySelectorAll<HTMLButtonElement>('[data-filter]'));
const sortSel = document.querySelector<HTMLSelectElement>('[data-sort]');
const countEl = document.querySelector<HTMLElement>('[data-count]');
const emptyEl = document.querySelector<HTMLElement>('[data-empty]');
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

type State = { collection: string; size: string; sort: string };

function readState(): State {
  const q = new URLSearchParams(location.search);
  return { collection: q.get('collection') ?? 'all', size: q.get('size') ?? 'all', sort: q.get('sort') ?? 'lineup' };
}

function writeState(s: State): void {
  const q = new URLSearchParams();
  if (s.collection !== 'all') q.set('collection', s.collection);
  if (s.size !== 'all') q.set('size', s.size);
  if (s.sort !== 'lineup') q.set('sort', s.sort);
  const qs = q.toString();
  history.replaceState(null, '', `${location.pathname}${qs ? `?${qs}` : ''}${location.hash}`);
}

const num = (el: HTMLElement, key: string) => Number(el.dataset[key] ?? 0);
const sorters: Record<string, (a: HTMLElement, b: HTMLElement) => number> = {
  lineup: (a, b) => num(a, 'order') - num(b, 'order'),
  name: (a, b) => (a.dataset.name ?? '').localeCompare(b.dataset.name ?? ''),
  'size-asc': (a, b) => num(a, 'size') - num(b, 'size') || num(a, 'order') - num(b, 'order'),
  'size-desc': (a, b) => num(b, 'size') - num(a, 'size') || num(a, 'order') - num(b, 'order'),
  wheelbase: (a, b) => num(b, 'wheelbase') - num(a, 'wheelbase'),
  tests: (a, b) => num(b, 'tests') - num(a, 'tests') || num(a, 'order') - num(b, 'order'),
};

function apply(s: State, animate: boolean): void {
  if (!grid) return;
  const flip = animate && !reduced() ? Flip.getState(cards) : null;
  let shown = 0;
  for (const c of cards) {
    const ok =
      (s.collection === 'all' || c.dataset.collection === s.collection) &&
      (s.size === 'all' || Number(c.dataset.size) === Number(s.size));
    c.hidden = !ok;
    if (ok) shown++;
  }
  const order = [...cards].sort(sorters[s.sort] ?? sorters.lineup);
  order.forEach((c) => grid.append(c));
  chips.forEach((b) => {
    const key = b.dataset.filter as 'collection' | 'size';
    b.setAttribute('aria-pressed', String(b.dataset.value === s[key]));
  });
  if (sortSel) sortSel.value = s.sort in sorters ? s.sort : 'lineup';
  if (countEl) countEl.textContent = shown === cards.length ? `Showing all ${shown} frames` : `Showing ${shown} of ${cards.length} frames`;
  if (emptyEl) emptyEl.hidden = shown > 0;
  if (flip) {
    Flip.from(flip, {
      duration: 0.6,
      ease: 'power3.inOut',
      absolute: true,
      scale: true,
      onEnter: (els) => gsap.fromTo(els, { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.5, ease: 'power2.out' }),
      onLeave: (els) => gsap.to(els, { opacity: 0, scale: 0.92, duration: 0.35, ease: 'power2.in' }),
    });
  }
}

let state = readState();
apply(state, false);

chips.forEach((b) =>
  b.addEventListener('click', () => {
    const key = b.dataset.filter as 'collection' | 'size';
    state = { ...state, [key]: b.dataset.value ?? 'all' };
    writeState(state);
    apply(state, true);
  }),
);
sortSel?.addEventListener('change', () => {
  state = { ...state, sort: sortSel.value };
  writeState(state);
  apply(state, true);
});
document.querySelector('[data-reset]')?.addEventListener('click', () => {
  state = { collection: 'all', size: 'all', sort: state.sort };
  writeState(state);
  apply(state, true);
});
window.addEventListener('pageshow', (e) => {
  if (e.persisted) apply(readState(), false);
});
