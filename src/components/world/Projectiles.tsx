import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { WeaponConfig } from "../../data/planes";

interface ProjectileData {
  position: THREE.Vector3;
  direction: THREE.Vector3;
  speed: number;
  lifetime: number;
  age: number;
  type: WeaponConfig["type"];
}

const MAX_PROJECTILES = 100;
const pool: ProjectileData[] = [];

export function getPlayerProjectiles() {
  return pool;
}

export function spawnProjectile(
  weapon: WeaponConfig,
  planePos: THREE.Vector3,
  planeRotation: THREE.Euler,
) {
  const offset = new THREE.Vector3(...weapon.spawnOffset);
  offset.applyEuler(planeRotation);

  const dir = new THREE.Vector3(
    Math.sin(planeRotation.y) * Math.cos(planeRotation.x),
    -Math.sin(planeRotation.x),
    Math.cos(planeRotation.y) * Math.cos(planeRotation.x),
  ).normalize();

  if (weapon.type === "bomb") {
    dir.y -= 0.3;
    dir.normalize();
  }

  if (pool.length >= MAX_PROJECTILES) pool.shift();

  pool.push({
    position: new THREE.Vector3(
      planePos.x + offset.x,
      planePos.y + offset.y,
      planePos.z + offset.z,
    ),
    direction: dir,
    speed: weapon.projectileSpeed,
    lifetime: weapon.lifetime,
    age: 0,
    type: weapon.type,
  });
}

// Single instanced mesh for all projectiles — zero overhead
export function ProjectileRenderer() {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useRef(new THREE.Object3D()).current;
  const color = useRef(new THREE.Color()).current;

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);

    // Update positions & remove dead
    for (let i = pool.length - 1; i >= 0; i--) {
      const p = pool[i];
      p.age += dt;

      if (p.age >= p.lifetime) {
        pool.splice(i, 1);
        continue;
      }

      p.position.x += p.direction.x * p.speed * dt;
      p.position.y += p.direction.y * p.speed * dt;
      p.position.z += p.direction.z * p.speed * dt;

      if (p.type === "bomb") p.direction.y -= 9.8 * dt * 0.05;
      if (p.type === "missile") p.direction.y -= 9.8 * dt * 0.01;
    }

    // Update instanced mesh
    if (!meshRef.current) return;
    meshRef.current.count = pool.length;

    for (let i = 0; i < pool.length; i++) {
      const p = pool[i];
      dummy.position.copy(p.position);
      const s = p.type === "missile" ? 0.15 : p.type === "bomb" ? 0.12 : 0.06;
      dummy.scale.setScalar(s);
      dummy.updateMatrix();
      meshRef.current.setMatrixAt(i, dummy.matrix);

      // Color: bullet=yellow, missile=red, bomb=dark
      if (p.type === "bullet") color.setHex(0xffdd44);
      else if (p.type === "missile") color.setHex(0xff4422);
      else color.setHex(0x444444);
      meshRef.current.setColorAt(i, color);
    }

    meshRef.current.instanceMatrix.needsUpdate = true;
    if (meshRef.current.instanceColor) meshRef.current.instanceColor.needsUpdate = true;
  });

  return (
    <instancedMesh
      ref={(el) => {
        meshRef.current = el;
        if (el) el.count = 0;
      }}
      args={[undefined, undefined, MAX_PROJECTILES]}
      frustumCulled={false}
    >
      <sphereGeometry args={[1, 6, 6]} />
      <meshBasicMaterial toneMapped={false} />
    </instancedMesh>
  );
}
