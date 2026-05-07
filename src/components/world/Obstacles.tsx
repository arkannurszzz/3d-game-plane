import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { playerPos, playerFlying, playerAlive, damagePlayer } from "../../data/playerState";
import { spawnExplosion } from "./Explosions";

// ============================
// CONFIG
// ============================
const PILLAR_ROWS = 15;          // total rows of pillars
const ROW_SPACING = 40;          // distance between rows (Z axis)
const GAP_HEIGHT = 12;           // vertical gap to fly through
const PILLAR_WIDTH = 4;
const PILLAR_DEPTH = 4;
const PILLAR_MAX_HEIGHT = 50;
const START_Z = 80;              // first row starts here
const HIT_RANGE = 2.5;          // collision range

// Deterministic random per row
function seededRandom(seed: number) {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

interface PillarRow {
  z: number;
  gapCenter: number;   // Y position of gap center
  gapX: number;        // X offset
  passed: boolean;
}

function generateRows(): PillarRow[] {
  const rows: PillarRow[] = [];
  for (let i = 0; i < PILLAR_ROWS; i++) {
    const seed = i * 7 + 42;
    const gapY = -8 + seededRandom(seed) * 20;        // gap between -8 and 12
    const gapX = (seededRandom(seed + 1) - 0.5) * 30; // X offset -15 to 15
    rows.push({
      z: START_Z + i * ROW_SPACING,
      gapCenter: gapY,
      gapX,
      passed: false,
    });
  }
  return rows;
}

function PillarPair({ row }: { row: PillarRow }) {
  const halfGap = GAP_HEIGHT / 2;
  const topY = row.gapCenter + halfGap;
  const bottomY = row.gapCenter - halfGap;

  // Top pillar: from topY up to max
  const topHeight = PILLAR_MAX_HEIGHT - topY;
  const topCenterY = topY + topHeight / 2;

  // Bottom pillar: from bottomY down to -max
  const bottomHeight = bottomY + PILLAR_MAX_HEIGHT;
  const bottomCenterY = bottomY - bottomHeight / 2;

  return (
    <group position={[row.gapX, 0, row.z]}>
      {/* Top pillar */}
      <mesh position={[0, topCenterY, 0]} castShadow receiveShadow>
        <boxGeometry args={[PILLAR_WIDTH, topHeight, PILLAR_DEPTH]} />
        <meshStandardMaterial color="#556644" flatShading roughness={0.8} />
      </mesh>
      {/* Top cap */}
      <mesh position={[0, topY + 0.3, 0]}>
        <boxGeometry args={[PILLAR_WIDTH + 1, 0.6, PILLAR_DEPTH + 1]} />
        <meshStandardMaterial color="#77884a" flatShading roughness={0.7} />
      </mesh>

      {/* Bottom pillar */}
      <mesh position={[0, bottomCenterY, 0]} castShadow receiveShadow>
        <boxGeometry args={[PILLAR_WIDTH, bottomHeight, PILLAR_DEPTH]} />
        <meshStandardMaterial color="#556644" flatShading roughness={0.8} />
      </mesh>
      {/* Bottom cap */}
      <mesh position={[0, bottomY - 0.3, 0]}>
        <boxGeometry args={[PILLAR_WIDTH + 1, 0.6, PILLAR_DEPTH + 1]} />
        <meshStandardMaterial color="#77884a" flatShading roughness={0.7} />
      </mesh>

      {/* Vines / decoration strips */}
      {[-1.5, 1.5].map((xOff, i) => (
        <mesh key={i} position={[xOff, topY + 2, 0]}>
          <boxGeometry args={[0.3, 4, 0.3]} />
          <meshStandardMaterial color="#3a5a2a" flatShading />
        </mesh>
      ))}
    </group>
  );
}

// Score counter — exported so HUD can read it
export let pillarScore = 0;

export function Obstacles() {
  const rows = useMemo(() => generateRows(), []);
  const checkedFrame = useRef(0);

  useFrame(() => {
    if (!playerFlying || !playerAlive) return;
    checkedFrame.current++;

    // Only check collisions every 2 frames
    if (checkedFrame.current % 2 !== 0) return;

    const px = playerPos.x;
    const py = playerPos.y;
    const pz = playerPos.z;

    for (const row of rows) {
      const dz = Math.abs(pz - row.z);

      // Too far — skip
      if (dz > ROW_SPACING) continue;

      // Score: passed through
      if (!row.passed && pz > row.z + PILLAR_DEPTH) {
        row.passed = true;
        pillarScore++;
      }

      // Collision check — only when near the pillar Z
      if (dz < PILLAR_DEPTH / 2 + HIT_RANGE) {
        const dx = Math.abs(px - row.gapX);
        const halfGap = GAP_HEIGHT / 2;
        const inGapX = dx < PILLAR_WIDTH / 2 + HIT_RANGE;
        const inGapY = py > row.gapCenter - halfGap && py < row.gapCenter + halfGap;

        // Hit pillar if inside X range but NOT in the gap
        if (inGapX && !inGapY) {
          damagePlayer(50);
          spawnExplosion(px, py, pz, 1.5);
        }
      }
    }
  });

  return (
    <group>
      {rows.map((row, i) => (
        <PillarPair key={i} row={row} />
      ))}
    </group>
  );
}
