// SPDX-License-Identifier: GPL-3.0-or-later
// The interactive viewer on a frame's page: orbit, auto-rotate, explode slider, reset, keyboard.
// three.js is only fetched when the viewer comes near the viewport; until then (and forever, if
// WebGL or the model is unavailable) the frame's hero render stands in.

function setup(root: HTMLElement): void {
  const glb = root.dataset.glb;
  const meta = root.dataset.meta ?? null;
  const host = root.querySelector<HTMLElement>('[data-stage]');
  if (!glb || !host) return;
  const status = root.querySelector<HTMLElement>('[data-status]');
  const slider = root.querySelector<HTMLInputElement>('[data-explode]');
  const spinBtn = root.querySelector<HTMLButtonElement>('[data-spin]');
  const resetBtn = root.querySelector<HTMLButtonElement>('[data-reset]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  let started = false;
  const start = async () => {
    if (started) return;
    started = true;
    root.classList.add('is-loading');
    if (status) status.textContent = 'Loading the 3D model…';
    try {
      const [{ Stage, webglAvailable }, { OrbitControls }] = await Promise.all([
        import('./three/stage'),
        import('three/addons/controls/OrbitControls.js'),
      ]);
      if (!webglAvailable()) throw new Error('WebGL is not available');
      const stage = new Stage(host);
      await stage.load(glb, meta);

      const controls = new OrbitControls(stage.camera, stage.canvas);
      controls.target.copy(stage.homeTarget);
      controls.enableDamping = true;
      controls.dampingFactor = 0.08;
      controls.enablePan = false;
      controls.minDistance = stage.radius * 1.1;
      controls.maxDistance = stage.radius * 7;
      controls.autoRotate = !reduced;
      controls.autoRotateSpeed = 1.1;
      controls.addEventListener('change', () => stage.invalidate());
      controls.addEventListener('start', () => {
        controls.autoRotate = false;
        spinBtn?.setAttribute('aria-pressed', 'false');
      });
      controls.update();
      stage.controls = controls;
      stage.invalidate();

      root.classList.remove('is-loading');
      root.classList.add('is-ready');
      if (status) status.textContent = '3D model ready. Drag to orbit, scroll or pinch to zoom.';
      spinBtn?.setAttribute('aria-pressed', String(controls.autoRotate));

      // the exploded model is bigger than the assembled one: step back as it opens, in proportion, so the
      // parts stay in the frame and whatever zoom the visitor chose is kept
      type Box = { min: number[]; max: number[] } | undefined;
      const diag = (b: Box) => (b ? Math.hypot(b.max[0] - b.min[0], b.max[1] - b.min[1], b.max[2] - b.min[2]) : 0);
      const grow = Math.min(1.6, Math.max(1, diag(stage.meta.bbox_exploded) / (diag(stage.meta.bbox) || 1)));
      const zoomFor = (t: number) => 1 + (grow - 1) * t;
      const setExplode = (v: number) => {
        const ratio = zoomFor(v) / zoomFor(stage.explode);
        stage.setExplode(v);
        if (Math.abs(ratio - 1) > 1e-6) {
          const off = stage.camera.position.clone().sub(controls.target).multiplyScalar(ratio);
          stage.camera.position.copy(controls.target).add(off);
          controls.update();
        }
        if (slider && Math.abs(Number(slider.value) / 100 - v) > 0.001) slider.value = String(Math.round(v * 100));
        slider?.setAttribute('aria-valuetext', `${Math.round(v * 100)} percent exploded`);
      };
      slider?.removeAttribute('disabled');
      slider?.addEventListener('input', () => setExplode(Number(slider.value) / 100));
      spinBtn?.removeAttribute('disabled');
      spinBtn?.addEventListener('click', () => {
        controls.autoRotate = !controls.autoRotate;
        spinBtn.setAttribute('aria-pressed', String(controls.autoRotate));
        stage.invalidate();
      });

      let anim = 0;
      const tweenExplode = (to: number) => {
        cancelAnimationFrame(anim);
        if (reduced) return setExplode(to);
        const from = stage.explode;
        const t0 = performance.now();
        const step = (now: number) => {
          const k = Math.min((now - t0) / 700, 1);
          const e = 1 - (1 - k) ** 3;
          setExplode(from + (to - from) * e);
          if (k < 1) anim = requestAnimationFrame(step);
        };
        anim = requestAnimationFrame(step);
      };
      const reset = () => {
        // home, as seen at the current explode: the explode tween back to 0 then lands exactly on home
        const home = stage.homePosition.clone().sub(stage.homeTarget).multiplyScalar(zoomFor(stage.explode));
        stage.camera.position.copy(stage.homeTarget).add(home);
        controls.target.copy(stage.homeTarget);
        controls.update();
        tweenExplode(0);
        controls.autoRotate = !reduced;
        spinBtn?.setAttribute('aria-pressed', String(controls.autoRotate));
        stage.invalidate();
      };
      resetBtn?.removeAttribute('disabled');
      resetBtn?.addEventListener('click', reset);

      // keyboard: arrows orbit, +/- zoom, E explode, R reset, space toggles the spin
      host.addEventListener('keydown', (e) => {
        if (e.altKey || e.ctrlKey || e.metaKey) return; // leave browser shortcuts (zoom, find...) alone
        const step = e.shiftKey ? 0.35 : 0.12;
        const off = stage.camera.position.clone().sub(controls.target);
        const rotateY = (a: number) => off.applyAxisAngle(stage.camera.up, a);
        let handled = true;
        let moved = true; // orbit and zoom keys take over from the auto-rotation; E, R and Space do not
        switch (e.key) {
          case 'ArrowLeft':
            rotateY(-step);
            break;
          case 'ArrowRight':
            rotateY(step);
            break;
          case 'ArrowUp':
          case 'ArrowDown': {
            const axis = off.clone().cross(stage.camera.up).normalize();
            const next = off.clone().applyAxisAngle(axis, e.key === 'ArrowUp' ? step : -step);
            const elev = Math.asin(next.clone().normalize().dot(stage.camera.up));
            if (Math.abs(elev) < 1.45) off.copy(next);
            break;
          }
          case '+':
          case '=':
            off.multiplyScalar(0.88);
            break;
          case '-':
          case '_':
            off.multiplyScalar(1 / 0.88);
            break;
          case 'e':
          case 'E':
            tweenExplode(stage.explode > 0.5 ? 0 : 1);
            moved = false;
            break;
          case 'r':
          case 'R':
            reset();
            moved = false;
            break;
          case ' ':
            spinBtn?.click();
            moved = false;
            break;
          default:
            handled = false;
        }
        if (!handled) return;
        e.preventDefault();
        if (!moved) return;
        controls.autoRotate = false;
        spinBtn?.setAttribute('aria-pressed', 'false');
        const len = Math.min(Math.max(off.length(), controls.minDistance), controls.maxDistance);
        off.setLength(len);
        stage.camera.position.copy(controls.target).add(off);
        controls.update();
        stage.invalidate();
      });
    } catch (err) {
      root.classList.remove('is-loading');
      root.classList.add('is-fallback');
      if (status) status.textContent = 'The 3D model could not be shown, so here is the render instead.';
      console.warn('[frameworx] viewer fallback:', err);
    }
  };

  if (!('IntersectionObserver' in window)) {
    void start();
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        io.disconnect();
        void start();
      }
    },
    { rootMargin: '400px 0px' },
  );
  io.observe(root);
}

document.querySelectorAll<HTMLElement>('[data-viewer]').forEach(setup);
