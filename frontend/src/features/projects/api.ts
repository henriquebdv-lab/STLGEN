import { apiRequest } from "../../api/client";

export interface StudioProject {
  id: number;
  name: string;
  model_id: string;
  parameters: Record<string, number | string>;
  style: string | null;
  texture: string | null;
  pattern: string | null;
  fixture: Record<string, number | string>; 
  printer_id: number | null;
  preview_resolution: number;
  export_resolution: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectVersion {
  id: number;
  version: number;
  name: string;
  snapshot: Record<string, unknown>;
  created_at: string;
}

export const projectsApi = {
  list: () => apiRequest<{ projects: StudioProject[] }>("/projects"),
  get: (id: number) => apiRequest<{ project: StudioProject }>(`/projects/${id}`),
  create: (project: Omit<StudioProject, "id" | "created_at" | "updated_at">) =>
    apiRequest<{ project: StudioProject }>("/projects", { method: "POST", body: JSON.stringify(project) }),
  update: (id: number, project: Omit<StudioProject, "id" | "created_at" | "updated_at">) =>
    apiRequest<{ project: StudioProject }>(`/projects/${id}`, { method: "PUT", body: JSON.stringify(project) }),
  duplicate: (id: number) => apiRequest<{ project: StudioProject }>(`/projects/${id}/duplicate`, { method: "POST", body: "{}" }),
  remove: (id: number) => apiRequest<{ message: string }>(`/projects/${id}`, { method: "DELETE", body: "{}" }),
  versions: (id: number) => apiRequest<{ versions: ProjectVersion[] }>(`/projects/${id}/versions`),
  restore: (id: number, version: number) => apiRequest<{ project: StudioProject }>(`/projects/${id}/versions/${version}/restore`, { method: "POST", body: "{}" }),
};

export const presetsApi = {
  list: () => apiRequest<{ presets: Array<{ id: number; name: string; model_id: string; parameters: Record<string, number | string>; fixture: Record<string, number | string>; printer_id: number | null }> }>("/presets"),
  create: (preset: { name: string; model_id: string; parameters: Record<string, number | string>; fixture: Record<string, number | string>; printer_id: number | null }) =>
    apiRequest<{ preset: unknown }>("/presets", { method: "POST", body: JSON.stringify(preset) }),
  remove: (id: number) => apiRequest<{ message: string }>(`/presets/${id}`, { method: "DELETE", body: "{}" }),
};
