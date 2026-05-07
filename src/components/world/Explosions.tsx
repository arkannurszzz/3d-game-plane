import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

interface ExplosionData {
  x: number; y: number; z: number;
  age: number;
  scale: number;
  duration: number;
}

const MAX_EXPLOSIONS = 20;
const pool: ExplosionData[] = [];

export function spawnExplosion(x: number, y: number, z: number, scale = 1) {
  if (pool.length >= MAX_EXPLOSIONS) pool.shift();
  pool.push({ x, y, z, age: 0, scale, duration: 1.2 });
}

export function ExplosionRenderer() {
  // 3 layers per explosion: core(white), fire(orange), smoke(dark)
  const coreRef = useRef<THREE.InstancedMesh>(null);
  const fireRef = useRef<THREE.InstancedMesh>(null);
  const smokeRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useRef(new THREE.Object3D()).current;
  const color = useRef(new THREE.Color()).current;

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);

    // Update ages & remove finished
    for (let i = pool.length - 1; i >= 0; i--) {
      pool[i].age += dt;
      if (pool[i].age >= pool[i].duration) pool.splice(i, 1);
    }

    const count = pool.length;
    if (coreRef.current) coreRef.current.count = count;
    if (fireRef.current) fireRef.current.count = count;
    if (smokeRef.current) smokeRef.current.count = count;

    for (let i = 0; i < count; i++) {
      const e = pool[i];
      const t = e.age / e.duration; // 0→1
      const fade = Math.max(0, 1 - t);

      dummy.position.set(e.x, e.y, e.z);

      // Core — small, bright, fades fast
      const coreScale = e.scale * (0.3 + t * 1.5);
      dummy.scale.setScalar(coreScale);
      dummy.updateMatrix();
      if (coreRef.current) {
        coreRef.current.setMatrixAt(i, dummy.matrix);
        color.setRGB(1, 1, fade);
        coreRef.current.setColorAt(i, color);
      }

      // Fire — medium, orange
      const fireScale = e.scale * (0.6 + t * 3);
      dummy.scale.setScalar(fireScale);
      dummy.updateMatrix();
      if (fireRef.current) {
        fireRef.current.setMatrixAt(i, dummy.matrix);
        color.setRGB(1, 0.4 * fade, 0);
        fireRef.current.setColorAt(i, color);
      }

      // Smoke — large, dark, lingers
      const smokeScale = e.scale * (1 + t * 4);
      dummy.scale.setScalar(smokeScale);
      dummy.updateMatrix();
      if (smokeRef.current) {
        smokeRef.current.setMatrixAt(i, dummy.matrix);
        color.setRGB(0.2 * fade, 0.15 * fade, 0.1 * fade);
        smokeRef.current.setColorAt(i, color);
      }
    }

    if (coreRef.current) {
      coreRef.current.instanceMatrix.needsUpdate = true;
      if (coreRef.current.instanceColor) coreRef.current.instanceColor.needsUpdate = true;
    }
    if (fireRef.current) {
      fireRef.current.instanceMatrix.needsUpdate = true;
      if (fireRef.current.instanceColor) fireRef.current.instanceColor.needsUpdate = true;
    }
    if (smokeRef.current) {
      smokeRef.current.instanceMatrix.needsUpdate = true;
      if (smokeRef.current.instanceColor) smokeRef.current.instanceColor.needsUpdate = true;
    }
  });

  return (
    <>
      {/* Core flash */}
      <instancedMesh
        ref={(el) => { coreRef.current = el; if (el) el.count = 0; }}
        args={[undefined, undefined, MAX_EXPLOSIONS]}
        frustumCulled={false}
      >
        <sphereGeometry args={[1, 6, 6]} />
        <meshBasicMaterial transparent opacity={0.9} toneMapped={false} depthWrite={false} />
      </instancedMesh>

      {/* Fire ball */}
      <instancedMesh
        ref={(el) => { fireRef.current = el; if (el) el.count = 0; }}
        args={[undefined, undefined, MAX_EXPLOSIONS]}
        frustumCulled={false}
      >
        <sphereGeometry args={[1, 6, 6]} />
        <meshBasicMaterial transparent opacity={0.7} toneMapped={false} depthWrite={false} />
      </instancedMesh>

      {/* Smoke */}
      <instancedMesh
        ref={(el) => { smokeRef.current = el; if (el) el.count = 0; }}
        args={[undefined, undefined, MAX_EXPLOSIONS]}
        frustumCulled={false}
      >
        <sphereGeometry args={[1, 5, 5]} />
        <meshBasicMaterial transparent opacity={0.5} toneMapped={false} depthWrite={false} />
      </instancedMesh>
    </>
  );
}
