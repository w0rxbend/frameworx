// SPDX-License-Identifier: GPL-3.0-or-later
// A small three.js stage for the frames' web models (tools/web3d): PBR with a room environment, studio
// lights and neutral tone mapping, motion-blur prop discs, meshopt/Draco decoding, an exploded view driven
// by each part's own offset, and rendering only while something is visible and changing. Loaded lazily,
// never on the critical path.
import {
  Box3,
  Color,
  DirectionalLight,
  Group,
  type Material,
  type Mesh,
  type MeshStandardMaterial,
  NeutralToneMapping,
  type Object3D,
  PMREMGenerator,
  PerspectiveCamera,
  SRGBColorSpace,
  Scene,
  ShaderMaterial,
  Vector3,
  WebGLRenderer,
} from 'three';
import type { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export interface ModelPart {
  name: string;
  material?: string;
  role?: string;
  explode?: [number, number, number];
}
export interface ModelMeta {
  slug?: string;
  units?: string;
  bbox?: { min: [number, number, number]; max: [number, number, number] };
  bbox_exploded?: { min: [number, number, number]; max: [number, number, number] };
  parts?: ModelPart[];
  camera?: { position: [number, number, number]; target: [number, number, number]; fov?: number; near?: number; far?: number };
  compression?: string;
}

export interface PartRef {
  node: Object3D;
  name: string;
  role: string;
  base: Vector3;
  offset: Vector3;
}

export interface StageOptions {
  /** Upper bound for the device pixel ratio. */
  maxDpr?: number;
  exposure?: number;
}

const tmp = new Vector3();
const tmpBox = new Box3();

/**
 * A spinning prop, the way a camera sees one: an empty hub, a faint blur that thickens towards the tips and a
 * crisp ring where the tips run. Drawn from the disc's own radius, so it fits every prop size; the disc's
 * normal is its thinnest axis. Only the disc's side facing the camera is drawn, so it never doubles up.
 */
function propMaterial(mesh: Mesh, base: Material): ShaderMaterial {
  const g = mesh.geometry;
  if (!g.boundingBox) g.computeBoundingBox();
  if (!g.attributes.normal) g.computeVertexNormals();
  const bb = g.boundingBox ?? new Box3();
  const size = bb.getSize(new Vector3());
  const centre = bb.getCenter(new Vector3());
  const dims = [size.x, size.y, size.z];
  const axis = dims.indexOf(Math.min(...dims));
  const mask = new Vector3(1, 1, 1).setComponent(axis, 0);
  const radius = Math.max(...dims.filter((_, i) => i !== axis)) / 2 || 1;
  const tint = (base as MeshStandardMaterial).color?.clone() ?? new Color(0x99ccfa);
  return new ShaderMaterial({
    name: 'prop-blur',
    uniforms: {
      uColor: { value: tint.lerp(new Color(0xffffff), 0.6) },
      uCentre: { value: centre },
      uMask: { value: mask },
      uAxis: { value: new Vector3(1, 1, 1).sub(mask) },
      uRadius: { value: radius },
    },
    vertexShader: /* glsl */ `
      varying vec3 vPos;
      varying vec3 vNrm;
      void main() {
        vPos = position;
        vNrm = normal;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform vec3 uCentre;
      uniform vec3 uMask;
      uniform vec3 uAxis;
      uniform float uRadius;
      varying vec3 vPos;
      varying vec3 vNrm;
      void main() {
        float r = length((vPos - uCentre) * uMask) / uRadius;
        float aa = max(fwidth(r), 0.002) * 1.5;
        // an even veil (a gradient here reads as the inside of a dish), a thin tip line and a fine edge
        float blur = smoothstep(0.12, 0.24, r) * 0.06;
        float ring = smoothstep(0.925 - aa, 0.945, r) * (1.0 - smoothstep(0.962, 0.975 + aa, r)) * 0.15;
        float rim = smoothstep(0.985 - aa, 0.993, r) * (1.0 - smoothstep(0.997, 1.0 + aa, r)) * 0.1;
        // only the faces of the disc: its thin side wall would otherwise read as the rim of a dish
        float face = smoothstep(0.35, 0.8, abs(dot(normalize(vNrm), uAxis)));
        gl_FragColor = vec4(uColor, (blur + ring + rim) * face);
        #include <colorspace_fragment>
      }`,
    transparent: true,
    depthWrite: false,
    toneMapped: false,
  });
}

export class Stage {
  readonly host: HTMLElement;
  readonly canvas: HTMLCanvasElement;
  readonly renderer: WebGLRenderer;
  readonly scene = new Scene();
  readonly camera: PerspectiveCamera;
  /** Everything rotates with this: the frame sits inside, centred. */
  readonly pivot = new Group();
  parts: PartRef[] = [];
  meta: ModelMeta = {};
  radius = 200;
  explode = 0;
  /** Radians per second about the vertical axis (0 = still). */
  spin = 0;
  controls: OrbitControls | null = null;
  homePosition = new Vector3();
  homeTarget = new Vector3();
  /** Vertical shift of the picture, as a fraction of the height (positive = down). */
  shiftY = 0;
  /** Camera distance as a multiple of the home distance. */
  dolly = 1;
  onRender: (() => void) | null = null;

  private dirty = true;
  private visible = false;
  private raf = 0;
  private last = 0;
  private ro: ResizeObserver;
  private io: IntersectionObserver;
  private disposed = false;
  private maxDpr: number;

  constructor(host: HTMLElement, opts: StageOptions = {}) {
    this.host = host;
    this.maxDpr = opts.maxDpr ?? 2;
    this.canvas = document.createElement('canvas');
    this.canvas.className = 'stage-canvas';
    this.canvas.setAttribute('aria-hidden', 'true');
    this.renderer = new WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
    this.renderer.outputColorSpace = SRGBColorSpace;
    // Khronos PBR Neutral: base colours come out as the palette says (ACES turns the orange sleeves to peach)
    this.renderer.toneMapping = NeutralToneMapping;
    this.renderer.toneMappingExposure = opts.exposure ?? 1;
    this.renderer.setClearColor(0x000000, 0);

    const pmrem = new PMREMGenerator(this.renderer);
    const room = new RoomEnvironment();
    this.scene.environment = pmrem.fromScene(room, 0.04).texture;
    this.scene.environmentIntensity = 0.85;
    room.dispose();
    pmrem.dispose();

    // studio lighting: a warm key from above front, a cool rim from behind that draws the silhouette out
    // of a dark page, and a low fill so the belly does not fall into black
    const key = new DirectionalLight(0xfff4e8, 1.6);
    key.position.set(1, 2.2, 1.4);
    const rim = new DirectionalLight(0xcfe3ff, 1.5);
    rim.position.set(-1.6, 1.1, -2.2);
    const fill = new DirectionalLight(0xffffff, 0.35);
    fill.position.set(-1, -0.6, 1.2);
    this.scene.add(key, rim, fill);

    this.camera = new PerspectiveCamera(30, 1, 1, 10000);
    this.scene.add(this.pivot);
    host.append(this.canvas);

    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(host);
    this.io = new IntersectionObserver((entries) => {
      this.visible = entries.some((e) => e.isIntersecting);
      this.loop();
    });
    this.io.observe(host);
    document.addEventListener('visibilitychange', this.onVisibility);
    this.resize();
  }

  private onVisibility = () => this.loop();

  async load(glbUrl: string, metaUrl: string | null): Promise<void> {
    if (metaUrl) {
      try {
        const res = await fetch(metaUrl);
        if (res.ok) this.meta = (await res.json()) as ModelMeta;
      } catch {
        /* the GLB's own extras still carry the explode offsets */
      }
    }
    const loader = new GLTFLoader();
    loader.setMeshoptDecoder(MeshoptDecoder);
    const draco = new DRACOLoader(); // its decoder files are bundled and fetched only for Draco models
    loader.setDRACOLoader(draco);
    const gltf = await loader.loadAsync(glbUrl);
    draco.dispose();
    if (this.disposed) return;

    const model = gltf.scene;
    // centre the model on its assembled bounding box (tools/web3d already does; this is a safety net)
    const box = new Box3().setFromObject(model);
    const centre = box.getCenter(new Vector3());
    model.position.sub(centre);
    this.radius = Math.max(box.getSize(tmp).length() / 2, 1);
    this.pivot.add(model);

    const byName = new Map((this.meta.parts ?? []).map((p) => [p.name, p]));
    const parts: PartRef[] = [];
    model.traverse((o) => {
      const ud = o.userData as { explode?: unknown; role?: unknown; name?: unknown };
      const fromMeta = byName.get(o.name);
      const ex = Array.isArray(ud.explode) ? (ud.explode as number[]) : fromMeta?.explode;
      if (ex && ex.length === 3 && o !== model) {
        parts.push({
          node: o,
          name: o.name,
          role: typeof ud.role === 'string' ? ud.role : (fromMeta?.role ?? ''),
          base: o.position.clone(),
          offset: new Vector3(ex[0], ex[1], ex[2]),
        });
      }
      const mesh = o as Mesh;
      if (mesh.isMesh) {
        mesh.frustumCulled = true;
        const mats = (Array.isArray(mesh.material) ? mesh.material : [mesh.material]) as Material[];
        const role = (o.parent?.userData as { role?: unknown } | undefined)?.role ?? ud.role;
        if (!Array.isArray(mesh.material) && (mats[0].name === 'prop' || role === 'prop')) {
          mesh.material = propMaterial(mesh, mats[0]);
          mesh.renderOrder = 2; // after the opaque frame and the clear parts
          return;
        }
        for (const m of mats) {
          if (m.transparent) m.depthWrite = false;
          // the battery is a stand-in block: satin graphite, so it does not outshine the frame
          if (m.name === 'battery' && 'color' in m) {
            const sm = m as MeshStandardMaterial;
            sm.color.set(0x30343c);
            sm.roughness = 0.5;
          }
        }
      }
    });
    this.parts = parts;

    const cam = this.meta.camera;
    if (cam?.position && cam.target) {
      this.homePosition.fromArray(cam.position);
      this.homeTarget.fromArray(cam.target);
      if (cam.fov) this.camera.fov = cam.fov;
    } else {
      const dist = this.radius / Math.sin((this.camera.fov * Math.PI) / 360);
      this.homePosition.set(0.62, 0.5, 0.78).normalize().multiplyScalar(dist);
      this.homeTarget.set(0, 0, 0);
    }
    // the exploded model is bigger: keep it in frame at t = 1 by stepping back a little
    this.camera.near = Math.max(this.radius / 50, 0.1);
    this.camera.far = this.radius * 40;
    this.camera.position.copy(this.homePosition);
    this.camera.lookAt(this.homeTarget);
    this.resize();
    this.renderer.compile(this.scene, this.camera);
    this.invalidate();
  }

  /** Frame the shot: shift the picture down by `shiftY` of the height, move the camera `dolly` x away. */
  setView(shiftY: number, dolly: number): void {
    this.shiftY = shiftY;
    this.dolly = dolly;
    this.applyView();
  }

  private applyView(): void {
    const w = Math.max(1, this.host.clientWidth);
    const h = Math.max(1, this.host.clientHeight);
    if (this.shiftY) this.camera.setViewOffset(w, h, 0, -this.shiftY * h, w, h);
    else this.camera.clearViewOffset();
    if (!this.controls) {
      this.camera.position.copy(this.homeTarget).addScaledVector(tmp.copy(this.homePosition).sub(this.homeTarget), this.dolly);
      this.camera.lookAt(this.homeTarget);
    }
    this.camera.updateProjectionMatrix();
    this.invalidate();
  }

  setExplode(t: number): void {
    const v = Math.max(0, Math.min(1, t));
    if (v === this.explode && this.parts.length) return;
    this.explode = v;
    for (const p of this.parts) p.node.position.copy(p.base).addScaledVector(p.offset, v);
    this.invalidate();
  }

  /**
   * Screen position (CSS px within the host) of a part whose name matches: of several (four arm sleeves,
   * say) the one nearest the camera, so the point always lands on something you can see.
   */
  project(match: RegExp): { x: number; y: number; ok: boolean } {
    let best: { x: number; y: number; z: number } | null = null;
    for (const p of this.parts) {
      if (!p.node.visible || !match.test(p.name)) continue;
      tmpBox.makeEmpty().expandByObject(p.node);
      if (tmpBox.isEmpty()) continue;
      tmpBox.getCenter(tmp).project(this.camera);
      if (!best || tmp.z < best.z) best = { x: tmp.x, y: tmp.y, z: tmp.z };
    }
    if (!best) return { x: 0, y: 0, ok: false };
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    return { x: (best.x * 0.5 + 0.5) * w, y: (-best.y * 0.5 + 0.5) * h, ok: best.z < 1 };
  }

  /** Screen-space box (CSS px within the host) around every visible part, part by part (tighter than one box). */
  screenBounds(): { minX: number; maxX: number; minY: number; maxY: number } {
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    const out = { minX: Infinity, maxX: -Infinity, minY: Infinity, maxY: -Infinity };
    for (const p of this.parts) {
      if (!p.node.visible) continue;
      tmpBox.makeEmpty().expandByObject(p.node);
      if (tmpBox.isEmpty()) continue;
      const { min, max } = tmpBox;
      for (let i = 0; i < 8; i++) {
        tmp.set(i & 1 ? max.x : min.x, i & 2 ? max.y : min.y, i & 4 ? max.z : min.z).project(this.camera);
        const x = (tmp.x * 0.5 + 0.5) * w;
        const y = (-tmp.y * 0.5 + 0.5) * h;
        if (x < out.minX) out.minX = x;
        if (x > out.maxX) out.maxX = x;
        if (y < out.minY) out.minY = y;
        if (y > out.maxY) out.maxY = y;
      }
    }
    if (out.minX === Infinity) return { minX: w / 2, maxX: w / 2, minY: h / 2, maxY: h / 2 };
    return out;
  }

  /** Hide (or show again) the parts whose names match. */
  setHidden(match: RegExp, hidden = true): void {
    for (const p of this.parts) if (match.test(p.name)) p.node.visible = !hidden;
    this.invalidate();
  }

  hasPart(match: RegExp): boolean {
    return this.parts.some((p) => match.test(p.name));
  }

  invalidate(): void {
    this.dirty = true;
    this.loop();
  }

  resize(): void {
    const w = Math.max(1, this.host.clientWidth);
    const h = Math.max(1, this.host.clientHeight);
    const small = Math.min(w, h) < 520;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, small ? Math.min(this.maxDpr, 1.75) : this.maxDpr));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    // narrow viewports: widen the view so the arms are not cropped
    const base = this.meta.camera?.fov ?? 30;
    this.camera.fov = this.camera.aspect < 1 ? Math.min(base / Math.max(this.camera.aspect, 0.55), 58) : base;
    this.applyView();
  }

  private active(): boolean {
    return this.visible && document.visibilityState === 'visible' && !this.disposed;
  }

  // One requestAnimationFrame chain at most. `raf` stays set for the whole tick, so an invalidate()
  // fired from inside it (OrbitControls emits 'change' from update()) cannot start a second chain.
  private loop = (): void => {
    if (this.raf || !this.active()) return;
    this.last = performance.now();
    this.raf = requestAnimationFrame(this.tick);
  };

  private tick = (now: number): void => {
    if (!this.active()) {
      this.raf = 0;
      return;
    }
    const dt = Math.min((now - this.last) / 1000, 0.05);
    this.last = now;
    let moving = false;
    if (this.spin) {
      this.pivot.rotation.y += this.spin * dt;
      moving = true;
    }
    if (this.controls) {
      if (this.controls.update(dt)) moving = true;
      if (this.controls.autoRotate) moving = true;
    }
    if (this.dirty || moving) {
      this.dirty = false;
      this.renderer.render(this.scene, this.camera);
      this.onRender?.();
    }
    this.raf = moving || this.dirty ? requestAnimationFrame(this.tick) : 0;
  };

  /** Keep rendering for a while (e.g. while the user drags). */
  kick(): void {
    this.invalidate();
  }

  dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.raf);
    this.ro.disconnect();
    this.io.disconnect();
    document.removeEventListener('visibilitychange', this.onVisibility);
    this.controls?.dispose();
    this.scene.traverse((o) => {
      const mesh = o as Mesh;
      if (mesh.isMesh) {
        mesh.geometry.dispose();
        const mats = (Array.isArray(mesh.material) ? mesh.material : [mesh.material]) as Material[];
        mats.forEach((m) => m.dispose());
      }
    });
    this.scene.environment?.dispose();
    this.renderer.dispose();
    this.canvas.remove();
  }
}

export function webglAvailable(): boolean {
  try {
    const c = document.createElement('canvas');
    return Boolean(c.getContext('webgl2') ?? c.getContext('webgl'));
  } catch {
    return false;
  }
}
