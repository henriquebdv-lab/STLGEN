import { useCallback, useEffect, useRef, useState } from "react";
import { io, type Socket } from "socket.io-client";
import type {
  CatalogMesh,
  CatalogParameters,
} from "../../catalog/types";
import type { PreviewParameters, PreviewSocketStatus } from "../types";

interface PreviewAck {
  protocol_version: number;
  request_id: string;
  revision: number;
  status: "accepted" | "rejected";
  message?: string;
}

interface PreviewSocketState {
  status: PreviewSocketStatus;
  acknowledgedRevision: number;
  error: string | null;
  generatedMesh: CatalogMesh | null;
}

interface CatalogPreviewSelection {
  modelId: string;
  parameters: CatalogParameters;
  previewResolution: number | string;
}

interface CatalogMeshEvent {
  protocol_version: number;
  request_id?: string;
  revision?: number;
  model_id?: string;
  status: "accepted" | "rejected";
  message?: string;
  mesh?: CatalogMesh;
}

function createRequestId(): string {
  if (typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

export function usePreviewSocket() {
  const socketRef = useRef<Socket | null>(null);
  const latestParameters = useRef<PreviewParameters | null>(null);
  const latestRequestId = useRef<string | null>(null);
  const revision = useRef(0);
  const legacyTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const catalogTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const catalogSelection = useRef<CatalogPreviewSelection | null>(null);
  const catalogRequestId = useRef<string | null>(null);
  const catalogRevision = useRef(0);
  const [state, setState] = useState<PreviewSocketState>({
    status: "connecting",
    acknowledgedRevision: 0,
    error: null,
    generatedMesh: null,
  });

  const publishLatest = useCallback(() => {
    const socket = socketRef.current;
    const parameters = latestParameters.current;
    if (!socket?.connected || !parameters) return;

    revision.current += 1;
    const requestId = createRequestId();
    latestRequestId.current = requestId;
    socket.emit("preview:parameters", {
      protocol_version: 1,
      request_id: requestId,
      revision: revision.current,
      parameters,
    });
  }, []);

  const publishCatalogPreview = useCallback(() => {
    const socket = socketRef.current;
    const selection = catalogSelection.current;
    if (!socket?.connected || !selection) return;

    catalogRevision.current += 1;
    const requestId = createRequestId();
    catalogRequestId.current = requestId;
    socket.emit("catalog:preview", {
      protocol_version: 1,
      request_id: requestId,
      revision: catalogRevision.current,
      model_id: selection.modelId,
      parameters: selection.parameters,
      preview_resolution: selection.previewResolution,
    });
  }, []);

  useEffect(() => {
    const socket = io("/preview", {
      path: "/api/socket.io",
      withCredentials: true,
      transports: ["websocket", "polling"],
      reconnection: true,
      reconnectionAttempts: Infinity,
      reconnectionDelay: 500,
      reconnectionDelayMax: 5000,
    });
    socketRef.current = socket;

    socket.on("connect", () => {
      setState((current) => ({ ...current, status: "connected", error: null }));
      if (latestParameters.current) publishLatest();
      if (catalogSelection.current) publishCatalogPreview();
    });
    socket.on("disconnect", () => {
      setState((current) => ({
        ...current,
        status: "disconnected",
        error: "Conexão de preview interrompida. A geometria local continua atualizando.",
      }));
    });
    socket.on("connect_error", () => {
      setState((current) => ({
        ...current,
        status: "disconnected",
        error: "Não foi possível conectar ao serviço de preview em tempo real.",
      }));
    });
    socket.on("preview:ack", (ack: PreviewAck) => {
      if (
        ack.request_id !== latestRequestId.current ||
        ack.revision !== revision.current
      ) {
        return;
      }
      if (ack.status === "rejected") {
        setState((current) => ({
          ...current,
          error: ack.message ?? "O servidor recusou os parâmetros do preview.",
        }));
        return;
      }
      setState((current) => ({
        ...current,
        acknowledgedRevision: ack.revision,
        error: null,
      }));
    });
    socket.on("catalog:mesh", (event: CatalogMeshEvent) => {
      if (
        event.request_id !== catalogRequestId.current ||
        event.revision !== catalogRevision.current
      ) {
        return;
      }
      if (event.status === "rejected" || !event.mesh) {
        setState((current) => ({
          ...current,
          generatedMesh: null,
          error: event.message ?? "O servidor recusou a geração do modelo.",
        }));
        return;
      }
      setState((current) => ({
        ...current,
        acknowledgedRevision: event.revision ?? current.acknowledgedRevision,
        generatedMesh: event.mesh ?? null,
        error: null,
      }));
    });

    return () => {
      if (legacyTimer.current) clearTimeout(legacyTimer.current);
      if (catalogTimer.current) clearTimeout(catalogTimer.current);
      socket.removeAllListeners();
      socket.disconnect();
      socketRef.current = null;
    };
  }, [publishCatalogPreview, publishLatest]);

  const updateParameters = useCallback(
    (parameters: PreviewParameters) => {
      latestParameters.current = parameters;
      if (legacyTimer.current) clearTimeout(legacyTimer.current);
      legacyTimer.current = setTimeout(publishLatest, 140);
    },
    [publishLatest],
  );

  const updateCatalogPreview = useCallback(
    (modelId: string, parameters: CatalogParameters, previewResolution: number = 64) => {
      catalogSelection.current = { modelId, parameters, previewResolution };
      setState((current) => ({
        ...current,
        generatedMesh: null,
        error: null,
      }));
      if (catalogTimer.current) clearTimeout(catalogTimer.current);
      catalogTimer.current = setTimeout(publishCatalogPreview, 180);
    },
    [publishCatalogPreview],
  );

  return {
    ...state,
    updateParameters,
    updateCatalogPreview,
    currentRevision: revision.current,
  };
}
