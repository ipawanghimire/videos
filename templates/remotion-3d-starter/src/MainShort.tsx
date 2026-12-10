import React, { useLayoutEffect } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { KineticCaptions } from './components/KineticCaptions';
import captionsData from './data/captions.json';

const CameraRig: React.FC<{ progress: number }> = ({ progress }) => {
  const camera = useThree((state) => state.camera);
  const camAngle = interpolate(progress, [0, 1], [-0.45, 0.55]);
  const camRadius = interpolate(progress, [0, 1], [6.2, 4.8]);
  const camY = interpolate(progress, [0, 1], [2.4, 1.7]);

  useLayoutEffect(() => {
    camera.position.set(Math.sin(camAngle) * camRadius, camY, Math.cos(camAngle) * camRadius);
    camera.lookAt(0, 0.6, 0);
    camera.updateProjectionMatrix();
  }, [camera, camAngle, camRadius, camY]);

  return null;
};

const Scene3D: React.FC<{ frame: number; fps: number; durationInFrames: number }> = ({
  frame,
  fps,
  durationInFrames,
}) => {
  const t = frame / fps;
  const progress = frame / Math.max(1, durationInFrames - 1);

  const popScale = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 120 },
  });

  return (
    <>
      <color attach="background" args={['#0b1020']} />
      <fog attach="fog" args={['#0b1020', 8, 22]} />
      <CameraRig progress={progress} />

      {/* Cinematic 3-point lighting */}
      <ambientLight intensity={0.45} color="#b7c8ff" />
      <directionalLight position={[5, 8, 5]} intensity={2.2} color="#ffd7a3" />
      <directionalLight position={[-6, 3, -4]} intensity={1.1} color="#4fd1ff" />
      <pointLight position={[0, 2.5, 2]} intensity={1.8} color="#ff6b9d" distance={10} />

      {/* Hero procedural 3D centerpiece */}
      <group position={[0, 0.8 + Math.sin(t * 2.2) * 0.14, 0]} scale={popScale}>
        <mesh rotation={[t * 0.65, t * 1.1, 0]}>
          <icosahedronGeometry args={[1.05, 1]} />
          <meshStandardMaterial
            color="#38bdf8"
            roughness={0.22}
            metalness={0.65}
            emissive="#0c4a6e"
            emissiveIntensity={0.45}
          />
        </mesh>

        {/* Orbiting stylized ring */}
        <mesh rotation={[Math.PI / 2.6, t * 0.9, t * 0.4]}>
          <torusGeometry args={[1.65, 0.06, 20, 96]} />
          <meshStandardMaterial
            color="#f59e0b"
            roughness={0.18}
            metalness={0.85}
            emissive="#b45309"
            emissiveIntensity={0.35}
          />
        </mesh>
      </group>

      {/* Stylized floor plane + glowing grid */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.85, 0]}>
        <planeGeometry args={[40, 40]} />
        <meshStandardMaterial color="#111827" roughness={0.85} metalness={0.15} />
      </mesh>
      <gridHelper args={[24, 24, '#38bdf8', '#1e293b']} position={[0, -0.84, 0]} />
    </>
  );
};

export const MainShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps, durationInFrames } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: '#0b1020' }}>
      <ThreeCanvas width={width} height={height} camera={{ fov: 42, position: [0, 2.4, 6.2] }}>
        <Scene3D frame={frame} fps={fps} durationInFrames={durationInFrames} />
      </ThreeCanvas>

      {/* Kinetic word-synced captions inside vertical Shorts safe zone */}
      <KineticCaptions words={captionsData.words} />
    </AbsoluteFill>
  );
};
