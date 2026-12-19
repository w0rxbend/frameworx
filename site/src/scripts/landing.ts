// SPDX-License-Identifier: GPL-3.0-or-later
// The landing page's scroll story. Every scrubbed or pinned effect lives inside a
// `prefers-reduced-motion: no-preference` context: with reduced motion the page is static and readable.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { boot, getLenis } from './motion';
import type { Stage } from './three/stage';

gsap.registerPlugin(ScrollTrigger);
boot();
getLenis()?.on('scroll', ScrollTrigger.update);

const mm = gsap.matchMedia();
const MOTION = '(prefers-reduced-motion: no-preference)';
const $ = <T extends Element = HTMLElement>(sel: string, root: ParentNode = document) => root.querySelector<T>(sel);
const $$ = <T extends Element = HTMLElement>(sel: string, root: ParentNode = document) =>
  Array.from(root.querySelectorAll<T>(sel));

// ------------------------------------------------------------------------------------------- hero

function hero(): void {
  const root = $('[data-hero]');
  if (!root) return;
  const pin = $('[data-hero-pin]', root)!;
  const head = $('[data-hero-head]', root);
  const foot = $('[data-hero-foot]', root);
  const outro = $('[data-hero-outro]', root);
  const cue = $('[data-hero-cue]', root);
  const host = $('[data-stage]', root)!;
  const stillsBox = $('[data-stills]', root);
  const stills = $$<HTMLElement>('[data-still]', root);
  const calloutList = $('[data-callouts]', root);
  const callouts = $$<HTMLElement>('[data-callout]', root);
  const glb = root.dataset.glb;
  const meta = root.dataset.meta ?? null;

  const proxy = { explode: 0, turn: 0, frame: 0 };
  let stage: Stage | null = null;
  let idleAngle = 0;
  let scrolling = false;
  const matchers = callouts.map((el) => new RegExp(el.dataset.callout ?? '^$'));

  // where the model sits: low and small under the wordmark at first, centred and closer when exploded
  const narrow = () => window.innerWidth < 760;
  const view = (f: number) => ({
    shift: (narrow() ? 0.17 : 0.2) * (1 - f) + (narrow() ? 0.02 : 0.03) * f,
    dolly: (narrow() ? 1.12 : 1.6) * (1 - f) + (narrow() ? 1.25 : 1.5) * f,
  });

  // Callouts: the dot sits on its part; the labels line up in a column on either side of the model
  // (on a phone: a row above it and a row below), and a leader joins the two.
  type Slot = { el: HTMLElement; dot: HTMLElement; label: HTMLElement; path: SVGPathElement; re: RegExp; w: number; h: number };
  let slots: Slot[] = [];
  const measure = () => {
    slots.forEach((s) => {
      s.w = s.label.offsetWidth;
      s.h = s.label.offsetHeight;
    });
  };
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const spread = (items: { y: number; h: number }[], gap: number, lo: number, hi: number) => {
    // keep labels in anchor order, push apart the ones that overlap, then pull the stack back on screen
    let prev = -Infinity;
    for (const it of items) {
      it.y = Math.max(it.y, prev + gap + it.h / 2);
      prev = it.y + it.h / 2;
    }
    const over = prev - hi;
    if (over > 0) items.forEach((it) => (it.y -= over));
    const under = lo - (items[0] ? items[0].y - items[0].h / 2 : lo);
    if (under > 0) items.forEach((it) => (it.y += under));
  };
  const placeCallouts = () => {
    if (!stage || reduced() || !slots.length) return;
    const w = host.clientWidth;
    const h = host.clientHeight;
    const live = slots
      .map((s) => ({ s, p: stage!.project(s.re) }))
      .filter((it) => {
        it.s.el.style.display = it.p.ok ? '' : 'none';
        return it.p.ok;
      });
    if (!live.length) return;
    const b = stage.screenBounds();
    // keep the label columns on the page's own margins, not against the glass
    const pad = narrow() ? 12 : Math.max(24, Math.min(64, w * 0.034));
    const top = narrow() ? 64 : 72;
    const put = (it: (typeof live)[number], lx: number, ly: number, ex: number, ey: number) => {
      const { s, p } = it;
      s.dot.style.transform = `translate3d(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px, 0)`;
      s.label.style.transform = `translate3d(${lx.toFixed(1)}px, ${ly.toFixed(1)}px, 0)`;
      s.path.setAttribute('d', `M${p.x.toFixed(1)} ${p.y.toFixed(1)}L${ex.toFixed(1)} ${ey.toFixed(1)}`);
    };
    if (narrow()) {
      // labels above the model and below it, in anchor order, wrapped into as many lines as they need
      const byY = [...live].sort((a, b2) => a.p.y - b2.p.y);
      const half = Math.ceil(byY.length / 2);
      [byY.slice(0, half), byY.slice(half)].forEach((group, r) => {
        group.sort((a, b2) => a.p.x - b2.p.x);
        const lines: (typeof group)[] = [];
        let line: typeof group = [];
        let lineW = 0;
        for (const it of group) {
          const add = (line.length ? 8 : 0) + it.s.w;
          if (line.length && lineW + add > w - 2 * pad) {
            lines.push(line);
            line = [];
            lineW = 0;
          }
          lineW += line.length ? 8 + it.s.w : it.s.w;
          line.push(it);
        }
        if (line.length) lines.push(line);
        const lh = Math.max(...group.map((it) => it.s.h)) + 8;
        const y0 = r === 0 ? Math.max(top, b.minY - 24 - lines.length * lh) : Math.min(h - pad - lines.length * lh, b.maxY + 24);
        lines.forEach((ln, k) => {
          const total = ln.reduce((n, it) => n + it.s.w, 0) + (ln.length - 1) * 8;
          let x = Math.max(pad, (w - total) / 2);
          const y = y0 + k * lh;
          for (const it of ln) {
            put(it, x, y, x + it.s.w / 2, r === 0 ? y + it.s.h : y);
            x += it.s.w + 8;
          }
        });
      });
      return;
    }
    // desktop: the left half (by anchor x) in a column left of the model, the rest on the right
    const byX = [...live].sort((a, b2) => a.p.x - b2.p.x);
    const half = Math.ceil(byX.length / 2);
    const gap = 44;
    ([byX.slice(0, half), byX.slice(half)] as const).forEach((col, side) => {
      const items = col.map((it) => ({ it, y: it.p.y, h: it.s.h })).sort((a, b2) => a.y - b2.y);
      spread(items, 10, top, h - pad);
      for (const { it, y } of items) {
        const lw = it.s.w;
        const lx = side === 0 ? Math.max(pad, Math.min(b.minX - gap - lw, it.p.x - gap - lw)) : Math.min(w - pad - lw, Math.max(b.maxX + gap, it.p.x + gap));
        const ex = side === 0 ? lx + lw : lx;
        put(it, lx, y - it.s.h / 2, ex, y);
      }
    });
  };

  const apply = () => {
    if (stage) {
      const v = view(proxy.frame);
      stage.setView(v.shift, v.dolly);
      stage.setExplode(proxy.explode);
      stage.pivot.rotation.y = idleAngle + proxy.turn * Math.PI * 0.62;
      stage.pivot.rotation.x = proxy.frame * 0.18;
      stage.invalidate();
    } else if (stills.length > 1) {
      const idx = Math.min(stills.length - 1, Math.floor(proxy.explode * stills.length * 0.999));
      stills.forEach((s, i) => s.classList.toggle('is-on', i === idx));
    }
  };

  // three.js waits until the page has painted its first frame and gone quiet
  const loadModel = async () => {
    // reduced motion: the still render is the whole story (no scroll scene to drive a model, nothing to fetch)
    if (!glb || reduced()) return;
    try {
      const { Stage, webglAvailable } = await import('./three/stage');
      if (!webglAvailable()) return;
      const s = new Stage(host, { maxDpr: 2 });
      await s.load(glb, meta);
      stage = s;
      // a slow idle turn until the scroll takes over
      let last = performance.now();
      s.onRender = () => {
        const now = performance.now();
        if (!scrolling && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
          idleAngle += ((now - last) / 1000) * 0.22;
          s.pivot.rotation.y = idleAngle + proxy.turn * Math.PI * 0.62;
        }
        last = now;
        placeCallouts();
      };
      s.spin = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 0.0001; // keeps the loop alive
      // the hero is about the frame: the battery block stays in the box
      s.setHidden(/^battery$/);
      // missing parts: hide their callouts for good
      callouts.forEach((el, i) => {
        if (!s.hasPart(matchers[i])) el.remove();
      });
      slots = callouts
        .map((el, i) => ({
          el,
          dot: el.querySelector<HTMLElement>('.dot')!,
          label: el.querySelector<HTMLElement>('[data-callout-label]')!,
          path: el.querySelector<SVGPathElement>('.leader path')!,
          re: matchers[i],
          w: 0,
          h: 0,
        }))
        .filter((x) => x.el.isConnected && x.dot && x.label && x.path);
      measure();
      new ResizeObserver(() => {
        measure();
        s.invalidate();
      }).observe(host);
      root.classList.add('has-model');
      apply();
    } catch (err) {
      console.warn('[frameworx] hero model fallback:', err);
    }
  };
  const idle = (cb: () => void): void => {
    if (typeof window.requestIdleCallback === 'function') window.requestIdleCallback(cb, { timeout: 1500 });
    else setTimeout(cb, 600);
  };
  if (document.readyState === 'complete') idle(() => void loadModel());
  else window.addEventListener('load', () => idle(() => void loadModel()), { once: true });

  mm.add(MOTION, () => {
    if (!glb || !stills.length) calloutList?.classList.add('callouts--list');
    const tl = gsap.timeline({
      defaults: { ease: 'none' },
      scrollTrigger: {
        trigger: root,
        start: 'top top',
        end: () => `+=${Math.round(window.innerHeight * 2.4)}`,
        pin,
        scrub: 0.7,
        anticipatePin: 1,
        invalidateOnRefresh: true,
        onUpdate: (self) => {
          scrolling = self.progress > 0.002;
          if (stage) stage.spin = scrolling ? 0 : 0.0001;
        },
      },
    });
    tl.fromTo(head, { yPercent: 0, autoAlpha: 1 }, { yPercent: -45, autoAlpha: 0, duration: 0.2 }, 0)
      .fromTo(foot, { y: 0, autoAlpha: 1 }, { y: 50, autoAlpha: 0, duration: 0.14 }, 0)
      .to(cue, { autoAlpha: 0, duration: 0.05 }, 0)
      .to(proxy, { frame: 1, duration: 0.3, ease: 'power1.inOut', onUpdate: apply }, 0.02)
      .to(proxy, { turn: 1, duration: 0.95, onUpdate: apply }, 0)
      .to(proxy, { explode: 1, duration: 0.45, ease: 'power2.inOut', onUpdate: apply }, 0.22);
    if (!stage && stillsBox) tl.to(stillsBox, { yPercent: -14, scale: 1.06, duration: 0.3, ease: 'power1.inOut' }, 0.02);
    callouts.forEach((el, i) => {
      tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.06 }, 0.4 + i * 0.05);
    });
    tl.to(callouts, { autoAlpha: 0, duration: 0.06 }, 0.86)
      .to(host, { opacity: 0.16, scale: 0.92, duration: 0.1, ease: 'power1.inOut' }, 0.85)
      .fromTo(outro, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: 0.1 }, 0.87)
      .to({}, { duration: 0.06 });
    return () => {
      calloutList?.classList.remove('callouts--list');
    };
  });
}

