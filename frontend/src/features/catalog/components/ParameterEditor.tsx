import type { CatalogModel, CatalogParameters } from "../types";
import { DESIGN_PATTERNS, DESIGN_SHAPES, DESIGN_STYLES, DESIGN_TEXTURES } from "../../design/designCatalog";

export interface CategoryEditorProps {
  model: CatalogModel;
  parameters: CatalogParameters;
  onChange: (parameters: CatalogParameters) => void;
}

export default function ParameterEditor({
  model,
  parameters,
  onChange,
}: CategoryEditorProps) {
  function update(id: string, value: string | number) {
    onChange({ ...parameters, [id]: value });
  }

  return (
    <div className="viewer-parameter-list">
      {model.parameters.map((parameter) => {
        const value = parameters[parameter.id] ?? parameter.default;
        const fieldId = `catalog-${model.id}-${parameter.id}`;
        if (parameter.kind === "choice") {
          return (
            <label className="catalog-field" htmlFor={fieldId} key={parameter.id}>
              <span>{parameter.label}</span>
              <select
                id={fieldId}
                className="input-control"
                value={String(value)}
                onChange={(event) => update(parameter.id, event.currentTarget.value)}
              >
                {parameter.options?.map((option) => (
                  <option value={option} key={option}>
                    {(() => {
                      const catalog =
                        parameter.id === "shape"
                          ? DESIGN_SHAPES
                          : parameter.id === "texture"
                          ? DESIGN_TEXTURES
                          : parameter.id === "pattern"
                          ? DESIGN_PATTERNS
                          : parameter.id === "style"
                          ? DESIGN_STYLES
                          : null;
                      return (
                        catalog?.find((item) => item.id === option)?.label ??
                        (option === "yes" ? "Sim" : option === "no" ? "Não" : option)
                      );
                    })()}
                  </option>
                ))}
              </select>
            </label>
          );
        }
        if (parameter.kind === "text") {
          if (parameter.id === "svgMarkup") {
            return (
              <label className="catalog-field" htmlFor={fieldId} key={parameter.id}>
                <span>{parameter.label}</span>
                <textarea
                  id={fieldId}
                  className="input-control catalog-svg-editor"
                  maxLength={parameter.max_length}
                  value={String(value)}
                  spellCheck={false}
                  onChange={(event) => update(parameter.id, event.currentTarget.value)}
                />
              </label>
            );
          }
          return (
            <label className="catalog-field" htmlFor={fieldId} key={parameter.id}>
              <span>{parameter.label}</span>
              <input
                id={fieldId}
                className="input-control"
                type="text"
                maxLength={parameter.max_length}
                value={String(value)}
                onChange={(event) => update(parameter.id, event.currentTarget.value)}
              />
            </label>
          );
        }
        return (
          <label className="viewer-range-control" htmlFor={fieldId} key={parameter.id}>
            <span className="viewer-range-heading">
              <span>{parameter.label}</span>
              <strong>
                {value} <small>{parameter.unit}</small>
              </strong>
            </span>
            <input
              id={fieldId}
              type="range"
              min={parameter.minimum}
              max={parameter.maximum}
              step={parameter.step ?? (parameter.kind === "integer" ? 1 : 0.1)}
              value={Number(value)}
              onChange={(event) =>
                update(
                  parameter.id,
                  parameter.kind === "integer"
                    ? Number.parseInt(event.currentTarget.value, 10)
                    : Number(event.currentTarget.value),
                )
              }
            />
            <span className="viewer-range-limits" aria-hidden="true">
              <span>
                {parameter.minimum} {parameter.unit}
              </span>
              <span>
                {parameter.maximum} {parameter.unit}
              </span>
            </span>
          </label>
        );
      })}
    </div>
  );
}
