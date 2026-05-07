import { useState, useMemo } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment, Html } from "@react-three/drei";
import * as THREE from "three";
import { ENEMY_CONFIGS } from "../../data/enemies";
import { PLANES } from "../../data/planes";
import { GenericPlane } from "../planes/GenericPlane";
import { TerrainBlender } from "../world/TerrainBlender";
import { useGLTF } from "@react-three/drei";
import { SkeletonUtils } from "three-stdlib";
import { Obstacles } from "../world/Obstacles";

function UFOPreview({ position, index, selected, onSelect }: {
  position: [number, number, number];
  index: number;
  selected: boolean;
  onSelect: () => void;
}) {
  const config = ENEMY_CONFIGS[index];
  const { scene } = useGLTF(config.model);
  const clone = useMemo(() => SkeletonUtils.clone(scene), [scene]);

  return (
    <group position={position} onClick={onSelect}>
      <primitive object={clone} scale={config.scale} />
      {/* Detect range ring */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[ENEMY_CONFIGS[index].detectRange - 0.3, ENEMY_CONFIGS[index].detectRange, 48]} />
        <meshBasicMaterial color={selected ? "#ffff00" : "#44ff44"} transparent opacity={0.3} side={THREE.DoubleSide} />
      </mesh>
      {/* Attack range ring */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[ENEMY_CONFIGS[index].attackRange - 0.2, ENEMY_CONFIGS[index].attackRange, 48]} />
        <meshBasicMaterial color="#ff4444" transparent opacity={0.3} side={THREE.DoubleSide} />
      </mesh>
      {/* Patrol radius ring */}
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[ENEMY_CONFIGS[index].patrolRadius - 0.2, ENEMY_CONFIGS[index].patrolRadius, 48]} />
        <meshBasicMaterial color="#4488ff" transparent opacity={0.4} side={THREE.DoubleSide} />
      </mesh>
      {/* Label */}
      <Html center style={{ pointerEvents: "none" }}>
        <div style={{
          background: selected ? "rgba(255,255,0,0.9)" : "rgba(0,0,0,0.8)",
          color: selected ? "#000" : "#fff",
          padding: "3px 8px",
          borderRadius: 4,
          fontSize: "0.7rem",
          fontFamily: "monospace",
          whiteSpace: "nowrap",
          transform: "translateY(-40px)",
        }}>
          UFO #{index} [{position.map(v => v.toFixed(0)).join(", ")}]
        </div>
      </Html>
    </group>
  );
}

