import { OrbitControls } from "@react-three/drei";
import { Canvas } from "@react-three/fiber";
import { Suspense, useEffect, useMemo } from "react";
import { BufferGeometry, Color, DoubleSide, Float32BufferAttribute, FrontSide } from "three";
import type { ComponentRef, Ref } from "react";
import { createPreviewParts, type PreviewPart, type PreviewSurface } from "./geometry";
import type { CatalogMesh } from "../catalog/types";
import type { PreviewParameters } from "./types";

export type OrbitControlsHandle = ComponentRef<typeof OrbitControls>;

const SURFACE_COLORS: Record<PreviewSurface, string> = {
  outer: "#e57c58",
  inner: "#a9503d",
  rim: "#f29a70",
  floor: "#c96348",
  base: "#b95a44",
};

function PreviewModel({
  parameters,
  wireframe,
  catalogMode,
  catalogMesh,
}: {
  parameters: PreviewParameters;
  wireframe: boolean;
  catalogMode: boolean;
  catalogMesh: CatalogMesh | null;
}) {
  const parts = useMemo(
    () => (catalogMode ? [] : createPreviewParts(parameters)),
    [catalogMode, parameters.height, parameters.diameter, parameters.wallThickness],
  );
  const generatedGeometry = useMemo(() => {
    if (!catalogMesh) return null;
    const geometry = new BufferGeometry();
    const positions = catalogMesh.vertices.flatMap(([x, y, z]) => [x, z, -y]);
    geometry.setAttribute("position", new Float32BufferAttribute(positions, 3));
    geometry.setIndex(catalogMesh.triangles.flatMap((triangle) => [...triangle]));
    geometry.computeVertexNormals();
    geometry.computeBoundingSphere();
    return geometry;
  }, [catalogMesh]);

  useEffect(
    () => () => {
      parts.forEach(({ geometry }) => geometry.dispose());
      generatedGeometry?.dispose();
    },
    [generatedGeometry, parts],
  );

  return (
    <group position={[0, 0.4, 0]}>
      {generatedGeometry ? (
        <mesh geometry={generatedGeometry} castShadow receiveShadow>
          <meshStandardMaterial
            color={SURFACE_COLORS.outer}
            roughness={0.43}
            metalness={0.02}
            wireframe={wireframe}
            side={DoubleSide}
          />
        </mesh>
      ) : null}
      {!catalogMode && parts.map(({ surface, geometry }: PreviewPart) => (
        <mesh key={surface} geometry={geometry} castShadow receiveShadow>
          <meshStandardMaterial
            color={SURFACE_COLORS[surface]}
            roughness={0.43}
            metalness={0.02}
            wireframe={wireframe}
            side={surface === "inner" ? DoubleSide : FrontSide}
          />
        </mesh>
      ))}
    </group>
  );
}

function Scene({
  parameters,
  wireframe,
  catalogMode,
  catalogMesh,
  printerEnvelope,
  showEnvelope,
  controlsRef,
}: {
  parameters: PreviewParameters;
  wireframe: boolean;
  catalogMode: boolean;
  catalogMesh: CatalogMesh | null;
  printerEnvelope: { width_mm: number; depth_mm: number; height_mm: number } | null;
  showEnvelope: boolean;
  controlsRef: Ref<OrbitControlsHandle>;
}) {
  const gridSize = Math.max(parameters.height, parameters.diameter) * 2.8;

  return (
    <>
      <color attach="background" args={["#f2f4f6"]} />
      <hemisphereLight args={[new Color("#ffffff"), new Color("#bbc4d0"), 2.1]} />
      <ambientLight intensity={0.5} />
      <directionalLight
        position={[110, 150, 100]}
        intensity={2.2}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-150}
        shadow-camera-right={150}
        shadow-camera-top={180}
        shadow-camera-bottom={-80}
      />
      <directionalLight position={[-90, 75, -100]} intensity={0.8} color="#c7dcff" />
      <gridHelper
        args={[gridSize, 28, "#a9b5c3", "#d7dce2"]}
        position={[0, 0, 0]}
      />
      <Suspense fallback={null}>
        <PreviewModel
          parameters={parameters}
          wireframe={wireframe}
          catalogMode={catalogMode}
          catalogMesh={catalogMesh}
        />
      </Suspense>
      {showEnvelope && printerEnvelope && (
        <mesh position={[0, printerEnvelope.height_mm / 2, 0]}>
          <boxGeometry args={[printerEnvelope.width_mm, printerEnvelope.height_mm, printerEnvelope.depth_mm]} />
          <meshBasicMaterial color="#4c79b8" transparent opacity={0.12} depthWrite={false} wireframe />
        </mesh>
      )}
      <OrbitControls
        ref={controlsRef}
        makeDefault
        enableDamping
        dampingFactor={0.08}
        enablePan
        enableZoom
        minDistance={Math.max(parameters.diameter * 0.65, 18)}
        maxDistance={Math.max(parameters.height, parameters.diameter) * 8}
        minPolarAngle={0.15}
        maxPolarAngle={Math.PI * 0.49}
        target={[0, parameters.height / 2, 0]}
      />
    </>
  );
}

export default function ViewerCanvas({
  parameters,
  wireframe,
  catalogMode,
  catalogMesh,
  printerEnvelope,
  showEnvelope,
  controlsRef,
}: {
  parameters: PreviewParameters;
  wireframe: boolean;
  catalogMode: boolean;
  catalogMesh: CatalogMesh | null;
  printerEnvelope: { width_mm: number; depth_mm: number; height_mm: number } | null;
  showEnvelope: boolean;
  controlsRef: Ref<OrbitControlsHandle>;
}) {
  const cameraPosition: [number, number, number] = [
    parameters.diameter * 1.9,
    parameters.height * 1.08,
    parameters.diameter * 2.2,
  ];

  return (
    <Canvas
      shadows
      dpr={[1, 1.75]}
      camera={{
        position: cameraPosition,
        fov: 40,
        near: 0.1,
        far: 2000,
      }}
      gl={{
        antialias: true,
        alpha: false,
        powerPreference: "high-performance",
      }}
      onCreated={({ gl }) => {
        gl.setClearColor("#f2f4f6");
      }}
    >
      <Scene
        parameters={parameters}
        wireframe={wireframe}
        catalogMode={catalogMode}
        catalogMesh={catalogMesh}
        printerEnvelope={printerEnvelope}
        showEnvelope={showEnvelope}
        controlsRef={controlsRef}
      />
    </Canvas>
  );
}
