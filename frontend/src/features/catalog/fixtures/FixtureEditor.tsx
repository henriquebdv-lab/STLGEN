import type { CatalogParameters } from "../types";

const FIXTURE_OPTIONS = [
  ["e27_direct", "Soquete E27 Direto"],
  ["e14_direct", "Soquete E14 Direto"],
  ["traditional_cross", "Cruzeta Tradicional"],
  ["reinforced_cross", "Cruzeta Reforçada"],
  ["custom", "Personalizado"],
] as const;

export default function FixtureEditor({
  parameters,
  onChange,
}: {
  parameters: CatalogParameters;
  onChange: (parameters: CatalogParameters) => void;
}) {
  const fixtureType = String(parameters.fixtureType ?? "e27_direct");

  function updateFixture(id: string, value: string | number) {
    onChange({ ...parameters, [id]: value });
  }

  return (
    <fieldset className="fixture-editor">
      <legend>Sistema de Fixação</legend>
      {FIXTURE_OPTIONS.map(([id, label]) => (
        <label key={id} className="fixture-option">
          <input
            type="radio"
            name="fixtureType"
            value={id}
            checked={fixtureType === id}
            onChange={(event) => updateFixture("fixtureType", event.currentTarget.value)}
          />
          <span>{label}</span>
        </label>
      ))}

      {(fixtureType === "e27_direct" || fixtureType === "e14_direct") && (
        <div className="fixture-fields">
          <label>Diâmetro do soquete <input type="number" min="20" max="70" value={Number(parameters.fixtureSocketDiameter ?? (fixtureType === "e27_direct" ? 41 : 28))} onChange={(event) => updateFixture("fixtureSocketDiameter", Number(event.currentTarget.value))} /></label>
          <label>Altura <input type="number" min="8" max="60" value={Number(parameters.fixtureMountHeight ?? 18)} onChange={(event) => updateFixture("fixtureMountHeight", Number(event.currentTarget.value))} /></label>
          <label>Folga <input type="number" min="0.2" max="3" step="0.1" value={Number(parameters.fixtureClearance ?? 0.8)} onChange={(event) => updateFixture("fixtureClearance", Number(event.currentTarget.value))} /></label>
        </div>
      )}

      {(fixtureType === "traditional_cross" || fixtureType === "reinforced_cross") && (
        <div className="fixture-fields">
          <label>Braços <input type="number" min="3" max="8" value={Number(parameters.crossArmCount ?? 4)} onChange={(event) => updateFixture("crossArmCount", Number(event.currentTarget.value))} /></label>
          <label>Largura <input type="number" min="4" max="30" value={Number(parameters.crossArmWidth ?? 12)} onChange={(event) => updateFixture("crossArmWidth", Number(event.currentTarget.value))} /></label>
          <label>Diâmetro central <input type="number" min="12" max="80" value={Number(parameters.crossCenterDiameter ?? 35)} onChange={(event) => updateFixture("crossCenterDiameter", Number(event.currentTarget.value))} /></label>
        </div>
      )}
    </fieldset>
  );
}
