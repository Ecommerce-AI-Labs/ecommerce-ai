"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

function SignalField({ count }: { count: number }) {
  const points = useRef<THREE.Points>(null);
  const data = useMemo(() => {
    const start = new Float32Array(count * 3);
    const target = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const columns = Math.ceil(Math.sqrt(count * 1.9));
    const rows = Math.ceil(count / columns);
    const color = new THREE.Color();
    for (let index = 0; index < count; index += 1) {
      const offset = index * 3;
      const seedA = Math.sin(index * 127.1 + 0.5) * 43_758.5453;
      const seedB = Math.sin(index * 311.7 + 3.2) * 96_321.132;
      const seedC = Math.sin(index * 74.7 + 8.8) * 12_431.421;
      const randomA = seedA - Math.floor(seedA);
      const randomB = seedB - Math.floor(seedB);
      const randomC = seedC - Math.floor(seedC);
      start[offset] = (randomA - 0.5) * 10;
      start[offset + 1] = (randomB - 0.5) * 6;
      start[offset + 2] = (randomC - 0.5) * 3.5;
      const column = index % columns;
      const row = Math.floor(index / columns);
      target[offset] = ((column / Math.max(columns - 1, 1)) - 0.5) * 5.2;
      target[offset + 1] = ((row / Math.max(rows - 1, 1)) - 0.5) * 2.85;
      target[offset + 2] = Math.sin(index * 0.34) * 0.13;
      const tint = 0.55 + randomA * 0.4;
      color.setRGB(0.26 * tint, 0.83 * tint, 0.77 * tint);
      colors[offset] = color.r;
      colors[offset + 1] = color.g;
      colors[offset + 2] = color.b;
    }
    return { start, target, colors };
  }, [count]);

  useFrame((state, delta) => {
    const instance = points.current;
    if (!instance) return;
    const attribute = instance.geometry.attributes.position as THREE.BufferAttribute;
    const positions = attribute.array as Float32Array;
    const progress = THREE.MathUtils.clamp((state.clock.elapsedTime - 0.35) / 2.8, 0, 1);
    const eased = progress * progress * (3 - 2 * progress);
    const follow = 1 - Math.exp(-delta * 2.2);
    const pointerX = state.pointer.x * 0.22;
    const pointerY = state.pointer.y * 0.16;

    for (let offset = 0; offset < positions.length; offset += 3) {
      const index = offset / 3;
      const influence = 0.5 + (index % 7) * 0.09;
      const targetX = data.start[offset] * (1 - eased) + data.target[offset] * eased + pointerX * influence;
      const targetY = data.start[offset + 1] * (1 - eased) + data.target[offset + 1] * eased + pointerY * influence;
      const targetZ = data.start[offset + 2] * (1 - eased) + data.target[offset + 2] * eased;
      positions[offset] += (targetX - positions[offset]) * follow;
      positions[offset + 1] += (targetY - positions[offset + 1]) * follow;
      positions[offset + 2] += (targetZ - positions[offset + 2]) * follow;
    }
    attribute.needsUpdate = true;
    instance.rotation.y = THREE.MathUtils.damp(instance.rotation.y, state.pointer.x * 0.045, 2, delta);
    instance.rotation.x = THREE.MathUtils.damp(instance.rotation.x, -state.pointer.y * 0.025, 2, delta);
  });

  return (
    <points ref={points} frustumCulled={false}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[data.start, 3]} />
        <bufferAttribute attach="attributes-color" args={[data.colors, 3]} />
      </bufferGeometry>
      <pointsMaterial size={0.021} sizeAttenuation transparent opacity={0.74} depthWrite={false} vertexColors blending={THREE.AdditiveBlending} />
    </points>
  );
}

function CommandGrid({ compact }: { compact: boolean }) {
  return (
    <group>
      <mesh position={[0, 0, -0.55]}>
        <planeGeometry args={[5.35, 3.05]} />
        <meshBasicMaterial color="#10202d" transparent opacity={0.19} side={THREE.DoubleSide} />
      </mesh>
      {!compact && <gridHelper args={[8, 30, "#28505a", "#183640"]} position={[0, 0, -0.5]} rotation={[Math.PI / 2, 0, 0]} material-transparent material-opacity={0.35} />}
      <mesh position={[0, 0, -0.3]} rotation={[0.12, 0.15, 0]}>
        <torusGeometry args={[2.95, 0.003, 5, 96]} />
        <meshBasicMaterial color="#3dd5c4" transparent opacity={0.45} />
      </mesh>
      <mesh position={[0, 0, -0.31]} rotation={[-0.12, -0.2, 0]}>
        <torusGeometry args={[3.25, 0.002, 5, 96]} />
        <meshBasicMaterial color="#688ca5" transparent opacity={0.28} />
      </mesh>
      <SignalField count={compact ? 260 : 760} />
    </group>
  );
}

export function HeroScene({ compact = false }: { compact?: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(false);

  useEffect(() => {
    const element = host.current;
    if (!element) return;
    const observer = new IntersectionObserver(([entry]) => setActive(entry.isIntersecting && !document.hidden), { rootMargin: "80px" });
    observer.observe(element);
    const onVisibility = () => setActive((current) => current && !document.hidden);
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", onVisibility);
    };
  }, []);

  return (
    <div ref={host} className="hero-scene-host" aria-hidden="true">
      <div className="hero-scene-fallback" />
      <Canvas
        dpr={compact ? 1 : [1, 1.25]}
        frameloop={active ? "always" : "never"}
        camera={{ position: [0, 0, 7.4], fov: 38 }}
        gl={{ alpha: true, antialias: false, powerPreference: "low-power" }}
        style={{ opacity: active ? 1 : 0.86, transition: "opacity 500ms ease" }}
      >
        <ambientLight intensity={0.7} />
        <pointLight position={[-3, 1.5, 2]} intensity={4} color="#37c9b6" distance={10} />
        <pointLight position={[3, -2, -1]} intensity={2.4} color="#486b9c" distance={9} />
        <CommandGrid compact={compact} />
      </Canvas>
    </div>
  );
}
