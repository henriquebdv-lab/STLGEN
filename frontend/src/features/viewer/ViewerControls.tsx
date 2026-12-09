import { useEffect, useMemo, useState } from "react";
import { catalogApi } from "../catalog/api";
import ContainersCategory from "../catalog/categories/ContainersCategory";
import CustomCategory from "../catalog/categories/CustomCategory";
import DeskAccessoriesCategory from "../catalog/categories/DeskAccessoriesCategory";
import LampsCategory from "../catalog/categories/LampsCategory";
import OrganizersCategory from "../catalog/categories/OrganizersCategory";
import SupportsCategory from "../catalog/categories/SupportsCategory";
import TraysCategory from "../catalog/categories/TraysCategory";
import VasesCategory from "../catalog/categories/VasesCategory";
import PrinterPanel, { type PrinterSelection } from "../printers/PrinterPanel";
import type {
  CatalogCategory,
  CatalogModel,
  CatalogMesh,
  CatalogParameters,
  FilamentEstimate,
} from "../catalog/types";

export interface CatalogSelection {
  model: CatalogModel;
  parameters: CatalogParameters;
}

const CATEGORY_EDITORS = {
  containers: ContainersCategory,
  custom: CustomCategory,
  desk_accessories: DeskAccessoriesCategory,
  lamps: LampsCategory,
  organizers: OrganizersCategory,
  supports: SupportsCategory,
  trays: TraysCategory,
  vases: VasesCategory,
};

function defaultsFor(model: CatalogModel): CatalogParameters {
  return Object.fromEntries(
    model.parameters.map((parameter) => [parameter.id, parameter.default]),
  );
}

