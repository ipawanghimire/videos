import React from 'react';
import * as THREE from 'three';

const INK = '#241C1A';

export const OutlinedBox: React.FC<{
  args: [number, number, number];
  position?: [number, number, number];
  rotation?: [number, number, number];
  color?: string;
  map?: THREE.Texture;
  roughness?: number;
  metalness?: number;
  emissive?: string;
  emissiveIntensity?: number;
  outlineScale?: number;
}> = ({
  args,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  color = '#ffffff',
  map,
  roughness = 0.78,
  metalness = 0.08,
  emissive = '#000000',
  emissiveIntensity = 0,
  outlineScale = 1.04,
}) => (
  <group position={position} rotation={rotation}>
    <mesh>
      <boxGeometry args={args} />
      <meshStandardMaterial
        color={color}
        map={map}
        roughness={roughness}
        metalness={metalness}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
      />
    </mesh>
    <mesh scale={[outlineScale, outlineScale, outlineScale]}>
      <boxGeometry args={args} />
      <meshBasicMaterial color={INK} side={THREE.BackSide} />
    </mesh>
  </group>
);

export const OutlinedCylinder: React.FC<{
  args: [number, number, number, number?];
  position?: [number, number, number];
  rotation?: [number, number, number];
  color?: string;
  roughness?: number;
  metalness?: number;
  outlineScale?: number;
}> = ({
  args,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  color = '#e5e0d5',
  roughness = 0.75,
  metalness = 0.1,
  outlineScale = 1.045,
}) => (
  <group position={position} rotation={rotation}>
    <mesh>
      <cylinderGeometry args={args} />
      <meshStandardMaterial color={color} roughness={roughness} metalness={metalness} />
    </mesh>
    <mesh scale={[outlineScale, 1.01, outlineScale]}>
      <cylinderGeometry args={args} />
      <meshBasicMaterial color={INK} side={THREE.BackSide} />
    </mesh>
  </group>
);

export const ContactShadow: React.FC<{
  position?: [number, number, number];
  radius?: number;
  opacity?: number;
}> = ({ position = [0, 0.01, 0], radius = 0.85, opacity = 0.42 }) => (
  <mesh position={position} rotation={[-Math.PI / 2, 0, 0]}>
    <circleGeometry args={[radius, 32]} />
    <meshBasicMaterial color="#120E14" transparent opacity={opacity} depthWrite={false} />
  </mesh>
);

export const DustMotes: React.FC<{
  frame: number;
  count?: number;
  color?: string;
  spread?: [number, number, number];
  yOffset?: number;
}> = ({ frame, count = 26, color = '#FDE68A', spread = [5, 5, 4], yOffset = 1.6 }) => {
  const t = frame / 30;
  const items = React.useMemo(() => {
    const arr: Array<{ x: number; y: number; z: number; sp: number; r: number }> = [];
    for (let i = 0; i < count; i++) {
      // Deterministic pseudo-random coordinates
      const s1 = Math.sin(i * 12.9898) * 43758.5453;
      const s2 = Math.sin(i * 78.233) * 43758.5453;
      const s3 = Math.sin(i * 39.425) * 43758.5453;
      arr.push({
        x: ((s1 - Math.floor(s1)) - 0.5) * spread[0],
        y: (s2 - Math.floor(s2)) * spread[1] + yOffset - spread[1] * 0.4,
        z: ((s3 - Math.floor(s3)) - 0.5) * spread[2],
        sp: 0.4 + (i % 5) * 0.18,
        r: 0.02 + (i % 3) * 0.012,
      });
    }
    return arr;
  }, [count, spread, yOffset]);

  return (
    <group>
      {items.map((m, idx) => (
        <mesh
          key={idx}
          position={[
            m.x + Math.sin(t * m.sp + idx) * 0.18,
            m.y + Math.cos(t * m.sp * 0.8 + idx) * 0.22,
            m.z,
          ]}
        >
          <sphereGeometry args={[m.r, 8, 8]} />
          <meshBasicMaterial color={color} transparent opacity={0.65} />
        </mesh>
      ))}
    </group>
  );
};
