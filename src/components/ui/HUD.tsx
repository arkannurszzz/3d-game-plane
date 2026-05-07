import { useState, useEffect } from "react";
import type { PlaneData } from "../../data/planes";
import { playerHealth, playerMaxHealth, playerAlive } from "../../data/playerState";

interface HUDProps {
  phase: "intro" | "ready" | "taxiing" | "flying";
  selectedPlane: PlaneData;
  onPrev: () => void;
  onNext: () => void;
}

export function HUD({ phase, selectedPlane, onPrev, onNext }: HUDProps) {
  return (
    <>
      {/* ===== SELECT / INTRO SCREEN ===== */}
      {(phase === "intro" || phase === "ready") && (
        <>
          {/* Top title bar */}
          <div style={{
            position: "absolute",
            top: 0,
            left: 0,
            right: 0,
            zIndex: 10,
            pointerEvents: "none",
            background: "linear-gradient(180deg, rgba(0,0,0,0.7) 0%, transparent 100%)",
            padding: "20px 0 40px",
            textAlign: "center",
          }}>
            <div style={{
              color: "#ffd700",
              fontFamily: "'Segoe UI', sans-serif",
              fontSize: "0.75rem",
              letterSpacing: "6px",
              textTransform: "uppercase",
              marginBottom: 6,
              opacity: 0.8,
            }}>
              Select Aircraft
            </div>
            <h1 style={{
              margin: 0,
              color: "white",
              fontFamily: "'Segoe UI', sans-serif",
              fontSize: "1.8rem",
              fontWeight: 800,
              letterSpacing: "3px",
              textTransform: "uppercase",
              textShadow: "0 0 20px rgba(100,180,255,0.5), 0 2px 4px rgba(0,0,0,0.8)",
            }}>
              {selectedPlane.displayName}
            </h1>
          </div>

          {/* Bottom bar */}
          <div style={{
            position: "absolute",
            bottom: 0,
            left: 0,
            right: 0,
            zIndex: 10,
            background: "linear-gradient(0deg, rgba(0,0,0,0.8) 0%, transparent 100%)",
            padding: "40px 0 20px",
          }}>
            {/* Plane selector arrows + name */}
            <div style={{
              textAlign: "center",
              marginBottom: 16,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              gap: 20,
            }}>
              {phase === "ready" && (
                <button onClick={onPrev} style={arrowBtnStyle} title="Previous">
                  ◀
                </button>
              )}
              <span style={{
                color: "#ffd700",
                fontFamily: "'Segoe UI', sans-serif",
                fontSize: "0.7rem",
                letterSpacing: "2px",
                textTransform: "uppercase",
                opacity: 0.7,
                minWidth: 200,
              }}>
                ◆ &nbsp; {selectedPlane.name} &nbsp; ◆
              </span>
              {phase === "ready" && (
                <button onClick={onNext} style={arrowBtnStyle} title="Next">
                  ▶
                </button>
              )}
            </div>

            {/* Controls row */}
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              padding: "0 30px",
              color: "white",
              fontFamily: "'Segoe UI', sans-serif",
              fontSize: "0.8rem",
              pointerEvents: "none",
            }}>
              <div style={{ opacity: 0.5 }}>
                <kbd style={kbdStyle}>ESC</kbd> Back
              </div>

              <div style={{
                fontSize: "1rem",
                fontWeight: 600,
                animation: phase === "ready" ? "pulse 1.5s ease-in-out infinite" : undefined,
              }}>
                {phase === "intro" ? (
                  <span style={{ opacity: 0.5 }}>Loading...</span>
                ) : (
                  <>
                    <kbd style={{ ...kbdStyle, background: "rgba(255,215,0,0.2)", border: "1px solid rgba(255,215,0,0.5)", color: "#ffd700" }}>SPACE</kbd>
                    {" "}Start Engine
                  </>
                )}
              </div>

              <div style={{ opacity: 0.5 }}>
                {phase === "ready" ? (
                  <>
                    <kbd style={kbdStyle}>◀</kbd> <kbd style={kbdStyle}>▶</kbd> Switch
                  </>
                ) : (
                  "Drag to rotate"
                )}
              </div>
            </div>
          </div>

          {/* Side info — left (dynamic) */}
          <div style={{
            position: "absolute",
            left: 24,
            top: "50%",
            transform: "translateY(-50%)",
            zIndex: 10,
            pointerEvents: "none",
            color: "white",
            fontFamily: "monospace",
            fontSize: "0.65rem",
            lineHeight: 2,
            opacity: 0.4,
            borderLeft: "2px solid rgba(255,215,0,0.3)",
            paddingLeft: 12,
          }}>
            <div>Type: {selectedPlane.type}</div>
            <div>Era: World War I</div>
            <div>Origin: {selectedPlane.origin}, {selectedPlane.year}</div>
            <div>Engine: {selectedPlane.engine}</div>
          </div>

          {/* Side info — right controls */}
          <div style={{
            position: "absolute",
            right: 24,
            top: "50%",
            transform: "translateY(-50%)",
            zIndex: 10,
            pointerEvents: "none",
            color: "white",
            fontFamily: "monospace",
            fontSize: "0.65rem",
            lineHeight: 2.2,
            opacity: 0.4,
            borderRight: "2px solid rgba(255,215,0,0.3)",
            paddingRight: 12,
            textAlign: "right",
          }}>
            <div><kbd style={kbdSmall}>W</kbd> <kbd style={kbdSmall}>S</kbd> Forward / Back</div>
            <div><kbd style={kbdSmall}>A</kbd> <kbd style={kbdSmall}>D</kbd> Turn L / R</div>
            <div><kbd style={kbdSmall}>SPACE</kbd> Climb</div>
            <div><kbd style={kbdSmall}>SHIFT</kbd> Descend</div>
            <div><kbd style={kbdSmall}>E</kbd> Boost</div>
          </div>

          <style>{`
            @keyframes pulse {
              0%, 100% { opacity: 1; }
              50% { opacity: 0.5; }
            }
          `}</style>
        </>
      )}

      {/* ===== TAXIING HUD ===== */}
      {phase === "taxiing" && (
        <div style={{
          position: "absolute",
          bottom: 40,
          left: 0,
          right: 0,
          textAlign: "center",
          zIndex: 10,
          pointerEvents: "none",
        }}>
          <div style={{
            display: "inline-block",
            background: "rgba(0,0,0,0.6)",
            padding: "12px 24px",
            borderRadius: 8,
            color: "white",
            fontFamily: "'Segoe UI', sans-serif",
            fontSize: "0.9rem",
          }}>
            <kbd style={{ ...kbdStyle, background: "rgba(255,215,0,0.2)", border: "1px solid rgba(255,215,0,0.5)", color: "#ffd700" }}>W</kbd>
            {" "}Accelerate &nbsp;&nbsp;
            <kbd style={kbdStyle}>A</kbd> <kbd style={kbdStyle}>D</kbd>
            {" "}Steer &nbsp;&nbsp;
            <span style={{ opacity: 0.6, fontSize: "0.75rem" }}>
              Build speed to take off!
            </span>
          </div>
        </div>
      )}

      {/* ===== FLYING HUD ===== */}
      {phase === "flying" && (
        <>
          <div style={{
            position: "absolute",
            top: 16,
            left: 0,
            right: 0,
            textAlign: "center",
            zIndex: 10,
            color: "white",
            fontFamily: "sans-serif",
            pointerEvents: "none",
            opacity: 0.5,
            fontSize: "0.75rem",
          }}>
            {selectedPlane.name} | WASD move | Space up | Shift down | E boost | F shoot | R missile | G bomb
          </div>

          {/* Health bar */}
          <HealthBar />

          <DeathScreen />
        </>
      )}
    </>
  );
}

