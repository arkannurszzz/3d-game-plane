import { Suspense, useState, useEffect } from "react";
import { Canvas } from "@react-three/fiber";
import { Environment, Html, Sky } from "@react-three/drei";
import { Leva } from "leva";
import { PlaneController } from "./components/planes/PlaneController";
import { Lighting } from "./components/world/Lighting";
import { HUD } from "./components/ui/HUD";
import { TerrainBlender } from "./components/world/TerrainBlender";
import { TrailDebugger } from "./components/debug/TrailDebugger";
import { EnemyDebugger } from "./components/debug/EnemyDebugger";
import { EnemySystem } from "./components/world/EnemySystem";
import { ExplosionRenderer } from "./components/world/Explosions";
import { Obstacles } from "./components/world/Obstacles";
import { PLANES } from "./data/planes";
import "./App.css";

type GamePhase = "intro" | "ready" | "taxiing" | "flying";

function Loader() {
  return (
    <Html center>
      <div style={{ color: "white", fontSize: "1.2rem" }}>
        Loading WW1 Plane...
      </div>
    </Html>
  );
}

function App() {
  const [phase, setPhase] = useState<GamePhase>("intro");
  const [planeIndex, setPlaneIndex] = useState(0);
  const [debugMode, setDebugMode] = useState(
    () => {
      const params = new URLSearchParams(window.location.search);
      if (params.has("enemies")) return "enemies" as const;
      if (params.has("debug")) return "trails" as const;
      return null;
    }
  );
  const selectedPlane = PLANES[planeIndex];

  const selectPrev = () => {
    if (phase === "intro" || phase === "taxiing" || phase === "flying") return;
    setPlaneIndex((i) => (i - 1 + PLANES.length) % PLANES.length);
  };
  const selectNext = () => {
    if (phase === "intro" || phase === "taxiing" || phase === "flying") return;
    setPlaneIndex((i) => (i + 1) % PLANES.length);
  };

  // Arrow keys to switch planes
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (phase !== "ready") return;
      if (e.code === "ArrowLeft") selectPrev();
      if (e.code === "ArrowRight") selectNext();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const closeDebug = () => {
    setDebugMode(null);
    window.history.replaceState(null, "", "/");
  };

  if (debugMode === "trails") return <TrailDebugger onClose={closeDebug} />;
  if (debugMode === "enemies") return <EnemyDebugger onClose={closeDebug} />;

  return (
    <div style={{ width: "100vw", height: "100vh", background: "#87CEEB" }}>
      <HUD
        phase={phase}
        selectedPlane={selectedPlane}
        onPrev={selectPrev}
        onNext={selectNext}
      />
      <Leva collapsed />

      <Canvas camera={{ position: [0, 3, -6], fov: 60 }} shadows>
        <Lighting />
        <Sky
          distance={450000}
          sunPosition={[100, 50, 100]}
          inclination={0.55}
          azimuth={0.25}
          rayleigh={0.5}
        />
        <fog attach="fog" args={["#a8c8e8", 100, 600]} />

        <Suspense fallback={<Loader />}>
          <PlaneController
            phase={phase}
            onPhaseChange={setPhase}
            selectedPlane={selectedPlane}
          />
          <TerrainBlender />
          <Obstacles />
          <EnemySystem />
          <ExplosionRenderer />
          <Environment preset="sunset" />
        </Suspense>
      </Canvas>
    </div>
  );
}

export default App;
