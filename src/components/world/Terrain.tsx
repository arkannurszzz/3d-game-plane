import { useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";

// Simple noise function (value noise)
function hash(x: number, z: number) {
  let h = x * 374761393 + z * 668265263;
  h = (h ^ (h >> 13)) * 1274126177;
  return (h ^ (h >> 16)) / 2147483648;
}

function smoothNoise(x: number, z: number) {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const sx = fx * fx * (3 - 2 * fx);
  const sz = fz * fz * (3 - 2 * fz);

  const a = hash(ix, iz);
  const b = hash(ix + 1, iz);
  const c = hash(ix, iz + 1);
  const d = hash(ix + 1, iz + 1);

  return a + (b - a) * sx + (c - a) * sz + (a - b - c + d) * sx * sz;
}

function fbm(x: number, z: number, octaves: number) {
  let value = 0;
  let amplitude = 1;
  let frequency = 1;
  let maxValue = 0;

  for (let i = 0; i < octaves; i++) {
    value += smoothNoise(x * frequency, z * frequency) * amplitude;
    maxValue += amplitude;
    amplitude *= 0.45;
    frequency *= 2.2;
  }

  return value / maxValue;
}

function getHeight(x: number, z: number) {
  // Base terrain - rolling hills
  let h = fbm(x * 0.008, z * 0.008, 6) * 30;

  // Mountains in the distance
  const mountainNoise = fbm(x * 0.003 + 100, z * 0.003 + 100, 4);
  h += Math.pow(Math.max(mountainNoise - 0.3, 0), 2) * 200;

  // Valleys / rivers
  const valleyNoise = fbm(x * 0.005 + 50, z * 0.005 + 50, 3);
  if (valleyNoise < 0.35) {
    h -= (0.35 - valleyNoise) * 40;
  }

  return h - 15; // offset down so plane starts above terrain
}

// Color based on height
function getTerrainColor(height: number, normal: THREE.Vector3): THREE.Color {
  const h = height + 15; // undo offset

  // Water
  if (h < -2) return new THREE.Color(0x2a6496);
  // Beach/sand
  if (h < 0) return new THREE.Color(0xc2b280);
  // Grass - varies
  if (h < 8) {
    const t = h / 8;
    return new THREE.Color().lerpColors(
      new THREE.Color(0x4a7c3f),
      new THREE.Color(0x5a8f4a),
      t,
    );
  }
  // Forest
  if (h < 15) return new THREE.Color(0x3a6b35);
  // Rocky
  if (h < 25) {
    // Steeper = more rocky
    const steepness = 1 - normal.y;
    return new THREE.Color().lerpColors(
      new THREE.Color(0x5a7b4a),
      new THREE.Color(0x8b8b7a),
      steepness * 3,
    );
  }
  // Mountain top
  if (h < 40) return new THREE.Color(0x7a7a6a);
  // Snow
  return new THREE.Color(0xe8e8e0);
}

interface TerrainChunkProps {
  cx: number;
  cz: number;
  size: number;
  resolution: number;
}

function TerrainChunk({ cx, cz, size, resolution }: TerrainChunkProps) {
  const geometry = useMemo(() => {
    const geo = new THREE.BufferGeometry();
    const vertices: number[] = [];
    const colors: number[] = [];
    const indices: number[] = [];
    const normals: number[] = [];

    const step = size / resolution;
    const halfSize = size / 2;
    const originX = cx - halfSize;
    const originZ = cz - halfSize;

    // Generate vertices
    for (let iz = 0; iz <= resolution; iz++) {
      for (let ix = 0; ix <= resolution; ix++) {
        const x = originX + ix * step;
        const z = originZ + iz * step;
        const y = getHeight(x, z);

        vertices.push(x, y, z);
        normals.push(0, 1, 0); // placeholder
      }
    }

    // Generate indices
    for (let iz = 0; iz < resolution; iz++) {
      for (let ix = 0; ix < resolution; ix++) {
        const a = iz * (resolution + 1) + ix;
        const b = a + 1;
        const c = a + (resolution + 1);
        const d = c + 1;

        indices.push(a, c, b);
        indices.push(b, c, d);
      }
    }

    geo.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();

    // Compute face colors (flat shading style via vertex colors)
    const posArr = geo.getAttribute("position");
    const normArr = geo.getAttribute("normal");
    const tempNormal = new THREE.Vector3();

    for (let i = 0; i < posArr.count; i++) {
      const y = posArr.getY(i);
      tempNormal.set(normArr.getX(i), normArr.getY(i), normArr.getZ(i));
      const col = getTerrainColor(y, tempNormal);
      colors.push(col.r, col.g, col.b);
    }

    geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
    return geo;
  }, [cx, cz, size, resolution]);

  return (
    <mesh geometry={geometry} receiveShadow>
      <meshStandardMaterial
        vertexColors
        flatShading
        roughness={0.9}
        metalness={0}
      />
    </mesh>
  );
}

// Water plane
function Water() {
  const ref = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    if (ref.current) {
      ref.current.position.y = -17 + Math.sin(state.clock.elapsedTime * 0.3) * 0.2;
    }
  });

  return (
    <mesh ref={ref} rotation={[-Math.PI / 2, 0, 0]} position={[0, -17, 0]} receiveShadow>
      <planeGeometry args={[2000, 2000]} />
      <meshStandardMaterial
        color="#1a5276"
        transparent
        opacity={0.8}
        roughness={0.2}
        metalness={0.3}
      />
    </mesh>
  );
}

