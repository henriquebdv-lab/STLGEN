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
import type {
  CatalogCategory,
  CatalogModel,
  CatalogParameters,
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
}: {
  onSelectionChange: (selection: CatalogSelection) => void;
  wireframe: boolean;
  onWireframeChange: (value: boolean) => void;
  onDownloadStl: () => void;
  isDownloadingStl: boolean;
  stlDownloadError: string | null;
}) {
  const [categories, setCategories] = useState<CatalogCategory[]>([]);
  const [selection, setSelection] = useState<CatalogSelection | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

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
    </aside>
  );
}
