import { useRef, useMemo, useState } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";
import { ENEMY_CONFIGS } from "../../data/enemies";
import type { EnemyConfig } from "../../data/enemies";
import { playerPos, playerFlying, damagePlayer, playerAlive } from "../../data/playerState";
import { getPlayerProjectiles } from "./Projectiles";
import { spawnExplosion } from "./Explosions";

const ENEMY_MAX_HEALTH = 100;
const HIT_RANGE = 1.5;            // projectile hit detection radius
const BULLET_HIT_PLAYER_RANGE = 1; // enemy bullet → player hit range
const DAMAGE_PER_BULLET = 8;
const DAMAGE_PER_MISSILE = 25;
const DAMAGE_PER_BOMB = 50;
const ENEMY_BULLET_DAMAGE = 10;

interface EnemyState {
  position: THREE.Vector3;
  velocity: THREE.Vector3;
  patrolAngle: number;
  mode: "patrol" | "chase" | "attack";
  shootTimer: number;
  health: number;
  alive: boolean;
}

interface EnemyBullet {
  position: THREE.Vector3;
  direction: THREE.Vector3;
  speed: number;
  age: number;
  lifetime: number;
}

const MAX_BULLETS = 50;
let enemyBullets: EnemyBullet[] = [];

// ============================
// SINGLE UFO
// ============================
function UFOEnemy({ config }: { config: EnemyConfig }) {
  const ref = useRef<THREE.Group>(null);
  const lightRef = useRef<THREE.PointLight>(null);
  const { scene } = useGLTF(config.model);
  const [dead, setDead] = useState(false);

  const clonedScene = useMemo(() => {
    const clone = SkeletonUtils.clone(scene);
    clone.traverse((child) => {
      if (child instanceof THREE.Mesh) child.castShadow = true;
    });
    return clone;
  }, [scene]);

  const state = useRef<EnemyState>({
    position: new THREE.Vector3(...config.patrolCenter),
    velocity: new THREE.Vector3(),
    patrolAngle: config.initialAngle,
    mode: "patrol",
    shootTimer: config.shootCooldown,
    health: ENEMY_MAX_HEALTH,
    alive: true,
  });

  const _target = useRef(new THREE.Vector3());
  const _dir = useRef(new THREE.Vector3());

  useFrame((_, delta) => {
    if (!ref.current || !state.current.alive) return;
    const dt = Math.min(delta, 0.05);
    const s = state.current;
    const pos = s.position;

    // --- Check player projectiles hitting this UFO ---
    const projectiles = getPlayerProjectiles();
    for (let i = projectiles.length - 1; i >= 0; i--) {
      const p = projectiles[i];
      const dist = pos.distanceTo(p.position);
      if (dist < HIT_RANGE) {
        // Damage based on projectile type
        const dmg = p.type === "bomb" ? DAMAGE_PER_BOMB
          : p.type === "missile" ? DAMAGE_PER_MISSILE
          : DAMAGE_PER_BULLET;
        s.health -= dmg;

        // Remove the projectile
        p.age = p.lifetime; // mark for removal

        // Small hit spark
        spawnExplosion(p.position.x, p.position.y, p.position.z, 0.3);

        if (s.health <= 0) {
          s.alive = false;
          spawnExplosion(pos.x, pos.y, pos.z, 2);
          setDead(true);
          return;
        }
      }
    }

    const distToPlayer = pos.distanceTo(playerPos);

    // Determine mode
    if (!playerFlying || !playerAlive) {
      s.mode = "patrol";
    } else if (distToPlayer < config.attackRange) {
      s.mode = "attack";
    } else if (distToPlayer < config.detectRange) {
      s.mode = "chase";
    } else {
      s.mode = "patrol";
    }

    // ---- PATROL ----
    if (s.mode === "patrol") {
      s.patrolAngle += dt * 0.5;
      _target.current.set(
        config.patrolCenter[0] + Math.sin(s.patrolAngle) * config.patrolRadius,
        config.patrolCenter[1] + Math.sin(s.patrolAngle * 0.7) * 3,
        config.patrolCenter[2] + Math.cos(s.patrolAngle) * config.patrolRadius,
      );
      _dir.current.subVectors(_target.current, pos).normalize();
      pos.addScaledVector(_dir.current, config.speed * dt);
    }

    // ---- CHASE ----
    if (s.mode === "chase") {
      _dir.current.subVectors(playerPos, pos).normalize();
      pos.addScaledVector(_dir.current, config.chaseSpeed * dt);
    }

    // ---- ATTACK ----
    if (s.mode === "attack") {
      _dir.current.subVectors(playerPos, pos).normalize();
      const orbitOffset = new THREE.Vector3(-_dir.current.z, 0, _dir.current.x).multiplyScalar(8);
      _target.current.copy(playerPos).add(orbitOffset);
      _target.current.y = playerPos.y + 3;

      const toTarget = _target.current.clone().sub(pos).normalize();
      pos.addScaledVector(toTarget, config.chaseSpeed * 0.8 * dt);

      s.shootTimer -= dt;
      if (s.shootTimer <= 0 && playerAlive) {
        s.shootTimer = config.shootCooldown;
        const bulletDir = playerPos.clone().sub(pos).normalize();
        if (enemyBullets.length >= MAX_BULLETS) enemyBullets.shift();
        enemyBullets.push({
          position: pos.clone(),
          direction: bulletDir,
          speed: config.projectileSpeed,
          age: 0,
          lifetime: 3,
        });
      }
    }

    // Update mesh
    ref.current.position.copy(pos);
    if (s.mode !== "patrol") {
      ref.current.rotation.y = Math.atan2(_dir.current.x, _dir.current.z);
    } else {
      ref.current.rotation.y += dt * 2;
    }
    ref.current.position.y += Math.sin(Date.now() * 0.003) * 0.02;

    // Glow color
    if (lightRef.current) {
      const hpRatio = s.health / ENEMY_MAX_HEALTH;
      if (hpRatio < 0.3) {
        // Low health — flicker red
        lightRef.current.color.setHex(0xff0000);
        lightRef.current.intensity = 3 + Math.sin(Date.now() * 0.02) * 2;
      } else {
        const c = s.mode === "attack" ? 0xff2222 : s.mode === "chase" ? 0xffaa00 : 0x44ff44;
        lightRef.current.color.setHex(c);
        lightRef.current.intensity = 3;
      }
    }
  });

  if (dead) return null;

  return (
    <group ref={ref} position={config.patrolCenter}>
      <primitive object={clonedScene} scale={config.scale} />
      <pointLight ref={lightRef} color="#44ff44" intensity={3} distance={8} decay={2} position={[0, -0.3, 0]} />
    </group>
  );
}

