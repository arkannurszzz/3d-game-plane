import { useRef, useMemo, useEffect } from "react";
import * as THREE from "three";
import { useGLTF } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";

const MODEL_PATH = "/models/terrain.glb";

export function TerrainBlender() {
  const { scene } = useGLTF(MODEL_PATH);
  const waterRef = useRef<THREE.Mesh>(null);

  // Apply flat shading and shadows + debug log positions
  useMemo(() => {
    scene.traverse((child) => {
      if (child instanceof THREE.Mesh) {
        child.receiveShadow = true;
        child.castShadow = child.name !== "Terrain" && child.name !== "Water";
        if (child.material instanceof THREE.MeshStandardMaterial) {
          child.material.flatShading = true;
          child.material.needsUpdate = true;
        }
        // DEBUG: log bounding box of key objects
        const box = new THREE.Box3().setFromObject(child);
        console.log(`[Terrain GLB] ${child.name}: Y range = ${box.min.y.toFixed(2)} to ${box.max.y.toFixed(2)}, Z range = ${box.min.z.toFixed(2)} to ${box.max.z.toFixed(2)}`);
      }
    });
  }, [scene]);

  // Find water mesh in an effect (not during render)
  useEffect(() => {
    scene.traverse((child) => {
      if (child instanceof THREE.Mesh && child.name === "Water") {
        waterRef.current = child;
      }
    });
  }, [scene]);

  // Animate water with gentle wave
  useFrame((state) => {
    if (waterRef.current) {
      waterRef.current.position.y =
        waterRef.current.position.y + Math.sin(state.clock.elapsedTime * 0.3) * 0.001;
    }
  });

  return <primitive object={scene} />;
}

useGLTF.preload(MODEL_PATH);
