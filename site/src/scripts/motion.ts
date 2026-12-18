// SPDX-License-Identifier: GPL-3.0-or-later
// Site-wide motion: Lenis smooth scrolling (off for reduced motion), scroll reveals, copy buttons.
import Lenis from 'lenis';

let lenis: Lenis | null = null;

export const reducedMotion = (): boolean => matchMedia('(prefers-reduced-motion: reduce)').matches;

/** The shared smooth scroller, if motion is welcome (null otherwise). */
export function getLenis(): Lenis | null {
  return lenis;
}

function initLenis(): void {
  if (reducedMotion() || lenis) return;
  lenis = new Lenis({
    autoRaf: true,
    lerp: 0.12,
    smoothWheel: true,
    anchors: { offset: -60 },
  });
}

function initReveals(): void {
  const els = Array.from(document.querySelectorAll<HTMLElement>('[data-reveal]'));
  if (!els.length) return;
  if (reducedMotion() || !('IntersectionObserver' in window)) {
    els.forEach((el) => el.classList.add('is-in'));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (e.isIntersecting) {
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        }
      }
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.12 },
  );
  els.forEach((el) => io.observe(el));
}

function initCopy(): void {
  document.addEventListener('click', async (ev) => {
    const btn = (ev.target as HTMLElement | null)?.closest<HTMLButtonElement>('[data-copy]');
    if (!btn) return;
    const text = btn.dataset.copy ?? '';
    const label = btn.querySelector<HTMLElement>('[data-copy-label]');
    const live = document.getElementById('copy-status');
    let copied = true;
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // no clipboard access (insecure context, denied permission): select the command for a manual copy
      copied = false;
      const code = btn.parentElement?.querySelector('code');
      const sel = window.getSelection();
      if (code && sel) {
        const range = document.createRange();
        range.selectNodeContents(code);
        sel.removeAllRanges();
        sel.addRange(range);
      }
    }
    btn.classList.toggle('is-copied', copied);
    if (label) label.textContent = copied ? 'Copied' : 'Selected';
    if (live) live.textContent = copied ? 'Copied to the clipboard' : 'Command selected: press Ctrl+C or Cmd+C to copy';
    window.setTimeout(() => {
      btn.classList.remove('is-copied');
      if (label) label.textContent = 'Copy';
      if (live) live.textContent = '';
    }, 1600);
  });
}

function initHeader(): void {
  const header = document.querySelector<HTMLElement>('[data-site-header]');
  if (!header) return;
  // dark glass over dark sections, light glass over light ones (whatever sits just under the bar)
  let queued = false;
  const update = () => {
    queued = false;
    header.classList.toggle('is-scrolled', window.scrollY > 8);
    const under = document.elementFromPoint(8, header.offsetHeight + 1);
    header.classList.toggle('is-light', Boolean(under?.closest('.section--light, .section--white')));
  };
  const onScroll = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(update);
  };
  update();
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  const toggle = header.querySelector<HTMLButtonElement>('[data-nav-toggle]');
  toggle?.addEventListener('click', () => {
    const open = header.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(open));
    if (open) lenis?.stop();
    else lenis?.start();
  });
  header.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && header.classList.contains('is-open')) {
      header.classList.remove('is-open');
      toggle?.setAttribute('aria-expanded', 'false');
      lenis?.start();
      toggle?.focus();
    }
  });
}

declare global {
  interface Window {
    __fxMotion?: boolean;
  }
}

let booted = false;
export function boot(): void {
  if (booted) return;
  booted = true;
  window.__fxMotion = true;
  initLenis();
  initReveals();
  initCopy();
  initHeader();
  // a restored page (back/forward cache) keeps its state; just make sure the scroller runs
  window.addEventListener('pageshow', (e) => {
    if (e.persisted) lenis?.start();
  });
}
