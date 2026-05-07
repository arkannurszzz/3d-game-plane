import { useRef, useEffect } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import { useControls, folder } from "leva";
import * as THREE from "three";
import { Trail, OrbitControls } from "@react-three/drei";
import { GenericPlane } from "./GenericPlane";
import { useKeyboardControls } from "../../hooks/useKeyboardControls";
import { spawnProjectile, ProjectileRenderer } from "../world/Projectiles";
import { setPlayerPosition, setPlayerFlying, playerAlive } from "../../data/playerState";
import { spawnExplosion } from "../world/Explosions";
import type { PlaneData } from "../../data/planes";

const lerp = THREE.MathUtils.lerp;
const clamp = THREE.MathUtils.clamp;

const _cameraTarget = new THREE.Vector3();
const _cameraIdeal = new THREE.Vector3();

// Reusable raycaster for terrain collision
const _raycaster = new THREE.Raycaster();
const _downDir = new THREE.Vector3(0, -1, 0);
const _rayOrigin = new THREE.Vector3();


// Runway config
const RUNWAY_Y = -14.5;
const RUNWAY_START_Z = -0;
const TAKEOFF_SPEED = 6;
const GROUND_ACCEL = 3;
const GROUND_FRICTION = 1.5;
const GROUND_MAX_SPEED = 8;
const LIFTOFF_PITCH = -0.15;
const LIFTOFF_CLIMB_SPEED = 3;

// Terrain collision
const MIN_CLEARANCE = 1.5; // minimum height above terrain
const COLLISION_PUSH = 8; // how fast plane gets pushed up when too low

export type Phase = "intro" | "ready" | "taxiing" | "flying";

interface PlaneControllerProps {
  phase: Phase;
  onPhaseChange: (phase: Phase) => void;
  selectedPlane: PlaneData;
}

/**
 * Raycast downward from a position to find terrain height.
 * Returns the Y of the terrain surface, or null if nothing hit.
 */
function getTerrainHeight(
  scene: THREE.Scene,
  x: number,
  y: number,
  z: number,
): number | null {
  _rayOrigin.set(x, y + 50, z); // start ray well above
  _raycaster.set(_rayOrigin, _downDir);
  _raycaster.far = 200;

  // Collect terrain meshes (skip the plane group itself)
  const meshes: THREE.Mesh[] = [];
  scene.traverse((child) => {
    if (
      child instanceof THREE.Mesh &&
      child.name !== "TreeTemplate" &&
      !child.name.startsWith("Trail") &&
      child.parent?.type !== "Group" // skip plane model meshes
    ) {
      // Only raycast against terrain-like objects
      if (
        child.name === "Terrain" ||
        child.name === "Runway" ||
        child.name === "Water" ||
        child.name.startsWith("Hangar") ||
        child.name.startsWith("Cloud") ||
        child.name.startsWith("Tree") ||
        child.name === "" // unnamed meshes from GLB
      ) {
        meshes.push(child);
      }
    }
  });

  const hits = _raycaster.intersectObjects(meshes, false);
  if (hits.length > 0) {
    return hits[0].point.y;
  }
  return null;
}

