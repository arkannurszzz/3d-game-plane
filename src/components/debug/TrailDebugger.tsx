import { useState } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment, Html } from "@react-three/drei";
import { PLANES } from "../../data/planes";
import type { PlaneData, TrailPoint } from "../../data/planes";
import { GenericPlane } from "../planes/GenericPlane";

function TrailDot({
  point,
  index,
  selected,
  onSelect,
}: {
  point: TrailPoint;
  index: number;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <mesh position={point.pos} onClick={onSelect}>
      <sphereGeometry args={[0.04]} />
      <meshBasicMaterial color={selected ? "#ff0" : "#f00"} />
      {selected && (
        <Html center style={{ pointerEvents: "none" }}>
          <div
            style={{
              background: "rgba(0,0,0,0.8)",
              color: "#fff",
              padding: "2px 6px",
              borderRadius: 4,
              fontSize: "0.65rem",
              fontFamily: "monospace",
              whiteSpace: "nowrap",
              transform: "translateY(-20px)",
            }}
          >
            [{index}] {point.pos.map((v) => v.toFixed(2)).join(", ")}
          </div>
        </Html>
      )}
    </mesh>
  );
}

function PlanePreview({
  plane,
  selectedDot,
  onSelectDot,
}: {
  plane: PlaneData;
  selectedDot: number;
  onSelectDot: (i: number) => void;
}) {
  return (
    <>
      <GenericPlane plane={plane} scale={plane.defaultScale} propellerSpeed={5} />
      {plane.trails.map((tp, i) => (
        <TrailDot
          key={i}
          point={tp}
          index={i}
          selected={selectedDot === i}
          onSelect={() => onSelectDot(i)}
        />
      ))}
    </>
  );
}

export function TrailDebugger({ onClose }: { onClose: () => void }) {
  const [planeIdx, setPlaneIdx] = useState(0);
  const [selectedDot, setSelectedDot] = useState(-1);
  const plane = PLANES[planeIdx];

  const updateTrailPos = (axis: "x" | "y" | "z", delta: number) => {
    if (selectedDot < 0) return;
    const tp = plane.trails[selectedDot];
    const axisIdx = axis === "x" ? 0 : axis === "y" ? 1 : 2;
    tp.pos[axisIdx] = Math.round((tp.pos[axisIdx] + delta) * 100) / 100;
    // Force re-render
    setSelectedDot((s) => s);
  };

  const copyToClipboard = () => {
    const code = plane.trails
      .map(
        (tp) =>
          `      { pos: [${tp.pos.map((v) => v.toFixed(2)).join(", ")}], color: "${tp.color}", width: ${tp.width} },`
      )
      .join("\n");
    navigator.clipboard.writeText(`    trails: [\n${code}\n    ],`);
  };

  const addTrail = () => {
    plane.trails.push({ pos: [0, 0, -0.3], color: "#c0d0e0", width: 0.12 });
    setSelectedDot(plane.trails.length - 1);
  };

  const removeTrail = () => {
    if (selectedDot < 0) return;
    plane.trails.splice(selectedDot, 1);
    setSelectedDot(-1);
  };

  return (
    <div style={{ width: "100vw", height: "100vh", background: "#1a1a2e" }}>
      {/* Top bar */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          zIndex: 20,
          background: "rgba(0,0,0,0.85)",
          padding: "10px 20px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          color: "white",
          fontFamily: "monospace",
          fontSize: "0.8rem",
        }}
      >
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <button onClick={onClose} style={btnStyle}>
            ← Back
          </button>
          <span style={{ color: "#ffd700", fontWeight: "bold" }}>
            TRAIL DEBUGGER
          </span>
        </div>

        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <button
            onClick={() =>
              setPlaneIdx((i) => (i - 1 + PLANES.length) % PLANES.length)
            }
            style={btnStyle}
          >
            ◀
          </button>
          <span style={{ minWidth: 150, textAlign: "center" }}>
            {plane.displayName}
          </span>
          <button
            onClick={() => setPlaneIdx((i) => (i + 1) % PLANES.length)}
            style={btnStyle}
          >
            ▶
          </button>
        </div>

        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={addTrail} style={{ ...btnStyle, color: "#4f4" }}>
            + Add
          </button>
          <button
            onClick={removeTrail}
            style={{ ...btnStyle, color: "#f44" }}
            disabled={selectedDot < 0}
          >
            − Remove
          </button>
          <button
            onClick={copyToClipboard}
            style={{ ...btnStyle, color: "#4af" }}
          >
            Copy
          </button>
        </div>
      </div>

      {/* Selected dot controls */}
      {selectedDot >= 0 && plane.trails[selectedDot] && (
        <div
          style={{
            position: "absolute",
            bottom: 0,
            left: 0,
            right: 0,
            zIndex: 20,
            background: "rgba(0,0,0,0.85)",
            padding: "12px 20px",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            gap: 20,
            color: "white",
            fontFamily: "monospace",
            fontSize: "0.75rem",
          }}
        >
          <span style={{ color: "#ff0" }}>
            Trail [{selectedDot}]
          </span>
          {(["x", "y", "z"] as const).map((axis) => (
            <div key={axis} style={{ display: "flex", alignItems: "center", gap: 4 }}>
              <span style={{ color: axis === "x" ? "#f66" : axis === "y" ? "#6f6" : "#66f", fontWeight: "bold" }}>
                {axis.toUpperCase()}
              </span>
              <button onClick={() => updateTrailPos(axis, -0.1)} style={smallBtnStyle}>
                −−
              </button>
              <button onClick={() => updateTrailPos(axis, -0.01)} style={smallBtnStyle}>
                −
              </button>
              <span style={{ minWidth: 50, textAlign: "center" }}>
                {plane.trails[selectedDot].pos[axis === "x" ? 0 : axis === "y" ? 1 : 2].toFixed(2)}
              </span>
              <button onClick={() => updateTrailPos(axis, 0.01)} style={smallBtnStyle}>
                +
              </button>
              <button onClick={() => updateTrailPos(axis, 0.1)} style={smallBtnStyle}>
                ++
              </button>
            </div>
          ))}
          <span style={{ opacity: 0.5 }}>
            pos: [{plane.trails[selectedDot].pos.map((v) => v.toFixed(2)).join(", ")}]
          </span>
        </div>
      )}

      {/* 3D Canvas */}
      <Canvas camera={{ position: [2, 1.5, 2], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[5, 5, 5]} intensity={1} />
        <Environment preset="sunset" />
        <OrbitControls />
        <gridHelper args={[10, 10, "#444", "#333"]} />
        <axesHelper args={[2]} />

        <PlanePreview
          key={plane.id}
          plane={plane}
          selectedDot={selectedDot}
          onSelectDot={setSelectedDot}
        />
      </Canvas>
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  background: "rgba(255,255,255,0.1)",
  border: "1px solid rgba(255,255,255,0.25)",
  color: "white",
  padding: "4px 12px",
  borderRadius: 4,
  cursor: "pointer",
  fontFamily: "monospace",
  fontSize: "0.75rem",
};

const smallBtnStyle: React.CSSProperties = {
  background: "rgba(255,255,255,0.08)",
  border: "1px solid rgba(255,255,255,0.15)",
  color: "white",
  padding: "2px 8px",
  borderRadius: 3,
  cursor: "pointer",
  fontFamily: "monospace",
  fontSize: "0.7rem",
};