// ------------------------------------------------------------------------------------------- numbers

function numbers(): void {
  const els = $$('[data-count]');
  if (!els.length) return;
  mm.add(MOTION, () => {
    els.forEach((el) => {
      const to = Number(el.dataset.count);
      const dec = Number(el.dataset.decimals ?? 0);
      const fmt = new Intl.NumberFormat('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec });
      const o = { v: 0 };
      el.textContent = fmt.format(0);
      gsap.to(o, {
        v: to,
        duration: 1.6,
        ease: 'power3.out',
        scrollTrigger: { trigger: el, start: 'top 88%', once: true },
        onUpdate: () => {
          el.textContent = fmt.format(dec ? o.v : Math.round(o.v));
        },
      });
    });
  });
}

// ------------------------------------------------------------------------------------------- lineup

const LINEUP_PACE = 0.62; // page pixels per pixel of horizontal travel

function lineup(): void {
  const section = $('[data-lineup]');
  const viewport = $('[data-lineup-viewport]');
  const track = $('[data-lineup-track]');
  const bar = $('[data-lineup-progress]');
  if (!section || !viewport || !track) return;
  mm.add(MOTION, () => {
    section.classList.add('is-pinned');
    const dist = () => {
      const pad = parseFloat(getComputedStyle(viewport).paddingLeft) || 0;
      return Math.max(0, track.scrollWidth - (viewport.clientWidth - 2 * pad));
    };
    const tween = gsap.to(track, {
      x: () => -dist(),
      ease: 'none',
      scrollTrigger: {
        trigger: section,
        start: 'top top',
        // the row is long: it travels a little faster than the page scrolls, so the pin never drags
        end: () => `+=${Math.round(dist() * LINEUP_PACE)}`,
        pin: true,
        scrub: 0.6,
        invalidateOnRefresh: true,
        onUpdate: (self) => {
          if (bar) bar.style.transform = `scaleX(${self.progress.toFixed(4)})`;
        },
      },
    });
    // keyboard: a focused card scrolls the page to where the card is on screen
    const onFocus = (e: FocusEvent) => {
      const card = (e.target as HTMLElement).closest('li');
      const st = tween.scrollTrigger;
      if (!card || !st) return;
      const d = dist();
      const p = d ? Math.min(1, Math.max(0, (card.offsetLeft - viewport.clientWidth * 0.3) / d)) : 0;
      const y = st.start + (st.end - st.start) * p;
      const lenis = getLenis();
      if (lenis) lenis.scrollTo(y, { immediate: true });
      else window.scrollTo({ top: y });
    };
    track.addEventListener('focusin', onFocus);
    return () => {
      track.removeEventListener('focusin', onFocus);
      section.classList.remove('is-pinned');
    };
  });
}

// ------------------------------------------------------------------------------------------- steps

/** Scrollytelling: whichever step crosses the middle of the screen is the current one. */
function steps(stepSel: string, onActive: (i: number) => void): void {
  const els = $$(stepSel);
  if (!els.length) return;
  els.forEach((el, i) => {
    ScrollTrigger.create({
      trigger: el,
      start: 'top 62%',
      end: 'bottom 38%',
      onToggle: (self) => {
        if (self.isActive) onActive(i);
      },
    });
  });
  onActive(0);
}

function shellLine(): void {
  const slides = $$('[data-shell-slide]');
  const dots = $$('[data-shell-dot]');
  const stepsEls = $$('[data-shell-step]');
  steps('[data-shell-step]', (i) => {
    slides.forEach((s, k) => s.classList.toggle('is-on', k === i));
    dots.forEach((s, k) => s.classList.toggle('is-on', k === i));
    stepsEls.forEach((s, k) => s.classList.toggle('is-on', k === i));
  });
}

// ------------------------------------------------------------------------------------------- armor line

/**
 * The Armor Line scene: pinned, scrubbed. Each frame's carbon skeleton holds the stage, then its armor prints
 * over it from the bed up (a clip-path wipe with a glowing scan line), the caption arrives, and the next
 * frame takes over. The rail under the scene follows along and jumps to a frame on click.
 */
function armor(): void {
  const root = $('[data-armor]');
  if (!root) return;
  const pin = $('[data-armor-pin]', root)!;
  const slides = $$('[data-armor-slide]', root);
  const caps = $$('[data-armor-cap]', root);
  const halos = $$('[data-armor-halo]', root);
  const rail = $$<HTMLButtonElement>('[data-armor-go]', root);
  const arts = slides.map((s) => $('.art', s)!);
  const n = slides.length;
  if (!n) return;

  mm.add(MOTION, () => {
    root.classList.add('is-live');
    const LEAD = 0.3; // the first skeleton alone, under the headline
    const total = LEAD + n; // each frame gets one unit; the last armor holds for its final 0.4
    gsap.set(slides, { autoAlpha: 0 });
    gsap.set(slides[0], { autoAlpha: 1 });
    gsap.set(arts, { '--reveal': 0, '--scan': 0 });
    gsap.set(caps, { autoAlpha: 0, y: 28 });
    gsap.set(halos, { autoAlpha: 0 });
    gsap.set(halos[0] ?? [], { autoAlpha: 1 });

    let active = -1;
    const setActive = (i: number, local: number) => {
      rail.forEach((b, k) => {
        b.style.setProperty('--p', String(k < i ? 1 : k > i ? 0 : Math.min(1, Math.max(0, local))));
        if (i !== active) b.setAttribute('aria-current', String(k === i));
      });
      active = i;
    };

    const tl = gsap.timeline({
      defaults: { ease: 'none' },
      scrollTrigger: {
        trigger: root,
        start: 'top top',
        end: () => `+=${Math.round(window.innerHeight * (0.72 * n + 0.5))}`,
        pin,
        scrub: 0.6,
        anticipatePin: 1,
        invalidateOnRefresh: true,
        onUpdate: (self) => {
          const t = self.progress * total - LEAD + 0.12;
          const i = Math.min(n - 1, Math.max(0, Math.floor(t)));
          setActive(i, i === n - 1 ? Math.min(1, t - i) : t - i);
        },
      },
    });
    for (let i = 0; i < n; i++) {
      const t = LEAD + i;
      if (i > 0) {
        tl.to(caps[i - 1], { autoAlpha: 0, y: -28, duration: 0.12, ease: 'power1.in' }, t - 0.2)
          .to(slides[i - 1], { autoAlpha: 0, scale: 0.94, duration: 0.2, ease: 'power1.in' }, t - 0.16)
          .fromTo(slides[i], { autoAlpha: 0, scale: 1.05 }, { autoAlpha: 1, scale: 1, duration: 0.24, ease: 'power2.out' }, t - 0.1);
        if (halos[i]) tl.to(halos[i - 1], { autoAlpha: 0, duration: 0.24 }, t - 0.14).to(halos[i], { autoAlpha: 1, duration: 0.24 }, t - 0.1);
      }
      tl.to(arts[i], { '--scan': 1, duration: 0.05 }, t + 0.1)
        .to(arts[i], { '--reveal': 1, duration: 0.46, ease: 'power1.inOut' }, t + 0.1)
        .to(arts[i], { '--scan': 0, duration: 0.08 }, t + 0.52)
        .fromTo(caps[i], { autoAlpha: 0, y: 28 }, { autoAlpha: 1, y: 0, duration: 0.16, ease: 'power2.out' }, t + 0.2);
    }
    tl.to({}, { duration: Math.max(0, total - tl.duration()) });
    setActive(0, 0);

    // the rail: jump to a frame, just after its armor has landed
    const go = (i: number) => {
      const st = tl.scrollTrigger;
      if (!st) return;
      const y = st.start + (st.end - st.start) * Math.min(1, (LEAD + i + 0.68) / total);
      const lenis = getLenis();
      if (lenis) lenis.scrollTo(y, { duration: 1.1 });
      else window.scrollTo({ top: y, behavior: 'smooth' });
    };
    const onClick = (e: Event) => go(Number((e.currentTarget as HTMLElement).dataset.armorGo ?? 0));
    rail.forEach((b) => b.addEventListener('click', onClick));
    return () => {
      rail.forEach((b) => {
        b.removeEventListener('click', onClick);
        b.removeAttribute('aria-current');
        b.style.removeProperty('--p');
      });
      root.classList.remove('is-live');
    };
  });
}

function pipeline(): void {
  const stages = $$('[data-pipe-stage]');
  const stepsEls = $$('[data-pipe-step]');
  steps('[data-pipe-step]', (i) => {
    stages.forEach((s, k) => {
      s.classList.toggle('is-on', k === i);
      s.classList.toggle('is-done', k < i);
    });
    stepsEls.forEach((s, k) => s.classList.toggle('is-on', k === i));
  });
}

// ------------------------------------------------------------------------------------------- engine graph

function engine(): void {
  const root = $('[data-engine]');
  if (!root) return;
  mm.add(MOTION, () => {
    $$<SVGSVGElement>('svg', root).forEach((svg) => {
      const lines = $$<SVGPathElement>('[data-engine-line]', svg);
      const pulses = $$<SVGPathElement>('.pulse', svg);
      const nodes = $$<SVGGElement>('[data-engine-node]', svg);
      const core = $<SVGGElement>('[data-engine-core]', svg);
      // starts as the graph's top edge enters, so the frames at the top are never an empty stretch of page
      const tl = gsap.timeline({
        scrollTrigger: { trigger: svg, start: 'top 95%', end: 'center 60%', scrub: 0.6 },
      });
      if (core) tl.from(core, { scale: 0.6, autoAlpha: 0, transformOrigin: '50% 50%', duration: 0.25 }, 0);
      tl.from(nodes, { scale: 0.5, autoAlpha: 0, transformOrigin: '50% 50%', duration: 0.25, stagger: 0.035 }, 0.02);
      tl.fromTo(lines, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.5, stagger: 0.035 }, 0.12);
      // the travelling pulses only once their line is drawn
      tl.fromTo(pulses, { autoAlpha: 0 }, { autoAlpha: 0.9, duration: 0.15 }, 0.75);
    });
  });
}

// ------------------------------------------------------------------------------------------- tests

function tested(): void {
  const fills = $$('[data-bar]');
  if (!fills.length) return;
  mm.add(MOTION, () => {
    gsap.from(fills, {
      scaleX: 0,
      duration: 1.1,
      ease: 'power3.out',
      stagger: 0.035,
      scrollTrigger: { trigger: fills[0], start: 'top 85%', once: true },
    });
  });
}

hero();
numbers();
lineup();
shellLine();
armor();
engine();
pipeline();
tested();

// fonts and late images can move things: measure again once they settle
document.fonts?.ready.then(() => ScrollTrigger.refresh());
window.addEventListener('load', () => ScrollTrigger.refresh(), { once: true });