export default function ViewerControls({
  onSelectionChange,
  wireframe,
  onWireframeChange,
  onDownloadStl,
  isDownloadingStl,
  stlDownloadError,
  catalogMesh,
  onPrinterChange,
  showEnvelope,
  onEnvelopeChange,
  onExport,
  exportState,
  previewResolution,
  onPreviewResolutionChange,
  exportResolution,
  onExportResolutionChange,
}: {
  onSelectionChange: (selection: CatalogSelection) => void;
  wireframe: boolean;
  onWireframeChange: (value: boolean) => void;
  onDownloadStl: () => void;
  isDownloadingStl: boolean;
  stlDownloadError: string | null;
  catalogMesh: CatalogMesh | null;
  onPrinterChange: (printer: PrinterSelection) => void;
  showEnvelope: boolean;
  onEnvelopeChange: (value: boolean) => void;
  onExport: (format: "stl" | "obj" | "3mf") => void;
  exportState: { active: string | null; error: string | null; success: string | null };
  previewResolution: number;
  onPreviewResolutionChange: (value: number) => void;
  exportResolution: number;
  onExportResolutionChange: (value: number) => void;
}) {
  const [categories, setCategories] = useState<CatalogCategory[]>([]);
  const [selection, setSelection] = useState<CatalogSelection | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [material, setMaterial] = useState<"PLA" | "PETG">("PLA");
  const [infillPercent, setInfillPercent] = useState(20);
  const [estimate, setEstimate] = useState<FilamentEstimate | null>(null);
  const [estimateError, setEstimateError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    catalogApi
      .listModels()
      .then((response) => {
        if (!active) return;
        if (response.categories.length === 0 || response.models.length === 0) {
          setError("O catálogo não contém modelos disponíveis.");
          return;
        }
        setCategories(response.categories);
        const firstModel = response.models[0];
        setSelection({ model: firstModel, parameters: defaultsFor(firstModel) });
      })
      .catch((cause: unknown) => {
        if (!active) return;
        setError(
          cause instanceof Error
            ? cause.message
            : "Não foi possível carregar o catálogo paramétrico.",
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (selection) onSelectionChange(selection);
  }, [onSelectionChange, selection]);

  useEffect(() => {
    if (!selection) return;
    let active = true;
    setEstimateError(null);
    const timer = window.setTimeout(() => {
      catalogApi
        .estimate(selection.model.id, selection.parameters, material, infillPercent)
        .then((response) => {
          if (active) setEstimate(response.estimate);
        })
        .catch((cause: unknown) => {
          if (!active) return;
          setEstimate(null);
          setEstimateError(
            cause instanceof Error
              ? cause.message
              : "Não foi possível calcular a estimativa.",
          );
        });
    }, 250);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [selection, material, infillPercent]);

  const selectedCategory = useMemo(
    () => categories.find((category) => category.id === selection?.model.category),
    [categories, selection?.model.category],
  );
  const CategoryEditor = selection
    ? CATEGORY_EDITORS[selection.model.category as keyof typeof CATEGORY_EDITORS]
    : null;

  function chooseCategory(categoryId: string) {
    const category = categories.find((item) => item.id === categoryId);
    const model = category?.models[0];
    if (model) setSelection({ model, parameters: defaultsFor(model) });
  }

  function chooseModel(modelId: string) {
    const model = selectedCategory?.models.find((item) => item.id === modelId);
    if (model) setSelection({ model, parameters: defaultsFor(model) });
  }

  return (
    <aside className="viewer-panel catalog-panel">
      <div className="viewer-panel-heading">
        <span className="viewer-section-label">BIBLIOTECA PARAMÉTRICA</span>
        <span
          className={`viewer-live-dot${selection ? "" : " viewer-live-dot-pending"}`}
          aria-label={selection ? "Modelo selecionado" : "Carregando catálogo"}
        />
      </div>
      <h2>Escolha um modelo</h2>
      <p className="viewer-panel-description">
        Selecione uma família e ajuste os parâmetros para gerar a geometria CAD.
      </p>

      {loading && <p className="catalog-state">Carregando modelos paramétricos…</p>}
      {error && (
        <p className="viewer-inline-warning" role="alert">
          {error}
        </p>
      )}

      {!loading && !error && selection && selectedCategory && (
        <>
          <label className="catalog-field" htmlFor="catalog-category">
            <span>Categoria</span>
            <select
              id="catalog-category"
              className="input-control"
              value={selectedCategory.id}
              onChange={(event) => chooseCategory(event.currentTarget.value)}
            >
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>

          <label className="catalog-field" htmlFor="catalog-model">
            <span>Modelo</span>
            <select
              id="catalog-model"
              className="input-control"
              value={selection.model.id}
              onChange={(event) => chooseModel(event.currentTarget.value)}
            >
              {selectedCategory.models.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
          </label>

          <p className="catalog-model-description">{selection.model.description}</p>
          <div className="viewer-divider" />
          {CategoryEditor ? (
            <CategoryEditor
              model={selection.model}
              parameters={selection.parameters}
              onChange={(parameters) =>
                setSelection((current) =>
                  current ? { ...current, parameters } : current,
                )
              }
            />
          ) : (
            <p className="viewer-inline-warning" role="alert">
              Esta categoria não possui um editor registrado.
            </p>
          )}
        </>
      )}

      <div className="viewer-divider" />
      <div className="resolution-controls">
        <label className="catalog-field" htmlFor="preview-resolution">
          <span>Preview Resolution</span>
          <select
            id="preview-resolution"
            className="input-control"
            value={previewResolution}
            onChange={(event) => onPreviewResolutionChange(Number(event.currentTarget.value))}
          >
            <option value={16}>Muito Baixa — 16</option>
            <option value={32}>Baixa — 32</option>
            <option value={64}>Média — 64</option>
            <option value={128}>Alta — 128</option>
            <option value={256}>Muito Alta — 256</option>
            <option value={512}>Ultra — 512</option>
          </select>
        </label>
        <label className="catalog-field" htmlFor="export-resolution">
          <span>Export Resolution</span>
          <select
            id="export-resolution"
            className="input-control"
            value={exportResolution}
            onChange={(event) => onExportResolutionChange(Number(event.currentTarget.value))}
          >
            <option value={16}>Muito Baixa — 16</option>
            <option value={32}>Baixa — 32</option>
            <option value={64}>Média — 64</option>
            <option value={128}>Alta — 128</option>
            <option value={256}>Muito Alta — 256</option>
            <option value={512}>Ultra — 512</option>
          </select>
        </label>
      </div>
      {(previewResolution >= 256 || exportResolution >= 256) && (
        <p className="viewer-inline-warning" role="alert">
          Alta resolução pode aumentar significativamente o tempo de geração, memória e tamanho dos arquivos.
        </p>
      )}
      <div className="catalog-estimate-controls">
        <label className="catalog-field" htmlFor="filament-material">
          <span>Material</span>
          <select
            id="filament-material"
            className="input-control"
            value={material}
            onChange={(event) => setMaterial(event.currentTarget.value as "PLA" | "PETG")}
          >
            <option value="PLA">PLA</option>
            <option value="PETG">PETG</option>
          </select>
        </label>
        <label className="catalog-field" htmlFor="infill-percent">
          <span>Preenchimento</span>
          <input
            id="infill-percent"
            className="input-control"
            type="number"
            min="0"
            max="100"
            step="5"
            value={infillPercent}
            onChange={(event) => {
              const value = Number(event.currentTarget.value);
              setInfillPercent(Number.isFinite(value) ? Math.min(100, Math.max(0, value)) : 0);
            }}
          />
        </label>
      </div>
      {estimateError && <p className="viewer-inline-warning" role="alert">{estimateError}</p>}
      {estimate && (
        <div className="catalog-estimate-card" aria-live="polite">
          <span className="viewer-section-label">ESTIMATIVA GEOMÉTRICA</span>
          <strong>{estimate.weight_g.toFixed(1)} g</strong>
          <div>
            <span>{estimate.filament_length_m.toFixed(2)} m de filamento</span>
          </div>
          <small>{estimate.material} · densidade {estimate.density_g_cm3.toFixed(2)} g/cm³ · {estimate.infill_percent}% preenchimento</small>
        </div>
      )}
      <label className="viewer-toggle-row">
        <span>
          <strong>Wireframe</strong>
          <small>Inspecionar a malha do modelo CAD</small>
        </span>
        <input
          type="checkbox"
          checked={wireframe}
          onChange={(event) => onWireframeChange(event.currentTarget.checked)}
        />
      </label>
      {stlDownloadError && (
        <p className="viewer-inline-warning" role="alert">
          {stlDownloadError}
        </p>
      )}
      <button
        className="button-primary catalog-download-button"
        type="button"
        onClick={onDownloadStl}
        disabled={!selection || isDownloadingStl}
      >
        {isDownloadingStl ? "Gerando STL…" : "Gerar e baixar STL"}
      </button>

      <div className="viewer-divider" />
      <PrinterPanel
        onPrinterChange={onPrinterChange}
        showEnvelope={showEnvelope}
        onEnvelopeChange={onEnvelopeChange}
        onExport={onExport}
        exportState={exportState}
        mesh={catalogMesh}
      />
    </aside>
  );
}
