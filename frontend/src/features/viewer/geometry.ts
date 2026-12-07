import {
  CircleGeometry,
  LatheGeometry,
  Path,
  Shape,
  ShapeGeometry,
  Vector2,
} from "three";
import type { BufferGeometry } from "three";
import type { PreviewParameters } from "./types";

export type PreviewSurface = "outer" | "inner" | "rim" | "floor" | "base";

export interface PreviewPart {
  surface: PreviewSurface;
  geometry: BufferGeometry;
}

export function validatePreviewParameters(parameters: PreviewParameters): void {
  const { height, diameter, wallThickness } = parameters;
  if (!Number.isFinite(height) || height < 30 || height > 240) {
    throw new RangeError("A altura deve estar entre 30 e 240 mm.");
  }
  if (!Number.isFinite(diameter) || diameter < 30 || diameter > 180) {
    throw new RangeError("O diâmetro deve estar entre 30 e 180 mm.");
  }
  if (!Number.isFinite(wallThickness) || wallThickness < 0.8 || wallThickness > 8) {
    throw new RangeError("A espessura deve estar entre 0,8 e 8 mm.");
  }
  if (wallThickness * 2 >= diameter) {
    throw new RangeError("A espessura deve ser menor que o raio interno.");
  }
}

export function createPreviewParts(parameters: PreviewParameters): PreviewPart[] {
  validatePreviewParameters(parameters);

  const { height, diameter, wallThickness } = parameters;
  const outerRadius = diameter / 2;
  const innerRadius = outerRadius - wallThickness;
  const segments = 96;

  const outer = new LatheGeometry(
    [new Vector2(outerRadius, 0), new Vector2(outerRadius, height)],
    segments,
  );
  const inner = new LatheGeometry(
    [new Vector2(innerRadius, height), new Vector2(innerRadius, wallThickness)],
    segments,
  );

  const rimShape = new Shape();
  rimShape.absarc(0, 0, outerRadius, 0, Math.PI * 2, false);
  const opening = new Path();
  opening.absarc(0, 0, innerRadius, 0, Math.PI * 2, true);
  rimShape.holes.push(opening);
  const rim = new ShapeGeometry(rimShape, segments);
  rim.rotateX(-Math.PI / 2);
  rim.translate(0, height, 0);

  const floor = new CircleGeometry(innerRadius, segments);
  floor.rotateX(-Math.PI / 2);
  floor.translate(0, wallThickness, 0);

  const base = new CircleGeometry(outerRadius, segments);
  base.rotateX(-Math.PI / 2);

  return [
    { surface: "outer", geometry: outer },
    { surface: "inner", geometry: inner },
    { surface: "rim", geometry: rim },
    { surface: "floor", geometry: floor },
    { surface: "base", geometry: base },
  ];
}