// ============================
// ENEMY BULLET RENDERER
// ============================
function EnemyBulletRenderer() {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useRef(new THREE.Object3D()).current;

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);

    for (let i = enemyBullets.length - 1; i >= 0; i--) {
      const b = enemyBullets[i];
      b.age += dt;
      if (b.age >= b.lifetime) {
        enemyBullets.splice(i, 1);
        continue;
      }
      b.position.addScaledVector(b.direction, b.speed * dt);

      // Hit player?
      if (playerAlive && playerFlying && b.position.distanceTo(playerPos) < BULLET_HIT_PLAYER_RANGE) {
        damagePlayer(ENEMY_BULLET_DAMAGE);
        spawnExplosion(b.position.x, b.position.y, b.position.z, 0.2);
        enemyBullets.splice(i, 1);
      }
    }

    if (!meshRef.current) return;
    meshRef.current.count = enemyBullets.length;

    for (let i = 0; i < enemyBullets.length; i++) {
      dummy.position.copy(enemyBullets[i].position);
      dummy.scale.setScalar(0.08);
      dummy.updateMatrix();
      meshRef.current.setMatrixAt(i, dummy.matrix);
    }
    meshRef.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh
      ref={(el) => { meshRef.current = el; if (el) el.count = 0; }}
      args={[undefined, undefined, MAX_BULLETS]}
      frustumCulled={false}
    >
      <sphereGeometry args={[1, 6, 6]} />
      <meshBasicMaterial color="#ff4466" toneMapped={false} />
    </instancedMesh>
  );
}

// ============================
// MAIN
// ============================
export function EnemySystem() {
  return (
    <>
      {ENEMY_CONFIGS.map((config, i) => (
        <UFOEnemy key={i} config={config} />
      ))}
      <EnemyBulletRenderer />
    </>
  );
}

// Preload all enemy models
ENEMY_CONFIGS.forEach((c) => useGLTF.preload(c.model));
