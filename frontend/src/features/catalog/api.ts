import { ApiError, apiRequest } from "../../api/client";
import type {
  CatalogCategory,
  CatalogModel,
  FilamentEstimate,
} from "./types";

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
  generateStl: async (
    modelId: string,
    parameters: Record<string, number | string>,
  ): Promise<Blob> => {
    let response: Response;
    try {
      response = await fetch(
        `/api/catalog/models/${encodeURIComponent(modelId)}/stl`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ parameters }),
        },
      );
    } catch {
      throw new ApiError(
        "Não foi possível conectar ao servidor de geração STL.",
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
          "O servidor retornou uma resposta inválida durante a geração STL.",
          response.status,
          "invalid_response",
        );
      }
      throw new ApiError(
        body.error?.message ?? "Não foi possível gerar o arquivo STL.",
        response.status,
        body.error?.code,
        body.error?.fields,
      );
    }

    return response.blob();
  },
};
