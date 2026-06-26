"use client";

import { Suspense, useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import {
  OrbitControls,
  Environment,
  Lightformer,
  ContactShadows,
  useGLTF,
  useAnimations,
} from "@react-three/drei";
import * as THREE from "three";

const ACCENT = new THREE.Color("#2f6bdb");

type Vec3 = [number, number, number];

function eachMaterial(mesh: THREE.Mesh, fn: (m: THREE.Material) => void) {
  const mat = mesh.material;
  if (Array.isArray(mat)) mat.forEach(fn);
  else if (mat) fn(mat);
}

function Model({
  url,
  explode,
  running,
  blueprint,
  onReady,
}: {
  url: string;
  explode: number;
  running: boolean;
  blueprint: boolean;
  onReady?: () => void;
}) {
  const { scene, animations } = useGLTF(url);

  // Model only renders once useGLTF has resolved -> signal the GLB is ready.
  useEffect(() => {
    onReady?.();
  }, [onReady]);

  // Two independent scene graphs: a photoreal "solid" and a blue wireframe.
  // World-space clipping splits them down the middle (the signature half/half).
  const solid = useMemo(() => {
    const s = scene.clone(true);
    s.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        eachMaterial(m, () => {});
        if (Array.isArray(m.material)) m.material = m.material.map((x) => x.clone());
        else m.material = m.material.clone();
        eachMaterial(m, (mat) => {
          mat.clipShadows = true;
        });
      }
    });
    return s;
  }, [scene]);

  const wire = useMemo(() => {
    const s = scene.clone(true);
    s.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.material = new THREE.MeshBasicMaterial({
          color: ACCENT,
          wireframe: true,
          transparent: true,
          opacity: 0.85,
        });
      }
    });
    return s;
  }, [scene]);

  const { actions: actA, mixer: mixA } = useAnimations(animations, solid);
  const { actions: actB, mixer: mixB } = useAnimations(animations, wire);

  const runDur = actA.Run?.getClip().duration ?? 4;
  const expDur = actA.Explode?.getClip().duration ?? 1;

  const planes = useMemo(
    () => ({
      right: new THREE.Plane(new THREE.Vector3(1, 0, 0), 0), // keep x >= 0
      left: new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0), // keep x <= 0
    }),
    []
  );

  // Auto-fit: real Forge parts are exported at true meter scale (~0.1-0.4m),
  // but the per-part cameras frame a ~2.4-unit object. Normalize every GLB to a
  // consistent max-dimension + recenter to origin so any part frames correctly
  // (and the world-space split stays down the middle). Explode offsets scale
  // proportionally; rotations are scale-invariant.
  const fit = useMemo(() => {
    const box = new THREE.Box3().setFromObject(scene);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z) || 1;
    const s = 2.4 / maxDim;
    return { s, pos: [-center.x * s, -center.y * s, -center.z * s] as Vec3 };
  }, [scene]);

  // Prime both mixers: both clips always "playing" but paused — we set .time
  // manually each frame and apply with mixer.update(0). This makes Explode a
  // true scrub (assembled<->exploded) and keeps the two graphs perfectly synced.
  useEffect(() => {
    for (const acts of [actA, actB]) {
      if (acts.Run) {
        acts.Run.reset().play();
        acts.Run.paused = true;
      }
      if (acts.Explode) {
        acts.Explode.reset().play();
        acts.Explode.paused = true;
        acts.Explode.clampWhenFinished = true;
      }
    }
  }, [actA, actB]);

  // Toggle the half/half split.
  useEffect(() => {
    solid.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh)
        eachMaterial(m, (mat) => {
          mat.clippingPlanes = blueprint ? [planes.right] : [];
          mat.needsUpdate = true;
        });
    });
    wire.visible = blueprint;
    wire.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh)
        eachMaterial(m, (mat) => {
          mat.clippingPlanes = blueprint ? [planes.left] : [];
        });
    });
  }, [blueprint, solid, wire, planes]);

  // Dispose cloned materials on unmount (geometry is shared with the GLTF cache).
  useEffect(
    () => () => {
      solid.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) eachMaterial(m, (mat) => mat.dispose());
      });
      wire.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) eachMaterial(m, (mat) => mat.dispose());
      });
    },
    [solid, wire]
  );

  const runT = useRef(0);
  useFrame((_, delta) => {
    if (running) runT.current = (runT.current + Math.min(delta, 0.05)) % runDur;
    const t = runT.current;
    const e = Math.max(0, Math.min(1, explode)) * expDur;
    for (const acts of [actA, actB]) {
      if (acts.Run) acts.Run.time = t;
      if (acts.Explode) acts.Explode.time = e;
    }
    mixA.update(0);
    mixB.update(0);
  });

  return (
    <group scale={fit.s} position={fit.pos}>
      <primitive object={solid} />
      <primitive object={wire} />
    </group>
  );
}

export default function PartScene({
  slug,
  explode,
  running,
  blueprint,
  camera,
  target,
  onReady,
}: {
  slug: string;
  explode: number;
  running: boolean;
  blueprint: boolean;
  camera: Vec3;
  target: Vec3;
  onReady?: () => void;
}) {
  const url = `/forge/${slug}.glb`;
  return (
    <Canvas
      dpr={[1, 2]}
      camera={{ position: camera, fov: 32, near: 0.1, far: 60 }}
      gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
      onCreated={({ gl }) => {
        gl.localClippingEnabled = true;
      }}
      style={{ width: "100%", height: "100%" }}
    >
      <hemisphereLight args={[0xffffff, 0x9fb2cc, 1.0]} />
      <directionalLight position={[4, 6, 5]} intensity={2.1} />
      <directionalLight position={[-5, 2, -3]} intensity={0.7} color="#cfe0ff" />
      <Environment resolution={256}>
        <Lightformer form="rect" intensity={2} position={[0, 4, 3]} scale={[9, 4, 1]} />
        <Lightformer form="rect" intensity={1.1} position={[-4, 1, 3]} scale={[3, 6, 1]} color="#e2ecff" />
        <Lightformer form="ring" intensity={0.6} position={[4, 2, -3]} scale={3} color="#ffffff" />
      </Environment>
      <Suspense fallback={null}>
        <Model url={url} explode={explode} running={running} blueprint={blueprint} onReady={onReady} />
      </Suspense>
      <ContactShadows
        position={[0, -1.2, 0]}
        opacity={0.3}
        blur={2.7}
        scale={8}
        far={3.4}
        color="#16386e"
        resolution={256}
      />
      <OrbitControls
        makeDefault
        enablePan={false}
        target={target}
        minDistance={2.8}
        maxDistance={11}
        enableDamping
        dampingFactor={0.08}
        minPolarAngle={Math.PI * 0.18}
        maxPolarAngle={Math.PI * 0.82}
      />
    </Canvas>
  );
}
