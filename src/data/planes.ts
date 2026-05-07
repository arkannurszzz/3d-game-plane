export interface TrailPoint {
  pos: [number, number, number];
  color: string;
  width: number;
}

export interface WeaponConfig {
  type: "bullet" | "missile" | "bomb";
  spawnOffset: [number, number, number]; // relative to plane
  projectileSpeed: number;
  color: string;
  trailColor: string;
  size: number;
  cooldown: number;       // seconds between shots
  lifetime: number;       // seconds before despawn
}

export interface PlaneData {
  id: string;
  name: string;
  displayName: string;
  modelPath: string;
  origin: string;
  year: number;
  type: string;
  engine: string;
  country: string;
  propellerAxis: "z" | "y" | "x";
  propellerNode?: string;  // exact node name if auto-detect fails
  defaultScale: number;
  rotationY: number;
  trails: TrailPoint[];
  speed: number;
  turnSpeed: number;
  maxPitch: number;
  camDistance: number;
  camHeight: number;
  weapons: WeaponConfig[];
}

export const PLANES: PlaneData[] = [
  {
    id: "nieuport17",
    name: "Nieuport 17",
    displayName: "NIEUPORT 17",
    modelPath: "/models/stylized_ww1_plane.glb",
    origin: "France",
    year: 1916,
    type: "Biplane Fighter",
    engine: "Le Rhone 9J",
    country: "France",
    propellerAxis: "z",
    propellerNode: "polySurface171",
    defaultScale: 1,
    rotationY: 0,
    trails: [
      { pos: [-0.04, 0.17, -0.18], color: "#d0e0f0", width: 0.15 },
      { pos: [-0.04, 0.48, -0.5], color: "#d0e0f0", width: 0.15 },
      { pos: [-0.32, 0.3, -0.6], color: "#b8c8d8", width: 0.1 },
      { pos: [0.22, 0.26, -0.6], color: "#b8c8d8", width: 0.1 },
      { pos: [-0.6, 0.23, -0.02], color: "#c0d0e0", width: 0.13 },
      { pos: [-0.65, 0.47, -0.02], color: "#c0d0e0", width: 0.13 },
      { pos: [0.55, 0.16, -0.02], color: "#c0d0e0", width: 0.13 },
      { pos: [0.6, 0.4, -0.1], color: "#c0d0e0", width: 0.13 },
    ],
    speed: 3,
    turnSpeed: 1.5,
    maxPitch: 0.6,
    camDistance: 3,
    camHeight: 2,
    weapons: [
      { type: "bullet", spawnOffset: [0.3, 0.15, 0.5], projectileSpeed: 40, color: "#ffdd44", trailColor: "#ff8800", size: 0.03, cooldown: 0.1, lifetime: 2 },
      { type: "bullet", spawnOffset: [-0.3, 0.15, 0.5], projectileSpeed: 40, color: "#ffdd44", trailColor: "#ff8800", size: 0.03, cooldown: 0.1, lifetime: 2 },
    ],
  },
  {
    id: "fat_plane",
    name: "Fat Plane",
    displayName: "FAT PLANE",
    modelPath: "/models/fat_plane.glb",
    origin: "Fantasy",
    year: 1940,
    type: "Cartoon Bomber",
    engine: "Radial R-2800",
    country: "Unknown",
    propellerAxis: "y",
    defaultScale: 1,
    rotationY: 0,
    trails: [
      { pos: [-0.82, -0.009, -0.3], color: "#c8d8e8", width: 1.5 },
      { pos: [0.82, -0.009, -0.3], color: "#c8d8e8", width: 1.5 },
      { pos: [-0.45, -0.21, -0.3], color: "#b0c0d0", width: 1.5 },
      { pos: [0.45, -0.21, -0.3], color: "#b0c0d0", width: 1.5 },
      { pos: [0, 0.1, -0.6], color: "#999999", width: 4 },
      { pos: [0, -0.3, -0.2], color: "#999999", width: 2 },
    ],
    speed: 2.5,
    turnSpeed: 1,
    maxPitch: 0.4,
    camDistance: 5,
    camHeight: 2.5,
    weapons: [
      { type: "bomb", spawnOffset: [0, -0.3, 0.2], projectileSpeed: 15, color: "#333333", trailColor: "#666666", size: 0.08, cooldown: 1, lifetime: 4 },
      { type: "bullet", spawnOffset: [0.4, 0, 0.6], projectileSpeed: 35, color: "#ffdd44", trailColor: "#ff8800", size: 0.04, cooldown: 0.15, lifetime: 2 },
      { type: "bullet", spawnOffset: [-0.4, 0, 0.6], projectileSpeed: 35, color: "#ffdd44", trailColor: "#ff8800", size: 0.04, cooldown: 0.15, lifetime: 2 },
    ],
  },
  {
    id: "plane_pc",
    name: "Plane PC",
    displayName: "PLANE PC",
    modelPath: "/models/plane_pc.glb",
    origin: "Digital",
    year: 2024,
    type: "Low-Poly Fighter",
    engine: "Voxel Motor",
    country: "Virtual",
    propellerAxis: "y",
    defaultScale: 0.05,
    rotationY: 0,
    trails: [
      { pos: [-1.43, -0.35, -0.1], color: "#c0d0e0", width: 1 },
      { pos: [1.43, -0.35, -0.1], color: "#c0d0e0", width: 1 },
      { pos: [0, 0.2, -1.7], color: "#999999", width: 2 },
    ],
    speed: 4,
    turnSpeed: 1.8,
    maxPitch: 0.7,
    camDistance: 4,
    camHeight: 2,
    weapons: [
      { type: "missile", spawnOffset: [0.5, -0.1, 0.3], projectileSpeed: 30, color: "#ff4444", trailColor: "#ff6600", size: 0.05, cooldown: 0.8, lifetime: 3 },
      { type: "missile", spawnOffset: [-0.5, -0.1, 0.3], projectileSpeed: 30, color: "#ff4444", trailColor: "#ff6600", size: 0.05, cooldown: 0.8, lifetime: 3 },
    ],
  },
  {
    id: "axis_fighter",
    name: "Axis Fighter",
    displayName: "AXIS FIGHTER",
    modelPath: "/models/axis_fighter_plane.glb",
    origin: "Axis Powers",
    year: 1942,
    type: "Fighter Plane",
    engine: "Inline V12",
    country: "Axis",
    propellerAxis: "y",
    defaultScale: 0.2,
    rotationY: Math.PI / 2,
    trails: [
      { pos: [-2.52, 0.17, 0.3], color: "#c8d8e8", width: 1 },
      { pos: [2.52, 0.17, 0.3], color: "#c8d8e8", width: 1 },
      { pos: [-0.5, 0, -1], color: "#ff6600", width: 3 },
      { pos: [0.5, 0, -1], color: "#ff6600", width: 3 },
      { pos: [-0.5, 0, -1.05], color: "#ffaa00", width: 2 },
      { pos: [0.5, 0, -1.05], color: "#ffaa00", width: 2 },
    ],
    speed: 10,
    turnSpeed: 20,
    maxPitch: 0.8,
    camDistance: 12,
    camHeight: 2,
    weapons: [
      { type: "missile", spawnOffset: [1, -0.1, 0.5], projectileSpeed: 50, color: "#ff2222", trailColor: "#ff4400", size: 0.06, cooldown: 0.5, lifetime: 3 },
      { type: "missile", spawnOffset: [-1, -0.1, 0.5], projectileSpeed: 50, color: "#ff2222", trailColor: "#ff4400", size: 0.06, cooldown: 0.5, lifetime: 3 },
      { type: "bullet", spawnOffset: [0.2, 0.1, 1], projectileSpeed: 60, color: "#ffee44", trailColor: "#ffaa00", size: 0.03, cooldown: 0.08, lifetime: 2 },
      { type: "bullet", spawnOffset: [-0.2, 0.1, 1], projectileSpeed: 60, color: "#ffee44", trailColor: "#ffaa00", size: 0.03, cooldown: 0.08, lifetime: 2 },
    ],
  },
];
