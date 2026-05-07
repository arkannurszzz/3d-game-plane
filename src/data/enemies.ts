export interface EnemyConfig {
  model: string;
  scale: number;
  patrolCenter: [number, number, number];
  patrolRadius: number;
  detectRange: number;
  attackRange: number;
  speed: number;
  chaseSpeed: number;
  shootCooldown: number;
  projectileSpeed: number;
  initialAngle: number;
}

export const ENEMY_CONFIGS: EnemyConfig[] = [
  {
    model: "/models/ufo.glb",
    scale: 2,
    patrolCenter: [20, -6, 60],
    patrolRadius: 15,
    detectRange: 60,
    attackRange: 25,
    speed: 3,
    chaseSpeed: 6,
    shootCooldown: 1.5,
    projectileSpeed: 25,
    initialAngle: 0,
  },
  {
    model: "/models/ufo-2.glb",
    scale: 0.030,
    patrolCenter: [0, 10, 60],
    patrolRadius: 20,
    detectRange: 70,
    attackRange: 30,
    speed: 2.5,
    chaseSpeed: 5,
    shootCooldown: 2,
    projectileSpeed: 20,
    initialAngle: 4.2,
  },
  {
    model: "/models/ufo.glb",
    scale: 2,
    patrolCenter: [-55, -6, 70],
    patrolRadius: 12,
    detectRange: 50,
    attackRange: 20,
    speed: 4,
    chaseSpeed: 7,
    shootCooldown: 1.2,
    projectileSpeed: 30,
    initialAngle: 2.1,
  },
  {
    model: "/models/ufo-2.glb",
    scale: 0.030,
    patrolCenter: [40, -3, 70],
    patrolRadius: 18,
    detectRange: 65,
    attackRange: 22,
    speed: 3.5,
    chaseSpeed: 8,
    shootCooldown: 1,
    projectileSpeed: 35,
    initialAngle: 1.5,
  },
  {
    model: "/models/ufo-2.glb",
    scale: 0.030,
    patrolCenter: [70, -3, 35],
    patrolRadius: 18,
    detectRange: 65,
    attackRange: 22,
    speed: 3.5,
    chaseSpeed: 8,
    shootCooldown: 1,
    projectileSpeed: 35,
    initialAngle: 1.5,
  },
  {
    model: "/models/ufo-2.glb",
    scale: 0.030,
    patrolCenter: [70, -3, 25],
    patrolRadius: 18,
    detectRange: 65,
    attackRange: 22,
    speed: 3.5,
    chaseSpeed: 8,
    shootCooldown: 1,
    projectileSpeed: 35,
    initialAngle: 1.5,
  },
];
