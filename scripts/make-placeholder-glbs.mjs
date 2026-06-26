/**
 * make-placeholder-glbs.mjs
 * -------------------------------------------------------------------------
 * Generates TEMPORARY placeholder GLBs (one per slug) so the <PartDemo>
 * viewer can be proven end-to-end NOW, before the real Forge geometry lands.
 *
 * Each GLB is built from three.js primitives and bakes EXACTLY two animation
 * clips — matching the Forge asset contract in ATELIER.md:
 *    Run      : looping rotation of the assembly (mechanism "in motion")
 *    Explode  : 0->1 disassembly (sub-parts translate apart); viewer SCRUBS it
 *
 * Materials are on-brand PBR: brushed steel / graphite / black + ONE
 * blueprint-blue anodized accent.  The viewer loads these via the SAME
 * useGLTF('/forge/<slug>.glb') + useAnimations path the real GLBs will use, so
 * swapping in a real export is a file copy with ZERO code change.
 *
 * Run:  node scripts/make-placeholder-glbs.mjs
 * -------------------------------------------------------------------------
 */
import * as THREE from "three";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";
import { writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

// GLTFExporter's binary writer uses the browser FileReader API to read its
// assembled Blob back as an ArrayBuffer. Node has no global FileReader, so
// provide a minimal polyfill backed by Blob.arrayBuffer() (deferred to a
// microtask, matching the async onloadend contract the exporter relies on).
if (typeof globalThis.FileReader === "undefined") {
  globalThis.FileReader = class {
    readAsArrayBuffer(blob) {
      Promise.resolve(blob.arrayBuffer()).then(
        (ab) => {
          this.result = ab;
          this.onloadend?.();
        },
        (err) => this.onerror?.(err)
      );
    }
  };
}

const __dirname = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = join(__dirname, "..", "public", "forge");
mkdirSync(OUT_DIR, { recursive: true });

// --- on-brand materials --------------------------------------------------
const MAT = {
  steel:    () => new THREE.MeshStandardMaterial({ color: 0xc7ccd1, metalness: 0.92, roughness: 0.34 }),
  graphite: () => new THREE.MeshStandardMaterial({ color: 0x3a4047, metalness: 0.55, roughness: 0.5 }),
  black:    () => new THREE.MeshStandardMaterial({ color: 0x14161a, metalness: 0.4, roughness: 0.62 }),
  accent:   () => new THREE.MeshStandardMaterial({ color: 0x2f6bdb, metalness: 0.68, roughness: 0.28 }),
};

// geometry factories (small, loosely themed proxies — not real geometry)
const GEO = {
  box: (x, y, z) => new THREE.BoxGeometry(x, y, z),
  cyl: (r1, r2, h, seg = 36) => new THREE.CylinderGeometry(r1, r2, h, seg),
  disc: (r, h, seg = 48) => new THREE.CylinderGeometry(r, r, h, seg),
  torus: (r, t, seg = 36) => new THREE.TorusGeometry(r, t, 12, seg),
};

/**
 * Part definition: { name, geo, mat, pos:[x,y,z], rot?:[x,y,z], explode:[x,y,z] }
 * `explode` is the offset added to `pos` at Explode t=1.
 */
const PARTS = {
  "v12-engine": [
    { name: "block",   geo: GEO.box(1.1, 0.7, 1.5),  mat: "graphite", pos: [0, 0, 0],     explode: [0, -0.7, 0] },
    { name: "bankL",   geo: GEO.box(0.42, 0.6, 1.4), mat: "steel",    pos: [-0.42, 0.55, 0], rot: [0, 0, 0.5], explode: [-0.9, 0.7, 0] },
    { name: "bankR",   geo: GEO.box(0.42, 0.6, 1.4), mat: "steel",    pos: [0.42, 0.55, 0],  rot: [0, 0, -0.5], explode: [0.9, 0.7, 0] },
    { name: "crank",   geo: GEO.cyl(0.16, 0.16, 1.6),mat: "accent",   pos: [0, -0.25, 0], rot: [Math.PI / 2, 0, 0], explode: [0, -1.4, 0] },
    { name: "plenum",  geo: GEO.box(0.7, 0.22, 1.2), mat: "black",    pos: [0, 0.95, 0],  explode: [0, 1.5, 0] },
  ],
  "brake-caliper": [
    { name: "rotor",  geo: GEO.disc(1.05, 0.12),    mat: "steel",    pos: [0, 0, 0], rot: [Math.PI / 2, 0, 0], explode: [0, 0, 0] },
    { name: "hat",    geo: GEO.disc(0.42, 0.2),     mat: "black",    pos: [0, 0, 0.02], rot: [Math.PI / 2, 0, 0], explode: [0, 0, 0.6] },
    { name: "caliper",geo: GEO.box(0.4, 0.85, 0.55),mat: "accent",   pos: [-0.95, 0.3, 0], explode: [-1.0, 0.5, 0] },
    { name: "padA",   geo: GEO.box(0.32, 0.5, 0.06),mat: "graphite", pos: [-0.78, 0.3, 0.16], explode: [-0.6, 0.5, 0.8] },
    { name: "padB",   geo: GEO.box(0.32, 0.5, 0.06),mat: "graphite", pos: [-0.78, 0.3, -0.16], explode: [-0.6, 0.5, -0.8] },
  ],
  turbocharger: [
    { name: "chra",      geo: GEO.cyl(0.34, 0.34, 0.5),  mat: "graphite", pos: [0, 0, 0], rot: [0, 0, Math.PI / 2], explode: [0, 0, 0] },
    { name: "turbineHs", geo: GEO.cyl(0.62, 0.4, 0.55),  mat: "steel",    pos: [-0.6, 0, 0], rot: [0, 0, Math.PI / 2], explode: [-1.1, 0, 0] },
    { name: "compHs",    geo: GEO.cyl(0.4, 0.62, 0.55),  mat: "steel",    pos: [0.6, 0, 0],  rot: [0, 0, Math.PI / 2], explode: [1.1, 0, 0] },
    { name: "wheel",     geo: GEO.cyl(0.5, 0.2, 0.18, 8),mat: "accent",   pos: [0.55, 0, 0], rot: [0, 0, Math.PI / 2], explode: [1.7, 0, 0] },
  ],
  gearbox: [
    { name: "casing", geo: GEO.box(1.3, 1.0, 0.9),  mat: "steel",    pos: [0, 0, 0], explode: [0, 0, -1.0] },
    { name: "gearA",  geo: GEO.disc(0.5, 0.18, 24), mat: "graphite", pos: [-0.28, 0.12, 0.5], rot: [Math.PI / 2, 0, 0], explode: [-0.5, 0.3, 1.1] },
    { name: "gearB",  geo: GEO.disc(0.34, 0.18, 18),mat: "accent",   pos: [0.32, -0.18, 0.5], rot: [Math.PI / 2, 0, 0], explode: [0.6, -0.4, 1.4] },
    { name: "shaft",  geo: GEO.cyl(0.1, 0.1, 1.4),  mat: "black",    pos: [-0.28, 0.12, 0.2], rot: [Math.PI / 2, 0, 0], explode: [-0.5, 0.3, 1.8] },
  ],
  coilover: [
    { name: "damper", geo: GEO.cyl(0.18, 0.18, 1.6),mat: "graphite", pos: [0, 0, 0], explode: [0, 0, 0] },
    { name: "spring", geo: GEO.cyl(0.42, 0.42, 1.3, 48), mat: "steel", pos: [0, 0.05, 0], explode: [0, 0, 0] },
    { name: "topMount", geo: GEO.disc(0.5, 0.12),  mat: "accent",   pos: [0, 0.92, 0], explode: [0, 1.6, 0] },
    { name: "lowMount", geo: GEO.disc(0.34, 0.14), mat: "black",    pos: [0, -0.86, 0], explode: [0, -1.5, 0] },
  ],
};

function buildAssembly(parts) {
  const assembly = new THREE.Group();
  assembly.name = "assembly";

  const explodeTracks = [];
  for (const p of parts) {
    const mesh = new THREE.Mesh(p.geo, MAT[p.mat]());
    mesh.name = p.name;
    mesh.position.set(...p.pos);
    if (p.rot) mesh.rotation.set(...p.rot);
    assembly.add(mesh);

    const [ox, oy, oz] = p.explode;
    if (ox || oy || oz) {
      explodeTracks.push(
        new THREE.VectorKeyframeTrack(
          `${p.name}.position`,
          [0, 1],
          [...p.pos, p.pos[0] + ox, p.pos[1] + oy, p.pos[2] + oz]
        )
      );
    }
  }

  // Run: rotate the whole assembly 0 -> 360deg about Y, looping (4s).
  const q0 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), 0);
  const q1 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (2 * Math.PI) / 3);
  const q2 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (4 * Math.PI) / 3);
  const q3 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), 2 * Math.PI);
  const runTrack = new THREE.QuaternionKeyframeTrack(
    "assembly.quaternion",
    [0, 1.333, 2.667, 4],
    [
      q0.x, q0.y, q0.z, q0.w,
      q1.x, q1.y, q1.z, q1.w,
      q2.x, q2.y, q2.z, q2.w,
      q3.x, q3.y, q3.z, q3.w,
    ]
  );

  const runClip = new THREE.AnimationClip("Run", 4, [runTrack]);
  const explodeClip = new THREE.AnimationClip("Explode", 1, explodeTracks);

  return { assembly, clips: [runClip, explodeClip] };
}

function exportGlb(scene, clips) {
  return new Promise((resolve, reject) => {
    const exporter = new GLTFExporter();
    exporter.parse(
      scene,
      (result) => resolve(Buffer.from(result)),
      (err) => reject(err),
      { binary: true, animations: clips, onlyVisible: true }
    );
  });
}

async function main() {
  const summary = [];
  for (const [slug, parts] of Object.entries(PARTS)) {
    const scene = new THREE.Scene();
    scene.name = slug;
    const { assembly, clips } = buildAssembly(parts);
    scene.add(assembly);

    const buf = await exportGlb(scene, clips);
    const dest = join(OUT_DIR, `${slug}.glb`);
    writeFileSync(dest, buf);
    summary.push(`${slug}.glb  ${(buf.length / 1024).toFixed(1)} KB  clips=[${clips.map((c) => c.name).join(",")}]`);
  }
  console.log("Placeholder GLBs written to public/forge:");
  for (const s of summary) console.log("  " + s);
}

main().catch((e) => {
  console.error("FAILED:", e);
  process.exit(1);
});
