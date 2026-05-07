import * as THREE from "three";

export const playerPos = new THREE.Vector3();
export let playerFlying = false;
export let playerHealth = 100;
export let playerMaxHealth = 100;
export let playerAlive = true;

export function setPlayerPosition(x: number, y: number, z: number) {
  playerPos.set(x, y, z);
}

export function setPlayerFlying(flying: boolean) {
  playerFlying = flying;
}

export function damagePlayer(amount: number) {
  if (!playerAlive) return;
  playerHealth = Math.max(0, playerHealth - amount);
  if (playerHealth <= 0) {
    playerAlive = false;
  }
}

export function resetPlayer() {
  playerHealth = playerMaxHealth;
  playerAlive = true;
  playerFlying = false;
}
