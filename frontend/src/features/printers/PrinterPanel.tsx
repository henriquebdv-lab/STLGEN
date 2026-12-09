import { useEffect, useState } from "react";
import type { CatalogMesh } from "../catalog/types";
import { printersApi, type PrinterProfile } from "./api";

export interface PrinterSelection {
  width_mm: number;
  depth_mm: number;
  height_mm: number;
}

export default function PrinterPanel({
  mesh,
  onPrinterChange,
  showEnvelope,
  onEnvelopeChange,
  onExport,
  exportState,
}: {
  mesh: CatalogMesh | null;
  onPrinterChange: (printer: PrinterSelection) => void;
  showEnvelope: boolean;
  onEnvelopeChange: (value: boolean) => void;
  onExport: (format: "stl" | "obj" | "3mf") => void;
  exportState: { active: string | null; error: string | null; success: string | null };
}) {
  const [printers, setPrinters] = useState<PrinterProfile[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [editing, setEditing] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [name, setName] = useState("SparkX i7");
  const [width, setWidth] = useState("260");
  const [depth, setDepth] = useState("260");
  const [height, setHeight] = useState("260");
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      const response = await printersApi.list();
      setPrinters(response.printers);
      const selected = response.printers.find((item) => item.id === response.default_printer_id) ?? response.printers[0];
      if (selected) {
        setSelectedId(selected.id);
        onPrinterChange({ width_mm: selected.width_mm, depth_mm: selected.depth_mm, height_mm: selected.height_mm });
      }
      setError(null);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível carregar impressoras.");
    }
  }

  useEffect(() => { void load(); }, []);

  function choosePrinter(id: number) {
    const printer = printers.find((item) => item.id === id);
    if (!printer) return;
    setSelectedId(id);
    onPrinterChange({ width_mm: printer.width_mm, depth_mm: printer.depth_mm, height_mm: printer.height_mm });
  }

  function startCreate() {
    setEditing(true);
    setEditingId(null);
    setName("");
    setWidth("260");
    setDepth("260");
    setHeight("260");
  }

  function startEdit() {
    const printer = printers.find((item) => item.id === selectedId);
    if (!printer) return;
    setEditing(true);
    setEditingId(printer.id);
    setName(printer.name);
    setWidth(String(printer.width_mm));
    setDepth(String(printer.depth_mm));
    setHeight(String(printer.height_mm));
  }

  async function savePrinter() {
    const input = {
      name,
      width_mm: Number(width),
      depth_mm: Number(depth),
      height_mm: Number(height),
    };
    try {
      if (editingId && printers.some((item) => item.id === editingId) && name !== "" && editing) {
        const response = await printersApi.update(editingId, input);
        await load();
        choosePrinter(response.printer.id);
      } else {
        const response = await printersApi.create(input);
        await load();
        choosePrinter(response.printer.id);
      }
      setEditing(false);
      setError(null);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível salvar a impressora.");
    }
  }

  async function removePrinter() {
    if (selectedId === null) return;
    try {
      await printersApi.remove(selectedId);
      setEditing(false);
      await load();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível remover a impressora.");
    }
  }

  async function setDefault() {
    if (selectedId === null) return;
    try {
      await printersApi.setDefault(selectedId);
      await load();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível definir a impressora padrão.");
    }
  }

  async function duplicatePrinter() {
    if (selectedId === null) return;
    try {
      await printersApi.duplicate(selectedId);
      await load();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Não foi possível duplicar a impressora.");
    }
  }

  const printer = printers.find((item) => item.id === selectedId);
  const exceeds = Boolean(mesh && printer && (
    (mesh.width_mm ?? 0) > printer.width_mm ||
    (mesh.depth_mm ?? 0) > printer.depth_mm ||
    (mesh.height_mm ?? 0) > printer.height_mm
  ));

  return (
    <section className="printer-panel">
      <span className="viewer-section-label">ÁREA DE IMPRESSÃO</span>
      <label className="catalog-field" htmlFor="printer-profile">
        <span>Impressora</span>
        <select id="printer-profile" className="input-control" value={selectedId ?? ""} onChange={(event) => choosePrinter(Number(event.currentTarget.value))}>
          {printers.map((item) => <option key={item.id} value={item.id}>{item.name}{item.is_default ? " (padrão)" : ""}</option>)}
        </select>
      </label>
      {printer && (
        <p className="printer-area"><strong>Área máxima:</strong> {printer.width_mm} mm x {printer.depth_mm} mm x {printer.height_mm} mm</p>
      )}
      {exceeds && <p className="viewer-inline-warning" role="alert">Modelo excede a área de impressão da impressora selecionada.</p>}
      {mesh && printer && (
        <p className="printer-dimensions">Modelo: {(mesh.width_mm ?? 0).toFixed(1)} x {(mesh.depth_mm ?? 0).toFixed(1)} x {(mesh.height_mm ?? 0).toFixed(1)} mm</p>
      )}
      <div className="printer-actions">
        <button type="button" onClick={startCreate}>Nova</button>
        <button type="button" onClick={startEdit} disabled={!printer}>Editar</button>
        <button type="button" onClick={() => void setDefault()} disabled={!printer}>Padrão</button>
        <button type="button" onClick={() => void removePrinter()} disabled={!printer}>Remover</button>
        <button type="button" onClick={() => void duplicatePrinter()} disabled={!printer}>Duplicar</button>
      </div>
      {editing && (
        <div className="printer-form">
          <input className="input-control" value={name} onChange={(event) => setName(event.currentTarget.value)} placeholder="Nome" />
          <input className="input-control" type="number" value={width} onChange={(event) => setWidth(event.currentTarget.value)} placeholder="X mm" />
          <input className="input-control" type="number" value={depth} onChange={(event) => setDepth(event.currentTarget.value)} placeholder="Y mm" />
          <input className="input-control" type="number" value={height} onChange={(event) => setHeight(event.currentTarget.value)} placeholder="Z mm" />
          <button type="button" className="button-primary" onClick={() => void savePrinter()}>Salvar impressora</button>
        </div>
      )}
      <label className="viewer-toggle-row printer-envelope-toggle">
        <span><strong>Envelope da impressora</strong><small>Mostrar caixa transparente</small></span>
        <input type="checkbox" checked={showEnvelope} onChange={(event) => onEnvelopeChange(event.currentTarget.checked)} />
      </label>
      {error && <p className="viewer-inline-warning" role="alert">{error}</p>}
      {exportState.error && <p className="viewer-inline-warning" role="alert">{exportState.error}</p>}
      {exportState.success && <p className="printer-export-success" role="status">{exportState.success}</p>}
      <div className="printer-export-actions">
        {(["stl", "obj", "3mf"] as const).map((format) => (
          <button
            key={format}
            type="button"
            className="button-primary"
            onClick={() => onExport(format)}
            disabled={exportState.active !== null}
          >
            {exportState.active === format ? `Gerando ${format.toUpperCase()}…` : `Exportar ${format.toUpperCase()}`}
          </button>
        ))}
      </div>
    </section>
  );
}