// Clouds
function Cloud({ position, scale: s }: { position: [number, number, number]; scale: number }) {
  const ref = useRef<THREE.Group>(null);
  const speed = useMemo(() => 0.5 + Math.random() * 1.5, []);
  const drift = useMemo(() => (Math.random() - 0.5) * 0.3, []);

  useFrame((_, delta) => {
    if (ref.current) {
      ref.current.position.x += speed * delta;
      ref.current.position.z += drift * delta;
      if (ref.current.position.x > 500) ref.current.position.x = -500;
    }
  });

  return (
    <group ref={ref} position={position}>
      {[
        [0, 0, 0],
        [s * 1.2, s * 0.2, s * 0.3],
        [-s * 0.8, s * 0.1, -s * 0.2],
        [s * 0.5, -s * 0.1, s * 0.6],
        [-s * 0.4, s * 0.3, s * 0.4],
      ].map((offset, i) => (
        <mesh key={i} position={offset as [number, number, number]} castShadow>
          <sphereGeometry args={[s * (0.6 + Math.random() * 0.6), 6, 4]} />
          <meshStandardMaterial
            color="#e8e8e8"
            flatShading
            transparent
            opacity={0.85}
            roughness={1}
          />
        </mesh>
      ))}
    </group>
  );
}

function Clouds() {
  const clouds = useMemo(() => {
    const result: { pos: [number, number, number]; scale: number }[] = [];
    for (let i = 0; i < 40; i++) {
      result.push({
        pos: [
          (Math.random() - 0.5) * 800,
          25 + Math.random() * 30,
          (Math.random() - 0.5) * 800,
        ],
        scale: 2 + Math.random() * 5,
      });
    }
    return result;
  }, []);

  return (
    <>
      {clouds.map((c, i) => (
        <Cloud key={i} position={c.pos} scale={c.scale} />
      ))}
    </>
  );
}

// Low-poly trees scattered on terrain
function Trees() {
  const trees = useMemo(() => {
    const result: { pos: [number, number, number]; s: number; hue: number }[] = [];
    for (let i = 0; i < 300; i++) {
      const x = (Math.random() - 0.5) * 400;
      const z = (Math.random() - 0.5) * 400;
      const y = getHeight(x, z);

      // Only place trees on grass/forest areas
      if (y > -14 && y < 2) {
        result.push({
          pos: [x, y, z],
          s: 0.5 + Math.random() * 1.5,
          hue: 0.25 + Math.random() * 0.1,
        });
      }
    }
    return result;
  }, []);

  return (
    <>
      {trees.map((t, i) => (
        <group key={i} position={t.pos}>
          {/* Trunk */}
          <mesh position={[0, t.s * 0.5, 0]}>
            <cylinderGeometry args={[t.s * 0.08, t.s * 0.12, t.s, 5]} />
            <meshStandardMaterial color="#5c3a1e" flatShading />
          </mesh>
          {/* Foliage */}
          <mesh position={[0, t.s * 1.2, 0]}>
            <coneGeometry args={[t.s * 0.5, t.s * 1.5, 6]} />
            <meshStandardMaterial
              color={new THREE.Color().setHSL(t.hue, 0.6, 0.3)}
              flatShading
            />
          </mesh>
          <mesh position={[0, t.s * 1.8, 0]}>
            <coneGeometry args={[t.s * 0.35, t.s * 1, 6]} />
            <meshStandardMaterial
              color={new THREE.Color().setHSL(t.hue, 0.55, 0.35)}
              flatShading
            />
          </mesh>
        </group>
      ))}
    </>
  );
}

export function Terrain() {
  // Generate terrain chunks around origin
  const chunks = useMemo(() => {
    const result: { cx: number; cz: number }[] = [];
    const chunkSize = 200;
    const range = 2; // chunks in each direction

    for (let x = -range; x <= range; x++) {
      for (let z = -range; z <= range; z++) {
        result.push({
          cx: x * chunkSize,
          cz: z * chunkSize,
        });
      }
    }
    return result;
  }, []);

  return (
    <group>
      {chunks.map((c, i) => (
        <TerrainChunk
          key={i}
          cx={c.cx}
          cz={c.cz}
          size={200}
          resolution={60}
        />
      ))}
      <Water />
      <Clouds />
      <Trees />
    </group>
  );
}