function DeathScreen() {
  const [dead, setDead] = useState(false);

  useEffect(() => {
    const id = setInterval(() => {
      if (!playerAlive && !dead) setDead(true);
    }, 100);
    return () => clearInterval(id);
  }, [dead]);

  useEffect(() => {
    if (!dead) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.code === "KeyR") window.location.reload();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [dead]);

  if (!dead) return null;

  return (
    <div style={{
      position: "absolute",
      inset: 0,
      zIndex: 30,
      display: "flex",
      flexDirection: "column",
      justifyContent: "center",
      alignItems: "center",
      background: "rgba(0,0,0,0.75)",
      pointerEvents: "auto",
    }}>
      <div style={{
        color: "#ff4444",
        fontFamily: "'Segoe UI', sans-serif",
        fontSize: "3rem",
        fontWeight: 900,
        textShadow: "0 0 30px rgba(255,0,0,0.5)",
        letterSpacing: 6,
      }}>
        DESTROYED
      </div>
      <button
        onClick={() => window.location.reload()}
        style={{
          marginTop: 24,
          padding: "12px 40px",
          fontSize: "1.1rem",
          fontFamily: "'Segoe UI', sans-serif",
          fontWeight: 700,
          color: "white",
          background: "rgba(255,68,68,0.3)",
          border: "2px solid rgba(255,68,68,0.6)",
          borderRadius: 8,
          cursor: "pointer",
          letterSpacing: 2,
          textTransform: "uppercase",
        }}
      >
        Restart
      </button>
      <div style={{
        color: "white",
        fontFamily: "sans-serif",
        fontSize: "0.75rem",
        marginTop: 12,
        opacity: 0.4,
      }}>
        or press <kbd style={{ padding: "1px 6px", border: "1px solid rgba(255,255,255,0.3)", borderRadius: 3 }}>R</kbd> to restart
      </div>
    </div>
  );
}