export function PlaneController({
  phase,
  onPhaseChange,
  selectedPlane,
}: PlaneControllerProps) {
  const groupRef = useRef<THREE.Group>(null);
  const keys = useKeyboardControls();
  const { camera, scene } = useThree();
  const introTime = useRef(0);
  const introDuration = 4;
  const readyBlink = useRef(0);

  // Flight state
  const pitch = useRef(0);
  const yaw = useRef(0);
  const roll = useRef(0);
  const throttle = useRef(0);

  // Weapon cooldowns (one per weapon slot)
  const weaponCooldowns = useRef<number[]>([]);

  // Taxiing state
  const groundSpeed = useRef(0);
  const liftoffProgress = useRef(0);

  // Trail refs
  const trailRefs = useRef<(THREE.Mesh | null)[]>([]);

  // Terrain height cache (updated every few frames for perf)
  const terrainHeight = useRef<number>(-20);
  const frameCount = useRef(0);

  // Listen for Space to start taxiing
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.code === "Space" && phase === "ready") {
        e.preventDefault();
        onPhaseChange("taxiing");
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [phase, onPhaseChange]);

  // Flight stats from selected plane
  const speed = selectedPlane.speed;
  const turnSpeed = selectedPlane.turnSpeed;
  const maxPitch = selectedPlane.maxPitch;

  const {
    parked,
    scale,
    pitchSpeed,
    propellerSpeed,
    trailWidth,
    trailLength,
  } = useControls("Plane", {
    parked: { value: false, label: "Park (P to toggle)" },
    scale: { value: 1, min: 0.1, max: 2, step: 0.05 },
    pitchSpeed: { value: 1, min: 0.3, max: 3, step: 0.1 },
    propellerSpeed: { value: 15, min: 1, max: 50, step: 1 },
    trailWidth: { value: 1, min: 0.1, max: 3, step: 0.05, label: "Trail Width" },
    trailLength: { value: 10, min: 1, max: 30, step: 1, label: "Trail Length" },
  });

  const cam = useControls("Camera", {
    followDistance: {
      value: selectedPlane.camDistance,
      min: 2,
      max: 20,
      step: 0.5,
      label: "Distance",
    },
    followHeight: {
      value: selectedPlane.camHeight,
      min: 0.5,
      max: 10,
      step: 0.25,
      label: "Height",
    },
    smoothness: {
      value: 0.05,
      min: 0.01,
      max: 0.2,
      step: 0.005,
      label: "Smoothness",
    },
    lookAhead: { value: 2, min: 0, max: 5, step: 0.25, label: "Look Ahead" },
  });

  const debug = useControls("Debug Position", {
    showAxes: { value: false, label: "Show Axes" },
    position: folder({
      posX: { value: 0, min: -50, max: 50, step: 0.1, label: "X" },
      posY: { value: 20, min: -50, max: 100, step: 0.1, label: "Y" },
      posZ: { value: 0, min: -50, max: 50, step: 0.1, label: "Z" },
    }),
  });

  useFrame((_, delta) => {
    if (!groupRef.current) return;
    const dt = Math.min(delta, 0.05);
    frameCount.current++;

    // ========================
    // PHASE: INTRO
    // ========================
    if (phase === "intro") {
      introTime.current += dt;
      const progress = Math.min(introTime.current / introDuration, 1);

      groupRef.current.position.set(0, RUNWAY_Y, RUNWAY_START_Z);

      const easedP = progress * progress * (3 - 2 * progress);
      const startPos = { x: 5, y: RUNWAY_Y + 4, z: RUNWAY_START_Z + 2 };
      const endPos = { x: 0, y: RUNWAY_Y + 1.5, z: RUNWAY_START_Z - 4 };

      camera.position.set(
        lerp(startPos.x, endPos.x, easedP),
        lerp(startPos.y, endPos.y, easedP),
        lerp(startPos.z, endPos.z, easedP),
      );
      camera.lookAt(0, RUNWAY_Y + 0.3, RUNWAY_START_Z + 5);

      if (progress >= 1) {
        onPhaseChange("ready");
      }
      return;
    }

    // ========================
    // PHASE: READY
    // ========================
    if (phase === "ready") {
      readyBlink.current += dt;
      groupRef.current.position.set(0, RUNWAY_Y, RUNWAY_START_Z);

      const sway = Math.sin(readyBlink.current * 0.5) * 1.5;
      camera.position.set(sway, RUNWAY_Y + 1.5, RUNWAY_START_Z - 4);
      camera.lookAt(0, RUNWAY_Y + 0.3, RUNWAY_START_Z + 10);
      return;
    }

    // ========================
    // PHASE: TAXIING
    // ========================
    if (phase === "taxiing") {
      const k = keys.current;
      const pos = groupRef.current.position;

      if (k.forward) {
        groundSpeed.current = Math.min(
          groundSpeed.current + GROUND_ACCEL * dt,
          GROUND_MAX_SPEED,
        );
      } else if (k.backward) {
        groundSpeed.current = Math.max(
          groundSpeed.current - GROUND_ACCEL * 2 * dt,
          0,
        );
      } else {
        groundSpeed.current = Math.max(
          groundSpeed.current - GROUND_FRICTION * dt,
          0,
        );
      }

      const turnInput = (k.left ? 1 : 0) + (k.right ? -1 : 0);
      const steerAmount =
        turnInput * 0.8 * dt * (groundSpeed.current > 0.5 ? 1 : 0);
      yaw.current += steerAmount;

      const targetRoll = steerAmount * 3;
      roll.current = lerp(roll.current, targetRoll, 0.1);

      pos.x += Math.sin(yaw.current) * groundSpeed.current * dt;
      pos.z += Math.cos(yaw.current) * groundSpeed.current * dt;

      if (groundSpeed.current >= TAKEOFF_SPEED) {
        liftoffProgress.current += dt * 0.8;
        const lp = Math.min(liftoffProgress.current, 1);

        pitch.current = lerp(0, LIFTOFF_PITCH, lp);
        pos.y = RUNWAY_Y + lp * lp * LIFTOFF_CLIMB_SPEED;

        if (lp >= 1) {
          throttle.current = groundSpeed.current;
          onPhaseChange("flying");
        }
      } else {
        liftoffProgress.current = 0;
        pitch.current = lerp(pitch.current, 0, 0.1);
        pos.y = RUNWAY_Y;
      }

      groupRef.current.rotation.set(
        pitch.current,
        yaw.current,
        roll.current,
        "YXZ",
      );

      const camDist = 4 + groundSpeed.current * 0.2;
      const camHeight = 1.2 + groundSpeed.current * 0.08;
      _cameraIdeal.set(
        pos.x - Math.sin(yaw.current) * camDist,
        pos.y + camHeight,
        pos.z - Math.cos(yaw.current) * camDist,
      );
      camera.position.lerp(_cameraIdeal, 0.06);

      _cameraTarget.set(
        pos.x + Math.sin(yaw.current) * 3,
        pos.y + 0.3,
        pos.z + Math.cos(yaw.current) * 3,
      );
      camera.lookAt(_cameraTarget);
      return;
    }

    // ========================
    // PHASE: FLYING
    // ========================

    if (parked) {
      pitch.current = 0;
      roll.current = 0;
      throttle.current = 0;
      return;
    }

    // Player dead — spawn explosion once then stop
    if (!playerAlive) {
      const pos = groupRef.current.position;
      if (groupRef.current.visible) {
        spawnExplosion(pos.x, pos.y, pos.z, 3);
        groupRef.current.visible = false;
      }
      return;
    }

    const k = keys.current;
    const pos = groupRef.current.position;
    const boost = k.boost ? 2.5 : 1;

    // --- Throttle ---
    const targetThrottle = k.forward
      ? speed * boost
      : k.backward
        ? speed * 0.3
        : speed * 0.6;
    throttle.current = lerp(throttle.current, targetThrottle, 0.05);

    // --- Pitch ---
    const pitchInput = (k.down ? 1 : 0) - (k.up ? 1 : 0);
    const targetPitch = pitchInput * maxPitch;
    pitch.current = lerp(pitch.current, targetPitch, pitchSpeed * dt * 2);
    pitch.current = clamp(pitch.current, -maxPitch, maxPitch);

    // --- Yaw ---
    const turnInput = (k.left ? 1 : 0) + (k.right ? -1 : 0);
    yaw.current += turnInput * turnSpeed * dt;

    // --- Roll ---
    const targetRoll = turnInput * 0.6;
    roll.current = lerp(roll.current, targetRoll, 0.08);

    // --- Movement ---
    const moveSpeed = throttle.current * dt;
    pos.x += Math.sin(yaw.current) * Math.cos(pitch.current) * moveSpeed;
    pos.y -= Math.sin(pitch.current) * moveSpeed;
    pos.z += Math.cos(yaw.current) * Math.cos(pitch.current) * moveSpeed;

    // --- Terrain collision (every 3 frames for performance) ---
    if (frameCount.current % 3 === 0) {
      const th = getTerrainHeight(scene, pos.x, pos.y, pos.z);
      if (th !== null) {
        terrainHeight.current = th;
      }
    }

    const minY = terrainHeight.current + MIN_CLEARANCE;
    if (pos.y < minY) {
      // Push plane up smoothly — don't let it clip through terrain
      pos.y = lerp(pos.y, minY, COLLISION_PUSH * dt);
      // Force slight nose-up to help recover
      if (pitch.current > -0.1) {
        pitch.current = lerp(pitch.current, -0.15, 0.1);
      }
    }

    // Share player state with enemy system
    setPlayerPosition(pos.x, pos.y, pos.z);
    setPlayerFlying(phase === "flying");

    // --- Rotation ---
    groupRef.current.rotation.set(
      pitch.current,
      yaw.current,
      roll.current,
      "YXZ",
    );

    // --- Chase camera ---
    _cameraIdeal.set(
      pos.x - Math.sin(yaw.current) * cam.followDistance,
      pos.y + cam.followHeight,
      pos.z - Math.cos(yaw.current) * cam.followDistance,
    );
    camera.position.lerp(_cameraIdeal, cam.smoothness);

    // Camera terrain collision — keep camera above terrain too
    if (frameCount.current % 3 === 1) {
      const camTH = getTerrainHeight(
        scene,
        camera.position.x,
        camera.position.y,
        camera.position.z,
      );
      if (camTH !== null && camera.position.y < camTH + 1) {
        camera.position.set(
          camera.position.x,
          camTH + 1,
          camera.position.z,
        );
      }
    }

    _cameraTarget.set(
      pos.x + Math.sin(yaw.current) * cam.lookAhead,
      pos.y + 0.3,
      pos.z + Math.cos(yaw.current) * cam.lookAhead,
    );
    camera.lookAt(_cameraTarget);

    // --- Weapons ---
    // Init cooldowns array if weapon count changed
    if (weaponCooldowns.current.length !== selectedPlane.weapons.length) {
      weaponCooldowns.current = selectedPlane.weapons.map(() => 0);
    }
    // Always tick down cooldowns
    for (let i = 0; i < weaponCooldowns.current.length; i++) {
      weaponCooldowns.current[i] = Math.max(0, weaponCooldowns.current[i] - dt);
    }
    // Fire per weapon type: F=bullet, R=missile, G=bomb
    if (phase === "flying" && !parked) {
      const rotation = groupRef.current.rotation;
      for (let i = 0; i < selectedPlane.weapons.length; i++) {
        const w = selectedPlane.weapons[i];
        const shouldFire =
          (w.type === "bullet" && k.fireBullet) ||
          (w.type === "missile" && k.fireMissile) ||
          (w.type === "bomb" && k.fireBomb);
        if (shouldFire && weaponCooldowns.current[i] <= 0) {
          spawnProjectile(w, pos, rotation);
          weaponCooldowns.current[i] = w.cooldown;
        }
      }
    }
  });

  // Propeller speed based on phase
  const propSpeed =
    phase === "taxiing"
      ? propellerSpeed * 0.7
      : phase === "flying"
        ? propellerSpeed
        : propellerSpeed * 0.3;

  return (
    <>
    <group ref={groupRef} position={[0, RUNWAY_Y, RUNWAY_START_Z]}>
      {debug.showAxes && <axesHelper args={[3]} />}
      <GenericPlane
        plane={selectedPlane}
        scale={scale * selectedPlane.defaultScale}
        propellerSpeed={propSpeed}
      />

      {parked && phase === "flying" && (
        <OrbitControls
          enablePan
          enableZoom
          enableRotate
          minDistance={1}
          maxDistance={20}
        />
      )}

      {phase === "flying" &&
        selectedPlane.trails.map((tp, i) => (
          <Trail
            key={i}
            width={tp.width * trailWidth}
            length={trailLength}
            color={tp.color}
            attenuation={(w) => w * w}
          >
            <mesh
              ref={(el) => {
                trailRefs.current[i] = el;
              }}
              position={tp.pos as [number, number, number]}
            >
              <sphereGeometry args={[0.01]} />
              <meshBasicMaterial />
            </mesh>
          </Trail>
        ))}
    </group>
    <ProjectileRenderer />
    </>
  );
}
