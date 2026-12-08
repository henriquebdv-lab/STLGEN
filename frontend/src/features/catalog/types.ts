export type CatalogParameterValue = number | string;
export type CatalogParameters = Record<string, CatalogParameterValue>;

export interface CatalogParameterSpec {
  id: string;
  label: string;
  kind: "number" | "integer" | "text" | "choice";
  default: CatalogParameterValue;
  minimum?: number;
  maximum?: number;
  step?: number;
  unit?: string;
  options?: string[];
  max_length?: number;
}

export interface CatalogModel {
  id: string;
  category: string;
  category_label: string;
  name: string;
  description: string;
  parameters: CatalogParameterSpec[];
}

export interface CatalogCategory {
  id: string;
  name: string;
  models: CatalogModel[];
}

export interface CatalogMesh {
  vertices: [number, number, number][];
  triangles: [number, number, number][];
  volume_mm3: number;
  width_mm?: number;
  depth_mm?: number;
  height_mm?: number;
}

export interface FilamentEstimate {
  material: "PLA" | "PETG";
  density_g_cm3: number;
  infill_percent: number;
  source_volume_mm3: number;
  effective_volume_mm3: number;
  weight_g: number;
  filament_length_m: number;
  filament_diameter_mm: number;
  estimate_method: "geometric-hypothesis";
}