export function EnemyDebugger({ onClose }: { onClose: () => void }) {
  const [selected, setSelected] = useState(-1);
  const config = selected >= 0 ? ENEMY_CONFIGS[selected] : null;
  const plane = PLANES[0];

  const updateVal = (key: string, delta: number) => {
    if (selected < 0) return;
    const c = ENEMY_CONFIGS[selected] as Record<string, unknown>;
    if (key === "px" || key === "py" || key === "pz") {
      const idx = key === "px" ? 0 : key === "py" ? 1 : 2;
      ENEMY_CONFIGS[selected].patrolCenter[idx] += delta;
    } else {
      (c[key] as number) += delta;
    }
    setSelected(s => s); // force re-render
  };

  const copyToClipboard = () => {
    const code = ENEMY_CONFIGS.map((c, i) =>
      `  {\n    patrolCenter: [${c.patrolCenter.join(", ")}],\n    patrolRadius: ${c.patrolRadius},\n    detectRange: ${c.detectRange},\n    attackRange: ${c.attackRange},\n    speed: ${c.speed},\n    chaseSpeed: ${c.chaseSpeed},\n    shootCooldown: ${c.shootCooldown},\n    projectileSpeed: ${c.projectileSpeed},\n    initialAngle: ${c.initialAngle},\n  },`
    ).join("\n");
    navigator.clipboard.writeText(`export const ENEMY_CONFIGS: EnemyConfig[] = [\n${code}\n];`);
  };

  return (
    <div style={{ width: "100vw", height: "100vh", background: "#1a1a2e" }}>
      {/* Top bar */}
      <div style={{
        position: "absolute", top: 0, left: 0, right: 0, zIndex: 20,
        background: "rgba(0,0,0,0.85)", padding: "10px 20px",
        display: "flex", justifyContent: "space-between", alignItems: "center",
        color: "white", fontFamily: "monospace", fontSize: "0.8rem",
      }}>
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <button onClick={onClose} style={btnStyle}>← Back</button>
          <span style={{ color: "#ff6644", fontWeight: "bold" }}>ENEMY DEBUGGER</span>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span style={{ opacity: 0.5 }}>Click UFO to select</span>
          <button onClick={copyToClipboard} style={{ ...btnStyle, color: "#4af" }}>Copy Config</button>
        </div>
      </div>

      {/* Legend */}
      <div style={{
        position: "absolute", top: 50, left: 20, zIndex: 20,
        color: "white", fontFamily: "monospace", fontSize: "0.65rem",
        lineHeight: 2, opacity: 0.6,
      }}>
        <div><span style={{ color: "#4488ff" }}>■</span> Patrol radius</div>
        <div><span style={{ color: "#44ff44" }}>■</span> Detect range (chase)</div>
        <div><span style={{ color: "#ff4444" }}>■</span> Attack range (shoot)</div>
      </div>

      {/* Selected enemy controls */}
      {config && (
        <div style={{
          position: "absolute", bottom: 0, left: 0, right: 0, zIndex: 20,
          background: "rgba(0,0,0,0.85)", padding: "12px 20px",
          display: "flex", justifyContent: "center", flexWrap: "wrap",
          gap: 16, color: "white", fontFamily: "monospace", fontSize: "0.7rem",
        }}>
          <span style={{ color: "#ff6644" }}>UFO #{selected}</span>

          {/* Position */}
          {(["px", "py", "pz"] as const).map((axis) => {
            const idx = axis === "px" ? 0 : axis === "py" ? 1 : 2;
            const label = axis.toUpperCase().replace("P", "Pos ");
            const clr = axis === "px" ? "#f66" : axis === "py" ? "#6f6" : "#66f";
            return (
              <div key={axis} style={{ display: "flex", alignItems: "center", gap: 3 }}>
                <span style={{ color: clr }}>{label}</span>
                <button onClick={() => updateVal(axis, -5)} style={smBtn}>−5</button>
                <button onClick={() => updateVal(axis, -1)} style={smBtn}>−</button>
                <span style={{ minWidth: 35, textAlign: "center" }}>{config.patrolCenter[idx].toFixed(0)}</span>
                <button onClick={() => updateVal(axis, 1)} style={smBtn}>+</button>
                <button onClick={() => updateVal(axis, 5)} style={smBtn}>+5</button>
              </div>
            );
          })}

          {/* Ranges */}
          {[
            { key: "patrolRadius", label: "Patrol R", color: "#4488ff" },
            { key: "detectRange", label: "Detect R", color: "#44ff44" },
            { key: "attackRange", label: "Attack R", color: "#ff4444" },
            { key: "speed", label: "Speed", color: "#aaa" },
            { key: "chaseSpeed", label: "Chase Spd", color: "#ffaa00" },
          ].map(({ key, label, color }) => (
            <div key={key} style={{ display: "flex", alignItems: "center", gap: 3 }}>
              <span style={{ color }}>{label}</span>
              <button onClick={() => updateVal(key, -5)} style={smBtn}>−5</button>
              <button onClick={() => updateVal(key, -1)} style={smBtn}>−</button>
              <span style={{ minWidth: 30, textAlign: "center" }}>
                {(config as unknown as Record<string, number>)[key].toFixed(0)}
              </span>
              <button onClick={() => updateVal(key, 1)} style={smBtn}>+</button>
              <button onClick={() => updateVal(key, 5)} style={smBtn}>+5</button>
            </div>
          ))}
        </div>
      )}

      {/* 3D Canvas */}
      <Canvas camera={{ position: [0, 80, 80], fov: 60 }}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[50, 50, 50]} intensity={1} />
        <Environment preset="sunset" />
        <OrbitControls makeDefault />

        {/* Terrain + Obstacles */}
        <TerrainBlender />
        <Obstacles />

        {/* Player plane (static, at runway) */}
        <group position={[0, -14.5, 0]}>
          <GenericPlane plane={plane} scale={plane.defaultScale} propellerSpeed={5} />
        </group>

        {/* UFO enemies */}
        {ENEMY_CONFIGS.map((c, i) => (
          <UFOPreview
            key={i}
            position={c.patrolCenter}
            index={i}
            selected={selected === i}
            onSelect={() => setSelected(i)}
          />
        ))}

        {/* Grid for reference */}
        <gridHelper args={[500, 50, "#335", "#224"]} position={[0, -14, 0]} />
      </Canvas>
    </div>
  );
}

useGLTF.preload(UFO_MODEL);

const btnStyle: React.CSSProperties = {
  background: "rgba(255,255,255,0.1)",
  border: "1px solid rgba(255,255,255,0.25)",
  color: "white", padding: "4px 12px", borderRadius: 4,
  cursor: "pointer", fontFamily: "monospace", fontSize: "0.75rem",
};

const smBtn: React.CSSProperties = {
  background: "rgba(255,255,255,0.08)",
  border: "1px solid rgba(255,255,255,0.15)",
  color: "white", padding: "2px 6px", borderRadius: 3,
  cursor: "pointer", fontFamily: "monospace", fontSize: "0.65rem",
};
