import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { catalogApi } from "../catalog/api";
import { useAuth } from "../auth/auth-context";
import ViewerCanvas, { type OrbitControlsHandle } from "./ViewerCanvas";
import ViewerControls, { type CatalogSelection } from "./ViewerControls";
import { usePreviewSocket } from "./websocket/usePreviewSocket";
import type { CatalogParameters } from "../catalog/types";
import type { PrinterSelection } from "../printers/PrinterPanel";
import {
  DEFAULT_PREVIEW_PARAMETERS,
  type PreviewParameters,
} from "./types";

function Icon({
  name,
}: {
  name: "zoom-in" | "zoom-out" | "reset" | "back";
}) {
  const paths = {
    "zoom-in": (
      <>
        <circle cx="10.8" cy="10.8" r="6.3" />
        <path d="m16 16 4.5 4.5M10.8 7.8v6M7.8 10.8h6" />
      </>
    ),
    "zoom-out": (
      <>
        <circle cx="10.8" cy="10.8" r="6.3" />
        <path d="m16 16 4.5 4.5M7.8 10.8h6" />
      </>
    ),
    reset: (
      <>
        <path d="M3.5 11a8 8 0 1 0 2.2-5.5L3.5 8" />
        <path d="M3.5 3.8V8h4.2" />
      </>
    ),
    back: <path d="m14.5 5-7 7 7 7" />,
  };

  return (
    <svg
      aria-hidden="true"
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {paths[name]}
    </svg>
  );
}

