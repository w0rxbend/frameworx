// SPDX-License-Identifier: GPL-3.0-or-later
// Mermaid diagrams from the Markdown sources. The library is only fetched when a diagram comes near
// the viewport, and it is themed to match the page (Starlight's light/dark switch included).

const nodes = Array.from(document.querySelectorAll<HTMLElement>('pre.mermaid'));

function dark(): boolean {
  const theme = document.documentElement.dataset.theme;
  if (theme) return theme === 'dark';
  return !document.querySelector('.prose'); // frame pages render diagrams on a light article
}

async function draw(els: HTMLElement[]): Promise<void> {
  const { default: mermaid } = await import('mermaid');
  const isDark = dark();
  mermaid.initialize({
    startOnLoad: false,
    securityLevel: 'strict',
    theme: 'base',
    fontFamily: "'Inter Variable', Inter, system-ui, sans-serif",
    themeVariables: isDark
      ? {
          darkMode: true,
          background: '#0a0a0b',
          primaryColor: '#1d1d1f',
          primaryTextColor: '#f5f5f7',
          primaryBorderColor: '#ff6a13',
          lineColor: '#86868b',
          secondaryColor: '#14b8a6',
          tertiaryColor: '#111113',
          clusterBkg: '#111113',
          clusterBorder: '#3a3a3f',
          edgeLabelBackground: '#0a0a0b',
        }
      : {
          background: '#ffffff',
          primaryColor: '#f5f5f7',
          primaryTextColor: '#1d1d1f',
          primaryBorderColor: '#ff6a13',
          lineColor: '#6e6e73',
          secondaryColor: '#ccfbf1',
          tertiaryColor: '#ffffff',
          clusterBkg: '#fafafa',
          clusterBorder: '#d2d2d7',
          edgeLabelBackground: '#ffffff',
        },
  });
  for (const el of els) {
    if (!el.dataset.source) el.dataset.source = el.textContent ?? '';
    el.removeAttribute('data-processed');
    el.textContent = el.dataset.source;
  }
  try {
    await mermaid.run({ nodes: els });
  } catch (err) {
    console.warn('[frameworx] a diagram could not be drawn:', err);
  }
  for (const el of els) legible(el);
}

/**
 * Mermaid scales a diagram down to the column. A big decision tree then ends up with 6 px labels, so a
 * diagram that would shrink below ~70 % keeps that size and scrolls sideways inside its frame instead.
 */
function legible(el: HTMLElement): void {
  const svg = el.querySelector('svg');
  const natural = svg?.viewBox?.baseVal?.width ?? 0;
  const room = el.clientWidth - 32;
  if (!svg || !natural || room <= 0) return;
  if (natural * 0.7 > room) {
    svg.style.maxWidth = 'none';
    svg.style.width = `${Math.round(natural * 0.7)}px`;
    el.classList.add('is-wide');
    el.tabIndex = 0; // a scrollable region has to be reachable by keyboard
    el.setAttribute('role', 'region');
    el.setAttribute('aria-label', 'Diagram (scrolls sideways)');
    // trees grow from the middle: start the view on their root, not on the empty left edge
    el.scrollLeft = (el.scrollWidth - el.clientWidth) / 2;
  }
}

if (nodes.length) {
  const pending = new Set(nodes);
  const io = new IntersectionObserver(
    (entries) => {
      const ready = entries.filter((e) => e.isIntersecting).map((e) => e.target as HTMLElement);
      if (!ready.length) return;
      ready.forEach((el) => {
        io.unobserve(el);
        pending.delete(el);
      });
      void draw(ready);
    },
    { rootMargin: '600px 0px' },
  );
  nodes.forEach((el) => io.observe(el));
  // Starlight's theme switch: redraw everything already drawn
  new MutationObserver(() => {
    const done = nodes.filter((n) => !pending.has(n));
    if (done.length) void draw(done);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