function HealthBar() {
  const [hp, setHp] = useState(playerHealth);

  useEffect(() => {
    const id = setInterval(() => setHp(playerHealth), 100);
    return () => clearInterval(id);
  }, []);

  const ratio = hp / playerMaxHealth;
  const barColor = ratio > 0.5 ? "#44ff44" : ratio > 0.25 ? "#ffaa00" : "#ff4444";

  return (
    <div style={{
      position: "absolute",
      bottom: 20,
      left: 20,
      zIndex: 20,
      pointerEvents: "none",
      fontFamily: "monospace",
      fontSize: "0.7rem",
      color: "white",
    }}>
      <div style={{ marginBottom: 4, opacity: 0.7 }}>HP {hp.toFixed(0)} / {playerMaxHealth}</div>
      <div style={{
        width: 180,
        height: 10,
        background: "rgba(255,255,255,0.15)",
        borderRadius: 5,
        overflow: "hidden",
        border: "1px solid rgba(255,255,255,0.2)",
      }}>
        <div style={{
          width: `${ratio * 100}%`,
          height: "100%",
          background: barColor,
          borderRadius: 5,
          transition: "width 0.2s, background 0.3s",
          boxShadow: ratio < 0.25 ? `0 0 8px ${barColor}` : undefined,
        }} />
      </div>
    </div>
  );
}

const arrowBtnStyle: React.CSSProperties = {
  background: "rgba(255,215,0,0.15)",
  border: "1px solid rgba(255,215,0,0.4)",
  color: "#ffd700",
  fontSize: "1rem",
  padding: "6px 14px",
  borderRadius: 6,
  cursor: "pointer",
  fontFamily: "sans-serif",
};

const kbdStyle: React.CSSProperties = {
  display: "inline-block",
  padding: "2px 8px",
  fontSize: "0.75rem",
  fontFamily: "'Segoe UI', sans-serif",
  background: "rgba(255,255,255,0.1)",
  border: "1px solid rgba(255,255,255,0.25)",
  borderRadius: 4,
  marginRight: 4,
};

const kbdSmall: React.CSSProperties = {
  display: "inline-block",
  padding: "1px 5px",
  fontSize: "0.6rem",
  fontFamily: "monospace",
  background: "rgba(255,255,255,0.08)",
  border: "1px solid rgba(255,255,255,0.15)",
  borderRadius: 3,
  marginRight: 2,
  minWidth: 18,
  textAlign: "center",
};