export default function StudioViewerPage() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const [parameters, setParameters] = useState<PreviewParameters>(
    DEFAULT_PREVIEW_PARAMETERS,
  );
  const [selection, setSelection] = useState<CatalogSelection | null>(null);
  const [wireframe, setWireframe] = useState(false);
  const controlsRef = useRef<OrbitControlsHandle | null>(null);
  const attachControls = useCallback((controls: OrbitControlsHandle | null) => {
    controlsRef.current = controls;
  }, []);
  const [cameraRevision, setCameraRevision] = useState(0);
  const socket = usePreviewSocket();
  const [logoutError, setLogoutError] = useState("");
  const [loggingOut, setLoggingOut] = useState(false);
  const [isDownloadingStl, setIsDownloadingStl] = useState(false);
  const [stlDownloadError, setStlDownloadError] = useState<string | null>(null);
  const [selectedPrinter, setSelectedPrinter] = useState<PrinterSelection | null>(null);
  const [showEnvelope, setShowEnvelope] = useState(false);
  const [exportState, setExportState] = useState<{ active: string | null; error: string | null; success: string | null }>({ active: null, error: null, success: null });
  const [previewResolution, setPreviewResolution] = useState<number>(64);
  const [exportResolution, setExportResolution] = useState<number>(128);

  const updateSelection = useCallback((nextSelection: CatalogSelection) => {
    setSelection(nextSelection);
    const values: CatalogParameters = nextSelection.parameters;
    const height = Number(values.height ?? 110);
    const diameter = Number(
      values.diameter ?? values.topDiameter ?? values.width ?? values.depth ?? 72,
    );
    const wallThickness = Number(
      values.wallThickness ?? values.thickness ?? 2,
    );
    setParameters({
      height: Math.min(240, Math.max(30, height)),
      diameter: Math.min(180, Math.max(30, diameter)),
      wallThickness: Math.min(8, Math.max(0.8, wallThickness)),
    });
  }, []);

  useEffect(() => {
    if (selection) {
      socket.updateCatalogPreview(selection.model.id, selection.parameters, previewResolution);
    }
  }, [selection, socket.updateCatalogPreview, previewResolution]);

  function zoom(factor: number) {
    const controls = controlsRef.current;
    if (!controls) return;
    if (factor < 1) controls.dollyIn(1 / factor);
    else controls.dollyOut(factor);
    controls.update();
  }

  async function handleSignOut() {
    setLogoutError("");
    setLoggingOut(true);
    try {
      await signOut();
      navigate("/login", { replace: true });
    } catch {
      setLogoutError("Não foi possível encerrar a sessão. Tente novamente.");
    } finally {
      setLoggingOut(false);
    }
  }

  async function handleDownloadStl() {
    if (!selection || isDownloadingStl) return;
    setStlDownloadError(null);
    setIsDownloadingStl(true);
    try {
      const exportResponse = await catalogApi.exportModel(
        selection.model.id,
        selection.parameters,
        "stl",
        selectedPrinter ?? undefined,
        exportResolution,
      );
      const objectUrl = URL.createObjectURL(exportResponse.blob);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = exportResponse.filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
    } catch (cause: unknown) {
      setStlDownloadError(
        cause instanceof Error
          ? cause.message
          : "Não foi possível gerar o arquivo STL.",
      );
    } finally {
      setIsDownloadingStl(false);
    }
  }

  const handleExport = async (format: "stl" | "obj" | "3mf") => {
    if (!selection || exportState.active) return;
    setExportState({ active: format, error: null, success: null });
    try {
      const exportResponse = await catalogApi.exportModel(
        selection.model.id,
        selection.parameters,
        format,
        selectedPrinter ?? undefined,
        exportResolution,
      );
      const blob = exportResponse.blob;
      const objectUrl = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = exportResponse.filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
      const sizeKb = exportResponse.size / 1024;
      setExportState({
        active: null,
        error: null,
        success: `${exportResponse.format} gerado com sucesso · ${sizeKb >= 1024 ? `${(sizeKb / 1024).toFixed(2)} MB` : `${sizeKb.toFixed(1)} KB`}`,
      });
    } catch (cause) {
      setExportState({
        active: null,
        error: cause instanceof Error ? cause.message : "Não foi possível exportar o modelo.",
        success: null,
      });
    }
  };

  const socketLabel =
    socket.status === "connected"
      ? socket.generatedMesh
        ? "Modelo CAD sincronizado"
        : selection
          ? "Gerando geometria CAD…"
          : "Canal conectado"
      : socket.status === "connecting"
        ? "Conectando ao gerador CAD…"
        : "Gerador CAD desconectado";

  return (
    <main className="studio-viewer-page">
      <header className="studio-topbar">
        <div className="studio-topbar-left">
          <Link to="/account" className="studio-back-link" aria-label="Voltar à conta">
            <Icon name="back" />
          </Link>
          <span className="studio-brand-mark">H</span>
          <div className="studio-brand-copy">
            <strong>HBDV</strong>
            <span>3D STUDIO</span>
          </div>
          <span className="studio-header-divider" />
          <div className="studio-page-title">
            <strong>Visualizador 3D</strong>
            <span>Preview paramétrico</span>
          </div>
        </div>
        <div className="studio-topbar-right">
          <span className={`connection-indicator connection-${socket.status}`}>
            <i />
            {socketLabel}
          </span>
          <span className="studio-user-email">{user?.email}</span>
          <button type="button" className="studio-signout" onClick={() => void handleSignOut()} disabled={loggingOut}>
            {loggingOut ? "Saindo…" : "Sair"}
          </button>
        </div>
      </header>

      <section className="studio-workspace">
        <ViewerControls
          onSelectionChange={updateSelection}
          wireframe={wireframe}
          onWireframeChange={setWireframe}
          onDownloadStl={() => void handleDownloadStl()}
          isDownloadingStl={isDownloadingStl}
          stlDownloadError={stlDownloadError}
          catalogMesh={socket.generatedMesh}
          onPrinterChange={setSelectedPrinter}
          showEnvelope={showEnvelope}
          onEnvelopeChange={setShowEnvelope}
          onExport={(format) => void handleExport(format)}
          exportState={exportState}
          previewResolution={previewResolution}
          onPreviewResolutionChange={setPreviewResolution}
          exportResolution={exportResolution}
          onExportResolutionChange={setExportResolution}
        />

        <section className="viewer-stage" aria-label="Visualizador tridimensional">
          {logoutError && (
            <p className="viewer-inline-warning" role="alert">
              {logoutError}
            </p>
          )}
          <div className="viewer-stage-heading">
            <div>
              <span className="viewer-section-label">ÁREA DE TRABALHO</span>
              <h1>Preview interativo</h1>
            </div>
            <span className="viewer-grid-badge">
              <span /> Grade em mm
            </span>
          </div>

          <div className="viewer-canvas-frame">
            <ViewerCanvas
              key={cameraRevision}
              parameters={parameters}
              wireframe={wireframe}
              catalogMode={selection !== null}
              catalogMesh={socket.generatedMesh}
              printerEnvelope={selectedPrinter}
              showEnvelope={showEnvelope}
              controlsRef={attachControls}
            />
            {selection && !socket.generatedMesh && socket.status === "connected" && !socket.error && (
              <div className="viewer-generation-overlay" role="status">
                Gerando {selection.model.name} com CadQuery…
              </div>
            )}
            <div className="viewer-toolbar" aria-label="Controles da câmera">
              <button
                type="button"
                aria-label="Aproximar"
                title="Aproximar"
                onClick={() => zoom(0.82)}
              >
                <Icon name="zoom-in" />
              </button>
              <button
                type="button"
                aria-label="Afastar"
                title="Afastar"
                onClick={() => zoom(1.22)}
              >
                <Icon name="zoom-out" />
              </button>
              <span />
              <button
                type="button"
                aria-label="Redefinir câmera"
                title="Redefinir câmera"
                onClick={() => setCameraRevision((value) => value + 1)}
              >
                <Icon name="reset" />
              </button>
            </div>
            <div className="viewer-canvas-hint">
              Arraste para orbitar <span>·</span> Scroll para zoom <span>·</span> Botão direito para mover
            </div>
          </div>

          <div className="viewer-status-bar">
            <span>
              <i className={socket.status === "connected" ? "status-dot status-online" : "status-dot"} />
              {socketLabel}
            </span>
            <span>
              {selection
                ? `${selection.model.name} · ${socket.generatedMesh?.volume_mm3.toFixed(0) ?? "—"} mm³`
                : `${parameters.diameter} × ${parameters.height} mm`}
            </span>
          </div>
          {socket.error && (
            <p className="viewer-inline-warning" role="status">
              {socket.error} O modelo continua sendo atualizado localmente.
            </p>
          )}
          <p className="viewer-disclaimer">
            A geometria deste modelo é gerada no backend com CadQuery e enviada ao
            visualizador em tempo real. Os parâmetros são validados antes da geração.
          </p>
        </section>
      </section>
    </main>
  );
}
