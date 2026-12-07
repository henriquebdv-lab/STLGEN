export interface StudioUser {
  id: number;
  name: string;
  email: string;
}

interface ApiErrorBody {
  error?: {
    code?: string;
    message?: string;
    fields?: Record<string, string>;
  };
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly fields: Record<string, string>;

  constructor(
    message: string,
    status: number,
    code = "request_failed",
    fields: Record<string, string> = {},
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.fields = fields;
  }
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      ...init,
      headers,
      credentials: "include",
    });
  } catch {
    throw new ApiError(
      "Não foi possível conectar ao servidor. Verifique se a API está em execução.",
      0,
      "network_error",
    );
  }

  let body: unknown;
  try {
    body = await response.json();
  } catch {
    throw new ApiError(
      "O servidor retornou uma resposta inválida.",
      response.status,
      "invalid_response",
    );
  }
  if (!response.ok) {
    const error = body as ApiErrorBody;
    throw new ApiError(
      error.error?.message ?? "Não foi possível concluir a solicitação.",
      response.status,
      error.error?.code,
      error.error?.fields,
    );
  }

  return body as T;
}

export const authApi = {
  me: () => apiRequest<{ user: StudioUser }>("/auth/me"),
  login: (email: string, password: string) =>
    apiRequest<{ user: StudioUser }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  register: (name: string, email: string, password: string) =>
    apiRequest<{ user: StudioUser }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    }),
  logout: () =>
    apiRequest<{ message: string }>("/auth/logout", { method: "POST", body: "{}" }),
  requestPasswordReset: (email: string) =>
    apiRequest<{ message: string }>("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),
  resetPassword: (token: string, password: string) =>
    apiRequest<{ message: string }>("/auth/reset-password", {
      method: "POST",
      body: JSON.stringify({ token, password }),
    }),
};
