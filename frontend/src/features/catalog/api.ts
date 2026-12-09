import { ApiError, apiRequest } from "../../api/client";
import type {
  CatalogCategory,
  CatalogModel,
  FilamentEstimate,
} from "./types";

export interface ExportResponse {
  blob: Blob;
  format: "STL" | "OBJ" | "3MF";
  filename: string;
  size: number;
  generatedAt: string;
  resolutionSegments: number;
}

export interface CatalogResponse {
  categories: CatalogCategory[];
  models: CatalogModel[];
}

export const catalogApi = {
  listModels: () => apiRequest<CatalogResponse>("/catalog/models"),
  estimate: (
    modelId: string,
    parameters: Record<string, number | string>,
    material: "PLA" | "PETG",
    infillPercent: number,
  ) =>
    apiRequest<{ model_id: string; estimate: FilamentEstimate }>(
      `/catalog/models/${encodeURIComponent(modelId)}/estimate`,
      {
        method: "POST",
        body: JSON.stringify({ parameters, material, infill_percent: infillPercent }),
      },
    ),
  exportModel: async (
    modelId: string,
    parameters: Record<string, number | string>,
    format: "stl" | "obj" | "3mf",
    printer?: { width_mm: number; depth_mm: number; height_mm: number },
    exportResolution: number = 128,
  ): Promise<ExportResponse> => {
    let response: Response;
    try {
      response = await fetch(
        `/api/exports/models/${encodeURIComponent(modelId)}/${encodeURIComponent(format)}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ parameters, printer, export_resolution: exportResolution }),
        },
      );
    } catch {
      throw new ApiError(
        "Não foi possível conectar ao servidor de geração de modelo.",
        0,
        "network_error",
      );
    }

    if (!response.ok) {
      let body: {
        error?: { code?: string; message?: string; fields?: Record<string, string> };
      };
      try {
        body = await response.json();
      } catch {
        throw new ApiError(
          "O servidor retornou uma resposta inválida durante a geração do modelo.",
          response.status,
          "invalid_response",
        );
      }
      throw new ApiError(
        body.error?.message ?? "Não foi possível gerar o arquivo do modelo.",
        response.status,
        body.error?.code,
        body.error?.fields,
      );
    }

    const blob = await response.blob();
    const filename = response.headers.get("x-hbdv-file-name") ?? `download.${format}`;
    const size = Number(response.headers.get("x-hbdv-file-size")) || blob.size;
    const generatedAt = response.headers.get("x-hbdv-generated-at") ?? new Date().toISOString();
    const resolutionSegments = Number(response.headers.get("x-hbdv-resolution-segments")) || exportResolution;

    return { blob, format: format.toUpperCase() as "STL" | "OBJ" | "3MF", filename, size, generatedAt, resolutionSegments };
  },
};
