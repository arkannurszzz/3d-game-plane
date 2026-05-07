import { useEffect, useRef } from 'react'

export interface KeyState {
  forward: boolean
  backward: boolean
  left: boolean
  right: boolean
  up: boolean
  down: boolean
  boost: boolean
  fireBullet: boolean
  fireMissile: boolean
  fireBomb: boolean
}

const KEY_MAP: Record<string, keyof KeyState> = {
  KeyW: 'forward',
  KeyS: 'backward',
  KeyA: 'left',
  KeyD: 'right',
  Space: 'up',
  ShiftLeft: 'down',
  ShiftRight: 'down',
  KeyE: 'boost',
  KeyF: 'fireBullet',
  KeyR: 'fireMissile',
  KeyG: 'fireBomb',
}

export function useKeyboardControls() {
  const keys = useRef<KeyState>({
    forward: false,
    backward: false,
    left: false,
    right: false,
    up: false,
    down: false,
    boost: false,
    fireBullet: false,
    fireMissile: false,
    fireBomb: false,
  })

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const action = KEY_MAP[e.code]
      if (action) {
        e.preventDefault()
        keys.current[action] = true
      }
    }

    const onKeyUp = (e: KeyboardEvent) => {
      const action = KEY_MAP[e.code]
      if (action) {
        e.preventDefault()
        keys.current[action] = false
      }
    }

    const onBlur = () => {
      const k = keys.current
      k.forward = k.backward = k.left = k.right = k.up = k.down = k.boost = false
    }

    window.addEventListener('keydown', onKeyDown)
    window.addEventListener('keyup', onKeyUp)
    window.addEventListener('blur', onBlur)

    return () => {
      window.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('keyup', onKeyUp)
      window.removeEventListener('blur', onBlur)
    }
  }, [])

  return keys
}
