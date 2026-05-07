import * as THREE from "three";
import { useRef, useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";
import type { PlaneData } from "../../data/planes";

interface GenericPlaneProps {
  plane: PlaneData;
  scale?: number;
  propellerSpeed?: number;
}

/**
 * Generic plane model loader. Loads any GLB and auto-finds the propeller to animate.
 * Uses SkeletonUtils.clone to properly handle skinned meshes.
 */
export function GenericPlane({
  plane,
  scale = 1,
  propellerSpeed = 15,
}: GenericPlaneProps) {
  const { scene } = useGLTF(plane.modelPath);
  const propRef = useRef<THREE.Object3D | null>(null);

  // Clone scene with SkeletonUtils (handles skinned meshes properly)
  const clonedScene = useMemo(() => {
    const clone = SkeletonUtils.clone(scene);
    clone.traverse((child) => {
      if (child instanceof THREE.Mesh || child instanceof THREE.SkinnedMesh) {
        if (child.material instanceof THREE.MeshStandardMaterial) {
          child.material = child.material.clone();
          child.material.flatShading = true;
          child.material.needsUpdate = true;
        }
        child.castShadow = true;
      }
    });
    return clone;
  }, [scene]);

  // Find propeller node — use explicit name if set, otherwise auto-detect
  useMemo(() => {
    propRef.current = null;
    clonedScene.traverse((child) => {
      // Exact match first
      if (plane.propellerNode && child.name === plane.propellerNode) {
        propRef.current = child;
        return;
      }
      // Auto-detect by common naming
      if (!plane.propellerNode) {
        const name = child.name.toLowerCase();
        if (
          name.includes("propeller") ||
          name.includes("prop") ||
          name.includes("blade")
        ) {
          if (child.parent && child.parent.name.toLowerCase().includes("prop")) {
            propRef.current = child.parent;
          } else if (!propRef.current) {
            propRef.current = child;
          }
        }
      }
    });
  }, [clonedScene, plane.propellerNode]);

  // Animate propeller
  useFrame((_, delta) => {
    if (propRef.current) {
      const axis = plane.propellerAxis;
      if (axis === "z") propRef.current.rotation.z += delta * propellerSpeed;
      else if (axis === "y")
        propRef.current.rotation.y += delta * propellerSpeed;
      else propRef.current.rotation.x += delta * propellerSpeed;
    }
  });

  return (
    <group rotation={[0, plane.rotationY, 0]}>
      <primitive object={clonedScene} scale={scale} />
    </group>
  );
}
