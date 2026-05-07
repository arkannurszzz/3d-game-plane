import { useControls, folder } from 'leva'

export function Lighting() {
  const { ambientIntensity, dirIntensity, dirPosition } = useControls('Lighting', {
    ambientIntensity: { value: 0.4, min: 0, max: 2, step: 0.05, label: 'Ambient' },
    directional: folder({
      dirIntensity: { value: 1.2, min: 0, max: 3, step: 0.1, label: 'Intensity' },
      dirPosition: { value: [10, 10, 5], label: 'Position' },
    }),
  })

  return (
    <>
      <ambientLight intensity={ambientIntensity} />
      <directionalLight
        position={dirPosition as [number, number, number]}
        intensity={dirIntensity}
        castShadow
      />
      <pointLight position={[-10, -10, -5]} intensity={0.3} color="#4a90d9" />
    </>
  )
}
