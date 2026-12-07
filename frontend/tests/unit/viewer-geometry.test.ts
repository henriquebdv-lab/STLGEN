import { describe, expect, it } from "vitest";
import { Box3, Vector3 } from "three";
import {
  createPreviewParts,
  validatePreviewParameters,
} from "../../src/features/viewer/geometry";
import type { PreviewParameters } from "../../src/features/viewer/types";

const parameters: PreviewParameters = {
  height: 110,
  diameter: 72,
  wallThickness: 2,
};

describe("preview geometry", () => {
  it("creates a closed-wall reference vessel with the expected dimensions", () => {
    const parts = createPreviewParts(parameters);

    expect(parts.map((part) => part.surface)).toEqual([
      "outer",
      "inner",
      "rim",
      "floor",
      "base",
    ]);

    const bounds = new Box3();
    for (const part of parts) {
      part.geometry.computeBoundingBox();
      bounds.union(part.geometry.boundingBox!);
    }

    expect(bounds.min.y).toBeCloseTo(0);
    expect(bounds.max.y).toBeCloseTo(parameters.height);
    expect(bounds.getSize(new Vector3()).x).toBeCloseTo(parameters.diameter, 0);
    parts.forEach((part) => part.geometry.dispose());
  });

  it("rejects wall thickness above the supported range", () => {
    expect(() =>
      validatePreviewParameters({
        ...parameters,
        wallThickness: 8.2,
      }),
    ).toThrow(/espessura/i);
  });

  it("rejects non-finite dimensions", () => {
    expect(() =>
      validatePreviewParameters({ ...parameters, height: Number.NaN }),
    ).toThrow(/altura/i);
  });
});
